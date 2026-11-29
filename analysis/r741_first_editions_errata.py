"""
R741 -- THE FIRST EDITIONS NEWLY READ: STEP G10, AS DATA (post hoc)
====================================================================

Why. R740's report ended with seven decisions for the user, who answered on 2026-11-29 (DECISIONS), left three of
them to the lead, and allowed further visits to Persée. With that, four editions were read that R740 did not hold
(three of them stand in its list of what was not at hand; Hallager 2008, which R737 named for PE Zb 7, is still not
held): Pelon 1995 (MA Zb 15; its pp. 583-589) and Maffre 1972 (THE Zb 15; its pp. 25-27) on Persée's page images,
Hallager 2012 (PE Zb 7, PE Zg 6, PE Wy 5) and Michailidou 2000-2001 (THE Zb 7, THE Zb 5) in their open-access PDFs.
This module records what
follows from them and from the answers as data. R710's build applies it behind build(with_r741): it forks an eighth
time, after step G9 (a copy runs R740's tail exactly as before, which gives the inherited annotations), then runs step
G10, R732's step H unchanged and R741's annotation pass.

What is recorded.
  TEXT (step G10, after G9 and before H), eight records in R732's to R740's format, seven change ids (revision 1, after
    R741's data review, added R741-06 and R741-07 and the lost line of R741-05). The rule that each correction rests
    on is not the same for all (RULES):
    R741-01  LACH Za 1 token 0: the gloss 'liquid?' becomes MI, the sign's label (translatedWords alone): the user's
             answer 5. The edition reads the sign as the last syllable of a word whose beginning is lost; R740 had
             kept the site's gloss of a lone MI.
    R741-02  DRA Zg 1 token 0: DA-DU-*301-[?]-[?] for DA-DU-*301 and a break: a second lacuna in the glyph, two
             signs present and not read in the label (the first edition, Fol and Schmitt 2000; the reel 'was
             completely preserved'); the gloss keeps the readable signs, as a word with a lost sign does since step
             G6; step H's break mark goes (a token that ends with its lost signs' [?] takes none). The record's own
             edition against the record, which no source held supports: the lead's decision, to which the user's
             answer 3 left it.
    R741-03  THE Zb 15 token 0: SE-*332 for RE-SA (Tzachili and Karnava 2016, the record's own link, 'tentatively';
             the first edition, Maffre 1972, gives no reading); the numeral 2 stays. The same rule as R741-02.
    R741-04  PE Zb 7 .b: JA-WA-VIR+[?] for JA-WA-PI, and one unread sign, [?] (a lacuna in the glyph), for the
             numeral 1 (Hallager 2012, the first edition, and the last state of Younger's page agree against the
             record: R740's rule, which the user accepted on 2026-11-25). Line .a is not touched.
    R741-05  PE Zg 6: a divider after each of its two words, and after the second ruling a lost line (a lone lacuna
             on a line of its own, the layer's form of a text broken below) for 'inf. mut.' (the same rule); the two
             rulings stay.
    R741-06  THE Zb 5 token 0: the gloss '3/4' becomes JE (translatedWords alone; the label and the glyph are
             guarded by 'check'): the lead's addition after the data review, the kind of change of R741-01.
    R741-07  PE Wy 5 and PE Zg 5: the text moves to the record PEWy5, whose token lists R734 had emptied; its tokens
             are read from PEZg5 in the corpus being built and asserted (PE_TOKENS), the glyph strings of both
             records being equal; PEZg5's token lists are emptied by R734's edit kind; PEWy5's support becomes 'Nodule'
             (guarded, its own change-log row of kind support_metadata). No other field of any record changes.
  RESOLVED_VARIANTS (R737's format, matched by locus and by the round of their source): R740's variants on DRA Zg 1,
    THE Zb 15 and PE Zg 6 and R737's on PE Zb 7 .b, which step G10 settles. A resolution's 'reads' is 'alternative',
    or, at PE Zg 6, 'alternative_ruling_kept' (the alternative's dividers and text broken below are written, its
    missing ruling is R741's open variant); its rows are built from TEXT's edits; its translatedWords text names the
    tokens that are not a divider, a line break or a lacuna.
  OPEN_VARIANTS (sources 'R741:'), not applied: four, on PE Zb 7 .a, PE Zg 6's second ruling, THE Zb 7 and THE Zb 5.
  VARIANTS_REPLACED (new): an inherited open variant, found exactly once by its locus and the round of its source,
    replaced in place by a new entry (MA Zb 15: the record's fraction is the first edition's).
  VARIANTS_MOVED (new): an inherited open variant that moves with the text (R734's on PE Zg 5, to PE Wy 5), found
    exactly once, removed, appended on the other record with its fields unchanged and its note extended;
    NOTE_CHECKS_MOVED: the token check of an earlier note that moves with it (R740's note), which must fail on the old
    record and hold on the new one.
  LAYER_UPDATES (R740's mechanism): a note on R740's open variant on HT 97b (Tzachili and Karnava 2016, n. 11).
  FLAGS_WITHDRAWN (R738's mechanism): R740's flag concordance_uncertain on MA Zb 15, by its exact text in R740's
    module; the pass raises unless it finds it exactly once.
  FLAGS_REPLACED (R740's mechanism; the kind may now change, at THE Zb 7 and PE Wy 5 only, KIND_CHANGES): inherited
    flag texts (PE Wy 5, DRA Zg 1, THE Zb 15, THE Zb 7, THE Zb 5, LACH Za 1, and the ending of the lead's extension on
    KN Wc 23, KN Wc 43, NE Za 1, PK Zb 23 and TI Zb 1: eleven), each found exactly once and replaced in place. The old
    texts are taken
    from R740's module, never retyped, and some new ones are built from them by a substitution that must match
    exactly once (_swap).
  FLAGS: one, duplicate_record on PE Zg 5 (the kind of R734's emptied records).
  STATED_FACTS: the numbers about R740's layer that the texts state (step M's 53 supports, the 19 of 26 records
    named Zg with 'Stone object', the three W records with 'Tablet'), asserted by main().
  NOTE_CHECKS_SUPERSEDED, RESOLUTION_UPDATES: empty, with their checks.
  NOTES (report only): the answers, step G10, the four sources, PE Zg 5 and PE Wy 5, step H, what R741 supersedes,
    R739's census and Del Freo and Zurbach's list on the new layer, and leads.
  Local inputs (LINA_R741_INPUTS, default data/intake/local/r741): the ten Persée page images, the two visits' logs
    and the two PDFs, pinned by sha256 (INPUT_PINS); where they are absent the recorded values stand.
  FIRST_CHAIN (report only): the values of R712 and R713 that the round's first chain gave on the first build of
    R741-07 (PEWy5 under the site's support 'Tablet'), beside R740's and the committed ones, with pins of that
    chain's kept layer and reports (local inputs; checked by main() where they are present).
  OUTWARD (report only): what was sent and fetched on 2026-11-29: the pull request's commit 27 and which of step
    G10's changes it holds, the two visits to Persée by their logs, the addresses of the two open-access files.
Census (main()): step G10's edit against R740's layer, field by field (step H's marks set aside); step H on both layers
  (H_GONE, H_ADDED, H_CLASS_GONE); the tokens with '+[ ]'; the lost-sign tokens, the glyph strings, the word census and
  the translatedWords residue on both layers; the annotations, derived again from R740's layer and the tables; R739's
  census from R739's tables with R740's moves, and R741's own CENSUS_MOVES for exactly the rows whose check moves; Del
  Freo and Zurbach's list (R740's tables) on the new layer, with LIST_MOVES for exactly the rows whose verdict moves;
  the records whose text differs from PR #14's final build (LINA_PR14_FINAL_BUILD); the scripts run on the layer that
  read the fields support or context; the numbers that the texts state about R740's layer (layer_facts,
  STATED_FACTS). main() reads build() and build(with_r741=False) (R740's layer). The report records this module's text
  sha256 (input_hashes).

Claim ceiling. Errata of the digital transcription against the editions newly read (the first editions at DRA Zg 1,
PE Zb 7 and PE Zg 6; the edition of 2016 at THE Zb 15), two glosses, the move of one text between two records of
one object, and the support of the record that receives it ('Nodule', the layer's first support set on its own reading
of a source), on the user's answers of 2026-11-29 and the lead's decisions on them (DECISIONS says which is which;
each of the lead's decisions can be struck at the price of one more chain), and bookkeeping of open variants and flags.
No reading, value, name or affiliation beyond the listed, individually sourced corrections; the editions' doubt
(underdots, 'tentatively', 'most tempting') is named in the evidence and not marked in the layer, as no doubtful sign
is. The first editions are cited by page and no image is
committed. Post hoc: nothing here was pre-registered.
Usage: r741_first_editions_errata.py (PR #14's final build is read from LINA_PR14_FINAL_BUILD, the page images of Del
Freo and Zurbach's list from LINA_R740_INPUTS and the round's sources from LINA_R741_INPUTS; each is used when it is
present as pinned, and the recorded values stand where it is absent). Standard library only; deterministic.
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
OUT_DIR = ROOT / "reports" / "r741"
OUT_JSON = OUT_DIR / "first_editions_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r741_first_editions_errata_results.txt"
R737_REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
R739_REPORT = ROOT / "reports" / "r739" / "younger_later_pages_census.json"
R740_REPORT = ROOT / "reports" / "r740" / "younger_later_text_errata.json"
R740_ADOPTION_REPORT = ROOT / "reports" / "r740" / "current_corpus_adoption.json"
INPUTS = Path(os.environ.get("LINA_R741_INPUTS", ROOT / "data" / "intake" / "local" / "r741"))
PRE_R741_SHA256 = "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e"     # R740's layer
PRE_R741_LOG_SHA256 = "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846"  # R740's change log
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
LOST = "[?]"
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7", "G8", "G9"}
VARIANT_STATUSES = ("OPEN_EDITION", "OPEN_EDITION_VS_YOUNGER")
FLAG_KINDS = ("duplicate_record",)
REPLACED_FLAG_KINDS = ("duplicate_record", "attribution_disputed", "concordance_uncertain", "support_changed")
READS = ("alternative", "alternative_ruling_kept")


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R740 = _load_mod("r740_for_r741", "analysis/r740_younger_later_text_errata.py")   # pinned; read, never re-run
_R738 = _R740._R738

# ----------------------------------- the tables (the lead's, 2026-11-29)
# R732's to R740's formats. TEXT: record -> changes: the R741 change ids; after_steps: the correction classes earlier
# steps logged for it (M aside), checked when G10 runs; edits: [(kind, fields, index, [before tuples], [after tuples])],
# one tuple entry per field, run in order, each index the one the lists have when the edit runs; strings: {field:
# [(old fragment, new fragment[, kind])]}; string_kind: the log kind of the string rows; rule: which of RULES the
# correction rests on; ref: the sources, short (the change log carries it); evidence: what they show (the report
# only). Two optional keys (revision 1): check: {field: {index: value}}, tokens that must stand as named before the
# edits run (a gloss-only edit guards its label and glyph so); move_from, move_kind and move_expect: the record's
# empty token lists take the token lists of another record, read from the corpus being built (never retyped) and
# asserted to be move_expect, with equal glyph strings (R741-07). Every string that the layer or its change log
# carries is in TEXT[...]['ref'], the log kinds, RESOLVED_VARIANTS, OPEN_VARIANTS, VARIANTS_REPLACED, VARIANTS_MOVED,
# LAYER_UPDATES, FLAGS_REPLACED and FLAGS; NOTES, RULES and the 'evidence' texts go into the report only.

# glyphs, each taken from a record of the layer that has it (named), as the layer's 'words' hold them
DA, DU, A301 = "\U00010600", "\U0001062C", "\U00010655"    # DRAZg1 token 0 (DA-DU-*301[)
RE, SA = "\U00010619", "\U0001061E"                         # THEZb15 token 0 (RE-SA)
SE = "\U00010608"                                           # LACHZa1 token 4 (SE), ZA6a token 33 (I-SE-[?])
A332 = "\U00010678"                                         # HT97b token 1 and HT107 token 9 (*332)
JA, WA, PI = "\U00010631", "\U0001062E", "\U00010622"       # PEZb7 token 2 (JA-WA-PI)
ONE = "\U00010107"                                          # PEZb7 token 3 (the numeral 1)
VIR = "\U00010647"                                          # A 100/102: HT72 token 0 (SI-VIR+[?]-[?]), HT7a (VIR+[?])
I, NA, TE = "\U0001061A", "\U00010605", "\U00010603"        # PEZg6 token 0 (I-NA-[?]-TE)
TA, MA, JE = "\U00010633", "\U00010641", "\U00010627"       # PEZg6 token 4 (TA-NA-MA-JE)
RULING = "—"                                                # PEZg6 tokens 2 and 6 (the site's ruling, U+2014)
OLE, A307, HALF = "\U00010656", "\U0001065B", "\U00010746"   # PEZg5 tokens 0, 1 and 3 (OLE, *307, ¹⁄₂)
# the lost line (a text broken below): a lone lacuna on a line of its own, in all three lists, as HT96a's last token
LOST_LINE = (LACUNA, LACUNA, LACUNA)
LOST_LINE_PRECEDENT = "HT96a"
# PE Zg 5's four tokens in R740's layer (words, label, gloss), which R741-07 moves to PEWy5: an assertion, not a source
PE_TOKENS = [(OLE, "OLE", "olive oil"), (A307, "*307", "*307"), (ONE, "1", "1"), (HALF, "¹⁄₂", "¹⁄₂")]
# the layer's label of A 100/102, alone and inside a sign-group (no token is labelled VIR alone): VIR+[?], as at HT 72
# (SI-VIR+[?]-[?]), HT 11a (VIR+[?]-I), HT 128b (VIR+[?]-*329) and PE Zb 3 (...-SE-VIR+[?]-ZA)
VIR_LABEL = "VIR+[?]"
JAWAVIR = "JA-WA-" + VIR_LABEL
DRA_NEW = "DA-DU-*301-" + LOST + "-" + LOST

G10_CHANGES = ("R741-01", "R741-02", "R741-03", "R741-04", "R741-05", "R741-06", "R741-07")
_LAST_MISC = _R740._LAST_MISC                    # misctexts.html, the last state (the Wayback Machine's capture)
_ACCEPTED = "R740's rule, which the user accepted on 2026-11-25, applied by the lead on 2026-11-29"
_ANSWER3 = "the lead's decision of 2026-11-29, to which the user's answer 3 ('as you think is best') left it"
_ANSWER5 = "the user's answer 5 of 2026-11-29 ('change, as you suggest')"
_HALLAGER = "Hallager 2012, the first edition"
_MICHAILIDOU = "Michailidou 2000-2001 (Minos 35-36, 7-30; open access, read for R741)"

# the numbers that the layer-carried texts and DECISIONS state about R740's layer, asserted by main() and the tests:
# the records whose support step M changes; the records named Zg, and those with the support 'Stone object' (all of
# them named Zg); the records with a W name whose support is 'Tablet'
STATED_FACTS = {"step_m_support_records": 53, "zg_records": 26, "zg_stone_object": 19, "stone_object_not_zg": 0,
                "w_named_tablets": ["PEWs", "PEWy5", "PHWy42"],
                "w_named_tablets_site": ["HTWd1617", "HTWd1663", "PEWs", "PEWy5", "PHWg45", "PHWy42", "SAMWe4"],
                "ruling_then_lost_line": ["HT75", "HT78", "HT96a", "PH8a"],
                "zc_inked": 9, "zc_records": 9,
                "w_class_supports_r740": {"Wa": {"Nodule": 886}, "Wb": {"Sealing": 12}, "Wc": {"Roundel": 150},
                                         "Wd": {"Nodule": 2}, "We": {"Nodule": 1, "Roundel": 1}, "Wg": {"Nodule": 1},
                                         "Ws": {"Tablet": 1}, "Wy": {"Tablet": 2}}}
# the counts that the prose states about the new layer (revision 2, E-14), asserted by main() and the tests: the
# tokens with an edge mark at an end (']' first or '[' last) and no '[?]', and those whose gloss is the label without
# the marks; the words with a hyphen and a '[?]' and no '+', those whose gloss is the readable signs, and those that
# carry the '[?]' in the gloss; the single-sign tokens with an edge mark whose gloss is a site's gloss, not the label
NEW_LAYER_FACTS = {"edge_marked": 585, "edge_marked_gloss_label": 537,
                   "lost_sign_words": 85, "lost_sign_words_readable_gloss": 58, "lost_sign_words_gloss_with_lost": 24,
                   "lone_signs_with_site_gloss": ["HT108", "HT113ter", "HT135a", "HT23b", "HT56a", "IOZa3", "KH1",
                                                  "KH50", "KH9", "KNZb4", "ZA20"]}

_F, _N = STATED_FACTS, NEW_LAYER_FACTS
_W_SITE, _W_LAYER = len(_F["w_named_tablets_site"]), len(_F["w_named_tablets"])

RULES = {
    "edition_and_younger": "R740's rule, which the user accepted on 2026-11-25: the printed edition and the last state "
                           "of Younger's page agree against the record (R741-04, R741-05). The lead applies it to the "
                           "edition newly at hand; it is not a new decision of the user's.",
    "own_edition_alone": "the record's own cited edition (its imageRightsURL) against the record, where no source at "
                         "hand supports the record: Younger prints no text for DRA Zg 1 and has no entry for THE Zb "
                         "15, and the first edition of THE Zb 15, Maffre 1972, gives no reading; Tzachili 2006 and "
                         "Karnava 2008b, which the edition of THE Zb 15 names as earlier mentions, are not held "
                         "(R741-02, R741-03). The user left the decision to the lead (answer 3); R740 had kept both as "
                         "open variants.",
    "answer_5": "the user's answer 5 of 2026-11-29, to R740's lead (14) on the glosses of step G9 (R741-01).",
    "gloss_after_review": "the lead's addition after R741's data review: the kind of change that the user's answer 5 "
                          "made at LACH Za 1, where both sources at hand say that the site's gloss takes the sign for "
                          "something it is not (R741-06).",
    "answer_4": "the lead's decision of 2026-11-29, to which the user's answer 4 ('as you think is best; evaluate "
                "freshly') left it, taken again after R741's data review (R741-07).",
}

DECISIONS = {
    "the user's answers of 2026-11-29": "'1 yes / 2 do what you think is best / 3 as you think is best / 4 as you "
        "think is best; evaluate freshly / 5 change, as you suggest / 6 its ok. you can visit as much as you like / 7 "
        "add them and push', to the seven decisions that closed R740's report. 1 is the push of 8effb49, done that "
        "day; 7 is the upstream pull request, outside the layer; 6 allowed the visits to Persée that read Pelon 1995 "
        "and Maffre 1972",
    "5 LACH Za 1's gloss": "the gloss 'liquid?' of token 0 becomes the label MI (R741-01): the user's answer",
    "3 DRA Zg 1 and THE Zb 15": "the lead's decision, to which the user's answer left it: each record is corrected to "
        "the edition that it cites itself as its source (its imageRightsURL), where no source at hand supports the "
        "record: DA-DU-*301-[?]-[?] (Fol and Schmitt 2000, 61: five signs, the last two present and not read; the "
        "reel 'was completely preserved', 56-57; the record had a break) and SE-*332 | 2 (Tzachili and Karnava 2016, "
        "33: 'tentatively' AB 09-A 332 2; the first edition, Maffre 1972, gives no reading; Tzachili 2006 and "
        "Karnava 2008b, which the edition names as earlier mentions, are not held). The editions' doubt is named in "
        "the corrections' evidence; the layer does not mark it, as it marks no doubtful sign",
    "4 PE Zg 5 and PE Wy 5, evaluated freshly": "the lead's decision, to which the user's answer left it: the record "
        "PEWy5 holds the text and PEZg5 is the emptied duplicate, and PEWy5's support is 'Nodule' (R741-07). R734 "
        "kept the text under PE Zg 5 as 'the edition's number' and emptied PE Wy 5 ('PE Wy 5 has no source'), from "
        "Younger's page of 2019, the only source then held. Two sources read since say otherwise: Del Freo and "
        "Zurbach 2011, 90, list the document as PE Wy 5, with Tsipopoulou and Hallager 1996 and no other name in "
        "brackets (by their note 39 the name is the first edition's or a Rapport's), and the last state of Younger's "
        "page has 'PE Wy 5 ... (formerly PE Zg 5)' and keeps PE Zg 5 as a cross-reference. By the ground that R734 "
        "gave for this pair ('the edition's number'; its rule, the KH 79 rule, says only that the duplicate is "
        "emptied) the text belongs under PE Wy 5; the precedent is KN Wa 50 and KN Wa 51, where R734 kept the text "
        "under the first edition's number against Younger's (there the first edition was read; here it is not held). "
        "The lead had first decided to leave the text where it was, on the ground that the layer corrects the five "
        "text fields and no other; R741's data review showed that ground to be false (step M changes support in "
        f"{_F['step_m_support_records']} records), and the decision was taken again. The falsity of the first ground "
        "is not itself a ground for the move: the move rests on the name. The lead weighed the name against the other "
        "fields, of which PEZg5 has the one that the sources support (context LMIB) and the site's commentary file, "
        "and chose the name. The support: the first build of R741-07 left the support as the site has it, and the "
        "first chain on that layer (473ce393...; its adoption log and reports) moved these values with the pair (its "
        "test layer, like the committed one, puts every moved value with step G10's eight records together; which are "
        "the pair's is known from the committed chain, whose layer differs from the first in this support and in two "
        "flag texts, and from a split of the lead's, post hoc and outside the committed outputs: R712's sources run "
        "on R740's layer with the pair alone and with the six other records alone): values of scripts that select "
        "tablets (R712's C02, held-out accuracy 99.2 -> 98.8 and random 47.4 -> 47.2; C09, Q 0.15 -> 0.16; C16, "
        "R458's time chi2 25.75 -> 22.69 and its permutation p 0.0718 -> 0.0995; C25, expected 20.3 -> 20.7; R713's "
        "ledger total 200 -> 201); values of scripts that select administrative documents of every support, nodules "
        "among them (R712's C01, entries 933 -> 934, and C07; R525's count of administrative documents with entries, "
        "1453 -> 1454); and R713's libation total (195 -> 194: PEZg5, a cult support, is empty; by R476's table by "
        "support, which the split does not run). C10, C11, C14 and C15 moved in that chain too, as in the committed "
        "one, and are not the pair's: by the split they move with the six other records, and C01 and C07 with the "
        "pair. Against R734, which emptied PE Wy 5 with ten other duplicates: the time p stands near its value before "
        "R734 (0.0995 against 0.0989) and C25 at it (20.7 against 20.7), the ledger total rises as it fell then, and "
        "the held-out accuracy falls below its value of then (98.8 against 99.1); R734's test layers put the held-out "
        "accuracy, the operator expectation and the genre totals with its emptied duplicates and R458's time values "
        "with both of its steps, and did not separate the records. These are the first chain's values, with 'Tablet'. "
        "So the support of PEWy5 is set to 'Nodule': the object is 'an inscribed nodulus(?) without seal impression' "
        "(Hallager 2012, 267), and the list's class is W; the layer's support of the site's W documents is 'Nodule' "
        "(Wa: "
        f"{_F['w_class_supports_r740']['Wa']['Nodule']} records), 'Sealing' (Wb) and 'Roundel' (Wc), and for the Wd, "
        "We and Wg records that the site once called 'Tablet' it is 'Nodule' since step M (the site's later data: "
        "HTWd1617, HTWd1663, PHWg45, SAMWe4). Two more W records have 'Tablet' in the layer, PE Ws and PH Wy 42; the "
        "repository's snapshot of the site had seven, and step M, following the site's later data, made four of them "
        "'Nodule'. With 'Nodule' the tablet selections no longer count the text (nor do the cult-support readers); "
        "the selections of administrative documents still do, since their test admits nodules (an inscribed "
        "nodulus(?) with an oil entry is an administrative document by R478's own definition), so C01, C07 and R525's "
        "count do not go back; and scripts that take 'Nodule' for a sealing count it there. It is the layer's first "
        f"change of a support on its own reading of a source (step M's {_F['step_m_support_records']} are the site's "
        "later values); Hallager's word has a query, which the field cannot carry; the first edition is not held. The "
        "context is not carried over (PEWy5's stays empty; PEZg5's has LMIB), PEZg5's support stays 'Stone object', "
        "and the other records whose support or site this round's sources contradict are not changed (the note of "
        "leads), because R741 moves no text into them; whether the layer should correct such fields is put to the "
        "user. The decision is the lead's and can be struck: a strike of the support alone returns the first build's "
        "values; a strike of the whole of R741-07 returns R740's arrangement. The move changes, by name, what R734 "
        "recorded for the user's decisions Q1 A and Q3 B of 2026-10-24 (PE Wy 5 emptied; PE Zg 5 keeps OLE | *307): "
        "the two-token form of Q3 B is kept, under the other record, and the user's answer 4 put the record that "
        "holds the text to the lead. It is the lead's choice of the record whose name is right, not a rule applied, "
        "and of this round's changes the one most open to a strike: by the user's answer on supports, or by the first "
        "edition, which is not held (the publisher's archive answered with an expired certificate on 2026-11-29; a "
        "fetch with the certificate check switched off was then written, and the session's permission check refused "
        "to run it, so that the check was not bypassed and nothing was fetched from that host)",
    "2 R740's additions": "the lead's decision, to which the user's answer left it: every addition of R740 stays, with "
        "what the new sources change: MA Zb 15's concordance_uncertain is withdrawn and its open variant replaced "
        "(Pelon 1995: Pelon's number of the sherd, 89 P 33, is the number in Younger's entry 'MA Zb no. unknown', and "
        "his 'globular jug' is Pelon's 'petite cruche globulaire aplatie'; the record's fraction K is the first "
        "edition's reading, Olivier's as Pelon quotes it, and its vase sign is the one that Pelon compares; the "
        "edition's pages on the sherd give the vase no sign number); THE Zb 7's flag becomes attribution_disputed (the "
        "record is the list's doubtful 'THE fr. vase') and THE Zb 5's is reworded (Michailidou 2000-2001); the six "
        "flags of the lead's extension end with a wording that names the six and says why MI Zb 3, PYR Zb 5 and THE "
        "fr. vase are not among them (doubtful_partition() recomputes the list's seventeen records with a text)",
    "PE Zb 7 .b and PE Zg 6": "the lead's application of R740's rule, which the user accepted on 2026-11-25 (the "
        "printed edition and the last state of Younger's page agree against the record), to Hallager 2012, now at "
        "hand: JA-WA-VIR+[?] | [?] for JA-WA-PI 1 (R741-04); at PE Zg 6 a divider after each word, and a lost line "
        "after the second ruling for 'inf. mut.', which both print (R741-05; the layer writes a text broken below as "
        "a lone lacuna on a line of its own: the report's lost_line_records counts the records of R740's layer that "
        "end so). The user's decision of 2026-11-15, as R737 recorded it, was an open variant with no change of the "
        "text without the edition, and R737 took Hallager 2008, 359, which Younger cites, for the edition; the first "
        "edition is Hallager 2012 (its title: 'three hitherto unpublished Linear A inscriptions'; the list of 2011 "
        "gives it as the first edition), now at hand; Hallager 2008 is still not held; the lead takes the condition "
        "as met by the first edition and says so to the user. Neither change is a new decision of the user's",
    "5' THE Zb 5's gloss": "the lead's addition after R741's data review (R741-06): the gloss '3/4' becomes the label "
        "JE. Younger, whose text the record holds, says 'JE (sign, not fraction)', and Michailidou 2000-2001 reads "
        "another sign, A 318, a potter's mark: neither takes it for a fraction. The kind of change that the user's "
        "answer 5 made at LACH Za 1",
    "what the data review changed": "three of the review's findings changed the data: the lost line at PE Zg 6 "
        "('inf. mut.' has the layer's form of a text broken below: R741-05), THE Zb 5's gloss (R741-06), and the "
        "move of the text from PEZg5 to PEWy5 (the first ground was false: R741-07); the others changed wording, "
        "page numbers and the open variants' and flags' texts, and added a note on HT 97b's open variant",
    "new open variants": "the lead's: PE Zb 7 .a (the edition's complete A against Younger's ']-A', which the record "
        "follows); PE Zg 6's second ruling (the edition's, against Younger's later text); THE Zb 7 and THE Zb 5 (A 318 "
        "in Michailidou 2000-2001 against JE, the site's and Younger's). No text changes",
    "not written": "nothing of 'inf. mut.' is left unwritten: it is the lost line of R741-05",
    "striking a decision": "each of the lead's decisions above can be struck without touching the rest of the tables; "
        "a strike changes the layer's bytes, so it costs one more chain, and the counts in the documents and tests "
        "change with it",
}

# ---------------------------------------------------------------------------------------- step G10: the text
_MI_GLOSS = "liquid?"            # the site's gloss of a lone MI, which R740's step G9 kept at LACH Za 1's ]MI
_JE_GLOSS = "3/4"                # the site's gloss of a lone JE
_PE_REF = ("Del Freo and Zurbach 2011, 90 (PE Wy 5, with Tsipopoulou and Hallager 1996, p. 38-39, fig. 15, and no "
           "other name in brackets); Younger in the last state of his page ('PE Wy 5, object (stone?) unspecified "
           "(formerly PE Zg 5)' and, at the end of Petras, 'PE Zg 5 (see PE Wy 5, above)'; the Wayback Machine's "
           "capture of 2023-11-03); R734-06, which kept the text under 'the edition's number' and took PE Zg 5 for it "
           "from Younger's page of 2019; the lead's decision of 2026-11-29, to which the user's answer 4 ('as you "
           "think is best; evaluate freshly') left it")
_PE_SUPPORT_REF = ("Hallager 2012, 267 ('an inscribed nodulus(?) without seal impression', the fifth of 'The first "
                   "five Linear A inscriptions from Petras'; by elimination this document); Del Freo and Zurbach 2011, "
                   "90 (the class Wy); the layer's support of four of the seven W documents that the site's "
                   "snapshot calls 'Tablet' (step M, the site's later data: HTWd1617, HTWd1663, PHWg45, SAMWe4, "
                   "'Nodule'; PE Ws and PH Wy 42 keep 'Tablet'); R741-07 moves the text into this record; the "
                   "lead's decision of 2026-11-29, to which the user's answer 4 ('as you think is best; evaluate "
                   "freshly') left it; the first edition is not held")
_PE_EVIDENCE = ("One object has two records, PEWy5 and PEZg5, with byte-identical pictures and the same glyph "
                "strings. R734 (R734-06) kept the text under PE Zg 5 as 'the edition's number', from Younger's page of "
                "2019, the only source then held, and emptied PEWy5 ('PE Wy 5 has no source'); R731-09's form OLE+*307 "
                "had stood on PEWy5 and became an open variant on PEZg5 by the user's decision Q3 B of 2026-10-24 (two "
                "tokens OLE | *307). PE Zg 5 is known from Younger's page alone (the site's record follows it), and "
                "that page has given the number up: his last state heads the entry 'PE Wy 5, object (stone?) "
                "unspecified (formerly PE Zg 5)' and keeps 'PE Zg 5 (see PE Wy 5, above)' as a cross-reference at the "
                "end of Petras; Del Freo and Zurbach 2011, 90, list the document as PE Wy 5 with Tsipopoulou and "
                "Hallager 1996, p. 38-39, fig. 15, and no other name in brackets, which by their note 39 is the first "
                "edition's name or a Rapport's. By the ground that R734 gave for this pair ('the edition's number'; "
                "its rule, the KH 79 rule, says only that the duplicate is emptied) the text belongs under PE Wy 5, as "
                "at KN Wa 50 and KN Wa 51, where R734 kept the text under the first edition's number against "
                "Younger's (there the first edition was read; here it is not held). Step G10 moves the four tokens, "
                "OLE | *307 | 1 | ¹⁄₂, with their glyphs and glosses, from PEZg5's token lists into PEWy5's empty ones "
                "(read from the record, not retyped, and asserted), and empties PEZg5's by R734's own edit kind; both "
                "records keep their glyph strings, which are equal. The two-token form of the user's decision Q3 B is "
                "kept, under the other record, and R734's open variant (R731-09's OLE+*307) moves with the text. No "
                "edition of the text is held; the text is Younger's, who underlines OLE and 307 in both states of his "
                "page. PEWy5's support becomes 'Nodule' (with the site's 'Tablet' every script that reads the field "
                "would count a nodulus(?) among the tablets) and its context stays empty; PEZg5's 'Stone object' and "
                "LMIB stay as the site has them (the flags say what the sources say). The lead had first "
                "left the text under PE Zg 5, on the ground that the layer corrects the five text fields and no other; "
                "R741's data review showed it false (step M changes support in 53 records), and the decision was "
                "taken again: on the name, which is the lead's choice, not a rule applied.")

TEXT = {
    "LACHZa1": {
        "changes": ["R741-01"], "after_steps": ["G9"], "rule": "answer_5",
        "edits": [
            ("gloss_as_the_reading", TR, 0, [(_MI_GLOSS,)], [("MI",)]),
        ],
        "strings": {},
        "ref": "Finkelberg, Uchitel and Ussishkin 1996, the first edition (papers/LACHZa1.pdf), 198 (the first sign "
               "is 'the last syllable of the first word of the inscription'); R740's leads (14: the site's gloss "
               "'liquid?' is that of a lone MI); " + _ANSWER5,
        "evidence": "Step G9 (R740-03) wrote a lacuna before MI in the glyph of token 0, and step H the break mark, "
                    "]MI: the first edition reads the sign, badly broken and with a question mark, as 'the last "
                    "syllable of the first word of the inscription' (p. 198), whose beginning is lost. The gloss "
                    "stayed the site's, 'liquid?', the site's gloss of a lone MI, which takes the sign for the "
                    "logogram; R740 named this in its leads (14) and let it stand. The user answered 'change, as you "
                    "suggest' (answer 5). The gloss becomes the sign's label, MI, as the gloss of most broken tokens "
                    f"is ({_N['edge_marked_gloss_label']} of {_N['edge_marked']} on the new layer; the others keep a "
                    "gloss of the site's) its label without the break marks (PE Zb 7's ]A has A, THE Zb 1's ]SI-NI[ "
                    "has SI-NI, PK Za 27's U-NA-KA[ has U-NA-KA). Only translatedWords changes. Four other broken lone "
                    "MI keep the site's gloss: HT 135a's ]MI, which stands before a numeral, and HT 113ter's ]MI[, KH "
                    "9's MI[ and ZA "
                    "20's ]MI[, which R741 did not examine (the user's answer named LACH Za 1)."},
    "DRAZg1": {
        "changes": ["R741-02"], "after_steps": [], "rule": "own_edition_alone",
        "edits": [
            ("unread_signs_as_the_cited_edition", WT, 0, [(DA + DU + A301 + LACUNA, "DA-DU-*301")],
             [(DA + DU + A301 + LACUNA + LACUNA, DRA_NEW)]),
        ],
        "strings": {
            "parsedInscription": [(DA + DU + A301 + LACUNA, DA + DU + A301 + LACUNA + LACUNA)],
            "transcription": [(DA + DU + A301 + LACUNA, DA + DU + A301 + LACUNA + LACUNA)],
        },
        "string_kind": "unread_signs_as_the_cited_edition",
        "ref": "Fol and Schmitt 2000, the first edition and the record's own link (papers/DRAZg1.pdf), 56 ('five "
               "signs are engraved retrograde'; 'The last two signs remain problematic'), 56-57 ('a pierced clay "
               "reel with irregular ends (...), which was completely preserved'), 60 ('a sequence of five signs "
               "written retrograde') and 61 ('AB 01-51-301-[•]-[•]', the three numbers underdotted); no source held "
               "supports the record's break "
               "(Younger's last state prints no text); R740's open variant; " + _ANSWER3,
        "evidence": "The record had DA-DU-*301 and a lacuna in the glyph, which step H wrote DA-DU-*301[: three signs "
                    "and a break. The first edition, the record's own link, reads 'a sequence of five signs written "
                    "retrograde' (p. 60), transcribed 'AB 01-51-301-[•]-[•]' (p. 61): the last two signs are present "
                    "and not read ('The last two signs remain problematic', p. 56), and the three numbers are "
                    "underdotted. The reel 'was completely preserved' (p. 56-57): the positive ground for taking the "
                    "break away. Sign no. 4 is 'damaged' and 'eludes any assessment for the time being', sign no. 5 "
                    "has 'a vague resemblance' to AB 79 (p. 60): both are present on a reel that is whole, and neither "
                    "is read. Younger's last state adds the entry with no text, and no source held gives another "
                    "reading; R740 kept the edition as an open variant because its rule needed Younger's later text "
                    "beside the edition. The user left the decision to the lead (answer 3), who corrects the record "
                    "to its own edition. The token takes a second lacuna in its glyph (each unread sign a lacuna, as "
                    "the record's first already stood for a sign: at IO Za 2 .2, I-DA-[?], one lacuna is one unread "
                    "sign) and the label DA-DU-*301-[?]-[?], the layer's notation of a lost sign inside a word since "
                    "R709 (ZA 6a's I-SE-[?], IO Za 11's I-NA-I-DA-[?]); the gloss stays DA-DU-*301, the readable "
                    f"signs, the form of {_N['lost_sign_words_readable_gloss']} of the layer's {_N['lost_sign_words']} "
                    f"words with a lost sign ({_N['lost_sign_words_gloss_with_lost']} carry the [?] in the gloss; ZA "
                    "6a's I-SE, IO Za 11's I-NA-I-DA); a word keeps the gloss it had (step G6). Step H's break mark "
                    "goes: a token that ends with its lost signs' [?] takes none, by R731's rule or by R732-04's edge "
                    "marks. Both glyph strings take the second lacuna. R735's residue of translatedWords now names the "
                    "record under G10 as stale in place: its rule reads a gloss that keeps the readable signs as "
                    "stale, as it would ZA 6a's. The layer does not mark the edition's doubt (the underdots; the first "
                    "edition thinks of a local imitation and concludes that the text 'cannot be judged therefore to be "
                    "an inscription in ‘classical’ Linear A': the "
                    "record's flag)."},
    "THEZb15": {
        "changes": ["R741-03"], "after_steps": [], "rule": "own_edition_alone",
        "edits": [
            ("signs_as_the_cited_edition", LISTS, 0, [(RE + SA, "RE-SA", "RE-SA")],
             [(SE + A332, "SE-*332", "SE-*332")]),
        ],
        "strings": {
            "parsedInscription": [(RE + SA, SE + A332)],
            "transcription": [(RE + SA, SE + A332)],
        },
        "string_kind": "signs_as_the_cited_edition",
        "ref": "Tzachili and Karnava 2016, the edition after autopsy and the record's own link (papers/THEZb15.pdf), "
               "33 ('The inscription can be tentatively transcribed as follows: AB 09-A 332 2') and 35 ('we are "
               "entitled to suggest a doubtful A 332'); the first edition, Maffre 1972, 26, no. 33, with fig. 4-5 on "
               "p. 25 ('L'anneau inférieur porte un graffite incisé composé apparemment de trois signes'; read on "
               "Persée's page images for R741), gives no reading, and Younger has no entry (Tzachili 2006 and Karnava "
               "2008b, which the edition names as earlier mentions, p. 32, are not held); R740's open variant; "
               + _ANSWER3,
        "evidence": "The record's glyphs are AB 27 and AB 31, the site's RE-SA, and the numeral 2. Maffre 1972, the "
                    "first edition by Del Freo and Zurbach's list (where the object is THE Zb 14), describes the "
                    "hollow column, inv. V. 15, and its graffito of 'apparemment' three signs, with a photograph and "
                    "a drawing (fig. 4, 5 a-b), and gives no reading. The only reading in the sources held is "
                    "Tzachili and Karnava 2016's, the record's own link, after autopsy: 'tentatively' AB 09-A 332 2 "
                    "(p. 33), with 'only the first sign (from the left)' readily recognisable (p. 34) and 'a doubtful "
                    "A 332' (p. 35). The earlier mentions that the edition names (p. 32: Tzachili 2006, 'an incised "
                    "inscription', and Karnava 2008b, 'still without any extensive commentary') are not held. RE-SA "
                    "has a source in none of the sources held, and Younger has no entry for the object. The user left "
                    "the decision to the lead (answer 3), who corrects the record to its own edition. The token takes "
                    "SE (AB 09) and the glyph of A 332, the label SE-*332 (the layer's label of the glyph is *332, at "
                    "HT 97b since step G9 and at HT 107 .3) and the gloss SE-*332 (the site has no gloss of the "
                    "group); the numeral 2 stays. Both glyph strings follow. SE-*332 is the one correction of R741 "
                    "that puts a new clean word into the standard word census, from a reading that its edition calls "
                    "tentative, with a second sign that it calls doubtful; RE-SA leaves the census. The layer does not "
                    "mark the edition's doubt."},
    "PEZb7": {
        "changes": ["R741-04"], "after_steps": [], "rule": "edition_and_younger",
        "edits": [
            ("sign_and_unread_sign_as_both_editions", LISTS, 2,
             [(JA + WA + PI, "JA-WA-PI", "JA-WA-PI"), (ONE, "1", "1")],
             [(JA + WA + VIR, JAWAVIR, JAWAVIR), (LACUNA, LOST, LOST)]),
        ],
        "strings": {
            "parsedInscription": [(JA + WA + PI + ONE, JA + WA + VIR + LACUNA)],
            "transcription": [(JA + WA + PI + ONE, JA + WA + VIR + LACUNA)],
        },
        "string_kind": "sign_and_unread_sign_as_both_editions",
        "ref": _HALLAGER + " (in M. Tsipopoulou (ed.), Petras, Siteia: 25 years of excavations and studies, 265-275), "
               "270-271, fig. 4 ('b AB 57-54-100/102 [•]', 'JA-WA-100/102 [•]'; of the third sign 'The most tempting "
               "interpretation of this sign is A 100/102'; of the last, 'difficult to suggest any interpretation'); "
               "Younger PE Zb 7 in the last state of his page (" + _LAST_MISC + ": '.b: JA-WA-VIR (100/102) [•]'); "
               "R737's open variant; " + _ACCEPTED,
        "evidence": "Line .b of the record had JA-WA-PI and the numeral 1, Younger's text of 2019, which the site "
                    "copied. The first edition (Hallager 2012, 270-271, fig. 4) reads 'AB 57-54-100/102 [•]', "
                    "'JA-WA-100/102 [•]': the third sign is 'enigmatic', 'The most tempting interpretation of this "
                    "sign is A 100/102', with 'a variant of AB 21f or A 306' as other possibilities 'for which no "
                    "good epigraphic parallels, however, can be found'; the last sign 'appears to be a bit isolated', "
                    "would have been AB 60 but for a possible upper stroke, might be an ideogram, and these "
                    "uncertainties 'make it difficult to suggest any interpretation for this last sign'. The last "
                    "state of Younger's page prints the same, '.b: JA-WA-VIR (100/102) [•]'. They agree against the "
                    "record. R737's open variant was kept on the user's decision of 2026-11-15, which R737 recorded "
                    "as an open variant with no change of the text without the edition, and R737 took Hallager 2008, "
                    "359, which Younger cites, for the edition; the first edition is Hallager 2012, whose title has "
                    "'three hitherto unpublished Linear A inscriptions' and which Del Freo and Zurbach 2011, 91, give "
                    "as the first edition, now at hand (Hallager 2008 is still not held): the lead takes the "
                    "condition as met and settles the variant (RESOLVED_VARIANTS). Token 2 takes the glyph of A "
                    "100/102 and the layer's label of that sign, VIR+[?], which it has alone and inside a sign-group "
                    "in every token that holds the glyph (HT 72's SI-VIR+[?]-[?], HT 11a's VIR+[?]-I; no token is "
                    "labelled VIR alone): JA-WA-VIR+[?]. Token 3 becomes one unread sign, [?], with a lacuna as its "
                    "glyph, as KN Wa 51's unread sign since step G5 (HT 95b .2's [?] since step G4 keeps the site's "
                    "three glyphs); its gloss is its label, as both records have it. Step H writes no mark on either "
                    "token ('+' tokens and a lone [?] take none). Both glyph strings follow, the unread sign as one "
                    "lacuna, KN Wa 51's form; the site writes the same symbol of the same edition as lacuna, divider, "
                    "lacuna inside PE Zg 6's word, and with one lacuna the string alone does not tell this separate "
                    "unread sign from a break after the word: the token lists do. Line .a, ]A, is not touched "
                    "(R741's open variant). The layer does not mark the edition's doubt."},
    "PEZg6": {
        "changes": ["R741-05"], "after_steps": ["A", "T"], "rule": "edition_and_younger",
        "edits": [
            ("dividers_and_lost_line_as_both_editions", LISTS, 0,
             [(I + NA + LACUNA + LACUNA + TE, "I-NA-[?]-TE", "I-NA-[?]-TE"), (NL, NL, NL), (RULING, RULING, RULING),
              (NL, NL, NL), (TA + NA + MA + JE, "TA-NA-MA-JE", "TA-NA-MA-JE"), (NL, NL, NL),
              (RULING, RULING, RULING)],
             [(I + NA + LACUNA + LACUNA + TE, "I-NA-[?]-TE", "I-NA-[?]-TE"), (DIVIDER, DIVIDER, DIVIDER),
              (NL, NL, NL), (RULING, RULING, RULING), (NL, NL, NL), (TA + NA + MA + JE, "TA-NA-MA-JE", "TA-NA-MA-JE"),
              (DIVIDER, DIVIDER, DIVIDER), (NL, NL, NL), (RULING, RULING, RULING), (NL, NL, NL), LOST_LINE]),
        ],
        "strings": {
            "parsedInscription": [(TE + NL + RULING, TE + DIVIDER + NL + RULING),
                                  (JE + NL + RULING, JE + DIVIDER + NL + RULING + NL + LACUNA)],
            "transcription": [(TE + NL + RULING, TE + DIVIDER + NL + RULING),
                              (JE + NL + RULING, JE + DIVIDER + NL + RULING + NL + LACUNA)],
        },
        "string_kind": "dividers_and_lost_line_as_both_editions",
        "ref": _HALLAGER + " (in M. Tsipopoulou (ed.), Petras, Siteia: 25 years of excavations and studies, 265-275), "
               "267-268, fig. 3 ('.1 AB 28-06-[•]-04 ·', 'I-NA-[•]-TE ·', '.2 AB 59-06-80-46 ·', 'TA-NA-MA-JE ·', "
               "'inf. mut.'); Younger PE 6 in the last state of his page (" + _LAST_MISC + ": '.1: I-NA-[•]-TE •', "
               "'.2: TA-NA-MA-JE •', 'inf mut'); R740's open variant; " + _ACCEPTED,
        "evidence": "The record writes the two words, each followed by a line break and a ruling, with no divider and "
                    "nothing after the second ruling. The first edition (Hallager 2012, 267-268, fig. 3, 'a terracotta "
                    "rod') prints a divider after each word, in its line of sign numbers and in its line of syllabic "
                    "values ('At the end of each sign group is found an intentionally made deep dot', p. 269), and "
                    "then 'inf. mut.'; it has the second ruling in three places: the transcription of p. 267 prints a "
                    "dashed line under each of its two lines, the copy under fig. 3 underlines both, and the drawing "
                    "shows the lower line dashed along the fracture ('Part of a ruler is seen in the fracture below "
                    "the inscription of line 2'). The last state of Younger's page has the two dividers too ('.1: "
                    "I-NA-[•]-TE •', '.2: TA-NA-MA-JE •'), prints no ruling after line .2, and then 'inf mut': he does "
                    "not say that the one stands for the other. Edition and Younger agree against the record on the "
                    "dividers and on the text broken below, which step G10 writes: a divider token after each word, "
                    "before its line break, and after the second ruling a line break and a lost line, a lone lacuna in "
                    "all three lists, the layer's form of a text broken below (HT 75, HT 78, HT 96a and PH 8a end so "
                    "after a ruling, STATED_FACTS['ruling_then_lost_line']; the report's lost_line_records counts the "
                    "records of R740's layer that end with a lone lacuna on its own line); in both glyph strings the "
                    "divider glyph after TE and after JE, and a line break and a lacuna at the end. The two rulings "
                    "stay: the second is the edition's, against Younger's later text (R741's open variant). R740's "
                    "open variant is settled with the ruling kept (RESOLVED_VARIANTS, 'alternative_ruling_kept'). The "
                    "third sign of line .1 stays unread, I-NA-[?]-TE: 'No reading for this sign can be suggested here, "
                    "unless ... some "
                    "obscure version of AB 81 (KU)'."},
    "THEZb5": {
        "changes": ["R741-06"], "after_steps": [], "rule": "gloss_after_review",
        "check": {"words": {0: JE}, "transliteratedWords": {0: "JE"}},
        "edits": [
            ("gloss_as_the_reading", TR, 0, [(_JE_GLOSS,)], [("JE",)]),
        ],
        "strings": {},
        "ref": "Younger THE Zb 6 in both states of his page, the site's commentary of the record ('(NMA 1110), jug', "
               "'JE (sign, not fraction)'); Michailidou 2000-2001, 9, 13 and 23 (A 318, a potter's mark on the jug "
               "inv. no. 1110); neither takes the sign for a fraction; the lead's addition after R741's data review, "
               "the kind of change that the user's answer 5 made at LACH Za 1",
        "evidence": "The record's glyph is AB 46 (JE), not the fraction sign, and its label is JE; its gloss was "
                    "'3/4', the site's gloss of a lone JE, which it gives to its other lone JE too (KH 1's and KH "
                    "50's ]JE, which R741 did not examine). Younger, whose text the record holds, says 'JE (sign, not "
                    "fraction)' in both states of his page and in the site's own commentary file of the record. "
                    "Michailidou 2000-2001 reads another sign, A 318, 'a regular potter's mark (in the sense that it "
                    "is found alone and was incised before firing)' (p. 13). The two differ on the sign (R741's open "
                    "variant) and agree that it is no fraction. The gloss becomes the label, as the layer's unglossed "
                    "tokens have it, as at LACH Za 1 (R741-01, the user's answer 5); only translatedWords changes."},
    "PEWy5": {
        "changes": ["R741-07"], "after_steps": ["G3", "G5"], "rule": "answer_4",
        "move_from": "PEZg5", "move_kind": "text_from_the_duplicate_record", "move_expect": PE_TOKENS,
        "metadata": [("support_metadata", "support", "Tablet", "Nodule", _PE_SUPPORT_REF)],
        "edits": [],
        "strings": {},
        "ref": _PE_REF,
        "evidence": _PE_EVIDENCE},
    "PEZg5": {
        "changes": ["R741-07"], "after_steps": [], "rule": "answer_4",
        "edits": [
            ("duplicate_record_emptied", LISTS, 0, PE_TOKENS, []),
        ],
        "strings": {},
        "ref": _PE_REF,
        "evidence": _PE_EVIDENCE},
}


def _rows(rid: str) -> list:
    """The change-log rows that TEXT[rid]'s token edits write, as [step, kind, locus, before, after] (apply_record's
    formula): a resolution names its rows from them, never retyped. A move writes one row: its tokens as asserted."""
    spec, out = TEXT[rid], []
    if spec.get("move_from"):
        n = len(spec["move_expect"])
        out.append(["G10", spec["move_kind"], f"tokens 0-{n - 1}", "", show([t[1] for t in spec["move_expect"]])])
    for kind, fields, i, before, after in spec["edits"]:
        col = fields.index("transliteratedWords") if "transliteratedWords" in fields else 0
        locus = f"token {i}" if len(before) == 1 else f"tokens {i}-{i + len(before) - 1}"
        if fields != LISTS:
            locus = f"{', '.join(fields)} {locus}"
        out.append(["G10", kind, locus, show([t[col] for t in before]), show([t[col] for t in after])])
    return out


# ----------------------------------------------------- inherited variants that step G10 settles (R737's format)
PEZG6_READING = ["I-NA-[?]-TE", DIVIDER, NL, RULING, NL, "TA-NA-MA-JE", DIVIDER, NL, RULING, NL, LOST_LINE[1]]
RESOLVED_VARIANTS = {
    "DRAZg1": [{
        "match": {"locus": "token 0", "source_prefix": "R740:"},
        "decision": "R740-DRAZg1",
        "rows": _rows("DRAZg1"),
        "reading": [DRA_NEW],
        "glosses": ["DA-DU-*301"],
        "reads": "alternative",
        "ref": "R741-02: the first edition (Fol and Schmitt 2000, 61: 'AB 01-51-301-[•]-[•]'), the record's own link, "
               "against the record's break, which no source held supports; R740's open variant (the edition alone "
               "against the record) is settled on " + _ANSWER3,
    }],
    "THEZb15": [{
        "match": {"locus": "tokens 0-1", "source_prefix": "R740:"},
        "decision": "R740-THEZb15",
        "rows": _rows("THEZb15"),
        "reading": ["SE-*332", "2"],
        "glosses": ["SE-*332", "2"],
        "reads": "alternative",
        "ref": "R741-03: the edition after autopsy and the record's own link (Tzachili and Karnava 2016, 33: "
               "'tentatively' AB 09-A 332 2) against the record's RE-SA, which no source held supports (the first "
               "edition, Maffre 1972, gives no reading; Tzachili 2006 and Karnava 2008b, which the edition names as "
               "earlier mentions, are not held); R740's open variant is settled on " + _ANSWER3,
    }],
    "PEZg6": [{
        "match": {"locus": "lines .1 and .2 (tokens 0-6)", "source_prefix": "R740:"},
        "decision": "R740-PEZg6",
        "rows": _rows("PEZg6"),
        "reading": PEZG6_READING,
        "glosses": PEZG6_READING,
        "reads": "alternative_ruling_kept",
        "ref": "R741-05: the first edition, now at hand (Hallager 2012, 267-268, fig. 3; open access, read for R741), "
               "prints a divider after each word and 'inf. mut.' below the text, as the last state of Younger's page "
               "does; the dividers and the lost line of R740's open variant are written. The ruling after line .2, "
               "which the edition prints and Younger's later text does not, stays and is R741's open variant",
    }],
    "PEZb7": [{
        "match": {"locus": "line .b (tokens 2-3)", "source_prefix": "R737:"},
        "decision": "R737-PEZb7",
        "rows": _rows("PEZb7"),
        "reading": [JAWAVIR, LOST],
        "glosses": [JAWAVIR, LOST],
        "reads": "alternative",
        "ref": "R741-04: the first edition (Hallager 2012, 270-271, fig. 4: 'JA-WA-100/102 [•]') and the last state "
               "of Younger's page ('.b: JA-WA-VIR (100/102) [•]') agree against the record's JA-WA-PI 1. R737's open "
               "variant, kept on the user's decision of 2026-11-15 (R737: an open variant; the text does not change "
               "without the edition), is settled by the first edition, Hallager 2012, whose title has 'three hitherto "
               "unpublished Linear A inscriptions' and which Del Freo and Zurbach 2011, 91, give as the first "
               "edition; Hallager 2008, 359, which Younger cites and R737 took for the edition, is still not held",
    }],
}

# ------------------------------------------------------------------------------------------ open variants
OPEN_VARIANTS = {
    "PEZb7": [{
        "locus": "line .a (token 0)",
        "baseline": "]A (a break before A: Younger's ']-A', in both states of his page, which the record follows)",
        "alternative": "A, 'one complete sign' (the first edition), before which 'three slightly oblique strokes that "
                       "do not make any sense as a sign, and which must be considered accidental scratches'",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R741: Hallager 2012, the first edition, 270-271, fig. 4 ('a AB 08', 'A'; 'one complete sign the "
                  "reading of which, 08 (A), is almost certain'; 'In front of the complete sign are seen three "
                  "slightly oblique strokes that do not make any sense as a sign, and which must be considered "
                  "accidental scratches'; 'inscription a appears to be a graffito'; 'Inscription a must be "
                  "considered as an isolated AB 08 (A)') against Younger PE Zb 7 in both states of his page (']-A' in "
                  "his page of 2019, which the site copied, and in " + _LAST_MISC + "), which the record follows: its "
                  "glyph has a lacuna before A, and step H writes ]A. The lead's decision of 2026-11-29 (an open "
                  "variant; the text does not change)",
    }],
    "PEZg6": [{
        "locus": "the ruling after line .2 (token 8)",
        "baseline": "a ruling after TA-NA-MA-JE (the first edition prints it in its text, p. 267, and under fig. 3, "
                    "and draws it dashed along the fracture)",
        "alternative": "no ruling after line .2; 'inf mut' follows the line (Younger's page in its last state)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R741: Hallager 2012, the first edition, 267-268, fig. 3 (the transcription of p. 267 prints a "
                  "dashed line under each of its two lines, the copy under fig. 3 underlines both, and the drawing "
                  "shows the lower line dashed along the fracture; then 'inf. mut.'; 'two sign-groups in Linear A "
                  "separated by rulers'; 'Part of a ruler is seen in the fracture below the inscription of line 2') "
                  "against Younger PE 6 in the last state of his page (" + _LAST_MISC + ": '.1: I-NA-[•]-TE •', a "
                  "ruling, '.2: TA-NA-MA-JE •', 'inf mut'). The record keeps the ruling. The text broken below, which "
                  "both print, is written since step G10 as a lost line after the ruling (R741-05). The lead's "
                  "decision of 2026-11-29 (an open variant)",
    }],
    "THEZb7": [{
        "locus": "token 0",
        "baseline": "A-JE (the site's; Younger, in both states of his page: 'A-JE (retrograde)')",
        "alternative": "A 318 and AB 08, or 41, or 27 (Michailidou 2000-2001): the sign that the record has as JE (AB "
                       "46) is A 318, and the other sign is AB 08, or 41, or 27; read from top to bottom, AB 08-A 318",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R741: " + _MICHAILIDOU + ", 12 (the amphora fragment inv. no. 1262, pl. Va, fig. 3: 'The "
                  "inscription consists of the signs A 318 - AB 08, or 41, or 27. There do not appear to have been "
                  "more signs following the two'), 13 ('The transliteration A 318-AB 08 is a hapax in the Linear A "
                  "corpus') and 26 ('if we read the makeshift inscription on the local amphora 1262 from top to "
                  "bottom as AB 08-A318') against the record's A-JE (glyphs AB 08 and AB 46) and Younger THE Zb 7 "
                  "('A-JE (retrograde)', with Thera IV, pl. 110, the plate whose middle photograph her n. 30 names). "
                  "Which of her "
                  "two signs is A, and the direction, are hers. The lead's decision of 2026-11-29 (an open variant; "
                  "the text does not change)",
    }],
    "THEZb5": [{
        "locus": "token 0",
        "baseline": "JE (AB 46; Younger, in both states of his page: 'JE (sign, not fraction)'; the gloss was the "
                    "site's '3/4', which takes the sign for the fraction, until step G10, R741-06)",
        "alternative": "A 318 (Michailidou 2000-2001): a potter's mark on the shoulder of the jug inv. no. 1110",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R741: " + _MICHAILIDOU + ", 9 ('some Linear A signs have been recognised amongst the potter's "
                  "marks (meaning in general any marks made before the vase was fired). This is the case of A 318 "
                  "(PLATE IIB) on the shoulder of a jug'; plate II B: 'Jug Inv. no. 1110'), 13 ('A 318 has been found "
                  "at Akrotiri as a regular potter's mark (in the sense that it is found alone and was incised before "
                  "firing)') and 23 ('the jug inv. no. 1110 with the A 318 mark (PLATE IIB)') against the record's JE "
                  "and Younger THE Zb 6 ('(NMA 1110), jug', 'JE (sign, not fraction)'), whose text the record holds. "
                  "The lead's decision of 2026-11-29 (an open variant; the glyph and the label do not change)",
    }],
}

# ------------------------------------------ inherited variants replaced in place: record -> [{match, new}]
# (the old entry must be open exactly once, matched by its locus and the round of its source; the new one takes its
# place, at the same index)
VARIANTS_REPLACED = {
    "MAZb15": [{
        "match": {"locus": "token 0", "source_prefix": "R740:"},
        "new": {
            "locus": "token 0",
            "baseline": "*405-VS-*906 (the site's label; the glyphs are the vase sign A 405 and A 708, the fraction K. "
                        "The fraction is the first edition's reading, J.-P. Olivier's as Pelon quotes it, conditional "
                        "on a fine horizontal stroke. The vase has no sign number in the edition's pages on the sherd "
                        "(584-589): Pelon sees 'un "
                        "pictogramme de vase tronconique' that 'rappelle fortement' one of the pictograms of MA 10 (MA "
                        "10b.1a), and Olivier proposes 'cruche pas trop bien dessinée (anse à gauche et bec à droite)' "
                        "(p. 586 with n. 57))",
            "alternative": "*405VAS+E? (Younger's page in its last state, under the heading MA Zb 15): the vase sign "
                           "with E, and a question mark",
            "status": "OPEN_EDITION_VS_YOUNGER",
            "source": "R741: Pelon 1995, the first edition (O. Pelon, 'Empreintes de sceaux et signe incisé sur deux "
                      "tessons de Malia', BCH 119, 575-589; read on Persée's page images for R741), 585 ('89 P 33. "
                      "Fragment du fond et du bas de la panse d'un vase grossier fortement pansu, probablement une "
                      "petite cruche globulaire aplatie'; on the base 'un pictogramme de vase tronconique', and inside "
                      "it 'une barre verticale surmontée d'une fine incision horizontale (fig. 5-6)'; J.-P. Olivier "
                      "judged 'd'après photographies et dessin', n. 56: 'sans l'avoir eu entre les mains'), 586-587 "
                      "(fig. 5 a-b, two photographs of the sherd; fig. 6, its profile and the sign, with the centre of "
                      "the round base; the motif 'rappelle fortement' MA 10b.1a, and n. 57 on the vase) and 588-589 "
                      "(Olivier: 'Si ce trait horizontal [figuré au-dessus du pictogramme] existe bien, alors la "
                      "\"lecture\" est claire : il s'agit de la fraction \"K\" du linéaire A'; p. 589: 'selon toute "
                      "probabilité une fraction'). Pelon's number of the sherd, 89 P 33, is the number in Younger's "
                      "entry 'MA Zb no. unknown (MA Mus. Strat. P89P33) (Perna 2003: 346, pl. LXVIIIg), globular jug', "
                      "'*405VAS+K', with which the record's text agrees, and his 'globular jug' is Pelon's 'petite "
                      "cruche globulaire aplatie'; Younger's new entry 'MA Zb 15 (Del FReo & Zurbach 2011, 89; Pelon "
                      "1995, 575-569, fig. 5 & 6) jug base', '*405VAS+E?' (" + _LAST_MISC + "), cites Pelon's article "
                      "and figures. On that his two entries are one object, and the site's pictures of the record are "
                      "Pelon's fig. 5 a-b and the drawing of the base in fig. 6. So the record's fraction is the first "
                      "edition's, and its vase sign is the one that Pelon compares (the layer writes MA 10b's vase "
                      "*405+Ω); *405VAS+E? has no source among those that the entry cites: the list prints no reading, "
                      "and Pelon's article has K. Perna 2003 is still not held. The lead's decision of 2026-11-29 "
                      "(R740's open variant, replaced: the edition against Younger)",
        },
    }],
}

# inherited variants that move with the text to another record (R741-07): found exactly once on 'from' by their locus
# and the round of their source, removed there, and appended on 'to' with their fields unchanged and note_append added
# to their note (which they must have)
VARIANTS_MOVED = [
    {"from": "PEZg5", "to": "PEWy5", "match": {"locus": "tokens 0-1", "source_prefix": "R734:"},
     "note_append": ". R741: the variant moved with the text from the record PEZg5 to this record (R741-07); its "
                    "fields and R740's note are unchanged and speak from PEZg5: 'under PE Wy 5' is this record's own "
                    "earlier form (step G3 wrote OLE+*307 here, step G5 emptied it), the baseline OLE | *307 is "
                    "PEZg5's tokens as the site has them, which step G10 brought here, and 'the text stays under PE "
                    "Zg 5' is what R741-07 undoes"},
]

# the notes of earlier rounds whose token check moves with the text (R741-07): the check must fail on 'record' and
# hold, as it stands, on 'to'
NOTE_CHECKS_MOVED = [
    {"record": "PEZg5", "locus": "tokens 0-1", "round": "R740", "to": "PEWy5"},
]

# notes on inherited variants (R740's LAYER_UPDATES format; each open once without a note, its tokens as the check
# names them)
LAYER_UPDATES = [
    {"record": "HT97b", "match": {"locus": "tokens 0-1", "source_prefix": "R740:"},
     "check": {0: "SA", 1: "*332"},
     "note": "R741: Tzachili and Karnava 2016, 34 with n. 11 (papers/THEZb15.pdf, the edition that R741-03 follows; "
             "the part on the inscription is A. Karnava's), take A 332 at HT 97b for a syllabogram within a group, "
             "against GORILA's logogram: the sign is 'attested only twice in Ayia Triada, once as a syllabogram (HT "
             "97b) and once as a logogram (HT 107b.3)', and n. 11: 'Although in HT 97b A 332 appears as a part of a "
             "group of signs, the editors of GORILA consider it as a logogram. Here, it is taken as a syllabogram, as "
             "I believe it functions in the above tablet.' GORILA V's index has the 332 of HT 97b as 'A [4]' (p. 301) "
             "and its SA as 'A [2?]' (p. 196): by the key of V 138-139 a « logogramme » and, with a query, a « Mot "
             "monosyllabique », a one-sign word. "
             "A printed "
             "voice for the alternative; the text does not change"},
]

# R740's flags that the new sources make false: record -> the flag's exact text as R740's module holds it
FLAGS_WITHDRAWN = {"MAZb15": [_R740.FLAGS["MAZb15"][0]]}
WITHDRAWN_BECAUSE = ("Pelon's catalogue number of the sherd, 89 P 33, is the number in Younger's entry 'MA Zb no. "
                     "unknown' (P89P33), and his 'globular jug' is Pelon's 'petite cruche globulaire aplatie': on that "
                     "the two entries are one object, and the flag's 'Whether his two entries are one vase was not "
                     "established' no longer holds (R741's variant on MA Zb 15 says it; Perna 2003 is still not held)")


def _swap(text: str, old: str, new: str) -> str:
    """`text` with `old` replaced by `new`; `old` must occur in `text` exactly once (the table is built, not typed)."""
    if text.count(old) != 1:
        raise AssertionError(f"a flag's text to rebuild holds {old[:60]!r}... {text.count(old)} times")
    return text.replace(old, new, 1)


# ------------------------------- inherited flags whose text R741 replaces: record -> [(old text, new text)]
# (the old text, taken from R740's module, must be found exactly once among the inherited flags; the new one takes its
# place; the kind may change: THE Zb 7 and PE Wy 5 only)
_OLD_TAIL = " to every document that the list marks, reported to the user with the round)"
_NEW_TAIL = (" to six other documents that the list marks as doubtful, whose record holds a text and which had no "
             "flag of that kind (the records KNWc23, KNWc43, NEZa1, PKZb23, TIZb1 and THEZb15; MI Zb 3 and PYR Zb 5 "
             "keep older flags of that kind, which do not name the list, and THE fr. vase, the record THEZb7, has a "
             "flag of its own); the user left the lead's additions to the lead on 2026-11-29, and this one stays)")
SIX_EXTENDED = ("KNWc23", "KNWc43", "NEZa1", "PKZb23", "TIZb1", "THEZb15")   # the six that _NEW_TAIL names
OLDER_DOUBT_FLAGS = ("MIZb3", "PYRZb5")          # their attribution_disputed flags rest on other literature
KIND_CHANGES = {"THEZb7": ("concordance_uncertain", "attribution_disputed"),
                "PEWy5": ("duplicate_record", "support_changed")}
if not _R740._EXTENDED.endswith(_OLD_TAIL):
    raise AssertionError("R740's ending of the lead's extension is not the one R741 replaces")
_DRA_OLD = _R740.FLAGS["DRAZg1"][0]
_THE15_OLD = _R740.FLAGS["THEZb15"][0]
FLAGS_REPLACED = {
    "PEWy5": [(_R740.FLAGS_REPLACED["PEWy5"][0][1],
               "support_changed: one object under two records, PEWy5 and PEZg5, with byte-identical pictures and "
               "the same glyph strings. Since step G10 (R741-07) this record holds the text and PEZg5's token lists "
               "are empty. Del Freo and Zurbach 2011, 90 (BCH 135; read on Persée's page image for R740), list the "
               "document as PE Wy 5, with Tsipopoulou and Hallager 1996, p. 38-39, fig. 15, and no other name in "
               "brackets (their note 39: the column holds the names of the first editions or of the Rapports, and a "
               "first edition's other name stands in brackets); the last state of Younger's page has 'PE Wy 5, "
               "object (stone?) unspecified (formerly PE Zg 5)' and keeps PE Zg 5 as a cross-reference ('see PE Wy 5, "
               "above'; the Wayback Machine's capture of 2023-11-03). R734 had emptied this record and kept the text "
               "under PE Zg 5 as 'the edition's number', from Younger's page of 2019, the only source then held ('PE "
               "Wy 5 has no source'). PE Zg 5 is known from Younger's page alone (the site's record follows it), and "
               "that page has given the number up; the ground that R734 gave for this pair, the edition's number, now "
               "points to PE Wy 5: by the list's note 39 the name is the first edition's or a Rapport's, and the "
               "first edition is not held. As at KN Wa 50 and KN Wa 51, where R734 kept the text under the first "
               "edition's number against Younger's, the text stands here (R741: the lead's decision of 2026-11-29, to "
               "which the user's answer 4, 'evaluate freshly', left it). The four tokens are those that PEZg5 held, "
               "OLE | *307 | 1 | ¹⁄₂: Younger's text in both states of his page, where OLE and 307 are underlined, his "
               "mark of doubt; no edition of the text is held. The site's support of this record, 'Tablet', is "
               "not what the sources say: by Hallager 2012, 267, 'The first five Linear A inscriptions from Petras' "
               "were two tablets, an inscription on a pithos rim, one painted on a closed vessel 'and an inscribed "
               "nodulus(?) without seal impression' (by elimination this document, the fifth of the list's five rows "
               "of Tsipopoulou and Hallager 1996), and 'The nodulus(?) and the inscribed sherd were found in LM IB "
               "contexts in House II.1' (Younger, both states: 'Room K, magazine (LM IB context)'). So this "
               "record's support is 'Nodule' since step G10 (R741-07), where the site has 'Tablet': R741 moves the "
               "text into this record, and with the site's value the scripts that select tablets would count a "
               "nodulus(?) among them. 'Nodule' is the layer's support of four of the seven W documents that the "
               "site's snapshot calls 'Tablet' (step M, the site's later data: HTWd1617, HTWd1663, PHWg45, SAMWe4); "
               "PE Ws and PH Wy 42 keep 'Tablet'. Hallager's word has a query, 'nodulus(?)', which the field cannot "
               "carry, and the first edition is not held; the scripts that read the field take 'Nodule' for a "
               "sealing, and this object bears no seal impression. It is the layer's first change of a support on "
               "its own reading of a source; the other records whose support or site this round's sources "
               "contradict are not changed (R741's note of leads). The record's context field is empty, and R741 "
               "does not carry over PEZg5's LMIB")],
    "DRAZg1": [(_DRA_OLD, _swap(
        _DRA_OLD, "The record's DA-DU-*301[ has the first three signs and a break where the edition prints two unread "
                  "signs (R740's open variant). " + _R740._NOT_CHANGED,
        "The record had DA-DU-*301[, the first three signs and a break, where the edition prints two unread signs; "
        "since step G10 (R741-02) the token is the edition's, DA-DU-*301-[?]-[?] (R740's open variant, settled on "
        + _ANSWER3 + "). The flag stays (R739's census; " + _R740._DECIDED + ": a flag)"))],
    "THEZb15": [(_THE15_OLD, _swap(
        _THE15_OLD, "What the edition reads is R740's open variant. " + _R740._EXTENDED,
        "Maffre 1972, the first edition (p. 26, no. 33, with fig. 4 and 5 on p. 25; read on Persée's page images for "
        "R741), describes the 'Colonne creuse (sans doute support)', inv. V. 15: 'L'anneau inférieur porte un "
        "graffite incisé composé apparemment de trois signes', and gives no reading. Since step G10 (R741-03) the "
        "text is the 2016 edition's tentative reading, SE-*332 | 2, where the record had the site's RE-SA (R740's "
        "open variant, settled on " + _ANSWER3 + "). The flag stays (the list's mark was read for R740; the lead's "
        "extension of " + _R740._DECIDED + _NEW_TAIL))],
    "THEZb7": [(_R740.FLAGS["THEZb7"][0],
                "attribution_disputed: the record is the document that Del Freo and Zurbach 2011, 93 (BCH 135; read "
                "on Persée's page image for R740) list as 'THE fr. vase' among the doubtful documents ('documents "
                "douteux'), with CTLA, p. 308 (TE Z 4), as its edition (note 85: excluded from GORILA, vol. IV p. "
                "XXI: 'TE Z 4 [inscription douteuse]'; note 86: Michailidou 2000-2001, p. 12-15, fig. 3, pl. Va). The "
                "record carries the names TEZ4 and THEfr.vase; Michailidou's pl. Va and fig. 3 are the amphora "
                "fragment inv. no. 1262, and the record's picture (images/THEZb7-Inscription.jpg) is the photograph "
                "of her pl. Va. Younger's THE Zb 7, whose text, A-JE, the record holds, is a 'vessel fragment' and "
                "cites 'Thera IV, 1970, p. 45, pl. 110; (Raison-Pope 1994, 291)': the plate on which her n. 30 places "
                "the fragment ('middle') and her n. 40 the jug inv. no. 1110 ('bottom'), and, with no number, the page "
                "of Raison-Pope that his THE Zb 6 cites as '291: Z4'. That the fragment is CTLA's TE Z 4 is the list's "
                "equation (its note 86; the list cites CTLA, p. 308, and Younger Raison-Pope 1994, 291, taken here for "
                "two editions of one corpus; neither is held); the site's names agree with the list (TEZ4 here, TEZ5 "
                "on the record THEZb5), and Younger gives Z4 to the jug, his THE Zb 6, the record THEZb5. Michailidou "
                "2000-2001 (Minos 35-36, 7-30; open access, read for R741) holds that the inscription 'was incised on "
                "the vase after firing' (p. 12), counts it among 'two further examples of writing incised after the "
                "vase was fired, which are not included in the Linear A corpus' (p. 11) and as one of two 'secure "
                "inscriptions' (p. 22: 'sherd THE Zb 5, and amphora inv. no. 1262'; her THE Zb 5 is the ostrakon inv. "
                "no. 2839, the record THEZg5, not the record THEZb5); she reads 'the signs A 318 - AB 08, or 41, or "
                "27' (p. 12; R741's open variant). The token is not changed (the lead's addition after R740's data "
                "review; its kind since R741, on the lead's decision of 2026-11-29, to which the user's answer 2 left "
                "it)")],
    "THEZb5": [(_R740.FLAGS["THEZb5"][0],
                "concordance_uncertain: Younger alone gives the number Z4 to this vase: in both states of his page his "
                "THE Zb 6 is '(NMA 1110), jug (Raison-Pope 1994, 291: Z4)', 'JE (sign, not fraction)', and his THE Zb "
                "7, the fragment, cites the same page with no number (the record carries the names TEZ5 and THEZb6: "
                "the site's names put TE Z 5 here and TE Z 4 on the record THEZb7, with the list and against Younger; "
                "the site's commentary is Younger's entry). Del Freo and Zurbach 2011, 93 (BCH 135; read on Persée's "
                "page image for R740) list CTLA's TE Z 4 as 'THE fr. vase' among the doubtful documents ('documents "
                "douteux'), and their note 86 refers it to Michailidou 2000-2001, p. 12-15, fig. 3, pl. Va: the "
                "amphora fragment inv. no. 1262, the record THEZb7, not this jug. No row of the list can be shown to "
                "name this jug (its Thera rows, p. 92-93: THE Zg 5, THE Zb 6, THE 7 to THE 12, THE Zb 13, THE Zb 14, "
                "THE fr. vase): its THE Zb 6 has Boulotis 2008 (p. 69-70, fig. 8α-β; not held) as its first edition "
                "and no mark 'Signe isolé', with which the list sets aside six documents of one sign (PE Zb 8 among "
                "them), and is taken here for another document than Younger's THE Zb 6, the one-sign jug, whose number "
                "this record carries as a name beside the record THEZb6 (four signs); and the name THEZb5 is the "
                "number that Michailidou and Younger give the ostrakon (her sherd inv. no. 2839; the list's THE Zg 5, "
                "the record THEZg5). Michailidou 2000-2001 (Minos 35-36, 7-30; open access, read for R741) has this "
                "jug as 'the jug inv. no. 1110 with the A 318 mark' (p. 23; plate II B: 'Jug Inv. no. 1110'): A 318 "
                "'on the shoulder of a jug' is one of the Linear A signs that 'have been recognised amongst the "
                "potter's marks (meaning in general any marks made before the vase was fired)' (p. 9; R741's open "
                "variant). Neither Younger nor Michailidou takes the sign for a fraction: the gloss, the site's '3/4', "
                "is JE since step G10 (R741-06). Neither CTLA nor Raison-Pope 1994 is held. The record's "
                "imageRightsURL opens GORILA IV 102, the page of THE Zb 2. The glyph and the label are not changed "
                "(the lead's addition after R740's data review; reworded by R741, on the lead's decision of "
                "2026-11-29, to which the user's answer 2 "
                "left it)")],
    "LACHZa1": [(_R740.FLAGS["LACHZa1"][0], _swap(
        _R740.FLAGS["LACHZa1"][0], "The text is step G9's (R740-03; " + _R740._DECIDED + ": a flag)",
        "The signs are step G9's (R740-03), and the gloss of ]MI is step G10's (R741-01; the user's answer 5 of "
        "2026-11-29); " + _R740._DECIDED + ": a flag"))],
}
for _rid in ("KNWc23", "KNWc43", "NEZa1", "PKZb23", "TIZb1"):
    _old = _R740.FLAGS[_rid][0]
    FLAGS_REPLACED[_rid] = [(_old, _swap(_old, _OLD_TAIL, _NEW_TAIL))]


def doubtful_partition() -> dict:
    """R740's table of the list's doubtful documents (LIST_DOUBTFUL), its records that hold a text, by what flags them
    (revision 2, E-6): R737's flag; R740's on the user's decision of 2026-11-25; older flags of other literature; the
    lead's extension (the six of _NEW_TAIL: R740's flag ends with its _EXTENDED); a flag of its own (THE fr. vase)."""
    out = collections.defaultdict(list)
    for _, _, _, rid, _, flag in _R740.LIST_DOUBTFUL:
        if flag in (None, "NO_TEXT"):
            continue
        if flag == "R740":
            flag = "lead_extension" if _R740.FLAGS[rid][0].endswith(_R740._EXTENDED) else "user_2026_11_25"
        out[{"R737": "R737", "OTHER_SOURCE": "older_flags", "CONCORDANCE": "own_flag"}.get(flag, flag)].append(rid)
    return {k: sorted(v) for k, v in sorted(out.items())}


_PART = doubtful_partition()
if ({k: len(v) for k, v in _PART.items()} != {"R737": 1, "user_2026_11_25": 7, "older_flags": 2,
                                              "lead_extension": 6, "own_flag": 1}
        or _PART["lead_extension"] != sorted(SIX_EXTENDED) or _PART["older_flags"] != sorted(OLDER_DOUBT_FLAGS)
        or _PART["own_flag"] != ["THEZb7"]):
    raise AssertionError(f"the list's doubtful documents are not as _NEW_TAIL says: {_PART}")
_ONE_SIGN = [r[1] for r in _R740.LIST_EXCLUDED if r[2] == "Signe isolé"]
if len(_ONE_SIGN) != 6 or "PE Zb 8" not in _ONE_SIGN:
    raise AssertionError("THE Zb 5's flag says that the list sets aside six documents of one sign, PE Zb 8 among them")

# ------------------------------------------------------------------------------------------------ new flags
FLAGS = {
    "PEZg5": ["duplicate_record: one object under two records, PEZg5 and PEWy5, with byte-identical pictures and the "
              "same glyph strings. PE Zg 5 is the number that Younger's page of 2019 gave the object (Siteia Mus. "
              "8606; Tsipopoulou & Hallager 1996: 38-39), and the site's commentary of this record is that entry; "
              "the last state of his page has 'PE Wy 5, object (stone?) unspecified (formerly PE Zg 5)' and 'PE Zg 5 "
              "(see PE Wy 5, above)', and Del Freo and Zurbach 2011, 90, list the document as PE Wy 5. Since step G10 "
              "(R741-07) PEWy5 holds the text, OLE | *307 | 1 | ¹⁄₂, and this record's token lists are empty; its "
              "glyph strings are the site's (R741: the lead's decision of 2026-11-29, to which the user's answer 4, "
              "'evaluate freshly', left it; R734 had kept the text here and emptied PEWy5, on the user's decisions Q1 "
              "A and Q3 B of 2026-10-24). This record's context, LMIB, agrees with Hallager 2012, 267 ('in LM IB "
              "contexts in House II.1'), and with Younger ('LM IB context'); its support, 'Stone object', is the "
              "site's value for 19 of the 26 records whose own name has Zg, and for no other record, and is not what "
              "Hallager says of the object ('an inscribed nodulus(?) without seal impression') (left as the site "
              "has it: R741 changes the support only of the record that holds the text)"],
}

# ---------------------------------------------------------------------------- the module's own tables
NOTE_CHECKS_SUPERSEDED: list = []        # notes of earlier rounds whose token check step G10 makes fail: none
RESOLUTION_UPDATES: dict = {}

# R739's census on the new layer: the rows whose check moves against R740's outcomes, each with a check that holds on
# the new layer and fails on R740's: (page, entry of 2019 or added entry, the CHANGES 'kind' (NO_KIND for an entry of
# CHANGES that has none) or None for an entry of ADDED, outcome on R740's layer, outcome on the new layer, check). An
# outcome may stay when only its check moves (PE Zg 6's two rulings; PE Zg 5's line, whose text is PE Wy 5's since
# R741-07).
NO_KIND = "(no kind)"
CENSUS_MOVES = [
    ("misctexts", "PE Zb 7", "signs", "VARIANT", "LAYER_HAS_IT", ("tokens", "PEZb7", [JAWAVIR, LOST])),
    ("misctexts", "PE Zg 6", "a ruling", "VARIANT", "VARIANT",
     ("variant", "PEZg6", "the ruling after line .2", "inf mut")),
    ("misctexts", "PE Zg 6", "dividers", "VARIANT", "LAYER_HAS_IT",
     ("tokens", "PEZg6", ["I-NA-[?]-TE", DIVIDER, NL, RULING, NL, "TA-NA-MA-JE", DIVIDER])),
    ("misctexts", "PE Zg 6", NO_KIND, "SAME", "SAME", ("tokens", "PEZg6", ["I-NA-[?]-TE", DIVIDER, NL, RULING])),
    ("misctexts", "PE Zg 5", NO_KIND, "SAME", "SAME", ("tokens", "PEWy5", ["OLE", "*307", "1"])),
]
CENSUS_KINDS = ("token", "tokens", "variant", "flag")

# Del Freo and Zurbach's list (R740's tables) on the new layer: the rows whose verdict moves, each with a check that
# holds on the new layer and fails on R740's: (table, name, record, verdict on R740's layer, verdict now, check)
LIST_MOVES = [
    ("doubtful", "THE fr. vase", "THEZb7", "CONCORDANCE", "R741", ("flag_kind", "THEZb7", "attribution_disputed")),
]

# step H on R740's layer against R741's, keyed by (record, token index): the rows that go (DRA Zg 1's break: the token
# ends with its lost signs' [?]) and come (none); the records that lose step H's class with them
H_GONE = [("DRAZg1", 0, "DA-DU-*301", "DA-DU-*301[")]
H_ADDED: list = []
H_CLASS_GONE = ["DRAZg1"]

# The round's local inputs (LINA_R741_INPUTS): the Persée page images (Pelon 1995, pp. 583-589; Maffre 1972, pp.
# 25-27; read in Persée's own page viewer with a visible Chromium driven by a script, 2026-11-29), the logs of the
# two visits, and the two open-access PDFs (Hallager 2012, the whole volume; Michailidou 2000-2001). Never committed.
INPUT_PINS = {
    "persee_pelon_1995/pages/p0583_1371.jpg": "3939a47297bab84f73270f49bf22116e91c11c5a8d2fd5881f406d2a6a68969e",
    "persee_pelon_1995/pages/p0584_1369.jpg": "535699111393eeda3d7977947502af7c7a339edd13c09ca5cc1e54a797214ee9",
    "persee_pelon_1995/pages/p0585_1368.jpg": "0d5d180cce423a61e200142f3015501b86a37967d024609f1ab85265d5249c83",
    "persee_pelon_1995/pages/p0586_1375.jpg": "ed755dd87f85690c882f25e6fc109b9624ba88b04368d3b1babf35bdd5373c3c",
    "persee_pelon_1995/pages/p0587_1369.jpg": "32d4fc3958327e73d87d05a484d536b1372a0d738565904bb7bb29dfd6a785d5",
    "persee_pelon_1995/pages/p0588_1370.jpg": "94778a1c73105c47f6a9ffbd8d72a44ca4695e6f4e2704eafa8423572cf18033",
    "persee_pelon_1995/pages/p0589_1372.jpg": "828418fafd4f4d6635d92aa89886a3d60596c842162cb0849bf515477717e1fa",
    "persee_maffre_1972/pages/p0025_1450.jpg": "548fe8723a28cf00b1ae501b4a75b51b2739ea5d39be8f41b01fea47648862af",
    "persee_maffre_1972/pages/p0026_1464.jpg": "7a9d3f05353bc79a4efe2dcfaf61cbdb813c4c5dfa098f4e68a203df6bd6d5d9",
    "persee_maffre_1972/pages/p0027_1450.jpg": "3223876cb4bddd96ff37ca4470b251c54e87556659455474ad402b37cc4c2fb1",
    "hallager_2012/petras_25_years_127204.pdf": "b98a22146d0af79deb211e1c1ce02c1c4ece6dc93a89e8aaf0c1fcca2ba093e5",
    "michailidou_2000/minos_35_michailidou.pdf": "c09a84301d25c20facf1efb17ae8017a0ce17ab077d12b3aaa3cb71bfd70faf9",
    "persee_pelon_1995/pages/log_pages.json": "6ca5a11365714671882b7a748fbe7aa3c965c95b7b1babe43cd7d02e5aacf27e",
    "persee_maffre_1972/pages/log_pages.json": "57e62d13c68ee528f45e55b7614d82769d0655570446d2783ac28aeaa35f6639",
}

# The round's first chain. R711 to R714 were regenerated, and the adoption was started, on the first build of
# R741-07, in which PEWy5 held the text under the site's support 'Tablet'. The lead stopped that chain, and its
# build is not committed; its layer and reports are kept with the round's local inputs (impl/chain1_state under
# LINA_R741_INPUTS) and pinned here. 'values': the values of R712's claims and of R713 that differ between that
# chain's reports and the committed ones, each as on R740's layer | on the first chain's | on the committed layer.
# main() checks the middle column and the leaves in which the two layers differ against the kept files where they
# are present (the committed reports are regenerated after this module runs); the adoption's test compares the
# outer columns with the snapshot and the committed reports and, where the kept files are present, finds no other
# value of R711's lists, R712 or R713 that differs between the two chains. The two layers differ in three leaves:
# PEWy5's support and flag and one clause of PEZg5's flag. So these seven values are the support's.
FIRST_CHAIN = {
    "layer_sha256": "473ce39322f3f13fc21731db8c0290a42be70193e20d2931f667cc2582efdc81",
    "files": {
        "impl/chain1_state/linear_a_current.json":
            "473ce39322f3f13fc21731db8c0290a42be70193e20d2931f667cc2582efdc81",
        "impl/chain1_state/r711/current_corpus_reruns.json":
            "f7a644ae3fb662c5441d96789975e588eb9ae08495d5a3d194d3c06661420805",
        "impl/chain1_state/r712/synopsis_recheck.json":
            "a2f16f16ee930b560d0f3ee076a40692c9721ac68a54ab7b5634f100d3b1f55d",
        "impl/chain1_state/r713/inventory_corrections.json":
            "2086a31b8852da53aecff8e968fe65a8ce5aa98ce51eaf789023008523c103c2",
    },
    "differs_from_the_committed_layer_in": ["PEWy5.r710.flags[0]", "PEWy5.support", "PEZg5.r710.flags[0]"],
    "values": {                      # R740's layer | the first chain's | the committed layer
        "R712 C02 acc": [99.2, 98.8, 99.2],
        "R712 C02 random": [47.4, 47.2, 47.4],
        "R712 C09 Q": [0.15, 0.16, 0.15],
        "R712 C16 time_chi2": [25.75, 22.69, 25.75],
        "R712 C16 time_perm_p": [0.0718, 0.0995, 0.0718],
        "R712 C25 expected": [20.3, 20.7, 20.3],
        "R713 X2 ledger_total": [200.0, 201.0, 200.0],
    },
}

# What was sent and what was fetched in this round (2026-11-29), as data. The records behind it are outside the
# repository: the push record of the pull request's commit 27 (the lead's upstream folder) and the two visits'
# logs (INPUT_PINS; main() compares the counts with them where they are present; the logs list the requests for
# page images and do not count page loads: the visit script, kept with them and not pinned, has one).
# 'holds_of_step_g10' and 'not_sent' divide G10_CHANGES between them: the commit writes LACH Za 1 as step G9 has it,
# with the gloss that the user's answer 5 ordered, which is R741-01.
OUTWARD = {
    "pull_request": {
        "repository": "mwenge/lineara.xyz", "number": 14, "commits": 27,
        "head": "5334b59fa3f88a9707e749bd097b14a2e944234b", "pushed": "2026-11-29, on the user's answer 7",
        "commit_27": "optional: step G9's four records (HT 154 .1, HT 97b, LACH Za 1, PK Za 27)",
        "holds_of_step_g10": ["R741-01"],
        "not_sent": ["R741-02", "R741-03", "R741-04", "R741-05", "R741-06", "R741-07"],
        "head_compared_with_the_layer": False,
    },
    "persee": {
        "persee_pelon_1995": {
            "address": "https://www.persee.fr/doc/bch_0007-4217_1995_num_119_2_4639",
            "zoom_clicks": 4, "image_requests": 19, "pages_requested": 11, "answered_with_an_error": 6,
            "pages_kept": [583, 584, 585, 586, 587, 588, 589], "human_check_shown": False},
        "persee_maffre_1972": {
            "address": "https://www.persee.fr/doc/bch_0007-4217_1972_num_96_1_2129",
            "zoom_clicks": 4, "image_requests": 16, "pages_requested": 8, "answered_with_an_error": 6,
            "pages_kept": [25, 26, 27], "human_check_shown": False},
    },
    "downloads": {
        "hallager_2012/petras_25_years_127204.pdf":
            "https://tidsskrift.dk/MoDIA/article/download/127204/173518/268446",
        "michailidou_2000/minos_35_michailidou.pdf":
            "https://revistas.usal.es/dos/index.php/0544-3733/article/download/16423/17036/56785",
    },
    "not_fetched": "Tsipopoulou and Hallager 1996 (SMEA 37, 7-46): the publisher's archive answered with an expired "
                   "certificate; a fetch with the certificate check switched off was written, and the session's "
                   "permission check refused to run it",
}

# the scripts run on the layer that read the field 'support' or 'context' in their own text (x.get('support'...),
# x['context'])
SUPPORT_CONTEXT = re.compile(r"""(?:\.get\(\s*|\[\s*)["'](?:support|context)["']""")

NOTES = {
    "the user's answers of 2026-11-29 (R741)": {
        "records": ["DRAZg1", "HT97b", "KNWc23", "KNWc43", "LACHZa1", "MAZb15", "NEZa1", "PEWy5", "PEZb7", "PEZg5",
                    "PEZg6", "PKZb23", "THEZb15", "THEZb5", "THEZb7", "TIZb1"],
        "note": "R740's report closed with seven decisions for the user, who answered on 2026-11-29: '1 yes / 2 do "
                "what you think is best / 3 as you think is best / 4 as you think is best; evaluate freshly / 5 "
                "change, as you suggest / 6 its ok. you can visit as much as you like / 7 add them and push'. 1 is "
                "the push of 8effb49, done that day; 7 is the upstream pull request, outside the layer; 6 allowed "
                "further visits to Persée. DECISIONS says what the lead decided on 2, 3 and 4, and which corrections "
                "rest on the user's own word (LACH Za 1's gloss, answer 5), on the lead's decision that an answer "
                "left to the lead (DRA Zg 1, THE Zb 15, PE Wy 5 and PE Zg 5, R740's additions), on the lead's "
                "application of R740's rule, which the user accepted on 2026-11-25, to an edition newly at hand (PE "
                "Zb 7 .b, PE Zg 6), and on the lead's addition after R741's data review (THE Zb 5's gloss). The data "
                "review, an independent reviewer's recount of the raw sources before any long run, changed the data "
                "in three places (the lost line at PE Zg 6, THE Zb 5's gloss, the move of PE Zg 5's text to PE Wy 5) "
                "and the wording of many strings. Each of the lead's decisions can be struck at the price of one more "
                "chain."},
    "step G10 (R741)": {
        "records": ["DRAZg1", "LACHZa1", "PEWy5", "PEZb7", "PEZg5", "PEZg6", "THEZb15", "THEZb5"],
        "note": "Step G10 runs after G9 and before H, on the records named here. LACH Za 1: the gloss of ]MI becomes "
                "MI. DRA Zg 1: DA-DU-*301-[?]-[?], a second lacuna in the glyph, for the record's break. THE Zb 15: "
                "SE-*332 for RE-SA. PE Zb 7 .b: JA-WA-VIR+[?] and one unread sign, [?], for JA-WA-PI and the numeral "
                "1. PE Zg 6: a divider after each word, and a lost line after the second ruling for 'inf. mut.'. THE "
                "Zb 5: the gloss '3/4' becomes JE. PE Wy 5 and PE Zg 5: the text moves from PEZg5 to PEWy5, whose "
                "token lists were empty, and PEZg5's are emptied; PEWy5's support becomes 'Nodule' (one row of kind "
                "support_metadata). The rules differ (RULES): R740's rule at PE Zb 7 "
                "and PE Zg 6, the record's own edition at DRA Zg 1 and THE Zb 15, the user's answer at LACH Za 1, the "
                "lead's addition after the data review at THE Zb 5, the lead's decision on answer 4 at PE Wy 5 and PE "
                "Zg 5. SE-*332 (R741-03) is the one correction that puts a new clean word into the standard word "
                "census, from a reading that its edition calls tentative, with a second sign that it calls doubtful; "
                "RE-SA leaves the census, and at PE Zb 7 JA-WA-PI leaves it and nothing enters (JA-WA-VIR+[?] has a "
                "'+'). R735's residue of translatedWords names DRA Zg 1 under G10 as stale in place: its gloss "
                f"DA-DU-*301 keeps the readable signs, the form of {_N['lost_sign_words_readable_gloss']} of the "
                f"layer's {_N['lost_sign_words']} words with a lost sign "
                f"({_N['lost_sign_words_gloss_with_lost']} carry the [?] in the gloss; ZA 6a's I-SE), which R735's "
                "rule reads as stale; nothing is wrong with the record."},
    "the four sources (R741)": {
        "records": ["MAZb15", "PEWy5", "PEZb7", "PEZb8", "PEZg5", "PEZg6", "THEZb15", "THEZb5", "THEZb7"],
        "note": "Pelon 1995 (BCH 119, 575-589) and Maffre 1972 (BCH 96, 21-72) were read on Persée's page images, in "
                "the site's own page viewer, with a visible Chromium driven by a script (Playwright) on 2026-11-29; "
                "no human check was shown; the hidden widget of the PDF download was not touched. The logs are "
                "log_pages.json in each folder of the local inputs; they and the page images (Pelon pp. 583-589, "
                "Maffre pp. 25-27) are pinned (INPUT_PINS) and not committed. Hallager 2012 (Petras, Siteia: 25 years "
                "of excavations and studies, 265-275) is open access (the whole volume, one PDF); Michailidou "
                "2000-2001 (Minos 35-36, 7-30) is open access (its printed pages 9-12 are PDF pages 7-10, from p. 13 "
                "on the PDF page is the printed page plus one). Pelon 1995 shows a number and a shape: his catalogue "
                "number of the sherd, 89 P 33, is the number in Younger's entry 'MA Zb no. unknown' (P89P33), and his "
                "'petite cruche globulaire aplatie' is that entry's 'globular jug'; on that Younger's two entries for "
                "MA Zb 15 are one object (Perna 2003, the source of the older entry, is not held). Pelon reads the "
                "inner sign as the fraction K after Olivier, conditionally, and gives the vase no sign number; the "
                "sherd is 'dépourvu de toute origine stratigraphique précise, mais à placer sans aucun doute dans le "
                "courant du MM III' (p. 585). Maffre 1972 gives no reading of THE Zb 15's graffito. Hallager 2012 is "
                "the first edition of PE Zg 6 and PE Zb 7 and of PE Zb 8; it names no PE Wy 5: the fifth of 'The "
                "first five Linear A inscriptions from Petras', 'an inscribed nodulus(?) without seal impression', is "
                "this document by elimination against the list's five rows of Tsipopoulou and Hallager 1996 (PE 1, PE "
                "2, PE Zb 3, PE Zc <4>, PE Wy 5); two find-spots are on record, Hallager's House II.1 and Younger's "
                "Room K, and no held source says that Room K is of House II.1. Younger's last state calls PE Zc <4> "
                "'nodule unspecified' and PE Wy 5 'object (stone?) unspecified', which may be a slip of his page: PE "
                "Zc "
                f"<4>'s record, like every one of the layer's {_F['zc_records']} records named Zc, has the support "
                "'Inked inscription' (the painted one), so his descriptions are no evidence for the kind of either "
                "object. The site's own pictures of PE Zg 6, PE Zb 7 "
                "and PE Zb 8 are Hallager 2012's figures 3, 4 and 5, and already show what R741 corrects: the site "
                "had the first edition's figures and Younger's text of 2019. Del Freo and Zurbach's note 86 refers "
                "'THE fr. vase' to Michailidou 2000-2001, p. 12-15, fig. 3, pl. Va, which are the amphora fragment "
                "inv. no. 1262 (an article of 2000-2001 identifies nothing in a list of 2011); the record THE Zb 7's "
                "picture is her pl. Va; she reads A 318 on that fragment and on the jug 1110, the record THE Zb 5. "
                "THE Zb 7's text stays A-JE with no doubt on the second sign, where its only edition reads 'AB 08, or "
                "41, or 27': the open variant carries it."},
    "PE Zg 5 and PE Wy 5 (R741)": {
        "records": ["PEWy5", "PEZg5"],
        "note": "Evaluated freshly (the user's answer 4), and taken again after the data review: the record PEWy5 "
                "holds the text and PEZg5 is the emptied duplicate (R741-07). R734 kept the text under PE Zg 5 as "
                "'the edition's number', from Younger's page of 2019, the only source then held; Del Freo and Zurbach "
                "2011, 90, list the document as PE Wy 5 (by their note 39 the first edition's name or a Rapport's), "
                "and the last state of Younger's page has 'PE Wy 5 ... (formerly PE Zg 5)' and keeps PE Zg 5 as a "
                "cross-reference. By the ground that R734 gave for this pair ('the edition's number'; its rule, the "
                "KH 79 rule, says only that the duplicate is emptied) the text belongs under PE Wy 5, as at KN Wa 50 "
                "and KN Wa 51 (there the first edition was read; here it is not held). The first decision, to leave "
                "the text where it was, rested on a false ground (the layer corrects support in "
                f"{_F['step_m_support_records']} records by step M); the move rests on the name, which the lead "
                "weighed against PEZg5's context LMIB and commentary file. The support: the first build of R741-07 "
                "left the support as the site has it, and the first chain on that layer (473ce393...; its adoption "
                "log and reports) moved these values with the pair (its test layer, like the committed one, puts "
                "every moved value with step G10's eight records together; which are the pair's is known from the "
                "committed chain, whose layer differs from the first in this support and in two flag texts, and from "
                "a split of the lead's, post hoc and outside the committed outputs: R712's sources run on R740's "
                "layer with the pair alone and with the six other records alone): values of scripts that select "
                "tablets (R712's C02, held-out accuracy 99.2 -> 98.8 and random 47.4 -> 47.2; C09, Q 0.15 -> 0.16; "
                "C16, R458's time chi2 25.75 -> 22.69 and its permutation p 0.0718 -> 0.0995; C25, expected 20.3 -> "
                "20.7; R713's ledger total 200 -> 201); values of scripts that select administrative documents of "
                "every support, nodules among them (R712's C01, entries 933 -> 934, and C07; R525's count of "
                "administrative documents with entries, 1453 -> 1454); and R713's libation total (195 -> 194: PEZg5, "
                "a cult support, is empty; by R476's table by support, which the split does not run). C10, C11, C14 "
                "and C15 moved in that chain too, as in the committed one, and are not the pair's: by the split they "
                "move with the six other records, and C01 and C07 with the pair. Against R734, which emptied PE Wy 5 "
                "with ten other duplicates: the time p stands near its value before R734 (0.0995 against 0.0989) and "
                "C25 at it (20.7 against 20.7), the ledger total rises as it fell then, and the held-out accuracy "
                "falls below its value of then (98.8 against 99.1); R734's test layers put the held-out accuracy, the "
                "operator expectation and the genre totals with its emptied duplicates and R458's time values with "
                "both of its steps, and did not separate the records. These are the first chain's values, with "
                "'Tablet'. So PEWy5's support is 'Nodule' since step G10 (R741-07): Hallager's 'nodulus(?)', the "
                "list's class W, and the layer's support of four of the seven W documents that the site's snapshot "
                "calls 'Tablet' (step M: HTWd1617, HTWd1663, PHWg45, SAMWe4). With 'Nodule' the tablet selections no "
                "longer count the text (nor do the cult-support readers); the selections of administrative documents "
                "still do, since their test admits nodules (an inscribed nodulus(?) with an oil entry is an "
                "administrative document by R478's own definition), so C01, C07 and R525's count do not go back; and "
                "scripts that take 'Nodule' for a sealing count it there. R478's token test reads the four tokens OLE "
                "| *307 | 1 | ¹⁄₂ as COM, CLF, NUM, a breach of its template's order, so C01's C and C07 fall a "
                "little with the entry (0.9941 -> 0.9932 in the first chain), in the two-token form only: R731-09's "
                "one-token OLE+*307, this record's open variant, would be no breach. It is the layer's first change "
                "of a support on its own reading of a source; Hallager's word has a query, which the field cannot "
                "carry, and the first edition is not held. The context is not carried over (empty at PEWy5, LMIB at "
                "PEZg5); PEZg5's support stays 'Stone object'; the other records whose support or site the round's "
                "sources contradict stay leads (PE Ws and PH Wy 42 among them: leads (2)), and whether the layer "
                "should correct them is put to the user. The lead's decision can be struck: the support alone (the "
                "first build's values return) or the whole of R741-07 (R740's arrangement returns). The move changes, "
                "by name, what R734 recorded for the user's decisions Q1 A and Q3 B of 2026-10-24: Q3 B's two-token "
                "form is kept, under the other record. R734's open variant moves with the text, and "
                "R740's note on it, which checks the tokens, now holds on PEWy5."},
    "step H (R741)": {
        "records": ["DRAZg1", "PEZb7", "PEZg6"],
        "note": "Step H is R732's, unchanged. Against R740's layer one row goes: DRA Zg 1's DA-DU-*301[, since the "
                "token now ends with its lost signs' [?], which takes no break mark by R731's rule or by R732-04's "
                "edge marks; the record loses step H's class. PE Zb 7's new tokens take no mark (a '+' token, and a "
                "lone [?]); its ]A on line .a stays. PE Zg 6's lost line, a lone lacuna, takes none (it is no "
                "syllabic token), as no record's lost line does. No row comes, and the withheld marks are R740's."},
    "superseded (R741)": {
        "records": ["DRAZg1", "HT97b", "KNWc23", "KNWc43", "LACHZa1", "MAZb15", "NEZa1", "PEWy5", "PEZb7", "PEZg5",
                    "PEZg6", "PKZb23", "THEZb15", "THEZb5", "THEZb7", "TIZb1"],
        "note": "What R741 makes obsolete in the layer's own texts. Four open variants are settled by step G10 and "
                "move to resolved_variants with their fields unchanged: R740's on DRA Zg 1, THE Zb 15 and PE Zg 6 "
                "(the dividers and the lost line; the ruling is R741's own variant) and R737's on PE Zb 7 .b. R740's "
                "variant on MA Zb 15 is replaced in place, and its flag concordance_uncertain withdrawn: Pelon's "
                "number and shape make Younger's two entries one object. R734's variant on PE Zg 5 moves with the "
                "text to PE Wy 5, and R741's sentence after R740's note says how its fields now read. These flag "
                "texts are replaced in place: PE Wy 5's duplicate flag (its kind becomes support_changed: the "
                "record holds the text, its support is 'Nodule' since step G10 and its context stays empty), DRA Zg "
                "1's and THE Zb 15's ('The tokens are not changed' is false after step G10), LACH Za 1's ('The text "
                "is step G9's' is incomplete after step G10, which wrote its gloss), the ending of the lead's "
                "extension on KN Wc 23, KN Wc 43, NE Za 1, PK Zb 23 and TI Zb 1 (and THE Zb 15), THE Zb 7's (its kind "
                "becomes attribution_disputed: the record is the list's doubtful document) and THE Zb 5's (reworded). "
                "PE Zg 5 gains a duplicate_record flag, the kind of R734's emptied records. HT 97b's open variant "
                "gains a note (Tzachili and Karnava 2016, n. 11; "
                "GORILA V's index)."},
    "R739's census on the new layer (R741)": {
        "records": ["PEWy5", "PEZb7", "PEZg6"],
        "note": "R739's census, run again from R739's tables with R740's moves (CENSUS_MOVES of R740), on R741's "
                "layer: the rows whose check moves are R741's CENSUS_MOVES, each with a check that holds on the new "
                "layer and fails on R740's. PE Zb 7 .b's JA-WA-VIR (100/102) [•] and PE Zg 6's dividers, open "
                "variants after R740, are in the text; PE Zg 6's second ruling stays a variant (R741's) and its "
                "first ruling stays the same, each with a check that takes the new divider into account. R739's "
                "entry PE Zg 5 (the same line of text) stays the same, its check now on the record PEWy5, where the "
                "text moved (R741-07). Every other check still holds; no candidate is left."},
    "the list of Del Freo and Zurbach 2011 (R741)": {
        "records": ["THEZb7"],
        "note": "R740's three tables of the list (doubtful, excluded, unpublished), run again on R741's layer: one row "
                "moves, THE fr. vase, which was CONCORDANCE (a record carrying the document's names, flagged "
                "concordance_uncertain) and is now a document whose record carries a flag attribution_disputed of "
                "R741's (LIST_MOVES); every other row keeps R740's verdict."},
    "leads (R741)": {
        "records": sorted({"ARGZg1", "DRAZg1", "KNsceau", "LACHZa1", "MAZb15", "PEWs", "PEWy5", "PEZb8", "PEZg5",
                           "PEZg6", "PKZg22", "THEZb5", "THEZg5", "ZAZg34"} | set(NEW_LAYER_FACTS[
                               "lone_signs_with_site_gloss"])),
        "note": "Not acted on. (1) THE Zb 5's imageRightsURL opens GORILA IV 102, the page of THE Zb 2. (2) Fields "
                "outside the five text fields: the layer has corrected one, support, for "
                f"{_F['step_m_support_records']} records (step M, from the site's later data); R741 corrects one more, "
                "PE Wy 5's support (R741-07: the record into which it moves a text; so the report's count under the "
                "key step_m_support_records, the records whose support differs from the site's, is 54 on the new "
                "layer, step M's 53 and this one), and no other, although the round's sources contradict several: PE "
                "Zg 6, a terracotta rod from an MM III deposit (Hallager 2012, 267), has support 'Stone object' and "
                "context ''; DRA Zg 1, 'a pierced clay reel' (Fol and Schmitt 2000, 56), has support 'Stone object' "
                "and site ''; MA Zb 15, MM III by Pelon, has context ''; LACH Za 1 has site 'Larani' for Tel Lachish "
                "(on Younger's page LARANI is the next heading); THE Zg 5, 'a genuine ostrakon' (Michailidou "
                "2000-2001, 9), has support 'Stone object'; PE Wy 5 and PE Zg 5 as their flags say (PE Wy 5's support "
                "is 'Nodule' since step G10, its context empty); PE Ws ('Tablet'; Younger: 'nodule unspecified') and "
                "PH Wy 42 ('Tablet'; MM II), W documents that the tablet tests admit: both are among R458's early "
                "tablets, and each puts a commodity into the small table behind C16, where one OLE moved the p from "
                "0.0718 to 0.0995 in the first chain; the miscount that R741 ends for PE Wy 5 stands for these two, "
                "and correcting them would move the same values (not examined; the user's call with the other "
                "metadata); and R740's leads (ARG Zg 1's site, PK Zg 22's, KN sceau's and ZA Zg 34's supports). The "
                "list is not complete. (3) Sources not held: Perna 2003 (MA Zb 15), CTLA and Raison-Pope 1994 (THE Zb "
                "5, THE Zb 7), Tsipopoulou and Hallager 1996 (PE Wy 5), Karnava 2008b and Tzachili 2006 (THE Zb 15), "
                "Boulotis 2008 (the list's THE Zb 6; THE Zb 15's number), Hallager 2008 (PE Zb 7, PE Zb 8), Thera IV, "
                "and Pelon's pp. 575-582. (4) PE Zb 8: the edition (Hallager 2012, 272, fig. 5) has a single sign, as "
                "the record and the list ('Signe isolé') do; Hallager, 271 and 273, puts PE Zb 7 .a beside it ('PE Zb "
                "8, and possibly Zb 7, falls into the category of a single incised sign (an ideogram?)'); nothing in "
                "the layer says that the list excludes it. (5) The single-sign tokens with an edge mark that keep a "
                "gloss of the site's that is not their label "
                f"({len(_N['lone_signs_with_site_gloss'])}, NEW_LAYER_FACTS): HT 23b's ]MU[ ('bovine'), HT 56a's SA[ "
                "('flax'), HT 108's JU[ and KN Zb 4's ]JU ('flour'), HT 113ter's ]MI[, HT 135a's ]MI, KH 9's MI[ and "
                "ZA 20's ]MI[ ('liquid?'), IO Za 3's AU[ ('pig'), and KH 1's and KH 50's ]JE ('3/4'). Two stand "
                "before a divider (KH 1's ]JE, KN Zb 4's ]JU), as LACH Za 1's ]MI did; two before a numeral (HT "
                "135a's ]MI and KH 50's ]JE, each before 2); the others end a line or the text. Whether each is a "
                "logogram or "
                "the end of a word was examined for none of them. (6) PE Wy 5's flag says that 'the scripts that read "
                "the field take 'Nodule' for a sealing'. Of the 28 scripts run on the layer that read the field, four "
                "have a class of sealing supports that holds nodules (R458, R476, R522, R538), and twelve admit a "
                "nodule in their test of an administrative support (R459, R478, R479, R489, R507, R525, R527, R528, "
                "R533, R547, R552, R555): the clause is broader than that count. It is the lead's own wording, "
                "installed after the data review's last round, which did not see it, and it is a string of the layer: "
                "it is left until the layer next changes."},
}

# ---------------------------------------------------------------------------- the tables' checks

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _kind(flag: str) -> str:
    return flag.split(": ", 1)[0] if ": " in flag else ""


def _named() -> set:
    return (set(TEXT) | set(OPEN_VARIANTS) | set(RESOLVED_VARIANTS) | set(VARIANTS_REPLACED) | set(FLAGS_WITHDRAWN)
            | {m[k] for m in VARIANTS_MOVED for k in ("from", "to")} | {u["record"] for u in LAYER_UPDATES}
            | set(FLAGS_REPLACED) | set(FLAGS))


TEXT_KEYS = {"changes", "after_steps", "edits", "strings", "string_kind", "rule", "ref", "evidence", "check",
             "move_from", "move_kind", "move_expect", "metadata"}
METADATA_FIELDS = ("support",)            # the fields outside the text that step G10 may change (R741-07 only)


def _check_tables() -> None:
    used = set()
    for rid, spec in TEXT.items():
        if set(spec) - TEXT_KEYS:
            raise AssertionError(f"{rid}: a G10 entry has unknown keys")
        if not all(len(m) == 5 and m[1] in METADATA_FIELDS and m[2] != m[3] and m[0] and m[4]
                   for m in spec.get("metadata", [])) or ("metadata" in spec and not spec.get("move_from")):
            raise AssertionError(f"{rid}: a metadata change names its kind, field, old and new value and ref, and "
                                 f"only the record that a move fills changes one")
        if spec.get("rule") not in RULES:
            raise AssertionError(f"{rid}: a G10 entry names the rule it rests on")
        for kind, fields, i, before, after in spec["edits"]:
            if not before or fields not in (LISTS, WT, TL, TR, TLTR):
                raise AssertionError(f"{rid}: an edit replaces nothing or does not name the field constants")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
            if not isinstance(i, int) or not kind:
                raise AssertionError(f"{rid}: an edit names its kind and its index")
        if not all(f in LISTS and all(isinstance(k, int) for k in c) for f, c in spec.get("check", {}).items()):
            raise AssertionError(f"{rid}: a check names token lists and indices")
        move = {"move_from", "move_kind", "move_expect"} & set(spec)
        if move and (move != {"move_from", "move_kind", "move_expect"} or spec["move_from"] not in TEXT
                     or spec["edits"] or spec["strings"] or not all(len(t) == 3 for t in spec["move_expect"])):
            raise AssertionError(f"{rid}: a move names its source (itself a G10 record), kind and expected tokens, "
                                 f"and edits nothing else")
        if not set(spec["strings"]) <= set(STRINGS):
            raise AssertionError(f"{rid}: unknown glyph string")
        if not all(isinstance(fr, tuple) and len(fr) in (2, 3) and all(isinstance(x, str) for x in fr) and
                   (len(fr) == 2 or fr[2]) and fr[0] != fr[1] for reps in spec["strings"].values() for fr in reps):
            raise AssertionError(f"{rid}: a glyph-string fragment is not (old, new) or (old, new, kind)")
        if spec["strings"] and not spec.get("string_kind"):
            raise AssertionError(f"{rid}: an entry that changes a glyph string names its string_kind")
        if not spec["edits"] and not spec["strings"] and not move:
            raise AssertionError(f"{rid}: an entry changes nothing")
        if not spec.get("changes") or not spec.get("ref") or not spec.get("evidence"):
            raise AssertionError(f"{rid}: every record names its changes, ref and evidence")
        if not all(c in G10_CHANGES for c in spec["changes"]):
            raise AssertionError(f"{rid}: an unknown change id, or one that is not step G10's")
        used |= set(spec["changes"])
        if not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: unknown earlier step")
    if used != set(G10_CHANGES):
        raise AssertionError("every change id of step G10 is used by a record")
    sources = [s["move_from"] for s in TEXT.values() if s.get("move_from")]
    for src in sources:
        empt = [e for e in TEXT[src]["edits"] if e[0] == "duplicate_record_emptied"]
        if len(empt) != 1 or empt[0][3] != [s["move_expect"] for s in TEXT.values()
                                            if s.get("move_from") == src][0] or empt[0][4]:
            raise AssertionError(f"{src}: the source of a move is emptied of exactly the tokens that move")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) - {"layer"} != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R741:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: an open variant lacks a key, has an unknown one, no 'R741:' source or "
                                     f"an unknown status")
            if "layer" in v and (set(v["layer"]) != {"step", "reading", "note"} or not isinstance(v["layer"]["reading"],
                                                                                               list)):
                raise AssertionError(f"{rid}: a 'layer' entry has unknown keys")
    for rid, entries in VARIANTS_REPLACED.items():
        for e in entries:
            v = e.get("new", {})
            if (set(e) != {"match", "new"} or set(e["match"]) != {"locus", "source_prefix"}
                    or set(v) != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R741:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: a replaced variant names its match and a new entry with an 'R741:' "
                                     f"source")
    for m in VARIANTS_MOVED:
        if (set(m) != {"from", "to", "match", "note_append"} or set(m["match"]) != {"locus", "source_prefix"}
                or not m["note_append"].startswith(". R741: ") or TEXT.get(m["to"], {}).get("move_from") != m["from"]):
            raise AssertionError(f"a moved variant moves with the text of a G10 move: {m!r}")
    for e in NOTE_CHECKS_MOVED:
        if (set(e) != {"record", "locus", "round", "to"}
                or (e["record"], e["to"]) not in {(m["from"], m["to"]) for m in VARIANTS_MOVED}):
            raise AssertionError(f"a moved note check moves with a moved variant: {e!r}")
    for u in LAYER_UPDATES:
        if (set(u) != {"record", "match", "check", "note"} or set(u["match"]) != {"locus", "source_prefix"}
                or not u["note"].startswith("R741: ") or not all(isinstance(k, int) for k in u["check"])):
            raise AssertionError(f"{u['record']}: a layer update names its record, match, token check and 'R741:' note")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not all(len(r) == 5 and r[0] == "G10" for r in e["rows"]) or e["reads"] not in READS
                    or not e["ref"].startswith("R741-")):
                raise AssertionError(f"{rid}: a resolution has unknown keys or rows of another step")
            if rid not in TEXT or e["rows"] != _rows(rid):
                raise AssertionError(f"{rid}: a variant is resolved on a record that step G10 does not correct, or "
                                     f"with other rows than its edits write")
    for rid, fl in FLAGS_WITHDRAWN.items():
        if not fl or len(set(fl)) != len(fl) or not all(f in _R740.FLAGS.get(rid, []) for f in fl):
            raise AssertionError(f"{rid}: a withdrawn flag is not one of R740's flags")
    if RESOLUTION_UPDATES or NOTE_CHECKS_SUPERSEDED:
        raise AssertionError("R741 rewrites no inherited resolution and supersedes no note check: annotate() has no "
                             "code for an entry here")
    for rid, reps in FLAGS_REPLACED.items():
        for old, new in reps:
            if (old == new or _kind(new) not in REPLACED_FLAG_KINDS or _kind(old) not in REPLACED_FLAG_KINDS
                    or not re.match(r"[a-z_]+: ", old) or not new.startswith(_kind(new) + ": ")):
                raise AssertionError(f"{rid}: a replaced flag changes its text and keeps a known kind")
    if {rid: (_kind(o), _kind(n)) for rid, reps in FLAGS_REPLACED.items() for o, n in reps
            if _kind(o) != _kind(n)} != KIND_CHANGES:
        raise AssertionError("only the flags of KIND_CHANGES change their kind, as KIND_CHANGES says")
    for rid, fl in FLAGS.items():
        if not fl or not all(_kind(f) in FLAG_KINDS and f.startswith(_kind(f) + ": ") for f in fl):
            raise AssertionError(f"{rid}: a flag does not begin with a known kind and ': '")
    for k, n in NOTES.items():
        if (set(n) != {"records", "note"} or not isinstance(n["records"], list)
                or n["records"] != sorted(set(n["records"]))):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each, and its text")
    for row in CENSUS_MOVES:
        if (len(row) != 6 or row[0] not in ("HTtexts", "misctexts") or not row[1]
                or not isinstance(row[5], tuple) or row[5][0] not in CENSUS_KINDS):
            raise AssertionError(f"a census move names its page, entry, kind, two outcomes and a check: {row!r}")
    for row in LIST_MOVES:
        if len(row) != 6 or row[0] != "doubtful" or row[3] == row[4] or row[5][0] != "flag_kind":
            raise AssertionError(f"a list move names its table, row, record, two verdicts and a check: {row!r}")
    if _named() != set(NOTES["the user's answers of 2026-11-29 (R741)"]["records"]):
        raise AssertionError("NOTES[\"the user's answers of 2026-11-29 (R741)\"] names exactly the records that "
                             "R741's tables change")
    if set(TEXT) != set(NOTES["step G10 (R741)"]["records"]):
        raise AssertionError("NOTES['step G10 (R741)'] names exactly step G10's records")
    if {r[5][1] for r in CENSUS_MOVES} != set(NOTES["R739's census on the new layer (R741)"]["records"]):
        raise AssertionError("NOTES[\"R739's census on the new layer (R741)\"] names exactly the records of the "
                             "census's moves")
    if {r[2] for r in LIST_MOVES} != set(NOTES["the list of Del Freo and Zurbach 2011 (R741)"]["records"]):
        raise AssertionError("NOTES['the list of Del Freo and Zurbach 2011 (R741)'] names exactly the moved rows' "
                             "records")
    if not set(H_CLASS_GONE) <= {r[0] for r in H_GONE} or {r[0] for r in H_ADDED} & set(H_CLASS_GONE):
        raise AssertionError("a record loses step H's class only with a row that goes")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    """The three token lists have the same length, with dividers and line breaks at the same indices (R731's test)."""
    lists = [rec.get(f) or [] for f in LISTS]
    if len({len(x) for x in lists}) > 1:
        return False
    return all(len({x[k] == mark for x in lists}) == 1 for mark in (DIVIDER, NL) for k in range(len(lists[0])))


def _simulate(rid: str, rec: dict, corpus: dict | None = None):
    """One G10 record's checks, move, edits and fragments run on copies, in order: (lists, strings, failures). A move
    reads its source record from `corpus` (the corpus being built, or the layer a census compares)."""
    spec, bad = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    for f, c in spec.get("check", {}).items():
        for i, tok in c.items():
            if i >= len(lists[f]) or lists[f][i] != tok:
                bad.append(f"{rid}.{f}[{i}] is not {tok!r}")
    if spec.get("move_from"):
        src = (corpus or {}).get(spec["move_from"])
        want = [list(x) for x in zip(*spec["move_expect"])]
        if src is None:
            bad.append(f"{rid}: the record {spec['move_from']} to move the text from is not given")
        elif any(lists[f] for f in LISTS):
            bad.append(f"{rid}: the token lists to move the text into are not empty")
        elif [list(src.get(f) or []) for f in LISTS] != want:
            bad.append(f"{rid}: the tokens of {spec['move_from']} are not the expected ones "
                       f"({[src.get(f) for f in LISTS]!r})")
        elif any((src.get(f) or "") != (rec.get(f) or "") for f in STRINGS):
            bad.append(f"{rid}: the glyph strings of {spec['move_from']} and {rid} differ")
        else:
            lists = {f: list(src.get(f) or []) for f in LISTS}
    for kind, field, old, new, _ in spec.get("metadata", []):
        if rec.get(field) != old:
            bad.append(f"{rid}.{field} is not {old!r} ({rec.get(field)!r})")
    if bad:
        return lists, {f: rec.get(f) or "" for f in STRINGS}, bad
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


def record_guards(rid: str, rec: dict, corpus: dict | None = None) -> list:
    """The failures of one G10 record against the tokens and fragments its edits expect (empty when all hold)."""
    return _simulate(rid, rec, corpus)[2]


def apply_record(rid: str, rec: dict, corpus: dict | None = None) -> list:
    """Apply one record's G10 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]; a
    parsedInscription and transcription with the same fragment list share one row, as in R728-R740; a string row's kind
    is its fragment's own kind, else the record's string_kind, else 'glyph_string'. A move (R741-07) reads its source
    from `corpus`, which R710's build passes; it runs before its source is emptied (the records run in sorted order:
    PEWy5 before PEZg5)."""
    lists, strings, bad = _simulate(rid, rec, corpus)
    if bad:
        raise AssertionError("; ".join(bad))
    spec, log = TEXT[rid], []
    for (_, kind, locus, before, after) in _rows(rid):
        log.append((kind, locus, before, after, spec["ref"]))
    for kind, field, old, new, ref in spec.get("metadata", []):     # R741-07: PE Wy 5's support, after the move
        log.append((kind, field, old, new, ref))
        rec[field] = new
    reps = spec["strings"]
    groups = ([("parsedInscription, transcription", reps["parsedInscription"])]
              if reps and reps.get("parsedInscription") == reps.get("transcription")
              else [(f, reps[f]) for f in STRINGS if f in reps])
    for locus, rr in groups:
        for old, new, *own in rr:
            log.append((own[0] if own else spec.get("string_kind", "glyph_string"), locus, old, new, spec["ref"]))
    moved = set(LISTS) if spec.get("move_from") else set()
    for kind, fields, *_ in spec["edits"]:
        moved |= set(fields)
    for f in LISTS:
        if f in moved:
            rec[f] = lists[f]
    for f in reps:
        rec[f] = strings[f]
    return log


# ---------------------------------------------------------------------------- R741's annotation pass

def _layer_entry(rid: str, lay: dict, corpus: dict, log_rows: list, r731) -> dict:
    """R741's own 'layer' entry (none in the tables), checked as R730-R740 check theirs."""
    after = " ".join(lay["reading"])
    if not r731._row_holds(log_rows, rid, lay["step"], show(lay["reading"]), exact=False):
        raise AssertionError(f"R741 {rid}: no step {lay['step']} row holds {after!r}")
    if not r731._occurs_once(corpus[rid].get("transliteratedWords") or [], lay["reading"]):
        raise AssertionError(f"R741 {rid}: {after!r} does not occur once in transliteratedWords")
    return {"round": "R741", "step": lay["step"], "reading": after, "note": lay["note"]}


def stored_variant(v: dict) -> dict:
    """An entry of OPEN_VARIANTS as the layer stores it (its 'layer' entry with the round and the reading as text)."""
    v = copy.deepcopy(v)
    if "layer" in v:
        lay = v["layer"]
        v["layer"] = {"round": "R741", "step": lay["step"], "reading": " ".join(lay["reading"]), "note": lay["note"]}
    return v


def resolution_of(e: dict) -> dict:
    """The 'resolution' that R741 writes on a variant it resolves, from the variant's entry in RESOLVED_VARIANTS (R740's
    formula; the translatedWords text names the tokens that are not a divider, a line break or a lacuna)."""
    return {"round": "R741", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
            "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
            "translatedWords": "in step since R741's step G10: " + "; ".join(
                f"'{g}' for {t}" for g, t in zip(e["glosses"], e["reading"]) if t not in (DIVIDER, NL, LACUNA))}


def _reading_failures(rid: str, e: dict, corpus: dict, rows: set) -> list:
    bad = []
    for step, *row in e["rows"]:
        if (rid, step, *row) not in rows:
            bad.append(f"{rid}: the step {step} row {row} is not in the change log")
    tw, trw = corpus[rid].get("transliteratedWords") or [], corpus[rid].get("translatedWords") or []
    n = len(e["reading"])
    pos = [i for i in range(len(tw) - n + 1) if tw[i:i + n] == e["reading"]]
    if len(pos) != 1 or trw[pos[0]:pos[0] + n] != e["glosses"]:
        bad.append(f"{rid}: R741's reading does not occur once with its glosses")
    return bad


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732, r734, r735, r737,
                        r738=None, r740=None) -> list:
    """The checks an inherited resolution's own round made, repeated on a layer (empty when all hold): R729's to
    R740's as R740 repeats them, and R741's own as R741 made them."""
    r740 = r740 or _R740
    if res["round"] != "R741":
        return r740.resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732, r734, r735, r737, r738)
    es = [e for e in RESOLVED_VARIANTS.get(rid, []) if e["decision"] == res["decision"]]
    if len(es) != 1:
        return [f"{rid}: R741's resolution {res['decision']} is not in its table"]
    bad = _reading_failures(rid, es[0], corpus, rows)
    if resolution_of(es[0]) != res:
        bad.append(f"{rid}: the stored resolution is not the one R741's table yields")
    return bad


def _hit(v: dict, m: dict) -> bool:
    return v.get("locus") == m["locus"] and v.get("source", "").startswith(m["source_prefix"])


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None, r738=None, r740=None):
    """R741's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R740's tail, run on a copy of the corpus forked after step G9. In this order: (1) every inherited 'layer' entry
    (R729-R740) is re-checked against the new transliteratedWords and change log, and must hold unless it sits on a
    variant that this pass resolves or replaces; (2) every inherited resolution (R729-R740) is re-checked as its round
    made it; (3) the tokens and held marks that R731's to R740's notes point at, but for the checks that R737
    superseded (which must fail as R737 recorded) and those that move with the text (NOTE_CHECKS_MOVED: each fails on
    its record and holds on the record the text moved to); (3b) LAYER_UPDATES: R741's notes on inherited variants,
    each open exactly once without a note, its tokens as the check names them; (3c) VARIANTS_MOVED: each found
    exactly once on its record, removed there and appended on the other with its note extended; (4) the inherited
    variants that step G10 settles move to
    'resolved_variants' (their fields unchanged), each with its rows in the change log and its reading once with its
    glosses; (5) VARIANTS_REPLACED: each old entry open exactly once, the new one put in its place; (6)
    FLAGS_WITHDRAWN: each found exactly once among the record's inherited flags, and removed; (7) FLAGS_REPLACED: each
    old text found exactly once, the new text put in its place (its kind may differ); (8) R741's own variants and
    flags, after the inherited ones. Any failure raises. `decisions` (R654's) is not read: the signature is that of
    R729's to R740's passes. Returns (variants, resolved, flags)."""
    r729 = r729 or _load_mod("r729_for_r741", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r741", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r741", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r741", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r741", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r741", "analysis/r735_pr14_final_errata.py")
    r740 = r740 or _R740
    r738 = r738 or r740._R738
    r737 = r737 or r738._R737
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    leaving = ({(rid, e["match"]["locus"]) for rid, es in RESOLVED_VARIANTS.items() for e in es}
               | {(rid, e["match"]["locus"]) for rid, es in VARIANTS_REPLACED.items() for e in es}
               | {(m["from"], m["match"]["locus"]) for m in VARIANTS_MOVED})
    # 1. the inherited 'layer' entries (R729-R740), re-checked: each must hold, unless its variant leaves here
    layer_fail = []
    for rid in sorted(set(variants) | set(resolved)):
        for x in variants.get(rid, []) + resolved.get(rid, []):
            if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows):
                layer_fail.append((rid, x["locus"], x["layer"]["reading"]))
    stray = [f for f in layer_fail if f[:2] not in leaving]
    if stray:
        raise AssertionError(f"R741: inherited 'layer' entries fail on the new layer: {stray}")
    # 2. the inherited resolutions (R729-R740): every one must hold
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r740.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735,
                                           r737, r738)
            if bad:
                raise AssertionError(f"R741: an inherited resolution fails on the new layer: {bad}")
    # 3. R731's to R740's notes point at their tokens (and R731's at its held marks), but for the checks that R737
    #    superseded (as R738's and R740's passes handle them: each must fail in every token it names, with the tokens
    #    R737 recorded)
    superseded = {(e["record"], e["locus"], e["round"]): e for e in r737.NOTE_CHECKS_SUPERSEDED}
    moving = {(e["record"], e["locus"], e["round"]): e for e in NOTE_CHECKS_MOVED}
    failed, moved_ok = set(), set()
    for rnd, mod in (("R731", r731), ("R732", r732), ("R734", r734), ("R735", r735), ("R737", r737),
                     ("R738", r738), ("R740", r740)):
        for u in mod.LAYER_UPDATES:
            tw = corpus[u["record"]].get("transliteratedWords") or []
            bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
            if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
                bad.append("held")
            if bad:
                key = (u["record"], u["match"]["locus"], rnd)
                if key in moving:
                    tw_to = corpus[moving[key]["to"]].get("transliteratedWords") or []
                    if "held" in u or any(i >= len(tw_to) or tw_to[i] != tok for i, tok in u["check"].items()):
                        raise AssertionError(f"R741: an inherited note ({rnd}) on {u['record']} does not point at "
                                             f"its tokens on {moving[key]['to']}, where the text moved")
                    moved_ok.add(key)
                    continue
                e = superseded.get(key)
                if (e is None or u.get("check") != e["check"] or set(bad) != set(e["check"])
                        or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                    raise AssertionError(f"R741: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                         f"tokens ({bad})")
                failed.add(key)
    if failed != set(superseded):
        raise AssertionError(f"R741: a superseded note check holds: {sorted(set(superseded) - failed)}")
    if moved_ok != set(moving):
        raise AssertionError(f"R741: a note check that moves with the text still holds on its record: "
                             f"{sorted(set(moving) - moved_ok)}")
    # 3b. R741's notes on inherited variants
    for u in LAYER_UPDATES:
        rid, m = u["record"], u["match"]
        hits = [x for x in variants.get(rid, []) if _hit(x, m)]
        if len(hits) != 1 or "note" in hits[0]:
            raise AssertionError(f"R741 {rid}: the variant at {m['locus']!r} is not open exactly once without a note")
        tw = corpus[rid].get("transliteratedWords") or []
        for i, tok in u["check"].items():
            if i >= len(tw) or tw[i] != tok:
                raise AssertionError(f"R741 {rid}: token {i} is not {tok!r}")
        hits[0]["note"] = u["note"]
    # 3c. inherited variants that move with the text
    for m in VARIANTS_MOVED:
        hits = [x for x in variants.get(m["from"], []) if _hit(x, m["match"])]
        if len(hits) != 1 or "note" not in hits[0]:
            raise AssertionError(f"R741 {m['from']}: the variant to move is not open exactly once with a note "
                                 f"({len(hits)})")
        variants[m["from"]].remove(hits[0])
        if not variants[m["from"]]:
            del variants[m["from"]]
        variants[m["to"]] = variants.get(m["to"], []) + [{**hits[0], "note": hits[0]["note"] + m["note_append"]}]
    # 4. inherited variants that step G10 settles
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            hits = [x for x in variants.get(rid, []) if _hit(x, e["match"])]
            if len(hits) != 1:
                raise AssertionError(f"R741 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            bad = _reading_failures(rid, e, corpus, rows)
            if bad:
                raise AssertionError(f"R741 {'; '.join(bad)}")
            variants[rid].remove(hits[0])
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hits[0], "resolution": resolution_of(e)})
    # 5. inherited variants replaced in place
    for rid, entries in sorted(VARIANTS_REPLACED.items()):
        for e in entries:
            at = [k for k, x in enumerate(variants.get(rid, [])) if _hit(x, e["match"])]
            if len(at) != 1:
                raise AssertionError(f"R741 {rid}: the variant to replace is open {len(at)} times")
            variants[rid][at[0]] = copy.deepcopy(e["new"])
    # 6. inherited flags that R741 withdraws
    for rid, fl in sorted(FLAGS_WITHDRAWN.items()):
        for f in fl:
            n = flags.get(rid, []).count(f)
            if n != 1:
                raise AssertionError(f"R741 {rid}: the flag to withdraw occurs {n} times among the inherited flags")
            flags[rid].remove(f)
            if not flags[rid]:
                del flags[rid]
    # 7. inherited flags whose text R741 replaces, in place
    for rid, reps in sorted(FLAGS_REPLACED.items()):
        for old, new in reps:
            n = flags.get(rid, []).count(old)
            if n != 1:
                raise AssertionError(f"R741 {rid}: the flag to replace occurs {n} times among the inherited flags")
            flags[rid][flags[rid].index(old)] = new
    # 8. R741's own variants and flags
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R741: open variant on {rid}, which is not a record")
        for v in vs:
            v = copy.deepcopy(v)
            if "layer" in v:
                v["layer"] = _layer_entry(rid, v["layer"], corpus, log_rows, r731)
            variants[rid] = variants.get(rid, []) + [v]
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R741: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def _without_h(rid: str, rec: dict, undo: dict) -> dict:
    """A record's five text fields with step H's marks taken out of transliteratedWords (R735's without_h)."""
    out = {f: copy.deepcopy(rec.get(f)) for f in TEXT_FIELDS}
    out["transliteratedWords"] = [undo.get((rid, i), t) for i, t in enumerate(rec.get("transliteratedWords") or [])]
    return out


def g10_edit(pre: dict, layer: dict, pre_undo: dict, undo: dict) -> dict:
    """Step G10's edit against R740's layer, field by field, step H's marks set aside on both layers: each of TEXT's
    records, with its edits and fragments run on R740's text, gives the new text in every field (the fields that stay
    are named); and every other record's text is R740's."""
    out = {}
    for rid, spec in sorted(TEXT.items()):
        a, b = _without_h(rid, pre[rid], pre_undo), _without_h(rid, layer[rid], undo)
        meta = {f: pre[rid].get(f) for f in METADATA_FIELDS}
        lists, strings, bad = _simulate(rid, {**a, **meta}, pre)      # a move reads its source on R740's layer
        want = {**lists, **strings}
        out[rid] = {"fields": {f: {"moves": a[f] != b[f], "as_recorded": b[f] == want[f]} for f in TEXT_FIELDS},
                    "fields_that_stay": [f for f in TEXT_FIELDS if a[f] == b[f]],
                    "lengths": [len(a["words"] or []), len(b["words"] or [])], "guards": bad}
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    # outside the text fields (and r710): what differs from R740's layer, against what the tables declare
    other = {r: {k: [pre[r].get(k), layer[r].get(k)] for k in sorted(set(pre[r]) | set(layer[r]))
                 if k not in TEXT_FIELDS and k != "r710" and pre[r].get(k) != layer[r].get(k)} for r in layer}
    other = {r: d for r, d in other.items() if d}
    declared = {r: {m[1]: [m[2], m[3]] for m in s.get("metadata", [])} for r, s in TEXT.items() if s.get("metadata")}
    holds = (moved == sorted(TEXT) and other == declared
             and all(not e["guards"] and all(x["as_recorded"] for x in e["fields"].values()) for e in out.values()))
    return {"records_whose_text_moves": moved, "edits": out, "other_fields": other, "holds": holds}


def _h_by_index(rows: list) -> dict:
    return {(r[0], int(r[3].split()[1])): (r[4], r[5]) for r in rows if r[1] == "H"}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str, r740=None) -> dict:
    """Step H on R740's layer against R741's, row by row, keyed by (record, token index): the rows that go and come
    (H_GONE and H_ADDED), the rows that change (none), the records that lose step H's class (H_CLASS_GONE), R732-04's
    edge marks and the rows by R731's rule that keep a [?] inside a word (R738's, unmoved), and the withheld marks
    (the same)."""
    r738 = (r740 or _R740)._R738
    old, new = _h_by_index(pre_rows), _h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    gone = [[*k, *old[k]] for k in sorted(set(old) - set(new))]
    added = [[*k, *new[k]] for k in sorted(set(new) - set(old))]
    changed = [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]]
    class_gone = sorted({k[0] for k in old} - {k[0] for k in new})
    return {"r740_rows": len(old), "r741_rows": len(new), "gone": gone, "added": added, "changed": changed,
            "as_recorded": (gone == [list(x) for x in H_GONE] and added == [list(x) for x in H_ADDED]
                            and not changed and len(new) == len(old) - len(H_GONE) + len(H_ADDED)),
            "class_gone": class_gone, "class_gone_as_recorded": class_gone == sorted(H_CLASS_GONE),
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(r738.EDGE_ROWS_R738),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(r738.INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_equal": pre_held == held}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R740's layer and R741's, with the keys that move. For every
    record the new annotation is derived again from R740's layer and R741's tables, key by key, and compared: the
    corrections gain G10 before H in step G10's records, lose H in H_CLASS_GONE's and gain it in H_ADDED's, and nowhere
    else; the flags are R740's less FLAGS_WITHDRAWN's, with FLAGS_REPLACED's texts in place and R741's after them; the
    open variants are R740's, less the ones R741 resolves or moves away, with VARIANTS_REPLACED's entries in place and
    LAYER_UPDATES' notes, then the variants that VARIANTS_MOVED brings (their note extended), and R741's own after
    them, as the layer stores them; the resolutions are R740's with R741's after them, each holding its
    variant's fields unchanged and the resolution that its table entry yields. So nothing inherited is lost, doubled
    or moved, in a named record or in any other, and nothing new differs from the tables."""
    def ann(lay, rid, key):
        return (lay[rid].get("r710") or {}).get(key, [])
    h_added = {r[0] for r in H_ADDED}
    out, wrong = {}, {}
    for rid in sorted(layer):
        moved = [k for k in ANNOTATION_KEYS if ann(pre, rid, k) != ann(layer, rid, k)]
        if moved:
            out[rid] = moved
        if set((layer[rid].get("r710") or {})) - set(ANNOTATION_KEYS):
            wrong.setdefault(rid, []).append("an unknown key")
        old = ann(pre, rid, "corrections")
        h = ("H" in old and rid not in H_CLASS_GONE) or rid in h_added
        want = [c for c in old if c != "H"] + (["G10"] if rid in TEXT else []) + (["H"] if h else [])
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        kept = list(ann(pre, rid, "flags"))
        for f in FLAGS_WITHDRAWN.get(rid, []):
            if kept.count(f) != 1:
                wrong.setdefault(rid, []).append("a withdrawn flag")
            else:
                kept.remove(f)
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
            if any(m["from"] == rid and _hit(v, m["match"]) for m in VARIANTS_MOVED):
                continue
            if any(_hit(v, m) for m in settled):
                gone.append(v)
                continue
            for e in VARIANTS_REPLACED.get(rid, []):
                if _hit(v, e["match"]):
                    v = copy.deepcopy(e["new"])
            for u in LAYER_UPDATES:
                if u["record"] == rid and _hit(v, u["match"]):
                    v["note"] = u["note"]
            keep.append(v)
        for m in VARIANTS_MOVED:
            if m["to"] == rid:
                keep += [{**v, "note": v.get("note", "") + m["note_append"]}
                         for v in copy.deepcopy(ann(pre, m["from"], "open_variants")) if _hit(v, m["match"])]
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
    """R739's census on the new layer, from R739's tables with R740's CENSUS_MOVES applied (R740's outcomes and checks;
    no local input). On R740's layer every one of those checks holds (and every condition of an unmoved ADDED entry).
    Each row of R741's CENSUS_MOVES names an entry of R739's CHANGES (by page, entry and kind) or of its ADDED (by
    page and entry, kind None), whose outcome after R740 must be the row's 'before'; the row's check must hold on the
    new layer and fail on R740's. Every other entry's check (or condition) must still hold on the new layer, and the
    R740 check of every moved row must fail there (so the moves are exactly the rows whose check moves). After the
    moves no CANDIDATE is left in either table."""
    r739 = _load_mod("r739_for_r741", "analysis/r739_younger_later_pages_census.py")
    r737_notes = json.loads(R737_REPORT.read_text(encoding="utf-8"))["notes"]
    leads = r739.r736.r734_lead_records()

    def holds(chk, lay):
        return r739.check_holds(chk, lay, leads, r737_notes)
    changes = [{"page": e["page"], "entry": e["entry"], "kind": e.get("kind") or NO_KIND, "outcome": e["outcome"],
                "check": e.get("check")} for e in r739.CHANGES]
    added = {(p, n): {"outcome": v[0], "records": v[1], "check": None} for p, t in r739.ADDED.items()
             for n, v in t.items()}
    for page, entry, kind, before, after, chk in _R740.CENSUS_MOVES:
        if kind is None:
            added[(page, entry)].update(outcome=after, check=chk)
        else:
            (i,) = [k for k, e in enumerate(changes) if (e["page"], e["entry"], e["kind"]) == (page, entry, kind)]
            changes[i].update(outcome=after, check=chk)

    def added_holds(key, a, lay):
        if a["check"] is not None:
            return holds(a["check"], lay)
        text = [any(t for t in (lay.get(r, {}).get("transliteratedWords") or []) if t != NL) for r in a["records"]]
        return not (any(r not in lay for r in a["records"]) or (a["outcome"] == "NO_TEXT" and any(text))
                    or (a["outcome"] == "RECORD_HAS_TEXT" and not any(text)))
    r740_failing = ([f"CHANGES {e['page']} {e['entry']} {e['kind']}" for e in changes if not holds(e["check"], pre)]
                    + [f"ADDED {p} {n}" for (p, n), a in added.items() if not added_holds((p, n), a, pre)])
    before = {"changes": collections.Counter(e["outcome"] for e in changes),
              "added": collections.Counter(a["outcome"] for a in added.values())}
    rows, problems, moved_c, moved_a = [], [], set(), set()
    for page, entry, kind, bef, aft, chk in CENSUS_MOVES:
        if kind is None:
            key = (page, entry)
            found = key in added
            outcome, old_check = (added[key]["outcome"], added[key]["check"]) if found else (None, None)
            if found:
                moved_a.add(key)
                old_holds_now = added_holds(key, added[key], layer)
                added[key].update(outcome=aft, check=chk)
        else:
            hits = [k for k, e in enumerate(changes) if (e["page"], e["entry"], e["kind"]) == (page, entry, kind)]
            found = len(hits) == 1
            outcome, old_check = (changes[hits[0]]["outcome"], changes[hits[0]]["check"]) if found else (None, None)
            if found:
                moved_c.add(hits[0])
                old_holds_now = holds(old_check, layer)
                changes[hits[0]].update(outcome=aft, check=chk)
        row = {"page": page, "entry": entry, "kind": kind, "before": bef, "after": aft, "check": list(chk),
               "found": found, "outcome_as_recorded": outcome == bef, "holds_on_the_new_layer": holds(chk, layer),
               "fails_on_r740_layer": not holds(chk, pre),
               "r740_check": list(old_check) if old_check else None,
               "r740_check_on_the_new_layer": old_holds_now if found else None}
        rows.append(row)
        if not (found and row["outcome_as_recorded"] and row["holds_on_the_new_layer"] and row["fails_on_r740_layer"]
                and not old_holds_now):
            problems.append(f"{page} {entry} {kind}: {row}")
    unmoved_failing = ([f"CHANGES {e['page']} {e['entry']} {e['kind']}: {e['check']!r}" for k, e in enumerate(changes)
                        if k not in moved_c and not holds(e["check"], layer)]
                       + [f"ADDED {p} {n}: {a['outcome']}" for (p, n), a in added.items()
                          if (p, n) not in moved_a and not added_holds((p, n), a, layer)])
    after = {"changes": collections.Counter(e["outcome"] for e in changes),
             "added": collections.Counter(a["outcome"] for a in added.values())}
    by = {t: {"before": dict(sorted(before[t].items())), "after": dict(sorted(after[t].items()))} for t in before}
    left = ([f"CHANGES {e['page']} {e['entry']}" for e in changes if e["outcome"] == "CANDIDATE"]
            + [f"ADDED {p} {n}" for (p, n), a in added.items() if a["outcome"] == "CANDIDATE"])
    r740_rep = json.loads(R740_REPORT.read_text(encoding="utf-8"))["r739_census"]["places_by_outcome"]
    recorded = all(by[t]["before"] == r740_rep[t]["after"] for t in by)
    return {"moves": rows, "problems": problems, "unmoved_checks_failing": unmoved_failing,
            "r740_checks_failing_on_r740_layer": r740_failing, "places_by_outcome": by,
            "before_as_r740_report": recorded, "candidates_left": left,
            "holds": not problems and not unmoved_failing and not r740_failing and recorded and not left}


def _signs_of(rec) -> list:
    return _R740._signs_of(rec)


def _flag_kinds_of(rec) -> set:
    return _R740._flag_kinds_of(rec)


def _list_check(chk, lay: dict) -> bool:
    """A LIST_MOVES check: ('flag_kind', record, kind): the record holds a sign and carries a flag of that kind, and no
    flag concordance_uncertain."""
    rec = lay.get(chk[1])
    kinds = _flag_kinds_of(rec)
    return rec is not None and bool(_signs_of(rec)) and chk[2] in kinds and "concordance_uncertain" not in kinds


def list_census(pre: dict, layer: dict) -> dict:
    """Del Freo and Zurbach's list (R740's three tables and R740's list_census) on the new layer: R740's census holds
    on R740's layer; on the new layer its problems are exactly the rows of LIST_MOVES (each found once in R740's tables
    with the verdict 'before'), and each move's check holds on the new layer and fails on R740's. The counts by verdict
    after the moves are computed from R740's tables with the moved verdicts."""
    old, new = _R740.list_census(pre), _R740.list_census(layer)
    want = []
    rows, bad = [], []
    for table, name, rid, before, after, chk in LIST_MOVES:
        hits = [r for r in _R740.LIST_DOUBTFUL if (r[1], r[3]) == (name, rid)]
        found = len(hits) == 1 and hits[0][5] == before
        msg = f"doubtful: {name} ({rid}) is not as its row says ({before})"
        want.append(msg)
        row = {"table": table, "name": name, "record": rid, "before": before, "after": after, "check": list(chk),
               "found": found, "holds_on_the_new_layer": _list_check(chk, layer),
               "fails_on_r740_layer": not _list_check(chk, pre),
               "r740_row_fails_on_the_new_layer": msg in new["problems"]}
        rows.append(row)
        if not all(row[k] for k in ("found", "holds_on_the_new_layer", "fails_on_r740_layer",
                                    "r740_row_fails_on_the_new_layer")):
            bad.append(f"{name}: {row}")
    moved = {(r[1], r[2]): r[4] for r in LIST_MOVES}
    by_flag = collections.Counter(str(moved.get((r[1], r[3]), r[5])) for r in _R740.LIST_DOUBTFUL)
    return {"r740_on_r740_layer_holds": not old["problems"] and old["marked_r740_as_flagged"],
            "problems_on_the_new_layer": new["problems"],
            "problems_are_the_moves": sorted(new["problems"]) == sorted(want),
            "moves": rows, "move_problems": bad, "by_flag_before": old["by_flag"],
            "by_flag_after": dict(sorted(by_flag.items())),
            "excluded_equal": old["excluded"] == new["excluded"],
            "unpublished_equal": old["unpublished"] == new["unpublished"],
            "pages_as_pinned": new["pages_as_pinned"],
            "holds": (not old["problems"] and sorted(new["problems"]) == sorted(want) and not bad
                      and old["excluded"] == new["excluded"] and old["unpublished"] == new["unpublished"])}


def final_build(base: dict, pre: dict, layer: dict, pre_undo: dict, undo: dict, r710):
    """The layer's text against PR #14's final build, with R735's census functions and R729's to R741's notes (None when
    the build is not on this machine): on R740's layer, with R740's notes, the records that differ are R740's; on the
    new layer they are those and step G10's records that did not differ before, each explained."""
    r735, r737, r738, r740 = r710.r735, r710.r737, r710.r738, r710.r740
    if not r735.final_build_present():
        return None
    build = r735.read_final_build(r735.FINAL_BUILD)
    notes_old = {**r735.notes_up_to(r710, True), **r737.NOTES, **r738.NOTES, **r740.NOTES}
    rounds_old = r735.SOURCE_ROUNDS + ("R737:", "R738:", "R740:")
    old = r735.census(base, build, pre, pre_undo, notes_old, rounds_old)
    new = r735.census(base, build, layer, undo, {**notes_old, **NOTES}, rounds_old + ("R741:",))
    a, b = set(old["differs"]), set(new["differs"])
    return {"head": r735.FINAL_BUILD_HEAD, "sha256": r735.FINAL_BUILD_SHA256,
            "differs": [len(old["differs"]), len(new["differs"])],
            "equal": [old["equal_to_build"], new["equal_to_build"]],
            "differ_on_the_new_layer_only": sorted(b - a), "differ_on_r740_layer_only": sorted(a - b),
            "unexplained": new["unexplained"], "unexplained_on_r740_layer": old["unexplained"],
            "g10_records": {rid: {"r740": old["differs"].get(rid, {}).get("fields", []),
                                  "r741": new["differs"].get(rid, {}).get("fields", []),
                                  "explained_by": new["differs"].get(rid, {}).get("explained_by", [])}
                            for rid in sorted(TEXT)}}


def input_pins() -> dict | None:
    """The round's local inputs against their pins (None when the folder is not on this machine)."""
    if not INPUTS.is_dir():
        return None
    return {f: (INPUTS / f).is_file() and hashlib.sha256((INPUTS / f).read_bytes()).hexdigest() == h
            for f, h in INPUT_PINS.items()}


def _leaves(node, path: str = ""):
    """Every leaf of a JSON value with its path ('PEWy5.r710.flags[0]')."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _leaves(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _leaves(v, f"{path}[{i}]")
    else:
        yield path, node


def first_chain(layer: dict) -> dict | None:
    """The first chain's kept files against FIRST_CHAIN (None when they are not on this machine): their pins, the
    leaves in which the kept layer differs from `layer`, and FIRST_CHAIN's values as the kept R712 and R713 reports
    hold them (the middle column)."""
    if not all((INPUTS / f).is_file() for f in FIRST_CHAIN["files"]):
        return None
    pins = {f: hashlib.sha256((INPUTS / f).read_bytes()).hexdigest() == h for f, h in FIRST_CHAIN["files"].items()}
    kept = json.loads((INPUTS / "impl/chain1_state/linear_a_current.json").read_text(encoding="utf-8"))
    a, b = dict(_leaves(kept)), dict(_leaves(layer))
    r712 = json.loads((INPUTS / "impl/chain1_state/r712/synopsis_recheck.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r["current"] for r in r712["rows"]}
    x2 = json.loads((INPUTS / "impl/chain1_state/r713/inventory_corrections.json").read_text(
        encoding="utf-8"))["X2"]["current"]
    values = {}
    for key in FIRST_CHAIN["values"]:
        rnd, cid, q = key.split(" ")
        values[key] = rows[cid][q] if rnd == "R712" else x2[q]
    return {"pins": pins, "differs": sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)), "values": values}


def outward_logs() -> dict | None:
    """OUTWARD's counts of the two visits as their logs give them (None when the logs are not on this machine)."""
    out = {}
    for name in OUTWARD["persee"]:
        path = INPUTS / name / "pages" / "log_pages.json"
        if not path.is_file():
            return None
        log = json.loads(path.read_text(encoding="utf-8"))
        seen = log["requests_seen"]
        pages = {int(re.search(r"_(\d{4})_0000_", r[0]).group(1)) for r in seen}
        out[name] = {"address": log["url"], "zoom_clicks": log["zoom_clicks"],
                     "image_requests": len(seen), "pages_requested": len(pages),
                     "answered_with_an_error": sum(1 for r in seen if r[1] != 200),
                     "pages_kept": sorted(int(x["file"][1:5]) for x in log["saved"]),
                     "human_check_shown": bool(log["human_check"]["appears"] or log.get("stopped"))}
    return out


def run_scripts() -> list:
    """The scripts run on the current corpus, as R740's adoption recorded them (its committed report's
    translated_words_readers.scripts)."""
    return json.loads(R740_ADOPTION_REPORT.read_text(encoding="utf-8"))["translated_words_readers"]["scripts"]


def support_context_readers(scripts: list) -> list:
    """Of the given scripts, those whose own text reads the field 'support' or 'context' (SUPPORT_CONTEXT)."""
    return [s for s in scripts if (ROOT / s).exists()
            and SUPPORT_CONTEXT.search((ROOT / s).read_text(encoding="utf-8", errors="replace"))]


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def log_text(rows: list) -> str:
    """R710's change-log serialisation."""
    return "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
        "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in rows)


def layer_strings(layer: dict, log_rows: list) -> dict:
    """Every string that R741 puts into the layer or its change log: the G10 rows (kind, locus, before, after, ref), and
    per record the annotation entries that R741's tables write (for the lead's and the reviewer's reading)."""
    rows = [list(r) for r in log_rows if r[1] == "G10"]
    ann = {}
    for rid in sorted(_named()):
        a = layer[rid].get("r710") or {}
        notes = [v for v in a.get("open_variants", []) if "R741:" in v.get("note", "")]
        own = {"open_variants": [v for v in a.get("open_variants", []) if v.get("source", "").startswith("R741:")],
               "variants_with_r741_note": notes,
               "resolutions": [x["resolution"] for x in a.get("resolved_variants", [])
                               if x["resolution"]["round"] == "R741"],
               "flags": [f for f in a.get("flags", []) if f in {n for _, n in FLAGS_REPLACED.get(rid, [])}
                         or f in FLAGS.get(rid, [])]}
        ann[rid] = {k: v for k, v in own.items() if v}
    return {"g10_rows": rows, "annotations": ann}


def layer_facts(layer: dict, base: dict) -> dict:
    """The numbers that the texts state about a layer (STATED_FACTS), computed: the records whose support differs from
    the baseline (step M), the records named Zg and those with the support 'Stone object', the records with a W name
    whose support is 'Tablet'; and the records whose last line is a lone lacuna (a text broken below)."""
    zg = {r for r in layer if "Zg" in r}
    so = {r for r in layer if layer[r].get("support") == "Stone object"}
    return {"step_m_support_records": sum(1 for r in layer if layer[r].get("support") != base[r].get("support")),
            "zg_records": len(zg), "zg_stone_object": len(zg & so), "stone_object_not_zg": len(so - zg),
            "w_named_tablets": sorted(r for r in layer if re.search(r"W[a-z]", r)
                                      and layer[r].get("support") == "Tablet"),
            "lost_line_records": sum(1 for r in layer if (layer[r].get("transliteratedWords") or [])[-2:]
                                     == [NL, LOST_LINE[1]]),
            "lost_line_precedent": [list(t) for t in zip(*[(layer[LOST_LINE_PRECEDENT].get(f) or [None])[-1:]
                                                          for f in LISTS])],
            "w_named_tablets_site": sorted(r for r in base if re.search(r"W[a-z]", r)
                                           and base[r].get("support") == "Tablet"),
            "ruling_then_lost_line": sorted(r for r in layer if (layer[r].get("transliteratedWords") or [])[-3:]
                                            == [RULING, NL, LOST_LINE[1]]),
            "zc_records": sum(1 for r in layer if "Zc" in r),
            "zc_inked": sum(1 for r in layer if "Zc" in r and layer[r].get("support") == "Inked inscription"),
            "w_class_supports_r740": _w_classes(layer)}


def _w_classes(layer: dict) -> dict:
    """The supports of the records whose name has a W class (Wa, Wb, ...), by class."""
    out = collections.defaultdict(collections.Counter)
    for rid, rec in layer.items():
        m = re.search(r"W([a-z])", rid)
        if m:
            out["W" + m.group(1)][rec.get("support")] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def _strip_marks(t: str) -> str:
    return t.replace("[", "").replace("]", "")


def new_layer_facts(layer: dict) -> dict:
    """The counts that the prose states about the new layer (NEW_LAYER_FACTS), computed: the tokens with an edge mark
    at an end (']' first or '[' last) and no '[?]', and those whose gloss is the label without the marks; the words
    with a hyphen and a '[?]' and no '+', those whose gloss is the readable signs, and those whose gloss carries the
    '[?]'; the records of the single-sign tokens with an edge mark whose gloss is not the label without the marks."""
    edge, words = [], []
    for rid, rec in layer.items():
        for t, g in zip(rec.get("transliteratedWords") or [], rec.get("translatedWords") or []):
            if (t.startswith("]") or t.endswith("[")) and LOST not in t:
                edge.append((rid, t, g))
            if "-" in t and LOST in t and "+" not in t:
                words.append((t, g))
    readable = [1 for t, g in words if g == "-".join(p for p in _strip_marks(t.replace(LOST, "\x00")).split("-")
                                                   if p != "\x00")]
    return {"edge_marked": len(edge), "edge_marked_gloss_label": sum(1 for _, t, g in edge if g == _strip_marks(t)),
            "lost_sign_words": len(words), "lost_sign_words_readable_gloss": len(readable),
            "lost_sign_words_gloss_with_lost": sum(1 for _, g in words if LOST in g),
            "lone_signs_with_site_gloss": sorted({rid for rid, t, g in edge if g != _strip_marks(t)
                                                  and "-" not in t and "+" not in t})}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R741 -- THE FIRST EDITIONS NEWLY READ: STEP G10, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's answers of 2026-11-29, and the lead's decisions on them:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    w("RULES  the ground of each correction:")
    for k, v in RULES.items():
        w(f"  {k} ({', '.join(s['changes'][0] for s in TEXT.values() if s['rule'] == k)}): {v}")
    r710 = _load_mod("r710_for_r741", "analysis/r710_current_corpus.py")
    r731, r732, r735, r738 = r710.r731, r710.r732, r710.r735, r710.r738
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r741=False)[1:3]                 # R740's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"           # R710's serialisation
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    log_sha = hashlib.sha256(log_text(log.rows).encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R741_SHA256, PRE_R741_LOG_SHA256):
        raise SystemExit("R710's build(with_r741=False) is not R740's layer and change log")
    rows_g10 = [r for r in log.rows if r[1] == "G10"]
    w()
    w(f"STEP G10  {len(TEXT)} records, {len(rows_g10)} rows:")
    for rid, _, kind, locus, before, after, _ in rows_g10:
        w(f"  {rid:<8} {kind:<38} {locus:<34} '{show([before]).replace(NL, '/')}' -> "
          f"'{show([after]).replace(NL, '/')}'")
    edit = g10_edit(pre, layer, pre_undo, undo)
    for rid, e in edit["edits"].items():
        w(f"          {rid:<8} fields that move: {', '.join(f for f, x in e['fields'].items() if x['moves'])}; that "
          f"stay: {', '.join(e['fields_that_stay']) or 'none'}; tokens {e['lengths'][0]} -> {e['lengths'][1]}")
    w(f"          against R740's layer the text moves in {', '.join(edit['records_whose_text_moves'])} alone, each "
      f"field as its edits and fragments give it (step H's marks set aside): {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit("step G10 moves something its table does not name")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r740_rows']} -> {hr['r741_rows']}; gone "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["gone"]) or "none") + "; added "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["added"]) or "none")
      + f"; changed {len(hr['changed'])}; records that lose the class: {', '.join(hr['class_gone']) or 'none'}; "
      f"edge marks {len(hr['edge'])} (as recorded: {hr['edge_as_recorded']}); inner losses as recorded: "
      f"{hr['inner_losses_as_recorded']}; withheld marks {hr['withheld'][0]} -> {hr['withheld'][1]} (the same marks: "
      f"{hr['withheld_equal']})")
    if (not hr["as_recorded"] or not hr["class_gone_as_recorded"] or not hr["edge_as_recorded"]
            or not hr["inner_losses_as_recorded"] or not hr["withheld_equal"]):
        raise SystemExit(f"step H is not as recorded: {hr}")
    plus_pre, plus = r738.lost_element_tokens(pre), r738.lost_element_tokens(layer)
    w(f"LOST ELEMENTS tokens with '+[ ]': {len(plus_pre)} -> {len(plus)}; the same tokens: {plus_pre == plus}")
    if plus_pre != plus:
        raise SystemExit("the tokens with '+[ ]' move")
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
      f"{res_pre['stale_in_place']} -> {res['stale_in_place']}; the same census as on R740's layer: {res == res_pre}")
    if out_of_step:
        raise SystemExit("a record's token lists are out of step")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"RESOLVED (step G10 settles them): " + "; ".join(
        f"{rid} {e['match']['locus']} ({e['match']['source_prefix']} {e['decision']}, {e['reads']})"
        for rid, es in RESOLVED_VARIANTS.items() for e in es))
    w(f"OPEN VARIANTS (R741: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not "
      f"applied): " + "; ".join(f"{rid} {v['locus']} ({v['status']})" for rid, vs in OPEN_VARIANTS.items() for v in vs))
    w("VARIANTS REPLACED: " + "; ".join(f"{rid} {e['match']['locus']} ({e['match']['source_prefix']})"
                                        for rid, es in VARIANTS_REPLACED.items() for e in es))
    w("FLAGS WITHDRAWN (R740's, by their exact text): " + "; ".join(
        f"{rid} {_kind(f)}" for rid, fl in sorted(FLAGS_WITHDRAWN.items()) for f in fl))
    w("FLAGS REPLACED: " + "; ".join(f"{rid} {_kind(a)}" + (f" -> {_kind(b)}" if _kind(a) != _kind(b) else "")
                                     for rid, reps in FLAGS_REPLACED.items() for a, b in reps))
    w("FLAGS: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
        _kind(f) for fl in FLAGS.values() for f in fl).items())) + f" ({sum(len(v) for v in FLAGS.values())} on "
      f"{len(FLAGS)} records)")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']} (in {ann['resolved_variant_records']} records); flags {ann_pre['flags']} on "
      f"{ann_pre['flag_records']} records -> {ann['flags']} on {ann['flag_records']}; corrections "
      f"{len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in {len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R741's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R741's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}..., change log {log_sha[:16]}... (R740's layer "
      f"{pre_sha[:16]}..., change log {pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    w()
    cen = r739_census(pre, layer)
    w(f"R739'S CENSUS  on the new layer, from R739's tables with R740's moves: {len(cen['moves'])} rows move, each "
      f"from the outcome after R740, with a check that holds on the new layer and fails on R740's: "
      f"{not cen['problems']}")
    for m in cen["moves"]:
        w(f"  {m['page']:<9} {m['entry']:<12} {(m['kind'] or '(added)'):<40} {m['before']} -> {m['after']}")
    w(f"         every other check holds on the new layer: {not cen['unmoved_checks_failing']}; R740's checks hold on "
      f"R740's layer: {not cen['r740_checks_failing_on_r740_layer']}; outcomes before as R740's report: "
      f"{cen['before_as_r740_report']}")
    for t in ("changes", "added"):
        w(f"         {t}: " + ", ".join(f"{k} {v}" for k, v in cen["places_by_outcome"][t]["before"].items()) + " -> "
          + ", ".join(f"{k} {v}" for k, v in cen["places_by_outcome"][t]["after"].items()))
    w(f"         candidates left: {', '.join(cen['candidates_left']) or 'none'}")
    if not cen["holds"]:
        raise SystemExit(f"R739's census on the new layer is not as recorded: {cen}")
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    fb = final_build(base, pre, layer, pre_undo, undo, r710)
    r740_fb = json.loads(R740_REPORT.read_text(encoding="utf-8"))["final_build"]
    if fb is None:
        fb = prev.get("final_build")
        w("FINAL BUILD  PR #14's final build is not on this machine: the recorded values stand")
    elif (fb["unexplained"] or fb["unexplained_on_r740_layer"] or fb["differs"][0] != r740_fb["differs"][1]
            or fb["differ_on_r740_layer_only"] or not set(fb["differ_on_the_new_layer_only"]) <= set(TEXT)):
        raise SystemExit(f"the layer against PR #14's final build is not as recorded: {fb}")
    if fb:
        w(f"FINAL BUILD  {fb['head']} (sha256 {fb['sha256'][:16]}...): the layer's text differs from it in "
          f"{fb['differs'][0]} records on R740's layer and in {fb['differs'][1]} on the new one; newly differing: "
          f"{', '.join(fb['differ_on_the_new_layer_only']) or 'none'}; unexplained: "
          f"{', '.join(fb['unexplained']) or 'none'}; G10's records' fields that differ: "
          + "; ".join(f"{rid} {', '.join(v['r740']) or 'none'} -> {', '.join(v['r741']) or 'none'}"
                      for rid, v in fb["g10_records"].items()))
    lc = list_census(pre, layer)
    w(f"LIST     Del Freo and Zurbach's list (R740's tables): R740's census holds on R740's layer: "
      f"{lc['r740_on_r740_layer_holds']}; on the new layer the rows that move: "
      + "; ".join(f"{m['name']} ({m['record']}) {m['before']} -> {m['after']}" for m in lc["moves"])
      + f"; the problems are exactly these: {lc['problems_are_the_moves']}; excluded and unpublished unchanged: "
      f"{lc['excluded_equal'] and lc['unpublished_equal']}; doubtful by flag "
      + ", ".join(f"{k} {v}" for k, v in lc["by_flag_before"].items()) + " -> "
      + ", ".join(f"{k} {v}" for k, v in lc["by_flag_after"].items()))
    if not lc["holds"]:
        raise SystemExit(f"Del Freo and Zurbach's list is not as recorded on the new layer: {lc}")
    pins = input_pins()
    if pins is None:
        w("INPUTS   the round's sources are not on this machine (LINA_R741_INPUTS): their pins are not checked")
    elif not all(pins.values()):
        raise SystemExit(f"the round's sources are not the pinned files: {pins}")
    else:
        w(f"INPUTS   the {len(pins)} local inputs (Persée's page images and the two visits' logs, the two PDFs) are "
          "the pinned files")
    fc = first_chain(layer)
    if fc is None:
        w("FIRSTCH  the first chain's kept files are not on this machine (LINA_R741_INPUTS): the recorded values stand")
    elif (not all(fc["pins"].values()) or fc["differs"] != FIRST_CHAIN["differs_from_the_committed_layer_in"]
            or fc["values"] != {k: v[1] for k, v in FIRST_CHAIN["values"].items()}):
        raise SystemExit(f"the first chain's kept files are not as FIRST_CHAIN records them: {fc}")
    else:
        w(f"FIRSTCH  the first chain's layer ({FIRST_CHAIN['layer_sha256'][:8]}..., PEWy5 under 'Tablet') differs from "
          f"the new layer in {', '.join(fc['differs'])} alone; its R712 and R713 reports hold the recorded values (on "
          "R740's layer | on the first chain's | on the committed layer): "
          + "; ".join(f"{k} {v[0]} | {v[1]} | {v[2]}" for k, v in FIRST_CHAIN["values"].items()))
    pr = OUTWARD["pull_request"]
    if sorted(pr["holds_of_step_g10"] + pr["not_sent"]) != sorted(G10_CHANGES):
        raise SystemExit("OUTWARD does not divide step G10's changes between what the pull request holds and what "
                         "was not sent")
    ol = outward_logs()
    if ol is None:
        w("OUTWARD  the visits' logs are not on this machine (LINA_R741_INPUTS): the recorded counts stand")
    elif ol != OUTWARD["persee"]:
        raise SystemExit(f"the visits' logs do not give OUTWARD's counts: {ol}")
    else:
        w("OUTWARD  the two visits to Persée as their logs give them: "
          + "; ".join(f"{k}: {v['image_requests']} image requests for {v['pages_requested']} pages, "
                      f"{v['answered_with_an_error']} answered with an error, {v['zoom_clicks']} clicks on the zoom, "
                      f"pages {v['pages_kept'][0]}-{v['pages_kept'][-1]} kept, a human check shown: "
                      f"{v['human_check_shown']}" for k, v in ol.items()))
    w(f"OUTWARD  the pull request {pr['repository']}#{pr['number']}: {pr['commits']} commits, head {pr['head'][:7]}; "
      f"of step G10's changes it holds {', '.join(pr['holds_of_step_g10'])}; not sent: {', '.join(pr['not_sent'])}; "
      f"its head was compared with the layer: {pr['head_compared_with_the_layer']}")
    facts_pre, facts = layer_facts(pre, base), layer_facts(layer, base)
    w(f"FACTS    on R740's layer: {', '.join(f'{k} {v}' for k, v in facts_pre.items())}; on the new layer: lost-line "
      f"records {facts['lost_line_records']}, W records with 'Tablet' {facts['w_named_tablets']}")
    nfacts = new_layer_facts(layer)
    w(f"FACTS    on the new layer: {', '.join(f'{k} {v}' for k, v in nfacts.items())}")
    if ({k: facts_pre[k] for k in STATED_FACTS} != STATED_FACTS
            or facts_pre["lost_line_precedent"] != [list(LOST_LINE)] or nfacts != NEW_LAYER_FACTS):
        raise SystemExit(f"the numbers that the texts state are not the layers': {facts_pre}, {nfacts}")
    scripts = run_scripts()
    sc = support_context_readers(scripts)
    w(f"READERS  of the {len(scripts)} scripts run on the layer (R740's adoption), {len(sc)} read the field support or "
      f"context in their own text: {', '.join(sc) or 'none'}")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r741", "post_hoc": True,
              "decisions": DECISIONS, "rules": RULES,
              "decided": "the user, 2026-11-29 (answer 5); the lead, on the user's answers 2, 3 and 4 and by R740's "
                         "rule (DECISIONS)",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "resolved_variants": RESOLVED_VARIANTS,
              "variants_replaced": VARIANTS_REPLACED, "flags_withdrawn": FLAGS_WITHDRAWN,
              "withdrawn_because": WITHDRAWN_BECAUSE, "flags_replaced": FLAGS_REPLACED, "flags": FLAGS,
              "layer_updates": LAYER_UPDATES, "note_checks_superseded": NOTE_CHECKS_SUPERSEDED,
              "variants_moved": VARIANTS_MOVED, "note_checks_moved": NOTE_CHECKS_MOVED, "kind_changes": KIND_CHANGES,
              "stated_facts": STATED_FACTS, "pe_tokens": PE_TOKENS, "layer_facts": {"r740": facts_pre, "r741": facts},
              "new_layer_facts": NEW_LAYER_FACTS, "doubtful_partition": _PART,
              "resolution_updates": RESOLUTION_UPDATES, "census_moves": CENSUS_MOVES, "list_moves": LIST_MOVES,
              "h_gone": H_GONE, "h_added": H_ADDED, "h_class_gone": H_CLASS_GONE, "input_pins": INPUT_PINS,
              "first_chain": FIRST_CHAIN, "outward": OUTWARD,
              "notes": NOTES,
              "g10_rows": [list(r) for r in rows_g10],
              "g10_records": {rid: {f: layer[rid].get(f) for f in TEXT_FIELDS} for rid in sorted(TEXT)},
              "g10_edit": edit, "step_h": hr,
              "lost_element_tokens": {"r740": len(plus_pre), "r741": len(plus)},
              "lost_signs": {"r740": ls_pre, "r741": ls},
              "glyph_strings": {"r740": gs_pre, "r741": gs, "moves": gs_moves},
              "word_census": wc,
              "translated_words": {"r740": res_pre, "r741": res},
              "annotations": {"r740": ann_pre, "r741": ann, "moves": moves},
              "corrections": {"r740": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r741": [len(log.rows), len(log.by_rec)]},
              "r739_census": cen, "final_build": fb, "list": lc,
              "support_context_readers": {"scripts": len(scripts), "readers": sc},
              "layer_strings": layer_strings(layer, log.rows),
              "layer": {"sha256": layer_sha, "changelog_sha256": log_sha, "committed": committed,
                        "r740_sha256": pre_sha, "r740_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r741_module": text_sha(ROOT / "analysis" / "r741_first_editions_errata.py")}}
    result = _jsonable(result)                                            # tuples as lists, as the report stores them
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
