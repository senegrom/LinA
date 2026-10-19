"""
R731 -- THE LEADS R730 LEFT OPEN, AS DATA: DIVIDERS, CORNERS, COMPLEX SIGNS, STEP H AND translatedWords (post hoc)
==================================================================================================================

Why. R730 left leads: dividers that GORILA and Younger print and the record lacks (or the reverse), sign groups across a
stone's corner, complex signs still written as separate tokens, step H's brackets on logograms and its '[?]' at
restoration edges, and translatedWords out of step in 48 records and with a stale gloss in 17 more. Seven investigations
(two divider censuses, a census of GORILA V's sign groups across faces, a census of complex signs, two step H censuses
and a translatedWords census), a synthesis, six sceptics (one per group of changes) and the user's decisions of
2026-10-18 decide how the current corpus treats them. This module records the outcome as data. R710's build applies it behind build(with_r731): it forks after
step G2 (a copy runs R730's tail exactly as before, which gives the inherited annotations), then runs step T, step G3 and
R731's step H, and R731's annotation pass.

What is recorded.
  GLOSSES (step T, right after the fork): translatedWords re-aligned in 60 records (72 edits) by R730's rules: a merged
    word takes its label; a word with a lost sign keeps its gloss; a divider read as a sign takes '[?]'; the glosses of
    removed text and step A's divider glosses go; a gloss follows a reading an earlier step adopted (numerals, erasures
    inside a token, PK Zg 22's 'wine'). By the user's decisions of 2026-10-18, step C's five relabelled records keep the
    site's gloss (RELABELS_KEEP_SITE_GLOSS), and HT 68's [?]-JU and ZA Wc 2's A-TI-KA-A-DU-KO-[?] take their labels.
    Every record names the earlier steps that touched it (after_steps), and every edit the baseline glosses it expects.
    derive_glosses() re-derives the table from the step definitions alone (the test oracle).
  TEXT (step G3, after T and before H), 26 records in R730's format: each names the earlier steps that touched it and
    the tokens its edits expect; glyph strings change by named fragments that occur exactly once; every record ends with
    its three token lists in step.
    R731-02  dividers that GORILA and Younger print and the record lacks: HT 128a, HT 123+124b (b.4 on its own token
             line; b.3 in the transcription), HT 33 (the traces and divider of line .1), HT Zd 157+156, MA 1a, ZA Zb 3.
    R731-03  PK Za 12's dividers and face line follow its parsedInscription and the editions; HT 37's doubled divider.
    R731-04  dividers that render a lost sign or a lost element, which step A missed: HT 29, PH 1a, HT 62+73.3 and HT
             93a (step A's [?] forms), because step A reads parsedInscription only, where the lacunae around the divider
             are incomplete; PH(?)31a (the divider goes), whose divider opens a line, so that neither glyph string has
             LACUNA DIVIDER LACUNA.
    R731-05  step A's [?] undone, the baseline's divider returning (the class R730 undid at HT 27b and HT 140): HT 73.2,
             where both editions print a divider set apart from any word, and HT W 231c, where Younger's bare bullet
             between breaks agrees with the record's divider (an open variant keeps the unread-sign reading).
    R731-06  PK Za 16's PU₂-RE-JA[ across the corner (R730-12).
    R731-07  PK Za 11's A-DI-KI-TE-TE-[?]-[?]-RE across faces a-b (R730-12; one [?] per lost sign, the user's decision
             of 2026-10-18).
    R731-08  KH 85's A 633 as one token, *304+CYP.
    R731-09  KH 103's OLE+JA and OLE+TA, PE Ws's GRA+TI+E, PE Wy 5's OLE+*307: a logogram with an adjunct, not a word.
    R731-10  HT 24a's A 546 as one token, KI+*559 (the user's decision of 2026-10-18; it supersedes R729's split).
    R731-11  fragments that the editions print apart and the record joins: KN Zb 35, KN Zf 31, PK Za 8.
    R731-12  step A's composition collisions: IO Za 11 NA-[?]-DA-DA-[?], PL Zf 1 [?]-I-[?].
  The step H rule (R731-13, R731-14; the user's decisions of 2026-10-18): a token is marked only if it is syllabic on
    the wide line (eligible(): every part of a multi-sign token a syllabic value or a sign written by number; a single
    token a syllabic value other than NI, or one of three signs written by number that GORILA prints inside a broken
    sign group), and the 12 tokens whose inner lacuna is a restoration edge (or ZA 11a's damaged space) are written with
    edge brackets (RESTORED_SIGNS, restored_form()). Step H writes 607 rows; 107 of R730's rows are withheld.
  OPEN_VARIANTS: 28 readings in 26 records that the pages do not settle (R731-04, -05, -07, -09, -15 to -19).
  LAYER_UPDATES: inherited variants whose 'layer' reading or locus R731 moves (HT 27b, HT 33, HT 24a).
  RESOLUTION_UPDATES: the translatedWords text of R729's six resolved variants (R731-20).
  FLAGS: KN Zg 57a's face A reading (R731-22). GORILA_NUMBERS: GORILA V's numbers for KH 85's and HT 24a's tokens.
  NOTES: the conventions, what supersedes R729's and R730's notes (their modules stay pinned and unedited), where the
    layer and PR #14's build differ on purpose, and leads. OUTSIDE: the build's other changes to G3's records, which
    are GORILA links, not readings.
Census (main()): the baseline-anchored guards; T and G3 rows; step H before and after (the withheld rows by label, with
  Younger's column where the local census is present, LINA_R731_H_CENSUS; the restoration forms; the inner [?] rows);
  the translatedWords residue and derive_glosses() == GLOSSES; GORILA V's complex signs through G2's and G3's
  provenance (LINA_R730_CENSUS); every record whose text differs from PR #14's build (LINA_PR14_BUILD), each explained.
  main() reads build(), build(with_r731=False) (R730's layer) and build(with_r730=False). The report records this
  module's text sha256 (input_hashes), so that its test fails when the report is older than the tables.

Claim ceiling. Errata of the digital transcription against its printed editions and its own fields, writing conventions
the user decided, and bookkeeping of open variants. No reading, value, name or affiliation beyond the listed,
individually sourced corrections. GORILA (© École française d'Athènes) is cited by page; no image is committed. Post hoc:
nothing here was pre-registered.
Usage: r731_open_leads_errata.py (the PR build is read from LINA_PR14_BUILD, default
data/intake/local/lineara_pr14/LinearAInscriptions.js; GORILA V's printed census from LINA_R730_CENSUS, default
data/intake/local/r730/r730_census_printed_attestations.tsv; the step H census from LINA_R731_H_CENSUS, default
data/intake/local/r731/r731_stepH_rule_census.tsv; each is used when it exists, and the recorded values stand where it is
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
OUT_DIR = ROOT / "reports" / "r731"
OUT_JSON = OUT_DIR / "open_leads_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r731_open_leads_errata_results.txt"
BUILD = Path(os.environ.get("LINA_PR14_BUILD", ROOT / "data" / "intake" / "local" / "lineara_pr14" /
                            "LinearAInscriptions.js"))
BUILD_SHA256 = "2e191de5846ce51a087f9f44ce06536b2c05f381477691522c56fcd6a48a1a3f"     # R728's build of PR #14
CENSUS_TSV = Path(os.environ.get("LINA_R730_CENSUS", ROOT / "data" / "intake" / "local" / "r730" /
                                 "r730_census_printed_attestations.tsv"))
H_CENSUS_TSV = Path(os.environ.get("LINA_R731_H_CENSUS", ROOT / "data" / "intake" / "local" / "r731" /
                                   "r731_stepH_rule_census.tsv"))
LISTS = ("words", "transliteratedWords", "translatedWords")
WT = ("words", "transliteratedWords")
TL = ("transliteratedWords",)
TR = ("translatedWords",)
TLTR = ("transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
# syllabograms (lineara.xyz's labels)
A, DI, DU, I, JA, KA, KI, MA, ME = ("\U00010607", "\U00010606", "\U0001062C", "\U0001061A", "\U00010631", "\U0001063E",
                                    "\U00010638", "\U00010641", "\U0001060B")
NA, NE, O, PA, PU2, RA, RA2, RE, RU = ("\U00010605", "\U00010617", "\U00010635", "\U00010602", "\U0001061C",
                                       "\U00010634", "\U0001063D", "\U00010619", "\U00010618")
SA, SE, SI, SU, TE, TI, TU, U, WI, ZA = ("\U0001061E", "\U00010608", "\U00010624", "\U00010632", "\U00010603",
                                         "\U00010620", "\U00010639", "\U00010609", "\U00010623", "\U0001060D")
MU = "\U00010615"
# signs written by number, logograms, numerals and fractions
X28B, X47, X188, X304, X310 = "\U0001061B", "\U00010628", "\U00010653", "\U00010658", "\U00010660"
X903 = "\U00010102"                                             # *903, the check-mark sign (AEGEAN CHECK MARK)
CYP, A559 = "\U00010657", "\U000106E2"                         # A303 (CYP), A559 (the MA+RU monogram)
FL2 = "\U00010749"                                              # the fraction L2 (A709-2)
N1, N10 = "\U00010107", "\U00010110"
USER18 = "the user's decision of 2026-10-18"


def both(old: str, new: str) -> dict:
    """The same fragment replacement in parsedInscription and transcription."""
    return {"parsedInscription": [(old, new)], "transcription": [(old, new)]}


def _relabel(kind: str, i: int, old: str, new: str) -> tuple:
    return (kind, TL, i, [(old,)], [(new,)])


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


# ---------------------------------------------------------------------------- step T: translatedWords in step
# record -> after_steps: the correction classes earlier steps logged for it (M aside), checked when T runs; rule: the
# rule each edit applies (the change log's ref); edits: [(kind, ('translatedWords',), baseline index, [before 1-tuples],
# [after 1-tuples])], in descending order of index, so that each index is the baseline's. Generated from the step
# definitions by derive_glosses() (R731-01), which the test re-runs.
GLOSSES = {
    "ARKH1b": {
        "after_steps": ["B"],
        "rule": ["B erased tokens [11, 12]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 11, [("NA",), ("8",)], []),
        ]},
    "ARKH3a": {
        "after_steps": ["B"],
        "rule": ["B erased tokens [14, 15]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 14, [("*317",), ("2",)], []),
        ]},
    "ARKH4a": {
        "after_steps": ["A"],
        "rule": ["A merged A-[?]-JU: its label (the site has no occurrence of it)",
                 "A merged DE-SU-[?]-*47-TE: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 14, [("DE-SU",), (DIVIDER,), ("*47-TE",)], [("DE-SU-[?]-*47-TE",)]),
            ("glosses_in_step", TR, 9, [("A",), (DIVIDER,), ("flour",)], [("A-[?]-JU",)]),
        ]},
    "HT106": {
        "after_steps": ["A"],
        "rule": ["A divider 14: its gloss goes", "A DA with a lost sign keeps the word's gloss 'DA'"],
        "edits": [
            ("glosses_in_step", TR, 14, [(DIVIDER,)], []),
        ]},
    "HT107": {
        "after_steps": ["E"],
        "rule": ["E numeral 84 -> 86: the gloss follows"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 7, [("84",)], [("86",)]),
        ]},
    "HT108": {
        "after_steps": ["A"],
        "rule": ["A divider 15: its gloss goes", "A RA₂-TI with a lost sign keeps the word's gloss 'RA₂-TI'"],
        "edits": [
            ("glosses_in_step", TR, 15, [(DIVIDER,)], []),
        ]},
    "HT11a": {
        "after_steps": ["A"],
        "rule": ["A divider 1: its gloss goes", "A A-RU-RA with a lost sign keeps the word's gloss 'A-RU-RA'"],
        "edits": [
            ("glosses_in_step", TR, 1, [(DIVIDER,)], []),
        ]},
    "HT122a": {
        "after_steps": ["A"],
        "rule": ["A divider 11: its gloss goes", "A PA with a lost sign keeps the word's gloss 'PA'"],
        "edits": [
            ("glosses_in_step", TR, 11, [(DIVIDER,)], []),
        ]},
    "HT126a": {
        "after_steps": ["A"],
        "rule": ["A divider 6: its gloss goes", "A A-NA with a lost sign keeps the word's gloss 'A-NA'"],
        "edits": [
            ("glosses_in_step", TR, 6, [(DIVIDER,)], []),
        ]},
    "HT127b": {
        "after_steps": ["E"],
        "rule": ["E numeral 291 -> 292: the gloss follows", "E erased tokens [22, 23, 24]: their glosses go"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 27, [("291",)], [("292",)]),
            ("glosses_in_step", TR, 22, [(NL,), ("KI+MU",), ("14",)], []),
        ]},
    "HT128b": {
        "after_steps": ["A"],
        "rule": ["A divider 8: its gloss goes", "A RU with a lost sign keeps the word's gloss 'RU'"],
        "edits": [
            ("glosses_in_step", TR, 8, [(DIVIDER,)], []),
        ]},
    "HT131b": {
        "after_steps": ["E"],
        "rule": ["E numeral 451 -> 452: the gloss follows"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 13, [("451",)], [("452",)]),
        ]},
    "HT135b": {
        "after_steps": ["A"],
        "rule": ["A divider 2: its gloss goes", "A TA-NE with a lost sign keeps the word's gloss 'TA-NE'"],
        "edits": [
            ("glosses_in_step", TR, 2, [(DIVIDER,)], []),
        ]},
    "HT29": {
        "after_steps": ["A"],
        "rule": ["A divider 15: its gloss goes", "A KI-TA with a lost sign keeps the word's gloss 'KI-TA'"],
        "edits": [
            ("glosses_in_step", TR, 15, [(DIVIDER,)], []),
        ]},
    "HT31": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes", "A TI-SA with a lost sign keeps the word's gloss 'TI-SA'"],
        "edits": [
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "HT34": {
        "after_steps": ["E"],
        "rule": ["E erasure inside token 38 (37 -> 30): the site's gloss of 30, '30'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 38, [("37",)], [("30",)]),
        ]},
    "HT37": {
        "after_steps": ["A"],
        "rule": ["A divider 28: its gloss goes", "A QE with a lost sign keeps the word's gloss 'QE'"],
        "edits": [
            ("glosses_in_step", TR, 28, [(DIVIDER,)], []),
        ]},
    "HT45b": {
        "after_steps": ["A"],
        "rule": ["A merged PA-[?]-A: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 23, [("PA",), (DIVIDER,), ("A",)], [("PA-[?]-A",)]),
        ]},
    "HT46b": {
        "after_steps": ["E"],
        "rule": ["E erasure inside token 7 (6 -> 2): the site's gloss of 2, '2'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 7, [("6",)], [("2",)]),
        ]},
    "HT49a": {
        "after_steps": ["A"],
        "rule": ["A divider 2: its gloss goes", "A RA₂-DU with a lost sign keeps the word's gloss 'RA₂-DU'"],
        "edits": [
            ("glosses_in_step", TR, 2, [(DIVIDER,)], []),
        ]},
    "HT62+73": {
        "after_steps": ["A"],
        "rule": ["A divider 6: its gloss goes", "A NA with a lost sign keeps the word's gloss 'NA'",
                 "A divider 42 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 42, [(DIVIDER,)], [("[?]",)]),
            ("glosses_in_step", TR, 6, [(DIVIDER,)], []),
        ]},
    "HT67": {
        "after_steps": ["E"],
        "rule": ["E numeral 402 -> 420: the gloss follows"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 5, [("402",)], [("420",)]),
        ]},
    "HT68": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes",
                 "A [?]-JU: its label (the site's 'flour' glosses the single sign as a logogram; the editions write one word)"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 1, [("flour",)], [("[?]-JU",)]),
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "HT72": {
        "after_steps": ["A"],
        "rule": ["A divider 1 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 1, [(DIVIDER,)], [("[?]",)]),
        ]},
    "HT79+83": {
        "after_steps": ["A"],
        "rule": ["A divider 13: its gloss goes", "A TU with a lost sign keeps the word's gloss 'TU'"],
        "edits": [
            ("glosses_in_step", TR, 13, [(DIVIDER,)], []),
        ]},
    "HT86b": {
        "after_steps": ["B"],
        "rule": ["B erased tokens [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 0,
             [("A-KA-RU",), (DIVIDER,), (NL,), ("Kunisu (a place)",), ("grain",), ("20",), (NL,), ("SA-RU",), ("20",),
              (NL,), ("DI-DE",)], []),
        ]},
    "HT87": {
        "after_steps": ["A"],
        "rule": ["A merged A-RA-[?]-A-TU: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 20, [("A-RA",), (DIVIDER,), ("A-TU",)], [("A-RA-[?]-A-TU",)]),
        ]},
    "HT94b": {
        "after_steps": ["A"],
        "rule": ["A merged RA-[?]-DE-ME-TE: its label (the site has no occurrence of it)",
                 "A divider 30: its gloss goes", "A *21F-TU with a lost sign keeps the word's gloss '*21F-TU'"],
        "edits": [
            ("glosses_in_step", TR, 30, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 24, [("RA",), (DIVIDER,), ("DE-ME-TE",)], [("RA-[?]-DE-ME-TE",)]),
        ]},
    "HT95b": {
        "after_steps": ["A"],
        "rule": ["A divider 7 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 7, [(DIVIDER,)], [("[?]",)]),
        ]},
    "HTW231c": {
        "after_steps": ["A"],
        "rule": ["A divider 1 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 1, [(DIVIDER,)], [("[?]",)]),
        ]},
    "HTZb158a": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes", "A TU-SE-SU-KI with a lost sign keeps the word's gloss 'TU-SE-SU-KI'"],
        "edits": [
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "IOZa11": {
        "after_steps": ["A"],
        "rule": ["A merged NA-[?]-DA-DA: its label (the site has no occurrence of it)", "A divider 3: its gloss goes"],
        "edits": [
            ("glosses_in_step", TR, 3, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 0, [("NA",), (DIVIDER,), ("DA-DA",)], [("NA-[?]-DA-DA",)]),
        ]},
    "IOZa13": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes", "A MA-I with a lost sign keeps the word's gloss 'MA-I'"],
        "edits": [
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "KANZa1": {
        "after_steps": ["A"],
        "rule": ["A merged A-[?]-I: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 0, [("A",), (DIVIDER,), ("I",)], [("A-[?]-I",)]),
        ]},
    "KH50": {
        "after_steps": ["A"],
        "rule": ["A divider 9: its gloss goes", "A QE with a lost sign keeps the word's gloss 'QE'"],
        "edits": [
            ("glosses_in_step", TR, 9, [(DIVIDER,)], []),
        ]},
    "KH7a": {
        "after_steps": ["A"],
        "rule": ["A merged NE-[?]-KI: its label (the site has no occurrence of it)",
                 "A merged KU-[?]-KO-E: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 36, [("KU",), (DIVIDER,), ("KO-E",)], [("KU-[?]-KO-E",)]),
            ("glosses_in_step", TR, 0, [("NE",), (DIVIDER,), ("KI",)], [("NE-[?]-KI",)]),
        ]},
    "KH8": {
        "after_steps": ["E"],
        "rule": ["E erased tokens [9, 10, 11]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 9, [(NL,), ("figs",), ("¹⁄₂",)], []),
        ]},
    "KH90": {
        "after_steps": ["A"],
        "rule": ["A divider 2: its gloss goes", "A JA with a lost sign keeps the word's gloss 'JA'"],
        "edits": [
            ("glosses_in_step", TR, 2, [(DIVIDER,)], []),
        ]},
    "KN22c": {
        "after_steps": ["A"],
        "rule": ["A divider 3: its gloss goes", "A NA with a lost sign keeps the word's gloss 'NA'"],
        "edits": [
            ("glosses_in_step", TR, 3, [(DIVIDER,)], []),
        ]},
    "KNWc43": {
        "after_steps": ["A"],
        "rule": ["A divider 1 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 1, [(DIVIDER,)], [("[?]",)]),
        ]},
    "KNZa18": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes", "A JA with a lost sign keeps the word's gloss 'JA'",
                 "A divider 4: its gloss goes", "A JA with a lost sign keeps the word's gloss 'JA'",
                 "A divider 8: its gloss goes", "A JA-WA with a lost sign keeps the word's gloss 'JA-WA'"],
        "edits": [
            ("glosses_in_step", TR, 8, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 4, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "KNZa19": {
        "after_steps": ["A"],
        "rule": ["A divider 1: its gloss goes", "A KE-JU-MI with a lost sign keeps the word's gloss 'KE-JU-MI'"],
        "edits": [
            ("glosses_in_step", TR, 1, [(DIVIDER,)], []),
        ]},
    "KNZc7": {
        "after_steps": ["A"],
        "rule": ["A divider 10: its gloss goes", "A WI-PI with a lost sign keeps the word's gloss 'WI-PI'"],
        "edits": [
            ("glosses_in_step", TR, 10, [(DIVIDER,)], []),
        ]},
    "MA4b": {
        "after_steps": ["E"],
        "rule": ["E erased tokens [0, 1, 2, 3, 4]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 0, [("A-JA",), ("hide?",), ("123",), (NL,), ("160",)], []),
        ]},
    "PEZg6": {
        "after_steps": ["A"],
        "rule": ["A merged I-NA-[?]-TE: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 0, [("I-NA",), (DIVIDER,), ("TE",)], [("I-NA-[?]-TE",)]),
        ]},
    "PH1b": {
        "after_steps": ["A"],
        "rule": ["A divider 0: its gloss goes", "A NA with a lost sign keeps the word's gloss 'NA'"],
        "edits": [
            ("glosses_in_step", TR, 0, [(DIVIDER,)], []),
        ]},
    "PHZb48": {
        "after_steps": ["A"],
        "rule": ["A divider 1: its gloss goes", "A QA-*305 with a lost sign keeps the word's gloss 'QA-*305'"],
        "edits": [
            ("glosses_in_step", TR, 1, [(DIVIDER,)], []),
        ]},
    "PK1": {
        "after_steps": ["A"],
        "rule": ["A merged SI-[?]-NE-TI: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 0, [("SI",), (DIVIDER,), ("NE-TI",)], [("SI-[?]-NE-TI",)]),
        ]},
    "PKZa17": {
        "after_steps": ["A"],
        "rule": ["A divider 2 read as an illegible sign: '[?]'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 2, [(DIVIDER,)], [("[?]",)]),
        ]},
    "PKZa9": {
        "after_steps": ["A"],
        "rule": ["A merged JA-U-PA-MA-I-DA-[?]-DI: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 2, [("JA-U-PA-MA-I-DA",), (DIVIDER,), ("DI",)], [("JA-U-PA-MA-I-DA-[?]-DI",)]),
        ]},
    "PKZg22": {
        "after_steps": ["E"],
        "rule": ["E erasure inside token 0 (VIN-VIN -> VIN): the site's gloss of VIN, 'wine'"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 0, [("VIN-VIN",)], [("wine",)]),
        ]},
    "PLZf1": {
        "after_steps": ["A"],
        "rule": ["A divider 13: its gloss goes", "A I with a lost sign keeps the word's gloss 'I'",
                 "A divider 15: its gloss goes", "A I with a lost sign keeps the word's gloss 'I'"],
        "edits": [
            ("glosses_in_step", TR, 15, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 13, [(DIVIDER,)], []),
        ]},
    "PYRWc4": {
        "after_steps": ["A"],
        "rule": ["A merged TI-[?]-I-SI: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 0, [("TI",), (DIVIDER,), ("I-SI",)], [("TI-[?]-I-SI",)]),
        ]},
    "SIZg1": {
        "after_steps": ["A"],
        "rule": ["A merged A-[?]-DA-*118: its label (the site has no occurrence of it)"],
        "edits": [
            ("glosses_in_step", TR, 0, [("A",), (DIVIDER,), ("DA-*118",)], [("A-[?]-DA-*118",)]),
        ]},
    "TY2": {
        "after_steps": ["E"],
        "rule": ["E numeral 82 -> 84: the gloss follows"],
        "edits": [
            ("gloss_follows_adopted_reading", TR, 22, [("82",)], [("84",)]),
        ]},
    "ZA21b": {
        "after_steps": ["B"],
        "rule": ["B erased tokens [12]: their glosses go"],
        "edits": [
            ("glosses_in_step", TR, 12, [("ME",)], []),
        ]},
    "ZA22": {
        "after_steps": ["A"],
        "rule": ["A divider 10: its gloss goes", "A RA with a lost sign keeps the word's gloss 'RA'"],
        "edits": [
            ("glosses_in_step", TR, 10, [(DIVIDER,)], []),
        ]},
    "ZA4a": {
        "after_steps": ["A"],
        "rule": ["A merged PI-[?]-SE: its label (the site has no occurrence of it)", "A divider 20: its gloss goes",
                 "A TU-ME-SE with a lost sign keeps the word's gloss 'TU-ME-SE'"],
        "edits": [
            ("glosses_in_step", TR, 20, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 6, [("PI",), (DIVIDER,), ("SE",)], [("PI-[?]-SE",)]),
        ]},
    "ZA9": {
        "after_steps": ["A"],
        "rule": ["A divider 16: its gloss goes", "A A-TA-NA with a lost sign keeps the word's gloss 'A-TA-NA'",
                 "A divider 21: its gloss goes", "A MA-JU with a lost sign keeps the word's gloss 'MA-JU'"],
        "edits": [
            ("glosses_in_step", TR, 21, [(DIVIDER,)], []),
            ("glosses_in_step", TR, 16, [(DIVIDER,)], []),
        ]},
    "ZAWc2": {
        "after_steps": ["B"],
        "rule": ["B ZA Wc 2: one flagged token; the gloss follows the reading (its label)"],
        "edits": [
            ("glosses_in_step", TR, 0,
             [("A-TI-KA-A-DU-KO-MI",), (NL,), ("A-TI-KA-A-DU-KO-MI",)], [("A-TI-KA-A-DU-KO-[?]",)]),
        ]},
}

RELABELS_KEEP_SITE_GLOSS = ["HT12", "HT132", "HTZd155", "HTZd157+156", "PH3a"]     # step C; no edit (decision 4)
# single signs the site glosses as a logogram, where both editions read the token as one word (HT 68's [?]-JU)
JU_LIKE = {"JU": "flour"}
T_REF = "R731 step T: "


def _runs(idx: list) -> list:
    """Consecutive runs of sorted indices."""
    runs, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    runs.append(cur)
    return runs


def derive_glosses(base: dict, splits: list, r709, r715, label_fixes: dict, excluded: set):
    """Step T's table re-derived from the step definitions alone, for every record that steps A, B, C or E corrected and
    no step that sets translatedWords itself (F, G, G2, or B2's monogram overlay: `excluded`) touched: R709's detections
    (`splits`, composed as R710's apply_splits composes them), R709's ERASED_OVERLAY, R710's LABEL_FIXES and R715's
    ERASED_LIVE and NUMERAL_MISREAD. Returns ({record: {after_steps, rule, edits}} for the records with edits, the
    sorted records whose only correction is a relabel)."""
    gloss_of = collections.defaultdict(collections.Counter)
    for r in base.values():
        tw, tr = r.get("transliteratedWords") or [], r.get("translatedWords") or []
        if len(tw) == len(tr):
            for t, x in zip(tw, tr):
                gloss_of[t][x] += 1
    by_rec = collections.defaultdict(list)
    for s in splits:
        by_rec[s["record"]].append(s)
    recs = (set(by_rec) | set(r709.ERASED_OVERLAY) | set(r715.ERASED_LIVE) | set(r715.NUMERAL_MISREAD)
            | {rid for rid, r in base.items() if any(p in label_fixes for t in (r.get("transliteratedWords") or [])
                                                      for p in re.split(r"([-+])", t))})
    out, kept = {}, []
    for rid in sorted(recs - set(excluded)):
        b = base[rid]
        tw, trw = b["transliteratedWords"], b["translatedWords"]
        ops, rules, steps = [], [], []
        if rid in by_rec:
            steps.append("A")
            merged_right = set()
            for s in by_rec[rid]:
                d = s["divider_index"]
                frag = {f["side"]: f["index"] for f in s["fragments"]}
                left, right = frag.get("left"), frag.get("right")
                if left is not None and right is not None and left == d - 1 and right == d + 1:
                    lab = f"{tw[left]}-[?]-{tw[right]}"
                    ops.append(("glosses_in_step", left, [trw[left], trw[d], trw[right]], [lab]))
                    rules.append(f"A merged {lab}: its label (the site has no occurrence of it)")
                    merged_right.add(right)
                elif left is not None or right is not None:
                    ops.append(("glosses_in_step", d, [trw[d]], []))
                    rules.append(f"A divider {d}: its gloss goes")
                    for side, k in (("L", left), ("R", right)):
                        if k is None or k in merged_right:
                            continue
                        word = tw[k]
                        if JU_LIKE.get(word) == trw[k]:
                            lab = (word + "-[?]") if side == "L" else ("[?]-" + word)
                            ops.append(("gloss_follows_adopted_reading", k, [trw[k]], [lab]))
                            rules.append(f"A {lab}: its label (the site's '{trw[k]}' glosses the single sign as a "
                                         f"logogram; the editions write one word)")
                        else:
                            rules.append(f"A {word} with a lost sign keeps the word's gloss '{trw[k]}'")
                else:
                    ops.append(("gloss_follows_adopted_reading", d, [trw[d]], ["[?]"]))
                    rules.append(f"A divider {d} read as an illegible sign: '[?]'")
        if rid in r709.ERASED_OVERLAY:
            steps.append("B")
            idx = sorted(i for i, _ in r709.ERASED_OVERLAY[rid]["delete"])
            if rid == "ZAWc2":
                ops.append(("glosses_in_step", idx[0], [trw[i] for i in idx], ["A-TI-KA-A-DU-KO-[?]"]))
                rules.append("B ZA Wc 2: one flagged token; the gloss follows the reading (its label)")
            else:
                for run in _runs(idx):
                    ops.append(("glosses_in_step", run[0], [trw[i] for i in run], []))
                rules.append(f"B erased tokens {idx}: their glosses go")
        relabelled = [i for i, t in enumerate(tw) if any(p in label_fixes for p in re.split(r"([-+])", t))]
        if relabelled:
            steps.append("C")
            rules.append(f"C relabel at {relabelled}: the site's gloss stays (relabels keep it by design, as G and G2)")
        if rid in r715.NUMERAL_MISREAD or rid in r715.ERASED_LIVE:
            steps.append("E")
            if rid in r715.NUMERAL_MISREAD:
                s = r715.NUMERAL_MISREAD[rid]
                if trw[s["index"]] != s["baseline"]:
                    raise AssertionError(f"derive_glosses {rid}: the numeral's gloss is not the baseline reading")
                ops.append(("gloss_follows_adopted_reading", s["index"], [s["baseline"]], [s["edition"]]))
                rules.append(f"E numeral {s['baseline']} -> {s['edition']}: the gloss follows")
            if rid in r715.ERASED_LIVE:
                s = r715.ERASED_LIVE[rid]
                dels = sorted(e[0] for e in s["edits"] if e[3] == r715.DELETE)
                if dels:
                    for run in _runs(dels):
                        ops.append(("glosses_in_step", run[0], [trw[i] for i in run], []))
                    rules.append(f"E erased tokens {dels}: their glosses go")
                for idx, token, _, action in s["edits"]:
                    if action == r715.DELETE:
                        continue
                    new = action[1]
                    if new.isdigit():
                        gloss = new
                    else:
                        c = gloss_of.get(new)
                        if not c or len(c) != 1:
                            raise AssertionError(f"derive_glosses {rid}: the site glosses {new!r} as {dict(c or {})}")
                        gloss = next(iter(c))
                    ops.append(("gloss_follows_adopted_reading", idx, [trw[idx]], [gloss]))
                    rules.append(f"E erasure inside token {idx} ({token} -> {new}): the site's gloss of {new}, "
                                 f"'{gloss}'")
        ops.sort(key=lambda o: -o[1])
        for a, b2 in zip(ops, ops[1:]):
            if b2[1] + len(b2[2]) > a[1]:
                raise AssertionError(f"derive_glosses {rid}: overlapping edits")
        edits = [(k, TR, i, [(x,) for x in bef], [(x,) for x in aft]) for k, i, bef, aft in ops]
        if edits:
            out[rid] = {"after_steps": steps, "rule": rules, "edits": edits}
        else:
            kept.append(rid)
    return out, kept


# ---------------------------------------------------------------------------- step G3: the text corrections
# R730's format: record -> changes: the R731 change ids; after_steps: the correction classes earlier steps logged for it
# (M aside, 'T' included), checked when G3 runs; edits: [(kind, fields, index, [before tuples], [after tuples])], one
# tuple entry per field, run in order, each index the one the lists have when the edit runs; strings: {field: [(old
# fragment, new fragment)]}; string_kind: the log kind of the string rows (default 'glyph_string'); ref: the sources,
# short; evidence: what they show.
_TICK = "GORILA V 70-80 (the corrigenda's ticks)"
TEXT = {
    # ---- R731-02: dividers that GORILA and Younger print and the record lacks
    "HT128a": {
        "changes": ["R731-02"], "after_steps": [],
        "edits": [("divider_restored", LISTS, 3, [(PA + RA, "PA-RA", "PA-RA")],
                   [(PA + RA, "PA-RA", "PA-RA"), (DIVIDER, DIVIDER, DIVIDER)])],
        "strings": {"parsedInscription": [(RA + NL + TU, RA + DIVIDER + NL + TU)],
                    "transcription": [(RA + TU, RA + DIVIDER + TU)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 221 (normalised copy '.1 *326 · PA RA · TU RU NU SE ME'; tabular copy '.1 PA RA !', an "
               "underdotted stroke, in a copy that writes numerals as digits; GORILA V 74 has no row for a.1); Younger "
               "HT 128 a.1 ('PA-RA •')",
        "evidence": "GORILA I 221's normalised copy prints a dot after PA RA and its tabular copy an underdotted stroke "
                    "there (that copy writes numerals as digits, so the stroke is not a 1), and Younger has 'PA-RA •'; "
                    "every field of the record lacks the divider. It goes after PA-RA, line-final, in all three lists "
                    "and in both glyph strings. The layer encodes no underdot (NOTES['underdots'])"},
    "HT123+124b": {
        "changes": ["R731-02"], "after_steps": [],
        "edits": [("divider_restored", LISTS, 22, [(NL, NL, NL)], [(NL, NL, NL), (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL)])],
        "strings": {"parsedInscription": [(FL2 + NL + KA, FL2 + NL + DIVIDER + NL + KA)],
                    "transcription": [(X188 + DU + N10, X188 + DU + DIVIDER + N10), (FL2 + KA, FL2 + DIVIDER + KA)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 212 (drawing) and 213 (normalised copy '.4 J L2 · KA NA[ ]SI DU'; the tabular copy has an empty "
               "row .4 between '.3-4 TU-PA-DI-DA … J L2' and '.4 KA NA['); GORILA V 74 (corrigenda, Tabulaire: ticks on "
               "the rows HT 123 b.3 and b.4); Younger HT 123+124 (his alternative arrangement of side b gives 'b.4 •' a "
               "row of its own; both of his tables 'b.3 *188-DU • 10')",
        "evidence": "GORILA I 212's drawing and I 213's normalised copy print a low dot before KA-NA[ on line .4; I 213's "
                    "tabular copy has an empty row .4, which GORILA V 74 ticks, and Younger's alternative arrangement of "
                    "side b gives 'b.4 •' its own row (his main table omits it, the one soft spot). The divider takes "
                    "its own token line between TU-PA-DI-DA 13/20 and KA-NA[, in all three lists and parsedInscription; "
                    "step H's KA-NA[ and ]SI-DU rows move from tokens 23 and 25 to 25 and 27. The transcription also "
                    "lacks b.3's divider (*188 DU 10), which the token lists and parsedInscription have, GORILA V 74 "
                    "ticks and both of Younger's tables print; it gains it, in step with the record's other fields. The "
                    "lists go from 36 to 38 tokens"},
    "HT33": {
        "changes": ["R731-02"], "after_steps": [],
        "edits": [("traces_and_divider_restored", LISTS, 0, [(SA + RA2, "SA-RA₂", "SA-RA₂")],
                   [(LACUNA, LACUNA, LACUNA), (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL), (SA + RA2, "SA-RA₂", "SA-RA₂")])],
        "strings": {"parsedInscription": [(SA + RA2 + DIVIDER, LACUNA + DIVIDER + NL + SA + RA2 + DIVIDER)],
                    "transcription": [(SA + RA2 + DIVIDER, LACUNA + DIVIDER + SA + RA2 + DIVIDER)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 63 (normalised copy '.1 ] · SA RA2 · *401VAS+*304'; the tabular copy has the rows '.1 ]vest. '' "
               "and '.1 SA RA2 ' …'); Younger HT 33 ('.1 ]vest. •')",
        "evidence": "GORILA I 63 prints a break and a divider before SA-RA₂ at the start of line .1 (its tabular copy gives "
                    "them a row of their own), and Younger reads '.1 ]vest. •'; every field of the record begins with "
                    "SA-RA₂. The traces and the divider take their own row, written as KH 83's '] •' row is: a lacuna "
                    "token, the divider and a line break in the lists; LACUNA DIVIDER NL in parsedInscription and "
                    "LACUNA DIVIDER in the transcription. The lists go from 27 to 30 tokens; R730's open variant on the "
                    "cup of line .2 points at token 7 now (a note)"},
    "HTZd157+156": {
        "changes": ["R731-02"], "after_steps": ["C"],
        "edits": [("divider_restored", LISTS, 0,
                   [(WI + JA + SU + MA + TI + TI, "WI-JA-SU-MA-TI-TI", "WI-JA-SU-MA-TI-TI")],
                   [(DIVIDER, DIVIDER, DIVIDER), (WI + JA + SU + MA + TI + TI, "WI-JA-SU-MA-TI-TI", "WI-JA-SU-MA-TI-TI")])],
        "strings": {"parsedInscription": [(WI + JA + SU, DIVIDER + WI + JA + SU)]},
        "string_kind": "divider_restored",
        "ref": "GORILA IV 135 (the page printed sideways; the normalised copy: a dot before WI after a full-height stroke "
               "that the facsimile, the normalised and the tabular copies all draw); Younger HT Zd 157+156 ('• "
               "WI-JA-SU-MA-TI-TI-*319 [ ] NE 1 …'); SigLA HT Zd 157 (its boxes start at WI)",
        "evidence": "GORILA IV 135's normalised copy prints a dot before WI, after a full-height stroke that all three of "
                    "GORILA's copies draw, and Younger begins with a bullet; the token lists and parsedInscription lack "
                    "it. The divider goes at the start of the token lists and of parsedInscription; the transcription "
                    "holds only HT Zd 156's text, so it has no fragment to edit. The stroke stays unread (NOTES['leads']); "
                    "GORILA V 80's corrigenda to HT Zd 155-157 concern the I-shaped final sign, not this mark. Twelve "
                    "records of the layer already begin with a divider"},
    "MA1a": {
        "changes": ["R731-02"], "after_steps": [],
        "edits": [("divider_restored", LISTS, 0, [(X903 + I + DU + WI, "*903-I-DU-WI", "*903-I-DU-WI")],
                   [(X903 + I + DU + WI, "*903-I-DU-WI", "*903-I-DU-WI"), (DIVIDER, DIVIDER, DIVIDER)])],
        "strings": {"parsedInscription": [(WI + X47, WI + DIVIDER + X47)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 269 (both copies 'X I DU WI · *47 ·'); Younger MA 1 a.1 ('X I-DU-WI •', *47 in the logogram "
               "column); the record's transcription",
        "evidence": "GORILA I 269 prints a divider after WI in both copies, Younger reads 'X I-DU-WI •', and the record's "
                    "transcription has it; the token lists and parsedInscription do not. It goes in all three lists and "
                    "in parsedInscription. The divider after *47, which only GORILA prints, is an open variant "
                    "(R731-16; token 2 after this edit)"},
    "ZAZb3": {
        "changes": ["R731-02"], "after_steps": [],
        "edits": [("divider_restored", LISTS, 3,
                   [(DI + DI + KA + SE, "DI-DI-KA-SE", "DI-DI-KA-SE"), (A + SA + MU + NE, "A-SA-MU-NE", "A-SA-MU-NE")],
                   [(DI + DI + KA + SE, "DI-DI-KA-SE", "DI-DI-KA-SE"), (DIVIDER, DIVIDER, DIVIDER),
                    (A + SA + MU + NE, "A-SA-MU-NE", "A-SA-MU-NE"), (DIVIDER, DIVIDER, DIVIDER)])],
        "strings": {"parsedInscription": [(SE + A + SA + MU + NE + A, SE + DIVIDER + A + SA + MU + NE + DIVIDER + A)]},
        "string_kind": "divider_restored",
        "ref": "GORILA IV 113 (the page printed sideways; both copies '.1 VIN 32 DI DI KA SE · A SA MU NE · A SE'); Younger "
               "ZA Zb 3 (bullets after DI-DI-KA-SE and A-SA-MU-NE); the record's transcription",
        "evidence": "Both of GORILA IV 113's copies print dividers after DI-DI-KA-SE and after A-SA-MU-NE, Younger has "
                    "them, and so does the record's transcription; the token lists and parsedInscription lack them. Both "
                    "go in all three lists and in parsedInscription"},
    # ---- R731-03: dividers misplaced or doubled in the token lists
    "PKZa12": {
        "changes": ["R731-03"], "after_steps": [],
        "edits": [("dividers_and_face_line_moved", LISTS, 5,
                   [(NL, NL, NL), (DIVIDER, DIVIDER, DIVIDER), (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL),
                    (LACUNA + RA + ME + LACUNA, "RA-ME", "RA-ME"), (LACUNA + A + LACUNA + LACUNA + NE, "A-NE", "A-NE"),
                    (U + NA + RU + KA + LACUNA + LACUNA + JA + SI, "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-JA-SI")],
                   [(LACUNA + RA + ME + LACUNA, "RA-ME", "RA-ME"), (NL, NL, NL),
                    (LACUNA + A + LACUNA + LACUNA + NE, "A-NE", "A-NE"), (DIVIDER, DIVIDER, DIVIDER),
                    (U + NA + RU + KA + LACUNA + LACUNA + JA + SI, "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-JA-SI"),
                    (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL)])],
        "strings": {},
        "ref": "GORILA IV 38 (face copy: face c ']A[ ]-NE ! U NA RU KA[ ]JA SI', '!' an uncertain divider, and face d "
               "beginning with a tick; the continuous copy ends line c with 'JA SI ''); Younger PK Za 12 ('c: ]A-[ 2? "
               "]-NE • U-NA-RU-KA[ 1? ]JA-SI •', 'b: ]SI-[ … ]RA-ME['); the record's parsedInscription",
        "evidence": "The token lists put the two dividers on a line of their own and RA-ME on face c's line. GORILA IV 38 "
                    "and Younger read face b ']SI[ … ]RA-ME[' and face c ']A-[ ]-NE • U-NA-RU-KA[ ]JA-SI •', with the "
                    "dividers after A-NE and after JA-SI, which is where the record's parsedInscription has them. The "
                    "dividers move after A-NE and U-NA-RU-KA-JA-SI, and the token lines follow parsedInscription's "
                    "lines: the divider after JA-SI ends line c, as R730-12 keeps a divider with its word (the "
                    "transcription keeps it at the start of face d, and reads RU for SI there). The glyph strings are "
                    "already right. Step H's two inner [?] rows move from tokens 10 and 11 to 7 and 9; the record keeps "
                    "15 tokens"},
    "HT37": {
        "changes": ["R731-03"], "after_steps": ["A", "T"],
        "edits": [("doubled_divider", LISTS, 4, [(DIVIDER, DIVIDER, DIVIDER), (DIVIDER, DIVIDER, DIVIDER)],
                   [(DIVIDER, DIVIDER, DIVIDER)])],
        "strings": both(KI + DIVIDER + DIVIDER + SU, KI + DIVIDER + SU),
        "string_kind": "doubled_divider",
        "ref": "GORILA I 71 (normalised copy '.1 MI+JA+I · KA KI · SU['; tabular copy '.1 KA KI ' SU[', one divider; "
               "GORILA V 72 has no row for .1); Younger HT 37 ('KA-KI' in the statement column, '• SU[' in the logogram "
               "column)",
        "evidence": "Every field of the record writes two dividers between KA-KI and SU[; GORILA I 71 prints one in both "
                    "copies, and Younger one. One goes, in all three lists and in both glyph strings. Step T has already "
                    "dropped step A's stale divider gloss at index 28, so the lists end in step at 29 tokens"},
    # ---- R731-04: dividers that render a lost sign or a lost element (step A missed them)
    "HT29": {
        "changes": ["R731-04"], "after_steps": ["A", "T"],
        "edits": [("lost_sign_not_a_divider", LISTS, 3, [(DIVIDER, DIVIDER, DIVIDER)], [(LACUNA, "[?]", "[?]")])],
        "strings": {},
        "ref": "GORILA I 55 (tabular copy '.2 ][·] 1'); Younger HT 29 ('.2 ][•] 1', the bullet in the logogram column, 1 "
               "in the number column)",
        "evidence": "Both editions read a lost sign before line .2's numeral 1; the record writes a divider. Its "
                    "transcription has LACUNA DIVIDER LACUNA there, but parsedInscription has LACUNA DIVIDER without the "
                    "closing lacuna, and step A reads parsedInscription only, so it missed it. The token takes step A's "
                    "form, the illegible sign [?] (glyph LACUNA), and translatedWords follows the reading ('[?]'). The "
                    "glyph strings keep the site's divider glyph, with the lacunae the site writes around it, as at "
                    "step A's detections"},
    "PH1a": {
        "changes": ["R731-04"], "after_steps": [],
        "edits": [("lost_sign_not_a_divider", LISTS, 2, [(DIVIDER, DIVIDER, DIVIDER)], [(LACUNA, "[?]", "[?]")])],
        "strings": {},
        "ref": "GORILA I 287 ('[ ]' over L2 in both copies); GORILA V 75 (the row PH 1a.1 redraws '[ ]' over an "
               "underdotted L2[); Younger PH 1 ('a.1 ]DI-RA-DI-NA *316 [•] L2 [', the bullet in the fraction column)",
        "evidence": "GORILA I 287 and V 75 print a lost sign ('[ ]') before the fraction L2, and Younger '[•]'; the record "
                    "writes a divider there. Its transcription has LACUNA DIVIDER LACUNA, but parsedInscription has a "
                    "bare divider (*316 DIVIDER L2), so step A missed it. The token takes step A's form, [?] (glyph "
                    "LACUNA), with the gloss '[?]'; the glyph strings keep the site's divider glyph, with the lacunae "
                    "the site writes around it"},
    "HT62+73": {
        "changes": ["R731-05", "R731-04"], "after_steps": ["A", "T"],
        "edits": [("divider_not_a_sign", LISTS, 41, [(LACUNA, "[?]", "[?]")], [(DIVIDER, DIVIDER, DIVIDER)]),
                  ("lost_sign_not_a_divider", LISTS, 16, [(X28B + TI + LACUNA, "*28B-TI", "*28B-TI"),
                                                          (DIVIDER, DIVIDER, DIVIDER)],
                   [(X28B + TI + LACUNA, "*28B-TI-[?]", "*28B-TI")])],
        "strings": {"transcription": [(LACUNA + N1, LACUNA + DIVIDER + N1)]},
        "string_kind": "divider_restored",
        "ref": "GORILA I 117 (HT 73[+]62 .2: normalised copy ']· PA I KI[', a dot after the break; tabular copy ']'', a "
               "short high tick in the logogram column, with no number; apparatus '.2 Trace à gauche'; .3: '*28B TI-[·] "
               "6' in both copies); GORILA V 73 (the row HT 62[+]73.3, both copies redrawn); Younger HT62[+]73.html (HT "
               "73 .2: '] •' in the logogram column, the bullet unbracketed, and '] 1 [' in the number column; .3 "
               "'Ib-TI-[•] 6')",
        "evidence": "HT 73.2 (R731-05): tokens 39-44 read ]KU[ / [?] 1 / PA-I-KI[, where step A wrote an illegible sign "
                    "for the baseline's divider. Both editions print a divider there: GORILA I 117's normalised copy a "
                    "dot after the break, its tabular copy a tick, its divider notation, in the logogram column "
                    "(numerals in that copy are digits, and row .2 has none), and Younger an unbracketed bullet set "
                    "apart in his logogram column. This is the class R730 undid at HT 27b and HT 140. Step T first gives "
                    "the token the gloss '[?]' (from step A); G3 restores the baseline's DIVIDER in all three lists and "
                    "adds it to the transcription, which lacked it (a fragment that occurs once), as R731-02 does for HT "
                    "123+124b b.3; parsedInscription keeps the site's LACUNA DIVIDER LACUNA. The numeral 1, which "
                    "Younger prints and GORILA does not, is an open variant. HT 62+73.3 (R731-04): GORILA I 117 (both "
                    "copies, redrawn in V 73) and Younger read *28B-TI with a lost sign, then 6; the record writes a "
                    "divider after *28B-TI (its transcription LACUNA DIVIDER LACUNA, its parsedInscription LACUNA "
                    "DIVIDER without the closing lacuna, so step A missed it). The token takes step A's form "
                    "*28B-TI-[?] (the word keeps its gloss) and the divider token goes; step H's *28B-TI[ row "
                    "disappears. The edit at 41 runs first; the record ends at 54 tokens"},
    "HT93a": {
        "changes": ["R731-04"], "after_steps": ["G2"],
        "edits": [("lost_sign_not_a_divider", LISTS, 38, [(O + TI + LACUNA, "O-TI", "O-TI"), (DIVIDER, DIVIDER, DIVIDER)],
                   [(O + TI + LACUNA, "O-TI-[?]", "O-TI")])],
        "strings": {},
        "ref": "GORILA I 147 (tabular copy '.6-7 O TI-[·] 3'; the normalised copy opens line .7 with '[·]'); Younger HT "
               "93 ('O-TI-[•] 3')",
        "evidence": "GORILA I 147 and Younger read O-TI with a lost sign, then 3; the record writes a divider after O-TI "
                    "(its transcription LACUNA DIVIDER LACUNA, its parsedInscription LACUNA DIVIDER without the closing "
                    "lacuna, so step A missed it). The token takes step A's form O-TI-[?] (the word keeps its gloss) and "
                    "the divider token goes; the glyph strings keep the site's glyphs. Step H's O-TI[ row disappears"},
    "PH(?)31a": {
        "changes": ["R731-04"], "after_steps": [],
        "edits": [("lost_element_not_a_divider", LISTS, 14, [(DIVIDER, DIVIDER, DIVIDER)], [])],
        "strings": {},
        "ref": "GORILA I 319 (tabular copy '.3 ]NE+[ ] 1', NE with a lost element, no divider); GORILA V 180 (']24', NE "
               "after a break, at PH(?) 31a.3); Younger PH(?) 31 ('a.2 OVISf [' / 'a.3 •]+NE 1', a lost first element "
               "joined to NE by '+')",
        "evidence": "Neither edition reads a divider before NE: GORILA I 319 reads NE with a lost element after it, "
                    "Younger a lost element before it (his bullet is joined to NE by '+', so it is not a divider), and "
                    "GORILA V 180 indexes a lone NE after a break, as the layer writes it. The divider token goes; step "
                    "H then marks the break before NE (]NE 1). Where the lost element stands is an open variant; GORILA "
                    "V has no complex-sign number there"},
    # ---- R731-05: HT W 231c, where Younger's bare bullet between breaks agrees with the record's divider (HT 73.2 is
    # in HT 62+73's entry above)
    "HTW231c": {
        "changes": ["R731-05"], "after_steps": ["A", "T"],
        "edits": [("divider_not_a_sign", LISTS, 1, [(LACUNA, "[?]", "[?]")], [(DIVIDER, DIVIDER, DIVIDER)])],
        "strings": {},
        "ref": "Younger HT154N.html (HT W 231C, a rectangular clay plaque, after Raison-Pope 1994, 149: ']•[', an "
               "unbracketed bullet between breaks); not in GORILA (GORILA V 87's concordance générale has 'HT 162-1000 "
               "vacantes', and its Haghia Triada series ends with HT (?) Wc 3022 on V 104); the record's own fields "
               "(LACUNA DIVIDER LACUNA)",
        "evidence": "Step A turned the record's only divider into the illegible sign [?], although HT W 231c's only "
                    "edition, Younger, prints a bullet between breaks that is attached to no word, and every field of "
                    "the record has a divider there. This is the class R730 undid at HT 27b and HT 140 and R731 undoes "
                    "at HT 73.2: a mark set apart from any word, which step A took for a sign because the divider stood "
                    "between lacunae. GORILA does not include HT W 231, so no GORILA reading decides. Step T first gives "
                    "the token the gloss '[?]' (from step A); G3 restores the baseline's DIVIDER in all three lists, and "
                    "the record equals the baseline again. A bare bullet in Younger can also stand for an unread sign "
                    "(MI 2, IO Za 2; NOTES['divider census']); the layer follows the record's fields"},
    # ---- R731-06, R731-07: sign groups across a stone's corner (R730-12)
    "PKZa16": {
        "changes": ["R731-06"], "after_steps": [],
        "edits": [("sign_group_across_corner", LISTS, 2,
                   [(PU2, "PU₂", "PU₂"), (NL, NL, NL), (RE + JA + LACUNA, "RE-JA", "RE-JA")],
                   [(NL, NL, NL), (PU2 + RE + JA + LACUNA, "PU₂-RE-JA", "PU₂")])],
        "strings": {"parsedInscription": [(DIVIDER + PU2 + NL + RE, DIVIDER + NL + PU2 + RE)]},
        "string_kind": "sign_group_across_corner",
        "ref": "GORILA IV 42 (both copies ']TO SA · PỤ₂ RE JẠ[ ]vest.[', with no divider between PU₂ and RE); GORILA V 193 "
               "('29-27-57[', class D) and 185 (class E), at PK Za 16; Younger PK Za 16 ('.a: ]-TO-SA • PU₂-', '.b: "
               "-RE-JA [ ] vest. [', 'the two lines probably run together'); lineara.xyz's KO Za 1; R730-12 (the user's "
               "decision of 2026-10-14)",
        "evidence": "GORILA IV 42 reads PU₂ RE JA[ as one group with no divider, GORILA V 193 and 185 index '29-27-57[' as "
                    "one sign group, and Younger writes PU₂- / -RE-JA with continuation hyphens and says the two lines "
                    "run together. GORILA's drawing puts RE over the corner and GORILA gives no face letters, so the a/b "
                    "split between PU₂ and RE is Younger's, and the record's line break follows it. By R730-12 the group "
                    "is one token on the face line that holds most of its signs (face b, two of three), the divider "
                    "before it staying on face a's line; translatedWords takes the first part's site gloss, PU₂. In "
                    "parsedInscription only the line break moves; the transcription, one line, is unchanged. Step H's "
                    "row moves from RE-JA[ (token 4) to PU₂-RE-JA[ (token 3). GORILA's underdots on PU₂ and JA carry "
                    "no mark (NOTES['underdots'])"},
    "PKZa11": {
        "changes": ["R731-07"], "after_steps": ["A", "G2"],
        "edits": [("sign_group_across_corner", LISTS, 2,
                   [(A + DI + KI + TE + TE + LACUNA, "A-DI-KI-TE-TE", "from Dikte"), (DIVIDER, DIVIDER, DIVIDER),
                    (NL, NL, NL), (DIVIDER, DIVIDER, DIVIDER), (LACUNA + RE, "RE", "RE"), (DIVIDER, DIVIDER, DIVIDER)],
                   [(A + DI + KI + TE + TE + LACUNA + LACUNA + RE, "A-DI-KI-TE-TE-[?]-[?]-RE", "from Dikte"),
                    (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL)])],
        "strings": {"parsedInscription": [(LACUNA + DIVIDER + NL + DIVIDER + LACUNA + RE + DIVIDER,
                                           LACUNA + DIVIDER + DIVIDER + LACUNA + RE + DIVIDER + NL)]},
        "string_kind": "sign_group_across_corner",
        "ref": "GORILA IV 34 (face a ends 'TE TE-[·]', face b begins '[·]-DẠ ·'; the continuous copy reads 'TE TE-[· "
               "·]-DẠ ·'); GORILA V 161 ('08-07-67-04-04-[..]-0̣1', one group at PK Za 11a-b) and 143, 150, 158 and 247; "
               "Younger PK Za 11 ('a: … A-DI-KI-TE-TE-[•', 'b: •]-RE •'; his note 'probably RE (GORILA reads DA)'); "
               "R730-12; " + USER18 + " (one [?] per lost sign)",
        "evidence": "Both editions read one sign group across the corner of faces a and b, with one lost sign at the end "
                    "of face a and one at the start of face b: GORILA IV 34's continuous copy prints two lost signs "
                    "between TE TE and DA, GORILA V 161 indexes the group once, and Younger prints a bullet on each "
                    "face. The record splits it into A-DI-KI-TE-TE (glyph ending in a lacuna), two DIVIDER tokens that "
                    "render Younger's bracketed bullets, and RE. By R730-12 the group is one token on face a's line "
                    "(six of eight sign places), with the divider after it; by the user's decision of 2026-10-18 each "
                    "lost sign is one [?]: A-DI-KI-TE-TE-[?]-[?]-RE, whose glyph concatenates the fragments' glyphs, as "
                    "joins do (A DI KI TE TE LACUNA LACUNA RE). The count matches PK Za 8's parallel "
                    "JA-DI-KI-TE-TE-*307-PU₂-RE. translatedWords keeps 'from Dikte'. In parsedInscription only the line "
                    "break moves: the site's LACUNA DIVIDER / DIVIDER LACUNA glyphs stay, as R730 left KN Za 10's, so "
                    "parsedInscription holds two dividers that the token lists do not. The transcription keeps the "
                    "physical break. The record goes from 23 to 20 tokens, and step H's A-DI-KI-TE-TE[ and ]RE rows "
                    "disappear. GORILA's last sign DA against RE is an open variant"},
    # ---- R731-08, R731-10: complex signs still split
    "KH85": {
        "changes": ["R731-08"], "after_steps": [],
        "edits": [("complex_sign_one_token", LISTS, 12,
                   [(LACUNA + X304 + LACUNA, "*304", "olive oil"), (NL, NL, NL), (LACUNA + CYP + LACUNA, "CYP", "cyperus")],
                   [(LACUNA + X304 + LACUNA + LACUNA + CYP + LACUNA, "*304+CYP", "*304-CYP")])],
        "strings": {"parsedInscription": [(LACUNA + X304 + LACUNA + NL + LACUNA + CYP,
                                           LACUNA + X304 + LACUNA + LACUNA + CYP)]},
        "string_kind": "complex_sign_one_token",
        "ref": "GORILA III 99 (the normalised copy sets both signs on line .3; the tabular copy gives them two rows, both "
               "numbered .3); GORILA V 79 (the corrigendum redraws 303[ ]), p. XXVI, 286 and 287 (A 633 '304[ ]''303[ ]' "
               "at KH 85.3 only; A 632, the same pair, at KH 13.3); Younger KH 85 (note: the two signs are placed "
               "together and listed together as Complex Sign *633); SigLA KH 85 (occ 7 A633, one box); lineara.xyz's "
               "ideograms.js ('*304+[]+CYP+[]', keyed to A304 A316, not the stored A304 A303)",
        "evidence": "GORILA V numbers the pair one complex sign, A 633, and GORILA III 99's normalised copy sets both signs "
                    "on line .3 (the tabular copy gives them two rows, both numbered .3); Younger and SigLA read one "
                    "sign. The record splits it over two token lines (]*304[ | line break | CYP). It becomes one '+' "
                    "token on row .3, *304+CYP, whose glyph concatenates the fragments' glyphs, as joins do; "
                    "translatedWords takes '*304-CYP', the site's gloss of the same pair at KH 13. The continuation "
                    "row's line break goes in the lists and in parsedInscription; the transcription is unchanged. Rule: "
                    "R730 decided that GORILA V's numbering governs over the tabular copies' columns (NOTES['complex "
                    "signs'], R730-03); R731 applies it to KH 85's continuation row, since every GORILA complex sign is "
                    "one '+' token (the token lists follow tabular rows, as at KH 43, only where no complex sign is "
                    "split). Step H never marks a '+' token, and the old ]*304[ row is withheld by the logogram rule "
                    "anyway. 18 tokens become 16; GORILA_NUMBERS records A 633"},
    "HT24a": {
        "changes": ["R731-10"], "after_steps": ["B2", "C", "G"],
        "edits": [("complex_sign_one_token", LISTS, 1, [(KI, "KI", "KI"), (A559 + LACUNA, "*559", "*560")],
                   [(KI + A559 + LACUNA, "KI+*559", "KI-MA-RU")])],
        "strings": {},
        "ref": "GORILA V p. XXIV and 266 (A 546 '67'80+26[ at HT 24a.1, KI underdotted, the divider before it printed in "
               "the formula); GORILA I 43 (apparatus 'KI inscrit après MA+RU'; the tabular copy sets KI after the tick in "
               "the word column); Younger HT 24 ('KU-PA3-RI-JA | KI MA+RU[ {*546}', logogram column); SigLA HT 24a (occ "
               "5 A546, one box); PR #14's build (*546, one token); " + USER18,
        "evidence": "GORILA V numbers KI with the MA+RU monogram one complex sign, A 546, and GORILA I 43's apparatus, "
                    "Younger, SigLA and PR #14's build all read one sign; GORILA I 43's tabular copy sets KI in the word "
                    "column after the tick, which was R729's ground for keeping KI apart. By the user's decision of "
                    "2026-10-18 R730's rule, that GORILA V's numbering governs over the tabular columns, applies: "
                    "KI+*559, glyph KI A559 LACUNA (already contiguous; the glyph strings have no token separators and "
                    "do not change), with translatedWords 'KI-MA-RU', the site's gloss of the baseline token at this "
                    "place. 20 tokens become 19. Both of R730's step H rows on HT 24a go: token 2's *559[ is now part "
                    "of the '+' token, which step H never marks, and the monogram at token 18 (old 19) is withheld on "
                    "the wide line (R731-13). R729's NOTES['HT24a'] and GORILA_NUMBERS['HT24a'] and R730's NOTES['HT "
                    "24a'] are superseded (NOTES['HT 24a']); R730's divider variant gets a locus note (after tokens 0, "
                    "14 and 17)"},
    # ---- R731-09: a logogram with an adjunct counted as a word
    "KH103": {
        "changes": ["R731-09"], "after_steps": [],
        "edits": [_relabel("complex_logogram_not_a_word", 3, "OLE-JA", "OLE+JA"),
                  _relabel("complex_logogram_not_a_word", 6, "OLE-TA", "OLE+TA")],
        "strings": {},
        "ref": "GORILA V p. XXV-XXVI (A 608-623: OLE with a sign; A 615 302+59, OLE+TA); SigLA KH 103 (six logograms: occ "
               "2 A548, occ 3 A615; R647); the record's glyphs (A302 AB057; A302 AB059); the first edition (Vlasaki and "
               "Godart) not consulted; no Younger file",
        "evidence": "KH 103's OLE-JA and OLE-TA are OLE with a syllabogram, the class of GORILA V's complex signs A "
                    "608-623 (A 615, 302+59, is OLE+TA, which the layer already writes 8 times in 7 records: HT 30 "
                    "twice, HT 35, KH 19, KH 39, KH 55, KH 61, KH 85); SigLA reads six logograms on the tablet. As "
                    "hyphenated tokens they were clean multi-sign syllabic words for the standard filter, R705's "
                    "lexicon, R710's sign test and R727. Only transliteratedWords changes: '+' joins the stored glyphs' "
                    "labels, as at HT 93a's GRA+PA3; translatedWords keeps the site's glosses (OLE-JA, OLE-TA; "
                    "NOTES['translatedWords']). KH 103 is post-GORILA. SigLA's A548 for the first sign is an open "
                    "variant"},
    "PEWs": {
        "changes": ["R731-09"], "after_steps": [],
        "edits": [_relabel("complex_logogram_not_a_word", 0, "GRA-TI-E", "GRA+TI+E")],
        "strings": {},
        "ref": "Younger PE Ws ('GRA+TI  E 1', E set apart by two spaces); the record's glyphs (AB120 AB037 AB038); the "
               "first edition not consulted; not in GORILA or SigLA",
        "evidence": "GRA with TI and E is a logogram with adjuncts, not a syllabic word; as a hyphenated token it counted "
                    "for every syllabic filter. Only transliteratedWords changes (GRA+TI+E); translatedWords keeps the "
                    "site's gloss. Younger sets E apart by a space, as he also spaces juxtaposed complex signs ('KI "
                    "MA+RU[ {*546}', 'SA VINa {*522}'): an open variant. PE Ws is post-GORILA"},
    "PEWy5": {
        "changes": ["R731-09"], "after_steps": [],
        "edits": [_relabel("complex_logogram_not_a_word", 0, "OLE-*307", "OLE+*307")],
        "strings": {},
        "ref": "the record's glyphs (A302 A307, OLE with *307) and facsimile; GORILA V p. XXV-XXVI (A 608-623, OLE with a "
               "sign); not in GORILA, Younger or SigLA; the first edition not consulted",
        "evidence": "OLE with *307 is a logogram with an adjunct (the class of GORILA's A 608-623), not a syllabic word; "
                    "as a hyphenated token it counted for every syllabic filter. Only transliteratedWords changes "
                    "(OLE+*307); translatedWords keeps the site's gloss. PE Wy 5 is post-GORILA, and only the site's "
                    "record and facsimile were read"},
    # ---- R731-11: fragments that the editions print apart
    "KNZb35": {
        "changes": ["R731-11"], "after_steps": [],
        "edits": [("fragments_written_apart", LISTS, 0,
                   [(LACUNA + JA + LACUNA + DI + LACUNA + WI + LACUNA, "JA-DI-WI", "JA-DI-WI")],
                   [(LACUNA + JA + LACUNA, "JA", "JA"), (LACUNA + DI + LACUNA, "DI", "DI"),
                    (LACUNA + WI + LACUNA, "WI", "WI")])],
        "strings": {"parsedInscription": [(LACUNA + JA + LACUNA + DI + LACUNA + WI + LACUNA,
                                           LACUNA + JA + LACUNA + LACUNA + DI + LACUNA + LACUNA + WI + LACUNA)]},
        "string_kind": "fragments_written_apart",
        "ref": "GORILA IV 81 (the page printed sideways; both copies ']JA[ ]DI-[ ]WI[ ]OLE 100 FIC 2', with 'traces d'au "
               "moins 3 signes entre DI-[ et ]WI['); GORILA V 228 (']57['), 157 (']07-[') and 206 (']40['); Younger KN "
               "Zb 35 (']JA[ ]DI-[ ]WI['); SigLA KN Zb 35 (three words)",
        "evidence": "GORILA IV 81 prints three fragments, ]JA[, ]DI-[ and ]WI[, with traces of at least three signs "
                    "between DI and WI; GORILA V indexes each apart, and Younger and SigLA read three words. The record "
                    "joins them in one token, which step H wrote ]JA-[?]-DI-[?]-WI[. They are written apart, each with "
                    "its own breaks (one lacuna per bracket, as the baseline itself writes HT 111b's NA[ ]NI): ]JA[ "
                    "]DI[ ]WI[, 6 -> 8 tokens. translatedWords takes the site's glosses of the parts, their labels. The "
                    "extra lacunae also go into parsedInscription, keeping it equal to the concatenated glyph tokens; "
                    "the transcription keeps the site's text (it writes ']WI[ ]OLE' with one lacuna)"},
    "KNZf31": {
        "changes": ["R731-11"], "after_steps": [],
        "edits": [("fragments_written_apart", LISTS, 0,
                   [(LACUNA + SI + LACUNA + SI + ZA + NE + X310, "SI-SI-ZA-NE-*310", "SI-SI-ZA-NE-*310")],
                   [(LACUNA + SI + LACUNA, "SI", "SI"), (LACUNA + SI + ZA + NE + X310, "SI-ZA-NE-*310", "SI-ZA-NE-*310")])],
        "strings": {"parsedInscription": [(LACUNA + SI + LACUNA + SI + ZA, LACUNA + SI + LACUNA + LACUNA + SI + ZA)]},
        "string_kind": "fragments_written_apart",
        "ref": "GORILA IV 155 (']SI[ … ]SI-ZA-NE-*310 ·'); GORILA V 207 (']41[' and ']41-17-24-310') and 180; Younger KN "
               "Zf 31 (']SI[ ]SI-ZA-NE-*310 •')",
        "evidence": "GORILA IV 155 prints ]SI[ apart from ]SI-ZA-NE-*310, GORILA V 207 indexes them apart, and Younger "
                    "agrees; the record joins them, and step H wrote ]SI-[?]-SI-ZA-NE-*310. They are written apart: "
                    "]SI[ ]SI-ZA-NE-*310, 18 -> 19 tokens. translatedWords takes the labels (the site has SI-ZA-NE-*310 "
                    "nowhere else). The extra lacuna goes into parsedInscription (which also ends in a lacuna that no "
                    "token holds); the transcription keeps the site's text"},
    "PKZa8": {
        "changes": ["R731-11"], "after_steps": [],
        "edits": [("fragments_written_apart", LISTS, 8,
                   [(JA + SA + LACUNA + U + NA + KA + NA + SI + LACUNA, "JA-SA-U-NA-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI")],
                   [(JA + SA + LACUNA, "JA-SA", "JA-SA"),
                    (LACUNA + U + NA + KA + NA + SI + LACUNA, "U-NA-KA-NA-SI", "requesting")])],
        "strings": {"parsedInscription": [(JA + SA + LACUNA + U, JA + SA + LACUNA + LACUNA + U)]},
        "string_kind": "fragments_written_apart",
        "ref": "GORILA IV 26 (face b 'JA SA[ … ]U NA KA NA SI[ ]'); GORILA V 228 ('57-31['), 209 and 167 "
               "('10-06-77-06-41'); Younger PK Za 8 ('b: JA-SA-[ ] U-NA-KA-NA-SI[ ]')",
        "evidence": "GORILA IV 26 prints JA SA[ apart from ]U NA KA NA SI[, GORILA V indexes them apart, and Younger "
                    "agrees; the record joins them, and step H wrote JA-SA-[?]-U-NA-KA-NA-SI[. They are written apart: "
                    "JA-SA[ ]U-NA-KA-NA-SI[, 11 -> 12 tokens (I-PI[ moves to token 11). translatedWords takes the "
                    "site's glosses of the parts: JA-SA (its label) and 'requesting' (the site's gloss of U-NA-KA-NA-SI, "
                    "four times). The extra lacuna goes into parsedInscription, keeping it equal to the concatenated "
                    "glyph tokens; the transcription keeps the site's text"},
    # ---- R731-12: step A's composition collisions
    "IOZa11": {
        "changes": ["R731-12"], "after_steps": ["A", "T"],
        "edits": [("step_a_composition", TLTR, 0, [("NA-[?]-DA-DA", "NA-[?]-DA-DA")],
                   [("NA-[?]-DA-DA-[?]", "NA-[?]-DA-DA-[?]")])],
        "strings": {},
        "ref": "R710's apply_splits (the merge puts index 2 into drop, and the second detection's replacement of index 2 "
               "is then skipped) and step A's change log; Younger IO Za 11 (']-NA-[•]-DA-DA-[• • •][ ]'); not in GORILA "
               "(GORILA V 141-143 list no IO Za 11 group); Kar.-God.-Ol. 1985 not consulted",
        "evidence": "Step A logs two detections in IO Za 11 (NA | DIVIDER | DA-DA -> NA-[?]-DA-DA, and DA-DA | DIVIDER -> "
                    "DA-DA-[?]), but its composition drops the second, so the layer reads NA-[?]-DA-DA while the change "
                    "log says DA-DA-[?]. The token takes both: NA-[?]-DA-DA-[?] in transliteratedWords and, as the "
                    "merged word's label, in translatedWords; its glyph token already ends in a lacuna. The token "
                    "already carries [?], so no word filter moves. Younger's three lost signs after DA-DA and the "
                    "token's missing leading ']' are leads (NOTES['leads'])"},
    "PLZf1": {
        "changes": ["R731-12"], "after_steps": ["A", "T"],
        "edits": [("step_a_composition", TL, 13, [("I-[?]",)], [("[?]-I-[?]",)])],
        "strings": {},
        "ref": "R710's apply_splits (the second detection overwrites the first's replacement of index 14) and step A's "
               "change log; GORILA IV 161 ('· [·]-I-[·]'); Younger PL Zf 1 ('• [•]-I-[•]')",
        "evidence": "Step A logs DIVIDER | I -> [?]-I and I | DIVIDER -> I-[?], but the second overwrites the first, so "
                    "the layer reads I-[?]. GORILA IV 161 and Younger read [·]-I-[·]. transliteratedWords takes "
                    "[?]-I-[?]; translatedWords keeps the word's gloss, I. The bare lacuna token 12 before it (the "
                    "site's opening bracket of the first [·]) stays: the site writes a lost sign as LACUNA DIVIDER "
                    "LACUNA, and where a lacuna is its own token, step A's [?] stands beside it in twelve records "
                    "(NOTES['leads']), so the first lost sign shows twice"},
}

# ---------------------------------------------------------------------------- step H (R731-13, R731-14)
# The wide line (the user's decision 2 of 2026-10-18): lineara.xyz's 59 syllabic values (ideograms.js AB001-AB087)
SYLLABOGRAMS = frozenset((
    "A", "AU", "DA", "DE", "DI", "DU", "E", "I", "JA", "JE", "JU", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU", "NWA", "O", "PA", "PA₃", "PI", "PO", "PU", "PU₂", "QA", "QE", "QI", "RA", "RA₂", "RE", "RI",
    "RO", "RU", "SA", "SE", "SI", "SU", "TA", "TA₂", "TE", "TI", "TO", "TU", "TWE", "U", "WA", "WI", "ZA", "ZE", "ZO",
    "ZU"))
NUMBERED = re.compile(r"^\*\d+[A-Z]?$")
FIC = "NI"                     # alone, NI is the fig logogram (FIC) at 75 of its 76 standalone baseline occurrences
# signs written by number that GORILA prints inside a broken sign group (single tokens step H still marks)
WORD_FRAGMENTS = {"PH15b": "*357", "PH17a": "*359", "PH26": "*314"}
WORD_FRAGMENT_SOURCES = {"PH15b": "GORILA I 305 (']-357')",
                         "PH17a": "GORILA I 307 (']359-[', against PH 17b's ']360[' with no hyphen)",
                         "PH26": "GORILA I 313 (']-314')"}


def eligible(rid: str, tok: str) -> bool:
    """Whether R731's step H may mark the token: a multi-sign token whose every part is a syllabic value or a sign written
    by number; a single syllabic value other than NI; or one of WORD_FRAGMENTS. Logograms keep their damage in the glyph
    field only, as CYP, VIN, OLIV, numerals and fractions always did."""
    if "-" in tok:
        return all(p and (p in SYLLABOGRAMS or NUMBERED.match(p)) for p in tok.split("-"))
    if tok in SYLLABOGRAMS:
        return tok != FIC
    return WORD_FRAGMENTS.get(rid) == tok


# tokens whose inner glyph lacuna is the edge of an editorial restoration, or (ZA 11a) a damaged space between two read
# signs: record -> {token index: (the token, the positions of its restored signs)}. Notation A (the user's decision 1 of
# 2026-10-18): edge brackets, as Younger and GORILA V's index write restorations.
RESTORED_SIGNS = {
    "IOZa2": {4: ("JA-SA-SA-RA-ME", (4,)), 6: ("U-NA-KA-NA-SI", (0, 1, 2, 3))},
    "IOZa9": {0: ("JA-SA-SA-RA-ME", (3, 4)), 3: ("U-NA-KA-NA-SI", (3, 4))},
    "IOZa14": {0: ("SI-RU-TE", (0,))},
    "IOZa15": {2: ("SI-RU-TE", (2,))},
    "IOZa16": {5: ("U-NA-RU-KA-NA-SI", (4, 5))},
    "SYZa3": {0: ("A-TA-I-*301-WA-JA", (5,))},
    "SYZa8": {0: ("A-TA-I-*301-WA-JA", (0, 1))},
    "TLZa1": {9: ("I-PI-NA-MA", (0, 1)), 10: ("SI-RU-TE", (2,))},
    "ZA11a": {0: ("DI-DI-KO-RA-ME-TA₂", ())},
}
RESTORED_SOURCES = {
    "IOZa2": "GORILA V 19 (tabular c.1 SA-RA[ and d.1 ]SI ⌞·⌟ I-PI-NA-MA; normalised JA-SA-SA-RA[ME · U-NA-KA-NA]SI), "
             "V 228 ('57-31-31-60[-13') and 209 ('10-06-77-06-]41'); Younger ('RA[-ME • U-NA-KA-NA-]SI [•]')",
    "IOZa9": "GORILA V 33 (normalised JA-SA-SA[RA-ME and U-NA-KA[NA-SI) and 209 ('10-06-77[-06-41'; V 228 indexes "
             "'57-31-31[' without the restoration); Younger",
    "IOZa14": "Karetsou 1987, pl. 2 (']RU-TE · I-DI['); Younger ('SI-]RU-TE')",
    "IOZa15": "Karetsou 1987, pl. 3 (']I-PI-NA-MA · SI-RU['); Younger ('SI-RU-[TE')",
    "IOZa16": "Younger alone (post-GORILA; the edition he follows not held locally)",
    "SYZa3": "GORILA V 67 ('A-TA-I-*301-WA[ … ]SI-RU-TE', no JA; V 222 lists SY Za 3, underdotted, under the whole "
             "word); Younger ('WA-[JA')",
    "SYZa8": "Younger alone (post-GORILA; the edition he follows not held locally)",
    "TLZa1": "GORILA IV 59 ('c ]-NA-MA SI-RU[', nothing restored); the restorations are Younger's ('I-PI]-NA-MA "
             "SI-RU-[TE')",
    "ZA11a": "GORILA III 173 ('ME⌞ ⌟TA₂'; apparatus 'petit espace détruit … interponction'), V 157 and 245 "
             "('07-07-70-60-13⌞-⌟66'); Younger ('ME[-]TA₂')",
}
NOTATION = "A"
REF_EDGE = "glyph field lacuna; restoration edge (R731)"
REF_SPACE = "glyph field lacuna; damaged space (R731)"


def _inner(glyph: str) -> list:
    """The sign positions before which the glyph has an inner lacuna (R710's mark_damage counts them so)."""
    body, k, pos = glyph.strip(LACUNA), 0, []
    for c in body:
        if c == LACUNA:
            if k not in pos:
                pos.append(k)
        else:
            k += 1
    return pos


def restored_form(rid: str, i: int, tok: str, glyph: str):
    """(form, ref) for a RESTORED_SIGNS token, None for any other. The token must be the listed one and its inner
    lacunae exactly the restoration edges (one position for ZA 11a's damaged space). Notation A: ']' before the first
    read sign after a restored run, '[' after the last read sign before one, '[-]' for a damaged space; the token-edge
    marks follow the glyph, except where the edge sign is restored."""
    spec = RESTORED_SIGNS.get(rid, {}).get(i)
    if spec is None:
        return None
    want, restored = spec
    if tok != want:
        raise AssertionError(f"RESTORED_SIGNS {rid}[{i}]: {tok!r} is not {want!r}")
    parts, rs = tok.split("-"), set(restored)
    inner = _inner(glyph)
    edges = {j for j in range(1, len(parts)) if (j - 1 in rs) != (j in rs)}
    if (rs and set(inner) != edges) or (not rs and len(inner) != 1):
        raise AssertionError(f"RESTORED_SIGNS {rid}[{i}]: inner lacunae {inner} are not the restoration edges")
    if not rs:
        out, ref = parts[0] + "".join(("[-]" if j in inner else "-") + parts[j] for j in range(1, len(parts))), REF_SPACE
    else:
        out = "-".join(("]" if j not in rs and j - 1 in rs else "") + p + ("[" if j not in rs and j + 1 in rs else "")
                       for j, p in enumerate(parts))
        ref = REF_EDGE
    lead, trail = glyph.startswith(LACUNA), glyph.endswith(LACUNA)
    return ("]" if lead and 0 not in rs else "") + out + ("[" if trail and len(parts) - 1 not in rs else ""), ref


# step H rows of R730's layer that step G3 removes or rewrites (record, the token before H), and the rows R731's step H
# writes on tokens G3 splits or joins: R730's 716 rows - 107 withheld - these 10 + those 8 = 607
H_ROWS_REWRITTEN_BY_G3 = [("HT24a", "*559"), ("KH85", "*304"), ("HT62+73", "*28B-TI"), ("HT93a", "O-TI"),
                          ("PKZa11", "A-DI-KI-TE-TE"), ("PKZa11", "RE"), ("PKZa16", "RE-JA"), ("KNZb35", "JA-DI-WI"),
                          ("KNZf31", "SI-SI-ZA-NE-*310"), ("PKZa8", "JA-SA-U-NA-KA-NA-SI")]
H_ROWS_NEW_FROM_G3 = [("KNZb35", "JA"), ("KNZb35", "DI"), ("KNZb35", "WI"), ("KNZf31", "SI"),
                      ("KNZf31", "SI-ZA-NE-*310"), ("PKZa8", "JA-SA"), ("PKZa8", "U-NA-KA-NA-SI"), ("PKZa16", "PU₂-RE-JA")]
# the real losses: step H's rows that keep a [?] inside a word (record, token index on the R731 layer)
INNER_LOSSES = [("KH94", 6), ("KNZc6", 6), ("KNZe44", 0), ("PE2", 5), ("PKZa12", 7), ("PKZa12", 9), ("PRZa1", 0),
                ("THEZb13", 2), ("TY2", 0)]

# ---------------------------------------------------------------------------- recorded, not applied
_YG = "against Younger"
_EVERY = "and every field of the record"
_BULLET = "; a bare bullet in Younger can also stand for an unread sign"
OPEN_VARIANTS = {
    # ---- R731-04, R731-05, R731-07, R731-09: with step G3's changes
    "PH(?)31a": [{"locus": "line .3 (token 14)", "baseline": "DIVIDER | NE",
                  "alternative": "a complex sign with a lost element: NE+[ ] (GORILA) or [ ]+NE (Younger)",
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R731: GORILA I 319 (tabular '.3 ]NE+[ ] 1', no divider) against Younger ('a.2 OVISf [' / "
                            "'a.3 •]+NE 1', a lost first element); both read no divider, and R731 drops the record's "
                            "divider; GORILA V 180 indexes the sign as ]24 (NE after a break), as the layer writes it",
                  "layer": {"step": "H", "reading": ["]NE"],
                            "note": "since R731 step G3 drops the record's divider and step H marks the break before NE; "
                                    "neither edition's lost element is written"}}],
    "HT62+73": [{"locus": "HT 73 line .2 (token 41)", "baseline": "1",
                 "alternative": "no numeral (GORILA I 117 prints none on HT 73.2)", "status": "OPEN_EDITION_VS_YOUNGER",
                 "source": "R731: GORILA I 117 (HT 73[+]62 .2: normalised ']· PA I KI[', tabular ']'' with only the "
                           "divider tick, no number; apparatus '.2 Trace à gauche') against Younger (HT 73 .2 '] 1 [' in "
                           "the number column) " + _EVERY}],
    "PKZa11": [{"locus": "faces a-b (token 2)", "baseline": "A-DI-KI-TE-TE | DIVIDER | DIVIDER | RE",
                "alternative": "A-DI-KI-TE-TE-[?]-[?]-DA (DA underdotted; GORILA's apparatus reads U, DU or KU for face "
                               "a's lost sign)",
                "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R731: GORILA IV 34 (face copy b '[·]-DA ·'; continuous copy 'TE TE-[· ·]-DA ·') and GORILA V "
                          "161 ('08-07-67-04-04-[..]-01', 01 underdotted; asterisked 10, 51, 81) against Younger ('b: "
                          "•]-RE'; 'probably RE (GORILA reads DA)') and the baseline",
                "layer": {"step": "G3", "reading": ["A-DI-KI-TE-TE-[?]-[?]-RE"],
                          "note": "R731 joins the group across the corner, as GORILA and Younger both read it (two lost "
                                  "signs, one on each face); the last sign stays the baseline's and Younger's RE"}}],
    "KH103": [{"locus": "line .2 (token 3)", "baseline": "OLE-JA",
               "alternative": "MI+JA (A548, which GORILA V p. XXIV draws ]7̣3̣+5̣7̣ from its only attestation, PH 3b.1)",
               "status": "OPEN_EDITION",
               "source": "R731: SigLA KH 103 occ 2 A548 (a logogram; SigLA also reads A548 at PH 3b) against the record "
                         "glyphs A302 AB057 (OLE with a syllabogram, as GORILA A 608-623); first edition (Vlasaki and "
                         "Godart) not consulted; no Younger file",
               "layer": {"step": "G3", "reading": ["OLE+JA"],
                         "note": "R731 joins the stored glyphs' labels with '+': a complex logogram on either reading"}}],
    "PEWs": [{"locus": "token 0", "baseline": "GRA-TI-E", "alternative": "GRA+TI | E", "status": "OPEN_EDITION",
              "source": "R731: Younger 'GRA+TI  E 1' (E set apart by a space, though Younger also spaces juxtaposed "
                        "complex signs, e.g. 'KI MA+RU[ {*546}', 'SA VINa {*522}'); first edition not consulted; not in "
                        "GORILA or SigLA",
              "layer": {"step": "G3", "reading": ["GRA+TI+E"], "note": "one token, the stored glyphs' labels joined by '+'"}}],
    # ---- R731-15: dividers only Younger prints
    "HT28b": [{"locus": "line .6 (token 33)", "baseline": "¹⁄₄ (E) alone",
               "alternative": "Younger's 'b.6 •' beside the fraction E: an unread logogram before E, as SigLA reads the "
                              "line, or a mark after E (GORILA I 52's drawing leaves no room before E)",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: Younger (HT 28 b.6 '•' in the logogram column, 'E' underlined in the fraction column) and "
                         "SigLA HT 28b (occ 27 unidentified logogram at the left edge, occ 28 A704 after it); against "
                         "GORILA I 52-53 (drawing: E at the left edge, an unread mark after it; normalised '.6 E[ ]', "
                         "tabular '.6 E[') " + _EVERY + "; GORILA V 71 rewrites the row ('E ?', '[·] ?') without "
                         "settling it"}],
    "KH12": [{"locus": "line .2 (token 14)", "baseline": "*516, no dividers",
              "alternative": "a word divider before and after *516 (Younger '• I+[?] {*516} •')" + _BULLET,
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: Younger (KH 12 .2); against GORILA III 40-41 (no divider in either copy; V 78 has no row "
                        "for KH 12) " + _EVERY}],
    "KHWc2066": [{"locus": "token 0", "baseline": "*516, no dividers",
                  "alternative": "a word divider before and after *516 (Younger)" + _BULLET,
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R731: Younger (KH Wc 2066 '• I+[?] {*516} •'); against GORILA III 139 (photograph and "
                            "facsimile: no dot or short stroke) and V 191 (A 516 at KH Wc 2066) " + _EVERY}],
    "KHWc2070": [{"locus": "token 0", "baseline": "*516, no dividers",
                  "alternative": "a word divider before and after *516 (Younger)" + _BULLET,
                  "status": "OPEN_EDITION_VS_YOUNGER",
                  "source": "R731: Younger (KH Wc 2070 '• I+[?] {*516} •'); against GORILA III 140 (photographs and "
                            "facsimile: face a shows the sign, two horizontal strokes and a short vertical stroke below "
                            "it at the break, which GORILA does not interpret; no dot) and V 191 (A 516 at KH Wc 2070a) "
                            + _EVERY}],
    "ZA1a": [{"locus": "line .1 (before token 0)", "baseline": "no divider",
              "alternative": "word divider (U+10101) before *516" + _BULLET, "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: Younger (ZA 1 a.1 '• I+[?] {*516} •'); against GORILA I 333 (both copies: a divider after "
                        "*516 only; V 76 corrects only ZA 1a.2) " + _EVERY}],
    "MI2": [{"locus": "line .4 (token 12)", "baseline": "KA",
             "alternative": "an unread sign between breaks (Younger '] • [' in the logogram column, the bullet underlined; "
                            "on MI 2 his bare bullet at .1, PU-•[, stands for an unread sign); perhaps an uncertain word "
                            "divider",
             "status": "OPEN_EDITION_VS_YOUNGER",
             "source": "R731: Younger (MI 2 .4, bullet underlined); against GORILA V 56-57 (drawing: the upper half of a "
                       "circled cross; ']KA[', KA underdotted, both copies), SigLA MI 2 (occ 5 ka) " + _EVERY}],
    "PH12a": [{"locus": "token 0 (the logogram group)", "baseline": "no divider",
               "alternative": "a word divider beside the logogram group (Younger 'a • *180-*339 VIR 10 [ L L', whose sign "
                              "order differs from the record's)" + _BULLET,
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: Younger (PH 12 a); against GORILA I 300-301 (the dot after HIDE in the normalised copy is "
                         "the numeral 10, which the tabular copy writes '10[' with no tick) " + _EVERY + ", which has "
                         "the 10"}],
    "HT123+124a": [{"locus": "line .8 (token 53)", "baseline": "*308 | DIVIDER",
                    "alternative": "divider erased (Younger '*308[[•]]')", "status": "OPEN_EDITION_VS_YOUNGER",
                    "source": "R731: Younger (HT 123+124 a.7-9); against GORILA I 211 (apparatus: the lower dot of an "
                              "erased ':' possibly left as a divider; tabular '*308 !') and V 74 (tick on row HT 123a.8), "
                              "which the record follows"}],
    # ---- R731-16: dividers only GORILA prints, and ZA 20's divider, which only Younger's ']•' supports
    "HT11b": [{"locus": "line .1 (after tokens 0 and 2)", "baseline": "no divider",
               "alternative": "word divider (U+10101) after ]DE-NU, uncertain in GORILA; GORILA also prints an uncertain "
                              "':' after RU-RA₂",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA I 23 (normalised copy; tabular '!' and ':' underdotted) and V 71 (row HT 11b.1 "
                         "corrects only ]DE-NU; the two ticks below belong to HT 12.1-2 and 12.3); against Younger (HT 11 "
                         "b.1 ']DE-NU' / 'RU-RA2') " + _EVERY}],
    "HT25b": [{"locus": "line .1 (token 2, the vestigia)", "baseline": "no divider",
               "alternative": "a word divider (U+10101) among the vestigia of line .1", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA V 71 (corrigenda, Tabulaire: a tick on row HT 25b.1, which GORILA I 45's tabular "
                         "copy gives as ']vest.['; I 44's drawing shows two short strokes at the broken top edge); "
                         "against Younger (HT 25 b.1 ']vest.[') " + _EVERY},
              {"locus": "line .3 (after token 9)", "baseline": "no divider",
               "alternative": "word divider (U+10101) between I-TI and VIR+[?]", "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA I 44 (drawing) and I 45 (normalised copy '.3 TI · VIR 28'); against GORILA I 45's "
                         "tabular copy (no tick), Younger ('WI-TE-RO • I-TI VIR 28') " + _EVERY + "; no corrigendum "
                         "adds it"}],
    "MA1a": [{"locus": "line .1 (after token 2)", "baseline": "no divider (token lists, parsedInscription)",
              "alternative": "word divider (U+10101) after *47 (the record's transcription has it)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA I 269 ('*47 ·' in both copies); against Younger (MA 1 a.1 'X I-DU-WI • *47') and "
                        "the token lists and parsedInscription"}],
    "MA1b": [{"locus": "line .1 (after token 2)", "baseline": "no divider (token lists, parsedInscription)",
              "alternative": "word divider (U+10101) after *47 (the record's transcription has it)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA I 269 ('*47 ·' in both copies); against Younger (MA 1 b.1 'A-MA • *47') and the "
                        "token lists and parsedInscription"}],
    "KH88": [{"locus": "line .2 (after token 7)", "baseline": "no divider",
              "alternative": "word divider (U+10101) after PU-DE (the transcription has it)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA V 41 (normalised copy '.2 NI 10 PU DE ·'; the tabular '.2-3 PU DE 8' lacks it); "
                        "against Younger (KH 88 '.2-3 PU-DE 8') and the token lists and parsedInscription (the "
                        "transcription has it)"}],
    "KN32b": [{"locus": "line .2 (after token 4)", "baseline": "no divider",
               "alternative": "word divider (U+10101) after ]SA-PU (the transcription has it)",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA I 265 (normalised '.2 ]-SA PU · PA'; tabular '.2 ]-SA PU '', with PA[ on the next "
                         "row); against Younger (KN 32 b.2 ']-SA-PU' / 'PA[') and the token lists and parsedInscription "
                         "(the transcription has it)"}],
    "ZA20": [{"locus": "line .2 (token 5)", "baseline": "DIVIDER before 4",
              "alternative": "no divider: ]4 after a break (traces of three signs after MI)",
              "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA III 192-193 (normalised '.2 SE[ ]MI[ ]4 SI TE TU 1'; tabular ']4' in the number "
                        "column, no divider; apparatus 'Traces de trois signes après MI'); against Younger (']•' in the "
                        "logogram column before 4) " + _EVERY + "; Younger's ']•' stands before the number in his "
                        "logogram column and may be one of GORILA's traces, the unread sign that 4 counts. Then both "
                        "editions read a sign, not a divider, and the entry becomes a correction in HT 29's class"}],
    # ---- R731-17: HT 43.2
    "HT43": [{"locus": "line .2 (tokens 4-6)", "baseline": "I | DIVIDER | GRA+PA",
              "alternative": "I+GRA+PA (A 517, one complex sign; no divider)", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA I 82 (drawing: a dot after the second I, beyond a crack), GORILA I 83 (normalised "
                        "copy: nothing between the second I and GRA+PA; tabular copy I ⌞'⌟ GRA+PA, a tick inside half "
                        "brackets; apparatus: a divider after the second I or the prolonged horizontal bar of the sign), "
                        "GORILA V 72 (corrigendum: the row redrawn I ⌞ ⌟ GRA+PA, the half brackets empty), GORILA V p. "
                        "XXIV, 191 and 274 (A 517 '28''120+03' at HT 43.2, as at HT 93a and HT 120, which the layer "
                        "writes I+GRA+PA) and SigLA HT 43 (occ 7 A517); against Younger ('• I • GRA+PA {*574}'; '• I "
                        "GRA+PA' at HT 93a and HT 120) " + _EVERY},
             {"locus": "line .2 (token 7)", "baseline": "5", "alternative": "6 (6̣[)", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: GORILA V 72 (corrigendum to HT 43.1-2: 6̣[ in both copies, where GORILA I 83 prints 5̣[); "
                        "against Younger ('5 [', the 5 underlined) " + _EVERY}],
    # ---- R731-18: KN Zb 40
    "KNZb40": [{"locus": "lines .1-.2 (tokens 0-2)", "baseline": "A-PA-KI | U-NA-A",
                "alternative": "A-PA-KI-U-NA-A (one sign group across lines .1-.2)", "status": "OPEN_EDITION_VS_YOUNGER",
                "source": "R731: GORILA V 168 ('08-03-67-10-06-08', KN Zb 40.1-2; GORILA IV 83's copies set the lines "
                          "apart with no divider); against Younger ('.1: A-PA-KI', '.2: U-NA-A') and SigLA KN Zb 40 (two "
                          "words)"}],
    # ---- R731-05: HT W 231c, whose only edition's bare bullet may also be an unread sign
    "HTW231c": [{"locus": "token 1", "baseline": "DIVIDER", "alternative": "an unread sign ([?]), as step A read it",
                 "status": "OPEN_EDITION",
                 "source": "R731: Younger HT154N.html (after Raison-Pope 1994, 149) prints ']•[', a bare bullet between "
                           "breaks; he writes a divider so, but also a sign he could not read (MI 2 '.1 PU-•[', IO Za 2 "
                           "'I-•-•['). HT W 231 is not in GORILA (V 87: 'HT 162-1000 vacantes'), and the first edition was "
                           "not read; the layer follows the record's fields, which have a divider"}],
    # ---- R731-19: IO Za 2 .2, HT 34, HT 140 .2
    "IOZa2": [{"locus": "line .2 (token 15)", "baseline": "I | DIVIDER", "alternative": "I-DA[ (GORILA I DA -[)",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA V 19 (continuous copy .2 … I DA -[; face b.2 ends I, face c.2 DA -[) and V 188 "
                         "(28-01-[ at IO Za 2b-c.2) against Younger (.2 … I-•-•[: two illegible signs; 'GORILA reads DA, "
                         "but it could be something else')",
               "layer": {"step": "A", "reading": ["I-[?]"],
                         "note": "step A writes the baseline I | DIVIDER as I and one illegible sign; GORILA reads DA "
                                 "there and Younger an illegible sign, and both continue the word into a break (GORILA's "
                                 "'-[', which V 137 counts as a sign; Younger a second illegible sign, then '['), which "
                                 "transliteratedWords does not show"}}],
    "HT34": [{"locus": "line .1 (token 2)", "baseline": "SI-*516",
              "alternative": "SI[ ]*516 (a lacuna between SI and I+[?])", "status": "OPEN_EDITION_VS_YOUNGER",
              "source": "R731: Younger SI[ ]I+[?] {*516} (logogram column) against GORILA I 64 (hatched damage between SI "
                        "and I), I 65 (SI⌞ ⌟I+[?] in both copies, no sign read), V 72 (the tabular row redrawn closed "
                        "up), V 191 and 208 (41-̣28+[?]: two signs, the hyphen between them underdotted in both entries "
                        "and in V 191's drawn group) and SigLA HT 34 (occ 4 SI, occ 5 A516)"}],
    "HT140": [{"locus": "line .2 (token 18)", "baseline": "*86-SI-*118-KA",
               "alternative": "[?]-SI-*118 | KA (a lost first sign; KA apart, with the numeral 3)",
               "status": "OPEN_EDITION_VS_YOUNGER",
               "source": "R731: GORILA I 237 (*8̣6̣ SỊ *118 KA 3 in both copies) and V 271 (8̣6̣-4̣1̣-118-77, one sign group "
                         "at HT 140.2) against Younger's own reading (U-*34-SI • [•]-SI-*118 | KA 3; no part of *86 seen, "
                         "SI two-thirds lost)"}],
}
# inherited variants whose 'layer' reading or locus R731 moves. Each matches exactly one inherited variant (its locus,
# source prefix and, where given, its 'layer' reading), which has no 'note' yet; 'pop' removes its 'layer' entry; 'check'
# names the layer's tokens the note points at; 'held' is step H's withheld mark the note relies on.
LAYER_UPDATES = [
    {"record": "HT27b", "match": {"locus": "line .6 (tokens 34-36)", "source_prefix": "R730:", "layer_reading": "]GRA"},
     "pop": "layer", "held": {"token": 36, "label": "GRA", "mark": "]GRA"}, "check": {34: "VIN", 35: DIVIDER, 36: "GRA"},
     "note": "R731: step H marks syllabic tokens only; at tokens 34-36 the layer reads the baseline's VIN | DIVIDER | GRA "
             "(step G2 restored the divider and GRA; step A never changed VIN), and the lacuna before GRA stays in the "
             "glyph field, as the one after VIN does"},
    {"record": "HT33", "match": {"locus": "line .2 (token 4)", "source_prefix": "R730:"}, "check": {7: "QA2+[?]+RE+PU"},
     "note": "R731: since step G3 adds the traces and the divider GORILA I 63 and Younger print at the start of line .1, "
             "the token is token 7"},
    {"record": "HT24a", "match": {"locus": "lines .1, .4, .5 (after tokens 0, 15, 18)", "source_prefix": "R730:"},
     "check": {0: "KU-PA₃-RI-JA", 14: "PA-SA-RI-JA", 17: "RU-I-KO"},
     "note": "R731: since step G3 writes KI and the monogram as one token (A 546), the three places are after tokens 0, 14 "
             "and 17"},
]
# R729's six resolved variants: the translatedWords text (R731-20), in R730's KN Za 10 wording. Guards: each resolution
# is found exactly once by its decision id, with round R729; its old text starts 'still '; the new glosses are the
# layer's at the reading's tokens
RESOLUTION_UPDATES = {
    "HT107": {"decision": "R617-HT107", "translatedWords": "in step since R731's step T: '86' for 86"},
    "HT127b": {"decision": "R617-HT127B", "translatedWords": "in step since R731's step T: '292' for 292"},
    "HT131b": {"decision": "R617-HT131B", "translatedWords": "in step since R731's step T: '452' for 452; '¹⁄₂' for ¹⁄₂"},
    "HT67": {"decision": "R617-HT67", "translatedWords": "in step since R731's step T: '420' for 420"},
    "HT94b": {"decision": "R635-HT94B",
              "translatedWords": "in step since R731's step T: 'RA-[?]-DE-ME-TE' for RA-[?]-DE-ME-TE"},
    "TY2": {"decision": "R617-TY2", "translatedWords": "in step since R731's step T: '84' for 84"},
}
FLAGS = {"KNZg57a": ["reading_unverified: face A's signs are lineara.xyz's own; Kanta, Nakassis, Palaima and Perna 2024 "
                     "(37-39) describe the face (at least ten vases, six amphorae, some with a syllabogram in ligature, "
                     "vas+PA, vas+RU; a rhyton and a tripod without one) but print no sign-by-sign reading; token 0's "
                     "label *401+RU (the site's label of A651) contradicts its glyph A652 (401VAS+RA), and token 1 labels "
                     "the same glyph *652"]}
# GORILA V's numbers for the complex-sign tokens R731 writes, whose labels do not write them (layer token indices); for
# HT 24a they supersede R729's (GORILA V 266)
GORILA_NUMBERS = {"source": "GORILA V pp. XXIV-XXVII, 266 and its index (pp. 143-315)",
                  "KH85": {"token 12 (.3)": "A 633"},
                  "HT24a": {"token 1 (.1)": "A 546", "token 5 (.2)": "A 561", "token 11 (.3)": "A 561",
                            "token 15 (.4)": "A 561", "token 18 (.5)": "A 560"}}

# where the layer and PR #14's build differ on purpose, the conventions R731 applies, what it supersedes, and leads; the
# census needs every record whose text differs from the build to be listed in R729's, R730's or R731's NOTES or to carry
# an R728-R731 open variant. The records of steps T and G3 that equal the build again (step H's marks set aside) are
# left out of 'R731 vs PR #14': the four numerals step T glosses as the build does, and HT W 231c, which step G3 returns
# to the baseline.
T_G3_EQUAL_TO_BUILD = ["HT107", "HT131b", "HT67", "HTW231c", "TY2"]
NOTES = {
    "R731 vs PR #14": {
        "records": sorted((set(GLOSSES) | set(TEXT)) - set(T_G3_EQUAL_TO_BUILD)),
        "note": "since R731 the layer differs on purpose from PR #14's build in step T's and step G3's records (step H's "
                "marks set aside): T re-aligns translatedWords by R730's rules, where the build writes its own readings "
                "(it keeps step A's dividers, marks erased text [[ ]], reads MA 4b as 137 and ZA Wc 2 as three tokens, "
                "and writes the new labels), and G3's corrections are not in the build. HT 107, HT 131b, HT 67 and TY 2 "
                "equal the build after step T (on R730's layer they differed only in translatedWords), and HT W 231c "
                "equals the baseline and the build again after step G3"},
    "divider census": {
        "records": ["HT11b", "HT123+124a", "HT123+124b", "HT128a", "HT25b", "HT28b", "HT29", "HT33", "HT37", "HT43",
                    "HT62+73", "HT93a", "HTW231c", "HTZd157+156", "KH12", "KH88", "KHWc2066", "KHWc2070", "KN32b",
                    "MA1a", "MA1b", "MI2", "PH(?)31a", "PH12a", "PH1a", "PKZa12", "ZA1a", "ZA20", "ZAZb3"],
        "note": "R731 compared Younger's dividers with the layer in the 1643 records that align with a Younger reading "
                "(420 junctions with a divider-like item on either side) and read GORILA V 70-80's corrigenda ticks (50 "
                "ticks on 48 rows); GORILA's normalised copies were not censused one by one. The rule: a correction "
                "where GORILA and Younger agree against the record (R731-02 restores 7 list dividers in 6 records, plus "
                "the transcription-only divider of HT 123+124b b.3; R731-03 moves PK Za 12's dividers and removes HT "
                "37's doubled one; R731-04 writes as a lost sign or a lost element the dividers at HT 29, PH 1a, HT "
                "62+73.3, HT 93a and PH(?)31a that step A missed; R731-05 restores the dividers step A read as signs at "
                "HT 73.2 and HT W 231c); an open variant where they disagree (R731-15, R731-16, R731-17); a note where "
                "a post-GORILA record rests on Younger alone. A dot in GORILA's normalised copies can be a numeral "
                "(PH 12a's 10: those copies draw tens as dots), so it is not read as a divider without the tabular "
                "copy. A bare bullet in Younger is not always a divider: he also writes a present but unread sign as a "
                "bare bullet (MI 2 '.1 PU-•[', IO Za 2 'I-•-•[', IO Za 11 '.b … I-NA-I-DA-•[', SY Zb 7 "
                "'•-RA-KI-•-NI-SE', ARKH 4 'A-[•]-•-JU') and underlines uncertain dividers and uncertain signs alike, so "
                "a lone bullet in his logogram column (HT 28b.6, MI 2.4, ZA 20.2) may be an unread sign. Younger "
                "brackets *516 with bullets in all four of KH 12, KH Wc 2066, KH Wc 2070 and ZA 1a, as he does at HT "
                "96b.2, HT 118.1 and ZA 11a.1, where GORILA prints both dividers too (I 157, I 201, III 173); at HT "
                "34.1, HT 154.1 and ZA 11b.1 both editions have a divider after it only. In those four records GORILA "
                "prints none before *516, and one after it only at ZA 1a.1. The variants record his reading; they do "
                "not settle it"},
    "cross-face census": {
        "records": ["PKZa16", "PKZa11", "KNZb40", "KNWc26", "PHWc37", "PHWc39", "PHWc40", "IOZa2", "KOZa1", "HTWc3014"],
        "note": "R731 read GORILA V's index entries for sign groups across faces or a corner (86 entries at 16 loci in 10 "
                "records, each on the page), the layer's face boundaries (120 in 76 records; 63 places in 50 records "
                "where signs meet with no divider) and Younger's continuations (141 hyphen or bracket rows; 9 real "
                "continuations in 7 records). R730-12's corner rule joins PK Za 16's PU₂-RE-JA[ and PK Za 11's "
                "A-DI-KI-TE-TE-[?]-[?]-RE (R731-06, R731-07). KN Wc 26's RU-JA-NI-PI across faces a-b is only GORILA's "
                "asterisked apparatus reading (the main reading, V 182 and II 85, Younger and SigLA have RU-JA | NI-PI): "
                "kept, as are 16 places that the sources read as two groups. KN Zb 40's A-PA-KI-U-NA-A (GORILA V 168) "
                "runs across a line break on a pithoid jar, not a face: an open variant (R731-18). Already one token: "
                "IO Za 2 (four groups), KO Za 1 (two), HT Wc 3014, PK Za 12 and R730's five corner joins; R730's PH Wc "
                "37, 39 and 40 stay open variants. GORILA V's sign groups across lines ('.1-2' loci) were not censused; "
                "KN Zb 40 and HT 25b.3 are recorded because they were examined"},
    "complex signs": {
        "records": ["KH85", "HT24a", "HT43", "HT27b", "KH7a", "KH103", "PEWs", "PEWy5"],
        "note": "a GORILA complex sign is one '+' token unless a divider printed by the copies stands between its parts, "
                "or GORILA and Younger disagree, in which case the record's tokens stay with an open variant: HT 43's A "
                "517 (R731), and R730's HT 27b .6 A 597 (tokens 34-36; GORILA I 51 prints nothing between VIN and GRA, "
                "Younger restores a divider; V 274 'HT 27b.2.6') and KH 7a's A 641. HT 27b .2's A 597 and A 590 stay "
                "apart because GORILA I 51 and Younger print the dividers and V 274/277 draw them; KH 85's A 633 "
                "(*304+CYP) and HT 24a's A 546 (KI+*559) are one token. The census of GORILA V's 443 printed "
                "attestations found these 7 split (HT 43 A 517, HT 24a A 546, HT 27b A 590 and A 597 twice, KH 85 A "
                "633, KH 7a A 641); 852 machine attestations add none. A logogram with a syllabic adjunct is a complex "
                "logogram, not a word, also where GORILA does not number it (post-GORILA KH 103 OLE+JA and OLE+TA, PE "
                "Ws GRA+TI+E, PE Wy 5 OLE+*307; GORILA V's A 608-623 are OLE with a sign). Labels join the stored "
                "glyphs' labels with '+', as R730 decided. This supersedes R730's NOTES['complex signs'] list of the "
                "complex signs that stayed separate tokens"},
    "step H": {
        "records": ["IOZa2", "IOZa9", "IOZa14", "IOZa15", "IOZa16", "SYZa3", "SYZa8", "TLZa1", "ZA11a", "PH15b",
                    "PH17a", "PH26"],
        "note": "R731 revises step H behind build(with_r731) (the user's decisions 1, 2 and 5 of 2026-10-18). (a) The wide "
                "line: a token is marked only if every part of a multi-sign token is one of lineara.xyz's 59 syllabic "
                "values or a sign written by number, or a single token is a syllabic value other than NI, or one of "
                "three signs written by number that GORILA prints inside a broken sign group (PH 15b *357, GORILA I 305; "
                "PH 17a *359, I 307; PH 26 *314, I 313). Every other token keeps its damage in the glyph field only, as "
                "CYP, VIN, OLIV, numerals and fractions always did; GORILA V pp. XVIII-XIX declines to classify signs by "
                "function, so the line is a convention. On the R731 build 107 of R730's rows are withheld (NI 27, GRA "
                "15, OLE 14, *22F 7, *131C 5, *559 2, *21F 2, *21M 2, *118, *556, *557 and *801 one each, A 301-371 "
                "standing alone 27, *188, *86; 109 on R730's layer, where KH 85's ]*304[ and HT 24a's *559[ still stood "
                "alone), and step H writes 607 rows (716 on R730's layer, less the 107, less 10 rows on tokens step G3 "
                "removes or rewrites, plus 8 on the tokens it splits or joins). (b) Restored signs at an inner "
                "restoration edge are written with edge brackets, as Younger and GORILA V's index write them (12 tokens "
                "in 9 records): JA-SA-SA-RA[-ME and U-NA-KA-NA-]SI[ (IO Za 2), JA-SA-SA[-RA-ME and U-NA-KA[-NA-SI (IO Za "
                "9), SI-]RU-TE (IO Za 14), SI-RU[-TE (IO Za 15, TL Za 1), U-NA-RU-KA[-NA-SI (IO Za 16), "
                "A-TA-I-*301-WA[-JA (SY Za 3), A-TA-]I-*301-WA-JA (SY Za 8), I-PI-]NA-MA (TL Za 1); ZA 11a's damaged "
                "space between two read signs is '[-]' (DI-DI-KO-RA-ME[-]TA₂). GORILA V's index includes the restored "
                "signs only in IO Za 2's two groups and IO Za 9's U-NA-KA[-NA-SI: it indexes IO Za 9's first group "
                "without them ('57-31-31['), TL Za 1's entries restore nothing (the restorations there are Younger's), V "
                "231 omits SY Za 3, and IO Za 16 and SY Za 8 rest on Younger alone. Marks are written per token, and a "
                "bracket's scope ends with its token: SY Za 3's bracket opened in token 0 does not close in the token "
                "lists, which lack Younger's ]•-•-• and [•] TE. No filter, lexicon or R727 input moves with the "
                "notation; the sign reader's scorer, which stripped only a token's edge brackets, strips a leading ']' "
                "and a trailing '[' on each part since R731, so these tokens keep their 57 gold signs (none of the nine "
                "records is a held-out document). (c) The 9 real inner losses keep [?] (KH 94, KN Zc 6, "
                "KN Ze 44, PE 2, PK Za 12 at tokens 7 and 9, PR Za 1, THE Zb 13, TY 2). PK Za 11's two lost signs are "
                "written [?]-[?] (A-DI-KI-TE-TE-[?]-[?]-RE; step G3, decision 5). Elsewhere step H writes one [?] per "
                "glyph-field lacuna and step A one per detection, and such a [?] may stand for more than one sign: THE "
                "Zb 13, two signs in the first edition's distortion; PK Za 12, Younger '2?'; ARKH 4a and IO Za 11, see "
                "the leads. KN Zc 6's [?] is GORILA's s.8, one sign, with s.7 read as U after Younger (GORILA IV 121). "
                "The glyph field's double lacuna stands for one lost sign in step A's merges (IO Za 11, KN Za 10) and "
                "for two at PK Za 11; the labels tell them apart. The three tokens whose inner [?] joined "
                "fragments the editions print apart are written apart by step G3 (KN Zb 35, KN Zf 31, PK Za 8). This "
                "supersedes R730's NOTES['step H'], which named the old forms and said that the sign reader scores TY "
                "3a's OLE[: it scores OLE because its own sign test passes OLE, with or without the bracket"},
    "translatedWords": {
        "records": ["HT68", "ZAWc2", "KH85", "HT24a", "HT12", "HT132", "HTZd155", "HTZd157+156", "PH3a", "KH103", "PEWs",
                    "PEWy5"],
        "note": "since R731 every record has its three token lists in step (the same length, dividers and line breaks at "
                "the same indices): step T re-aligns translatedWords in 60 records (72 edits) by R730's rules (a merged "
                "word takes its label; a word with a lost sign keeps its gloss; a divider read as a sign takes '[?]'; "
                "the glosses of removed text and step A's divider glosses go; a gloss follows a reading an earlier step "
                "adopted: the numerals, erasures inside a token, PK Zg 22's 'wine'). By the user's decisions of "
                "2026-10-18 relabelled tokens keep the site's gloss (decision 4: step C's five records HT 12, HT 132, HT "
                "Zd 155, HT Zd 157+156 and PH 3a, G's and G2's relabels, and R731's KH 103 OLE-JA and OLE-TA, PE Ws "
                "GRA-TI-E and PE Wy 5 OLE-*307), and HT 68's [?]-JU and ZA Wc 2's A-TI-KA-A-DU-KO-[?] take their labels "
                "(decision 6: the site's 'flour' glossed HT 68's JU as a logogram, and its two copies of ZA Wc 2 "
                "re-asserted the contested MI). Joins take the site's gloss of the pair: KH 85 '*304-CYP' (as at KH "
                "13), HT 24a 'KI-MA-RU' (the baseline token's gloss); a word joined across a corner keeps its first "
                "part's (PK Za 16 PU₂, PK Za 11 'from Dikte'); fragments written apart take the site's glosses of the "
                "parts. This supersedes R729's NOTES 'translatedWords' and the translatedWords clauses of its 'erasures' "
                "and 'ZAWc2', and R730's NOTES 'translatedWords' and the closing clause of its 'step A'. No script run on "
                "the current corpus names the field (R730's adoption census)"},
    "R709 part A (R731)": {
        "records": ["HT62+73", "HT79+83", "HTW231c", "HT29", "PH1a", "HT93a", "PH(?)31a", "IOZa11", "PLZf1"],
        "note": "R730's NOTES['R709 part A'] said that HT 62+73, HT 79+83 and HT W 231c have no Younger file; they do "
                "(HT62[+]73.html, HT79[+]83.html, HT154N.html). At HT 73.2 both editions print a divider where step A "
                "wrote [?] (GORILA I 117's dot and tick; Younger's unbracketed bullet set apart): step G3 undoes it, as "
                "R730 undid HT 27b and HT 140. At HT W 231c Younger, its only edition (GORILA does not include it: GORILA "
                "V 87's concordance has HT 162-1000 vacant, and its Haghia Triada series ends with HT (?) Wc 3022 on V "
                "104), prints ']•[', a bullet between breaks attached to no word, where every field of the record has a "
                "divider: step G3 undoes it too (the lead's ruling in R731), and the record equals the baseline again; a "
                "bare bullet in Younger can also be an unread sign. HT 79+83's TU-[?] stays: Younger ']TU-[•] 3' and "
                "GORILA I 127 ']TU-[·] 3' attach the lost sign to TU. Step A also missed five dividers that render a "
                "lost sign or a lost element: four of them (HT 29, PH 1a, HT 62+73.3, HT 93a) because step A reads "
                "parsedInscription only, where the lacunae around the divider are incomplete; PH(?)31a's divider opens "
                "a line, so neither glyph string has LACUNA DIVIDER LACUNA. Step G3 writes them (R731-04). Two of its "
                "compositions lost a [?] (IO Za 11, PL Zf 1; R731-12). R709 and step A stay as they are (pinned)"},
    "HT 24a": {
        "records": ["HT24a"],
        "note": "since R731 the layer writes KI and the MA+RU monogram as one token, KI+*559 (GORILA V's A 546; the "
                "user's decision of 2026-10-18), glossed 'KI-MA-RU'. R729's NOTES['HT24a'] (KI kept apart) and its "
                "GORILA_NUMBERS['HT24a'], R729's NOTES['MA+RU labels'] where it lists HT 24a's glosses, and R730's "
                "NOTES['HT 24a'] are superseded; R731's GORILA_NUMBERS give the indices on the new layer. The three "
                "dividers only GORILA prints stay R730's open variant (after tokens 0, 14 and 17 now)"},
    "KH 103, PE Ws, PE Wy 5": {
        "records": ["KH103", "PEWs", "PEWy5"],
        "note": "all three records are post-GORILA, and their first editions are not held locally: R731-09 writes the "
                "stored glyphs' labels joined by '+' (OLE+JA, OLE+TA, GRA+TI+E, OLE+*307), as a logogram with an "
                "adjunct, and records SigLA's A548 (KH 103) and Younger's spacing (PE Ws) as open variants"},
    "underdots": {
        "records": [],
        "note": "the layer encodes no underdots. GORILA's underdotted readings that R731 adopts or records carry no mark: "
                "adopted, PK Za 16's PU₂ and JA, HT 24a's KI, HT 128a's divider (an underdotted stroke in GORILA I 221's "
                "tabular copy); recorded as open variants, PK Za 11's DA, HT 43's 6, KH 103's A 548 and HT 34's hyphen "
                "between SI and I+[?] (GORILA V 191 and 208)"},
    "superseded": {
        "records": [],
        "note": "R731's notes supersede, where R731 changes what they describe: R730's NOTES 'leads', 'complex signs', "
                "'step H', 'translatedWords', 'R709 part A', 'HT 24a', the closing translatedWords clause of 'step A', "
                "and 'step A' for HT W 231c and HT 73.2, where step G3 undoes step A; R729's NOTES 'HT24a', 'MA+RU "
                "labels' (HT 24a's glosses), 'translatedWords' and the translatedWords clauses of 'erasures' and "
                "'ZAWc2'; R729's GORILA_NUMBERS['HT24a']. The R729 and R730 modules stay pinned and unedited; R729's and "
                "R730's errata modules read R710's build() and must not be re-run after R731"},
    "leads": {
        "records": [],
        "note": "not R731's (no text change): IO Za 11's missing leading ']' (its glyph starts with a lacuna and Younger "
                "prints ']-NA-', but step H skips tokens that already carry [?]) and Younger's three lost signs after "
                "DA-DA (the token writes one); PL Zf 1's first lost sign, shown twice after R731-12 (the bare lacuna "
                "token 12 and the [?] of [?]-I-[?]): the site writes a lost sign as LACUNA DIVIDER LACUNA, and where a "
                "lacuna is its own token step A's [?] stands beside it, in twelve records of the layer (HT 72, HT 95b, "
                "HT 128b, KH 91, KN 22c, KN Wc 43, KN Za 18, PK Za 11, PL Zf 1, TY 3a, ZA 9, ZA 22), so no fix within "
                "one record is clean (a fields round); HT Zd 155, 156 and 157's I-shaped sign, which GORILA V 80 "
                "calls perhaps punctuation ('I p.-ê. (signe de) ponctuation'; for HT Zd 156 '[ et T p.-ê. signes de "
                "ponctuation'), which bears on the *319 lead and on step C's *904 -> *319 relabels there (GORILA V 180 "
                "also indexes NE at HT Zd 156); HT Zd 157+156's *319 at tokens 1 and 4, where Younger and the record's "
                "own transcription read NE (GORILA IV 132-135), with Younger's word-final -*319 and the unread stroke "
                "before the initial divider; TL Za 1 token 8's SI (GORILA SI[ underdotted, Younger [SI); PR Za 1 token "
                "4's *802, which GORILA IV 48 and Younger read RA; HT 49a.6's *370, where GORILA V 72 and Younger read a "
                "lost sign; Younger's OVISf and CAPm against *22F and *21M (7 records); TY 2's *309 complex-sign "
                "readings; ARKH 4a's A-[ ]-JU, a gap of unknown length (GORILA III 13) where step A writes one [?]; THE "
                "Zb 13's [[•-•-04]] (the first edition's two signs and TE, erased by the distortion; Karnava and "
                "Nikolakopoulou 2005) against the layer's live TE; KH 99's erased last sign; KAM Zb 1's 'NU-RO • - • - •' "
                "and SY Za 3's [•] TE (post-GORILA, Younger alone); "
                "glyph-string-only errors for a fields round (HT 115b's transcription '~|~', HT 61's extra transcription "
                "line, HT 28b b.1-2's divider placement, PK Za 12's parsedInscription numeral 1 and its transcription's "
                "RU for SI, the KH 13 and KH 85 transcriptions without A303, KH 83's A650 in the transcription); the "
                "dividers that only GORILA's normalised copies print and GORILA V's sign groups across lines, not "
                "censused; the 'PK Zb ?' record, which conflates two documents, and SAM Wa 1, a Hieroglyphic seal "
                "impression split as JA-SA | SA-RA (records hygiene). The reader-movement claims of the step H "
                "investigation (R558, R533, R459, R397, R712's sources, R713's R476 and R479) rest on a function-level "
                "census and are settled by the adoption's re-runs"},
}
# the build's other changes to step G3's records, which are not readings (GORILA links)
_OUTSIDE = {
    "KH85": ["papers/GORILA-Vol3.pdf#page=122", "papers/GORILA-Vol3.pdf#page=123"],
    "KNZb35": ["papers/GORILA-Vol4.pdf#page=122", "papers/GORILA-Vol4.pdf#page=123"],
    "KNZf31": ["papers/GORILA-Vol4.pdf#page=196", "papers/GORILA-Vol4.pdf#page=197"],
    "PKZa11": ["papers/GORILA-Vol4.pdf#page=74", "papers/GORILA-Vol4.pdf#page=75"],
    "PKZa12": ["papers/GORILA-Vol4.pdf#page=78", "papers/GORILA-Vol4.pdf#page=79"],
    "PKZa16": ["papers/GORILA-Vol4.pdf#page=84", "papers/GORILA-Vol4.pdf#page=85"],
    "PLZf1": ["papers/GORILA-Vol4.pdf#page=203", "papers/GORILA-Vol4.pdf#page=204"],
    "ZAZb3": ["papers/GORILA-Vol4.pdf#page=154", "papers/GORILA-Vol4.pdf#page=155"],
}
OUTSIDE = {rid: {"imageRightsURL": v} for rid, v in sorted(_OUTSIDE.items())}
# withheld step H marks whose place in Younger's logogram column the step H census did not match automatically, read
# by hand in his files (the census found no file for THE fr. 2, fr. 3 and tablet 6, and looked for HT 154a and HT 154e
# in HT154.html; their readings are in HT154A.html and HT154E.html)
YOUNGER_BY_HAND = {("KH6", "*21M"): "logogram (CAPm; read by hand)",
                   ("PH13b", "*356"): "logogram (']*356' in the logogram cell of the raw HTML; read by hand)",
                   ("THEfr.2", "OLE"): "logogram (THEsmalltabletfragment2.html: ']OLE[' and '*303=OLE', no table; read "
                                       "by hand)",
                   ("THEfr.3", "OLE"): "logogram (THEsmalltabletfragment3.html: ']OLE[' and '*303 or *302=OLE', no "
                                       "table; read by hand)",
                   ("THEtab.6", "*801"): "logogram (THEtablet6.html: a.2 ']TELA+SE' in the logogram column, before "
                                         "']200['; read by hand)",
                   ("HT154a", "GRA"): "logogram (HT154A.html: .2 ']GRA[' in the logogram column; read by hand)",
                   ("HT154e", "NI"): "logogram (HT154E.html: ']FIC' in the logogram column, before '14['; read by hand)"}
# withheld marks for which Younger has no table: HT 116a (HT116.html holds its header only; the OLE precedes the
# numeral 5)
YOUNGER_NO_TABLE = {("HT116a", "OLE"): "no table (HT116.html holds its header only; OLE precedes the numeral 5)"}
# the censuses behind R731's changes, as the investigations reported them (inputs not committed)
CENSUS_SUMMARY = {
    "dividers_younger": {"records_aligned": 1643, "no_younger_file_found": 70, "file_without_reading": 8,
                         "junctions": 420, "clean_matches": 368, "younger_only": 24, "layer_only": 8,
                         "step_a_lost_sign": 8,
                         "younger_only_classes": {"CORRECTION": 7, "OPEN_VARIANT": 7, "NOTE": 2, "NONE": 5},
                         "layer_only_classes": {"CORRECTION": 7, "OPEN_VARIANT": 2, "NOTE": 1, "NONE": 1}},
    "dividers_corrigenda": {"ticks": 50, "rows": 48, "already_present": 41, "open_variant": 6, "correction": 2,
                            "note": 1, "extra_rows_not_ticks": 6},
    "cross_face": {"gorila_index_entries": 86, "loci": 16, "records": 10, "layer_boundaries": 120,
                   "layer_boundary_records": 76, "places_without_divider": 63, "younger_rows": 141,
                   "younger_real_continuations": 9, "joined": ["PKZa16", "PKZa11"], "open_variants": ["PKZa11", "KNZb40"]},
    "complex_signs": {"printed_attestations": 443, "one_plus_token": 389, "own_label": 20, "sign_group": 1,
                      "two_tokens_by_design": 15, "not_in_layer": 13, "split": 7, "machine_attestations": 852,
                      "hyphen_tokens_with_logograms": 15, "passing_the_sign_test": 4},
    "step_h_inner": {"r730_rows": 24, "restored": 12, "restored_records": 9, "lost_sign": 12, "real_losses": 9,
                     "merged_tokens": 3, "tokens_with_inner_lacuna": 44},
    "source": "R731's investigations and synthesis (local inputs, not committed), with the sceptics' corrections",
}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _check_tables() -> None:
    for rid, spec in GLOSSES.items():
        if set(spec) != {"after_steps", "rule", "edits"} or not spec["rule"] or not spec["edits"]:
            raise AssertionError(f"T {rid}: an entry names after_steps, rule and edits")
        if not set(spec["after_steps"]) <= {"A", "B", "E"}:
            raise AssertionError(f"T {rid}: step T re-aligns records of steps A, B and E only")
        idx = [e[2] for e in spec["edits"]]
        if idx != sorted(idx, reverse=True):
            raise AssertionError(f"T {rid}: the edits are not in descending order of index")
        for kind, fields, i, before, after in spec["edits"]:
            if fields != TR or not before or any(len(t) != 1 for t in before + after):
                raise AssertionError(f"T {rid}: an edit replaces nothing or names a field other than translatedWords")
    if set(RELABELS_KEEP_SITE_GLOSS) & set(GLOSSES):
        raise AssertionError("a record that keeps the site's gloss has a step T edit")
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
        if not set(spec["after_steps"]) <= {"A", "B", "B2", "C", "E", "G", "G2", "T"}:
            raise AssertionError(f"{rid}: unknown earlier step")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if set(v) - {"locus", "baseline", "alternative", "status", "source", "layer"} or not v["source"].startswith(
                    "R731:"):
                raise AssertionError(f"{rid}: an open variant has unknown keys or no 'R731:' source")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for u in LAYER_UPDATES:
        if set(u) - {"record", "match", "pop", "held", "check", "note"} or not u["note"].startswith("R731:"):
            raise AssertionError(f"{u['record']}: a layer update has unknown keys or no 'R731:' note")
    for rid, u in RESOLUTION_UPDATES.items():
        if set(u) != {"decision", "translatedWords"} or not u["translatedWords"].startswith("in step since R731's step T"):
            raise AssertionError(f"{rid}: a resolution update has unknown keys")
    for rid, spec in RESTORED_SIGNS.items():
        for i, (tok, restored) in spec.items():
            if not isinstance(i, int) or any(not 0 <= j < len(tok.split("-")) for j in restored):
                raise AssertionError(f"{rid}: a restored sign lies outside its token")
    if len(SYLLABOGRAMS) != 59 or set(WORD_FRAGMENTS) != set(WORD_FRAGMENT_SOURCES) or NOTATION != "A":
        raise AssertionError("step H's rule tables are inconsistent")
    if set(GORILA_NUMBERS) - {"source"} - set(TEXT):
        raise AssertionError("GORILA_NUMBERS names a record step G3 does not touch")
    if set(OUTSIDE) - set(TEXT):
        raise AssertionError("OUTSIDE names a record step G3 does not touch")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or not isinstance(n["records"], list):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records and its text")


_check_tables()


# ---------------------------------------------------------------------------- the steps

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def apply_glosses(rid: str, rec: dict) -> list:
    """Step T on one record, in place: its GLOSSES edits on translatedWords. Returns the log entries [(kind, locus,
    before, after, ref)]. Raises where an edit does not find its baseline glosses or the lists end out of step."""
    spec = GLOSSES[rid]
    trw = list(rec.get("translatedWords") or [])
    log = []
    for kind, fields, i, before, after in spec["edits"]:
        want, new = [t[0] for t in before], [t[0] for t in after]
        if trw[i:i + len(want)] != want:
            raise AssertionError(f"T {rid}.translatedWords[{i}:{i + len(want)}] expected {want!r}, found "
                                 f"{trw[i:i + len(want)]!r}")
        trw[i:i + len(want)] = new
        locus = f"translatedWords token {i}" if len(want) == 1 else f"translatedWords tokens {i}-{i + len(want) - 1}"
        log.append((kind, locus, show(want), show(new), T_REF + "; ".join(spec["rule"])))
    if not in_step({**rec, "translatedWords": trw}):
        raise AssertionError(f"T {rid}: the three token lists end out of step")
    rec["translatedWords"] = trw
    return log


def _simulate(rid: str, rec: dict):
    """One G3 record's edits and fragments run on copies, in order: (lists, strings, failures)."""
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
    """The failures of one G3 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec)[2]


def guards(base: dict) -> list:
    """The baseline-anchored G3 records (after_steps []): every edit's expected baseline tokens and fragments. The other
    records are guarded inside R710's build, where step G3 runs."""
    bad = []
    for rid in sorted(TEXT):
        if not TEXT[rid]["after_steps"]:
            bad += record_guards(rid, base[rid]) if rid in base else [f"{rid}: not in the baseline"]
    return bad


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G3 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R730."""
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
    """For a G3 record whose transliteratedWords had n_before tokens before G3: for each token after G3, the set of
    earlier token indices it comes from (a relabel maps one to one; any other edit gives each new token the whole
    replaced slice, so that moved tokens are followed too)."""
    prov = [{i} for i in range(n_before)]
    for kind, fields, i, before, after in TEXT[rid]["edits"]:
        if "transliteratedWords" not in fields or (len(before) == len(after) and fields in (TL, TLTR)):
            continue
        merged = set().union(*prov[i:i + len(before)]) if before else set()
        prov[i:i + len(before)] = [set(merged) for _ in after]
    return prov


# ---------------------------------------------------------------------------- R731's annotation pass

def _variant(d) -> dict:
    """An R654 decision as R710 records an open variant."""
    return {"locus": d.locus, "baseline": d.baseline, "alternative": d.alternative, "status": d.status, "source": d.source}


def _occurs_once(tokens: list, reading: list) -> bool:
    n = len(reading)
    return len([i for i in range(len(tokens) - n + 1) if tokens[i:i + n] == reading]) == 1


def _text_occurs_once(tokens: list, text: str) -> bool:
    """A stored 'layer' reading (its tokens joined by spaces; a label may contain a space, as KI+[ ] does) occurs once
    as a run of transliteratedWords."""
    hits = 0
    for i in range(len(tokens)):
        s = ""
        for j in range(i, len(tokens)):
            s = tokens[j] if j == i else s + " " + tokens[j]
            if s == text:
                hits += 1
            if not text.startswith(s):
                break
    return hits == 1


def _row_holds(log_rows: list, rid: str, step: str, text: str, exact: bool) -> bool:
    """A change-log row of `step` for `rid` whose 'after' value is the reading (R729's check, exact) or holds it as a run
    of tokens (R730's _row_has)."""
    want = text.replace(DIVIDER, "DIVIDER")
    for r in log_rows:
        if r[0] == rid and r[1] == step:
            a = r[5]
            if a == want or (not exact and (a.startswith(want + " ") or a.endswith(" " + want) or f" {want} " in a)):
                return True
    return False


def _layer_holds(rid: str, lay: dict, corpus: dict, log_rows: list) -> bool:
    """An inherited 'layer' entry ({round, step, reading, note}) still holds: its reading occurs once in
    transliteratedWords, and a row of its step holds it (exactly for R729's entries, as R729 checked them)."""
    return (_text_occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"])
            and _row_holds(log_rows, rid, lay["step"], lay["reading"], exact=lay.get("round") == "R729"))


def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list) -> dict:
    """R731's own 'layer' entry, checked as R730 checks its own."""
    after = " ".join(lay["reading"])
    if not _row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R731 {rid}: no step {lay['step']} row holds {after!r}")
    if not _occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R731 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R731", "step": lay["step"], "reading": after, "note": lay["note"]}


def _resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730) -> list:
    """The checks an inherited resolution's own round made, repeated on the new layer (empty when all hold)."""
    rec = corpus[rid]
    tw, trw = rec.get("transliteratedWords") or [], rec.get("translatedWords") or []
    bad = []
    if res["round"] == "R729":
        e = [x for x in r729.RESOLVED_VARIANTS.get(rid, []) if x["decision"] == res["decision"]]
        if len(e) != 1:
            return [f"{rid}: R729's resolution {res['decision']} is not in its table"]
        e = e[0]
        if (rid, e["step"], *e["row"]) not in rows:
            bad.append(f"{rid}: the step {e['step']} row is gone")
        if not _occurs_once(tw, e["reading"]):
            bad.append(f"{rid}: the reading does not occur once")
        i, old = e["legacy"]
        if trw[i:i + len(old)] != old:
            bad.append(f"{rid}: translatedWords[{i}] is no longer {old!r} (legacy)")
    elif res["round"] == "R730":
        e = [x for x in r730.RESOLVED_VARIANTS.get(rid, []) if x["decision"] == res["decision"]]
        if len(e) != 1:
            return [f"{rid}: R730's resolution {res['decision']} is not in its table"]
        e = e[0]
        for step, *row in e["rows"]:
            if (rid, step, *row) not in rows:
                bad.append(f"{rid}: the step {step} row {row} is gone")
        if [t for t in tw if t not in (NL, DIVIDER)] != e["reading"]:
            bad.append(f"{rid}: the layer does not read {e['reading']}")
        pos = [k for k, t in enumerate(tw) if t not in (NL, DIVIDER)]
        if len(trw) != len(tw) or [trw[k] for k in pos] != e["glosses"]:
            bad.append(f"{rid}: translatedWords is not in step with the listed glosses")
    else:
        bad.append(f"{rid}: a resolution of an unknown round, {res['round']}")
    return bad


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None):
    """R731's annotation pass, run by R710's build after R731's step H. The inherited variants, resolutions and flags come
    from R730's tail, run on a copy of the corpus forked after step G2. Every inherited 'layer' entry and resolution is
    re-checked against the new transliteratedWords and change log (as its round checked it); a failure must be covered
    by LAYER_UPDATES or RESOLUTION_UPDATES, which are then applied, and any other failure raises. Adds R731's open
    variants (their 'layer' entries checked) and flags. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r731", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r731", "analysis/r730_complex_signs_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited entries, re-checked
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not _layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    res_fail = {}
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = _resolution_failures(rid, x["resolution"], corpus, rows, r729, r730)
            if bad:
                res_fail[(rid, x["resolution"]["decision"])] = bad
    covered_layer = {(u["record"], u["match"]["locus"], u["match"]["layer_reading"]) for u in LAYER_UPDATES
                     if u.get("pop") == "layer"}
    stray = [f for f in layer_fail if f not in covered_layer]
    if stray:
        raise AssertionError(f"R731: inherited 'layer' entries fail on the new layer: {stray}")
    for key, bad in res_fail.items():
        rid, dec = key
        if RESOLUTION_UPDATES.get(rid, {}).get("decision") != dec or any("(legacy)" not in b for b in bad):
            raise AssertionError(f"R731: an inherited resolution fails on the new layer: {bad}")
    # 2. the updates
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if x.get("locus") == m["locus"]
                and x.get("source", "").startswith(m["source_prefix"])
                and ("layer_reading" not in m or x.get("layer", {}).get("reading") == m["layer_reading"])]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R731 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u.get("check", {}).items():
            if tw[i] != tok:
                raise AssertionError(f"R731 {rid}: token {i} is {tw[i]!r}, not {tok!r}")
        if "held" in u:
            h = u["held"]
            if held.get((rid, h["token"])) != (h["label"], h["mark"]):
                raise AssertionError(f"R731 {rid}: step H did not withhold {h['mark']!r} at token {h['token']}")
        if u.get("pop"):
            hits[0].pop(u["pop"])
        hits[0]["note"] = u["note"]
    for rid, u in RESOLUTION_UPDATES.items():
        hits = [x for x in resolved.get(rid, []) if x["resolution"]["decision"] == u["decision"]
                and x["resolution"]["round"] == "R729"]
        if len(hits) != 1 or not hits[0]["resolution"]["translatedWords"].startswith("still "):
            raise AssertionError(f"R731 {rid}: R729's resolution {u['decision']} is not there exactly once, unchanged")
        e = next(x for x in r729.RESOLVED_VARIANTS[rid] if x["decision"] == u["decision"])
        tw, trw = corpus[rid]["transliteratedWords"], corpus[rid]["translatedWords"]
        n = len(e["reading"])
        pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
        if len(pos) != 1 or len(trw) != len(tw):
            raise AssertionError(f"R731 {rid}: the reading does not occur once, or translatedWords is out of step")
        text = "in step since R731's step T: " + "; ".join(
            f"'{g}' for {t}" for g, t in zip(trw[pos[0]:pos[0] + n], e["reading"]))
        if text != u["translatedWords"]:
            raise AssertionError(f"R731 {rid}: the layer gives {text!r}")
        hits[0]["resolution"]["translatedWords"] = text
    # 3. R731's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R731: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R731: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def read_build(path: Path) -> dict:
    """The PR build's inscriptions map, parsed with the repository's reader (tools/lineara_js_to_json.py)."""
    spec = importlib.util.spec_from_file_location("lineara_js_to_json_r731", ROOT / "tools" / "lineara_js_to_json.py")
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
    if any(v.get("source", "").startswith(("R728:", "R729:", "R730:", "R731:"))
           for v in (layer[rid].get("r710") or {}).get("open_variants", [])):
        why.append("open_variant")
    return why


def build_check(layer: dict, build: dict, undo: dict, notes: dict) -> dict:
    """Step T's and step G3's records in the regenerated layer against the PR build (transliteratedWords without step H's
    marks), and the other fields in which the build differs from the layer in step G3's records."""
    text = {}
    for rid in sorted(set(GLOSSES) | set(TEXT)):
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
    in R729's, R730's or R731's NOTES or carry an R728-R731 open variant."""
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


def translated_words_residue(base: dict, layer: dict, undo: dict) -> dict:
    """Every record's three token lists (none is expected out of step), and, in the records an earlier step corrected (F,
    G and G2 aside, which set translatedWords themselves), the tokens that step changed in place while translatedWords
    keeps the baseline's gloss: a relabel that keeps the site's gloss by design (step C's *904 -> *319 and *560 -> *559,
    step G3's relabels), or a stale gloss (none is expected)."""
    fixes = {"*319": "*904", "*559": "*560"}
    g3_relabels = {(rid, before[0][0], after[0][0]) for rid, spec in TEXT.items()
                   for _, fields, _, before, after in spec["edits"] if fields == TL and len(before) == len(after) == 1}
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    stale, design = {}, {"C": [], "G3": []}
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
        c_kept = [i for i in idx if re.sub(r"\*319|\*559", lambda m: fixes[m.group()], tw[i]) == btw[i]]
        g3_kept = [i for i in idx if (rid, btw[i], tw[i]) in g3_relabels]
        if len(c_kept) == len(idx):
            design["C"].append(rid)
        elif len(g3_kept) == len(idx):
            design["G3"].append(rid)
        else:
            stale.setdefault("+".join(classes), []).append(rid)
    return {"records_out_of_step": out_of_step, "n_out_of_step": len(out_of_step),
            "stale_in_place": {k: sorted(v) for k, v in sorted(stale.items())},
            "n_stale_in_place": sum(len(v) for v in stale.values()),
            "relabels_keeping_the_site_gloss": {k: sorted(v) for k, v in design.items()}}


def complex_sign_census(pre729: dict, layer730: dict, layer: dict, rows: list, r730) -> dict:
    """GORILA V's printed attestations (token indices on R729's layer, R730's printed census) mapped through step G2's
    provenance onto R730's layer and through step G3's onto the new layer. For each class, the attestations whose tokens
    are still multi-sign syllabic words for the standard filter or R705's lexicon; only GORILA's sign groups may remain."""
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
        mid = olds
        if rid in r730.TEXT:
            prov = r730.provenance(rid, len(pre729[rid]["transliteratedWords"]))
            mid = sorted({n for n, p in enumerate(prov) for o in olds if o in p})
        news = mid
        if rid in TEXT:
            prov = provenance(rid, len(layer730[rid]["transliteratedWords"]))
            news = sorted({n for n, p in enumerate(prov) for o in mid if o in p})
        for name, rec, idx in (("before", layer730[rid], mid), ("after", layer[rid], news)):
            for i in idx:
                t = r730.word_tests(rec["transliteratedWords"][i], rec["words"][i])
                if t["standard"] or t["r705"]:
                    entry = f"{rid} {rec['transliteratedWords'][i]} (A {r['A']})"
                    (words_before if name == "before" else words_after)[r["class"]].append(entry)
    remaining = sorted({e for v in words_after.values() for e in v})
    allowed = [e for e in remaining if e.split()[0] in r730.SIGN_GROUPS]
    return {"attestations": sum(by_class.values()), "by_class": dict(sorted(by_class.items())), "missing": missing,
            "words_before": {k: sorted(set(v)) for k, v in sorted(words_before.items())},
            "words_after": {k: sorted(set(v)) for k, v in sorted(words_after.items())},
            "remaining_are_sign_groups": remaining == allowed, "sign_groups": r730.SIGN_GROUPS}


def step_h_rows(pre_rows: list, rows: list, held: dict) -> dict:
    """Step H on R730's layer against R731's, counted by (record, token before H): the rows that go (the withheld marks
    and the rows on tokens step G3 removes or rewrites) and the rows R731 adds (on the tokens G3 splits or joins)."""
    old = collections.Counter((r[0], r[4]) for r in pre_rows if r[1] == "H")
    new = collections.Counter((r[0], r[4]) for r in rows if r[1] == "H")
    withheld = collections.Counter((rid, tok) for (rid, _), (tok, _) in held.items())
    gone, added = old - new, new - old
    return {"r730_rows": sum(old.values()), "r731_rows": sum(new.values()), "gone": sum(gone.values()),
            "withheld": sum(withheld.values()), "withheld_within_gone": not (withheld - gone),
            "gone_by_g3": sorted((gone - withheld).elements()), "added_by_g3": sorted(added.elements())}


def withheld_census(held: dict, layer: dict, h_census: list | None) -> dict:
    """Step H's withheld marks on the R731 build: by label, with the record's GORILA link and, where the local step H
    census is present, Younger's column (matched by record, label and R730's mark, in token order)."""
    rows = [{"record": rid, "token": i, "label": tok, "r730_mark": mark,
             "gorila": layer[rid].get("imageRightsURL") or ""} for (rid, i), (tok, mark) in sorted(held.items())]
    if h_census is not None:
        pool = collections.defaultdict(list)
        for r in h_census:
            if r["r731_decision"] != "kept":
                pool[(r["record"], r["label"], r["r730"])].append(r)
        for row in rows:
            cands = pool.get((row["record"], row["label"], row["r730_mark"]), [])
            row["younger_column"] = cands.pop(0)["younger_column"] if cands else "not in the census"
            if not row["younger_column"].startswith("logogram"):
                key = (row["record"], row["label"])
                row["younger_column"] = YOUNGER_BY_HAND.get(key, YOUNGER_NO_TABLE.get(key, row["younger_column"]))
    labels = collections.Counter(r["label"] for r in rows)
    out = {"n": len(rows), "by_label": dict(sorted(labels.items(), key=lambda kv: (-kv[1], kv[0]))), "rows": rows}
    if h_census is not None:
        out["in_younger_logogram_column"] = sum(1 for r in rows if r["younger_column"].startswith("logogram"))
    return out


# ---------------------------------------------------------------------------- main

def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R731 -- THE LEADS R730 LEFT OPEN, AS DATA (post hoc)")
    w("=" * 78)
    w()
    bad = guards(base)
    anchored = [rid for rid in sorted(TEXT) if not TEXT[rid]["after_steps"]]
    w(f"GUARDS   {len(anchored)} baseline-anchored G3 records: {'all hold' if not bad else 'FAIL: ' + '; '.join(bad)}; "
      f"the {len(TEXT) - len(anchored)} others, and step T, are guarded inside R710's build")
    if bad:
        raise SystemExit("the baseline differs from the tokens R731 was written against")
    r710 = _load_mod("r710_for_r731", "analysis/r710_current_corpus.py")
    _, layer, log, splits, *_ = r710.build()
    pre, pre_log = r710.build(with_r731=False)[1:3]                 # R730's layer
    pre729 = r710.build(with_r730=False)[1]                           # R729's layer (the printed census's indices)
    undo = h_undo(log.rows)
    excluded = set(r710.r728.TEXT) | set(r710.r729.TEXT) | set(r710.r730.TEXT) | set(r710.r709.LOGOGRAM_OVERLAY)
    derived, kept = derive_glosses(base, splits, r710.r709, r710.r715, r710.LABEL_FIXES, excluded)
    t_oracle = _jsonable(derived) == _jsonable(GLOSSES) and kept == RELABELS_KEEP_SITE_GLOSS
    if not t_oracle:
        raise SystemExit("derive_glosses() does not reproduce GLOSSES")
    rows_t = [r for r in log.rows if r[1] == "T"]
    rows_g3 = [r for r in log.rows if r[1] == "G3"]
    by_steps = collections.Counter("+".join(s["after_steps"]) for s in GLOSSES.values())
    by_kind = collections.Counter(r[2] for r in rows_t)
    w()
    w(f"STEP T   {len(rows_t)} edits in {len(GLOSSES)} records (after steps: " + ", ".join(
        f"{k} {v}" for k, v in sorted(by_steps.items())) + "; " + ", ".join(f"{k} {v}" for k, v in sorted(by_kind.items()))
      + f"); relabels keeping the site's gloss: {', '.join(RELABELS_KEEP_SITE_GLOSS)}; derive_glosses() == GLOSSES: "
        f"{t_oracle}")
    w()
    w(f"STEP G3  {len(TEXT)} records, {len(rows_g3)} rows:")
    for rid in sorted(TEXT):
        for _, _, kind, locus, before, after, _ in [r for r in rows_g3 if r[0] == rid]:
            w(f"  {rid:<12} {kind:<30} {locus:<36} '{before}' -> '{after}'".replace("\n", "/").replace(LACUNA, "[?]"))
        w(f"               {', '.join(TEXT[rid]['changes'])}; tokens {len(pre[rid]['words'])} -> "
          f"{len(layer[rid]['words'])}")
    w()
    hc, hc_pre = r710.r730.step_h_census(log.rows), r710.r730.step_h_census(pre_log.rows)
    hr = step_h_rows(pre_log.rows, log.rows, log.held)
    h_census = None
    if H_CENSUS_TSV.exists():
        with H_CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
            h_census = list(csv.DictReader(fh, delimiter="\t"))
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    wh = withheld_census(log.held, layer, h_census)
    if h_census is None and prev.get("step_h", {}).get("withheld"):
        old_wh = prev["step_h"]["withheld"]
        if [{k: v for k, v in r.items() if k != "younger_column"} for r in old_wh["rows"]] == wh["rows"]:
            wh = old_wh
            w(f"STEP H CENSUS not present ({H_CENSUS_TSV.name}); the recorded Younger columns stand")
    restored = [(r[0], r[3], r[4], r[5]) for r in log.rows if r[1] == "H" and r[6] in (REF_EDGE, REF_SPACE)]
    younger = ""
    if "in_younger_logogram_column" in wh:
        younger = (f"; {wh['in_younger_logogram_column']} of them in Younger's logogram column ({len(YOUNGER_BY_HAND)} "
                   f"read by hand; THE fr. 2 and fr. 3, which have no table, read OLE); " + "; ".join(
                       re.sub(r"^([A-Z]+)", r"\1 ", rid) + " has no Younger table" for rid, _ in YOUNGER_NO_TABLE))
    w(f"STEP H   rows {hr['r730_rows']} -> {hr['r731_rows']}: {hr['withheld']} withheld (" + ", ".join(
        f"{k} {v}" for k, v in wh["by_label"].items()) + ")" + younger)
    w(f"         {len(hr['gone_by_g3'])} more go with step G3's edits: " + ", ".join(f"{a} {b}" for a, b in hr["gone_by_g3"]))
    w(f"         {len(hr['added_by_g3'])} are new on the tokens G3 splits or joins: " + ", ".join(
        f"{a} {b}" for a, b in hr["added_by_g3"]))
    w(f"         restoration edges and damaged space ({len(restored)}): " + "; ".join(
        f"{a} {loc}: {b} -> {c}" for a, loc, b, c in restored))
    w(f"         rows on single logogram tokens (R730's labels): {hc_pre['n_logogram_rows']} -> {hc['n_logogram_rows']}; "
      f"rows with a [?] inside a word: {hc_pre['n_inner_lost_sign_rows']} -> {hc['n_inner_lost_sign_rows']} ("
      + "; ".join(hc["inner_lost_sign_rows"]) + ")")
    res = translated_words_residue(base, layer, undo)
    w()
    w(f"TRANSLATEDWORDS records whose three token lists are out of step: {res['n_out_of_step']} of {len(layer)}; stale "
      f"glosses: {res['n_stale_in_place']}; relabels keeping the site's gloss by design: C "
      f"{', '.join(res['relabels_keeping_the_site_gloss']['C'])}; G3 "
      f"{', '.join(res['relabels_keeping_the_site_gloss']['G3'])}")
    if res["n_out_of_step"] or res["n_stale_in_place"]:
        raise SystemExit("a record's token lists are out of step, or a gloss is stale")
    ann = {rid: rec["r710"] for rid, rec in layer.items() if "r710" in rec}
    n_open = sum(len(a.get("open_variants", [])) for a in ann.values())
    n_open_recs = sum(1 for a in ann.values() if a.get("open_variants"))
    w()
    n_ov = sum(len(v) for v in OPEN_VARIANTS.values())
    w(f"OPEN VARIANTS (R731: {n_ov} in {len(OPEN_VARIANTS)} records; not applied):")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            lay = f"; layer, step {v['layer']['step']}: {' '.join(v['layer']['reading'])}" if "layer" in v else ""
            w(f"  {rid:<11} {v['locus']}: {v['baseline']} (kept) / {v['alternative']} ({v['status']}{lay})")
    w(f"LAYER UPDATES: " + "; ".join(f"{u['record']} {u['match']['locus']}" + (" ('layer' removed)" if u.get("pop") else "")
                                     for u in LAYER_UPDATES))
    w(f"RESOLUTION UPDATES (R729's translatedWords text): " + ", ".join(sorted(RESOLUTION_UPDATES)))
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
    if CENSUS_TSV.exists():
        with CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
            crow = list(csv.DictReader(fh, delimiter="\t"))
        cs = complex_sign_census(pre729, pre, layer, crow, r710.r730)
        cs["input_sha256"] = text_sha(CENSUS_TSV)
        if not cs["remaining_are_sign_groups"]:
            raise SystemExit("a GORILA complex sign is still a multi-sign syllabic word")
    else:
        cs = prev.get("complex_sign_census")
        w(f"PRINTED CENSUS not present ({CENSUS_TSV.name}); the recorded census stands")
    if cs:
        before = sorted({e for v in cs["words_before"].values() for e in v})
        after = sorted({e for v in cs["words_after"].values() for e in v})
        w(f"COMPLEX SIGNS (GORILA V's index, {cs['attestations']} attestations; {cs['missing']} not in the layer): "
          f"multi-sign syllabic words (standard filter or R705) on R730's layer: {len(before)}: {', '.join(before)}; "
          f"after R731: {len(after)}: {', '.join(after) or 'none'} (GORILA sign groups only: "
          f"{cs['remaining_are_sign_groups']})")
    w()
    notes = {**{f"R729 {k}": v for k, v in r710.r729.NOTES.items()},
             **{f"R730 {k}": v for k, v in r710.r730.NOTES.items()}, **NOTES}
    check = cen = None
    if BUILD.exists():
        digest = hashlib.sha256(BUILD.read_bytes()).hexdigest()
        if digest != BUILD_SHA256:
            raise SystemExit(f"{BUILD}: sha256 {digest} differs from the recorded build")
        build = read_build(BUILD)
        check = build_check(layer, build, undo, notes)
        cen = census(base, build, layer, undo, notes)
        if (check["unexplained"] or cen["unexplained"] or check["equal_to_build"] != T_G3_EQUAL_TO_BUILD
                or not check["other_fields_as_recorded"]):
            raise SystemExit("the layer differs from the PR build where nothing explains it")
    else:
        w(f"PR BUILD not present ({BUILD.name}); the recorded check stands")
        check, cen = prev.get("build_check"), prev.get("census")
    if check:
        w(f"PR BUILD sha256 {BUILD_SHA256[:16]}...: step T's and G3's records equal to the build: "
          f"{', '.join(check['equal_to_build'])}; the other {len(check['text']) - len(check['equal_to_build'])} differ, "
          f"each explained; other fields the build moves in G3's records (GORILA links) are the recorded ones: "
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
    result = {"round": "r731", "post_hoc": True, "pr": "mwenge/lineara.xyz#14", "build_sha256": BUILD_SHA256,
              "decisions": "the user's decisions of 2026-10-18: (1) restored signs at an inner restoration edge take "
                           "edge brackets ('[-]' for a damaged space); (2) step H's wide line; (3) HT 24a's A 546 as "
                           "KI+*559; (4) relabelled tokens keep the site's gloss; (5) PK Za 11's two lost signs, one "
                           "[?] each; (6) HT 68's [?]-JU and ZA Wc 2's A-TI-KA-A-DU-KO-[?] take their labels",
              "glosses": GLOSSES, "relabels_keep_site_gloss": RELABELS_KEEP_SITE_GLOSS, "text": TEXT,
              "step_h_rule": {"syllabograms": sorted(SYLLABOGRAMS), "numbered": NUMBERED.pattern, "fic": FIC,
                              "word_fragments": WORD_FRAGMENTS, "word_fragment_sources": WORD_FRAGMENT_SOURCES,
                              "restored_signs": {rid: {str(i): list(v) for i, v in d.items()}
                                                 for rid, d in RESTORED_SIGNS.items()},
                              "restored_sources": RESTORED_SOURCES, "notation": NOTATION},
              "open_variants": OPEN_VARIANTS, "layer_updates": LAYER_UPDATES, "resolution_updates": RESOLUTION_UPDATES,
              "flags": FLAGS, "gorila_numbers": GORILA_NUMBERS, "notes": NOTES, "outside": OUTSIDE,
              "census_summary": CENSUS_SUMMARY,
              "t_rows": [list(r) for r in rows_t], "g3_rows": [list(r) for r in rows_g3],
              "g3_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "derive_glosses_equals_glosses": t_oracle,
              "step_h": {"before": hc_pre, "after": hc, "rows": hr, "withheld": wh,
                         "restored": [list(x) for x in restored]},
              "translated_words": res, "complex_sign_census": cs, "build_check": check, "census": cen,
              "layer": {"sha256": layer_sha, "committed": committed, "open_variants": n_open,
                        "open_variant_records": n_open_recs},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r731_module": text_sha(ROOT / "analysis" / "r731_open_leads_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
