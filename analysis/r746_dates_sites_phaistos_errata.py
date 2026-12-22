"""
R746 -- FOUR OF THE QUESTIONS THAT EARLIER ROUNDS LEFT OPEN, DECIDED: THE PERIODS OF R744'S DATING TABLE IN THE FIELD
`context`, THE SITES OF THE RECORDS NAMED ARKH AND OF ARG ZG 1, PH WC 46 AND ITS '≈', AND THE SIGN GROUPS OF PH 12 AND
PH 13: STEP G13, AS DATA (post hoc)
====================================================================================================================

Why. The rounds R743 and R744 closed with seven questions for the user. On 2026-12-20 the user handed them over (the
user's own words: 'Lina: you decide.'), and they were decided the same day on the user's side, by the one who passes
the user's answers on, each as the lead had recommended: one layer round for four of them, no change for two (an
edition's word divider against Younger stays an open variant; no context is written by the site's later-value
convention), and nothing is sent to the site's pull request until this round is done. This module holds the layer
round as data: what the lead read, what the layer changes and what it leaves, each decision named as whose it is
(DECISIONS) and each change with the ground it rests on (RULES). Every change can be struck without touching the rest
of the tables; a strike changes the layer's bytes.

The four questions and what the round does with them.
  1  Should the periods of R744's dating table (reports/r744/dating.tsv) fill the layer's field `context`, which is
     empty in 119 of the table's records? Decided: yes, with a flag on each record that names its source, KH 94 and
     KH 99 waiting. Read on the page for this round, the sources hold back fifteen more (CONTEXT_HELD): the
     fourteen rows whose period the page gives with a word or a mark of doubt, and KN 49, whose period is no value
     of the field. 102 records are written (R746-01) and 17 are not; the date of the Arkhanes tablets, for which
     three sources held name three dates, is an open variant on ten.
  2  The site 'Arkhalkhori' on the twelve records named ARKH and on ARG Zg 1, and 'Crete' on the four records named
     CR. Decided: the twelve take 'Arkhanes' (R746-02), ARG Zg 1 takes 'Argos' (R746-03); the two axes AR Zf 1 and
     AR Zf 2 keep 'Arkhalkhori', AN Zb 1 keeps 'Anemospilia', and 'Crete' stays.
  3  The other records that count a sign twice with a token '≈'. Decided: PH Wc 46 alone is corrected (R746-04).
  7  A lead of R744's review: Younger divides the logograms of PH 12 a and PH 13 a otherwise than the layer.
     Decided: collate, apply the layer's rule, and report a recount of R744 beside the registered result. Four
     records join by a hyphen signs that GORILA V enters singly and Younger sets apart or divides otherwise: the
     joins go, and the tokens keep their order
     (R746-05 PH 13 a, R746-06 PH 13 c, R746-07 PH 12 a, R746-08 PH 9 b; the recount is the adoption's).

What was read. GORILA V, the foreword of its 'Index des signes' (135-140) and the index's entries of the signs that
stand on PH 9 b, PH 12, PH 13 and PH Wc 46; GORILA I 298-305 (PH 9, PH 10, PH 12, PH 13, PH 14, PH 15) and II 96
(PH Wc 46); Younger's entries in both archived states of his page, and in its last state the heads of the entries
behind the 119 rows; GORILA III's introduction (XII-XVII and XIX) and the title leaf of its first section;
GORILA IV 142-143 and the title leaf before them; the first
editions of KH 94, KH 95 and KH 96 (Hallager, Vlasakis and Markoulakis 1991) and of KH 97 and KH 99
(Andreadaki-Vlasaki and Hallager 2007) for their find contexts; p. 333 of the book on Archanes that R743 read;
R744's dating table. An independent reviewer made its own reading of the same sources before it saw the lead's
(NOTES); for a lead that the notes list and no row acts on it opened GORILA I 268-269 (MA 1), which the lead has
seen since.

R710's build applies the module behind build(with_r746): it forks an eleventh time, after step G12, runs R743's tail
on the copy (which gives the inherited annotations), then step G13, R732's step H, unchanged, and annotate() here,
which re-checks every inherited annotation against the new layer. main() reads build() and build(with_r746=False),
R743's layer, and writes the census of the step.

Claim ceiling. Bookkeeping of what printed sources and one web page say of the records that the tables name. No
reading of the script, no value, no name and no affiliation is claimed, and no date is established: a period in the
field `context` is a source's statement of a find context. Post hoc.
Usage: r746_dates_sites_phaistos_errata.py. Local inputs, never committed, are needed by no part of main(): the
sources were read by the lead and are named in the texts.
"""
from __future__ import annotations

import collections
import copy
import csv
import hashlib
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
DATING = ROOT / "reports" / "r744" / "dating.tsv"                     # R744's dating table (pinned by R744)
DATING_TEXT_SHA256 = "8963da64c1f853dcef9539c88201f9e048d6ce65e416877f448a4ce0c386c29f"
OUT_DIR = ROOT / "reports" / "r746"
OUT_JSON = OUT_DIR / "dates_sites_phaistos_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r746_dates_sites_phaistos_errata_results.txt"
PRE_R746_SHA256 = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"     # R743's layer
PRE_R746_LOG_SHA256 = "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2"  # R743's change log
LISTS = ("words", "transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
METADATA_FIELDS = ("site", "context")     # the fields outside the text that step G13 changes
METADATA_KINDS = {"site": "site_metadata", "context": "context_metadata"}
FLAG_KIND_OF = {"site": "site_changed", "context": "context_changed"}
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
ALT = "≈"                                    # the site's token between two readings
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10",
                 "G11", "G12"}
VARIANT_STATUSES = ("OPEN_EDITION", "OPEN_EDITION_VS_YOUNGER")
REPLACED_FLAG_KINDS = ("site_changed", "younger_later_text")


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R743 = _load_mod("r743_for_r746", "analysis/r743_petras_first_edition_errata.py")    # pinned; read, never re-run
_R742 = _R743._R742
_R741 = _R742._R741
_R740 = _R741._R740
_R738 = _R740._R738
_R737 = _R738._R737


def show(tokens: list) -> str:
    return _R741.show(tokens)


# glyphs (each constant but FR_E is asserted against the record it stands in by the edits' own 'before' tokens; FR_E is
# the one glyph that the round adds, and main() holds it to the glyph of every token that R743's layer labels '¹⁄₄')
S328, SYL_E, TI = "\U00010674", "\U00010621", "\U00010620"    # *328; the syllabogram E (AB 38); TI (AB 37)
FR_E = "\U00010743"                                             # the fraction sign E (GORILA's 704)
HIDE, VIR, S339 = "\U00010652", "\U00010647", "\U0001067F"      # *180 (the site's HIDE+[?]); A 100/102; *339
TE, ZU = "\U00010603", "\U00010640"
HIDE_LABEL, VIR_LABEL = "HIDE+[?]", "VIR+[?]"                   # the site's names of the plain signs *180, A 100/102
HIDE_GLOSS = "hide?"                                            # the site's gloss of *180 where it stands alone
FR_E_LABEL = "¹⁄₄"                                              # the site's label and gloss of the fraction sign E

VAS412, VIN = "\U000106AC", "\U0001064D"                  # the vase sign 412VAS; AB 131a, the wine sign
VAS412_LABEL, VIN_LABEL, VIN_GLOSS = "*412-VS", "VIN", "wine"   # the site's names of the two; its gloss of a lone VIN

G13_CHANGES = tuple(f"R746-{i:02d}" for i in range(1, 9))
_WORDS = "'Lina: you decide.'"
_SIDE = ("decided on the user's side on 2026-12-20, on the lead's recommendation, after the user's own words on the "
         "questions that the earlier rounds had left open, " + _WORDS)
_STRIKE = "R746: " + _SIDE + "; it can be struck"
_STRIKE_LEAD = "R746: the lead's decision of 2026-12-20, within the round that was " + _SIDE + "; it can be struck"
_TABLE = "R744's dating table (reports/r744/dating.tsv)"
_LAST = "in the last state of his page (the Wayback Machine's capture of 2023-11-03)"
_BOOK = ("the book on Archanes that R743 read (Y. Sakellarakis and E. Sapouna-Sakellaraki, 'Archanes. Minoan Crete in "
         "a New Light', volume I, 1997; papers/ANZb1.pdf)")
_DFZ = "Del Freo and Zurbach 2011 (BCH 135; read on Persée's page image for R740)"
_KH94_ED = ("Hallager, Vlasakis and Markoulakis 1991, the first edition ('New and hitherto unpublished Linear A "
            "documents from Kastelli, Khania', Kadmos 30; papers/KH94.pdf)")
_KH99_ED = ("Andreadaki-Vlasaki and Hallager 2007, the first edition (Proceedings of the Danish Institute at Athens V; "
            "papers/KH97.pdf, where the tablet has its old number KH 98)")

RULES = {
    "dating_table": "the field context is empty, and " + _TABLE + " gives the record a period that Younger's page "
                    "names without a word or a mark of doubt, in the head of the record's entry or in the statement "
                    "that stands over its section, in a value that the field has (two conditions of R743's rule for "
                    "a context: 'without reserve and in a value of the field'), for a piece that no edition held has "
                    "out of its context (the round's own condition) (R746-01)",
    "the_place_of_the_records_name": "Younger's heading, and for the tablets GORILA III's, names the place that the "
                                     "record's own name stands for, and the site's value names another place "
                                     "(R746-02 the records named ARKH, R746-03 ARG Zg 1)",
    "gorila_and_younger": "GORILA and Younger agree against the record, here in two signs set apart and in no third "
                          "sign: the layer's rule for a correction since R731; which sign the second is, GORILA V's "
                          "index says (R746-04 PH Wc 46)",
    "a_join_that_the_sources_do_not_carry": "the record joins by a hyphen signs that GORILA V's index enters singly, "
        "asserting no sign group and no direction of reading in these documents (V 138), and that Younger sets apart "
        "or divides otherwise. At PH 12 a, PH 13 a and PH 13 c no source held has the record's join; at PH 9 b GORILA "
        "I's tabular copy sets the two signs side by side and does not say whether they are one entry. The join "
        "goes, and a break mark stands where both sources have the break; a join or a spacing that one witness has "
        "and another has not, and an order of the signs that one witness alone gives, are open variants; the order "
        "of the record's tokens is not changed (R746-05 PH 13 a, R746-06 PH 13 c, R746-07 PH 12 a, R746-08 PH 9 b)",
}

DECISIONS = {
    "the user's words (2026-12-20)": "R743 and R744 closed with seven questions for the user. The user's own words on "
        "them, of 2026-12-20: " + _WORDS + " The line that brought them added that the seven were now for the one who "
        "passes the user's answers on to decide, and asked for the question, the evidence each way and the lead's "
        "recommendation, one paragraph each; the decisions came the same day, each as the lead had recommended: one "
        "layer round for questions 1, 2, 3 and 7, no change for 5 and 6, and for 4 nothing sent to the site's pull "
        "request until the round is done. Only the first sentence is the user's own; the decisions are told here as "
        "taken on the user's side",
    "question 1, the periods of the dating table (R746-01)": "decided: the periods fill the field for 117 records, "
        "each with a flag that names its source, and KH 94 and KH 99 wait until their entries are read. The lead's, of "
        "2026-12-20, on what the sources then said (the lead had recommended 117 before reading them): 102 are "
        "written and 17 are not, each of the 17 with a flag of the kind context_kept_empty that gives the source's "
        "words. The ground is the rule of R743's flags, that the layer writes a context only where a source gives, "
        "without reserve and in a value of the field, the date of the find context or of the piece by its find "
        "place. Not written: the fourteen rows that the "
        "table marks as doubted (Khania's eleven by the statement's 'presumed', and KN 2, KN 28a and KN 28b by a "
        "question mark); KN 49, whose period MM IIA is no value of the field; and KH 94 and KH 99, which their first "
        "editions have 'out of context' in a later deposit, whose period is no value of the field either (the "
        "site's own field holds the period of such a deposit at KH 100 and at KH Wc 2123). Whose reserve counts: a "
        "doubt in Younger's own words holds a row back, and so does an edition's 'out of context'; a first "
        "edition's hedge on a context that Younger gives plainly does not (KH 95, KH 96, KH 97: the flags give the "
        "edition's words). Not taken: to write the fifteen besides KH 94 and KH 99 as the decision's number has "
        "them; put back to the user, with the question of the two. Written, with an open variant: the six records "
        "of the tablets ARKH 1, ARKH 3 and ARKH 4, for which Younger has LM IB, the statement of their editors that "
        "GORILA III reports 'MR I A-B', and the book on Archanes an LM IA level; the variant stands on the ten "
        "records of the seven tablets, the four whose field the site filled with LMIB among them, and has the "
        "layer's status for an edition against Younger (of R641's four variants on a period three have "
        "OPEN_EDITION_ADJUDICATION and one, KN Zf 13's, OPEN_OBJECT_CLASS_DISPUTE)",
    "question 2, the sites (R746-02, R746-03)": "decided: 'Arkhanes' for the twelve records named ARKH and 'Argos' for "
        "ARG Zg 1, two new values of the field; AR Zf 1 and AR Zf 2 keep 'Arkhalkhori', AN Zb 1 keeps 'Anemospilia' "
        "(the place that its own name stands for: R743's ground), and the four records named CR keep 'Crete'. The "
        "spelling 'Arkhanes' is the lead's: GORILA III's 'Arkhanès' without its accent, which is Younger's heading; "
        "the book writes Archanes",
    "question 3, the token '≈' (R746-04)": "decided: PH Wc 46 alone is corrected. The lead's, on the page: the "
        "record's second sign is the fraction E in GORILA V's index, and in Younger's row an E set apart from *328 in "
        "the column where a roundel's fraction stands; the record has the syllabogram E joined to *328. So the "
        "correction is the two tokens *328 and the fraction, and the '≈' and the TI, which no source held has, go. "
        "Not taken: an open variant for the TI (it is the site's alone; the change log holds it). TRY Zb 1, ARG Zg 1 "
        "and CR Zg 3 keep their '≈', and TEL Zb 1's counts nothing twice",
    "question 7, PH 12 a and PH 13 a (R746-05 to R746-08)": "decided: the two sides are collated and the layer's rule "
        "applied. The lead's, on the page: GORILA V reduces twelve documents of Phaistos to their signs and asserts no "
        "sign group and no direction of reading in them (V 138), and four records join by a hyphen signs that it "
        "enters singly and that Younger sets apart or divides otherwise: PH 13 a (two signs that GORILA I's copy "
        "and Younger both have apart, and a break mark before the one of the two that stands at no break), PH 13 c "
        "(two signs that both have apart), PH 12 a (three signs, of which GORILA I's tabular copy sets the third "
        "apart and Younger the first) and PH 9 b (a vase sign and the wine sign that Younger has apart; GORILA I's "
        "tabular copy sets them side by side and does not say whether they are one entry). Each join goes, and the "
        "signs stand as tokens in the order that the record had. Two of the four are additions to what was "
        "decided, where the lead named PH 12 a and PH 13 a: PH 13 c is the lead's (the same document, the same "
        "fault), and PH 9 b is the independent reviewer's find, in its own reading of the twelve documents, which "
        "the lead read on the page and took. Open variants: Younger's division of the three signs at PH 12 a and "
        "the tabular copy's spacing there, his order of the signs at PH 12 a and PH 13 a, the copy's order at PH 13 "
        "c, and the tabular copy's two signs side by side at PH 9 b. Not taken: Younger's row as the text of PH 12 "
        "a and of PH 13 a (the lead's first draft had it; his division and his order are one witness's, GORILA V "
        "takes no side, and the independent reviewer's own reading, made before it saw the draft, had the three "
        "signs of PH 12 a apart); and to leave PH 12 a as it is because the witnesses divide it differently (its "
        "one group of three is in none of them)",
    "questions 5 and 6": "decided: no change. An edition's word divider against Younger stays an open variant (R731's "
        "rule), and the layer writes no context by the site's later-value convention; PK Zb 24 and IN Zb 1 keep "
        "R743's flags",
    "question 4": "decided: nothing is sent to the site's pull request until this round is done; the step then goes "
        "back to the user",
    "each can be struck": "every row of step G13 can be struck without touching the rest of the tables; a strike "
        "changes the layer's bytes, so it costs one more chain",
}

# ------------------------------------------------------------------------------- question 1: the dating table's rows
# (record, period, source, doubted, entry, find spot): the rows of R744's dating table that have a period where the
# layer's field context is empty, as the table has them (contexts_against_the_table() holds them to it)
CONTEXT_ROWS = (
    ("ARKH1a", "LMIB", "head", False, "ARKH 1", "Kapetanaki Street"),
    ("ARKH1b", "LMIB", "head", False, "ARKH 1", "Kapetanaki Street"),
    ("ARKH3a", "LMIB", "head", False, "ARKH 3", "Kapetanaki Street"),
    ("ARKH3b", "LMIB", "head", False, "ARKH 3", "Kapetanaki Street"),
    ("ARKH4a", "LMIB", "head", False, "ARKH 4", "Kapetanaki Street"),
    ("ARKH4b", "LMIB", "head", False, "ARKH 4", "Kapetanaki Street"),
    ("GO2r", "LMIB", "head", False, "GO 2", "Gournia palace, room 16"),
    ("GO2v", "LMIB", "head", False, "GO 2", "Gournia palace, room 16"),
    ("KH1", "LMIB", "section statement", True, "KH 1", ""),
    ("KH101", "LMIB", "section statement", True, "KH 101", ""),
    ("KH2", "LMIB", "section statement", True, "KH 2", ""),
    ("KH3", "LMIB", "section statement", True, "KH 3", ""),
    ("KH4", "LMIB", "section statement", True, "KH 4", ""),
    ("KH79", "LMIB", "section statement", True, "KH 79+89", ""),
    ("KH79+89", "LMIB", "section statement", True, "KH 79+89", ""),
    ("KH7a", "LMIB", "head", False, "KH 7", ""),
    ("KH7b", "LMIB", "head", False, "KH 7", ""),
    ("KH88", "LMIB", "section statement", True, "KH 88", ""),
    ("KH90", "LMIB", "section statement", True, "KH 90", ""),
    ("KH92", "LMIB", "section statement", True, "KH 92", ""),
    ("KH93", "LMIB", "section statement", True, "KH 93", ""),
    ("KH94", "LMIIIC", "head", False, "KH 94", ""),
    ("KH95", "LMIB", "head", False, "KH 95", ""),
    ("KH96", "LMIB", "head", False, "KH 96", ""),
    ("KH97a", "LMIB", "head", False, "KH 97", ""),
    ("KH97b", "LMIB", "head", False, "KH 97", ""),
    ("KH99", "LMII", "head", False, "KH 99", ""),
    ("KN1a", "MMIIIB", "head", False, "KN 1", "Temple Repository"),
    ("KN1b", "MMIIIB", "head", False, "KN 1", "Temple Repository"),
    ("KN2", "MMIIIB", "head", True, "KN 2", "Corridor by SE Insula"),
    ("KN28a", "MMIIIB", "head", True, "KN 28", "Corridor by SE Insula"),
    ("KN28b", "MMIIIB", "head", True, "KN 28", "Corridor by SE Insula"),
    ("KN49", "MMIIA", "head", False, "KN 49 tablet?", "South-West House"),
    ("MA10a", "MMIII", "head", False, "MA 10", ""),
    ("MA10b", "MMIII", "head", False, "MA 10", ""),
    ("MA10c", "MMIII", "head", False, "MA 10", ""),
    ("MA10d", "MMIII", "head", False, "MA 10", ""),
    ("MA1a", "MMIII", "head", False, "MA 1", "Palace room III 8"),
    ("MA1b", "MMIII", "head", False, "MA 1", "Palace room III 8"),
    ("MA1c", "MMIII", "head", False, "MA 1", "Palace room III 8"),
    ("MA2a", "MMIII", "head", False, "MA 2", "Palace room III 8"),
    ("MA2b", "MMIII", "head", False, "MA 2", "Palace room III 8"),
    ("MA2c", "MMIII", "head", False, "MA 2", "Palace room III 8"),
    ("MA4a", "MMIII", "head", False, "MA 4", "Palace room III 8"),
    ("MA4b", "MMIII", "head", False, "MA 4", "Palace room III 8"),
    ("MA6a", "MMIII", "head", False, "MA 6", "Palace room III 8"),
    ("MA6b", "MMIII", "head", False, "MA 6", "Palace room III 8"),
    ("MA6c", "MMIII", "head", False, "MA 6", "Palace room III 8"),
    ("MA6d", "MMIII", "head", False, "MA 6", "Palace room III 8"),
    ("PH12a", "MMII", "head", False, "PH 12", "Vano 25"),
    ("PH12b", "MMII", "head", False, "PH 12", "Vano 25"),
    ("PH12c", "MMII", "head", False, "PH 12", "Vano 25"),
    ("PH13a", "MMII", "head", False, "PH 13", "Vano 25"),
    ("PH13b", "MMII", "head", False, "PH 13", "Vano 25"),
    ("PH13c", "MMII", "head", False, "PH 13", "Vano 25"),
    ("PH14a", "MMII", "head", False, "PH 14", "Vano 25"),
    ("PH14b", "MMII", "head", False, "PH 14", "Vano 25"),
    ("PH15a", "MMII", "head", False, "PH 15", "Vano 25"),
    ("PH15b", "MMII", "head", False, "PH 15", "Vano 25"),
    ("PH16a", "MMII", "head", False, "PH 16", "Vano 25"),
    ("PH16b", "MMII", "head", False, "PH 16", "Vano 25"),
    ("PH17a", "MMII", "head", False, "PH 17", "Vano 25"),
    ("PH17b", "MMII", "head", False, "PH 17", "Vano 25"),
    ("PH18a", "MMII", "head", False, "PH 18", "Vano 25"),
    ("PH18b", "MMII", "head", False, "PH 18", "Vano 25"),
    ("PH22a", "MMII", "head", False, "PH 22", "Vano 25"),
    ("PH22b", "MMII", "head", False, "PH 22", "Vano 25"),
    ("PH28a", "MMII", "head", False, "PH 28", "Vano 25"),
    ("PH28b", "MMII", "head", False, "PH 28", "Vano 25"),
    ("PH3a", "MMIII", "head", False, "PH 3", "Vano XLIV.38"),
    ("PH3b", "MMIII", "head", False, "PH 3", "Vano XLIV.38"),
    ("PH7a", "MMII", "head", False, "PH 7", "Vano 25"),
    ("PH7b", "MMII", "head", False, "PH 7", "Vano 25"),
    ("PH8a", "MMII", "head", False, "PH 8", "Vano 25"),
    ("PH8b", "MMII", "head", False, "PH 8", "Vano 25"),
    ("PH9a", "MMII", "head", False, "PH 9", "Vano 25"),
    ("PH9b", "MMII", "head", False, "PH 9", "Vano 25"),
    ("THEtab.4", "LMIA", "head", False, "THE tablet 4", "Akrotiri D18"),
    ("THEtab.5", "LMIA", "head", False, "THE page? tablet 5", "Akrotiri D18"),
    ("THEtab.6", "LMIA", "head", False, "THE page? tablet 6", "Akrotiri D18"),
    ("ZA10a", "LMIB", "head", False, "ZA 10", "Palace XXVIII"),
    ("ZA10b", "LMIB", "head", False, "ZA 10", "Palace XXVIII"),
    ("ZA11a", "LMIB", "head", False, "ZA 11", "Palace XVI A[?]"),
    ("ZA11b", "LMIB", "head", False, "ZA 11", "Palace XVI A[?]"),
    ("ZA12a", "LMIB", "head", False, "ZA 12", "Palace XVI Gamma"),
    ("ZA12b", "LMIB", "head", False, "ZA 12", "Palace XVI Gamma"),
    ("ZA13", "LMIB", "section statement", False, "ZA 13", ""),
    ("ZA15a", "LMIB", "head", False, "ZA 15", "Palace XVI B"),
    ("ZA15b", "LMIB", "head", False, "ZA 15", "Palace XVI B"),
    ("ZA17", "LMIB", "section statement", False, "ZA 17", ""),
    ("ZA18a", "LMIB", "section statement", False, "ZA 18", ""),
    ("ZA18b", "LMIB", "section statement", False, "ZA 18", ""),
    ("ZA19", "LMIB", "section statement", False, "ZA 19", ""),
    ("ZA1a", "LMIB", "head", False, "ZA 1", "House A"),
    ("ZA1b", "LMIB", "head", False, "ZA 1", "House A"),
    ("ZA21a", "LMIB", "section statement", False, "ZA 21", ""),
    ("ZA21b", "LMIB", "section statement", False, "ZA 21", ""),
    ("ZA22", "LMIB", "section statement", False, "ZA 22", ""),
    ("ZA23", "LMIB", "section statement", False, "ZA 23", ""),
    ("ZA24a", "LMIB", "section statement", False, "ZA 24", ""),
    ("ZA24b", "LMIB", "section statement", False, "ZA 24", ""),
    ("ZA25", "LMIB", "section statement", False, "ZA 25", ""),
    ("ZA26a", "LMIB", "section statement", False, "ZA 26", ""),
    ("ZA26b", "LMIB", "section statement", False, "ZA 26", ""),
    ("ZA27", "LMIB", "section statement", False, "ZA 27", ""),
    ("ZA28", "LMIB", "section statement", False, "ZA 28", ""),
    ("ZA29", "LMIB", "section statement", False, "ZA 29", ""),
    ("ZA30", "LMIB", "section statement", False, "ZA 30", ""),
    ("ZA31", "LMIB", "section statement", False, "ZA 31", ""),
    ("ZA32", "LMIB", "section statement", False, "ZA 32", ""),
    ("ZA33", "LMIB", "section statement", False, "ZA 33", ""),
    ("ZA4a", "LMIB", "head", False, "ZA 4", "Palace XVI A[?]"),
    ("ZA4b", "LMIB", "head", False, "ZA 4", "Palace XVI A[?]"),
    ("ZA5a", "LMIB", "head", False, "ZA 5", "Palace XVI A[?]"),
    ("ZA5b", "LMIB", "head", False, "ZA 5", "Palace XVI A[?]"),
    ("ZA6a", "LMIB", "head", False, "ZA 6", "Palace XVI B"),
    ("ZA6b", "LMIB", "head", False, "ZA 6", "Palace XVI B"),
    ("ZA7a", "LMIB", "head", False, "ZA 7", "Palace XXVIII"),
    ("ZA7b", "LMIB", "head", False, "ZA 7", "Palace XXVIII"),
)
# the rows that are not written, by ground (CONTEXT_HELD), and the ten records of the Arkhanes tablets
OUT_OF_CONTEXT = ("KH94", "KH99")
ARKH_WRITTEN = ("ARKH1a", "ARKH1b", "ARKH3a", "ARKH3b", "ARKH4a", "ARKH4b")
ARKH_FILLED_BY_THE_SITE = ("ARKH2", "ARKH5", "ARKH6", "ARKH7")
KHANIA_STATEMENT = "The documents here all come from presumed LM IB contexts."
KHANIA_NOTE = "KH 1-4, 79/89, 88, 90 from Plateia Ayia Aikaterini"     # a line of the note under the statement
KHANIA_NOTED = ("KH1", "KH2", "KH3", "KH4", "KH79", "KH79+89", "KH88", "KH90")    # the rows that the line names
ZAKROS_STATEMENT = "LM IB context."
STATEMENT_OF = {"Khania": KHANIA_STATEMENT, "Zakros": ZAKROS_STATEMENT}
# the values of the field context on R743's layer (main() holds the tuple to the layer): a period that is none of
# them is not written (R743's rule: 'without reserve and in a value of the field')
CONTEXT_FIELD_VALUES = ("Geometric", "LBI", "LMI", "LMIA", "LMIB", "LMIIIA", "MMIA", "MMII", "MMIII", "MMIIIA",
                        "MMIIIB")
# the words of the head of each entry of Younger's page from which the dating table reads a period for a record
# whose field is empty: the bracket that holds the period, in the last state of the page (heads_against_the_table()
# holds each to the table's own quote; heads_against_the_page() to the page, where it is at hand)
HEAD_WORDS = {
    "ARKH 1": "(Kapetanaki Street, LM IB context)",
    "ARKH 3": "(Kapetanaki Street, LM IB context)",
    "ARKH 4": "(Kapetanaki Street, LM IB context)",
    "GO 2": "(Gournia palace, room 16, LM IB context)",
    "KH 7": "(LM IB context)",
    "KH 94": "[LM IIIC disturbed: mostly IIIB]",
    "KH 95": "[LM IB]",
    "KH 96": "[LM IB]",
    "KH 97": "[LM IB destruction level; Del Freo & Zurbach 2011, p. 87]",
    "KH 99": "[LM II deposit]",
    "KN 1": "(Temple Repository, MM III B context)",
    "KN 2": "(Corridor by SE Insula, MM IIIB? PM I 574 fig. 418)",
    "KN 28": "(Corridor by SE Insula, MM III B? PM I 574 fig. 418)",
    "KN 49 tablet?": "(South-West House, MM IIA; the inscription could just as well be Hieroglyphic)",
    "MA 10": "(MM III context; L pres. 8.4, W 2.7, Th 2.7 cm, much bigger than a Hiero bar)",
    "MA 1": "(Palace room III 8, MM III context)",
    "MA 2": "(Palace room III 8, MM III context)",
    "MA 4": "(Palace room III 8, MM III context)",
    "MA 6": "(Palace room III 8, MM III context)",
    "PH 12": "(GORILA I: 300-301; Vano 25, MM II context)",
    "PH 13": "(GORILA I: 302-303; Vano 25, MM II context)",
    "PH 14": "(GORILA I: 304-305; Vano 25, MM II context)",
    "PH 15": "(GORILA I: 304-305; Vano 25, MM II context)",
    "PH 16": "(GORILA I: 306-307; Vano 25, MM II context)",
    "PH 17": "(GORILA I: 306-307; Vano 25, MM II context)",
    "PH 18": "(GORILA I: 308-309; Vano 25, MM II context)",
    "PH 22": "(GORILA I: 310-311; Vano 25, MM II context)",
    "PH 28": "(GORILA I: 314-315; Vano 25, MM II context)",
    "PH 3": "(GORILA I: 290-291; Vano XLIV.38, MM III context; Fiandra 1996: from the window sill)",
    "PH 7": "(GORILA I: 294-5; Vano 25, MM II context)",
    "PH 8": "(GORILA I: 296-7; Vano 25, MM II context)",
    "PH 9": "(GORILA I: 298; Vano 25, MM II context)",
    "THE tablet 4": "(Akrotiri D18, LM IA context; Museum of Prehistoric Thera 8368; page tablet preserved; "
                    "upsidedown in museum case)",
    "THE page? tablet 5": "(Akrotiri D18, LM IA context; Museum of Prehistoric Thera 8366; upsidedown in museum case)",
    "THE page? tablet 6": "(Akrotiri D18, LM IA context; Museum of Prehistoric Thera 8366; upsidedown in museum case)",
    "ZA 10": "(Palace XXVIII, LM IB context)",
    "ZA 11": "(Palace XVI A[?], LM IB context)",
    "ZA 12": "(Palace XVI Gamma, LM IB context)",
    "ZA 15": "(Palace XVI B, LM IB context)",
    "ZA 1": "(House A, LM IB context)",
    "ZA 4": "(Palace XVI A[?], LM IB context)",
    "ZA 5": "(Palace XVI A[?], LM IB context)",
    "ZA 6": "(Palace XVI B, LM IB context)",
    "ZA 7": "(Palace XXVIII, LM IB context)",
}


def _site_of_row(rid: str) -> str:
    return {"KH": "Khania", "ZA": "Zakros"}.get(rid[:2], "")


CONTEXT_HELD = {}
for _rid, _period, _source, _doubted, _entry, _spot in CONTEXT_ROWS:
    if _rid in OUT_OF_CONTEXT:
        CONTEXT_HELD[_rid] = "out_of_context"
    elif _doubted:
        CONTEXT_HELD[_rid] = "doubted_statement" if _source == "section statement" else "doubted_head"
    elif _period not in CONTEXT_FIELD_VALUES:
        CONTEXT_HELD[_rid] = "not_a_value_of_the_field"
CONTEXT_WRITTEN = {r[0]: r for r in CONTEXT_ROWS if r[0] not in CONTEXT_HELD}

# the correction classes that earlier steps logged for the records of step G13 (M aside; step H runs after it);
# a record that is not named here has none
AFTER_STEPS = {
    "KH90": ["A", "T"], "ZA4a": ["A", "T"], "KH7a": ["A", "T", "G4"], "ZA22": ["A", "T", "G4"],
    "ARKH4a": ["A", "T", "G4", "G6"], "ARKH1b": ["B", "T", "G4"], "ARKH3a": ["B", "T", "G4"],
    "ZA21b": ["B", "T", "G4"], "PH3a": ["C"], "MA4b": ["E", "T", "G4", "G6"], "ZA6a": ["F", "G6"], "KH1": ["G11"],
    "KH2": ["G2"], "KH94": ["G2"], "MA10b": ["G2"], "MA4a": ["G2"], "PH8a": ["G2"], "ZA11b": ["G2"],
    "ZA15a": ["G2"], "ZA5a": ["G2"], "MA1a": ["G3", "G6"], "KH97a": ["G4"], "KH99": ["G4"], "KN28a": ["G4"],
    "THEtab.4": ["G4"], "ZA10a": ["G4"], "ZA10b": ["G4"], "ZA26a": ["G4"], "ZA26b": ["G4"], "KH79": ["G4", "G5"],
    "PH28b": ["G4", "G6"], "MA6a": ["G5", "G8"], "GO2r": ["G6"], "MA6c": ["G8"],
}


_PDIA = "Andreadaki-Vlasaki and Hallager 2007 (Proceedings of the Danish Institute at Athens V; papers/KH97.pdf)"
_R743_RULE = ("the layer writes a context only where a source gives, without reserve and in a value of the field, the "
              "date of the find context or of the piece by its find place (the rule of R743's flags)")
_G3_ZAKROS_ALL = ("GORILA III, which edits the tablets ZA 4 to ZA 33, has them all from the palace ('Zakros : Palais, "
                  "aile Est (ZA 4-33)', XIV)")
_G3_ZAKROS_DATE = ("reports as the statement of their editors, Platon and Brice 1975, 'Zakros : MR I B' (XVI; XV: "
                   "'les affirmations des éditeurs')")
_G3_NOTE1 = ("its note 1, which hangs on the line 'Papapostolou 1976 : MR I', has at least one scribe who 'se retrouve "
             "Odos Katré et Plateia Aghias Aikatérinis : ou bien ce lettré a joui d'une existence remarquablement "
             "longue, ou bien une des deux datations est à réviser'")
_ARKH_THREE = ("Three sources held name three dates for the tablets ARKH 1 to ARKH 7, which GORILA III has from one "
               "year and one street (XIII: 'A. Lembesi, 1970 (ARKH 1-7)'; XVI, its table of Arkhanès: each '1970', "
               "'Odos Kapétanaki'): Younger's heads have '(Kapetanaki Street, LM IB context)'; GORILA III, XVI, "
               "reports as the statement of their editors, Lembesi, Olivier and Godart 1975, 'Arkhanès : MR I A-B'; "
               "and " + _BOOK + ", 333, has 'They came to light in 1970 during the course of a rescue excavation at "
               "Tzami, in the deposits of an LM IA level in the area of the Archive.'")
# what a source held adds to the head of an entry, by entry: the first editions of three tablets of Khania, and
# GORILA III
_HEAD_MORE = {
    "KH 7": " GORILA III has the tablet among the finds of Odos Katré (XIV; XVII) and reports as the statement of "
            "their editors 'Papapostolou 1976 : MR I' (XVI), the period without its phase; " + _G3_NOTE1 + " (the "
            "other date being 'Hallager 1975 : MR III A', of the edition of KH 1 to KH 4).",
    "KH 95": " " + _KH94_ED + ", 39, has it 'found in the undisturbed ruins of the LM I buildings of the Minoan "
             "Square outside Houses I and II', and 'In the actual excavated deposit, as in the case of the previous "
             "tablets, the accompanying pottery was mainly LM IB, along with a few earlier pieces. LM IB seems thus "
             "the most likely date for the tablet.'",
    "KH 96": " " + _KH94_ED + ", 40, is less firm than the head: 'the general context of this fragment is unknown. On "
             "the other hand, the excavated deposit appears to belong to a pure LM IB destruction level'; 'This "
             "context, if rightly interpreted, is interesting from three points of view', of which the second: 'the "
             "tablet is most likely to be dated to LM IB'. Its summary (41) has three of its four inscriptions "
             "'found in reasonably clear LM IB contexts'. The field takes the head's date: the edition's hedges are "
             "on a find spot 'more than 30 meters away from the nearest excavated area' and, as at KH 95, on the "
             "tablet's own date, and no source held names another period or has the piece out of its context.",
    "KH 97": " " + _PDIA + ", 8, has it from 'Room B, Level 4 (destruction level), above floor 29.', 'LM IB is "
             "terminus post quem.', and 'in an LM IB destruction context' (10), with a note on the tablet's own date: "
             "'The slightly worn fractures, however, may perhaps indicate that the fragment', 'might have been moved "
             "around in the soil for some time, perhaps indicating a date older than the LM IB destruction.' (n. 17).",
}
for _n in (4, 5, 6, 7, 10, 11, 12, 15):
    _HEAD_MORE[f"ZA {_n}"] = " " + _G3_ZAKROS_ALL + " and " + _G3_ZAKROS_DATE + "."
for _n in (1, 3, 4):
    _HEAD_MORE[f"ARKH {_n}"] = (" " + _ARKH_THREE + " The field takes Younger's date, which the site wrote on ARKH 2, "
                                "ARKH 5, ARKH 6 and ARKH 7; the two others are an open variant on the ten records of "
                                "the seven tablets (R746).")


def _where(rid: str, source: str, entry: str, spot: str) -> str:
    """What the page says for a row of the dating table, in the page's words."""
    if source == "head":
        return (f"the head of Younger's entry {entry}, {_LAST}, has '{HEAD_WORDS[entry]}', from which {_TABLE} "
                "reads the period (the record's row: source 'head')")
    site = _site_of_row(rid)
    return (f"the statement that stands over the section of {site} of Younger's page, {_LAST}, is "
            f"'{STATEMENT_OF[site]}', from which {_TABLE} reads the period (the record's row: source 'section "
            f"statement'); the head of the record's entry, {entry}, names no period")


def _context_ref(rid: str) -> str:
    _, period, source, _, entry, spot = CONTEXT_WRITTEN[rid]
    return ("R746-01: the field was empty; " + _where(rid, source, entry, spot) + ". It is one source's statement of "
            "a find context, and no date is established by it; " + _SIDE)


def _context_flag(rid: str) -> str:
    _, period, source, _, entry, spot = CONTEXT_WRITTEN[rid]
    if source == "head":
        more = _HEAD_MORE.get(entry, "")
    else:
        more = (" The head has 'provenience unknown'. " + _G3_ZAKROS_ALL + ", names a room there for thirteen of "
                "them and none for this tablet, and " + _G3_ZAKROS_DATE + ".")
    return (f"context_changed: the site's context is empty; since step G13 (R746-01) it is {period}: "
            + _where(rid, source, entry, spot) + "." + more + " Where the table and the site's field both name a "
            "period, 310 records, they agree. It is one source's statement of a find context, and no date is "
            "established by it. " + _STRIKE)


_KEPT = "context_kept_empty: the field context is empty and stays empty. "
_SITE_PRACTICE = ("The site's own field holds the period of such a deposit at KH 100 (LMIIIA) and at KH Wc 2123 "
                  "(Geometric): " + _PDIA + " has the first 'found out of context in an LM IIIA layer' (11) and the "
                  "second 'discovered out of context in a Geometric levelling deposit in 2003' (13); it numbers the "
                  "two tablets one lower than the layer does (its KH 98 and KH 99 are the layer's KH 99 and KH 100). "
                  "At KH 100 the edition's date stands beside the field's as an open variant (R641). ")
_WAITED = ("Decided on 2026-12-20: KH 94 and KH 99 wait until their entries are read. Read, the edition has the piece "
           "out of its context, and the deposit's period is no value of the field (" + _R743_RULE + "): the field "
           "stays empty. Whether it should hold the deposit's period, as the site's practice would have it, goes "
           "back to the user. ")
_KEPT_FLAGS = {
    "KH94": _KEPT + _TABLE + " gives the record the period LMIIIC, from the head of Younger's entry KH 94 " + _LAST
            + ": 'Hallager, Vlasakis & Markoulakis 1991: 36-37 [LM IIIC disturbed: mostly IIIB]'. The head names two "
            "periods, of which the table's reader takes the first: it reads a period by its 'LM', and by the table's "
            "own rule a head that names two periods gives none. " + _KH94_ED + ", 37, has under 'Context': 'KH 94 was "
            "found out of context in a disturbed LM IIIC deposit related to Space P', and 'The majority of the "
            "pottery in the entire deposit associated with the tablet fragment was LM IIIB, and included some LM "
            "IIIC. Furthermore, a few pieces ranging from MM to LM IIIA were noted.' The period dates the deposit, "
            "not the tablet's own context. " + _SITE_PRACTICE + _WAITED + _STRIKE_LEAD,
    "KH99": _KEPT + _TABLE + " gives the record the period LMII, from the head of Younger's entry KH 99 " + _LAST
            + ": 'Andreadi-Vlasaki & Hallager 2007: 10-11; Hallager 2008: 360 [LM II deposit]'. " + _KH99_ED + ", 10, "
            "has under 'Context': 'The fragment of a Linear A tablet was found slightly out of context in an LM II "
            "deposit (Trench 34, level 5, basket 3) in a reused street/path which was constructed in the LM IB ruins "
            "of the Square after the LM IB destruction', and 'the tablet had probably slid into this path together "
            "with other LM I sherds' (10-11). The period dates the deposit, not the tablet's own context. "
            + _SITE_PRACTICE + _WAITED + _STRIKE_LEAD,
}


def _kept_flag(rid: str) -> str:
    """The flag context_kept_empty of a row of the dating table that is not written."""
    _, period, source, _, entry, spot = next(r for r in CONTEXT_ROWS if r[0] == rid)
    ground = CONTEXT_HELD[rid]
    if ground == "out_of_context":
        return _KEPT_FLAGS[rid]
    if ground == "not_a_value_of_the_field":
        return (_KEPT + _TABLE + f" gives the record the period {period}, from the head of Younger's entry {entry} "
                f"{_LAST}: '{HEAD_WORDS[entry]}'. The field has MMII and no value for the phase MM IIA; {_R743_RULE}, "
                "and R743 left empty the contexts whose date is no value of the field (PK Zb 24, IN Zb 1, AN Zb 1: "
                "dates across two periods or of an era; here it is one phase of a period that the field has, a case "
                "that R743 did not meet). "
                "The head gives the period without the word 'context', where other heads have it; the question mark "
                "of the entry's name is on the class of the object, and the head's last words are on the script. "
                "Macdonald and Schoep 1992 and Schoep 2007a, which the entry cites in its two states, are not held "
                "(R736's flag on the record): the period rests on Younger alone. Whether the field should take a new "
                "value for it goes back to the user. " + _STRIKE_LEAD)
    if ground == "doubted_head":
        return (_KEPT + _TABLE + f" gives the record the period {period}, marked as doubted, from the head of "
                f"Younger's entry {entry} {_LAST}: '{HEAD_WORDS[entry]}'. The period has a question mark; "
                f"{_R743_RULE}. " + _STRIKE_LEAD)
    head = (_KEPT + _TABLE + f" gives the record the period {period}, marked as doubted, from the statement that "
            f"stands over the section of Khania of Younger's page {_LAST}: '{KHANIA_STATEMENT}' The head of the "
            f"record's entry, {entry}, names no period. The statement presumes; {_R743_RULE}. ")
    place = ("The note under the statement has '" + KHANIA_NOTE + "'. GORILA III has the same find place ('Plateia "
             "Aghias Aikatérinis (KH 1-4, 79, 2004-2005)', XIV)")
    if rid in ("KH1", "KH2", "KH3", "KH4"):
        more = (place + " and another date: KH 1 to KH 4 are edited by Hallager 1975 (XVII), and it reports as that "
                "editor's statement 'Hallager 1975 : MR III A' (XVI); " + _G3_NOTE1 + ". ")
    elif rid in ("KH79", "KH79+89"):
        more = (place + "; KH 79 is edited by Hallager and Pålsson 1975 (XIX), an edition for which it reports no "
                "statement of a date (XVI has 'Hallager 1975 : MR III A', of the edition of KH 1 to KH 4, and "
                "'Papapostolou 1976 : MR I'). ")
    elif rid in ("KH88", "KH90"):
        more = "The note under the statement has '" + KHANIA_NOTE + "'. "
    elif rid in ("KH92", "KH93"):
        more = ("The note under the statement, whose list of tablets ends at KH 91, does not name the tablet; the "
                "head has 'House II?'. A source held gives a context: Hallager, Vlasakis and Markoulakis 1991, the "
                "first edition of KH 95 (Kadmos 30; papers/KH94.pdf), 39, has KH 95 'found in the very southern part "
                "of the ditch in exactly the same general context as KH 92 and KH 93', where 'as in the case of the "
                "previous tablets, the accompanying pottery was mainly LM IB, along with a few earlier pieces'. The "
                "first edition of KH 92 and KH 93 themselves (Kadmos 25, 1986) is held as two plates only "
                "(papers/KH92.pdf). No value is written from a sentence on another tablet: a lead. ")
    else:
        more = ("The note under the statement, whose list of tablets ends at KH 91, does not name the tablet, and no "
                "source held gives its context. ")
    return head + more + _STRIKE_LEAD


def _arkh_period(rid: str) -> dict:
    """The open variant on the period of a record of the Arkhanes tablets."""
    how = ("the site filled the field of this record" if rid in ARKH_FILLED_BY_THE_SITE
           else "the field of this record was empty and has LMIB since step G13 (R746-01)")
    return {
        "locus": "period metadata",
        "baseline": "LM IB (Younger's heads of the entries ARKH 1 to ARKH 7: '(Kapetanaki Street, LM IB context)'; "
                    "the field's LMIB)",
        "alternative": "LM IA (the book on Archanes: 'in the deposits of an LM IA level in the area of the "
                       "Archive'); the statement of the tablets' editors, as GORILA III reports it, spans the two "
                       "('Arkhanès : MR I A-B')",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R746: " + _BOOK + ", 333 ('They came to light in 1970 during the course of a rescue excavation "
                  "at Tzami, in the deposits of an LM IA level in the area of the Archive.'), and GORILA III, XVI "
                  "('Arkhanès : MR I A-B', the statement of the tablets' editors, Lembesi, Olivier and Godart 1975, "
                  "whose publication is not held); against Younger and the field. GORILA III has the seven tablets "
                  "from one year and one street (XVI: each '1970', 'Odos Kapétanaki'); " + how + ". The status is "
                  "the layer's for an edition against Younger; of R641's four variants at the same locus three "
                  "have OPEN_EDITION_ADJUDICATION (KH 100, KH Wc 2117 and KH 102) and one OPEN_OBJECT_CLASS_DISPUTE "
                  "(KN Zf 13). " + _STRIKE_LEAD,
    }


# ------------------------------------------------------------------------------------- question 2: the sites
ARKH_TABLETS = ("ARKH1a", "ARKH1b", "ARKH2", "ARKH3a", "ARKH3b", "ARKH4a", "ARKH4b", "ARKH5", "ARKH6", "ARKH7")
ARKH_RECORDS = ARKH_TABLETS + ("ARKHZc8", "ARKHZf9")
_G3 = ("GORILA III, which edits the seven tablets ARKH 1 to ARKH 7 (2-19), heads their section '1. ARKHANÈS' and "
       "names the place in its introduction ('.1 Arkhanès', '[ARKH]', XII; 'Odos Kapétanaki (ARKH 1-7)', XIV)")
_YOUNGER_HEADINGS = ("Younger's page has the headings ARKALOKHORI, for the two axes AR Zf 1 and AR Zf 2, and "
                     "ARKHANES, for the records named ARKH, in both of its states")
_SITE_REF = {
    "tablet": "R746-02: " + _G3 + "; " + _YOUNGER_HEADINGS + "; " + _BOOK + ", 333: 'The discovery of Linear A "
              "tablets at Archanes'; the site's 'Arkhalkhori' is its value for the two axes AR Zf 1 and AR "
              "Zf 2, which GORILA IV has under '1. ARKALOKHORI' (142-143); " + _SIDE,
    "ARKHZc8": "R746-02: " + _YOUNGER_HEADINGS + ", and his entry ARKH Zc 8 has a 'painted larnax rim from \"the "
               "upper burial level of Tholos Tomb E,\"' after Sakellarakis 1975 and Sakellarakis & Sakellarakis 1997 "
               "(I: 332, fig. 295); " + _DFZ + ", 86, cite 'Archanès, vol. I' for the document; the record's name "
               "has ARKH, GORILA's siglum of Arkhanès (III, XII); " + _SIDE,
    "ARKHZf9": "R746-02: " + _YOUNGER_HEADINGS + ", and his entry ARKH Zf 9 has a 'Silver hairpin from the pillar "
               "room of Tholos B' (Sakellarakis & Sakellarakis 1997, I: 169-179, 332-333, fig. 296); " + _BOOK
               + ", 333, has the pin 'in the pillar room of Tholos Tomb B (fig. 296)', 'The pin from Archanes'; "
               + _DFZ + ", 86, cite 'Archanès, vol. I' for the document; the record's name has ARKH, GORILA's "
               "siglum of Arkhanès (III, XII); " + _SIDE,
    "ARGZg1": "R746-03: Younger's page files the entry ARG Zg 1 under the heading ARGOS, before the heading "
              "ARKALOKHORI, in both of its states, with 'Grave Stele fragment from Argos, Tumulus C, gr. II.' (after "
              "Protonotariou-Deilaki 1990, fig. 28, which is not held); " + _DFZ + ", 86, list 'ARG fr. pierre' "
              "among the doubtful documents; no source held puts the piece at Arkalokhori; " + _SIDE,
}


def _site_flag(rid: str) -> str:
    if rid == "ARGZg1":
        return ("site_changed: the site's value of the field site is 'Arkhalkhori'; since step G13 (R746-03) it is "
                "'Argos', a new value of the field. Younger's page files the entry ARG Zg 1 under the heading ARGOS, "
                "before the heading ARKALOKHORI, in both of its states, and describes the piece as a 'Grave Stele "
                "fragment from Argos, Tumulus C, gr. II.', after Protonotariou-Deilaki 1990, fig. 28, which is not "
                "held. No source held puts the piece at Arkalokhori: the site's value is that of the two axes AR Zf "
                "1 and AR Zf 2, under whose heading the entry does not stand. The record's name has ARG. " + _DFZ
                + " list 'ARG fr. pierre' among the doubtful documents (the record's flag attribution_disputed); the "
                "record's tokens and its '≈' are not changed. " + _STRIKE)
    head = ("site_changed: the site's value of the field site is 'Arkhalkhori'; since step G13 (R746-02) it is "
            "'Arkhanes', a new value of the field. ")
    tail = (" The site's 'Arkhalkhori' is its value for AR Zf 1 and AR Zf 2, the two axes that GORILA IV has under "
            "'1. ARKALOKHORI' (142-143), which keep it; no source held puts a record named ARKH there. The spelling "
            "is GORILA III's 'Arkhanès' "
            "without its accent, which is Younger's heading; the book writes Archanes. " + _STRIKE)
    if rid in ARKH_TABLETS:
        return (head + _G3 + ". " + _YOUNGER_HEADINGS + ", and the heads of his entries ARKH 1 to ARKH 7 have "
                "'Kapetanaki Street'. T" + _BOOK[1:] + ", 333, has 'The discovery of Linear A tablets at Archanes' and "
                "'a rescue excavation at Tzami'." + tail)
    if rid == "ARKHZc8":
        return (head + _YOUNGER_HEADINGS + ", and his entry ARKH Zc 8 has a 'painted larnax rim from \"the upper "
                "burial level of Tholos Tomb E,\"' after Sakellarakis 1975 and Sakellarakis & Sakellarakis 1997 (I: "
                "332, fig. 295). " + _DFZ + ", 86, cite 'Archanès, vol. I' for the document. The record's name has "
                "ARKH, GORILA's siglum of Arkhanès (III, XII)." + tail)
    return (head + _YOUNGER_HEADINGS + ", and his entry ARKH Zf 9 has a 'Silver hairpin from the pillar room of "
            "Tholos B'. T" + _BOOK[1:] + ", 333, has the pin 'in the pillar room of Tholos Tomb B (fig. 296)' and "
            "calls it 'The pin from Archanes'. " + _DFZ + ", 86, cite 'Archanès, vol. I' for the document. The "
            "record's name has ARKH, GORILA's siglum of Arkhanès (III, XII)." + tail)


def _meta(kind_field: str, old: str, new: str, ref: str) -> tuple:
    return (METADATA_KINDS[kind_field], kind_field, old, new, ref)


# ------------------------------------------------------------------------ questions 3 and 7: the five text records
_INDEX = ("GORILA V's 'Index des signes' reduces twelve documents of Phaistos, 'PH 8, 9, 10, 12, 13, 14, 15, 16, 17, "
          "22, 26 Wc 46', to their signs: 'suffisamment complexes à indexer pour que nous décidions de les réduire "
          "(sauf en ce qui concerne les « fractions » qu'ils portent) en leurs éléments les plus simples, c'est-à-dire "
          "les signes'; each is entered under the mention 'PHAISTOS' with the preposition 'in', 'qui veut reconstituer "
          "les éventuels « groupes de signes » sera donc obligé de se reporter à l'édition'; 'le signe, même s'il est "
          "entouré, dans le document, d'autres signes, ne fait pas nécessairement partie d'un « groupe de signes » au "
          "sens strict du terme', and 'nous ne privilégions, par la force des choses, aucun sens de lecture' (V 138)")
_PHWC46_REF = (
    "R746-04: GORILA II 96 (a photograph and a drawing, no transliteration: sign 328 and a sign of the shape of the "
    "fraction E); GORILA V's index, which has the roundel among the twelve documents of Phaistos that it reduces to "
    "their signs (138): '328', 'PHAISTOS', 'in PH Wc 46' (300), and under the fraction '704 E', 'PHAISTOS', 'in PH "
    "12b.1', 'in PH Wc 46' (317); its entry of the syllabogram 38 has under 'PHAISTOS' 'in PH 10' alone (203), and "
    "its entry of 37 no such row (200); Younger PH Wc 46, in both states of his page: '*328 E' in the column of the "
    "logograms, a space between the two, and nothing in the column of the statements (his tables of the roundels "
    "have no column for fractions, and a fraction stands after its logogram: PH Wc 41 'VINa 1 J'; HT Wc 3019 'a. "
    "TELA3 b. E', the E that GORILA V 317 enters under the fraction as 'Wc 3019 lat.'; he does not say in words "
    "which sign his E is); Hallager's edition of the roundels, which his entry cites ('Hallager 1996a, Roundel 2: "
    "190'), is not held; the syllabogram E joined to *328, the '≈' and the TI are the site's alone; " + _SIDE)
_PH13A_REF = (
    "R746-05: GORILA I 303 (the normalised copy alone, no tabular copy: from the left a break, the fraction sign "
    "twice, the sign 180, the sign 328, a break); GORILA V's index: '180', 'PHAISTOS', 'in PH 13a' (280); '328', "
    "'PHAISTOS', 'in PH 13a' (300); the fraction A 720 'E E', 'PHAISTOS', 'in PH 13a' (318); no sign group and no "
    "direction of reading are asserted (138); Younger PH 13, in both states of his page: row a, ']*328 *180' in the "
    "column of the logograms and ']E E' in that of the fractions, and in the entry's head 'GORILA V, Index des "
    "Signes, lists all signs separately, giving no hint as to how they might be connected.'; the two signs joined, "
    "and the break mark before the sign 180, are the site's alone; " + _SIDE)
_PH13C_REF = (
    "R746-06: GORILA I 303 (the normalised copy alone: from the left a break, the fraction sign twice, the sign 79, "
    "the sign 04, a break); GORILA V's index: '04', 'PHAISTOS', 'in PH 13c' (149); '79', 'PHAISTOS', 'in PH 13c' "
    "(262); the fraction A 720 'E E', 'PHAISTOS', 'in PH 13c' (318); Younger PH 13, in both states of his page: row "
    "c, ']TE' and 'ZU' in the column of the logograms, a wide space between them, and 'E E[' in that of the "
    "fractions; the two "
    "signs joined are the site's alone; the lead's addition to the round (" + _STRIKE_LEAD + ")")
_PH12A_REF = (
    "R746-07: GORILA I 301 (the normalised copy: from the left a sign of two hooks on a stroke, the sign 100/102, a "
    "loop, the sign 180, a dot, a break; the tabular copy: the first three side by side at one spacing, the "
    "third printed as a standard sign with a dot under it, then the sign 180 at the distance of a column, then "
    "'10[' with a dot under each figure); GORILA V's index: '100/102', 'PHAISTOS', 'in PH 12a' (272); '339', "
    "'PHAISTOS', 'in PH 12a' (302); '180', 'PHAISTOS', 'in PH 12a' (280); the fraction A 741 'L L', each L with a dot "
    "under it, 'PHAISTOS', 'in PH 12a' (322); no sign group and no direction of reading are asserted (138); Younger "
    "PH 12, in both states of his page: row a, '• *180-*339 VIR' in the column of the logograms, '10[' in that of "
    "the numbers and 'L L', both underlined, in that of the fractions; the three signs joined as one group are the "
    "site's alone; " + _SIDE)

TEXT = {}
for _rid in sorted(CONTEXT_WRITTEN):
    TEXT[_rid] = {"changes": ["R746-01"], "after_steps": list(AFTER_STEPS.get(_rid, [])), "rules": ["dating_table"],
                  "metadata": [_meta("context", "", CONTEXT_WRITTEN[_rid][1], _context_ref(_rid))]}
for _rid in ARKH_RECORDS:
    _site_row = _meta("site", "Arkhalkhori", "Arkhanes", _SITE_REF["tablet" if _rid in ARKH_TABLETS else _rid])
    if _rid in TEXT:                               # the six records of ARKH 1, ARKH 3 and ARKH 4: both fields change
        TEXT[_rid]["changes"].append("R746-02")
        TEXT[_rid]["rules"].append("the_place_of_the_records_name")
        TEXT[_rid]["metadata"].append(_site_row)
    else:
        TEXT[_rid] = {"changes": ["R746-02"], "after_steps": list(AFTER_STEPS.get(_rid, [])),
                      "rules": ["the_place_of_the_records_name"], "metadata": [_site_row]}
TEXT["ARGZg1"] = {"changes": ["R746-03"], "after_steps": [], "rules": ["the_place_of_the_records_name"],
                  "metadata": [_meta("site", "Arkhalkhori", "Argos", _SITE_REF["ARGZg1"])]}
TEXT["PHWc46"] = {
    "changes": ["R746-04"], "after_steps": [], "rules": ["gorila_and_younger"],
    "edits": [("sign_and_fraction_set_apart", LISTS, 0,
               [(S328 + SYL_E, "*328-E", "*328-E"), (ALT, ALT, ALT), (TI, "TI", "TI")],
               [(S328, "*328", "*328"), (FR_E, FR_E_LABEL, FR_E_LABEL)])],
    "strings": {"parsedInscription": [(S328 + SYL_E + " " + ALT + " " + TI, S328 + FR_E)],
                "transcription": [(S328 + SYL_E + " " + ALT + " " + TI, S328 + FR_E)]},
    "string_kind": "sign_and_fraction_set_apart",
    "ref": _PHWC46_REF,
    "evidence": "The roundel has two signs (GORILA II 96: the photograph and the drawing show the sign 328 and, to "
                "its right, a sign of two strokes at a right angle, the shape of the fraction E as GORILA I 303 "
                "draws it on PH 13; the page prints no transliteration). GORILA V's index enters the roundel under "
                "'328' and under the fraction '704 E', each time under the mention 'PHAISTOS' with 'in PH Wc 46' "
                "(300, 317); its entry of the syllabogram 38 has under 'PHAISTOS' 'in PH 10' alone, and its entry of "
                "37 has no such row. Younger, in both states of his page, has '*328 E' in the column of the "
                "logograms, a space between the two, and nothing in the column of the statements. His tables of the "
                "roundels have no column for fractions, and a fraction stands in that column after its logogram (PH "
                "Wc 41: 'VINa 1 J'; HT Wc 3019: 'a. TELA3 b. E', the E that GORILA V 317 enters under the fraction "
                "as 'Wc 3019 lat.'); E is his letter for the fraction on PH 12 ('E[') and PH 13 (']E E'), and a "
                "group of syllabograms on a roundel stands with hyphens in the column of the statements (PH Wc 39 "
                "'a: JA-DI', PH Wc 40 'a: TI-TI-MA'). He does not say in words which sign his E is; nothing of his "
                "speaks for a syllabogram joined to *328. GORILA and Younger agree in two signs set apart and in no "
                "third sign, and GORILA's index says that the second is the fraction E. The record had the "
                "syllabogram E (AB 38) joined to *328 as a word of two signs, then the token '≈' and the "
                "syllabogram TI: a syllabogram where GORILA V's index has the fraction, and an alternative that is "
                "in no source held. The record takes the two tokens *328 and ¹⁄₄, the site's label and gloss of the "
                "fraction sign E, in its three token lists and in both glyph strings. The TI is not kept as an open "
                "variant: no source held has it, and the change log holds what the site had. Hallager's edition of "
                "the roundels, which Younger's entry cites, is not held: a third sign read there would be an open "
                "variant, not text. One record less counts a sign twice with '≈' (NOTES)."}
TEXT["PH13a"] = {
    "changes": ["R746-01", "R746-05"], "after_steps": [],
    "rules": ["dating_table", "a_join_that_the_sources_do_not_carry"],
    "metadata": [_meta("context", "", "MMII", _context_ref("PH13a"))],
    "edits": [("signs_set_apart_break_mark_moved", LISTS, 0,
               [(LACUNA + HIDE + S328, HIDE_LABEL + "-*328", HIDE_LABEL + "-*328")],
               [(HIDE, HIDE_LABEL, HIDE_GLOSS), (S328 + LACUNA, "*328", "*328")])],
    "strings": {"parsedInscription": [(LACUNA + HIDE + S328, HIDE + S328 + LACUNA)]},
    "string_kind": "signs_set_apart_break_mark_moved",
    "ref": _PH13A_REF,
    "evidence": "The side has, from the left as GORILA I 303 copies it, a break, the fraction sign twice, the sign "
                "180, the sign 328 and a break. " + _INDEX + ": it enters 180 and 328 each with 'in PH 13a', and the "
                "two fraction signs as A 720 'E E'. Younger, in both states of his page, has ']*328 *180' in the "
                "column of the logograms, the two signs apart, and ']E E' in that of the fractions, and his head "
                "says of GORILA V's index that it 'lists all signs separately, giving no hint as to how they might "
                "be connected'. The record had the two signs as one group, HIDE+[?]-*328, with a break mark before "
                "the sign 180, and the fractions after the group. The join is in no source held: GORILA V asserts "
                "none, and the copy and Younger's row have the two signs apart. The break mark before the sign 180 "
                "is in no source either: both have the break beside the sign 328, the copy after it at the right "
                "edge, Younger before it in his order. The record takes two tokens in the order that it had, "
                "HIDE+[?] and *328, with the break mark after the sign 328, as the copy has it; the mark stands in "
                "the glyph token, and the label *328 has none (step H withholds the mark of a single sign written "
                "by number). The order is not changed: the copy gives the two signs from the left as the record "
                "has them, Younger gives them in the opposite order, and GORILA V privileges no direction; his "
                "order is an open variant (OPEN_VARIANTS). The fractions stay after the logograms, where the "
                "columns of Younger's table and the record have them (the copy has them at the left edge, after a "
                "break, and the record's token has that break mark). The two marks of damage that stand side by "
                "side in parsedInscription since the step are the two ends of the tablet, not one gap. The gloss "
                "of the sign 180 standing alone is the site's own 'hide?' (PH 10, PH 15b, MA 6b, MA 6d, MA Wc 7). "
                "parsedInscription follows the tokens; transcription, the site's string in the copy's order, is "
                "not changed."}
TEXT["PH13c"] = {
    "changes": ["R746-01", "R746-06"], "after_steps": [],
    "rules": ["dating_table", "a_join_that_the_sources_do_not_carry"],
    "metadata": [_meta("context", "", "MMII", _context_ref("PH13c"))],
    "edits": [("signs_set_apart", LISTS, 0,
               [(LACUNA + TE + ZU, "TE-ZU", "TE-ZU")],
               [(LACUNA + TE, "TE", "TE"), (ZU, "ZU", "ZU")])],
    "strings": {},
    "ref": _PH13C_REF,
    "evidence": "The side has, from the left as GORILA I 303 copies it, a break, the fraction sign twice, the sign "
                "79, the sign 04 and a break. GORILA V's index enters 04 and 79 each under 'PHAISTOS' with 'in PH "
                "13c' and the two fraction signs as A 720 'E E' (149, 262, 318), and asserts no sign group (138). "
                "Younger, in both states of his page, has ']TE' and 'ZU' in the column of the logograms, a wide "
                "space between them, and 'E E[' in that of the fractions. The record had the two signs as one "
                "word, TE-ZU: the join is in no source held. The record takes two tokens in the order that it had, "
                "which is Younger's: TE with the break mark of its glyph, and ZU. No glyph string changes (the "
                "strings carry no word division). The damaged word ]TE-ZU leaves the record's words. The copy has "
                "the two signs in the opposite order from the left: an open variant (OPEN_VARIANTS). The lead named "
                "to the user was of PH 12 a and PH 13 a; this side of PH 13 has the same fault, and its correction "
                "is the lead's addition."}
TEXT["PH12a"] = {
    "changes": ["R746-01", "R746-07"], "after_steps": [],
    "rules": ["dating_table", "a_join_that_the_sources_do_not_carry"],
    "metadata": [_meta("context", "", "MMII", _context_ref("PH12a"))],
    "edits": [("signs_set_apart", LISTS, 0,
               [(VIR + S339 + HIDE, VIR_LABEL + "-*339-" + HIDE_LABEL, VIR_LABEL + "-*339-" + HIDE_LABEL)],
               [(VIR, VIR_LABEL, VIR_LABEL), (S339, "*339", "*339"), (HIDE, HIDE_LABEL, HIDE_GLOSS)])],
    "strings": {},
    "ref": _PH12A_REF,
    "evidence": "The side has, from the left as GORILA I 301 copies it, a sign of two hooks on a stroke, the sign "
                "100/102, a loop, the sign 180, a dot and a break. Three witnesses divide the signs 100/102, 339 "
                "and 180 in three ways. GORILA I's tabular copy sets the first three signs of the line at one "
                "spacing (the sign of two hooks, the sign 100/102 and a standard sign with a dot under it: the sign "
                "that the tabular copy of PH 15 a prints, with the same dot, where its normalised copy has the "
                "loop), then the sign 180 at the distance of a column, then '10[' with a dot under each figure. "
                + _INDEX + ": it enters 100/102, 339 and 180 each with 'in PH 12a', and the first sign as the "
                "fraction A 741 'L L', each L with a dot under it (272, 302, 280, 322). Younger, in both states of "
                "his page, has '• *180-*339 VIR' in the column of the logograms, '10[' in that of the numbers and "
                "'L L', underlined, in that of the fractions: *180 and *339 joined, VIR apart, the signs in the "
                "opposite order to the copy. The record had the three as one group, VIR+[?]-*339-HIDE+[?], then 10, "
                "then the fractions. That group is in no source held: the tabular copy has the sign 180 outside "
                "it, Younger the sign 100/102, and GORILA V asserts no group; and each of the two joins that a "
                "witness has is in neither of the two others (the sign 339 with the sign 100/102: the tabular copy "
                "alone; with the sign 180: Younger alone). The record takes the three signs as three tokens, "
                "VIR+[?], *339 and HIDE+[?], in the order that it had, which is the copy's from the left: no join "
                "stands in the text that only one witness has. Younger's division of the three signs, his order "
                "and his bullet, and the tabular copy's spacing, are open variants (OPEN_VARIANTS; R731's open "
                "variant on the bullet stands, with a note: VARIANT_NOTES). The numeral 10 and the fractions are "
                "not changed (GORILA I's tabular copy dots the numeral, which Younger has plain; GORILA V's index "
                "dots both L, and Younger underlines them: the record's labels show no doubt). The gloss of the "
                "sign 180 standing alone is the site's own 'hide?', as at PH 13 a; VIR+[?] is glossed with its "
                "label, as in all thirty of its tokens, and *339 with its label, as at PH 15 a. No glyph string "
                "changes (the strings carry no word division). R458's reader takes a token by its head: the token "
                "HIDE+[?] counts as a hide sign, where the old group counted for VIR alone (the adoption's recount "
                "of R744). The three signs apart are the form that the independent reviewer's own reading "
                "proposed, before it saw the lead's draft, which had Younger's row."}

_PH9B_REF = (
    "R746-08: GORILA I 298 (the normalised copy: from the left a break, a vase sign drawn as an animal's head, the "
    "wine sign, a stroke and two fraction signs one above the other; the tabular copy: the vase sign and the wine "
    "sign side by side, then '1' and the fractions at the distance of a column; no ligature is drawn); GORILA V's "
    "index: '412VAS', the number with dots under it, 'PHAISTOS', 'in PH 9b' (314); '131a', 'PHAISTOS', 'in PH 9b' "
    "(277); no sign group is asserted (138); Younger PH 9, row b: ']*412VAS VINa' in the column of the logograms in "
    "his page of 2019, 412 underlined, and ']VAS VINa' in its last state, the two signs apart in both; the hyphen "
    "between the two signs is the site's (the tabular copy, which sets them side by side, does not say whether they "
    "are one entry); the independent reviewer's find, which the lead read on the page and took (" + _STRIKE_LEAD
    + ")")
TEXT["PH9b"] = {
    "changes": ["R746-01", "R746-08"], "after_steps": [],
    "rules": ["dating_table", "a_join_that_the_sources_do_not_carry"],
    "metadata": [_meta("context", "", "MMII", _context_ref("PH9b"))],
    "edits": [("signs_set_apart", LISTS, 0,
               [(LACUNA + VAS412 + VIN, VAS412_LABEL + "-" + VIN_LABEL, VAS412_LABEL + "-" + VIN_LABEL)],
               [(LACUNA + VAS412, VAS412_LABEL, VAS412_LABEL), (VIN, VIN_LABEL, VIN_GLOSS)])],
    "strings": {},
    "ref": _PH9B_REF,
    "evidence": "The side has, from the left as GORILA I 298 copies it, a break, a vase sign, the wine sign, the "
                "numeral 1 and two fraction signs. GORILA V's index enters the vase sign as '412VAS', with dots "
                "under the number, and the wine sign as '131a', each under 'PHAISTOS' with 'in PH 9b' (314, 277), "
                "and asserts no sign group (138). Younger has the two in the column of the logograms with a space "
                "between them, ']*412VAS VINa' in his page of 2019 and ']VAS VINa' in its last state (he withdrew "
                "the number: R740's flag on the record): two logograms, in the copy's order. The record had them as "
                "one token, *412-VS-VIN, the site's name of the vase sign joined to VIN by a hyphen. The hyphen is "
                "the site's, as at PH 13 and PH 12 a, where it joined what stands in one cell of Younger's table; "
                "here GORILA I's tabular copy, with the two signs side by side before the number, may have them as "
                "one entry and does not say so: an open variant (OPEN_VARIANTS). The record takes two tokens, "
                "*412-VS with the break mark of its glyph and VIN with the site's gloss of the lone wine sign, "
                "'wine'. No glyph string changes (the strings carry no word division). R458's reader gives the old "
                "token no commodity (it begins with a sign's number) and the token VIN the commodity VIN: the "
                "document gains a commodity token that the reader did not see (the adoption's recount of R744). "
                "Found by the independent reviewer in its own reading of the twelve documents, before it saw the "
                "lead's, whose own reading had passed over it; the lead read the pages and took it."}

TEXT_RECORDS = ("PH12a", "PH13a", "PH13c", "PH9b", "PHWc46")
# the kinds of change among the records whose text step G13 edits, in the order of the adoption's path
TEXT_KINDS = {"PHWc46": "PH Wc 46's text", "PH13a": "PH 13's text", "PH13c": "PH 13's text",
              "PH12a": "PH 12 a's text", "PH9b": "PH 9 b's text"}


def _rows(rid: str) -> list:
    """The change-log rows that TEXT[rid]'s token edits write, as [step, kind, locus, before, after] (apply_record's
    formula, which is R741's)."""
    spec, out = TEXT[rid], []
    for kind, fields, i, before, after in spec.get("edits", []):
        col = fields.index("transliteratedWords") if "transliteratedWords" in fields else 0
        locus = f"token {i}" if len(before) == 1 else f"tokens {i}-{i + len(before) - 1}"
        if fields != LISTS:
            locus = f"{', '.join(fields)} {locus}"
        out.append(["G13", kind, locus, show([t[col] for t in before]), show([t[col] for t in after])])
    return out


# what step H writes on the new layer against R743's, keyed by (record, token index): rows that go, come and change;
# and the withheld marks that go and come (R731's rule withholds the mark of a logogram)
H_GONE: list = []
H_ADDED: list = []
H_CHANGED = [("PH13c", 0, "TE-ZU", "]TE-ZU", "TE", "]TE")]
HELD_GONE: list = []
HELD_ADDED = [("PH13a", 1, "*328", "*328[")]

# ------------------------------------------------------------------------------------------- new open variants
_COPY = ("GORILA's copies give the signs from the left as they stand on the tablet, and its index privileges no "
         "direction of reading ('nous ne privilégions, par la force des choses, aucun sens de lecture', V 138)")
OPEN_VARIANTS = {
    "PH12a": [{
        "locus": "tokens 0-2 (the three signs: Younger's division and order)",
        "baseline": "VIR+[?], *339 and HIDE+[?], three tokens in the order of GORILA I 301's copy from the left, "
                    "and no sign group (GORILA V's index: each sign 'in PH 12a'; the record has them so since step "
                    "G13)",
        "alternative": "*180 and *339 joined, VIR apart, the three in the opposite order, and a bullet before them "
                       "(Younger, in both states of his page: '• *180-*339 VIR' in the column of the logograms)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R746: Younger (PH 12 a); against the record. GORILA V 138, 272, 280 and 302 enters the three "
                  "signs singly and asserts no group and no direction; GORILA I 301's tabular copy has the sign 180 "
                  "at the distance of a column from the two others. " + _COPY + ". " + _STRIKE,
    }, {
        "locus": "tokens 0-1 and 4 (the tabular copy's spacing)",
        "baseline": "VIR+[?] and *339, two tokens, and the fraction L twice after the number (GORILA V's index: the "
                    "signs singly, 'L L' as the fraction A 741)",
        "alternative": "from the left, the sign that the index reads as the fraction L twice, the sign 100/102 and "
                       "the sign that it numbers 339 at one spacing, then the sign 180 at the distance of a column, "
                       "then '10[' with a dot under each figure (GORILA I 301's tabular copy; its third sign is a "
                       "standard sign with a dot under it, which the tabular copy of PH 15 a prints, with the same "
                       "dot, where the normalised copy has the loop)",
        "status": "OPEN_EDITION",
        "source": "R746: GORILA I 301 (the tabular copy); against GORILA V 138, 272, 302 and 322 (no group asserted; "
                  "'L L' entered as a fraction), Younger (PH 12 a: VIR apart from *180-*339, and 'L L' in the column "
                  "of the fractions) and the record. " + _STRIKE,
    }],
    "PH13a": [{
        "locus": "tokens 0-1 (the two signs)",
        "baseline": "HIDE+[?], then *328 with the break after it (the mark stands in the glyph token; the label has "
                    "none): the two signs in the order of GORILA I 303's copy from the left, which the record had",
        "alternative": "*328 with the break before it, then *180 (Younger, in both states of his page: ']*328 *180' "
                       "in the column of the logograms): the opposite order",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R746: Younger (PH 13 a); against the record's token lists and its transcription, which have the "
                  "order of GORILA I 303's copy from the left (the normalised copy; the page has no tabular copy). "
                  "GORILA V 138, 280 and 300 enters 180 and 328 each 'in PH 13a' and takes no side. " + _COPY + ". "
                  + _STRIKE,
    }],
    "PH13c": [{
        "locus": "tokens 0-1 (the two signs)",
        "baseline": "]TE, then ZU (Younger's order, in both states of his page: ']TE' and 'ZU' in the column of the "
                    "logograms; the record's order before step G13 too)",
        "alternative": "from the left: the sign 79 (ZU), then the sign 04 (TE) with the break after it (GORILA I "
                       "303's normalised copy; the record's transcription has this order)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R746: GORILA I 303 (the normalised copy; the page has no tabular copy); against Younger (PH 13 c) "
                  "and the record's token lists. GORILA V 138, 149 and 262 enters 04 and 79 each 'in PH 13c' and "
                  "takes no side. " + _COPY + ". " + _STRIKE_LEAD,
    }],
    "PH9b": [{
        "locus": "tokens 0-1 (the vase sign and the wine sign)",
        "baseline": "*412-VS and VIN, two tokens (Younger's row, in both states of his page: the two signs with a "
                    "space between them in the column of the logograms; the record has them so since step G13)",
        "alternative": "the vase sign and the wine sign as one entry before the number, as the record had them "
                       "before step G13 (GORILA I 298's tabular copy sets the two side by side, with the number 1 at "
                       "the distance of a column; it draws no ligature and does not say whether they are one entry "
                       "or two logograms)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R746: GORILA I 298 (the tabular copy); against Younger (PH 9 b) and the record's token lists. "
                  "GORILA V 138, 277 and 314 enters '412VAS', doubtful, and '131a' each 'in PH 9b', and takes no "
                  "side. " + _STRIKE_LEAD,
    }],
}
for _rid in ARKH_TABLETS:
    OPEN_VARIANTS[_rid] = [_arkh_period(_rid)]

# ------------------------------------------------------- notes appended to inherited open variants, by locus
VARIANT_NOTES = {
    "PH12a": [("token 0 (the logogram group)",
               "R746: since step G13 the three signs of the group are three tokens, VIR+[?], *339 and HIDE+[?] "
               "(R746-07): the locus names the layer before R746, and the group is now the tokens 0 to 2. Younger's "
               "bullet stands before his *180-*339, the record's tokens 2 and 1 in his order; his division and his "
               "order are R746's open variant on the same tokens.")],
}

# ----------------------------------------------------------- an inherited flag whose text R746 replaces in place
# R743's flag site_changed on AN Zb 1 says of the twelve records named ARKH that they have the site's 'Arkhalkhori'
# and that it 'is not changed in this round', and ends: 'If the twelve are given a value of their own, whether this
# record takes it is to be decided with them.' The flag keeps its words and gains a sentence after that one.
_AN_OLD = _R743.FLAGS["ANZb1"][0]
_AN_CLAUSE = "If the twelve are given a value of their own, whether this record takes it is to be decided with them."
if (_AN_OLD.count(_AN_CLAUSE) != 1 or _AN_OLD.count("and is not changed in this round.") != 1
        or not _AN_OLD.startswith("site_changed: ")):
    raise AssertionError("R743's flag on AN Zb 1 is not the one that R746 builds on")
_AN_NEW = _AN_OLD.replace(_AN_CLAUSE, _AN_CLAUSE + " (R746: decided with them on 2026-12-20: since step G13 the twelve "
                          "have 'Arkhanes', R746-02, and this record keeps 'Anemospilia'; the words above that the "
                          "value of the twelve 'is not changed in this round' are of R743.)")
# R740's flag younger_later_text on PH 9 b names the record's token 0 as *412-VS-VIN and says that GORILA V 314 was
# not read: step G13 parts the token, and the page was read for R746. The flag keeps its words and gains a sentence.
_PH9B_OLD = _R740.FLAGS["PH9b"][0]
if (not _PH9B_OLD.startswith("younger_later_text: token 0, *412-VS-VIN.")
        or _PH9B_OLD.count("GORILA V 314 was not read") != 1):
    raise AssertionError("R740's flag on PH 9 b is not the one that R746 builds on")
_PH9B_NEW = (_PH9B_OLD + " R746: since step G13 the token is two, *412-VS and VIN (R746-08), and the sentences above "
             "describe the layer before R746; GORILA V 314, read for R746, has '412VAS', the number with dots under "
             "it, under 'PHAISTOS' with 'in PH 9b'.")
FLAGS_REPLACED = {"ANZb1": [(_AN_OLD, _AN_NEW)], "PH9b": [(_PH9B_OLD, _PH9B_NEW)]}

# ------------------------------------------------------------------------------------------- the flags
FLAGS = {}
for _rid in ARKH_RECORDS + ("ARGZg1",):
    FLAGS.setdefault(_rid, []).append(_site_flag(_rid))
for _rid in sorted(CONTEXT_WRITTEN):
    FLAGS.setdefault(_rid, []).append(_context_flag(_rid))
for _rid in sorted(CONTEXT_HELD):
    FLAGS.setdefault(_rid, []).append(_kept_flag(_rid))
FLAG_KINDS = ("site_changed", "context_changed", "context_kept_empty")

# ---------------------------------------------------------------------------------------- the counts the texts state
APPROX_PRE = ["ARGZg1", "CRZg3", "PHWc46", "TELZb1", "TRYZb1"]
APPROX_NEW = ["ARGZg1", "CRZg3", "TELZb1", "TRYZb1"]
NEW_FACTS = {
    "context_written": 102, "context_held": 17,
    "context_written_by_value": {"LMIA": 3, "LMIB": 53, "MMII": 26, "MMIII": 18, "MMIIIB": 2},
    "context_written_by_source": {"head": 81, "section statement": 21},
    "context_held_by_ground": {"doubted_head": 3, "doubted_statement": 11, "not_a_value_of_the_field": 1,
                               "out_of_context": 2},
    "arkhalkhori": ["ARZf1", "ARZf2"], "arkhanes": sorted(ARKH_RECORDS), "argos": ["ARGZg1"],
    "crete": ["CR(?)Zf1", "CRZf5", "CRZg3", "CRZg4"], "approx_own_token": APPROX_NEW,
    # R641's open variants at the locus 'period metadata', which the source of the Arkhanes variants names by status
    "r641_period_variants": {"OPEN_EDITION_ADJUDICATION": ["KH100", "KH102", "KHWc2117"],
                             "OPEN_OBJECT_CLASS_DISPUTE": ["KNZf13"]},
}
PRE_FACTS = {"arkhalkhori": sorted(ARKH_RECORDS + ("ARGZg1", "ARZf1", "ARZf2")), "arkhanes": [], "argos": [],
             "crete": NEW_FACTS["crete"], "approx_own_token": APPROX_PRE,
             "r641_period_variants": NEW_FACTS["r641_period_variants"]}

# the twelve documents of Phaistos that GORILA V's index reduces to their signs (V 138), with the layer's records
PHAISTOS_TWELVE = {
    "PH 8": ["PH8a", "PH8b"], "PH 9": ["PH9a", "PH9b"], "PH 10": ["PH10"], "PH 12": ["PH12a", "PH12b", "PH12c"],
    "PH 13": ["PH13a", "PH13b", "PH13c"], "PH 14": ["PH14a", "PH14b"], "PH 15": ["PH15a", "PH15b"],
    "PH 16": ["PH16a", "PH16b"], "PH 17": ["PH17a", "PH17b"], "PH 22": ["PH22a", "PH22b"], "PH 26": ["PH26"],
    "PH Wc 46": ["PHWc46"],
}

NOTES = {
    "the user's words of 2026-12-20 and the decisions on them (R746)": {
        "records": [],
        "note": "R743 and R744 closed with seven questions for the user. The user's own words of 2026-12-20: " + _WORDS
                + " The decisions were taken on the user's side the same day, each as the lead had recommended "
                "(DECISIONS): one layer round for four of the questions (the dating table's periods; the sites "
                "'Arkhalkhori' and 'Crete'; the other records with a token '≈'; the lead on PH 12 a and PH 13 a), no "
                "change for two (an edition's divider against Younger; a context by the site's later-value "
                "convention), and nothing sent to the site's pull request until the round is done. This note names "
                "every record that the round's tables change."},
    "step G13 (R746)": {
        "records": [],
        "note": "After step G12 and before step H (R746-01 to R746-08). Fields outside the text: the context of 102 "
                "records, from R744's dating table (R746-01); the site of the twelve records named ARKH, 'Arkhanes' "
                "(R746-02), and of ARG Zg 1, 'Argos' (R746-03). The text of five records of Phaistos: PH Wc 46 (the "
                "sign 328 and the fraction E, where the record had a word of two syllabograms, a '≈' and a TI; "
                "R746-04), and four records that joined by a hyphen signs that the sources do not carry as joined: "
                "PH 13 a (two signs, and the break mark set beside the sign 328; R746-05), PH 13 c (two signs; "
                "R746-06), PH 12 a (three signs; R746-07) and PH 9 b (the vase sign and the wine sign; R746-08); "
                "the four are among the 102. No glyph is added but the fraction sign of PH Wc 46, none is lost but "
                "the two syllabograms that it replaces, and no sign changes its place among the signs of its "
                "record."},
    "the dating table's rows (R746)": {
        "records": [],
        "note": "R744's dating table has a period for 119 records whose field context is empty (87 from the head of "
                "their entry in Younger's page, 32 from the statement that stands over the sections of Zakros and of "
                "Khania). 102 are written: 81 from a head, whose words each flag gives, and 21 from Zakros's "
                "statement, 'LM IB context.'. The heads of those 21 have 'provenience unknown'; GORILA III has the "
                "tablets ZA 4 to ZA 33 all from the palace, names a room for thirteen others, and reports the same "
                "date as the statement of their editors ('Zakros : MR I B', XVI). 17 are not written, each with a "
                "flag context_kept_empty. The rule is that of R743's flags: a context is written only where a "
                "source gives, without reserve and in a value of the field, the date of the find context or of the "
                "piece by its find place. Fourteen fail its condition 'without reserve': the rows that the table "
                "marks as doubted (Khania's eleven, by the statement's 'presumed'; KN 2, KN 28a and KN 28b, by a "
                "question mark in the head). KN 49 fails its condition 'in a value of the field': its head has 'MM "
                "IIA' (the head also lacks the word 'context', and the period rests on Younger alone). "
                "KH 94 and KH 99 are held on the round's own ground, that their first editions have them 'out of "
                "context'; the periods of their deposits, LM IIIC and LM II, are no values of the field either. Of "
                "Khania's eleven the note under the "
                "statement names eight (KH 1 to KH 4, KH 79, KH 79+89, KH 88 and KH 90: '" + KHANIA_NOTE + "'). "
                "For KH 1 to KH 4 GORILA III reports another date as the statement of their editor ('Hallager 1975 "
                ": MR III A', XVI and XVII); KH 79 has another edition (Hallager and Pålsson 1975, XIX), for which "
                "it reports none. KH 92 and KH 93 are not in the note and have a context in a source held, the "
                "first edition of KH 95 ('in exactly the same general context as KH 92 and KH 93'); KH 101 has "
                "none. The six records of ARKH 1, ARKH 3 and ARKH 4 are written with Younger's LM IB, which the "
                "site wrote on the four other records of the Arkhanes tablets; three sources held name three dates "
                "for those tablets, and the ten records carry an open variant on the period. Where a first edition "
                "held is less firm than the head, the flag gives its words (KH 95, KH 96, KH 97). The site's own "
                "field has a doubted period and a later deposit's as it has any other: MMIIIB at MA Wc 7, whose "
                "head has 'MM III[B?] context', LMIIIA at KH 100 and Geometric at KH Wc 2123, two finds that their "
                "edition has out of context. R743's flags on PE 1, PE 2, PK Zb 24, AN Zb 1 and IN Zb 1 give the "
                "rule with step G11's three rows as its instances; since step G13 the layer has 102 more by the "
                "same rule, 21 of them from a statement over a section. The decision had 117 written. The fourteen "
                "doubted rows and KN 49 are held back by the lead and put back to the user; so is the question "
                "whether KH 94 and KH 99 should hold the period of their deposit, as the site's practice at KH 100 "
                "would have it, in two values that the field does not have."},
    "the sites (R746)": {
        "records": [],
        "note": "'Arkhalkhori' stood on fifteen records: the two axes AR Zf 1 and AR Zf 2 (GORILA IV 142-143, under "
                "'1. ARKALOKHORI'), which keep it; the twelve records named ARKH, which take 'Arkhanes' (GORILA III: "
                "'1. ARKHANÈS'; Younger's heading ARKHANES); and ARG Zg 1, which takes 'Argos' (Younger's heading "
                "ARGOS). AN Zb 1 keeps 'Anemospilia' on R743's ground, the place that the record's own name stands "
                "for, though the book has Anemospilia among the excavations of Archanes. The four records named CR "
                "keep 'Crete': it is what their names say, and no source held names a find place (CR Zg 3's first "
                "edition has 'Unbek. Herkunft': R743). FO Zc 1, the record that R734 emptied as the duplicate of "
                "ARKH Zc 8, keeps its site 'Fourni': one object in two records with two values of the field, "
                "'Fourni' and 'Arkhalkhori' before the round, 'Fourni' and 'Arkhanes' since. R744's dating table, "
                "which is pinned, has 'Arkhalkhori' in its column site for the ten rows of the Arkhanes tablets, "
                "the layer's value when the table was made."},
    "the twelve documents of Phaistos that GORILA V reduces to their signs (R746)": {
        "records": [],
        "note": _INDEX + ". Its note 2: 'Tous issus du « vano 25 »'. So for these documents GORILA's own index "
                "asserts neither a sign group nor a direction of reading. Younger's rows give the signs of PH 10, "
                "PH 12 a, PH 13 a, PH 13 c and PH 14 in the opposite order to GORILA I's copies from the left (he "
                "has 'read retrograde' at PH 14 and 'read retrograd' at PH 17 a), and those of PH 9 and PH 15 in "
                "the copies' order. The records of the twelve were held against his rows in both states of his page "
                "and against GORILA I's copies (the lead's reading passed over PH 9 b, which the independent "
                "reviewer's own census found): PH 9 b, PH 12 a, PH 13 a and PH 13 c join by a hyphen signs that "
                "GORILA V enters singly and Younger sets apart or divides otherwise, and PH Wc 46 has a syllabogram "
                "for the fraction. They are corrected (step G13): the joins go, and the tokens keep the order that "
                "the records had, which is the copy's from the left at PH 12 a and PH 13 a and Younger's at PH 13 "
                "c. The three signs of PH 12 a apart are the form that the independent reviewer's own reading "
                "proposed; the lead's draft had taken Younger's row there and at PH 13 a. The glyph string "
                "transcription of PH 12 a, PH 13 a, PH 13 c and PH 14 has the copy's order from the left, and that "
                "of PH 10 Younger's; none is changed."},
    "the token '≈' (R746)": {
        "records": [],
        "note": "Five records of R743's layer hold a token '≈' of its own (R743's census). Step G13 corrects PH Wc "
                "46. R743 had the TI after its '≈' as another name of the first sign; read with GORILA V's index, "
                "the record's E stands where the index has the fraction E (by his habit Younger's E too), and the "
                "TI stands in no source held (Hallager's edition of the roundels, which Younger's entry cites, is "
                "not held). Four keep the token: TRY Zb 1, ARG Zg 1 and CR Zg 3, which count a sign twice and "
                "whose editions are not held or name no reading, and TEL Zb 1, where it stands between three "
                "separate signs."},
    "not changed (R746)": {
        "records": [],
        "note": "By the decisions of 2026-12-20: the open variants in which an edition has a word divider that "
                "Younger lacks (R743's census of the like places) stay open variants; PK Zb 24 and IN Zb 1 keep "
                "their empty context and R743's flags (no context by the site's later-value convention); AR Zf 1 "
                "and AR Zf 2 keep 'Arkhalkhori', AN Zb 1 'Anemospilia' and the four records named CR 'Crete'. By "
                "the lead: the 17 rows of the dating table that are not written; the order of the tokens of the "
                "five records of Phaistos whose tokens change, and their glyph strings transcription, but for PH "
                "Wc 46's; the numeral of PH 12 a, which GORILA I's tabular copy dots and Younger has plain, and the "
                "fraction signs of PH 12 and PH 13 (GORILA V's index dots both L of PH 12 a, and Younger underlines "
                "them): the record's labels show none of these doubts."},
    "leads, not acted on (R746)": {
        "records": [],
        "note": "(1) KH 94 and KH 99: the site's own field holds the period of a later deposit for a find out of "
                "its context (KH 100: LMIIIA, with the edition's date as an open variant; KH Wc 2123: Geometric); "
                "by that practice KH 94 would be LMIIIC and KH 99 LMII, two new values of the field. (2) KH 1 to KH "
                "4: GORILA III reports 'Hallager 1975 : MR III A' as the statement of their editor and doubts one "
                "of the two dates that it reports for Khania, where Younger's section has 'presumed LM IB "
                "contexts'. (3) KH 92 and KH 93: the first edition of KH 95 has them in a context whose pottery "
                "was mainly LM IB; their own first edition is held as plates only. (4) The dating table reads KH "
                "94's head as LMIIIC; the head names two periods, and the table's own rule would give none (the "
                "table is pinned by R744; R744's strata take the document in neither stratum either way). (5) The "
                "find spots of the dating table (96 records) against the layer's field findspot. (6) The glyph "
                "strings transcription of the twelve documents follow now GORILA's order, now Younger's, and the "
                "token lists of PH 13 have side a in the copy's order and side c in Younger's. (7) Younger's "
                "bullet before the group at PH 12 a, which GORILA reads as the numeral 10: R731's open variant. (8) "
                "For the site's pull request: the changes of this round are not in it. (9) In the whole of R743's "
                "layer 26 tokens in 25 records join a logogram's name, a vase sign or a complex sign to other "
                "signs by a hyphen (a work count; three of the tokens are this round's); the 23 others were not "
                "held against the sources. (10) The site's spelling 'Arkhalkhori': the title leaf of GORILA IV's "
                "section before p. 142 and Younger's heading have ARKALOKHORI. (11) ARM Zg 1: the field has MMII, "
                "where Younger's head has 'LM II/III A1-IIIA 1-2 context' and his entry, under the text, 'most "
                "likely a MM II stamp seal with random lines'. (12) The date of the Arkhanes tablets, an open "
                "variant on ten records since this round: the publication of their editors, whose statement GORILA "
                "III reports, is not held. (13) KN 49: 'MM IIA' is no value of the field; whether the field should "
                "take it is for the user. (14) MA 1 c has the support 'Tablet', where MA 1 a and MA 1 b have "
                "'3-sided bar'. The three are faces of one object: the head of Younger's entry has 'MA 1, "
                "three-sided bar (HM 1387)', and GORILA I 268-269 gives one piece, HM 1387, with the faces a, b and "
                "c and one set of measures, and no word for its kind (the independent reviewer's find, in its own "
                "reading; it opened the two pages of GORILA I for it, and the lead has seen them)."},
}
for _k, _recs in (("the user's words of 2026-12-20 and the decisions on them (R746)", None),
                  ("step G13 (R746)", sorted(TEXT)),
                  ("the dating table's rows (R746)",
                   sorted({r[0] for r in CONTEXT_ROWS} | set(ARKH_FILLED_BY_THE_SITE)
                          | {"KH100", "KHWc2123", "MAWc7", "PE1", "PE2", "PKZb24", "ANZb1", "INZb1"})),
                  ("the sites (R746)", sorted(ARKH_RECORDS + ("ARGZg1", "ARZf1", "ARZf2", "ANZb1", "CR(?)Zf1", "CRZf5",
                                                              "CRZg3", "CRZg4", "FOZc1"))),
                  ("the twelve documents of Phaistos that GORILA V reduces to their signs (R746)",
                   sorted(r for rs in PHAISTOS_TWELVE.values() for r in rs)),
                  ("the token '≈' (R746)", sorted(APPROX_PRE)),
                  ("not changed (R746)", sorted(set(CONTEXT_HELD) | {"INZb1", "PKZb24", "ARZf1", "ARZf2", "ANZb1",
                                                                     "CR(?)Zf1", "CRZf5", "CRZg3", "CRZg4"}
                                                | set(TEXT_RECORDS))),
                  ("leads, not acted on (R746)", sorted(set(ARKH_TABLETS) | {
                      "KH1", "KH2", "KH3", "KH4", "KH92", "KH93", "KH94", "KH99", "KH100", "KHWc2123", "KN49",
                      "PH12a", "PH13a", "PH13c", "ARZf1", "ARZf2", "ARMZg1", "MA1a", "MA1b", "MA1c"}))):
    if _recs is not None:
        NOTES[_k]["records"] = _recs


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
    return set(TEXT) | set(OPEN_VARIANTS) | set(VARIANT_NOTES) | set(FLAGS_REPLACED) | set(FLAGS)


NOTES["the user's words of 2026-12-20 and the decisions on them (R746)"]["records"] = sorted(_named())


def _noted(rid: str, variants: list) -> list:
    """A record's inherited open variants with VARIANT_NOTES appended to the note of the variant at each locus (each
    locus found exactly once, its note free of 'R746:')."""
    out = copy.deepcopy(variants)
    for locus, text in VARIANT_NOTES.get(rid, []):
        hits = [v for v in out if v.get("locus") == locus]
        if len(hits) != 1 or "R746:" in hits[0].get("note", ""):
            raise AssertionError(f"R746 {rid}: the open variant at {locus} to note is not there once, unnoted")
        note = hits[0].get("note", "").rstrip()
        hits[0]["note"] = (note + ("" if note.endswith(".") else ".") + " " if note else "") + text
    return out


def dating_rows() -> list:
    """The rows of R744's dating table that have a period where the field context is empty there, as tuples in
    CONTEXT_ROWS' form (the table's column layer_context is the field as R743's layer has it)."""
    with DATING.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    return [(r["record"], r["period"], r["source"], r["doubted"] == "1", r["entry"], r["find_spot"])
            for r in sorted(rows, key=lambda r: r["record"]) if r["period"] and not r["layer_context"]]


def contexts_against_the_table() -> dict:
    """CONTEXT_ROWS against R744's dating table: the pinned file, the same rows, and the table's doubted rows all
    among them (the site's field holds none)."""
    with DATING.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    doubted_filled = sorted(r["record"] for r in rows if r["doubted"] == "1" and r["layer_context"])
    both = [r for r in rows if r["period"] and r["layer_context"]]
    return {"pinned": text_sha(DATING) == DATING_TEXT_SHA256, "rows": list(CONTEXT_ROWS) == dating_rows(),
            "table_rows": len(rows), "with_a_period_and_an_empty_field": len(dating_rows()),
            "doubted_rows": sum(1 for r in rows if r["doubted"] == "1"),
            "doubted_rows_with_a_value_in_the_field": doubted_filled,
            "both_name_a_period": len(both), "of_them_equal": sum(1 for r in both if r["period"] == r["layer_context"])}


def _quote_in_head(quote: str, head: str) -> bool:
    """A quote of the dating table (the thirty characters of a head that end with the period) against the head's
    bracket: the bracket holds the quote whole, or begins with the quote from one of its opening brackets on."""
    return quote in head or any(head.startswith(quote[i:]) for i, c in enumerate(quote) if c in "([")


def heads_against_the_table() -> dict:
    """HEAD_WORDS against R744's dating table: one head for each entry from whose head the table reads a period for a
    record with an empty field, and each head holds the table's quote of it."""
    with DATING.open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh, delimiter="\t")
                if r["period"] and not r["layer_context"] and r["source"] == "head"]
    quotes = collections.defaultdict(set)
    for r in rows:
        quotes[r["entry"]].add(r["quote"])
    bad = sorted(e for e, qs in quotes.items()
                 if e not in HEAD_WORDS or not all(_quote_in_head(q, HEAD_WORDS[e]) for q in qs))
    return {"entries": len(quotes), "heads": len(HEAD_WORDS), "not_held": bad,
            "holds": set(quotes) == set(HEAD_WORDS) and not bad}


def heads_against_the_page(page: Path) -> dict:
    """HEAD_WORDS, the two statements and the line of the note under Khania's against the last state of Younger's page
    (a local input, never committed; no part of main() reads it): each text occurs in the page's text, the tags
    taken out and all white space set aside on both sides."""
    text = re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]*>", "", page.read_text(encoding="utf-8",
                                                                                 errors="replace"))))
    want = {**{f"the head of {e}": h for e, h in HEAD_WORDS.items()}, "the statement of Khania": KHANIA_STATEMENT,
            "the statement of Zakros": ZAKROS_STATEMENT, "the note under Khania's": KHANIA_NOTE}
    missing = sorted(k for k, v in want.items() if re.sub(r"\s+", "", v) not in text)
    return {"texts": len(want), "missing": missing, "holds": not missing}


TEXT_KEYS = {"changes", "after_steps", "edits", "strings", "string_kind", "rules", "ref", "evidence", "metadata"}


def _check_tables() -> None:
    at = contexts_against_the_table()
    if not (at["pinned"] and at["rows"]) or at["doubted_rows_with_a_value_in_the_field"]:
        raise AssertionError(f"CONTEXT_ROWS are not the rows of R744's pinned dating table: {at}")
    if at["both_name_a_period"] != at["of_them_equal"] or at["both_name_a_period"] != 310:
        raise AssertionError("where the table and the field both name a period, they agree (310 records)")
    if len(CONTEXT_ROWS) != 119 or len(CONTEXT_WRITTEN) != NEW_FACTS["context_written"] \
            or len(CONTEXT_HELD) != NEW_FACTS["context_held"]:
        raise AssertionError("the dating table's rows: 119, of which 102 written and 17 held")
    if dict(sorted(collections.Counter(r[1] for r in CONTEXT_WRITTEN.values()).items())) != \
            NEW_FACTS["context_written_by_value"] or \
            dict(sorted(collections.Counter(r[2] for r in CONTEXT_WRITTEN.values()).items())) != \
            NEW_FACTS["context_written_by_source"] or \
            dict(sorted(collections.Counter(CONTEXT_HELD.values()).items())) != NEW_FACTS["context_held_by_ground"]:
        raise AssertionError("the dating table's rows by value, source and ground are not the counts stated")
    if any(r[3] for r in CONTEXT_WRITTEN.values()) or set(CONTEXT_HELD) & set(CONTEXT_WRITTEN):
        raise AssertionError("no doubted row is written, and no row is both written and held")
    if {r[0] for r in CONTEXT_ROWS if r[2] == "section statement"} - {r for r in dict.fromkeys(
            x[0] for x in CONTEXT_ROWS) if _site_of_row(r)}:
        raise AssertionError("a row by a section's statement is of Khania or of Zakros")
    if (any(r[1] not in CONTEXT_FIELD_VALUES for r in CONTEXT_WRITTEN.values())
            or any(r[1] in CONTEXT_FIELD_VALUES for r in CONTEXT_ROWS
                   if CONTEXT_HELD.get(r[0]) in ("out_of_context", "not_a_value_of_the_field"))):
        raise AssertionError("a written period is a value of the field; KH 94's, KH 99's and KN 49's are none")
    if any(r[2] != "head" and _site_of_row(r[0]) != "Zakros" for r in CONTEXT_WRITTEN.values()):
        raise AssertionError("a row that is written by a section's statement is of Zakros")
    heads = heads_against_the_table()
    if not heads["holds"] or set(_HEAD_MORE) - set(HEAD_WORDS):
        raise AssertionError(f"HEAD_WORDS are not the heads that the dating table quotes: {heads}")
    if set(KHANIA_NOTED) != {r[0] for r in CONTEXT_ROWS if r[4] in ("KH 1", "KH 2", "KH 3", "KH 4", "KH 79+89",
                                                                     "KH 88", "KH 90")}:
        raise AssertionError("KHANIA_NOTED are the rows of the entries that the note under the statement names")
    if (set(ARKH_WRITTEN) | set(ARKH_FILLED_BY_THE_SITE) != set(ARKH_TABLETS)
            or not set(ARKH_WRITTEN) <= set(CONTEXT_WRITTEN)
            or any(len(OPEN_VARIANTS.get(r, [])) != 1 or OPEN_VARIANTS[r][0]["locus"] != "period metadata"
                   for r in ARKH_TABLETS)):
        raise AssertionError("the ten records of the Arkhanes tablets: six written, four filled by the site, each "
                             "with one open variant, on the period")
    used = set()
    for rid, spec in TEXT.items():
        if set(spec) - TEXT_KEYS or not spec.get("changes") or not spec.get("rules") \
                or not set(spec["rules"]) <= set(RULES) or len(spec["rules"]) != len(spec["changes"]):
            raise AssertionError(f"{rid}: a G13 entry has unknown keys, no change id, or not one known rule per change")
        meta, edits = spec.get("metadata", []), spec.get("edits", [])
        if not meta and not edits:
            raise AssertionError(f"{rid}: a G13 entry changes the text or a field outside it")
        for m in meta:
            if (len(m) != 5 or m[1] not in METADATA_FIELDS or m[0] != METADATA_KINDS[m[1]] or m[2] == m[3]
                    or not isinstance(m[2], str) or not m[3] or not m[4]):
                raise AssertionError(f"{rid}: a metadata row names its kind, field, old and new value and ref")
        if len({m[1] for m in meta}) != len(meta):
            raise AssertionError(f"{rid}: a field changes once")
        if edits and not (spec.get("ref") and spec.get("evidence") and "strings" in spec):
            raise AssertionError(f"{rid}: a text entry names its ref, its evidence and its glyph-string fragments")
        for kind, fields, i, before, after in edits:
            if not kind or fields != LISTS or not isinstance(i, int) or not before or not after:
                raise AssertionError(f"{rid}: an edit names its kind, the three token lists, its index and its tokens")
            if any(len(t) != len(fields) for t in before + after):
                raise AssertionError(f"{rid}: a token does not have one entry per field")
        if edits:
            if not set(spec["strings"]) <= set(STRINGS) or (spec["strings"] and not spec.get("string_kind")):
                raise AssertionError(f"{rid}: unknown glyph string, or no string_kind")
            if not all(isinstance(fr, tuple) and len(fr) == 2 and all(isinstance(x, str) for x in fr) and fr[0] != fr[1]
                       for reps in spec["strings"].values() for fr in reps):
                raise AssertionError(f"{rid}: a glyph-string fragment is not (old, new)")
        if not all(c in G13_CHANGES for c in spec["changes"]) or not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: an unknown change id or earlier step")
        used |= set(spec["changes"])
    if used != set(G13_CHANGES):
        raise AssertionError("every change id of step G13 is used by a record")
    if sorted(r for r, s in TEXT.items() if s.get("edits")) != sorted(TEXT_RECORDS) or set(TEXT_KINDS) != set(
            TEXT_RECORDS):
        raise AssertionError("the records whose text step G13 changes are TEXT_RECORDS, each of a kind")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R746:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: an open variant lacks a key, an 'R746:' source or a known status")
    for rid, notes in VARIANT_NOTES.items():
        if not all(text.startswith("R746: ") for _, text in notes):
            raise AssertionError(f"{rid}: a note on an inherited variant begins with 'R746: '")
    for rid, reps in FLAGS_REPLACED.items():
        for old, new in reps:
            if old == new or _kind(old) != _kind(new) or _kind(new) not in REPLACED_FLAG_KINDS:
                raise AssertionError(f"{rid}: a replaced flag changes its text and keeps its kind")
    want = collections.Counter((rid, FLAG_KIND_OF[m[1]]) for rid, s in TEXT.items() for m in s.get("metadata", []))
    want.update((rid, "context_kept_empty") for rid in CONTEXT_HELD)
    got = collections.Counter((rid, _kind(f)) for rid, fl in FLAGS.items() for f in fl)
    if want != got or not all(_kind(f) in FLAG_KINDS and f.startswith(_kind(f) + ": ")
                              and (f.endswith(_STRIKE) or f.endswith(_STRIKE_LEAD))
                              for fl in FLAGS.values() for f in fl):
        raise AssertionError("one flag per changed field and per row of the dating table that is not written, of its "
                             "kind, each ending with whose decision it is")
    for rid, fl in FLAGS.items():
        kinds = [_kind(f) for f in fl]
        if kinds != sorted(kinds, key=FLAG_KINDS.index):
            raise AssertionError(f"{rid}: the site's flag comes before the context's")
    gone, added, changed = {r[0] for r in H_GONE}, {r[0] for r in H_ADDED}, {r[0] for r in H_CHANGED}
    if not (gone | added | changed | {r[0] for r in HELD_GONE + HELD_ADDED}) <= set(TEXT_RECORDS):
        raise AssertionError("step H's rows and withheld marks move in records whose text step G13 changes")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or n["records"] != sorted(set(n["records"])):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each")
    if set(NOTES["step G13 (R746)"]["records"]) != set(TEXT):
        raise AssertionError("NOTES['step G13 (R746)'] names exactly step G13's records")
    if sorted(r for rs in PHAISTOS_TWELVE.values() for r in rs) != sorted(
            NOTES["the twelve documents of Phaistos that GORILA V reduces to their signs (R746)"]["records"]):
        raise AssertionError("the note on the twelve documents names their records")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    return _R741.in_step(rec)


def _simulate(rid: str, rec: dict):
    """One G13 record's checks, edits and fragments run on copies, in order: (lists, strings, failures)."""
    spec, bad = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    strings = {f: rec.get(f) or "" for f in STRINGS}
    for kind, field, old, new, _ in spec.get("metadata", []):
        if (rec.get(field) or "") != old:
            bad.append(f"{rid}.{field} is not {old!r} ({rec.get(field)!r})")
    if bad:
        return lists, strings, bad
    for kind, fields, i, before, after in spec.get("edits", []):
        for col, f in enumerate(fields):
            want, got = [t[col] for t in before], lists[f][i:i + len(before)]
            if got != want:
                bad.append(f"{rid}.{f}[{i}:{i + len(before)}] expected {want!r}, found {got!r}")
        if bad:
            break
        for col, f in enumerate(fields):
            lists[f][i:i + len(before)] = [t[col] for t in after]
    for f, reps in spec.get("strings", {}).items():
        for old, new in reps:
            if strings[f].count(old) != 1:
                bad.append(f"{rid}.{f}: the fragment {old!r} occurs {strings[f].count(old)} times")
                break
            strings[f] = strings[f].replace(old, new, 1)
    if not bad and not (len(lists["words"]) == len(lists["transliteratedWords"]) == len(lists["translatedWords"])):
        bad.append(f"{rid}: the three token lists end out of step")
    if not bad:
        for mark, name in ((DIVIDER, "dividers"), (NL, "line breaks")):
            at = [[k for k, t in enumerate(lists[f]) if t == mark] for f in LISTS]
            if not at[0] == at[1] == at[2]:
                bad.append(f"{rid}: {name} at different indices in the three token lists")
    return lists, strings, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one G13 record against the tokens, fragments and field values its rows expect."""
    return _simulate(rid, rec)[2]


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G13 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]: the
    token rows, then the glyph-string rows (a parsedInscription and transcription with the same fragment list share
    one row, as in R728-R743), then the rows of the fields outside the text, each with its own ref."""
    lists, strings, bad = _simulate(rid, rec)
    if bad:
        raise AssertionError("; ".join(bad))
    spec, log = TEXT[rid], []
    for (_, kind, locus, before, after) in _rows(rid):
        log.append((kind, locus, before, after, spec["ref"]))
    reps = spec.get("strings", {})
    groups = ([("parsedInscription, transcription", reps["parsedInscription"])]
              if reps and reps.get("parsedInscription") == reps.get("transcription")
              else [(f, reps[f]) for f in STRINGS if f in reps])
    for locus, rr in groups:
        for old, new in rr:
            log.append((spec["string_kind"], locus, old, new, spec["ref"]))
    for kind, field, old, new, ref in spec.get("metadata", []):
        log.append((kind, field, old, new, ref))
        rec[field] = new
    if spec.get("edits"):
        for f in LISTS:
            rec[f] = lists[f]
    for f in reps:
        rec[f] = strings[f]
    return log


# ---------------------------------------------------------------------------- R746's annotation pass

def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None, r738=None, r740=None,
             r741=None, r742=None, r743=None):
    """R746's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R743's tail, run on a copy of the corpus forked after step G12. In this order: (1) every inherited 'layer' entry
    (R729-R743) is re-checked against the new transliteratedWords and change log, and must hold; (2) every inherited
    resolution (R729-R743) is re-checked as its round made it; (3) the tokens and held marks that R731's to R741's
    notes point at, but for the checks that R737 superseded (which must fail as R737 recorded) and those that R741
    moved with the text; (4) FLAGS_REPLACED: each old text found exactly once, the new text put in its place; (5)
    VARIANT_NOTES, then R746's own variants and flags, after the inherited ones: a flag context_changed stands on a
    record whose context is the value written, a flag context_kept_empty on a record whose context is empty, and a
    flag site_changed on a record with the new site. Any failure raises. `decisions` (R654's) is not read. Returns
    (variants, resolved, flags)."""
    r743 = r743 or _R743
    r742 = r742 or r743._R742
    r741 = r741 or r742._R741
    r740 = r740 or r741._R740
    r738 = r738 or r740._R738
    r737 = r737 or r738._R737
    r729 = r729 or _load_mod("r729_for_r746", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r746", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r746", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r746", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r746", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r746", "analysis/r735_pr14_final_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries: each must hold
    layer_fail = [(rid, x["locus"], x["layer"]["reading"]) for rid in sorted(set(variants) | set(resolved))
                  for x in variants.get(rid, []) + resolved.get(rid, [])
                  if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows)]
    if layer_fail:
        raise AssertionError(f"R746: inherited 'layer' entries fail on the new layer: {layer_fail}")
    # 2. the inherited resolutions
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r743.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735,
                                           r737, r738, r740, r741)
            if bad:
                raise AssertionError(f"R746: an inherited resolution fails on the new layer: {bad}")
    # 3. the notes of R731 to R741 (R742 and R743 wrote none with a token check)
    superseded = {(e["record"], e["locus"], e["round"]): e for e in r737.NOTE_CHECKS_SUPERSEDED}
    moving = {(e["record"], e["locus"], e["round"]): e for e in r741.NOTE_CHECKS_MOVED}
    failed, moved_ok = set(), set()
    for rnd, mod in (("R731", r731), ("R732", r732), ("R734", r734), ("R735", r735), ("R737", r737),
                     ("R738", r738), ("R740", r740), ("R741", r741)):
        for u in mod.LAYER_UPDATES:
            tw = corpus[u["record"]].get("transliteratedWords") or []
            bad = [i for i, tok in u.get("check", {}).items() if i >= len(tw) or tw[i] != tok]
            if "held" in u and held.get((u["record"], u["held"]["token"])) != (u["held"]["label"], u["held"]["mark"]):
                bad.append("held")
            if not bad:
                continue
            key = (u["record"], u["match"]["locus"], rnd)
            if key in moving:
                tw_to = corpus[moving[key]["to"]].get("transliteratedWords") or []
                if "held" in u or any(i >= len(tw_to) or tw_to[i] != tok for i, tok in u["check"].items()):
                    raise AssertionError(f"R746: an inherited note ({rnd}) on {u['record']} does not point at its "
                                         f"tokens on {moving[key]['to']}, where the text moved")
                moved_ok.add(key)
                continue
            e = superseded.get(key)
            if (e is None or u.get("check") != e["check"] or set(bad) != set(e["check"])
                    or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                raise AssertionError(f"R746: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                     f"tokens ({bad})")
            failed.add(key)
    if failed != set(superseded) or moved_ok != set(moving):
        raise AssertionError("R746: a superseded or moved note check holds where it should fail")
    # 4. inherited flags whose text R746 replaces, in place
    for rid, reps in sorted(FLAGS_REPLACED.items()):
        for old, new in reps:
            n = flags.get(rid, []).count(old)
            if n != 1:
                raise AssertionError(f"R746 {rid}: the flag to replace occurs {n} times among the inherited flags")
            flags[rid][flags[rid].index(old)] = new
    # 5. notes on inherited open variants; R746's own variants and flags
    for rid in sorted(VARIANT_NOTES):
        variants[rid] = _noted(rid, variants.get(rid, []))
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R746: open variant on {rid}, which is not a record")
        variants[rid] = variants.get(rid, []) + copy.deepcopy(vs)
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R746: a flag on {rid}, which is not a record")
        ctx, site = corpus[rid].get("context") or "", corpus[rid].get("site") or ""
        for f in fl:
            k = _kind(f)
            if ((k == "context_changed" and ctx != CONTEXT_WRITTEN[rid][1])
                    or (k == "context_kept_empty" and ctx)
                    or (k == "site_changed" and site not in ("Arkhanes", "Argos"))):
                raise AssertionError(f"R746 {rid}: the flag {k} does not stand on the field as the layer has it")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def g13_edit(pre: dict, layer: dict, pre_undo: dict, undo: dict) -> dict:
    """Step G13's edit against R743's layer, field by field, step H's marks set aside on both layers: each of TEXT's
    records, with its edits and fragments run on R743's text, gives the new text in every field (the fields that stay
    are named); every other record's text is R743's; and outside the text the fields that differ are those that the
    rows name, with their values."""
    out = {}
    for rid, spec in sorted(TEXT.items()):
        a, b = _R741._without_h(rid, pre[rid], pre_undo), _R741._without_h(rid, layer[rid], undo)
        meta = {f: pre[rid].get(f) for f in METADATA_FIELDS}
        lists, strings, bad = _simulate(rid, {**a, **meta})
        want = {**lists, **strings}
        out[rid] = {"fields": {f: {"moves": a[f] != b[f], "as_recorded": b[f] == want[f]} for f in TEXT_FIELDS},
                    "fields_that_stay": [f for f in TEXT_FIELDS if a[f] == b[f]],
                    "lengths": [len(a["words"] or []), len(b["words"] or [])], "guards": bad}
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    other = {r: {k: [pre[r].get(k), layer[r].get(k)] for k in sorted(set(pre[r]) | set(layer[r]))
                 if k not in TEXT_FIELDS and k != "r710" and pre[r].get(k) != layer[r].get(k)} for r in layer}
    other = {r: d for r, d in other.items() if d}
    declared = {r: {m[1]: [m[2], m[3]] for m in s.get("metadata", [])} for r, s in TEXT.items() if s.get("metadata")}
    text_moves = sorted(r for r, e in out.items() if any(x["moves"] for x in e["fields"].values()))
    holds = (moved == sorted(TEXT) and other == declared
             and text_moves == sorted(r for r, s in TEXT.items() if s.get("edits"))
             and all(not e["guards"] and all(x["as_recorded"] for x in e["fields"].values()) for e in out.values()))
    return {"records_that_move": moved, "records_whose_text_moves": text_moves, "edits": out, "other_fields": other,
            "holds": holds}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict, edge_ref: str) -> dict:
    """Step H on R743's layer against R746's, row by row, keyed by (record, token index): the rows that go, come and
    change (H_GONE, H_ADDED, H_CHANGED), no record that loses step H's class, R732-04's edge marks and the rows that
    keep a [?] inside a word (R738's lists, unmoved), and the withheld marks that go and come (HELD_GONE,
    HELD_ADDED)."""
    old, new = _R741._h_by_index(pre_rows), _R741._h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    gone = [[*k, *old[k]] for k in sorted(set(old) - set(new))]
    added = [[*k, *new[k]] for k in sorted(set(new) - set(old))]
    changed = [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]]
    class_gone = sorted({k[0] for k in old} - {k[0] for k in new})
    held_gone = sorted([*k, *v] for k, v in pre_held.items() if held.get(k) != v)
    held_added = sorted([*k, *v] for k, v in held.items() if pre_held.get(k) != v)
    return {"r743_rows": len(old), "r746_rows": len(new), "gone": gone, "added": added, "changed": changed,
            "as_recorded": (gone == [list(x) for x in H_GONE] and added == [list(x) for x in H_ADDED]
                            and changed == [list(x) for x in H_CHANGED]
                            and len(new) == len(old) - len(H_GONE) + len(H_ADDED)),
            "class_gone": class_gone,
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(_R738.EDGE_ROWS_R738),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(_R738.INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_gone": held_gone, "withheld_added": held_added,
            "withheld_as_recorded": (held_gone == sorted(list(x) for x in HELD_GONE)
                                     and held_added == sorted(list(x) for x in HELD_ADDED))}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R743's layer and R746's, derived again key by key from R743's
    layer and R746's tables: the corrections gain G13 before H in TEXT's records and nowhere else, and H comes to no
    record and goes from none (step_h() holds the rows of step H to H_GONE, H_ADDED and H_CHANGED, the first two of
    which are empty in this round); the flags are R743's with FLAGS_REPLACED's texts in place and R746's after them;
    the open variants are R743's with VARIANT_NOTES' notes, and R746's after them; the resolutions are R743's."""
    def ann(lay, rid, key):
        return (lay[rid].get("r710") or {}).get(key, [])
    out, wrong = {}, {}
    for rid in sorted(layer):
        moved = [k for k in ANNOTATION_KEYS if ann(pre, rid, k) != ann(layer, rid, k)]
        if moved:
            out[rid] = moved
        if set(layer[rid].get("r710") or {}) - set(ANNOTATION_KEYS):
            wrong.setdefault(rid, []).append("an unknown key")
        old = ann(pre, rid, "corrections")
        want = ([c for c in old if c != "H"] + ["G13"] + (["H"] if "H" in old else [])) if rid in TEXT else old
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        reps = dict(FLAGS_REPLACED.get(rid, []))
        if ann(layer, rid, "flags") != [reps.get(f, f) for f in ann(pre, rid, "flags")] + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        if ann(layer, rid, "open_variants") != _noted(rid, copy.deepcopy(ann(pre, rid, "open_variants"))) \
                + OPEN_VARIANTS.get(rid, []):
            wrong.setdefault(rid, []).append("open_variants")
        if ann(layer, rid, "resolved_variants") != ann(pre, rid, "resolved_variants"):
            wrong.setdefault(rid, []).append("resolved_variants")
    return {"records": out, "as_named": set(out) == _named(), "not_as_the_tables_say": wrong,
            "holds": set(out) == _named() and not wrong}


def approx_census(layer: dict) -> dict:
    return _R743.approx_census(layer)


def new_facts(layer: dict) -> dict:
    """The counts that the texts state about a layer's fields site and context, its tokens '≈' and R641's open
    variants at the locus 'period metadata' (by status: the source of the ten variants on the period of the Arkhanes
    tablets names them), computed."""
    by_site = collections.defaultdict(list)
    r641 = collections.defaultdict(list)
    for rid, rec in layer.items():
        by_site[rec.get("site") or ""].append(rid)
        for v in (rec.get("r710") or {}).get("open_variants", []):
            if v.get("locus") == "period metadata" and str(v.get("source", "")).startswith("r641"):
                r641[v.get("status")].append(rid)
    return {"arkhalkhori": sorted(by_site.get("Arkhalkhori", [])), "arkhanes": sorted(by_site.get("Arkhanes", [])),
            "argos": sorted(by_site.get("Argos", [])), "crete": sorted(by_site.get("Crete", [])),
            "approx_own_token": sorted(approx_census(layer)["own_token"]),
            "r641_period_variants": {k: sorted(v) for k, v in sorted(r641.items())}}


def _bare(label: str) -> str:
    """A label without step H's break marks (']X', 'X[')."""
    label = label[1:] if label.startswith("]") else label
    return label[:-1] if label.endswith("[") else label


def new_token_glosses(pre: dict) -> dict:
    """The tokens that step G13's edits write, each with its gloss and the ground of the gloss: the one gloss that
    R743's layer gives every token of the same label (break marks set aside), or, where that layer has no token of
    the label, the label itself (as the site glosses a sign group or a numbered sign that it has once). 'holds' is
    False where a gloss is neither."""
    seen = collections.defaultdict(collections.Counter)
    for rec in pre.values():
        for label, gloss in zip(rec.get("transliteratedWords") or [], rec.get("translatedWords") or []):
            seen[_bare(label)][gloss] += 1
    out = []
    for rid in TEXT_RECORDS:
        for _, _, _, _, after in TEXT[rid]["edits"]:
            for _, label, gloss in after:
                have = dict(seen.get(label, {}))
                ok = (set(have) == {gloss}) if have else (gloss == label)
                ground = (f"the gloss of all {sum(have.values())} tokens of the label on R743's layer" if have
                          else "no token of the label on R743's layer: the label")
                out.append({"record": rid, "label": label, "gloss": gloss, "on_r743s_layer": have, "ground": ground,
                            "holds": ok})
    return {"tokens": out, "holds": all(x["holds"] for x in out)}


def vocabulary(layer: dict) -> dict:
    """The values of the two fields that step G13 changes, with their counts."""
    return {f: dict(sorted(collections.Counter(rec.get(f) or "" for rec in layer.values()).items()))
            for f in METADATA_FIELDS}


def phaistos_twelve(layer: dict) -> dict:
    """The records of the twelve documents that GORILA V reduces to their signs, with their labels (line breaks as
    '/')."""
    return {doc: {rid: " ".join("/" if t == NL else t for t in layer[rid].get("transliteratedWords") or [])
                  for rid in rids} for doc, rids in PHAISTOS_TWELVE.items()}


def inherited_strings_that_name(layer_pre: dict, needles: tuple) -> dict:
    """The inherited annotation strings of R743's layer that hold one of `needles` (a census of sentences that the
    round may have overtaken): {record: [(key, needle, the string's first 160 characters)]}."""
    out = {}
    for rid, rec in sorted(layer_pre.items()):
        ann = rec.get("r710") or {}
        for key in ("open_variants", "resolved_variants", "flags"):
            for x in ann.get(key, []):
                s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
                for n in needles:
                    if n in s:
                        out.setdefault(rid, []).append([key, n, s[:160]])
    return out


def log_text(rows: list) -> str:
    return _R741.log_text(rows)


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def layer_strings(layer: dict, log_rows: list) -> dict:
    """Every string that R746 puts into the layer or its change log: the G13 rows, and per record the open variants,
    notes and flags that R746's tables write."""
    ann = {}
    for rid in sorted(_named()):
        a = layer[rid].get("r710") or {}
        noted = {locus for locus, _ in VARIANT_NOTES.get(rid, [])}
        own = {"open_variants": [v for v in a.get("open_variants", []) if v.get("source", "").startswith("R746:")
                                 or v.get("locus") in noted],
               "flags": [f for f in a.get("flags", []) if f in {n for _, n in FLAGS_REPLACED.get(rid, [])}
                         or f in FLAGS.get(rid, [])]}
        ann[rid] = {k: v for k, v in own.items() if v}
    return {"g13_rows": [list(r) for r in log_rows if r[1] == "G13"], "annotations": ann}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R746 -- THE DATING TABLE'S PERIODS, THE SITES OF THE RECORDS NAMED ARKH AND OF ARG ZG 1, PH WC 46 AND THE SIGN "
      "GROUPS OF PH 12 AND PH 13: STEP G13, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's words of 2026-12-20, the decisions taken on them, and the lead's:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    w("RULES  the ground of each correction:")
    for k, v in RULES.items():
        w(f"  {k}: {v}")
    r710 = _load_mod("r710_for_r746", "analysis/r710_current_corpus.py")
    r732, r735 = r710.r732, r710.r735
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r746=False)[1:3]                 # R743's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    log_sha = hashlib.sha256(log_text(log.rows).encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R746_SHA256, PRE_R746_LOG_SHA256):
        raise SystemExit("R710's build(with_r746=False) is not R743's layer and change log")
    rows = [r for r in log.rows if r[1] == "G13"]
    w()
    kinds = collections.Counter(r[2] for r in rows)
    w(f"STEP G13  {len(TEXT)} records, {len(rows)} rows: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    for rid, _, kind, locus, before, after, _ in rows:
        if kind not in ("context_metadata",):
            w(f"  {rid:<8} {kind:<34} {locus:<34} '{show([before]).replace(NL, '/')}' -> "
              f"'{show([after]).replace(NL, '/')}'")
    by_value = collections.defaultdict(list)
    for rid, _, kind, locus, before, after, _ in rows:
        if kind == "context_metadata":
            by_value[after].append(rid)
    for value, rids in sorted(by_value.items()):
        w(f"  context '' -> {value!r}: {len(rids)} records: {', '.join(rids)}")
    at = contexts_against_the_table()
    w(f"DATING   R744's table: {at['table_rows']} rows; a period and an empty field in "
      f"{at['with_a_period_and_an_empty_field']} (CONTEXT_ROWS are those rows: {at['rows']}; the file is the pinned "
      f"one: {at['pinned']}); written "
      f"{len(CONTEXT_WRITTEN)}, not written {len(CONTEXT_HELD)} ("
      + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(CONTEXT_HELD.values()).items()))
      + f"); the table's doubted rows: {at['doubted_rows']}, of which the field holds a value in "
      f"{len(at['doubted_rows_with_a_value_in_the_field'])}; table and field both name a period in "
      f"{at['both_name_a_period']} records, the same in {at['of_them_equal']}")
    edit = g13_edit(pre, layer, pre_undo, undo)
    for rid in TEXT_RECORDS:
        e = edit["edits"][rid]
        moving = ", ".join(f for f, x in e["fields"].items() if x["moves"]) or "none"
        w(f"          {rid:<8} text fields that move: {moving}; tokens {e['lengths'][0]} -> {e['lengths'][1]}")
    w(f"          against R743's layer the content moves in {len(edit['records_that_move'])} records, those of TEXT, "
      f"each field as its rows give it (step H's marks set aside): {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit(f"step G13 moves something its table does not name: {edit}")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r743_rows']} -> {hr['r746_rows']}; gone "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["gone"]) or "none") + "; added "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["added"]) or "none") + "; changed "
      + (", ".join(f"{g[0]} {g[1]} {g[3]} -> {g[5]}" for g in hr["changed"]) or "none")
      + f"; records that lose the class: {', '.join(hr['class_gone']) or 'none'}; edge marks {len(hr['edge'])} (as "
      f"recorded: {hr['edge_as_recorded']}); inner losses as recorded: {hr['inner_losses_as_recorded']}; withheld "
      f"marks {hr['withheld'][0]} -> {hr['withheld'][1]}; gone {hr['withheld_gone']}; added {hr['withheld_added']}")
    if (not hr["as_recorded"] or hr["class_gone"] or not hr["edge_as_recorded"]
            or not hr["inner_losses_as_recorded"] or not hr["withheld_as_recorded"]):
        raise SystemExit(f"step H is not as recorded: {hr}")
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    if out_of_step:
        raise SystemExit("a record's token lists are out of step")
    ls_pre, ls = r735.lost_sign_census(pre), r735.lost_sign_census(layer)
    w(f"LOST SIGNS tokens with a [?] outside a complex sign: {ls_pre['tokens']} in {ls_pre['records']} records -> "
      f"{ls['tokens']} in {ls['records']}; uncounted gaps keep their [?] and carry the flag: "
      f"{ls['uncounted_gaps_hold']}; moves: {ls_pre != ls}")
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
    gl = new_token_glosses(pre)
    w("GLOSSES  the tokens that step G13 writes: " + "; ".join(
        f"{g['record']} {g['label']} '{g['gloss']}' ({g['ground']})" for g in gl["tokens"]))
    if not gl["holds"]:
        raise SystemExit(f"a new token's gloss is not the site's gloss of its label: {gl}")
    fr_e = collections.Counter(g.replace(LACUNA, "") for rec in pre.values() for g, lab in zip(
        rec.get("words") or [], rec.get("transliteratedWords") or []) if lab == FR_E_LABEL)
    w(f"GLYPH    the one glyph that step G13 adds, the fraction sign of PH Wc 46 (U+{ord(FR_E):04X}): it is the glyph "
      f"of {fr_e.get(FR_E, 0)} of the {sum(fr_e.values())} tokens that R743's layer labels '{FR_E_LABEL}', break marks "
      f"set aside")
    if set(fr_e) != {FR_E}:
        raise SystemExit(f"the glyph written for '{FR_E_LABEL}' is not the glyph of that label on R743's layer: {fr_e}")
    res = r735.translated_words_residue(base, layer, undo, r710.r731)
    res_pre = r735.translated_words_residue(base, pre, pre_undo, r710.r731)
    stale = [sorted(r for rs in x["stale_in_place"].values() for r in rs) for x in (res_pre, res)]
    w(f"TRANSLATEDWORDS R735's residue, stale in place: the same records on both layers ({', '.join(stale[1])}): "
      f"{stale[0] == stale[1]}; R735's census names each by the steps of its record, and step G13 is one more step of "
      f"MA6a and MA6c (their contexts): {res_pre['stale_in_place']} -> {res['stale_in_place']}")
    ac_pre, ac = approx_census(pre), approx_census(layer)
    w(f"'≈'      as a token of its own: {len(ac_pre['own_token'])} records -> {len(ac['own_token'])} "
      f"({', '.join(f'{r} {t}' for r, t in ac['own_token'].items())}); inside a label: "
      f"{ac_pre['in_a_label_records']} records -> {ac['in_a_label_records']}")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"OPEN VARIANTS (R746: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not "
      f"applied): " + "; ".join(f"{rid} {v['locus']} ({v['status']})" for rid, vs in OPEN_VARIANTS.items() for v in vs))
    w("VARIANT NOTES: " + "; ".join(f"{rid} {locus}" for rid, ns in VARIANT_NOTES.items() for locus, _ in ns))
    w("FLAGS: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
        _kind(f) for fl in FLAGS.values() for f in fl).items())) + f" ({sum(len(v) for v in FLAGS.values())} on "
      f"{len(FLAGS)} records)")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']}; flags {ann_pre['flags']} on {ann_pre['flag_records']} records -> {ann['flags']} on "
      f"{ann['flag_records']}; corrections {len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in "
      f"{len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R746's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R746's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}..., change log {log_sha[:16]}... (R743's layer "
      f"{pre_sha[:16]}..., change log {pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    facts_pre, facts = new_facts(pre), new_facts(layer)
    w(f"FACTS    on R743's layer: {facts_pre}")
    w(f"FACTS    on the new layer: {facts}")
    if any(facts[k] != NEW_FACTS[k] for k in facts) or any(facts_pre[k] != v for k, v in PRE_FACTS.items()):
        raise SystemExit("the numbers that the texts state are not the layers'")
    voc_pre, voc = vocabulary(pre), vocabulary(layer)
    if set(voc_pre["context"]) - {""} != set(CONTEXT_FIELD_VALUES) or set(voc["context"]) != set(voc_pre["context"]):
        raise SystemExit("the values of the field context are not CONTEXT_FIELD_VALUES, or step G13 adds one")
    w("CONTEXT  values of the field: " + ", ".join(
        f"{k or 'empty'} {voc_pre['context'].get(k, 0)} -> {v}" for k, v in voc["context"].items()
        if voc_pre["context"].get(k, 0) != v))
    w("SITE     values of the field: " + ", ".join(
        f"{k or 'empty'} {voc_pre['site'].get(k, 0)} -> {v}" for k, v in sorted(
            {**{k: 0 for k in voc_pre["site"]}, **voc["site"]}.items()) if voc_pre["site"].get(k, 0) != v))
    twelve_pre, twelve = phaistos_twelve(pre), phaistos_twelve(layer)
    w("PHAISTOS the twelve documents that GORILA V reduces to their signs, the records whose labels move: " + "; ".join(
        f"{rid} '{twelve_pre[doc][rid]}' -> '{twelve[doc][rid]}'" for doc in twelve for rid in twelve[doc]
        if twelve_pre[doc][rid] != twelve[doc][rid]))
    stale = inherited_strings_that_name(pre, ("Arkhalkhori", "Arkalokhori"))
    w(f"INHERITED strings of R743's layer that name Arkhalkhori or Arkalokhori: " + (
        "; ".join(f"{rid} {x[0]}" for rid, xs in stale.items() for x in xs) or "none"))
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r746", "post_hoc": True, "decisions": DECISIONS, "rules": RULES,
              "decided": "on the user's side on 2026-12-20, on the lead's recommendations; and the lead (DECISIONS)",
              "text": TEXT, "open_variants": OPEN_VARIANTS, "variant_notes": VARIANT_NOTES,
              "flags_replaced": FLAGS_REPLACED, "flags": FLAGS,
              "h_gone": H_GONE, "h_added": H_ADDED, "h_changed": H_CHANGED, "held_gone": HELD_GONE,
              "held_added": HELD_ADDED, "context_rows": CONTEXT_ROWS, "context_held": CONTEXT_HELD,
              "new_facts": NEW_FACTS, "pre_facts": PRE_FACTS, "phaistos_twelve": PHAISTOS_TWELVE, "notes": NOTES,
              "text_kinds": TEXT_KINDS, "new_token_glosses": gl,
              "g13_rows": [list(r) for r in rows], "g13_edit": edit, "step_h": hr, "dating_table": at,
              "lost_signs": {"r743": ls_pre, "r746": ls},
              "glyph_strings": {"r743": gs_pre, "r746": gs, "moves": gs_moves},
              "word_census": wc, "translated_words_residue": {"r743": res_pre, "r746": res},
              "approx_census": {"r743": ac_pre, "r746": ac},
              "annotations": {"r743": ann_pre, "r746": ann, "moves": moves},
              "corrections": {"r743": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r746": [len(log.rows), len(log.by_rec)]},
              "facts": {"r743": facts_pre, "r746": facts},
              "vocabulary": {"r743": voc_pre, "r746": voc},
              "phaistos_twelve_labels": {"r743": twelve_pre, "r746": twelve},
              "inherited_strings": stale,
              "layer_strings": layer_strings(layer, log.rows),
              "layer": {"sha256": layer_sha, "changelog_sha256": log_sha, "committed": committed,
                        "r743_sha256": pre_sha, "r743_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE), "dating_table": text_sha(DATING),
                               "r746_module": text_sha(ROOT / "analysis" / "r746_dates_sites_phaistos_errata.py")}}
    result = _jsonable(result)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
