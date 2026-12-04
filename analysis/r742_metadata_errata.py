"""
R742 -- METADATA FIELDS CHANGED OR FILLED ON SOURCES READ IN THIS ROUND, AND SEVEN GLOSSES: STEP G11, AS DATA (post hoc)
======================================================================================================================

Why. R741's report closed with five questions for the user. The third asked for one follow-up round that, among other
things, corrects the metadata of records that the sources read for R740 and R741 contradict (PE Zg 6, DRA Zg 1, THE
Zg 5, LACH Za 1's site, PE Ws, PH Wy 42, MA Zb 15's context, and "PE Zg 5's LMIB", which the lead reads as PE Wy 5's
missing context: DECISIONS quotes the question), mends one clause of PE Wy 5's flag in the same build, and looks at the
eleven broken lone signs that still carry a gloss of the site's. The user answered
'yes' on 2026-11-30 (DECISIONS). This module records the lead's decisions on that answer as data, as they stand
after the round's independent review, which found five more fields with a source read in this round. R710's build
applies it behind build(with_r742): it forks a ninth time, after step G10 (a copy runs R741's tail exactly as before,
which gives the inherited annotations), then runs step G11, R732's step H unchanged and R742's annotation pass.

What is recorded.
  TEXT (step G11, after G10 and before H), twenty records, fourteen change ids. Two kinds of change, and the rule
    that each rests on (RULES):
    R742-01 to R742-08 and R742-10 to R742-14  metadata: fifteen fields outside the text in thirteen records (support,
             site, context; each row asserts the old value and writes a change-log row of kind support_metadata,
             site_metadata or context_metadata): the ten fields in the eight items that R741's question 3 named and
             the user's answer 3 ordered
             (PE Zg 6 support 'Clay object' and context MMIII; DRA Zg 1 support 'Clay object' and site 'Drama'; THE Zg 5
             support 'Clay object'; LACH Za 1 site 'Tel Lachish'; PE Ws and PH Wy 42 support 'Nodule'; MA Zb 15 and PE
             Wy 5 context MMIII and LMIB), and five that the review found with a source read in this round (TRO Zg 1,
             TRO Zg 2, KY Zg 1 and TY Zg 1 support 'Clay object', PETS Wc site 'Petsophas'). Four of the
             fifteen were empty and are filled, not contradicted (the contexts of PE Zg 6, MA Zb 15 and PE Wy 5, DRA Zg
             1's site). 'Clay object', 'Drama', 'Tel Lachish' and 'Petsophas' are new values of their fields.
    R742-09  seven glosses (translatedWords alone; R741's edit kind gloss_as_the_reading; each guards the token's glyph
             and label): the broken lone sign takes its label as its gloss where both sources print it as part of a
             broken sign-group or as a syllabogram that neither takes for a fraction (HT 56a SA[, HT 108 JU[, HT 113ter
             ]MI[, IO Za 3 AU[, KH 1 ]JE, KH 50 ]JE, KN Zb 4 ]JU). The other four of R741's list of eleven keep the
             site's gloss (LONE_SIGNS says why, each with its quotations).
  OPEN_VARIANTS (sources 'R742:'), not applied: one, KH 50 .2, GORILA's numeral 1 after ]JE against Younger's and the
    record's 2.
  FLAGS_REPLACED (R741's mechanism): four inherited flag texts replaced in place, PE Wy 5's support_changed flag
    (the clause on the scripts that read the field, which R741 left as too broad; the context that step G11 writes; the
    supports of PE Ws and PH Wy 42; the other records that R742 corrects), PE Zg 5's duplicate_record flag (the count
    of 'Stone object') and PK Zg 22's concordance_uncertain flag (R740's; one sentence added: its support is right for
    neither object that the record may be, and is left), and PE 2's uncounted_gap flag (R734's; its last clause:
    the first edition is held since R742 and not read for this text); the old texts are taken from R741's, R740's and
    R734's modules and the new ones built from them by substitutions that must match exactly once (_swap).
  FLAGS: one per changed field (fifteen), of the kinds support_changed (R741's), site_changed and context_changed;
    four of the kind site_gloss_kept, on the four tokens whose gloss stays; one concordance_uncertain (R740's kind) on
    PE Zb, a record known from Younger's page alone that cannot be matched to a document of the list, of Hallager's
    count or of the first edition; one attribution_disputed on PE Wy 5, for its first editors' own doubt that the
    incisions are an inscription (the lead's decision of 2026-12-01).
  VARIANT_NOTES: a note appended to an inherited open variant (PE Wy 5's, after its first edition), which stays open.
  PETRAS_DATES: what the first edition of the Petras inscriptions says of their date (for the examination of C16).
  LONE_SIGNS: the eleven tokens of R741's NEW_LAYER_FACTS['lone_signs_with_site_gloss'], each with the ground of the
    decision (its class) and the quotations; seven change, four stay.
  SEALING_CLASS, ADMIN_NODULE, NODULE_OTHER, CULT_STONE_OBJECT, CONTEXT_READERS, NAME_CLASSERS: how the 28 scripts run
    on the layer that read support or context (recounted from the chain's scripts) treat the values that step G11
    writes, each with the fragment of its own code and a test of what the fragment does (checked by main(); the three
    tables of 'Nodule' are told apart by nodule_role()). NAME_PARSERS: the six of the 28 that class a record by the
    series letter of its name. SITE_READERS: the 27 of the chain's 46 scripts that read the field site, with what each
    does with it where its code was read (site_readers() recounts them).
  NEW_FACTS: the counts that the texts state about the new layer, asserted by main() and the tests.
  NOTES (report only): the answer, step G11, what is not changed, the scripts, and leads not acted on.
  Local inputs (LINA_R742_INPUTS, default data/intake/local/r742; on the machine that built the round it is the
    upstream intake's folder lineara_files, which holds the site's papers): GORILA I to V and three papers that the
    site serves (papers/DRAZg1.pdf and papers/LACHZa1.pdf, two first editions, and papers/PKZb24.pdf, read for its
    note on the class Wy), pinned by sha256 (INPUT_PINS); where they are absent
    the recorded values stand. The first edition of the Petras inscriptions (LINA_R742_ARTICLE, a folder of its own;
    default data/intake/local/r742/article) is pinned by ARTICLE_PINS. The other sources are earlier rounds' inputs and
    pinned there (NOTES).
Census (main()): step G11's edit against R741's layer, field by field; step H on both layers (no row moves: G11 changes
  no glyph and no label); the annotations derived again from R741's layer and the tables; the lone-sign census; the new
  values' counts; the scripts' treatment of 'Nodule'. main() reads build() and build(with_r742=False) (R741's layer).

Claim ceiling. Changes of fifteen metadata fields in thirteen records to what the sources read in this round say,
seven glosses, one open variant and the bookkeeping of flags, on the user's answer 3 of 2026-11-30 and the lead's
decisions on it (DECISIONS; each can be struck at the price of one more chain). No reading, value, name or
affiliation beyond the listed, individually sourced changes; where the sources disagree on what an object is, the field
takes the material that a source held gives (clay) and no side on the kind, and the flag says what they do not settle.
Post hoc: nothing here was pre-registered.
Usage: r742_metadata_errata.py (the papers from LINA_R742_INPUTS, used when present as pinned). Standard library only;
deterministic.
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
OUT_DIR = ROOT / "reports" / "r742"
OUT_JSON = OUT_DIR / "metadata_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r742_metadata_errata_results.txt"
R741_REPORT = ROOT / "reports" / "r741" / "first_editions_errata.json"
INPUTS = Path(os.environ.get("LINA_R742_INPUTS", ROOT / "data" / "intake" / "local" / "r742"))
PRE_R742_SHA256 = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"     # R741's layer
PRE_R742_LOG_SHA256 = "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8"  # R741's change log
LISTS = ("words", "transliteratedWords", "translatedWords")
TR = ("translatedWords",)
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
METADATA_FIELDS = ("support", "site", "context")    # the fields outside the text that step G11 may change
METADATA_KINDS = {"support": "support_metadata", "site": "site_metadata", "context": "context_metadata"}
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10"}
VARIANT_STATUSES = ("OPEN_EDITION", "OPEN_EDITION_VS_YOUNGER")
REPLACED_FLAG_KINDS = ("support_changed", "duplicate_record", "concordance_uncertain", "uncounted_gap")
FLAG_KIND_OF = {"support": "support_changed", "site": "site_changed", "context": "context_changed"}


def show(tokens: list) -> str:
    return " ".join(tokens).replace(DIVIDER, "DIVIDER")


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R741 = _load_mod("r741_for_r742", "analysis/r741_first_editions_errata.py")   # pinned; read, never re-run
_R740 = _R741._R740

# glyphs as the layer's 'words' hold them (each taken from the record named; LACUNA is the site's lacuna)
SA, JU, MI, AU, JE = "\U0001061E", "\U00010636", "\U0001063B", "\U00010644", "\U00010627"   # AB 31, 65, 73, 85, 46

G11_CHANGES = tuple(f"R742-{i:02d}" for i in range(1, 15))
_ANSWER3 = ("the lead's decision of 2026-11-30 on the user's answer 3 ('yes', to R741's question 3, which proposed one "
            "follow-up round that corrects the other metadata the sources contradict and looks at the eleven broken "
            "lone signs); it can be struck")
_ANSWER3B = ("the lead's decision of 2026-11-30 on the user's answer 3: a field found by the round's independent "
             "review, where a source read in this round says what the object is or where it was found; it can be "
             "struck")
_STRIKE = "R742: the lead's decision of 2026-11-30, on the user's answer 3 of that day ('yes'); it can be struck"
_HALLAGER = "Hallager 2012 (in M. Tsipopoulou (ed.), Petras, Siteia: 25 years of excavations and studies, 265-275)"
_MAVROUDI = ("Mavroudi 2012 ('House II.1 at Petras, Siteia: its architectural life', in the same volume, 221-233; "
             "read for R742 in the PDF of the volume that R741 holds)")
_TSIPOPOULOU = ("Tsipopoulou in the same volume, 67 ('There is a room, a basement space, cut in the bedrock, which "
                "contained a secondary deposit, a MM III fill, unfortunately not in situ. This deposit included a very "
                "interesting Linear A tablet that Erik Hallager will present')")
_HALLAGER_NODULUS = ("Hallager writes 'a nodulus' too, on the same p. 267 ('(tablets, a pithos rim, a nodulus and a "
                     "painted inscription on a closed vessel)'), beside his 'nodulus(?)'")
_FIND_PLACES = "the layer's findspot holds find places at Haghia Triada and Malia only"
_DFZ = "Del Freo and Zurbach 2011 (BCH 135; read on Persée's page image for R740)"
_LAST_MISC = _R740._LAST_MISC
_YOUNGER_BOTH = "Younger, in both states of his page (2019 and " + _LAST_MISC + ")"
_YOUNGER_HT_BOTH = "Younger, in both states of his page HTtexts (2019 and the Wayback Machine's capture of 2023-12-08)"
_YOUNGER_LIST = ("Younger's own list of supports (HTtexts, last state, 'Types of Supports'; his page of 2019 has Wa, "
                 "Wb and Wc only): 'Wa = nodules (single-hole hanging nodules)/noduli', 'Wb = sealings/flat-based "
                 "nodules (HT Wb 229, 2991, 2002; KN Wb 33, 50, 51; PH Wb 33-36, 55; ZA Wb 37)', 'Wc = roundels', "
                 "'Wd = two-hole hanging nodules (HT Wd 1617, 1663?)', 'We = dome noduli (SA We 3, 4)', 'Wg = "
                 "miscellaneous \"roundels\" (PH Wg 45)', 'Wy = miscellaneous nodules (KN Wy 43; PE Wy 5; PH Wy 42; "
                 "KAST Wy 1)'")
_LIST_READ = "Younger's list of supports, the one list of classes read for this round, has no class Ws"
_FOL_TROY = ("Fol and Schmitt 2000 (papers/DRAZg1.pdf; read for DRA Zg 1), 59: 'From Troy come two clay spindles "
             "(known "
             "already since Schliemann's times) with five engraved signs, which only Godart 1994 a and 1994 b, 717 "
             "(cf. "
             "p. 722 fig. 5) has identified as Linear A documents (TRO Zg 1-2)'")
_YOUNGER_TRO = {n: (f"{_YOUNGER_BOTH}: 'TRO Zg {n}, spindle whorl (Berlin Museum; Godart 1994, 714-17, fig. 5 on p. "
                    f"722; Brown 1997)', and the text {t}, every sign underlined (his mark of doubt)")
                 for n, t in ((1, "PI-MI-TA-TI-RA2"), (2, "DU-MI-TA-TI-RA2"))}
_TRO_LIST = "Del Freo and Zurbach 2011's list has no row for Troy (93: TI Zb 1, then TY Wc 5)"
_SMEA = ("Tsipopoulou and Hallager 1996, the first edition ('Inscriptions with Hieroglyphs and Linear A from Petras, "
         "Siteia', SMEA 37, 7-46; read for R742 on the scan that the excavation project posted, as the Wayback Machine "
         "holds it)")
_SIX = ("the six of the first edition (Tsipopoulou and Hallager 1996, 7: PE 1, PE 2, PE Zb 3, PE Zc 4, PE Wy 5 and the "
        "hieroglyphic medallion PE H 1)")
_STRIKE_ED = "R742: the lead's decision of 2026-12-01 (the first edition found and read); it can be struck"
_ZG_GLOSS = ("Younger's gloss of the class of their name in his list of supports, 'Zg = stone objects' (HTtexts, both "
             "states); the site's supports of the Z classes follow the glosses of that list as it stood in 2019, as "
             "a rule (for 195 of the 205 records of the site's snapshot whose name has a class Z the support is the "
             "gloss of their class in the singular, capitals aside), while GORILA's class Zg is inscriptions on "
             "various supports (IV 163: 'VII. Zg INSCRIPTIONS SUR SUPPORTS VARIÉS'); his own Zg entries set the "
             "gloss aside, among others at PE Zg 6 ('\"unique\" clay rod', 2019), KY Zg 1 ('clay weight'), TY Zg 1 "
             "('TC figurine', 2019; 'TC human figurine' in his last state) and ZA Zg 35 ('bone label'), and nothing "
             "in his entries sets it aside here")
_TRO_MATERIAL = ("One sentence held says clay, in a paper on another object: " + _FOL_TROY + ". His entries for the "
                 "two name the kind and no material: ")
_KY_GORILA = "GORILA IV 166 (the handwritten caption of the drawing: 'Khora M. - Peson en argile.')"
_KY_YOUNGER = (_YOUNGER_BOTH + ": 'KY Zg 1 (Khora Mus. --) (GORILA IV: 166; Perna 2003: 346, pl. LXVIIIh), clay weight "
               "(Kastri, deposit epsilon, MM IIIB-LM IA context)'")
_TY_GORILA = "GORILA IV 170 (the handwritten caption of the drawing: 'HM 6585. Statuette en argile.')"
_TY_YOUNGER = ("Younger, in both states of his page: 'TY Zg 1 (HM 6585) (GORILA IV: 170), TC figurine (West Building, "
               "LM I context)' (2019) and '... TC human figurine, gender unclear (West Building, LM I context)' ("
               + _LAST_MISC + ")")
_STRIKE_TY = "R742: the lead's decision of 2026-12-01, on the user's answer 3 of 2026-11-30 ('yes'); it can be struck"
_ANSWER3C = ("the lead's decision of 2026-12-01 on the user's answer 3 of 2026-11-30: a field found by the round's "
             "independent review, where two sources held say what the object is; it can be struck")
_N23 = ("the first edition of the Petras inscriptions, Tsipopoulou and Hallager 1996, 38 n. 23, glosses the class Wy "
        "'miscellaneous inscribed Linear A documents' (after Hallager's 'Nomenclature of administrative Linear A "
        "documents', then forthcoming), which names no kind of object")
_SCHOEP_WY = ("Schoep 1998 (BSA 93, 266 n. 92, papers/PKZb24.pdf), after the same nomenclature, names the piece among "
              "'awkward documents, previously classified as roundels,' that 'have now also been brought into "
              "separate categories (e.g. Ph Wc 47 as Zb 47, Ph Wc 42 as Wy 42)'")
_PETS_YOUNGER = ("Younger alone, in both states of his page, under the heading 'PETSOPHAS': 'PETS Wc, roundel found, "
                 "Fall 1993' (2019) and 'PETS Wc no no., roundel found, Fall 1993 (unpublished)' (" + _LAST_MISC + ")")
_PK_PETS = ("Younger calls Petsophas a hill (PK Za 8, 'cave on lower slope of the Petsofas hill') and files the "
            "libation tables found on it under the heading PALAIKASTRO (PK Za 8, from that cave; PK Za 20, 'lower "
            "slope "
            "of Petsofa'; PK Za 9, 10 and 14 to 18, '(Petsophas)'; PK Za 11 and 12, '(probably Petsophas)'; in his "
            "last "
            "state PK Za 27, 'surface find, Petsophas'), and the layer has them with the site 'Palaikastro', the site "
            "of their name: 'Palaikastro' "
            "was the other value for this record, which takes 'Petsophas' because its own name (PETS) and Younger's "
            "heading have it")
_THE_FIRST = ("the first edition, Michailidou 1992-1993 (pp. 7-24; 'Minos 27/28, 1992/93 (1995)' in Fol and Schmitt "
              "2000's bibliography, 'Minos 27, 1992-3' in Michailidou 2000-2001's own list; " + _DFZ.replace(
                  "Persée's page image for R740", "Persée's page image for R740 and R742") + ", 92, give the pages; "
              "cited by Michailidou 2000-2001, 10 n. 23, and by Fol and Schmitt 2000, 57 n. 10, as 'Michailidou "
              "1995'), is not held")

# what kind of source carries each change (the step changes the fields that R741's question 3 named and five that the
# round's independent review found, each because a source read in this round says what the object is or where it was
# found; DECISIONS says what it leaves)
RULES = {
    "first_edition": "the record's first edition, read in this round (for LACH Za 1's site with Younger's heading), "
                     "says what the object is, where or when it was found, and the site's value of the field "
                     "contradicts it or the field is empty (R742-01 PE Zg 6, R742-02 DRA Zg 1, R742-04 LACH Za 1, "
                     "R742-07 MA Zb 15)",
    "editors_later_article": "the editor's later article, Michailidou 2000-2001, says what the object is; the first "
                             "edition, Michailidou 1992-1993, is not held (R742-03 THE Zg 5)",
    "chapters_of_the_volume": "two chapters of one volume, Hallager 2012 and Mavroudi 2012, and Younger give the "
                              "find context, and the first edition, Tsipopoulou and Hallager 1996, found and read "
                              "in this round, gives the find and a date that the object 'might therefore be dated "
                              "to' (18; R742-08 PE Wy 5)",
    "younger_and_the_w_name": "Younger alone, with the class W of the record's name, where no source has a tablet "
                              "(R742-05 PE Ws: his phrase 'nodule unspecified'; R742-06 PH Wy 42: his list of "
                              "supports, "
                              "'Wy = miscellaneous nodules', which names the piece; the first edition of the "
                              "Petras inscriptions glosses Wy otherwise, n. 23)",
    "a_paper_and_younger": "one sentence of a paper read in this round for another record (Fol and Schmitt 2000, 59) "
                           "for the material, and Younger for the kind; the edition, Godart 1994, is not held (R742-10 "
                           "TRO Zg 1, R742-11 TRO Zg 2)",
    "corpus_edition_and_younger": "GORILA IV, the corpus edition, and Younger (R742-12 KY Zg 1, R742-14 TY Zg 1)",
    "younger_alone": "Younger alone, and the record's name; no edition is held or cited (R742-13 PETS Wc)",
    "gloss_as_the_label": "where the edition and Younger print the broken lone sign as part of a sign-group that is "
                          "broken (a hyphen against the bracket) or as a syllabogram that no source takes for a "
                          "fraction, the gloss is the sign's label, as R741-01 and R741-06 made it at LACH Za 1 and "
                          "THE Zb 5 (R742-09)",
}

DECISIONS = {
    "the user's answer of 2026-11-30": "'1 yes / 2 yes / 3 yes / 4 no / 5 no try to find it', to the five questions "
                                       "that closed R741's report. 3 is this round: 'Run a follow-up round that: "
        "examines C13 on the real count; rewords the paper's section 9.7 and R714's R552 row; corrects the other "
        "metadata the sources contradict (PE Zg 6, DRA Zg 1, THE Zg 5, LACH Za 1's site, PE Ws, PH Wy 42, MA Zb 15's "
        "context, PE Zg 5's LMIB); mends the flag clause in the same build; looks at the eleven broken lone signs that "
        "still carry the site's gloss? I recommend one round for all of it.' This module holds the metadata, the flag "
        "clause and the glosses; C13, the paper and R714 are other parts of the round",
    "what the step changes and what it leaves": "the lead's: the step changes the ten fields in the eight items that "
        "R741's question 3 named and the user's answer 3 ordered (R742-01 to R742-08) and five fields that the round's "
        "independent review found (R742-10 to R742-14), in each case because a source read in this round says what "
        "the object is or where it was found; four of the fifteen were empty and are filled, not contradicted (the "
        "contexts of PE Zg 6, MA Zb 15 and PE Wy 5, DRA Zg 1's site). There is no rule that the step applies to every "
        "record, and it is not a census: it leaves, each for the reason that NOTES gives, PE Zg 5 (an emptied "
        "duplicate keeps its fields), PK Zg 22 (which object the record is, is open), PH Wg 45 and KN Wc 43 (which "
        "class of W document: Hallager 1996 and the Rapport 1991-1995 are not held) and the ten Zg records that "
        "keep 'Stone object', each a stone object in Younger's entries (NOTES)",
    "the metadata (R742-01 to R742-08)": "the lead's: ten fields in eight records take what the sources read in this "
        "round say (TEXT; RULES says what kind of source carries each). The question named 'PE Zg 5's LMIB': the lead "
        "reads it as PE Wy 5's missing context (R741 left PEWy5's context empty and PEZg5's LMIB, which is right for "
        "the object, on the emptied duplicate); PEZg5 keeps its fields, as R734's emptied duplicates keep theirs, and "
        "PEWy5 takes LMIB (R742-08). The question named the records, and R741's list said what its sources "
        "contradict there, at PE Zg 6 and DRA Zg 1 the material (a terracotta rod, a clay reel): that PE Zg 6's "
        "empty context and DRA Zg 1's empty site are filled as well is the lead's reading of the item, on the same "
        "sources",
    "the five that the review found (R742-10 to R742-14)": "the lead's, after the review: TRO Zg 1 and TRO Zg 2 "
        "('two clay spindles', one sentence of Fol and Schmitt 2000, 59; Younger's 'spindle whorl', no material), KY "
        "Zg 1 ('Peson en argile', GORILA IV 166; Younger's 'clay weight') and TY Zg 1 ('Statuette en argile', GORILA "
        "IV 170; Younger's 'TC figurine'; the lead's decision of 2026-12-01) take 'Clay object'; PETS Wc takes the "
        "site "
        "'Petsophas', on Younger alone, where the layer has his other finds of that hill with 'Palaikastro' (the flag "
        "names that value)",
    "the new values": "the lead's: 'Clay object' is a new value of support, formed as the vocabulary's own 'Stone "
        "object', 'Metal object' and 'ivory object' are, for seven objects of clay that the sources call neither a "
        "vessel nor (but at PE Zg 6, where the kind is disputed) a tablet: a terracotta rod, a pierced clay reel, an "
        "ostrakon, two spindle whorls, a weight, a figurine; 'Drama', 'Tel Lachish' and 'Petsophas' are new values of "
        "site, named "
        "as the layer names 'Tel Haror'",
    "not taken: a value that names the kind": "the alternative to 'Clay object' was a value that names the object's "
        "kind, as 'Loom weight', 'Triton' and 'Label' do at three Zg records ('Rod', 'Reel', 'Ostrakon', 'Spindle "
        "whorl', 'Weight', 'Figurine'). Not taken: one value takes the material that a source held gives for each of "
        "the "
        "seven "
        "(clay; a sherd at THE Zg 5) and no side on the kind, and PE Zg 6's kind is disputed (rod or tablet)",
    "PE Ws and PH Wy 42 (R742-05, R742-06)": "the lead's: 'Nodule' on Younger's page and the class W, where no source "
        "has a tablet; PE Ws's identity and PH Wy 42's class (GORILA II's roundel; Hallager 1996 not held) are not "
        "settled, and the flags say so; the alternative at PE Ws was to leave the unsourced 'Tablet' under a flag. "
        "'Nodule' is Younger's gloss of the class Wy; the first edition of the Petras inscriptions (n. 23) glosses the "
        "class 'miscellaneous inscribed Linear A documents', which names no kind of object: the values stand, since "
        "'Tablet' has no source and the piece is no tablet by any of the sources' kinds (2026-12-01)",
    "the flag clause": "the lead's, as R741 left it to the next change of the layer: PE Wy 5's clause 'the scripts "
        "that read the field take 'Nodule' for a sealing' is replaced by the recount (SEALING_CLASS, ADMIN_NODULE)",
    "the glosses (R742-09)": "the lead's: seven of the eleven broken lone signs take their label as their gloss, as "
        "R741-01 (the user's answer 5 of 2026-11-29) and R741-06 did at LACH Za 1 and THE Zb 5; four keep the site's "
        "gloss (LONE_SIGNS), each with a flag site_gloss_kept",
    "not taken: the label at the four": "the alternative at HT 135a, KH 9, ZA 20 and HT 23b was the label as the "
                                        "gloss, "
        "as at the seven. Not taken: Younger sets the four apart from the sign-groups (in his logogram column) and "
        "GORILA's index class there does not decide; at the three MI the site's gloss rests on Younger's column alone "
        "(GORILA V 252-254 has no rubric A for sign 73), which HT 135a's and KH 9's flags say in those words and ZA "
        "20's by its index class and the word-end alternative",
    "the open variant": "the lead's: KH 50 .2, GORILA's 1 against Younger's and the record's 2 (an open variant; the "
        "numeral does not change)",
    "the first edition of PE Wy 5 (2026-12-01)": "the lead's: the first edition of the Petras inscriptions, "
        "Tsipopoulou and Hallager 1996 (SMEA 37, 7-46), found and read (NOTES); PE Wy 5's two flags, its G11 row and "
        "PE 2's flag follow it where they said that it is not held, and PE Zg 5's flag gains its name and its word "
        "for the object; PE Ws's flag and row, where they said that it was not consulted; PE Ws's and PE Zb's flags "
        "gain its six objects; a flag attribution_disputed on PE Wy 5 for the editors' own doubt at the entry, with "
        "what their opening and their later pages say; a note on PE Wy 5's open variant, which "
        "stays open (VARIANT_NOTES). Its readings of PE 1, PE 2, PE Zb 3 and PE Zc 4 are not read in this round",
    "striking a decision": "each of the lead's decisions above can be struck without touching the rest of the tables; "
        "a strike changes the layer's bytes, so it costs one more chain",
}

# ---------------------------------------------------------------------------------------- step G11: metadata
_REF = {
    "PEZg6.support": _HALLAGER + ", 267 ('PE Zg 6 is a terracotta rod with Linear A inscriptions'; 'to label it "
                     "\"terracotta rod\" instead of tablet or bar. The shape is different.'); against it Del Freo and "
                     "Zurbach 2011, 91 n. 75 ('nous préférons considérer ce document comme une tablette'), Younger's "
                     "last state ('PE 6, folded half, page tablet') and the excavator, p. 67 of the volume ('a very "
                     "interesting Linear A tablet'): Hallager has clay, the others a tablet without its material, none "
                     "stone; " + _ANSWER3,
    "PEZg6.context": _HALLAGER + ", 267 ('The rod was discovered in the only pure MM III deposit from Petras excavated "
                     "to date, in a refuse pit in Sector III') and 269 ('PE Zg 6 is dated to MM III'); the deposit is "
                     "secondary (Tsipopoulou, 67: 'a secondary deposit, a MM III fill'); " + _ANSWER3,
    "DRAZg1.support": "Fol and Schmitt 2000, the first edition and the record's own link (papers/DRAZg1.pdf), 56-57 "
                      "('a pierced clay reel with irregular ends', 'which was completely preserved and in all "
                      "probability was worn on a necklace'); " + _ANSWER3,
    "DRAZg1.site": "Fol and Schmitt 2000 (papers/DRAZg1.pdf), 56 ('During the excavations at Drama, district of Yambol "
                   "(SE Bulgaria) in 1996 there was uncovered a clay reel'); Younger's heading DRAMA in the last state "
                   "of his page; the field was empty; " + _ANSWER3,
    "THEZg5.support": "Michailidou 2000-2001 (Minos 35-36), the editor's later article, 9-10 ('a text incised after "
                      "firing, but not marking a vase: the sherd inv. no. 2839 was a genuine ostrakon'; pl. III A: "
                      "'Sherd Inv. no. 2839 with THE Zb 5'); " + _THE_FIRST + "; " + _ANSWER3,
    "LACHZa1.site": "Finkelberg, Uchitel and Ussishkin 1996, the first edition (papers/LACHZa1.pdf), 195 ('was "
                    "discovered in the 1987 excavation season at Tel Lachish'); Younger's heading 'LACHISH, ISRAEL' "
                    "in the last state of his page; LAZb1(bis) keeps 'Larani' (GORILA IV 85-87); " + _ANSWER3,
    "PEWs.support": "Younger's last state alone ('PE Ws, nodule unspecified (HM)'; in 2019 'PE Ws (HM)'; the same "
                    "phrase stands at PE Zc <4>, a painted sherd), and the class W of the record's name (" + _LIST_READ
                    + "; " + _N23 + "); no source has a tablet; no edition is cited or known (the first edition of "
                                    "the Petras "
                    "inscriptions, Tsipopoulou and Hallager 1996, does not have it: 7); the document's identity is not "
                    "established (it is in none of Del Freo and Zurbach 2011's Petras rows, Hallager 2012's count "
                    "and the first edition's six); " + _ANSWER3,
    "PHWy42.support": "the record's own name, Younger in both states of his page ('PH Wy 42, formerly PH Wc 42 (HM "
                      "1531; reclassified by Hallager 1996: 2, p. 7)'), and his list of supports ('Wy = miscellaneous "
                      "nodules (KN Wy 43; PE Wy 5; PH Wy 42; KAST Wy 1)'), from which alone 'Nodule' is taken; "
                      + _N23 + ", and " + _SCHOEP_WY + "; GORILA II 95 has it among the roundels ('PHAISTOS - "
                      "RONDELLES', PH Wc 42); "
                      "Hallager 1996 is not held; no source has a tablet, and by none of the sources' kinds is the "
                      "piece a tablet; " + _ANSWER3,
    "MAZb15.context": "Pelon 1995, the first edition (BCH 119), 585 ('dépourvu de toute origine stratigraphique "
                      "précise, mais à placer sans aucun doute dans le courant du MM III'); the field was empty; "
                      + _ANSWER3,
    "PEWy5.context": _HALLAGER + ", 267 ('The nodulus(?) and the inscribed sherd were found in LM IB contexts in House "
                     "II.1'); " + _MAVROUDI + ", 227 ('the doorless Room K, where fragments of three pithoi and a "
                     "nodulus with four signs of Linear A were discovered', n. 20: 'Tsipopoulou & Hallager 1996, figs. "
                     "8, 15'); " + _SMEA + ", 18 ('It came to light in Room K, the magazine "
                     "(figs. 1 and 8), together with the pithoi and the pithoid vases. A fire from the kitchen area "
                     "may have baked the «nodulus», which might therefore be dated to the LM IB period'; read on "
                     "2026-12-01); the field was empty; " + _ANSWER3,
    "TROZg1.support": _FOL_TROY + " (one sentence of a paper on another object: the one source held that names the "
                      "material of the two); the kind, no material: " + _YOUNGER_TRO[1] + "; the site's value "
                      "is " + _ZG_GLOSS + ", and no source held says of the two that they are of stone; " + _TRO_LIST
                      + "; the edition, Godart 1994, is not held; " + _ANSWER3B,
    "TROZg2.support": _FOL_TROY + " (one sentence of a paper on another object: the one source held that names the "
                      "material of the two); the kind, no material: " + _YOUNGER_TRO[2] + "; the site's value "
                      "is " + _ZG_GLOSS + ", and no source held says of the two that they are of stone; " + _TRO_LIST
                      + "; the edition, Godart 1994, is not held; " + _ANSWER3B,
    "KYZg1.support": _KY_GORILA + "; " + _KY_YOUNGER + "; the page was read for R732 too (this record's row of step "
                     "G4: 'a clay weight'); " + _ANSWER3B,
    "TYZg1.support": _TY_GORILA + "; " + _TY_YOUNGER + "; the record's image link opens GORILA IV 169, one page "
                     "before; " + _ANSWER3C,
    "PETSWc.site": _PETS_YOUNGER + "; the record's name has PETS; no edition is held or cited; the record has no text; "
                   + _PK_PETS + "; " + _ANSWER3B,
}


def _meta(rid: str, field: str, old: str, new: str) -> tuple:
    return (METADATA_KINDS[field], field, old, new, _REF[f"{rid}.{field}"])


# ---------------------------------------------------------------------------------------- step G11: glosses
# the seven glosses: record -> (token index, glyph, label before step H, the site's gloss, GORILA (its drawn signs and
# index numbers, given here in transliteration), Younger's quotation); the label stays, the gloss becomes it
GLOSSES = {
    "HT56a": (3, SA + LACUNA, "SA", "flax", "GORILA I 108-109 (transliterated, .1 *188 · SA-[, SA underdotted; the "
              "tabular copy .1 SA-[)", _YOUNGER_HT_BOTH + " ('a.1 | SA-[', SA underlined, in the statement column; "
              "'a.1 or: SA-RA2')"),
    "HT108": (18, JU + LACUNA, "JU", "flour", "GORILA I 174-175 (transliterated, the tabular copy .3 JU-[, in the word "
              "column, after [·]-RA2-TI 10)", _YOUNGER_HT_BOTH + " ('.3 | JU-[', in the statement column)"),
    "HT113ter": (0, LACUNA + MI + LACUNA, "MI", "liquid?", "GORILA I 184-185 (transliterated, the normalised copy .1 "
                 "]-MI-[; .2 ]4[); GORILA V 252 files it under sign 73, rubric E (]-73-[, HT 113ter.1)",
                 _YOUNGER_HT_BOTH + " ('.1 | ]-MI-[', in the statement column; '.2 | | | ]4[')"),
    "IOZa3": (3, AU + LACUNA, "AU", "pig", "GORILA V 20-21 (transliterated, both copies · A-TA-I-*301-WA-JA · AU-[)",
              _YOUNGER_BOTH + " ('• A-TA-I-*301-WA-JA • AU-[')"),
    "KH1": (0, LACUNA + JE, "JE", "3/4", "GORILA III 22-23 (transliterated, .1 ]JE · GRA+F; the drawn sign is the "
            "syllabogram AB 46, not the fraction sign); GORILA V 213 files it under sign 46, rubric F (]46, KH 1.1); "
            "sign 46 has no rubric A", _YOUNGER_BOTH + " ('.1 | ]JE • | GRA+F {*582} | 70[', JE in the statement "
            "column)"),
    "KH50": (5, LACUNA + JE, "JE", "3/4", "GORILA III 74-75 (transliterated, both copies .2 ]-JE); GORILA V 213, sign "
             "46, rubric G (]-46, KH 50.2)", _YOUNGER_BOTH + " ('.2 | ]-JE | | 2', in the statement column)"),
    "KNZb4": (0, LACUNA + JU, "JU", "flour", "GORILA IV 75 (transliterated, both copies ]-JU · JA-SI · SI[, JU "
              "underdotted)", _YOUNGER_BOTH + " (']-JU • JA-SI • SI[', JU underlined)"),
}
_SITE_GLOSS = {"3/4": "the gloss '3/4' that the site gives a lone JE is the value of the fraction sign *732 (J and E)"}

TEXT = {
    "PEZg6": {"changes": ["R742-01"], "after_steps": ["A", "T", "G10"], "rule": "first_edition",
              "metadata": [_meta("PEZg6", "support", "Stone object", "Clay object"),
                           _meta("PEZg6", "context", "", "MMIII")]},
    "DRAZg1": {"changes": ["R742-02"], "after_steps": ["G10"], "rule": "first_edition",
               "metadata": [_meta("DRAZg1", "support", "Stone object", "Clay object"),
                            _meta("DRAZg1", "site", "", "Drama")]},
    "THEZg5": {"changes": ["R742-03"], "after_steps": [], "rule": "editors_later_article",
               "metadata": [_meta("THEZg5", "support", "Stone object", "Clay object")]},
    "LACHZa1": {"changes": ["R742-04"], "after_steps": ["G9", "G10"], "rule": "first_edition",
                "metadata": [_meta("LACHZa1", "site", "Larani", "Tel Lachish")]},
    "PEWs": {"changes": ["R742-05"], "after_steps": ["G3"], "rule": "younger_and_the_w_name",
             "metadata": [_meta("PEWs", "support", "Tablet", "Nodule")]},
    "PHWy42": {"changes": ["R742-06"], "after_steps": [], "rule": "younger_and_the_w_name",
               "metadata": [_meta("PHWy42", "support", "Tablet", "Nodule")]},
    "MAZb15": {"changes": ["R742-07"], "after_steps": [], "rule": "first_edition",
               "metadata": [_meta("MAZb15", "context", "", "MMIII")]},
    "PEWy5": {"changes": ["R742-08"], "after_steps": ["G3", "G5", "G10"], "rule": "chapters_of_the_volume",
              "metadata": [_meta("PEWy5", "context", "", "LMIB")]},
    "TROZg1": {"changes": ["R742-10"], "after_steps": [], "rule": "a_paper_and_younger",
               "metadata": [_meta("TROZg1", "support", "Stone object", "Clay object")]},
    "TROZg2": {"changes": ["R742-11"], "after_steps": [], "rule": "a_paper_and_younger",
               "metadata": [_meta("TROZg2", "support", "Stone object", "Clay object")]},
    "KYZg1": {"changes": ["R742-12"], "after_steps": ["G4"], "rule": "corpus_edition_and_younger",
              "metadata": [_meta("KYZg1", "support", "Stone object", "Clay object")]},
    "TYZg1": {"changes": ["R742-14"], "after_steps": [], "rule": "corpus_edition_and_younger",
              "metadata": [_meta("TYZg1", "support", "Stone object", "Clay object")]},
    "PETSWc": {"changes": ["R742-13"], "after_steps": [], "rule": "younger_alone",
               "metadata": [_meta("PETSWc", "site", "Petras", "Petsophas")]},
}
_AFTER = {"HT56a": [], "HT108": ["A", "T"], "HT113ter": [], "IOZa3": [], "KH1": [], "KH50": ["A", "T"], "KNZb4": []}
for _rid, (_i, _glyph, _label, _gloss, _gor, _you) in GLOSSES.items():
    _why = _SITE_GLOSS.get(_gloss, f"the site's gloss '{_gloss}' is the one it gives a lone {_label}")
    TEXT[_rid] = {"changes": ["R742-09"], "after_steps": _AFTER[_rid], "rule": "gloss_as_the_label",
                  "check": {"words": {_i: _glyph}, "transliteratedWords": {_i: _label}},
                  "edits": [("gloss_as_the_reading", TR, _i, [(_gloss,)], [(_label,)])],
                  "ref": f"{_gor}; {_you}; {_why}; R741-01 and R741-06 (LACH Za 1, THE Zb 5) made the same change; "
                         + _ANSWER3}

# ------------------------------------------------- the eleven broken lone signs (R741's NEW_LAYER_FACTS), and why
# record -> (token on R741's layer, the site's gloss, the ground of the decision (its class), whether the gloss
# changes, the quotations). The classes: HYPHEN_IN_BOTH, the six whose sources both print a hyphen against the bracket;
# SYLLABOGRAM_BEFORE_A_DIVIDER, KH 1; YOUNGER_LOGOGRAM_COLUMN_INDEX_UNDECIDED, the three where Younger's logogram column
# stands and GORILA's index class does not decide; PRINTED_APART_WORD_END_NAMED, ZA 20
_NO_A_73 = ("GORILA V 252-254 has no rubric A for sign 73, so GORILA's index knows no place where MI stands certainly "
            "alone, and the gloss 'liquid?' here rests on Younger's column alone")
LONE_SIGNS = {
    "HT56a": ("SA[", "flax", "HYPHEN_IN_BOTH", True, "both print SA-[, the hyphen against the bracket"),
    "HT108": ("JU[", "flour", "HYPHEN_IN_BOTH", True, "both print JU-[, in the word or statement column"),
    "HT113ter": ("]MI[", "liquid?", "HYPHEN_IN_BOTH", True, "both print ]-MI-[; GORILA V 252, rubric E (]-73-[)"),
    "IOZa3": ("AU[", "pig", "HYPHEN_IN_BOTH", True, "both print AU-[ after a divider, on a libation table"),
    "KH1": ("]JE", "3/4", "SYLLABOGRAM_BEFORE_A_DIVIDER", True, "the syllabogram AB 46 before a divider in both "
            "sources, in Younger's statement column; GORILA V 213's class F (]46, KH 1.1) does not decide; sign 46 has "
            "no rubric A; no source reads a fraction"),
    "KH50": ("]JE", "3/4", "HYPHEN_IN_BOTH", True, "both print ]-JE; GORILA V 213, rubric G (]-46, KH 50.2)"),
    "KNZb4": ("]JU", "flour", "HYPHEN_IN_BOTH", True, "both print ]-JU before a divider"),
    "HT135a": ("]MI", "liquid?", "YOUNGER_LOGOGRAM_COLUMN_INDEX_UNDECIDED", False,
               _YOUNGER_HT_BOTH + " sets it in his logogram column, before the numeral ('a.4 | | ]MI | 2', MI "
               "underlined); GORILA V 253 files it under F (]73, HT 135a.4), a class that by the key of V 138-139 "
               "does not decide (F : ]X; n. 3: 'Pourrait être G, mais aussi A'); " + _NO_A_73),
    "KH9": ("MI[", "liquid?", "YOUNGER_LOGOGRAM_COLUMN_INDEX_UNDECIDED", False,
            _YOUNGER_BOTH + " sets it in his logogram column ('.2 | | MI[', after FIC and the fractions); GORILA V 252 "
            "files it under C (73[, KH 9.2; C : X[), which does not decide; " + _NO_A_73),
    "ZA20": ("]MI[", "liquid?", "PRINTED_APART_WORD_END_NAMED", False,
             "both print it apart from the word: GORILA III 192-193 (transliterated, .2 SE[ ]MI[ ]4; the tabular copy "
             "sets ]MI[ in a column of its own, right of ]DU-RE-ZA-SE[), " + _YOUNGER_BOTH + " in his logogram column "
             "('.1-2 | ]DU-RE-ZA-SE-[ | ]MI['); and both name the word-end alternative ]DU-RE-ZA-SE-MI[: GORILA V 253 "
             "(an asterisked row, ]51-27-17-09-73[, *ZA 20.1-2) and Younger ('.1-2: ]DU-RE-ZA-SE-MI[ not "
             "impossible.'); GORILA V 252 files the lone sign under B (]73[, ZA 20.2); " + _NO_A_73),
    "HT23b": ("]MU[", "bovine", "YOUNGER_LOGOGRAM_COLUMN_INDEX_UNDECIDED", False,
              _YOUNGER_HT_BOTH + " sets it in his logogram column ('b.2 | | ]MU[', MU underlined); GORILA V 179 files "
              "it under B (]23[, HT 23b.2; B : ]X[), which does not decide, while MU's one entry under A [4], « "
              "logogramme », is KH 6.5"),
}
LONE_CLASSES = ("HYPHEN_IN_BOTH", "SYLLABOGRAM_BEFORE_A_DIVIDER", "YOUNGER_LOGOGRAM_COLUMN_INDEX_UNDECIDED",
                "PRINTED_APART_WORD_END_NAMED")

# ---------------------------------------------------------------------------------------- the open variant
OPEN_VARIANTS = {
    "KH50": [{
        "locus": "line .2 (token 6)",
        "baseline": "2 (the record's numeral after ]JE; Younger, in both states of his page: '.2 | ]-JE | | 2')",
        "alternative": "1 (GORILA III 74-75: one stroke after ]-JE in the normalised copy and in the drawing, 1 in "
                       "the tabular copy)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R742: GORILA III 74-75 (KH 50: the normalised copy has two strokes after ]-TA on .1 and one after "
                  "]-JE and one after QE-[·] on .2, and the drawing on p. 74 shows one stroke after the sign too; the "
                  "tabular copy, transliterated, .1 ]-TA 2, .2 ]-JE 1, .2 QE-[·] 1; read on the page's render for "
                  "R742) against Younger KH 50 in both states of his page ('.1 | ]-TA | | 2', '.2 | ]-JE | | 2', '.2 | "
                  "QE-[•] | | 1') and the record (2). The lead's decision of 2026-11-30 (an open variant; the numeral "
                  "does not change)",
    }],
}

# notes appended to inherited open variants (R740's form, 'R742: ...'): record -> [(locus, text)]. The layer has no
# form that settles a variant with the record's text standing (its 17 resolutions each record a step that wrote the
# reading), so the variant stays open (NOTES)
VARIANT_NOTES = {
    "PEWy5": [("tokens 0-1", " R742: the first edition, now read (Tsipopoulou and Hallager 1996, 38), prints the line "
                             "'1. A 302, A 307 1 A707.', the two signs apart (a comma between them), and calls them "
                             "'an "
                             "ideogram, a «transaction sign»': the baseline's two tokens, OLE | *307, are the "
                             "edition's; the alternative, OLE+*307, goes back to the site's own record, which wrote "
                             "the two glyphs as "
                             "one word (step G3's row: 'OLE-*307' -> 'OLE+*307'), and no edition and no scholar's "
                             "text has it. The variant stays open for want of "
                             "a form that settles a variant with the record's text standing")],
}
# what the first edition of the Petras inscriptions says of the date of its Linear A documents (for R712's C16 and
# R458's EARLY stratum, which takes Petras by site): (source, page, words)
PETRAS_DATES = (
    ("Tsipopoulou and Hallager 1996", "7", "The two tablets were found in a surface layer, while the remaining "
     "inscriptions were found in sealed LM IB deposits - a period to which the two tablets most likely also belong."),
    ("Tsipopoulou and Hallager 1996", "42", "The tablets most probably belong to the (early) LM IB destruction, while "
     "this is certainly the case with the inscribed pithos, although the pithos and its inscription may have been "
     "earlier."),
)

# ---------------------------------------------------------------------------------------- the scripts and the values
# the 28 scripts run on the layer that read support or context (recounted from the chain's scripts: readers_28()), and
# how they treat the values that step G11 writes, each with a fragment of its own code; TABLE_TESTS says what a
# fragment, read with the lines around it, must do to stand in its table
SEALING_CLASS = {
    "analysis/r458_diachronic_axis.py": "SEAL_KEYS = ('nodule', 'noduli', 'nodulus', 'sealing')",
    "analysis/r476_document_genre_typology.py": 'SEALING_SUPPORTS = {"nodule", "roundel", "sealing"}',
    "analysis/r522_calendar_temporal_test.py": 'SEALING_SUPPORTS = {"Nodule", "Roundel", "Sealing"}',
    "analysis/r538_orthographic_standardization.py": "if 'nodul' in sl or 'roundel' in sl or 'sealing' in sl",
    "analysis/r547_damage_survivorship_audit.py": '("Nodul" in d["support"] or "Roundel" in d["support"]',
    "analysis/r552_survivorship_corrected_economy.py": 'not ("Nodul" in d["support"] or "Roundel" in d["support"]',
}
_SUBSTR = 'or "Nodul" in sup or "Sealing" in sup'
ADMIN_NODULE = {
    "analysis/r459_total_hierarchy_arithmetic.py": _SUBSTR,
    "analysis/r478_admin_entry_template.py": _SUBSTR,
    "analysis/r479_livestock_gender_subsystem.py": 'admin = ("tablet", "nodule", "roundel", "sealing"',
    "analysis/r489_robustness_audit.py": _SUBSTR,
    "analysis/r507_fraction_value_tests.py": _SUBSTR,
    "analysis/r525_entry_ordering_conventions.py": _SUBSTR,
    "analysis/r527_arithmetic_error_typology.py": _SUBSTR,
    "analysis/r528_vowel_harmony_ocp.py": 'ADMIN_KEYS = ("tablet", "roundel", "nodule"',
    "analysis/r533_archive_flow_reconciliation.py": _SUBSTR,
    "analysis/r547_damage_survivorship_audit.py": _SUBSTR,
    "analysis/r552_survivorship_corrected_economy.py": _SUBSTR,
    "analysis/r555_khania_tablet_archive.py": _SUBSTR,
}
NODULE_OTHER = {
    "analysis/r397_gra_arithmetic_verification.py": "admin_supports = {'Tablet', 'Roundel', 'Nodulus', 'Noduli', "
                                                    "'Sealing'}",
    "analysis/r703_reading_leads_audit.py": 'if sup == "Nodule" and len(content) == 1',
}
# the scripts that class 'Stone object' as cult: the records that become 'Clay object' leave that class for the
# script's rest class ('Clay object' is named by none of the 28)
CULT_STONE_OBJECT = {
    "analysis/r458_diachronic_axis.py": "'stone object', 'clay vessel', 'metal object', 'architecture',",
    "analysis/r476_document_genre_typology.py": 'CULT_SUPPORTS = {"stone vessel", "clay vessel", "metal object", '
                                                '"stone object",',
    "analysis/r479_livestock_gender_subsystem.py": '"altar", "pithos", "plaster", "stone object", "stone cup",',
    "analysis/r528_vowel_harmony_ocp.py": '"stone object", "clay vessel", "metal object", "architecture",',
}
# the readers of context, and what each does with it
CONTEXT_READERS = {
    "analysis/r458_diachronic_axis.py": ("self.context = (rec.get('context') or '').strip() or '(none)'",
                                         "a cross-check of its early and late bins (EARLY_CTX holds MMIII, LATE_CTX "
                                         "LMIB)"),
    "analysis/r555_khania_tablet_archive.py": ('ctx_tab = Counter((data[k].get("context") or "(none)") for k in '
                                               'KH_TAB)',
                                               "counts the contexts of Khania's tablets and roundels; step G11 writes "
                                               "no context of a Khania record (KH 1 and KH 50, Khania tablets, change "
                                               "their glosses only)"),
    "analysis/r703_reading_leads_audit.py": ('meta = ",".join(x for x in [sup, r.get("context", ""), '
                                             'r.get("scribe", ""),',
                                             "prints it beside the support"),
}
# the scripts that class a record by the letter of its NAME (register_of: a W name is SEALING), for which the support
# field does nothing
NAME_CLASSERS = {
    "analysis/r559_formulaicity_index.py": 'if klass.startswith("W"):',
    "analysis/r572_coverage_v3.py": 'if klass.startswith("W"):',
}
# the readers of support or context that class a record by the series letter of its name (parse_id); NAME_CLASSERS are
# the two of them whose register_of puts a W name into SEALING
NAME_PARSERS = ("analysis/r555_khania_tablet_archive.py", "analysis/r559_formulaicity_index.py",
                "analysis/r564_target_309family.py", "analysis/r565_target_815family.py",
                "analysis/r567_target_whotags.py", "analysis/r572_coverage_v3.py")
# the scripts of the chain (R741's adoption's translated_words_readers: 46) whose own text reads the key 'site'
# (SITE_KEY), with a fragment of each and what it does with the field where its code was read for R742 ('not read'
# for the others); step G11 writes three sites: DRA Zg 1 '' -> 'Drama', LACH Za 1 'Larani' -> 'Tel Lachish', PETS Wc
# 'Petras' -> 'Petsophas'
SITE_KEY = re.compile(r"""\[\s*["']site["']\s*\]|\.get\(\s*["']site["']""")
_NOT_READ = "not read"
_SHORT = '"Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",'
_SHORT_DOES = ("a map of short site names, a label ('Petras' -> 'PE'; a site it does not name, as 'Petsophas', 'Drama' "
               "and 'Tel Lachish', is cut to its first letters)")
SITE_READERS = {
    "analysis/r397_gra_arithmetic_verification.py": ("site = val.get('site', '')", _NOT_READ),
    "analysis/r458_diachronic_axis.py": ("EARLY_SITES = {'Phaistos', 'Petras'}",
                                         "bins the records by site (period_of_site: EARLY = Phaistos and Petras, LATE "
                                         "= Haghia Triada, Zakros and Khania, any other site none); load() keeps the "
                                         "records that have no text, so PETS Wc leaves the EARLY group, whose record "
                                         "count, 'EARLY by site', supports and registers counted it (a roundel is "
                                         "ADMIN there); it has no text, so no token of the group moves; 'Drama', "
                                         "'Tel Lachish' and the values they replace are in no bin"),
    "analysis/r459_total_hierarchy_arithmetic.py": ('% (t["tablet"], data[t["tablet"]].get("site"),', _NOT_READ),
    "analysis/r476_document_genre_typology.py": ('"rid": rid, "site": (rec.get("site") or "").strip() or "(none)",',
                                                 _NOT_READ),
    "analysis/r478_admin_entry_template.py": (_SHORT, _SHORT_DOES),
    "analysis/r479_livestock_gender_subsystem.py": (_SHORT, _SHORT_DOES),
    "analysis/r485_predictive_validation.py": ('tablets.append(Tablet(tid, (rec.get("site") or "").strip(), genre, '
                                               'ents))', _NOT_READ),
    "analysis/r520_cross_document_linkage.py": (_SHORT, _SHORT_DOES),
    "analysis/r522_calendar_temporal_test.py": ('site_dist[(v.get("site") or "?").strip()] += 1', _NOT_READ),
    "analysis/r525_entry_ordering_conventions.py": (_SHORT, _SHORT_DOES),
    "analysis/r527_arithmetic_error_typology.py": ('"site": rec.get("site") or "?",', _NOT_READ),
    "analysis/r528_vowel_harmony_ocp.py": ('"gournia": "GO", "palaikastro": "PK", "petras": "PE", "pyrgos": "PY",',
                                           "a map of site labels ('petras' -> 'PE'; 'Petsophas', 'Drama' and 'Tel "
                                           "Lachish' -> 'OT', an empty site -> 'UNK')"),
    "analysis/r532_number_agreement_test.py": (_SHORT, _SHORT_DOES),
    "analysis/r533_archive_flow_reconciliation.py": ('site = rec.get("site", "")', _NOT_READ),
    "analysis/r538_orthographic_standardization.py": ("site = (r.get('site') or '').strip()", _NOT_READ),
    "analysis/r547_damage_survivorship_audit.py": ('return (rec.get("site") or "(none)") if isinstance(rec, dict) else '
                                                   '"(none)"', _NOT_READ),
    "analysis/r552_survivorship_corrected_economy.py": ('SITE_TO_ARCH = {"Haghia Triada": "HT", "Khania": "KH", '
                                                        '"Zakros": "ZA",',
                                                        "groups by archive site (HT, KH, ZA, PH, MA); 'Petras', "
                                                        "'Petsophas' and the other values fall to REST, before and "
                                                        "after"),
    "analysis/r555_khania_tablet_archive.py": ('if (r.get("site") or "") == "Khania" or k.startswith("KH")])',
                                               _NOT_READ),
    "analysis/r558_kiro_debtor_prosopography.py": ('site_count[rec.get("site") or "?"] += n_here', _NOT_READ),
    "analysis/r559_formulaicity_index.py": ('SITE[rid] = (rec.get("site") or "").strip() or "(none)"', _NOT_READ),
    "analysis/r564_target_309family.py": ('site=rec.get("site") or "?",', _NOT_READ),
    "analysis/r565_target_815family.py": ('site=rec.get("site") or "?",', _NOT_READ),
    "analysis/r567_target_whotags.py": ('site=rec.get("site") or "?",', _NOT_READ),
    "analysis/r572_coverage_v3.py": ('return {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",',
                                     "site_grp groups by site (HT, KH, ZA, PH); 'Petras', 'Petsophas' and the other "
                                     "values fall to REST, before and after"),
    "analysis/r687_grid_consistency_minimal_pairs.py": ('sites[t].add(rec.get("site", ""))', _NOT_READ),
    "analysis/r698_document_conditioned_variation.py": ('a["sites"].add(rec.get("site", ""))', _NOT_READ),
    "analysis/r703_reading_leads_audit.py": ('by_site[r.get("site", "")].append(k)', _NOT_READ),
}
TABLE_TESTS = {          # table -> (what the fragment itself must match, what the lines around it must match)
    "SEALING_CLASS": (r"(?i)nodul", r"(?i)seal"),
    "ADMIN_NODULE": (r"(?i)nodul", r"(?i)admin|tablet"),
    "NODULE_OTHER": (r"(?i)nodul", r"(?i)admin|nodule"),
    "CULT_STONE_OBJECT": (r"stone object", r"(?i)cult"),
    "CONTEXT_READERS": (r"context", r"context"),
    "NAME_CLASSERS": (r'startswith\("W"\)', r"def register_of"),
}
NODULE_IN_CODE = re.compile(r"""["'][Nn]odul""")
SUPPORT_CONTEXT = _R741.SUPPORT_CONTEXT          # R741's test of a reader of support or context, by its own text
_N_SEAL, _N_ADMIN = len(SEALING_CLASS), len(ADMIN_NODULE)


def _names(paths) -> str:
    return ", ".join("R" + p.split("/r", 1)[1][:3] for p in sorted(paths))


_SCRIPTS_CLAUSE = (
    f"of the 28 scripts run on the layer that read the field support or context (recounted in R742), "
    f"{_N_SEAL} put 'Nodule' into a class of sealing supports (R458's SEAL, R476's and R522's SEALING_SUPPORTS and "
    "R538's SEALING; R547 and R552 set nodules, roundels and sealings apart together as sealing-class supports in a "
    f"count) and {_N_ADMIN} admit a nodule in their test of an administrative support ({_names(ADMIN_NODULE)}), R547 "
    "and R552 among both; two more (R559, R572) class a record as SEALING by the letter W of its name, whatever its "
    "support; this object bears no seal impression")

# ---------------------------------------------------------------------------------------- flags replaced in place
_OLD_WY = _R741.FLAGS_REPLACED["PEWy5"][0][1]
_OLD_ZG = _R741.FLAGS["PEZg5"][0]


def _swap(text: str, old: str, new: str) -> str:
    """`text` with `old` replaced by `new`; `old` must occur in `text` exactly once (the table is built, not typed)."""
    if text.count(old) != 1:
        raise AssertionError(f"a flag's text to rebuild holds {old[:60]!r}... {text.count(old)} times")
    return text.replace(old, new, 1)


def _swaps(text: str, pairs: list) -> str:
    for old, new in pairs:
        text = _swap(text, old, new)
    return text


_FIELDS_CHANGED = ("step G11 changes fifteen fields in thirteen records: the ten fields in the eight items that R741's "
             "question 3 named and the user's "
             "answer 3 ordered (R742-01 to R742-08) and five that the round's independent review found with a source "
             "read in this round (R742-10 to R742-14); four of the fifteen were empty and are filled")
_WY_NEW = _swaps(_OLD_WY, [
    ("(Younger, both states: 'Room K, magazine (LM IB context)')",
     "(Younger, both states: 'Room K, magazine (LM IB context)'; " + _MAVROUDI + ", 227: 'the doorless Room K, where "
     "fragments of three pithoi and a nodulus with four signs of Linear A were discovered', a room of House II.1, and "
     "'a nodulus'; " + _HALLAGER_NODULUS + ")"),
    ("SAMWe4); PE Ws and PH Wy 42 keep 'Tablet'.",
     "SAMWe4), and since step G11 of the other two, PE Ws and PH Wy 42 (R742-05, R742-06), so that no record whose "
     "name has a W class has 'Tablet'."),
    ("the scripts that read the field take 'Nodule' for a sealing, and this object bears no seal impression.",
     _SCRIPTS_CLAUSE + " (R742's recount, which replaces R741's clause that the scripts that read the field take "
     "'Nodule' for a sealing)."),
    ("the other records whose support or site this round's sources contradict are not changed (R741's note of leads)",
     "R741 changed no other record's support or site; " + _FIELDS_CHANGED),
    ("The record's context field is empty, and R741 does not carry over PEZg5's LMIB",
     "R741 did not carry over PEZg5's LMIB; since step G11 (R742-08) this record's context is LMIB (Hallager 2012, "
     "267; Mavroudi 2012, 227; Younger), and the find place, House II.1, Room K, is not written in a field ("
     + _FIND_PLACES + "). " + _STRIKE),
])
_WY_NEW = _swaps(_WY_NEW, [
    ("by the list's note 39 the name is the first edition's or a Rapport's, and the first edition is not held.",
     "by the list's note 39 the name is the first edition's or a Rapport's, and the first edition, read since, has "
     "it: its entry is headed 'PE Wy 5' (" + _SMEA + ", 38), with n. 23, 'The designation Wy has been given to "
     "miscellaneous inscribed Linear A documents': the name under which R741 put the text is the first edition's, "
     "and PE Zg 5 is Younger's number of 2019 alone."),
    ("where OLE and 307 are underlined, his mark of doubt; no edition of the text is held.",
     "where OLE and 307 are underlined, his mark of doubt. The first edition reads '1. A 302, A 307 1 A707.' (38), "
     "with a dot under every digit of the three sign numbers and under the numeral (each of the four given as "
     "doubtful), and calls it 'an ideogram, a «transaction sign», number and fractional sign', A 302 'the ideogram "
     "for olive oil' (39): the record's OLE | *307 | 1 | ¹⁄₂, the two first signs apart (a comma between them); A "
     "707 is the glyph LINEAR A SIGN A707 J, whose label in the layer is ¹⁄₂. The edition names four elements "
     "there, three signs and a numeral (its 'Table of Linear A signs used on the Petras inscriptions', fig. 17, "
     "44-45, gives PE Wy 5 the three, A 302, A 307 and A 707), and has 'Lump of clay with three signs' on p. 18; "
     "'four signs' is Mavroudi 2012's phrase (227) and the layer's four tokens."),
    ("So this record's support is 'Nodule' since step G10 (R741-07),",
     "The first edition has 'Nodulus? Almost completely preserved clay lump of rough / irregular dome shape' (38), 'a "
     "possible inscribed nodulus' (7), '«nodulus(?)»' (39) and, plain, 'Fig. 8 – House II. Plan of Room K where "
     "the nodulus was found.' (21), and no seal impression on what is preserved ('Such an "
     "impression may, of course, have been made on the missing part of the «nodulus(?)», although we do not "
     "consider this likely', 39); the edition's closing has 'documents like nodules and or roundels – in other "
     "words documents with seal impressions' as 'conspicuously absent from the site of Petras' (46), without naming "
     "this piece, and an addendum on the same page reports 'parts of a hieroglyphic archive', 'dated to the end of "
     "the Protopalatial period', found at Petras in 1996, among them 'two door/chest sealings, three two-hole "
     "hanging nodules and nine direct sealings'; Hallager 2012's and Mavroudi 2012's words are the later "
     "statements. So this "
     "record's support is 'Nodule' since step G10 (R741-07),"),
    ("Hallager's word has a query, 'nodulus(?)', which the field cannot carry, and the first edition is not held;",
     "Hallager's word has a query, 'nodulus(?)', as the first edition's has ('Nodulus?'), which the field cannot "
     "carry;"),
    ("267; Mavroudi 2012, 227; Younger), and the find place, House II.1, Room K, is not written in a field (",
     "267; Mavroudi 2012, 227; Younger; the first edition, 18), and the find place, House II.1, Room K (the first "
     "edition, 18, under 'From House II': 'It came to light in Room K, the magazine (figs. 1 and 8), together with "
     "the pithoi and the pithoid vases'), is not written in a field ("),
])
_ZG_NEW = _swap(
    _OLD_ZG, "its support, 'Stone object', is the site's value for 19 of the 26 records whose own name has Zg, and for "
             "no other record, and is not what Hallager says of the object ('an inscribed nodulus(?) without seal "
             "impression') (left as the site has it: R741 changes the support only of the record that holds the text)",
    "its support, 'Stone object', is the site's value, which the layer keeps for 12 of the 26 records whose own name "
    "has Zg (19 until step G11, which gives PE Zg 6, DRA Zg 1, THE Zg 5, TRO Zg 1, TRO Zg 2, KY Zg 1 and TY Zg 1 the "
    "support 'Clay object': R742-01 to R742-03, R742-10 to R742-12, R742-14) and for no other record, and is not what "
    "Hallager says of "
    "the object ('an inscribed nodulus(?) without seal impression') (left as the site has it: R741 changed the support "
    "only of the record that holds the text, and step G11 leaves this emptied duplicate's fields as they are, as "
    "R734's emptied duplicates keep theirs; PEWy5's context is LMIB since step G11, R742-08)")
_ZG_NEW = _swaps(_ZG_NEW, [
    ("and Del Freo and Zurbach 2011, 90, list the document as PE Wy 5.",
     "and Del Freo and Zurbach 2011, 90, list the document as PE Wy 5, as the first edition has it (" + _SMEA
     + ", 38: the entry 'PE Wy 5', with n. 23 on the designation Wy): PE Zg 5 is Younger's number of 2019 alone."),
    ("and is not what Hallager says of the object ('an inscribed nodulus(?) without seal impression')",
     "and is not what Hallager says of the object ('an inscribed nodulus(?) without seal impression') nor what the "
     "first edition says ('Nodulus? Almost completely preserved clay lump', 38)"),
])
_OLD_PK = _R740.FLAGS["PKZg22"][0]
_PK_NEW = _OLD_PK + (". Its support, 'Stone object', is the site's value and is right for neither object: Schoep's "
                     "Wy 22 is part of a pierced clay disc, and Younger's is 'probably the same pithos handle as PK Zb "
                     "24' (whose support is 'Clay vessel'); it is left until it is settled which object the record "
                     "is. " + _STRIKE)
_R734 = _load_mod("r734_for_r742_flags", "analysis/r734_corrigenda_duplicates_errata.py")   # pinned; read only
_OLD_PE2 = _R734.FLAGS["PE2"][0]
_PE2_NEW = _swap(_OLD_PE2, "and the first edition is not held (decision Q4 A)",
                 "and the first edition (Tsipopoulou and Hallager 1996, 30-31), held since R742, has not been read for "
                 "this text (decision Q4 A)")
FLAGS_REPLACED = {"PEWy5": [(_OLD_WY, _WY_NEW)], "PEZg5": [(_OLD_ZG, _ZG_NEW)], "PKZg22": [(_OLD_PK, _PK_NEW)],
                  "PE2": [(_OLD_PE2, _PE2_NEW)]}

# ---------------------------------------------------------------------------------------- new flags
_ED_CONTEXT = (_SMEA + ", 18: 'It came to light in Room K, the magazine (figs. 1 and 8), "
               "together with the pithoi and the pithoid vases. A fire from the kitchen area may have baked the "
               "«nodulus», which might therefore be dated to the LM IB period'; 7: 'the remaining inscriptions were "
               "found in sealed LM IB deposits'; and 42, after the medallion: 'we have no definite proof that it also "
               "belonged to this period. The same holds true for the two isolated inscriptions from House II': the "
               "context is the find's")
_KEPT_END = "The place was examined in R742 and the gloss left as the site has it. " + _STRIKE
FLAGS = {
    "PEZg6": [
        "support_changed: the site's support 'Stone object' is not what any source at hand says. The first edition, "
        + _HALLAGER + ", 267: 'PE Zg 6 is a terracotta rod with Linear A inscriptions'; the object 'differs, in so "
        "many respects, from all other documents inscribed on clay that we felt it necessary to suggest a Zg "
        "designation and to label it \"terracotta rod\" instead of tablet or bar. The shape is different.' (265: 'a "
        "unique clay rod'). " + _DFZ + ", 91 n. 75, find that classification 'peu convaincante' and write 'nous "
        "préférons considérer ce document comme une tablette'; the last state of Younger's page has 'PE 6, folded "
        "half, page tablet (Del Freo & Zurbach 2011, p. 91; Hallager 2012, p. 267-269, fig. 3, \"terracotta rod\")'; "
        "and the excavator, " + _TSIPOPOULOU + ", calls the object a tablet. Hallager has clay; the list, Younger "
        "and the excavator name a tablet without its material; none has stone. Since step G11 (R742-01) the support "
        "is 'Clay object', a new value of the field, formed as its 'Stone object', 'Metal object' and 'ivory object' "
        "are: it takes the material from the edition (terracotta) and takes no side between a rod (the edition) and a "
        "tablet (the list, Younger's last state and the excavator); a tablet is of clay as well. " + _STRIKE,
        "context_changed: the site's context is empty; since step G11 (R742-01) it is MMIII, a value of the field: "
        + _HALLAGER + ", 267 ('The rod was discovered in the only pure MM III deposit from Petras excavated to date, "
        "in a refuse pit in Sector III') and 269 ('PE Zg 6 is dated to MM III'); the deposit is secondary by the "
        "excavator, " + _TSIPOPOULOU + ". The find place is not written in a field (" + _FIND_PLACES + "): a refuse "
        "pit in Sector III by the edition; in the discussion printed after it, 274, Tsipopoulou says 'It was not a "
        "pit, it was a basement room filled with this deposit which was homogeneous, MM III'; Younger's page of 2019 "
        "has 'found in House II'. " + _STRIKE,
    ],
    "DRAZg1": [
        "support_changed: the site's support 'Stone object' is not what the first edition says, Fol and Schmitt 2000, "
        "the record's own link (papers/DRAZg1.pdf): 'a pierced clay reel with irregular ends' (56), 'which was "
        "completely preserved and in all probability was worn on a necklace' (57). Since step G11 (R742-02) the "
        "support is 'Clay object', a new value of the field (as at PE Zg 6 and THE Zg 5). The field has no value for a "
        "reel, and what the object was for the edition gives as probable only. " + _STRIKE,
        "site_changed: the site's value of the field site is empty; since step G11 (R742-02) it is 'Drama', a new "
        "value of the field: Fol and Schmitt 2000, 56 ('During the excavations at Drama, district of Yambol (SE "
        "Bulgaria) in 1996 there was uncovered a clay reel'; the reel was uncovered in the area of 'Construction B', a "
        "sanctuary, at the site that p. 57 and the figures' captions call Drama-Kajrjaka), and the heading DRAMA in "
        "the last state of Younger's page. The layer names a find place outside Crete by the place, as Tel Haror, Troy "
        "and Samothrace. The context stays empty: 'The reel cannot be dated with certainty' (57: Late Helladic IIIB/C "
        "by analogy, or earlier; from a deposit, in a secondary location). " + _STRIKE,
    ],
    "THEZg5": [
        "support_changed: the site's support 'Stone object' is not what the editor's later article says, Michailidou "
        "2000-2001 (Minos 35-36), 9-10: 'To the secure examples of Linear A from Thera may be added a text incised "
        "after firing, but not marking a vase: the sherd inv. no. 2839 was a genuine ostrakon, which was found stored "
        "along with the earlier finds without any indication of its provenance (PLATE III A). This is the only true "
        "ostrakon known to date from the Bronze Age in the Aegean' (pl. III A: 'Sherd Inv. no. 2839 with THE Zb 5'); "
        "Younger, in both states of his page: 'THE Zb 5 (...), ostracon from Akrotiri; inscription made after "
        "firing'; " + _THE_FIRST + ". Since step G11 (R742-03) the support is 'Clay object': a potsherd inscribed as "
        "an ostrakon, not as a vase's mark, which neither 'Clay vessel' nor 'Graffito' (the layer's three records "
        "named Zd) says; the field has no value for an ostrakon. The context stays empty ('without any indication of "
        "its provenance'). The record's name: Michailidou and Younger call the ostrakon THE Zb 5 (R741's flag on the "
        "record THEZb5 says how the names fall). " + _STRIKE,
    ],
    "LACHZa1": [
        "site_changed: the site's value of the field site, 'Larani', is not where the object was found. The first "
        "edition, Finkelberg, Uchitel and Ussishkin 1996 (papers/LACHZa1.pdf), 195: 'The vessel fragment bearing the "
        "inscription (Reg. No. 70574/50) was discovered in the 1987 excavation season at Tel Lachish'; the last state "
        "of Younger's page files it under the heading 'LACHISH, ISRAEL', and LARANI, 'a village about 6 km SE of Ayia "
        "Varvara', is his next heading. Since step G11 (R742-04) the site is 'Tel Lachish', a new value of the field, "
        "written as the layer writes 'Tel Haror'. The other record with 'Larani', LAZb1(bis), keeps it (GORILA IV 85, "
        "'4. LARANI'; LA Zb 1, 86-87, 'Coll. Métaxas. Frag. de pithos.'). The context stays empty (Level VI; the "
        "inscription 'tentatively dates to the earlier part of the 12th century B.C.E.', 195). " + _STRIKE,
    ],
    "PEWs": [
        "support_changed: the site's support 'Tablet' has no source. The one source that names the document is "
        "Younger's page: 'PE Ws (HM)' in 2019, 'PE Ws, nodule unspecified (HM)' in its last state (" + _LAST_MISC
        + "); no edition is cited, and no edition of this document is known: the first edition of the Petras "
        "inscriptions does not have it, and R731's 'first edition not consulted', on this record's variant, supposes "
        "one that is not known. The "
        "phrase 'nodule unspecified' stands on the same page at PE Zc <4> too, which is a painted sherd (the first "
        "edition, 18: 'PE Zc 4. Sherd with two painted signs, from the shoulder of a closed vase'; Hallager 2012, "
        "267: 'an inscription painted on a closed vessel'; the layer's PEZc4 has 'Inked inscription'): where it can "
        "be checked, the phrase is loose. The record's name has the class W, but the one list of classes read for "
        "this round, " + _YOUNGER_LIST + ", has no class Ws (the first edition of the Petras inscriptions glosses "
        "the class Wy otherwise, n. 23: see PH Wy 42's flag). Since step G11 (R742-05) the support is 'Nodule', on the "
                                         "class W of the name "
        "and Younger's phrase together; the alternative was to leave the site's 'Tablet', which no source has, under "
        "a flag. What the sources do not settle: what the document is. It is in none of the rows for Petras of " + _DFZ
        + " (90-91: PE 1, PE 2, PE Zb 3, PE Zc <4>, PE Wy 5, PE <6>, PE Zb 7, PE Zb 8), nor among the inscriptions "
        "that " + _HALLAGER + " counts (267: 'The first five Linear A inscriptions from Petras', and the three that he "
        "publishes), nor among " + _SIX + ": its identity, its edition and whether it is from Petras are not "
        "established. The first edition's closing has nodules and roundels, 'documents with seal impressions', as "
        "'conspicuously absent from the site of Petras' (46); its addendum reports 'parts of a hieroglyphic "
        "archive' found there in 1996, with 'three two-hole hanging nodules and nine direct sealings'. " + _STRIKE,
    ],
    "PHWy42": [
        "support_changed: the site's support 'Tablet' has no source. The record's name is Younger's, in both states of "
        "his page: 'PH Wy 42, formerly PH Wc 42 (HM 1531; reclassified by Hallager 1996: 2, p. 7) (GORILA II: 95) "
        "(Vano 25, MM II context)'; GORILA II 95 has it among the roundels (the running head 'PHAISTOS - RONDELLES', "
        "PH Wc 42, HM 1531). " + _YOUNGER_LIST + ": it names this piece among the nodules, and 'Nodule' is taken "
        "from that list alone. Two of the papers held speak of the class Wy after Hallager's 'Nomenclature of "
        "administrative Linear A documents': the first edition of the Petras inscriptions (Tsipopoulou and "
        "Hallager 1996, 38 n. 23: 'The designation Wy has been given to miscellaneous inscribed Linear A "
        "documents'), which names no kind of object, and Schoep 1998 (BSA 93, 266 n. 92, papers/PKZb24.pdf), who "
        "names this piece: 'Some other awkward documents, previously classified as roundels, have now also been "
        "brought into separate categories (e.g. Ph Wc 47 as Zb 47, Ph Wc 42 as Wy 42)'. GORILA II has a roundel; "
        "what Hallager 1996 calls the piece is not known. 'Tablet' has no source in any of them, which is why the "
        "field changes: whichever of the "
        "sources' kinds the piece is, it is no tablet. Since step G11 (R742-06) the support is 'Nodule'. What runs "
        "against the layer's other values: PH Wg 45, of the same reclassification "
        "on the same page of Younger's, is a 'miscellaneous \"roundel\"' by the same list and PH Wc 45 in GORILA II 96 "
        "(HM 1535), and has 'Nodule' from the site's later data (step M); KN Wy 43, the record KNWc43, keeps "
        "'Roundel', and " + _DFZ + ", 88, give as its edition Minoan Roundel II, 169 under the name KN Wc 43 and refer "
        "the change from Wc to Wy to the Rapport 1991-1995, 424 (n. 56). Neither is changed: Hallager 1996 and the "
        "Rapport are not held. What the sources do not "
        "settle: what Hallager 1996 calls the object, and GORILA's roundel against the class Wy; 'Roundel' would "
        "follow GORILA II. The context, MMII, is Younger's and stays. " + _STRIKE,
    ],
    "MAZb15": [
        "context_changed: the site's context is empty; since step G11 (R742-07) it is MMIII: the first edition, Pelon "
        "1995 (BCH 119), 585, dates the sherd, from the widening of the sounding S 6 by the palace's East magazines, "
        "whose layers 'contenaient de la céramique MM III pour l'essentiel': 'dépourvu de toute origine "
        "stratigraphique précise, mais à placer sans aucun doute dans le courant du MM III' (n. 55: the observation "
        "published in 1990 of 'céramique mélangée (du MA au MR)' 'ne correspond pas exactement à l'examen de cette "
        "même céramique fait en 1995'). The date rests on the sherd and the sounding, not on a stratum, which the "
        "field cannot say; the find place is not written in a field. " + _STRIKE,
    ],
    "PEWy5": [
        "context_changed: the record's context was empty (the site's; R741 did not carry over PEZg5's LMIB); since "
        "step G11 (R742-08) it is LMIB: " + _HALLAGER + ", 267 ('The nodulus(?) and the inscribed sherd were found in "
        "LM IB contexts in House II.1'), " + _MAVROUDI + ", 227 ('Together with the doorless Room K, where fragments "
        "of three pithoi and a nodulus with four signs of Linear A were discovered', n. 20: 'Tsipopoulou & Hallager "
        "1996, figs. 8, 15'), and Younger in both states of his page ('Room K, magazine (LM IB context)'). Mavroudi "
        "puts Room K in House II.1, which no source read for R741 did; she writes 'a nodulus', and " + _HALLAGER_NODULUS
        + ". The find place, House II.1, Room K, is not written in a field. " + _ED_CONTEXT + ". " + _STRIKE,
        "attribution_disputed: at the entry the first editors give the incisions as an inscription with doubt: 'Top "
        "incised with probably an inscription in Linear A'; 'The inscription, if correctly interpreted as such, "
        "consists of an ideogram, a «transaction sign», number and fractional sign'; a dot under every digit of the "
        "three sign numbers and under the numeral of their transcription; 'We are not happy about this inscription, "
        "but the incisions taken one by one may be read as Linear A signs' (" + _SMEA + ", 38). They conclude for "
        "it, on a ground that they give: 'Whatever the correct interpretation an inscribed clay lump found in a "
        "store room is not without parallels and seen in this light the incisions on PE Wy 5 do make sense "
        "interpreted a Linear A inscription – although not done by a «master scribe»' (39). Their later pages do "
        "not keep the doubt up: p. 42 has 'the two isolated inscriptions from House II', of which this is one; "
        "their 'Table of Linear A signs used on the Petras inscriptions' (fig. 17, "
        "44-45) enters three signs for it; and their discussion uses the inscription without reserve: 'Another "
        "interesting find – recalling that of the medallion – is PE Wy 5 which also turned up in a store room with "
        "an inscription indicating that olive oil is involved. Here there seems, as in quartier Mu, to be a direct "
        "connection between the minor documents and the contents of a store room.' (43). Their opening has 'a "
        "possible inscribed nodulus (PE Wy 5)' as the last of the 'Five inscriptions in Linear A' (7). The doubt "
        "is the first "
        "editors' own, at the entry; no other source held doubts the document: Del Freo and Zurbach 2011, 90, list "
        "it without their mark of doubt (it is not among the twenty rows marked 'Documents douteux' that R740's "
        "table of the list holds), and Younger keeps it and underlines two of its signs. So this flag differs from "
        "the kind's other flags, which rest on a doubt from outside the edition (fifteen on the list's mark "
        "'Documents douteux', two on another script, one on a drawing read as writing). The record's text is not "
        "changed; the layer's texts carry no underdots. " + _STRIKE_ED,
    ],
    "TROZg1": [
        "support_changed: no source held says of the two whorls that they are of stone. The site's value is "
        + _ZG_GLOSS + ". " + _TRO_MATERIAL + _YOUNGER_TRO[1] + ". " + _TRO_LIST + ". The edition, Godart 1994, is not "
        "held. Since step G11 (R742-10) the support is 'Clay object', as at PE Zg 6, DRA Zg 1 and THE Zg 5: an "
        "explicit statement of the two objects' material taken against a gloss of their class; the field has no value "
        "for a spindle whorl. Found by the round's independent review. " + _STRIKE,
    ],
    "TROZg2": [
        "support_changed: no source held says of the two whorls that they are of stone. The site's value is "
        + _ZG_GLOSS + ". " + _TRO_MATERIAL + _YOUNGER_TRO[2] + ". " + _TRO_LIST + ". The edition, Godart 1994, is not "
        "held. Since step G11 (R742-11) the support is 'Clay object', as at TRO Zg 1: an explicit statement of the "
        "two objects' material taken against a gloss of their class; the field has no value for a spindle whorl. "
        "Found by the round's independent review. " + _STRIKE,
    ],
    "KYZg1": [
        "support_changed: the site's support 'Stone object' is not what the sources say: " + _KY_GORILA + ", a clay "
        "weight; " + _KY_YOUNGER + ". Since step G11 (R742-12) the support is 'Clay object'. 'Peson' is a weight; "
        "whether a loom weight, the two sources do not say, so the record does not take 'Loom weight' (THE Zg 15's "
        "value). The context, LMIA, is the site's and stays (Younger: MM IIIB-LM IA). The record's image link opens "
        "GORILA IV 165, one page before. The contradiction was found by the round's independent review; the page was "
        "read for R732 too (this record's row of step G4: 'a clay weight'), and 'Stone object' stayed in the record "
        "beside that row. "
        + _STRIKE,
    ],
    "TYZg1": [
        "support_changed: the site's support 'Stone object' is not what the sources say: " + _TY_GORILA + ", a clay "
        "statuette; " + _TY_YOUNGER + ". Since step G11 (R742-14) the support is 'Clay object', as at KY Zg 1, on the "
        "same two sources. The context, LMI, and the site, 'Tylissos', are the site's and stay (Younger: 'West "
        "Building, LM I context'). The record's image link opens GORILA IV 169, one page before. Found by the round's "
        "independent review. " + _STRIKE_TY,
    ],
    "PETSWc": [
        "site_changed: the site's value of the field site, 'Petras', has no source. " + _PETS_YOUNGER + ", and the "
        "record's name has PETS, not PE. Since step G11 (R742-13) the site is 'Petsophas', a new value of the field, "
        "on Younger alone; no edition is held or cited (unpublished by his page). The record has no text. " + _PK_PETS
        + ". Found by the round's independent review. " + _STRIKE,
    ],
    "PEZb": [
        "concordance_uncertain: the record cannot be matched to a document of Del Freo and Zurbach's list, of "
        "Hallager's count or of the first edition of the Petras inscriptions. It is known from Younger's page alone: "
        "'PE Zb (HM) (sherd)', ']A-NU[', in both "
        "states of his page (2019 and " + _LAST_MISC + "), with no edition cited; it is in none of the rows for Petras "
        "of " + _DFZ + " (90-91), nor among the inscriptions that " + _HALLAGER + " counts (267), nor among " + _SIX
        + ", as PE Ws: its "
        "identity and its edition are not established, and its text is Younger's. Its text and fields are not "
        "changed. Found by the round's independent review. " + _STRIKE,
    ],
    "HT135a": [
        "site_gloss_kept: token 14, ]MI, keeps the site's gloss 'liquid?'. GORILA V 253 files it under sign 73, rubric "
        "F (]73, HT 135a.4), a class that by the key of V 138-139 does not decide (F : ]X; n. 3: 'Pourrait être G, "
        "mais aussi A'); GORILA V 252-254 has no rubric A for sign 73. GORILA I 230-231 prints it with a dot under "
        "the sign and no hyphen (the normalised copy .4 ]MI and the numeral 2, where .2 of the same text begins with "
        "]-; the tabular copy sets ]MI, dotted, right of the sign-groups of .1-.3, and 2 in the number column). "
        + _YOUNGER_HT_BOTH + " sets it in his logogram column, before the numeral ('a.4 | | ]MI | 2', MI "
        "underlined). The gloss rests on Younger's column alone. " + _KEPT_END,
    ],
    "KH9": [
        "site_gloss_kept: token 9, MI[, keeps the site's gloss 'liquid?'. GORILA V 252 files it under sign 73, rubric "
        "C (73[, KH 9.2), which does not decide; GORILA V 252-254 has no rubric A for sign 73. GORILA III 34-35 "
        "prints the bracket against the sign, with no hyphen (the normalised copy .2: after a fraction, the "
        "star-shaped "
        "sign and two fractions, MI[; the tabular copy sets MI[ on a row of its own, between the column of the "
        "sign-groups and "
        "that of the star-shaped sign). " + _YOUNGER_BOTH + " sets it in his logogram column ('.2 | | MI[', after FIC "
        "and the fractions). The gloss rests on Younger's column alone. " + _KEPT_END,
    ],
    "ZA20": [
        "site_gloss_kept: token 3, ]MI[, keeps the site's gloss 'liquid?'. GORILA III 192-193 prints it apart from the "
        "word (transliterated, .2 SE[ ]MI[ ]4; the tabular copy sets ]MI[ in a column of its own), and GORILA V 252 "
        "files it under sign 73, rubric B (]73[, ZA 20.2), which does not decide; GORILA V 252-254 has no rubric A "
        "for sign 73. " + _YOUNGER_BOTH + " sets it in his logogram column ('.1-2 | ]DU-RE-ZA-SE-[ | ]MI['). Both "
        "name the word-end alternative ]DU-RE-ZA-SE-MI[ (GORILA V 253, an asterisked row, *ZA 20.1-2; Younger: "
        "'not impossible'). " + _KEPT_END,
    ],
    "HT23b": [
        "site_gloss_kept: token 10, ]MU[, keeps the site's gloss 'bovine'. GORILA V 179 files it under sign 23, "
        "rubric B (]23[, HT 23b.2), which does not decide; MU's one entry under A [4], « logogramme », is KH 6.5. "
        "GORILA I 40-41 prints the sign alone between two breaks, with a dot under it and no hyphen (the normalised "
        "copy .2, transliterated: a ligature, [ ]MU[, and two more ligatures, each after ]; the tabular copy sets "
        "]MU[, dotted, "
        "on a row of its own, between the column of the sign-groups and that of the ligatures; the drawing, 40, shows "
        "the surface there worn). " + _YOUNGER_HT_BOTH + " sets it in his logogram column ('b.2 | | ]MU[', MU "
        "underlined). " + _KEPT_END,
    ],
}
FIELD_FLAG_KINDS = ("support_changed", "site_changed", "context_changed")
OTHER_FLAG_KINDS = ("site_gloss_kept", "concordance_uncertain", "attribution_disputed")
STRIKES = (_STRIKE, _STRIKE_ED, _STRIKE_TY)                  # the endings of R742's flags: whose decision, and when
FLAG_KINDS = FIELD_FLAG_KINDS + OTHER_FLAG_KINDS

# ---------------------------------------------------------------------------------------- the counts the texts state
# about the new layer (main() and the tests assert them)
NEW_FACTS = {
    "clay_object": ["DRAZg1", "KYZg1", "PEZg6", "THEZg5", "TROZg1", "TROZg2", "TYZg1"], "drama": ["DRAZg1"],
    "tel_lachish": ["LACHZa1"], "petsophas": ["PETSWc"], "larani": ["LAZb1(bis)"], "zg_records": 26,
    "zg_stone_object": 12, "stone_object_not_zg": 0, "w_class_tablets": [], "empty_site": ["ANZb1", "INZb1"],
    "w_class_supports": {"Wa": {"Nodule": 886}, "Wb": {"Sealing": 12}, "Wc": {"Roundel": 150}, "Wd": {"Nodule": 2},
                         "We": {"Nodule": 1, "Roundel": 1}, "Wg": {"Nodule": 1}, "Ws": {"Nodule": 1},
                         "Wy": {"Nodule": 2}},
    "findspot_sites": ["Haghia Triada", "Malia"],
    "lone_signs_with_site_gloss": ["HT135a", "HT23b", "KH9", "ZA20"],
    "zg_stone_object_other_than_pezg5_pkzg22": ["ARGZg1", "ARMZg1", "CRZg3", "CRZg4", "HSZg1", "HTZg163", "KNZg55",
                                                "KNZg<21>", "MYZg1", "SIZg1"],
}

# The round's local inputs (LINA_R742_INPUTS): the site's papers that R742 read, as the upstream intake holds them;
# never committed. The other sources are earlier rounds' inputs (NOTES).
INPUT_PINS = {
    "papers/GORILA-Vol1.pdf": "89a38b7174893b47cf250d89f9b10bab556170d367653c44389dc6966c9b01e4",
    "papers/GORILA-Vol2.pdf": "9df7234e5219a136ff8f4334f0efaab8371ea905435fc5fc3dafaeb4aec8443a",
    "papers/GORILA-Vol3.pdf": "b64919651686168e38e0f86bb2c0db9535a8aad093d20e7adc0190d262757bae",
    "papers/GORILA-Vol4.pdf": "28f5e2fb42492e2b4fc043cb891470bf24e468c6c6df64bbe8e66115108b9ece",
    "papers/GORILA-Vol5.pdf": "fbddb2d2edf7ac11f94c72b7b0031132b394b5e04d63b6cf00488ff36e1bcb90",
    "papers/DRAZg1.pdf": "57be57c92ed295293270da7e5cae470ea9a045fe05a454f3231fc8074435b9de",
    "papers/LACHZa1.pdf": "835ca32201d0a00bdf33bad06c0cec9db6778c10a6266c87458da2e73ba8cffa",
    "papers/PKZb24.pdf": "a85976d23d9e12aa48e72d685a9b9279735a6a40b9c450d0fc08bd34b7e13938",
}
# The first edition of the Petras inscriptions (LINA_R742_ARTICLE, a folder; default data/intake/local/r742/article):
# the scan that the excavation project posted in 2010, as the Wayback Machine holds it (capture of 2013-12-05),
# downloaded by the lead on 2026-12-01 over https with the certificate check on; 41 scanned pages, no text layer
# (printed page = PDF page + 5); never committed
ARTICLE = Path(os.environ.get("LINA_R742_ARTICLE", ROOT / "data" / "intake" / "local" / "r742" / "article"))
ARTICLE_PINS = {
    "tsipopoulou_hallager_1996_smea37.pdf": "6679d54ee9b526e1a5ed0ebb8a8ad3bc5b4cf59d10cc5623fe6ac31a42bb05d0",
}
ARTICLE_BYTES = 38773890
EARLIER_INPUTS = {
    "Hallager 2012, Mavroudi 2012 and Tsipopoulou's words in the discussion, p. 67 (one PDF of the volume)":
        ("R741", "hallager_2012/petras_25_years_127204.pdf"),
    "Michailidou 2000-2001": ("R741", "michailidou_2000/minos_35_michailidou.pdf"),
    "Pelon 1995, p. 585": ("R741", "persee_pelon_1995/pages/p0585_1368.jpg"),
    "Del Freo and Zurbach 2011, pp. 90-92": ("R740", "p0090_1431.jpg, p0091_1431.jpg, p0092_1431.jpg"),
    "Younger's misctexts, both states": ("R736", "misctexts_wayback_2019.html, misctexts_wayback_2023_last.html"),
    "Younger's HTtexts, both states": ("R736", "HTtexts_wayback_2019.html, HTtexts_wayback_2023_last.html"),
}

NOTES = {
    "the user's answer of 2026-11-30 (R742)": {
        "records": sorted(set(TEXT) | set(OPEN_VARIANTS) | set(FLAGS_REPLACED) | set(FLAGS)),
        "note": "R741's report closed with five questions; the user answered '1 yes / 2 yes / 3 yes / 4 no / 5 no try "
                "to find it' on 2026-11-30. 3 is the follow-up round. Its metadata, its flag clause and its glosses "
                "are this module: every change is the lead's decision on that answer (DECISIONS), and each can be "
                "struck at the price of one more chain. The text follows the round's independent review; the lead's "
                "decisions of 2026-12-01 (PE Wy 5 after its first edition; the flag attribution_disputed there) are "
                "of the same round."},
    "step G11 (R742)": {
        "records": sorted(TEXT),
        "note": "Step G11 runs after G10 and before H. Metadata, fifteen fields in thirteen records: R742-01 to "
                "R742-08 "
                "(PE Zg 6 support 'Clay object' and context MMIII; DRA Zg 1 support 'Clay object' and site 'Drama'; "
                "THE Zg 5 support 'Clay object'; LACH Za 1 site 'Tel Lachish'; PE Ws and PH Wy 42 support 'Nodule'; "
                "MA Zb 15 context MMIII; PE Wy 5 context LMIB) and R742-10 to R742-14 (TRO Zg 1, TRO Zg 2, KY Zg 1 and "
                "TY Zg 1 support 'Clay object'; PETS Wc site 'Petsophas'). Glosses (R742-09): HT 56a's SA[, HT 108's "
                "JU[, HT "
                "113ter's ]MI[, IO Za 3's AU[, KH 1's and KH 50's ]JE and KN Zb 4's ]JU take their labels. No text "
                "field but translatedWords changes, no glyph and no label; step H, which reads labels and glyphs, is "
                "R732's. PE Zb has a flag only, and no change id."},
    "the change log (R742)": {
        "records": ["PEWy5"],
        "note": "A row's reference speaks as of its step. Step G10's row on PEWy5 (support_metadata) says 'PE Ws and "
                "PH Wy 42 keep 'Tablet''; it is R741's and stays: the change log of R741's layer (193313f3...) is "
                "rebuilt byte for byte without R742, and step G11's rows on PEWs and PHWy42 come after it. The test "
                "of stale sentences scans every flag, variant and note of the layer and every row of the change log, "
                "with the rows of earlier steps as the one named exception."},
    "not changed (R742)": {
        "records": ["ANZb1", "ARGZg1", "ARMZg1", "CRZg3", "CRZg4", "HSZg1", "HTZg163", "INZb1", "KNWc43", "KNZg55",
                    "KNZg<21>", "LAZb1(bis)", "MYZg1", "PEZg5", "PHWg45", "PKZg22", "SIZg1"],
        "note": "No findspot is filled: " + _FIND_PLACES + ", and the find places go into the flags (PE Zg 6: Sector "
                "III, a refuse pit; PE Wy 5: House II.1, Room K). The emptied duplicate PEZg5 keeps its fields "
                "('Stone object', LMIB), as R734's emptied duplicates keep theirs. PKZg22 keeps 'Stone object': the "
                "layer's own flag (concordance_uncertain) says why its identity is open (Schoep 1998 has, under the "
                "heading 'WY 22', 'Part of a pierced clay disc' with a sign of its own, while the record's text is VIN "
                "and Younger's last state takes PK Zg 22 for 'probably the same pithos handle as PK Zb 24'): the "
                "site's 'Stone object' is right for neither object, both of clay, but which object the record is, and "
                "so which value to write ('Clay object' or 'Clay vessel'), is not established; the field keeps the "
                "site's value, and since R742 the record's flag says so (FLAGS_REPLACED). PH Wg 45 ('Nodule', from "
                "the site's later data) and KN Wy 43, the record KNWc43 ('Roundel'), keep their supports: which class "
                "of W document each is, Hallager 1996 and the Rapport 1991-1995 would say, and neither is held "
                "(leads, 5). Of the 26 records named Zg, 12 keep 'Stone object' after step G11; besides PEZg5 and "
                "PKZg22 the ten others were looked at in Younger's entries, which have eight as objects of stone in "
                "so many words and two as grave stele fragments (ARG Zg 1 "
                "and MY Zg 1 grave stele fragments; ARM Zg 1 and CR Zg 3 sealstones; CR Zg 4 'reel seal of "
                "steatite'; HS Zg 1 'schist plaque'; HT Zg 163 'pierced stone weight'; KN Zg 55 'steatite disk', in "
                "his last state 'steatite disk seal'; KN Zg <21> 'stone weight'; SI Zg 1 'Ovoid stone'), and not on "
                "their editions. ANZb1 and INZb1 keep an "
                "empty site. LAZb1(bis) keeps 'Larani', rightly (GORILA IV 85-87). DRA Zg 1's, THE Zg 5's and LACH Za "
                "1's contexts stay empty: no value of the field fits what their sources say (LH IIIB/C or earlier; no "
                "provenance; Level VI of Lachish, the 12th century B.C.E.)."},
    "the eleven broken lone signs (R742)": {
        "records": sorted(LONE_SIGNS),
        "note": "R741's list of eleven single-sign tokens with an edge mark and a gloss of the site's: seven take "
                "their label (R742-09), four keep the site's gloss (HT 135a's ]MI, KH 9's MI[, ZA 20's ]MI[, HT 23b's "
                "]MU[), each for the ground that LONE_SIGNS gives, and each with a flag site_gloss_kept that says so. "
                "GORILA V's index of signs, key on 138-139, has the classes A (with [4] « logogramme ») to J; B (]X[), "
                "C (X[) and F (]X) do not decide. Sign 46 (JE) and sign 73 (MI) have no rubric A in GORILA V (213; "
                "252-254); sign 23 (MU) has one, KH 6.5."},
    "the scripts and the values (R742)": {
        "records": ["PEWy5"],
        "note": f"The 28 scripts that read support or context are recounted from the chain's scripts (readers_28(): "
                "the scripts that R711, R712, R713, the KU-RO rounds and the other readers run, by R741's test of the "
                f"field in their own text). {_N_SEAL} have a class of sealing supports that holds nodules "
                "(SEALING_CLASS: R458, R476, R522, R538 as a register or a set, R547 and R552 as sealing-class "
                f"supports set apart in a count); R741's note counted four, leaving out R547 and R552. {_N_ADMIN} "
                "admit a nodule in their test of an administrative support (ADMIN_NODULE), as R741 counted. R397's "
                "test names 'Nodulus' and 'Noduli', not 'Nodule', and R703 counts one-token nodules (NODULE_OTHER). "
                "Four class 'Stone object' as cult (CULT_STONE_OBJECT: R458, R476, R479, R528): the records that "
                "become 'Clay object' leave that class for their rest class, since none of the 28 names 'Clay "
                "object'. Three read context (CONTEXT_READERS: R458, R555, R703). Six class a record by the series "
                "letter of its name (NAME_PARSERS: parse_id in R555, R559, R564, R565, R567 and R572; recounted, where "
                "R742's first count named two); two of them (NAME_CLASSERS: R559 and R572, register_of) put a W name "
                "into SEALING, for which the support field does nothing. PE Wy 5's flag carries the recount since "
                "step G11. Twenty-seven of the chain's 46 "
                "scripts read the field site (SITE_READERS, recounted by SITE_KEY): R458 bins records by it, and PETS "
                "Wc, a record without text, leaves its EARLY group (Phaistos and Petras); five map 'Petras' to the "
                "label PE and R528 to its label PE, where 'Petsophas' gets a label cut from its letters or R528's "
                "'OT'; R552 and R572 group by sites none of which is Petras; the others were not read for R742."},
    "sources (R742)": {
        "records": ["DRAZg1", "HT135a", "HT23b", "KH1", "KH50", "KH9", "KNWc43", "KYZg1", "LACHZa1", "MAZb15", "PETSWc",
                    "PEWy5", "PEZg6", "PHWy42", "THEZg5", "TROZg1", "TROZg2"],
        "note": "New local inputs: GORILA I to V and three papers that the site serves (the first editions of DRA Zg "
                "1 and LACH Za 1, and Schoep 1998 in MacGillivray et al., BSA 93, papers/PKZb24.pdf, which R740 read "
                "for PK Zg 22 and this round for its note 92 on the class Wy), as the upstream intake holds them "
                "(INPUT_PINS). Earlier rounds' inputs, pinned there: Hallager "
                "2012, Mavroudi 2012 and Tsipopoulou's words in the discussion, p. 67 (the PDF of the volume), "
                "Michailidou 2000-2001 "
                "and Pelon 1995's page images (R741's INPUT_PINS); Del Freo and Zurbach 2011's page images (R740's "
                "LIST_PAGES); Younger's archived pages (R736's YOUNGER_PAGES). Not held: Hallager 1996, Perna 2003, "
                "Michailidou 1992-1993 (THE Zg 5's first edition), Godart 1994 (TRO "
                "Zg 1 and 2). Read on the source for this module: the text layers of the volume, of Fol and "
                "Schmitt "
                "2000, of Finkelberg et al. 1996 and of Michailidou 2000-2001; Younger's archived pages; the page "
                "renders of GORILA I 40-41, 108-109, 174-175, 184-185, 230-231, II 95-96, III 22-23, 34-35, 74-75, "
                "192-193, IV 75, 85-87, 163 (the review's render), 166, V 20-21 and of the index's crops for "
                "signs 23, 46 and 73; Del Freo and "
                "Zurbach 2011, 88, 91, 92 and 93; Pelon 1995, 585. Taken from the round's first reading of the "
                "sources and "
                "confirmed on the page by the review: "
                "the page numbers of GORILA V's index (179, 213, 252-253) and Del Freo and Zurbach 2011, 90."},
    "the first edition of the Petras inscriptions (R742)": {
        "records": ["PE1", "PE2", "PEWs", "PEWy5", "PEZb", "PEZg5"],
        "note": "M. Tsipopoulou and E. Hallager, 'Inscriptions with Hieroglyphs and Linear A from Petras, Siteia', "
                "SMEA 37 (1996), 7-46. The publisher never put volume 37 online: the archived index pages of the "
                "journal's sites list its articles with no file, and its archive page names volumes 1-27 and 39-54 "
                "only; so the fetch with the certificate check off, which the session's permission check refused on "
                "2026-11-29, would have found nothing. The excavation project posted a scan on its own site in 2010; "
                "the site is gone, and the Wayback Machine holds the file (capture of 2013-12-05). The lead "
                "downloaded it on 2026-12-01 over https with the certificate check on, no login and no human check "
                "(38,773,890 bytes, sha256 6679d54e...: ARTICLE_PINS; 41 scanned pages, no text layer; printed page = "
                "PDF page + 5; never committed). Read on the page images: "
                "pp. 7, 18, 38, 39, 42, 43 and 46 whole, p. 40 (fig. 16, PE H 1: to see that it is not PE Ws), the "
                "caption "
                "of fig. 8 (21), and fig. 17 (44-45): its caption, its column heads and the column PE Wy 5 on both "
                "pages, which has three entries, on p. 45 (by the lead; every quotation in the layer was read on the "
                "page a second time). Used for PE Wy 5; for the question what PE Ws is; for the edition's count of "
                "the Petras documents (PE Zb's flag); and for its dating of them (7 and 42: the contexts of PE 1 and "
                "PE 2, below, and PETRAS_DATES); for no reading of a text but PE Wy 5's. Not read: its entries of PE "
                "1, PE 2, PE Zb 3 and PE Zc 4 and the rest of the article: they are for a later round, and so are PE "
                "1's open variant, which says that the first edition has not been consulted (R729), and PE 2's flag, "
                "which says that it has not been read for that text; PE Ws's variant has R731's 'first edition not "
                "consulted' for a document of which no edition is known (its flag). "
                "The contexts of PE 1 and PE 2 stay empty: the edition has the two tablets "
                "from a surface layer and dates them 'most likely' and 'most probably' to LM IB, the editors' "
                "inference, not a find context (PETRAS_DATES). PE Ws and PE Zb are none of the edition's six objects "
                "(7). PE Wy 5: the name, the object, the text, the find place and the date are the edition's, and "
                "the editors' own doubt about the inscription is a flag attribution_disputed (DECISIONS)."},
    "leads, not acted on (R742)": {
        "records": ["HT108", "HT113ter", "HT56a", "IOZa3", "KH1", "KH50", "KH9", "KHZc106", "KNWc43", "KNZb4",
                    "KYZg1", "LAZb1(bis)", "PE1", "PE2", "PEZb3", "PEZc4", "PEZg6", "PHWg45", "SIZg1", "TYZg1",
                    "ZA20"],
        "note": "(1) Six tokens whose sources print a hyphen against the bracket, which the layer's break marks do not "
                "carry: SA[ (HT 56a, both SA-[), JU[ (HT 108, JU-[), ]MI[ (HT 113ter, ]-MI-[), AU[ (IO Za 3, AU-[), "
                "]JE (KH 50, ]-JE; and its ]TA, GORILA's ]-TA) and ]JU (KN Zb 4, ]-JU). (2) HT 113ter .2: both print "
                "]4[, the layer has 4; KH 1: both print 70[, the layer has 70, and on .2 GORILA has NI[ and Younger "
                "FIC[ where the layer has NI with no bracket. (3) The image links of KH 1, KH 9, KH 50 and ZA 20 "
                "(GORILA III), of KN Zb 4 (GORILA IV, the section's title page), of KY Zg 1 (GORILA IV 165) and of "
                "TY Zg 1 (GORILA IV, the title page of its section, before p. 170) open "
                "one page before the record's own; HT 113ter's is empty (GORILA I 184-185). (4) Younger's last state "
                "calls PE Zc <4>, a painted sherd, 'nodule unspecified', which would fit PE Wy 5, and PE Wy 5 'object "
                "(stone?) unspecified', which fits neither (Hallager 2012, 267; Mavroudi 2012, 227-228: 'two Linear A "
                "documents found in Rooms E and K'). (5) PH Wg 45 has 'Nodule' from the site's later data (step M), "
                "where Younger's list of supports has 'Wg = miscellaneous \"roundels\" (PH Wg 45)' and GORILA II 96 "
                "prints PH Wc 45; KN Wy 43 (the record KNWc43) keeps 'Roundel', where the same list has 'Wy = "
                "miscellaneous nodules (KN Wy 43; ...)', and Del Freo and Zurbach 2011, 88, give as its edition "
                "Minoan Roundel II, 169 under the name KN Wc 43, the change from Wc to Wy being the Rapport "
                "1991-1995's ('voir Rapport 1991-1995, p. 424', n. 56); Younger has PH Wg 45 'reclassified by "
                "Hallager 1996'. Neither is changed: "
                "Hallager 1996 and the Rapport are not held. (6) KHZc106 has the site 'Knossos' under a KH name (not "
                "examined). (7) Seen on the way "
                "in the round's first reading of the sources: GORILA prints 'LA Zb 1' where the record and Younger "
                "have LA Zb 1 (bis); "
                "Younger's page of 2019 put PE Zg 6 'in House II', the edition in Sector III. (8) For the "
                "examination of R712's C16: R458 takes its EARLY stratum by site, Phaistos and Petras; the first "
                "edition of the Petras inscriptions dates their Linear A documents to LM IB (PETRAS_DATES: 7 and 42; "
                "the tablets 'most probably'). (9) The same edition's n. 1 (7) has SI Zg 1 'found on an oval stone' "
                "and, after N. Platon (Kr. Chron. 11, 1957, 340), 'said to come from Hagia Photia'; the layer's site "
                "of SI Zg 1 is 'Sitia' (read on 2026-12-01, during the second review; not examined)."},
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
    return set(TEXT) | set(OPEN_VARIANTS) | set(FLAGS_REPLACED) | set(FLAGS) | set(VARIANT_NOTES)


def _noted(rid: str, variants: list) -> list:
    """A record's inherited open variants with VARIANT_NOTES appended to the note of the variant at each locus (each
    locus found exactly once, its note free of 'R742:')."""
    out = copy.deepcopy(variants)
    for locus, text in VARIANT_NOTES.get(rid, []):
        hits = [v for v in out if v.get("locus") == locus]
        if len(hits) != 1 or "R742:" in hits[0].get("note", ""):
            raise AssertionError(f"R742 {rid}: the open variant at {locus} to note is not there once, unnoted")
        note = hits[0].get("note", "").rstrip()
        hits[0]["note"] = note + ("" if not note or note.endswith(".") else ".") + text
    return out


TEXT_KEYS = {"changes", "after_steps", "edits", "rule", "ref", "check", "metadata"}


def _check_tables() -> None:
    used = set()
    for rid, spec in TEXT.items():
        if set(spec) - TEXT_KEYS or spec.get("rule") not in RULES or not spec.get("changes"):
            raise AssertionError(f"{rid}: a G11 entry has unknown keys, no known rule or no change id")
        meta, edits = spec.get("metadata", []), spec.get("edits", [])
        if bool(meta) == bool(edits):
            raise AssertionError(f"{rid}: a G11 entry changes metadata or a gloss, one of the two")
        for m in meta:
            if (len(m) != 5 or m[1] not in METADATA_FIELDS or m[0] != METADATA_KINDS[m[1]] or m[2] == m[3]
                    or not isinstance(m[2], str) or not m[3] or not m[4]):
                raise AssertionError(f"{rid}: a metadata row names its kind, field, old and new value and ref")
        if len({m[1] for m in meta}) != len(meta):
            raise AssertionError(f"{rid}: a field changes once")
        if edits and not spec.get("ref"):
            raise AssertionError(f"{rid}: a gloss edit names its ref")
        for kind, fields, i, before, after in edits:
            if (kind != "gloss_as_the_reading" or fields != TR or len(before) != 1 or len(after) != 1
                    or spec.get("check", {}).get("transliteratedWords", {}).get(i) != after[0][0]
                    or i not in spec.get("check", {}).get("words", {})):
                raise AssertionError(f"{rid}: a gloss edit writes the label that its check guards, with the glyph")
        if not all(c in G11_CHANGES for c in spec["changes"]) or not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: an unknown change id or earlier step")
        used |= set(spec["changes"])
    if used != set(G11_CHANGES):
        raise AssertionError("every change id of step G11 is used by a record")
    if {r for r, s in TEXT.items() if s.get("edits")} != set(GLOSSES) or \
            {r for r, v in LONE_SIGNS.items() if v[3]} != set(GLOSSES) or len(LONE_SIGNS) != 11:
        raise AssertionError("the seven glosses are the eleven lone signs that change")
    if sorted(LONE_SIGNS) != sorted(_R741.NEW_LAYER_FACTS["lone_signs_with_site_gloss"]):
        raise AssertionError("LONE_SIGNS are R741's eleven")
    if sorted(r for r, v in LONE_SIGNS.items() if not v[3]) != NEW_FACTS["lone_signs_with_site_gloss"]:
        raise AssertionError("the lone signs that keep the site's gloss are NEW_FACTS'")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R742:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: an open variant lacks a key, an 'R742:' source or a known status")
    for rid, reps in FLAGS_REPLACED.items():
        for old, new in reps:
            if old == new or _kind(old) != _kind(new) or _kind(new) not in REPLACED_FLAG_KINDS:
                raise AssertionError(f"{rid}: a replaced flag changes its text and keeps its kind")
    want = collections.Counter((rid, FLAG_KIND_OF[m[1]]) for rid, s in TEXT.items() for m in s.get("metadata", []))
    got = collections.Counter((rid, _kind(f)) for rid, fl in FLAGS.items() for f in fl
                              if _kind(f) in FIELD_FLAG_KINDS)
    if want != got or not all(_kind(f) in FLAG_KINDS and f.startswith(_kind(f) + ": ") and f.endswith(STRIKES)
                              for fl in FLAGS.values() for f in fl):
        raise AssertionError("one flag per changed field, of its kind, each ending with whose decision it is")
    kept = sorted(rid for rid, fl in FLAGS.items() for f in fl if _kind(f) == "site_gloss_kept")
    if kept != sorted(r for r, v in LONE_SIGNS.items() if not v[3]):
        raise AssertionError("a flag site_gloss_kept on each lone sign that keeps the site's gloss, and no other")
    if not all(v[2] in LONE_CLASSES for v in LONE_SIGNS.values()):
        raise AssertionError("each lone sign has one of LONE_CLASSES")
    for name, table in table_map().items():
        for rel, frag in table.items():
            if not re.search(TABLE_TESTS[name][0], frag if isinstance(frag, str) else frag[0]):
                raise AssertionError(f"{name}: the fragment of {rel} does not do what the table says")
    if not _WY_NEW.endswith(_STRIKE) or "take 'Nodule' for a sealing, and" in _WY_NEW:
        raise AssertionError("PE Wy 5's flag carries the recount and the strike")
    if set(SEALING_CLASS) & set(NODULE_OTHER) or set(ADMIN_NODULE) & set(NODULE_OTHER):
        raise AssertionError("a script is in one class of NODULE_OTHER or in the others")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or n["records"] != sorted(set(n["records"])):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each")
    if set(NOTES["the user's answer of 2026-11-30 (R742)"]["records"]) != _named():
        raise AssertionError("the first note names exactly the records that R742's tables change")


def table_map() -> dict:
    """The six tables of the scripts by name (TABLE_TESTS' keys)."""
    return {"SEALING_CLASS": SEALING_CLASS, "ADMIN_NODULE": ADMIN_NODULE, "NODULE_OTHER": NODULE_OTHER,
            "CULT_STONE_OBJECT": CULT_STONE_OBJECT, "CONTEXT_READERS": CONTEXT_READERS, "NAME_CLASSERS": NAME_CLASSERS}


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    return _R741.in_step(rec)


def _simulate(rid: str, rec: dict):
    spec, bad = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    for f, c in spec.get("check", {}).items():
        for i, tok in c.items():
            if i >= len(lists[f]) or lists[f][i] != tok:
                bad.append(f"{rid}.{f}[{i}] is not {tok!r}")
    for kind, field, old, new, _ in spec.get("metadata", []):
        if rec.get(field) != old:
            bad.append(f"{rid}.{field} is not {old!r} ({rec.get(field)!r})")
    if bad:
        return lists, bad
    for kind, fields, i, before, after in spec.get("edits", []):
        for col, f in enumerate(fields):
            want, got = [t[col] for t in before], lists[f][i:i + len(before)]
            if got != want:
                bad.append(f"{rid}.{f}[{i}:{i + len(before)}] expected {want!r}, found {got!r}")
        if bad:
            break
        for col, f in enumerate(fields):
            lists[f][i:i + len(before)] = [t[col] for t in after]
    return lists, bad


def record_guards(rid: str, rec: dict) -> list:
    """The failures of one G11 record against the tokens and the field values its rows expect (empty when all hold)."""
    return _simulate(rid, rec)[1]


def _rows(rid: str) -> list:
    """The change-log rows that TEXT[rid] writes, as [step, kind, locus, before, after]."""
    spec, out = TEXT[rid], []
    for kind, field, old, new, _ in spec.get("metadata", []):
        out.append(["G11", kind, field, old, new])
    for kind, fields, i, before, after in spec.get("edits", []):
        out.append(["G11", kind, f"{', '.join(fields)} token {i}", show([t[0] for t in before]),
                    show([t[0] for t in after])])
    return out


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G11 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]: a
    metadata row's locus is its field and its ref the row's own; a gloss row's ref is the record's."""
    lists, bad = _simulate(rid, rec)
    if bad:
        raise AssertionError("; ".join(bad))
    spec, log = TEXT[rid], []
    for kind, field, old, new, ref in spec.get("metadata", []):
        log.append((kind, field, old, new, ref))
        rec[field] = new
    for (_, kind, locus, before, after) in _rows(rid)[len(spec.get("metadata", [])):]:
        log.append((kind, locus, before, after, spec["ref"]))
    for kind, fields, *_ in spec.get("edits", []):
        for f in fields:
            rec[f] = lists[f]
    return log


# ---------------------------------------------------------------------------- R742's annotation pass

def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None, r738=None, r740=None,
             r741=None):
    """R742's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R741's tail, run on a copy of the corpus forked after step G10. In this order: (1) every inherited 'layer' entry
    (R729-R741) is re-checked against the new transliteratedWords and change log, and must hold; (2) every inherited
    resolution (R729-R741) is re-checked as its round made it; (3) the tokens and held marks that R731's to R741's notes
    point at, but for the checks that R737 superseded (which must fail as R737 recorded) and those that R741 moved with
    the text (each fails on its record and holds on the record the text moved to); (4) FLAGS_REPLACED: each old text
    found exactly once, the new text put in its place; (5) R742's own variants and flags, after the inherited ones. Any
    failure raises. `decisions` (R654's) is not read. Returns (variants, resolved, flags)."""
    r741 = r741 or _R741
    r740 = r740 or r741._R740
    r738 = r738 or r740._R738
    r737 = r737 or r738._R737
    r729 = r729 or _load_mod("r729_for_r742", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r742", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r742", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r742", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r742", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r742", "analysis/r735_pr14_final_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries
    stray = [(rid, x["locus"]) for rid in sorted(set(variants) | set(resolved))
             for x in variants.get(rid, []) + resolved.get(rid, [])
             if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows)]
    if stray:
        raise AssertionError(f"R742: inherited 'layer' entries fail on the new layer: {stray}")
    # 2. the inherited resolutions
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r741.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735,
                                           r737, r738, r740)
            if bad:
                raise AssertionError(f"R742: an inherited resolution fails on the new layer: {bad}")
    # 3. the notes of R731 to R741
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
                    raise AssertionError(f"R742: an inherited note ({rnd}) on {u['record']} does not point at its "
                                         f"tokens on {moving[key]['to']}, where the text moved")
                moved_ok.add(key)
                continue
            e = superseded.get(key)
            if (e is None or u.get("check") != e["check"] or set(bad) != set(e["check"])
                    or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                raise AssertionError(f"R742: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                     f"tokens ({bad})")
            failed.add(key)
    if failed != set(superseded) or moved_ok != set(moving):
        raise AssertionError("R742: a superseded or moved note check holds where it should fail")
    # 4. inherited flags whose text R742 replaces, in place
    for rid, reps in sorted(FLAGS_REPLACED.items()):
        for old, new in reps:
            n = flags.get(rid, []).count(old)
            if n != 1:
                raise AssertionError(f"R742 {rid}: the flag to replace occurs {n} times among the inherited flags")
            flags[rid][flags[rid].index(old)] = new
    # 5. notes on inherited open variants (VARIANT_NOTES); R742's own variants and flags
    for rid in sorted(VARIANT_NOTES):
        variants[rid] = _noted(rid, variants.get(rid, []))
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R742: open variant on {rid}, which is not a record")
        variants[rid] = variants.get(rid, []) + copy.deepcopy(vs)
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R742: a flag on {rid}, which is not a record")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def g11_edit(pre: dict, layer: dict) -> dict:
    """Step G11's edit against R741's layer, field by field: the records whose content (all but 'r710') differs are
    TEXT's; in each, the fields that differ are those its rows name, with the values they give."""
    moved = sorted(r for r in layer if {k: v for k, v in layer[r].items() if k != "r710"}
                   != {k: v for k, v in pre[r].items() if k != "r710"})
    fields = {r: sorted(k for k in set(pre[r]) | set(layer[r]) if k != "r710" and pre[r].get(k) != layer[r].get(k))
              for r in moved}
    declared = {r: sorted({m[1] for m in s.get("metadata", [])} | {f for e in s.get("edits", []) for f in e[1]})
                for r, s in TEXT.items()}
    values = all(layer[r].get(m[1]) == m[3] and pre[r].get(m[1]) == m[2] for r, s in TEXT.items()
                 for m in s.get("metadata", []))
    glosses = all(layer[r]["translatedWords"][e[2]] == e[4][0][0] and pre[r]["translatedWords"][e[2]] == e[3][0][0]
                  for r, s in TEXT.items() for e in s.get("edits", []))
    return {"records_that_move": moved, "fields": fields, "holds": moved == sorted(TEXT) and fields == declared
            and values and glosses}


def step_h(pre_rows: list, rows: list, pre_held: dict, held: dict) -> dict:
    """Step H on R741's layer against R742's: the same rows and the same withheld marks."""
    a, b = [r for r in pre_rows if r[1] == "H"], [r for r in rows if r[1] == "H"]
    return {"r741_rows": len(a), "r742_rows": len(b), "rows_equal": a == b, "withheld": [len(pre_held), len(held)],
            "withheld_equal": pre_held == held}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R741's layer and R742's, derived again key by key: the
    corrections gain G11 before H in TEXT's records and nowhere else; the flags are R741's with FLAGS_REPLACED's texts
    in place and R742's after them; the open variants are R741's with R742's after them; the resolutions are R741's."""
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
        want = ([c for c in old if c != "H"] + ["G11"] + (["H"] if "H" in old else [])) if rid in TEXT else old
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        reps = dict(FLAGS_REPLACED.get(rid, []))
        if ann(layer, rid, "flags") != [reps.get(f, f) for f in ann(pre, rid, "flags")] + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        if ann(layer, rid, "open_variants") != _noted(rid, ann(pre, rid, "open_variants")) + OPEN_VARIANTS.get(rid,
                                                                                                                []):
            wrong.setdefault(rid, []).append("open_variants")
        if ann(layer, rid, "resolved_variants") != ann(pre, rid, "resolved_variants"):
            wrong.setdefault(rid, []).append("resolved_variants")
    return {"records": out, "as_named": set(out) == _named(), "not_as_the_tables_say": wrong,
            "holds": set(out) == _named() and not wrong}


def new_facts(layer: dict) -> dict:
    """The counts that the texts state about a layer (NEW_FACTS), computed."""
    zg = {r for r in layer if "Zg" in r}
    so = {r for r in layer if layer[r].get("support") == "Stone object"}
    return {"clay_object": sorted(r for r in layer if layer[r].get("support") == "Clay object"),
            "drama": sorted(r for r in layer if layer[r].get("site") == "Drama"),
            "tel_lachish": sorted(r for r in layer if layer[r].get("site") == "Tel Lachish"),
            "petsophas": sorted(r for r in layer if layer[r].get("site") == "Petsophas"),
            "larani": sorted(r for r in layer if layer[r].get("site") == "Larani"),
            "zg_records": len(zg), "zg_stone_object": len(zg & so), "stone_object_not_zg": len(so - zg),
            "w_class_tablets": sorted(r for r in layer if re.search(r"W[a-z]", r)
                                      and layer[r].get("support") == "Tablet"),
            "empty_site": sorted(r for r in layer if not layer[r].get("site")),
            "w_class_supports": _R741._w_classes(layer),
            "findspot_sites": sorted({layer[r].get("site") for r in layer if layer[r].get("findspot")}),
            "lone_signs_with_site_gloss": _R741.new_layer_facts(layer)["lone_signs_with_site_gloss"],
            "zg_stone_object_other_than_pezg5_pkzg22": sorted((zg & so) - {"PEZg5", "PKZg22"})}


# Younger's list of supports as it stood in 2019 (HTtexts): the glosses of the classes Z, quoted in _ZG_GLOSS
Z_CLASS_GLOSS = {"Za": "stone vessels", "Zb": "clay vessels", "Zc": "inked inscriptions", "Zd": "graffiti",
                 "Ze": "architecture", "Zf": "metal objects", "Zg": "stone objects"}
Z_SINGULAR = {"graffiti": "graffito"}


def z_class_supports(base: dict) -> dict:
    """The sentence of _ZG_GLOSS, counted on the site's snapshot: the records whose name has a class Z, those whose
    support is the gloss of their class in the singular letter for letter (a capital first), and capitals aside."""
    def singular(g: str) -> str:
        return Z_SINGULAR.get(g, g[:-1] if g.endswith("s") else g)
    rows = [(rid, m.group(0), rec.get("support") or "") for rid, rec in base.items()
            if isinstance(rec, dict) and (m := re.search(r"Z[a-g]", rid))]
    exact = [r for r, c, s in rows if s == singular(Z_CLASS_GLOSS[c]).capitalize()]
    aside = [r for r, c, s in rows if s.lower() == singular(Z_CLASS_GLOSS[c])]
    return {"records": len(rows), "letter_for_letter": len(exact), "capitals_aside": len(aside),
            "others": sorted(r for r, _c, _s in rows if r not in set(aside))}


def vocabulary(layer: dict) -> dict:
    """The values of the three metadata fields and their counts."""
    return {f: dict(sorted(collections.Counter(rec.get(f) for rec in layer.values()).items(), key=lambda x: str(x[0])))
            for f in METADATA_FIELDS}


def readers_28() -> list:
    """The scripts run on the layer that read support or context, recounted from the chain's scripts: the scripts that
    R711's rounds, R712's sources, R713's re-runs, the KU-RO rounds and the other readers run (R741's adoption's
    translated_words_readers, from the code and R712's report of its sources), whose own text reads the field
    (R741's SUPPORT_CONTEXT)."""
    return sorted(s for s in chain_scripts() if (ROOT / s).exists()
                  and SUPPORT_CONTEXT.search((ROOT / s).read_text(encoding="utf-8", errors="replace")))


_CHAIN: list = []


def chain_scripts() -> list:
    """The chain's scripts (R741's adoption's translated_words_readers: R711's rounds, R712's sources, R713's re-runs,
    the KU-RO rounds and the other readers; 46), read once."""
    if not _CHAIN:
        ad = _load_mod("r741_adoption_for_r742_readers", "analysis/r741_current_corpus_adoption.py")
        _CHAIN.extend(ad.translated_words_readers()["scripts"])
    return list(_CHAIN)


_ADMITS = re.compile(r"""(?i)["']nodul["'] in|["']nodule["']""")      # a test that 'Nodule' passes
_ADMIN_SCOPE = re.compile(r"(?i)\badmin\w*\s*=")
_GATE = re.compile(r"^\s*(?:return False|continue)\b")
_SEAL_NAME = re.compile(r"(?i)\bSEAL(?:ING)?_(?:KEYS|SUPPORTS)\s*=|return 'SEALING'")


def nodule_role(rel: str, frag: str) -> str | None:
    """What the fragment does with a nodule, read from the statement that holds it (its line and the three after) and
    the lines before it: 'SEALING_CLASS' where it defines a class of sealing supports other than the administrative
    one (a name SEAL_KEYS or SEALING_SUPPORTS, a return of 'SEALING') or counts the sealing supports together (nodule,
    roundel and sealing tested, no tablet, no gate); 'ADMIN_NODULE' where it is an administrative test (an assigned
    name with admin, a def is_admin up to three lines before, or a gate, return False or continue, up to three lines
    after) that admits 'Nodule' (a substring test of 'Nodul' or the key 'nodule'); 'NODULE_OTHER' otherwise (an
    administrative set that does not admit 'Nodule', a count of one kind of nodule); None where no line holds it."""
    lines = (ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    at = next((i for i, x in enumerate(lines) if frag in x), None)
    if at is None:
        return None
    stmt, before, after = lines[at:at + 4], lines[max(0, at - 3):at], lines[at + 1:at + 4]
    admin = bool(_ADMIN_SCOPE.search(lines[at]) or any("def is_admin" in x for x in before)
                 or any(_GATE.search(x) for x in after))
    joined = " ".join(stmt)
    counted = ("Nodul" in joined and "Roundel" in joined and "Sealing" in joined and "Tablet" not in joined)
    if not admin and (_SEAL_NAME.search(" ".join([lines[at]] + after)) or counted):
        return "SEALING_CLASS"
    if admin and _ADMITS.search(frag):
        return "ADMIN_NODULE"
    return "NODULE_OTHER"


def site_readers(scripts: list | None = None) -> dict:
    """SITE_READERS against the code: the chain's scripts whose own text reads the key 'site' (SITE_KEY), recounted;
    each fragment occurs in its script; the table is exactly the recount."""
    scripts = scripts if scripts is not None else chain_scripts()
    text = {s: (ROOT / s).read_text(encoding="utf-8", errors="replace") for s in scripts if (ROOT / s).exists()}
    found = sorted(s for s, x in text.items() if SITE_KEY.search(x))
    bad = sorted(rel for rel, (frag, _) in SITE_READERS.items() if rel not in text or frag not in text[rel])
    read = sorted(rel for rel, (_, does) in SITE_READERS.items() if does != _NOT_READ)
    return {"chain_scripts": len(scripts), "readers": found, "read_for_r742": read, "fragments_failing": bad,
            "holds": not bad and found == sorted(SITE_READERS)}


def fragment_window(rel: str, frag: str, n: int = 6) -> str | None:
    """The lines of `rel` around the first line that holds `frag` (n before and after), or None where none holds it."""
    lines = (ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    at = next((i for i, x in enumerate(lines) if frag in x), None)
    return None if at is None else "\n".join(lines[max(0, at - n):at + n + 1])


def scripts_and_nodules(readers: list | None = None) -> dict:
    """The 28 readers (readers_28(), recounted; R741's report's list is recorded beside them) and how the six tables
    classify them: each fragment occurs in its script and, with the lines around it, does what its table says
    (TABLE_TESTS: a sealing class names a nodule beside a sealing; an administrative test names a nodule beside an
    administrative or tablet test; a cult class names 'stone object' beside a cult class; a context reader reads the
    field; a name classer tests the letter W in register_of); the scripts whose code names a nodule in quotes are
    exactly the union of the three tables of 'Nodule'; every script of a table is one of the 28."""
    readers = readers if readers is not None else readers_28()
    r741 = json.loads(R741_REPORT.read_text(encoding="utf-8"))["support_context_readers"]["readers"]
    bad = []
    for name, table in table_map().items():
        own, around = TABLE_TESTS[name]
        for rel, frag in table.items():
            frag = frag if isinstance(frag, str) else frag[0]
            win = fragment_window(rel, frag) if (ROOT / rel).exists() else None
            if rel not in readers or win is None or not re.search(own, frag) or not re.search(around, win):
                bad.append(f"{name}: {rel}")
    roles = {}
    for name in ("SEALING_CLASS", "ADMIN_NODULE", "NODULE_OTHER"):
        for rel, frag in table_map()[name].items():
            roles[f"{name}: {rel}"] = nodule_role(rel, frag) if (ROOT / rel).exists() else None
            if roles[f"{name}: {rel}"] != name and f"{name}: {rel}" not in bad:
                bad.append(f"{name}: {rel}")
    text = {s: (ROOT / s).read_text(encoding="utf-8", errors="replace") for s in readers}
    naming = sorted(s for s, t in text.items() if NODULE_IN_CODE.search(t))
    union = sorted(set(SEALING_CLASS) | set(ADMIN_NODULE) | set(NODULE_OTHER))
    parsers = sorted(s for s, t in text.items() if re.search(r"^def parse_id\(", t, re.M))
    return {"readers": len(readers), "readers_equal_r741_report": readers == sorted(r741),
            **{name.lower(): sorted(t) for name, t in table_map().items()},
            "fragments_failing": bad, "naming_a_nodule": naming, "name_parsers": parsers,
            "holds": not bad and naming == union and len(readers) == 28 and parsers == list(NAME_PARSERS)
            and set(NAME_CLASSERS) <= set(parsers)}


def lone_signs(pre: dict, layer: dict) -> dict:
    """The eleven tokens on both layers: the token, the gloss before and after."""
    out = {}
    for rid, (tok, gloss, cls, changes, _) in sorted(LONE_SIGNS.items()):
        i = pre[rid]["transliteratedWords"].index(tok)
        out[rid] = {"index": i, "token": tok, "class": cls, "gloss": [pre[rid]["translatedWords"][i],
                                                                       layer[rid]["translatedWords"][i]],
                    "as_recorded": pre[rid]["translatedWords"][i] == gloss
                    and layer[rid]["transliteratedWords"][i] == tok
                    and layer[rid]["translatedWords"][i] == (tok.strip("[]") if changes else gloss)}
    return out


def input_pins() -> dict | None:
    """The round's local inputs against their pins (None when the folder is not on this machine)."""
    if not INPUTS.is_dir():
        return None
    return {f: (INPUTS / f).is_file() and hashlib.sha256((INPUTS / f).read_bytes()).hexdigest() == h
            for f, h in INPUT_PINS.items()}


def article_pins() -> dict | None:
    """The first edition of the Petras inscriptions against its pin and size (None when the folder is absent)."""
    if not ARTICLE.is_dir():
        return None
    return {f: (ARTICLE / f).is_file() and (ARTICLE / f).stat().st_size == ARTICLE_BYTES
            and hashlib.sha256((ARTICLE / f).read_bytes()).hexdigest() == h for f, h in ARTICLE_PINS.items()}


def log_text(rows: list) -> str:
    return _R741.log_text(rows)


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def layer_strings(layer: dict, log_rows: list) -> dict:
    """Every string that R742 puts into the layer or its change log: the G11 rows, and per record the flags and the
    open variants that R742's tables write, and the inherited open variants whose note R742 extends (VARIANT_NOTES)."""
    ann = {}
    for rid in sorted(_named()):
        a = layer[rid].get("r710") or {}
        noted = {locus for locus, _ in VARIANT_NOTES.get(rid, [])}
        own = {"open_variants": [v for v in a.get("open_variants", []) if v.get("source", "").startswith("R742:")
                                 or v.get("locus") in noted],
               "flags": [f for f in a.get("flags", []) if f in {n for _, n in FLAGS_REPLACED.get(rid, [])}
                         or f in FLAGS.get(rid, [])]}
        ann[rid] = {k: v for k, v in own.items() if v}
    return {"g11_rows": [list(r) for r in log_rows if r[1] == "G11"], "annotations": ann}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R742 -- METADATA FIELDS CHANGED OR FILLED ON SOURCES READ IN THIS ROUND, AND SEVEN GLOSSES: STEP G11, AS DATA "
      "(post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's answer of 2026-11-30, and the lead's decisions on it:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    w("RULES  the ground of each correction:")
    for k, v in RULES.items():
        w(f"  {k} ({', '.join(sorted({c for s in TEXT.values() if s['rule'] == k for c in s['changes']}))}): {v}")
    r710 = _load_mod("r710_for_r742", "analysis/r710_current_corpus.py")
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r742=False)[1:3]                 # R741's layer
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    log_sha = hashlib.sha256(log_text(log.rows).encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R742_SHA256, PRE_R742_LOG_SHA256):
        raise SystemExit("R710's build(with_r742=False) is not R741's layer and change log")
    rows = [r for r in log.rows if r[1] == "G11"]
    w()
    w(f"STEP G11  {len(TEXT)} records, {len(rows)} rows:")
    for rid, _, kind, locus, before, after, _ in rows:
        w(f"  {rid:<9} {kind:<22} {locus:<26} '{before}' -> '{after}'")
    edit = g11_edit(pre, layer)
    w(f"          against R741's layer the content moves in {len(edit['records_that_move'])} records, those of TEXT, "
      f"each field as its rows give it: {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit(f"step G11 moves something its table does not name: {edit}")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r741_rows']} -> {hr['r742_rows']}, the same rows: "
      f"{hr['rows_equal']}; withheld marks {hr['withheld'][0]} -> {hr['withheld'][1]}, the same: "
      f"{hr['withheld_equal']}")
    if not (hr["rows_equal"] and hr["withheld_equal"]):
        raise SystemExit("step H is not as on R741's layer")
    out_of_step = sorted(rid for rid, rec in layer.items() if not in_step(rec))
    if out_of_step:
        raise SystemExit("a record's token lists are out of step")
    ls = lone_signs(pre, layer)
    w("LONE SIGNS " + "; ".join(f"{rid} {v['token']} {v['gloss'][0]!r} -> {v['gloss'][1]!r}" for rid, v in ls.items()))
    if not all(v["as_recorded"] for v in ls.values()):
        raise SystemExit(f"the lone signs are not as recorded: {ls}")
    ann_pre, ann = r710.r735.annotation_counts(pre), r710.r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']}; flags {ann_pre['flags']} on {ann_pre['flag_records']} records -> {ann['flags']} on "
      f"{ann['flag_records']}; corrections {len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in "
      f"{len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R742's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R742's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}..., change log {log_sha[:16]}... (R741's layer "
      f"{pre_sha[:16]}..., "
      f"change log {pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    facts_pre, facts = new_facts(pre), new_facts(layer)
    w(f"FACTS    on R741's layer: {facts_pre}")
    w(f"FACTS    on the new layer: {facts}")
    if facts != NEW_FACTS:
        raise SystemExit("the numbers that the texts state are not the new layer's")
    zc = z_class_supports(json.loads(BASELINE.read_text(encoding="utf-8")))
    w(f"FACTS    the site's snapshot: {zc['records']} records whose name has a class Z; the support is the gloss of "
      f"their class in Younger's list of 2019, in the singular, for {zc['letter_for_letter']} letter for letter and "
      f"for {zc['capitals_aside']} capitals aside; the others: {', '.join(zc['others'])}")
    if f"for {zc['capitals_aside']} of the {zc['records']} records" not in _ZG_GLOSS:
        raise SystemExit("the count of Z records that the layer's strings state is not the snapshot's")
    sn = scripts_and_nodules()
    w(f"READERS  of the {sn['readers']} scripts that read support or context, {len(sn['sealing_class'])} have a class "
      f"of "
      f"sealing supports that holds nodules ({_names(sn['sealing_class'])}), {len(sn['admin_nodule'])} admit a nodule "
      f"in their test of an administrative support ({_names(sn['admin_nodule'])}); other mentions: "
      f"{_names(sn['nodule_other'])}; 'Stone object' as cult: {_names(sn['cult_stone_object'])}; context: "
      f"{_names(sn['context_readers'])}; by the name's letter: {_names(sn['name_classers'])}; the 28 equal R741's "
      f"report's: {sn['readers_equal_r741_report']}; as recorded: {sn['holds']}")
    if not sn["holds"]:
        raise SystemExit(f"the scripts' treatment of 'Nodule' is not as recorded: {sn}")
    w(f"NAMES    {len(sn['name_parsers'])} of the 28 class a record by the series letter of its name "
      f"({_names(sn['name_parsers'])}); {_names(NAME_CLASSERS)} put a W name into SEALING")
    sr = site_readers()
    w(f"SITE     {len(sr['readers'])} of the chain's {sr['chain_scripts']} scripts read the field site; read for R742: "
      f"{_names(sr['read_for_r742'])}; as recorded: {sr['holds']}")
    if not sr["holds"]:
        raise SystemExit(f"the readers of site are not as recorded: {sr}")
    pins = input_pins()
    if pins is None:
        w("INPUTS   the round's papers are not on this machine (LINA_R742_INPUTS): their pins are not checked")
    elif not all(pins.values()):
        raise SystemExit(f"the round's papers are not the pinned files: {pins}")
    else:
        w(f"INPUTS   the {len(pins)} papers are the pinned files")
    apins = article_pins()
    if apins is None:
        w("ARTICLE  the first edition of the Petras inscriptions is not on this machine (LINA_R742_ARTICLE): not "
          "checked")
    elif not all(apins.values()):
        raise SystemExit(f"the first edition of the Petras inscriptions is not the pinned file: {apins}")
    else:
        w("ARTICLE  the first edition of the Petras inscriptions is the pinned file")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r742", "post_hoc": True, "decisions": DECISIONS, "rules": RULES,
              "decided": "the lead, on the user's answer 3 of 2026-11-30 (DECISIONS)",
              "text": TEXT, "glosses": GLOSSES, "lone_signs": LONE_SIGNS, "open_variants": OPEN_VARIANTS,
              "flags_replaced": FLAGS_REPLACED, "flags": FLAGS, "new_facts": NEW_FACTS, "input_pins": INPUT_PINS,
              "article_pins": ARTICLE_PINS, "variant_notes": VARIANT_NOTES, "petras_dates": PETRAS_DATES,
              "earlier_inputs": EARLIER_INPUTS, "sealing_class": SEALING_CLASS, "admin_nodule": ADMIN_NODULE,
              "nodule_other": NODULE_OTHER, "cult_stone_object": CULT_STONE_OBJECT,
              "context_readers": CONTEXT_READERS, "name_classers": NAME_CLASSERS, "table_tests": TABLE_TESTS,
              "name_parsers": list(NAME_PARSERS), "site_readers": SITE_READERS,
              "lone_classes": LONE_CLASSES, "notes": NOTES,
              "g11_rows": [list(r) for r in rows], "g11_edit": edit, "step_h": hr, "lone_sign_census": ls,
              "annotations": {"r741": ann_pre, "r742": ann, "moves": moves},
              "corrections": {"r741": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r742": [len(log.rows), len(log.by_rec)]},
              "facts": {"r741": facts_pre, "r742": facts}, "z_class_supports": zc,
              "vocabulary": {"r741": vocabulary(pre), "r742": vocabulary(layer)},
              "scripts_and_nodules": sn, "site_readers_check": sr, "layer_strings": layer_strings(layer, log.rows),
              "layer": {"sha256": layer_sha, "changelog_sha256": log_sha, "committed": committed,
                        "r741_sha256": pre_sha, "r741_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r742_module": text_sha(ROOT / "analysis" / "r742_metadata_errata.py")}}
    result = _jsonable(result)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
