"""
R743 -- THE FIRST EDITION OF THE PETRAS INSCRIPTIONS READ WHOLE, AND THE REMAINING DOUBTS ABOUT FIELDS OUTSIDE THE
TEXT: STEP G12, AS DATA (post hoc)
====================================================================================================================

Why. R742's report closed with six questions, and the user answered on 2026-12-06: 'push it. Go ahead and push R742
(f6ee3ad) now.' and '2-6: yes each'. The fourth was: 'A round that reads the first edition for PE 1, PE 2, PE Zb 3
and PE Zc 4, and looks at the remaining metadata doubts (ten other Zg records tagged 'Stone object', PK Zg 22, PH Wg
45, KN Wy 43, two records without a site)? I recommend yes.' This module holds that round as data: what the lead
read, what the layer changes and what it leaves, each decision named as the lead's (DECISIONS) and each change with
the ground it rests on (RULES). Every change can be struck without touching the rest of the tables; a strike changes
the layer's bytes.

What was read. The first edition of the Petras inscriptions, Tsipopoulou and Hallager 1996 (SMEA 37, 7-46), which
R742 found and read in part, for PE Wy 5: its remaining pages, on the page images (it has no text layer), with the
entries of PE 1 (23, 25-30), PE 2 (23, 30-33), PE Zb 3 (23, 31, 34-36) and PE Zc 4 (18, 36-37) and their drawings.
The papers that the records' own links open were read for the two records without a site and for PK Zg 22 (of the
book that AN Zb 1's link opens, the chapter on the sanctuary and the section on Linear A, each whole), GORILA IV and
V for three of the records named Zg, and three sources found by open routes for this round (CMS XI and XII; Platon
1957). An independent reviewer made its own reading of the same sources before it saw the lead's (NOTES).

The rule. Where the first edition and Younger agree against the record, the text is corrected; where they differ,
the text stays and the difference is an open variant (R731's rule for dividers, which the layer has kept since for
every reading: KH 97a, KH 94, PE Zb 7 .a). A first draft of this module wrote two dividers at PE 1 on the first
edition alone; the independent review held that against the rule, and the draft was changed (DECISIONS).

Step G12 (after G11 and before H; change ids R743-01 to R743-05), five records:
  R743-01  PE Zb 3: the one token of eleven signs becomes two sign groups and a ligature, as the first edition and
           Younger have them.
  R743-02  PE Zc 4: the record held two readings of the same two signs as text; it takes the one that the first
           edition holds most likely, and the other is an open variant.
  R743-03  AN Zb 1: the site, which was empty, is 'Anemospilia'.
  R743-04  IN Zb 1: the site, which was empty, is 'Inatos'.
  R743-05  PK Zg 22: the support 'Stone object' becomes 'Clay object' (the record's own pictures show the first
           edition's pierced clay disc).
Besides the step: R654's open variant on PE 1's first line is settled (the edition has the two words that the layer
has since step F); five new open variants (PE 1: the edition's two dividers; PE 2: its four signs and two sign
groups in the gap; PE Zb 3: the divider of its drawings; PE Zc 4: its other reading; PK Zg 22: its signs against
Younger's VIN); notes on three inherited variants (PE 2; PE Wy 5, where a sentence of R742's is too broad; CR Zg 3,
whose source says of CMS XI, read in this round, that it is not held); five flag texts replaced in place (PE 2, PE Zg
5 and PH Wy 42; CR Zg 3 and SAM We 4, which said that CMS XI, or CMS, is not held: the two that the round's
second review found); and eleven new flags (one per changed field; the concordance
of PK Zg 22 and PK Zb 24, settled; six empty contexts, examined and left empty: PE 1, PE 2, AN Zb 1, IN Zb 1, PK Zg
22 and PK Zb 24). Not changed, each for the reason that NOTES gives: the tokens of PE 1 and PE 2; those six contexts
(whether the layer follows the site's convention for a date across two periods is put to the user); five
other records with a token '≈' of its own; PH Wg 45 and KN Wy 43 (no open copy of their editions was found); SI Zg
1's site and CR Zg 3's; KH Zc 106; the ten other records named Zg that keep 'Stone object'.

R710's build applies the module behind build(with_r743): it forks a tenth time, after step G11, runs R742's tail on
the copy (which gives the inherited annotations), then step G12, R732's step H, unchanged, and annotate() here,
which re-checks every inherited annotation against the new layer. main() reads build() and build(with_r743=False),
R742's layer, and writes the census of the step.

Claim ceiling. Bookkeeping of what printed sources say of twelve records, and of a thirteenth what is held. No reading
of the script, no value, no name and no affiliation is claimed. The decisions are the lead's, on the user's answer;
post hoc.
Usage: r743_petras_first_edition_errata.py. Local inputs, never committed: the site's papers and pictures
(LINA_R742_INPUTS, as R742), the first edition (LINA_R742_ARTICLE, as R742) and the round's own downloads
(LINA_R743_SOURCES); without them the pins are not checked and the census still runs.
"""
from __future__ import annotations

import collections
import copy
import hashlib
import html
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_DIR = ROOT / "reports" / "r743"
OUT_JSON = OUT_DIR / "petras_first_edition_errata.json"
OUT_RESULTS = ROOT / "analysis" / "r743_petras_first_edition_errata_results.txt"
SOURCES = Path(os.environ.get("LINA_R743_SOURCES", ROOT / "data" / "intake" / "local" / "r743" / "sources"))
# the site's copy of Younger's commentary, one file per record (as R736; never committed)
COMMENTARY = Path(os.environ.get("LINA_YOUNGER_COMMENTARY", ROOT / "data" / "intake" / "local" / "r736" / "commentary"))
PRE_R743_SHA256 = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"     # R742's layer
PRE_R743_LOG_SHA256 = "a6db861b3d6d64389dbdfd48a3d08accd03ef89fdc6436c0c3e0ea0ba8883ae7"  # R742's change log
LISTS = ("words", "transliteratedWords", "translatedWords")
STRINGS = ("parsedInscription", "transcription")
TEXT_FIELDS = LISTS + STRINGS
METADATA_FIELDS = ("support", "site")     # the fields outside the text that step G12 changes
METADATA_KINDS = {"support": "support_metadata", "site": "site_metadata"}
FLAG_KIND_OF = {"support": "support_changed", "site": "site_changed"}
NL = "\n"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
ALT = "≈"                                    # the site's token between two readings
EARLIER_STEPS = {"A", "B", "B2", "C", "E", "F", "G", "G2", "T", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10",
                 "G11"}
VARIANT_STATUSES = ("OPEN_EDITION", "OPEN_EDITION_VS_YOUNGER")
REPLACED_FLAG_KINDS = ("uncounted_gap", "duplicate_record", "support_changed", "attribution_disputed",
                       "younger_later_text")
READS = ("alternative_without_its_divider",)


def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R742 = _load_mod("r742_for_r743", "analysis/r742_metadata_errata.py")      # pinned; read, never re-run
_R741 = _R742._R741
_R740 = _R741._R740
_R738 = _R740._R738
_R737 = _R738._R737
PAPERS = _R742.INPUTS                             # the site's papers and pictures (LINA_R742_INPUTS)
ARTICLE, ARTICLE_PINS, ARTICLE_BYTES = _R742.ARTICLE, _R742.ARTICLE_PINS, _R742.ARTICLE_BYTES


def show(tokens: list) -> str:
    return _R741.show(tokens)


# glyphs (each constant is asserted against the record it stands in by the edits' own 'before' tokens)
KA, A, SE, SI, NA = "\U0001063E", "\U00010607", "\U00010608", "\U00010624", "\U00010605"
KI, TA, JA, RA = "\U00010638", "\U00010633", "\U00010631", "\U00010634"
VIR, ZA = "\U00010647", "\U0001060D"              # A 100/102 (the site's sign name VIR+[?]); AB 17
VIR_LABEL = "VIR+[?]"
LIGATURE = VIR_LABEL + "+ZA"

G12_CHANGES = tuple(f"R743-{i:02d}" for i in range(1, 6))
_SMEA = ("Tsipopoulou and Hallager 1996, the first edition ('Inscriptions with Hieroglyphs and Linear A from Petras, "
         "Siteia', SMEA 37, 7-46; read on the scan that the excavation project posted, as the Wayback Machine holds "
         "it: in part for R742, the remaining pages for R743)")
_QUESTION4 = ("'A round that reads the first edition for PE 1, PE 2, PE Zb 3 and PE Zc 4, and looks at the remaining "
              "metadata doubts (ten other Zg records tagged 'Stone object', PK Zg 22, PH Wg 45, KN Wy 43, two records "
              "without a site)? I recommend yes.'")
_ANSWER4 = ("the lead's decision of 2026-12-08 on the user's answer of 2026-12-06, '2-6: yes each', to the fourth of "
            "the questions that closed R742's report (" + _QUESTION4 + ")")
_DECIDED = "The lead's decision of 2026-12-08"
_DECIDED_2 = "The lead's decision of 2026-12-11"
_STRIKE = ("R743: the lead's decision of 2026-12-08, on the user's answer of 2026-12-06 to question 4 of R742's "
           "report ('2-6: yes each'); it can be struck")
_DFZ = "Del Freo and Zurbach 2011 (BCH 135; read on Persée's page image for R740)"
_ARCHANES = ("the book that the record's own link opens (papers/ANZb1.pdf, a scan without a text layer, read on the "
             "page image: Yannis Sakellarakis and Efi Sapouna-Sakellaraki, 'ARCHANES', 'MINOAN CRETE IN A NEW "
             "LIGHT', 'VOLUME I' on its title page, 'AMMOS PUBLICATIONS', 'ELENI NAKOU FOUNDATION'; its copyright "
             "line '© 1997, Yannis & Efi Sakellarakis'; the printed page is the PDF page + 1)")
_PERNA = ("Perna 2011, the first edition and the record's own link (papers/INZb1.pdf: M. Perna in A. Kanta and K. "
          "Davaras (eds), ΕΛΟΥΘΙΑ ΧΑΡΙΣΤΗΙΟΝ, Heraklion 2011, 42-43)")
_SCHOEP = "Schoep 1998, the first edition (in J.A. MacGillivray et al., BSA 93; papers/PKZb24.pdf)"
# R742's quotations of pp. 7 and 42; the page has a dash where R742's table of p. 7 prints a hyphen
_P7 = _R742.PETRAS_DATES[0][2].rstrip(".").replace(" - ", " – ")
_P42 = "The tablets most probably belong to the (early) LM IB destruction"
if ((_R742.PETRAS_DATES[0][1], _R742.PETRAS_DATES[1][1]) != ("7", "42") or _P7.count(" – ") != 1 or " - " in _P7
        or not _R742.PETRAS_DATES[1][2].startswith(_P42)):
    raise AssertionError("R742's quotations of pp. 7 and 42 of the first edition are not the ones built on here")

RULES = {
    "edition_and_younger": "the first edition and Younger agree against the record: the layer's rule for a correction "
                           "since R731, there with GORILA as the edition (R743-01 PE Zb 3)",
    "first_edition_preferred_reading": "the first edition gives two readings of the same signs and says which it "
                                       "holds most likely; Younger gives both and prefers neither; the record held "
                                       "both as text (R743-02 PE Zc 4)",
    "the_records_own_link": "the paper that the record's own link opens says where the object was found, and the "
                            "field is empty (R743-03 AN Zb 1, R743-04 IN Zb 1)",
    "first_edition_and_the_records_picture": "the record's own pictures are the first edition's photograph and "
                                             "drawing of one of its objects, and the edition says what that object "
                                             "is made of (R743-05 PK Zg 22)",
}

DECISIONS = {
    "the user's answers of 2026-12-06": "'push it. Go ahead and push R742 (f6ee3ad) now.' and '2-6: yes each', to the "
        "six questions that closed R742's report. 4 is this round: " + _QUESTION4 + " 1 was the push of R742; 2 keeps "
        "R742's decisions, none is struck; 3, a registered successor to R712 with a design of its own for C16's "
        "question, comes after this round by the lead's ordering (this round may still change the fields that such a "
        "design reads); 5 and 6 go to the site's pull request and are not this module",
    "what the step changes and what it leaves": "the lead's: step G12 changes five records, two in their text and "
        "three in a field outside it, each because a source read in this round says so and no source held says "
        "otherwise. Where the first edition and Younger differ, the text stays and the difference is an open variant, "
        "the layer's rule since R731: PE 1's two dividers, PE 2's four signs and two sign groups, and PK Zg 22's "
        "signs; so is PE Zb 3's divider, which the edition's drawings have against its own printed text and Younger. "
        "A first draft of 2026-12-07 wrote PE 1's two dividers as text, on the first edition's print and drawings "
        "against Younger; the round's independent review held that against the rule and against the like places that "
        "the layer leaves open (sixteen records hold an open variant in which an edition has a divider that Younger "
        "lacks, KH 97a among them, where a first edition has a comma and a stroke), and the lead took the review's "
        "side on 2026-12-08",
    "PE 1 (the text is not changed)": "the lead's: R654's open variant on the segmentation of line 1 is settled, since "
        "the first edition, the page that R654's table names as what would settle it, has the two words that the "
        "layer has since step F; the two dividers that the edition prints and draws and Younger has not are a new "
        "open variant. Not taken: to write the dividers (above). Whether an edition's divider should be written "
        "against Younger where its print and its drawing agree is a rule for a class of places, and a question for "
        "the user",
    "PE 2 (the text is not changed)": "the lead's: the token keeps Younger's one group and its one [?]; the first "
        "edition's four signs in the gap, and the two sign groups that its count makes of the line (its normalised "
        "drawing has them on two rows), are an open variant, as at KH 94; the flag uncounted_gap says what the "
        "edition counts. The edition's printed line alone can be read as one group, as GORILA's notation would have "
        "it, which is one more ground to leave the token. Not taken: four [?] in the one token (the edition's count "
        "inside Younger's group, "
        "a reading that neither has), and two tokens (the edition against Younger)",
    "PE Zb 3's sign groups (R743-01)": "the lead's: three tokens, as the first edition and Younger have them; the "
        "ligature as one token, VIR+[?]+ZA, the layer's form of a complex sign. Not taken: a divider token between "
        "the two sign groups, which the edition's drawings have and its printed text and Younger have not (an open "
        "variant)",
    "PE Zc 4's reading (R743-02)": "the lead's: the first edition's preferred reading as the record's one word, and "
        "the other reading an open variant. Not taken: Younger's order (]A-JA[ first), who states no preference; and "
        "to keep both readings as text, which counts two signs as four",
    "the two sites (R743-03, R743-04)": "the lead's: 'Anemospilia' and 'Inatos', new values of the field, each from "
        "the paper that the record's own link opens, on the ground on which step G11 gave PETS Wc 'Petsophas' (R742): "
        "the record's own name and a source that names the place. A find place alone does not give the value: the "
        "libation tables found on Petsophas keep 'Palaikastro', the site of their name. That the AN of AN Zb 1 stands "
        "for Anemospilia is the lead's inference from the record's link. Not taken for AN Zb 1: the value of the "
        "records named ARKH, under which Del Freo and Zurbach 2011 file an unpublished vase that is, on the lead's "
        "reading, the sanctuary's other inscribed vessel",
    "PK Zg 22 (R743-05)": "the lead's: the support 'Clay object', the material that the first edition gives for the "
        "disc, which the record's own pictures show; the concordance with PK Zb 24, which R740 and R742 held "
        "uncertain, is settled by those pictures, and a flag of the kind concordance_uncertain_resolved follows the "
        "older flag on each of the two records, which stands as written (R735's form); the first edition's signs "
        "against Younger's VIN are an open variant. Not taken: 'Nodule', which step G11 took at PH Wy 42 from "
        "Younger's list of supports (that list does not name this piece); and 'Label', which the edition offers with "
        "'perhaps'",
    "the six contexts": "the lead's: the layer writes a context only where a source gives, without reserve and in a "
        "value of the field, the date of the find context or of the piece by its find place, as step G11's three "
        "rows do (PE Zg 6, PE Wy 5 and, for the piece, MA Zb 15). Six empty contexts were examined and stay empty, "
        "each with a flag of the kind context_kept_empty that gives the source's words: PE 1 and PE 2 (a surface "
        "level with mixed pottery; the editors' LM IB is an inference with a reserve), PK Zg 22 (a surface find), AN "
        "Zb 1 (the book dates the sanctuary's vases to 'the MM IIB-IIIA phase' and does not say where the piece was "
        "found), IN Zb 1 (the catalogue dates the vase to the Neopalatial period) and PK Zb 24 (the edition has the "
        "handle from 'LM II–III A1 levels'). The last three have a date that is no single value of the field: "
        "across two of its values (AN Zb 1), wider than any (IN Zb 1), or across two periods of which it has a "
        "value for one (PK Zb 24). The site's own data renders such a context, as a rule, by the later value; by "
        "that PK Zb 24 would be LMIIIA, "
        "IN Zb 1 LMI and, if its piece is from a room, AN Zb 1 MMIIIA. Not taken in this round: to write them so. "
        "Whether the layer's own rows follow the site's convention is a rule for a class and a question for the "
        "user, and it bears on the design that the user's answer 3 orders, which reads this field",
    "PE Wy 5's note": "the lead's: R742's sentence on PE Wy 5's open variant, that the layer lacks a form that settles "
        "a variant with the record's text standing, is too broad (R729 settled six variants so, and R743 settles PE "
        "1's); a note on the variant says what the layer does lack, a form that settles a variant for its baseline. "
        "The variant stays open. Not taken: such a form (a lead)",
    "the other records with a token '≈'": "the lead's: not changed. TRY Zb 1 is the same case as PE Zc 4 (two "
        "readings of the same two signs), but its edition is not held and Younger states no preference; the others "
        "are other cases (NOTES)",
    "three sentences on what is held that this round overtook":
        "the lead's, of 2026-12-11, after the round's second review found them: CR Zg 3's flag attribution_disputed "
        "and the source of its open variant say that CMS XI is not held, and SAM We 4's flag that CMS is not held, "
        "while this round holds CMS XI and XII and read CMS XI no. 311 for CR Zg 3. CR Zg 3's flag is replaced in "
        "place and says what the volume has: the entry, with its 'Unbek. Herkunft'; the record's own pictures, which "
        "are the number's; and a passage of the volume's introduction that the data review found in its seventh "
        "round, where the print has 'Nr. 331' for the limestone amygdaloid (a misprint for 311, on the reviewers' "
        "and the lead's reading; the grounds are in the flag). Its open variant gains a note (an inherited variant's "
        "own fields are not rewritten); SAM We 4's flag names the volume that is not held. No field of either record "
        "changes. Not taken: to leave the sentences in the layer and to say in the documents that they are "
        "overtaken, as the layer's README does for two sentences that R739's census overtook: this round rebuilds "
        "the layer, and what overtakes them, a reading and a holding, is its own. Not taken either: a change of the "
        "record's tokens, of its support or of its site; the volume prints no reading and names no find place, and "
        "the open variant stands",
    "striking a decision": "each of the lead's decisions above can be struck without touching the rest of the tables; "
        "a strike changes the layer's bytes, so it costs one more chain",
}

# ------------------------------------------------------------------------------------------- step G12: the text
_PEZB3_REF = (
    _SMEA + ", 34 ('The inscription is completely preserved and consists, as it appears, of two sign groups and a "
    "ligatured ideogram: AB 08-77-60 AB 67-59-06-41-57-09 AB 100/102+17', '(A-KA-RA KI-TA-NA-SI-JA-SE HOMO+ZA)'; n. "
    "22: 'Thus the inscription has no numerals') and 36 ('The ligature AB 100/102+17 of the second scribe is "
    "unique'); Younger PE Zb 3, in both states of his page: 'A-KA-RA KI-TA-NA-SI-JA-SE VIR+ZA' ('the ligature is "
    "unique'); the eleven signs as one word are the site's alone; " + _ANSWER4)
_PEZC4_REF = (
    _SMEA + ", 36 ('Decoration: two signs in Linear A'; 'The inscription is only partially preserved and reads: 1. "
    "]AB 57-41[ or ]AB 08-57[', '(]JA-SI[ or ]A-JA[)', the bracket before JA a half bracket here and wherever the "
    "edition writes JA-SI; 'As an inscription this sherd should preferably be read ]A-JA[, but the first reading is "
    "for two reasons most likely to be correct one, considering the artifact as a sherd from a complete vase'; 'In "
    "this ceramically most probable position (fig. 14a) the inscription must be read ]JA-SI[, and this seem "
    "confirmed by the paint'), 37 ('there can be little doubt that the second sign must be AB 41 (SI)'; fig. 14 d, "
    "the normalised drawing, has ]JA-SI[ alone) and 44-45 (fig. 17, the edition's table of the signs of the Petras "
    "inscriptions: under PE Zc 4 it has a sign in the rows AB 41 SI and AB 57 JA, and none in the row AB 08 A); "
    "Younger PE Zc 4, in both states of his page: ']A-JA[ or ]JA-SI[ ?'; " + _ANSWER4)

_REF = {
    "ANZb1.site": _ARCHANES + ", 333, in its section on Linear A: 'As we have already noted, incised Linear A signs "
                  "were also found at Anemospilia, where they occur moreover on pithoi (fig. 297)'; the record's own "
                  "picture is the larger photograph of fig. 297; the record's name has AN, which on the lead's "
                  "reading stands for Anemospilia; the name AN Zb 1 is in no other source held (neither state of "
                  "Younger's pages has it, and the list of " + _DFZ + ", 86, has no document under AN; it files under "
                  "ARKH an unpublished vase, 'ARKH Zb <10>', which on the lead's reading is the sanctuary's other "
                  "inscribed vessel, the clay basket of its east room: 290, 333); the field was empty; " + _ANSWER4,
    "INZb1.site": _PERNA + ", headed 'ΕΠΙΓΡΑΦΗ ΓΡΑΜΜΙΚΗΣ ΓΡΑΦΗΣ Α ΑΠΟ ΤΟ ΣΠΗΛΑΙΟ ΤΗΣ ΕΙΛΕΙΘΥΙΑΣ ΣΤΗΝ ΙΝΑΤΟ "
                  "(ΤΣΟΥΤΣΟΥΡΟΣ)', with the name INA Zb 1; the same volume's catalogue of the vases, no. 18 (55): "
                  "'Σπήλαιο Ινάτου. 7/9/1962'; Younger's heading 'INATOS, CAVE OF EILEITHYIA' in the last state of "
                  "his page; " + _DFZ + ", 86 ('IN Zb 1'); the field was empty; " + _ANSWER4,
    "PKZg22.support": _SCHOEP + ", 266 ('WY 22', 'Part of a pierced clay disc was found by Iseut Cronin about 200 m "
                      "northeast of Block B'), 265 (fig. 21, with the caption 'Inscribed disc and sherds from "
                      "Palaikastro 1994, (a) Wy22, (b) Zb24 (c) Zb23') and plate 50 ('(a) Wy22; (b) Zb23; (c) "
                      "Zb24'): the record's own photograph is the photograph (a) of the plate and its drawing the "
                      "disc of fig. 21, (a) in the caption, so the record is the disc, the edition's Wy 22, and not "
                      "the handle, its Zb 24; " + _DFZ + ", 91, give the same plate for the document ('PK Wy 22', "
                      "'SCHOEP 1998, p. 266-267, fig. 21, pl. 50a'); no source held says that the object is of "
                      "stone (the site's 'Stone object' is the gloss of the class Zg in Younger's list of supports, "
                      "'Zg = stone objects', in the singular, and the name PK Zg 22 is his); " + _ANSWER4,
}


def _meta(rid: str, field: str, old: str, new: str) -> tuple:
    return (METADATA_KINDS[field], field, old, new, _REF[f"{rid}.{field}"])


TEXT = {
    "PEZb3": {
        "changes": ["R743-01"], "after_steps": [], "rule": "edition_and_younger",
        "edits": [("sign_groups_as_both_editions", LISTS, 0,
                   [(A + KA + RA + KI + TA + NA + SI + JA + SE + VIR + ZA, "A-KA-RA-KI-TA-NA-SI-JA-SE-VIR+[?]-ZA",
                     "A-KA-RA-KI-TA-NA-SI-JA-SE-VIR+[?]-ZA")],
                   [(A + KA + RA, "A-KA-RA", "A-KA-RA"),
                    (KI + TA + NA + SI + JA + SE, "KI-TA-NA-SI-JA-SE", "KI-TA-NA-SI-JA-SE"),
                    (VIR + ZA, LIGATURE, LIGATURE)])],
        "strings": {},
        "ref": _PEZB3_REF,
        "evidence": "The record's text is one token of eleven signs, A-KA-RA-KI-TA-NA-SI-JA-SE-VIR+[?]-ZA, the "
                    "site's (both of its data sets held have the one word). The first edition (34) has 'two sign "
                    "groups and a ligatured ideogram', AB 08-77-60, AB 67-59-06-41-57-09 and AB 100/102+17, "
                    "'(A-KA-RA KI-TA-NA-SI-JA-SE HOMO+ZA)', and Younger, in both states of his page, the same "
                    "three: 'A-KA-RA KI-TA-NA-SI-JA-SE VIR+ZA'. The edition and Younger agree against the record. "
                    "The token becomes three: A-KA-RA, KI-TA-NA-SI-JA-SE and VIR+[?]+ZA. The third is the ligature "
                    "as one token of two glyphs, A 100/102 and AB 17, with '+' between the layer's name of the "
                    "sign, VIR+[?], and ZA: the layer's form of a complex sign (step G2 writes the stored glyphs' "
                    "labels joined by '+'; PE Ws's GRA+TI+E is step G3's, and KH 8 .3's VIR+[?]+[ ], whose second "
                    "element is lost, step G8's). The edition's HOMO is its own suggestion for AB 100/102 (29 n. "
                    "16); the layer keeps the site's name of the sign. The glosses are the labels, as the site "
                    "glossed the one word with its label. No glyph string changes: the strings carry no word "
                    "division. Not marked: the edition's two scribes (36: 'The first eight signs (A-KA-RA, "
                    "KI-TA-NA-SI-JA)' by one, SE 'and the «ideogram»' 'by a different scribe'). The eleven-sign "
                    "token leaves the record's words, and A-KA-RA and KI-TA-NA-SI-JA-SE enter them. A divider "
                    "between the two sign groups, which the edition's two drawings have and its printed text and "
                    "Younger have not, is an open variant (OPEN_VARIANTS)."},
    "PEZc4": {
        "changes": ["R743-02"], "after_steps": [], "rule": "first_edition_preferred_reading",
        "edits": [("one_reading_as_the_first_edition", LISTS, 0,
                   [(LACUNA + A + JA + LACUNA, "A-JA", "A-JA"), (ALT, ALT, ALT),
                    (LACUNA + JA + SI + LACUNA, "JA-SI", "JA-SI")],
                   [(LACUNA + JA + SI + LACUNA, "JA-SI", "JA-SI")])],
        "strings": {
            "parsedInscription": [(LACUNA + A + JA + LACUNA + " " + ALT + " " + LACUNA + JA + SI + LACUNA,
                                   LACUNA + JA + SI + LACUNA)],
            "transcription": [(LACUNA + A + JA + LACUNA + " " + ALT + " " + LACUNA + JA + SI + LACUNA,
                               LACUNA + JA + SI + LACUNA)],
        },
        "string_kind": "one_reading_as_the_first_edition",
        "ref": _PEZC4_REF,
        "evidence": "The sherd has two painted signs ('Decoration: two signs in Linear A', 36; 'Sherd with two "
                    "painted signs, from the shoulder of a closed vase, probably a jug or stirrup jar', 18). The "
                    "first edition gives two readings of the same two signs, by the way the sherd is held: ']AB "
                    "57-41[ or ]AB 08-57[', '(]JA-SI[ or ]A-JA[)'. It prefers the first: 'As an inscription this "
                    "sherd should preferably be read ]A-JA[, but the first reading is for two reasons most likely "
                    "to be correct one, considering the artifact as a sherd from a complete vase' (36): the sherd "
                    "is thicker upwards, where it bends towards the neck ('In this ceramically most probable "
                    "position (fig. 14a) the inscription must be read ]JA-SI[, and this seem confirmed by the "
                    "paint'), and by the paint 'there can be little doubt that the second sign must be AB 41 (SI)' "
                    "(37). It gives that reading alone twice more: in its normalised drawing (fig. 14 d) and in "
                    "its table of signs (fig. 17, 44-45), which has for PE Zc 4 a sign in the rows AB 41 SI and AB "
                    "57 JA and none in the row AB 08 A. Younger, in both states of his page, prints ']A-JA[ or "
                    "]JA-SI[ ?', the A of the first and the SI of the second underlined: the order turned, a "
                    "question mark, no preference, so nothing of his is set aside. The record held both readings "
                    "as text, ]A-JA[ ≈ ]JA-SI[, with the site's '≈' for Younger's 'or': three tokens, two words "
                    "and four sign glyphs for two signs on the sherd, so that a count of words or of signs took "
                    "the sherd twice. The record takes the edition's preferred reading as its one word, JA-SI with "
                    "a lacuna on each side of its glyph (step H writes the break marks, ]JA-SI[), and the other "
                    "reading, ]A-JA[, is an open variant; both glyph strings lose the first reading and the '≈'. "
                    "The edition prints the bracket before JA as a half bracket wherever it writes JA-SI (36, 37) "
                    "and as a whole bracket in its line of sign numbers; the layer's break mark does not tell the "
                    "two apart. Step H writes one row for the record, at token 0, where it wrote two. Five other "
                    "records hold a token '≈' of its own; they are not changed (NOTES)."},
    "ANZb1": {"changes": ["R743-03"], "after_steps": [], "rule": "the_records_own_link",
              "metadata": [_meta("ANZb1", "site", "", "Anemospilia")]},
    "INZb1": {"changes": ["R743-04"], "after_steps": [], "rule": "the_records_own_link",
              "metadata": [_meta("INZb1", "site", "", "Inatos")]},
    "PKZg22": {"changes": ["R743-05"], "after_steps": ["E", "T", "G4"], "rule": "first_edition_and_the_records_picture",
               "metadata": [_meta("PKZg22", "support", "Stone object", "Clay object")]},
}


def _rows(rid: str) -> list:
    """The change-log rows that TEXT[rid]'s token edits write, as [step, kind, locus, before, after] (apply_record's
    formula, which is R741's)."""
    spec, out = TEXT[rid], []
    for kind, fields, i, before, after in spec.get("edits", []):
        col = fields.index("transliteratedWords") if "transliteratedWords" in fields else 0
        locus = f"token {i}" if len(before) == 1 else f"tokens {i}-{i + len(before) - 1}"
        if fields != LISTS:
            locus = f"{', '.join(fields)} {locus}"
        out.append(["G12", kind, locus, show([t[col] for t in before]), show([t[col] for t in after])])
    return out


# what step H writes on the new layer against R742's, keyed by (record, token index): rows that go, come and change
H_GONE = [("PEZc4", 2, "JA-SI", "]JA-SI[")]
H_ADDED: list = []
H_CHANGED = [("PEZc4", 0, "A-JA", "]A-JA[", "JA-SI", "]JA-SI[")]

# ------------------------------------------------------------ the inherited variant that the first edition settles
# R654's variant on the segmentation of PE 1's first line. No row of step G12 settles it: the layer has had the two
# words since step F (R728), and the page that R654's table names as what would settle the variant is read now. The
# variant moves to resolved_variants whole, with R729's 'layer' entry (KN Za 10's form), whose note the resolution
# marks as describing the earlier layer (IO Za 2's form).
RESOLVED_VARIANTS = {
    "PE1": [{
        "match": {"locus": "line 1 segmentation", "source_prefix": "r635/r636"},
        "decision": "R635-PE1",
        "rows": [["F", "word_division", "token 0", "U-KA-RE-A-SE-SI-NA", "U-KA-RE A-SE-SI-NA"]],
        "since": "R728's step F",
        "reading": ["U-KA-RE", "A-SE-SI-NA"],
        "glosses": ["U-KA-RE", "A-SE-SI-NA"],
        "reads": "alternative_without_its_divider",
        "ref": "R743: the first edition (Tsipopoulou and Hallager 1996, read for this text in R743) is the page that "
               "R654's table names as what would settle the variant ('SigLA drawing or edition page'). It has two "
               "words: '.1 U-KA-RE, A-SE-SI-', '.2 NA, KU-PA-RI HOMO 50[' (28), 'an «introduction formula» in two "
               "«words»' (29). They are the layer's two tokens since step F (R728), which followed Younger. So the "
               "segmentation is settled as the alternative has it. The alternative's divider after U-KA-RE, and a "
               "second one after A-SE-SI-NA, are not written: they are the first edition's against Younger, R743's "
               "open variant on these lines. R729's 'layer' note above describes the state before R743: the first "
               "edition is read now, and it draws a stroke at each of the two places that the note names. "
               + _DECIDED,
    }],
}

# ------------------------------------------------------------------------------------------- new open variants
OPEN_VARIANTS = {
    "PE1": [{
        "locus": "lines .1-.2 (after tokens 0 and 1)",
        "baseline": "no divider after U-KA-RE or after A-SE-SI-NA (Younger, in both states of his page: one row, "
                    "'.1-2 | U-KA-RE A-SE-SI-NA'; the record follows him since step F)",
        "alternative": "a word divider (U+10101) after U-KA-RE and one after A-SE-SI-NA (the first edition: a comma "
                       "at each place in its transliteration and a short free-standing stroke at each place in both "
                       "of its facsimiles)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R743: " + _SMEA + ", 28 (the transliteration: '.1 U-KA-RE, A-SE-SI-', '.2 NA, KU-PA-RI HOMO 50[': "
                  "a comma after U-KA-RE and one after NA, and no other in the text of PE 1), 26-27 (figs 11a and "
                  "11b: the facsimile beside the photograph and the facsimile line by line each have a short "
                  "free-standing stroke after RE on line 1 and after NA at the head of line 2; the normalised "
                  "drawing of fig. 11b parts the two words by a blank) and 29 ('an «introduction formula» in two "
                  "«words»') against Younger PE 1 in both states of his page ('.1-2 | U-KA-RE A-SE-SI-NA', no "
                  "divider) and every field of the record. R729's note on R654's variant (the segmentation of line "
                  "1) names free-standing strokes after RE and after NA in the site's facsimile and photograph, in "
                  "SigLA's tracing and in a photograph on Wikimedia Commons. A comma is not everywhere a divider in "
                  "this edition: at PE 2 it prints one after a fraction sign that another entry follows on the line, "
                  "where its drawings have no stroke; at PE 1 the two commas stand where the two strokes are drawn. "
                  + _DECIDED + " (an open variant; no divider token is written: where an edition has a divider and "
                  "Younger has none, the layer records an open variant and leaves the text, R731's rule, as at KH "
                  "97a, where a first edition of 2007 has a comma in its transliteration and a small stroke in its "
                  "drawing)",
    }],
    "PE2": [{
        "locus": "line .2 (token 5)",
        "baseline": "RU-PI-[?]-*305-MI: one sign group with a gap that is not counted (Younger, in both states of "
                    "his page: one row, '.2 | RU-PI[ ]-*305-MI | 1 | F'; the record follows him)",
        "alternative": "four signs in the gap that are seen and not read, and two sign groups that break off at the "
                       "gap, RU-PI-[ and ]-*305-MI (the first edition: 'RU-PI-[ .... ]-*305-MI', four points, and "
                       "four traces in both of its facsimiles; two sign groups by its count of the sign groups, "
                       "which the two rows of its normalised drawing fit)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R743: " + _SMEA + ", 30 ('The inscription consists of at least eight sign groups followed by "
                  "numerals and/or fractional signs'; the transliteration of line .2 has 'RU-PI-[ .... ]-*305-MI', "
                  "four points between the brackets, and the line of sign numbers 'AB 26-39-[ vest ]-A 305-AB 73'), "
                  "32-33 (figs 12a and 12b: both facsimiles draw four traces between PI and A 305; the normalised "
                  "drawing of fig. 12b sets each sign group or its traces on a row of its own, eight rows, with a "
                  "ninth that holds the numeral and the fraction of the first entry under the next line's label, "
                  "and has two rows there, 'RU PI [' with no "
                  "numeral and '-] A 305 MI' with the 1 and the fraction) and 41 (the edition's own use of a point "
                  "between brackets: 'H 040+[.]' on the medallion PE H 1, for a sign that is there and is not "
                  "transcribed) against Younger PE 2 in both states of his page (one row: '.2 | RU-PI[ ]-*305-MI | "
                  "1 | F') and every field of the record, whose glyph has one lacuna there (step H's "
                  "RU-PI-[?]-*305-MI; the flag uncounted_gap). The printed line alone does not say two groups: a "
                  "hyphen on each side of bracketed points is, in GORILA's use, one group with lost signs inside "
                  "(the layer's one token at PK Za 11 and at KN Za 10), and so read the line is Younger's one group, "
                  "but for the count of the signs. That the editors mean two follows from their count, which is "
                  "reached only if the two are counted apart (the lead's reckoning: the eight rows with signs of "
                  "the normalised drawing, the traces of line .1, these two and five more); the drawing's two rows "
                  "under one line label fit it. SigLA has two words there "
                  "too, RU-PI-[?] and SA-*305-MI (R654's open variant, with R729's note; the edition has no SA). "
                  + _DECIDED + " (an open variant; the token does not change, as at KH 94, where the first edition "
                  "has two broken lines and the record Younger's one group)",
    }],
    "PEZb3": [{
        "locus": "line .1 (between tokens 0 and 1)",
        "baseline": "no divider between A-KA-RA and KI-TA-NA-SI-JA-SE (the first edition's printed text, 34: a blank "
                    "between the sign groups in its line of sign numbers and in its transliteration, no comma and no "
                    "dot; Younger, in both states of his page)",
        "alternative": "a word divider (U+10101) between A-KA-RA and KI-TA-NA-SI-JA-SE (the first edition's two "
                       "drawings, fig. 13b, 35: a short free-standing stroke between RA and KI, in the facsimile "
                       "1:1 and in the row of normalised signs)",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R743: Tsipopoulou and Hallager 1996, 34-36 and fig. 13b (35). The edition draws the stroke twice, "
                  "in its facsimile and in the row in which the editors set the signs in normalised forms, which is "
                  "their own reading of the text, and prints no mark for it: its text of the inscription has a blank "
                  "between the sign groups, where at PE 1 it prints a comma at each of the two strokes that it "
                  "draws (28, with figs 11a and 11b) and its normalised drawing there has none; its comment "
                  "writes '(A-KA-RA, KI-TA-NA-SI-JA)' in running prose (36) and says nothing of a divider. The "
                  "variant rests on the two drawings: the edition's photograph (fig. 13b), a halftone in the scan, "
                  "does not show whether a stroke stands there (the independent reviewer's reading of an enlarged "
                  "clip). Younger prints no divider ('A-KA-RA KI-TA-NA-SI-JA-SE VIR+ZA'). " + _DECIDED + " (an "
                  "open variant; no divider token is written)",
    }],
    "PEZc4": [{
        "locus": "token 0",
        "baseline": "]JA-SI[ (the first edition's first reading, ']AB 57-41[', which it holds 'most likely to be "
                    "correct one'; its normalised drawing, fig. 14 d, 37, and its table of signs, fig. 17, 44-45, "
                    "have this reading alone)",
        "alternative": "]A-JA[ (the first edition's other reading, ']AB 08-57[', the sherd held the other way: 'As an "
                       "inscription this sherd should preferably be read ]A-JA[', 36; Younger prints it first: "
                       "']A-JA[ or ]JA-SI[ ?')",
        "status": "OPEN_EDITION",
        "source": "R743: Tsipopoulou and Hallager 1996, 36-37, fig. 14, and 44-45, fig. 17: two painted signs, read "
                  "]JA-SI[ or ]A-JA[ by the position of the sherd; the editors hold the first for the more likely, "
                  "from the sherd's thickness ('In this ceramically most probable position (fig. 14a) the "
                  "inscription must be read ]JA-SI[', the bracket before JA a half bracket in the print) and from "
                  "the paint. Younger, in both states of his page, prints both with a question mark and states no "
                  "preference. The record held both as text (]A-JA[ ≈ ]JA-SI[); since step G12 (R743-02) it holds "
                  "the edition's preferred reading, and this variant the other. " + _DECIDED,
    }],
    "PKZg22": [{
        "locus": "token 0",
        "baseline": "VIN (Younger, in both states of his page: 'VINum [[VINum]]', the second erased; the record's "
                    "token follows him, and its transcription holds the second VIN too)",
        "alternative": "no sign that the first edition reads as the WINE logogram: 'at least three signs', a top "
                       "sign that 'is a hapax', a sign in the centre that 'is probably erased' and a bottom sign "
                       "that 'seems to be unique'",
        "status": "OPEN_EDITION_VS_YOUNGER",
        "source": "R743: " + _SCHOEP + ", 266-267 ('The recto shows at least three signs, one of which—the middle "
                  "one, which is less deeply incised than the top and bottom ones—has certainly been erased'; 'The "
                  "top sign is a hapax although graphically it resembles A 344 on Haghia Triada tablet HT 96a,4'; "
                  "'There is a possibility that both the sign of Wy 22 and A 344 are related to AB 131, the WINE "
                  "logogram'; of the sign in the centre, 'it may be assumed that a sign similar to the one "
                  "preserved above was originally intended'; of the bottom sign, 'As such the sign seems to be "
                  "unique') against Younger PK Zg 22 in both states of his page ('VINum [[VINum]]'), whom the "
                  "record follows. On the lead's reading Younger's two signs fit the disc, a sign and an erased "
                  "one that was meant to be like it, and not the handle, on which the edition has one logogram: "
                  "his VIN names the top sign, which the edition calls a hapax and holds only possibly related to "
                  "the WINE logogram; the edition's bottom sign ('The only suggestion we can offer is that it is "
                  "again an unsuccessful attempt to produce a sign similar to the ones above', 267) has no "
                  "counterpart in Younger's text or in the record's. Which object the record is, its own pictures "
                  "settle (the flag concordance_uncertain_resolved). " + _DECIDED + " (an open variant; the token "
                  "does not change)",
    }],
}

# ------------------------------------------------------------ a note appended to an inherited open variant (PE 2)
VARIANT_NOTES = {
    "PE2": [("whole surviving sequence",
             "R743: the first edition (Tsipopoulou and Hallager 1996, 30-33; read for this text in R743) is the page "
             "that R654's table names as what would settle the variant ('SigLA drawing or edition page'). It has the "
             "record's signs in the record's order, each entry with the fraction or the numeral that the record gives "
             "it, and no SA: where the alternative has SigLA's RU-PI and SA-*305-MI it prints 'RU-PI-[ .... "
             "]-*305-MI', four signs that it sees and does not read (sign numbers: 'AB 26-39-[ vest ]-A 305-AB 73'). "
             "By its count of the sign groups, which its normalised drawing fits, it has the alternative's division "
             "into two sign groups there, and not its SA (R743's open variant on token 5). It holds its AB 17 (ZA) "
             "and AB 13 (ME) for uncertain (31). The variant stays open: its SA is SigLA's alone, and its division is "
             "the first edition's against Younger. " + _DECIDED + " (PE 2's tokens are not changed)")],
    "PEWy5": [("tokens 0-1",
               "R743: the last sentence above is too broad. The layer has a form that settles a variant with the "
               "record's text standing: R729 settled six variants so, by rows of earlier steps (HT 67, HT 94b, HT "
               "107, HT 127b, HT 131b, TY 2), and R743 settles PE 1's. What the layer lacks is a form that settles a "
               "variant for its baseline, and that is the case here: the first edition has the baseline's two "
               "tokens. The variant stays open. " + _DECIDED)],
    "CRZg3": [("token 0 (with tokens 1-4, the record's alternatives)",
               "R743: this variant's source says 'CMS XI is not held'; that is overtaken. CMS XI is now held and was "
               "read for this record: its no. 311 describes an ornament and line motifs on the two faces of the "
               "seal, names no script and prints no reading (the entry's words are in the record's flag "
               "attribution_disputed, with what the volume's introduction says of the lines under a number that the "
               "lead reads as a misprint for 311). Younger's is still the only transcription held, and nothing "
               "settles the variant: it stays open. " + _DECIDED_2)],
}

# ------------------------------------------------------------------------------- inherited flags replaced in place
_swap = _R742._swap
_OLD_PE2 = _R742._PE2_NEW
_PE2_NEW = _swap(
    _OLD_PE2,
    ", and the first edition (Tsipopoulou and Hallager 1996, 30-31), held since R742, has not been read for this "
    "text (decision Q4 A)",
    " (decision Q4 A). R743: the first edition, read for this text in R743 (Tsipopoulou and Hallager 1996, 30-33), "
    "counts the signs of the gap: its transliteration has 'RU-PI-[ .... ]-*305-MI', four points between the brackets "
    "(in its line of sign numbers, 'AB 26-39-[ vest ]-A 305-AB 73'), and both of its facsimiles (figs 12a and 12b) "
    "draw four traces between PI and A 305; in its own use a point between brackets is one sign that is there and is "
    "not transcribed ('H 040+[.]' on the medallion PE H 1, 41). So the record's one [?] is Younger's uncounted gap "
    "and stands where the edition has four sign positions; and by its count of the sign groups, which the two rows "
    "of its normalised drawing fit, the edition has two sign groups there, where Younger and the record have one "
    "(R743's open variant on this token, beside R654's with R729's note). The token is not changed: the first "
    "edition against Younger is an open variant, as at KH 94 (the lead's decision of 2026-12-08)")
_OLD_ZG = _R742._ZG_NEW
_ZG_COUNT_OLD = ("which the layer keeps for 12 of the 26 records whose own name has Zg (19 until step G11, which gives "
                 "PE Zg 6, DRA Zg 1, THE Zg 5, TRO Zg 1, TRO Zg 2, KY Zg 1 and TY Zg 1 the support 'Clay object': "
                 "R742-01 to R742-03, R742-10 to R742-12, R742-14)")
_ZG_NEW = _swap(
    _OLD_ZG, _ZG_COUNT_OLD,
    "which the layer keeps for 11 of the 26 records whose own name has Zg (19 until step G11, which gives PE Zg 6, DRA "
    "Zg 1, THE Zg 5, TRO Zg 1, TRO Zg 2, KY Zg 1 and TY Zg 1 the support 'Clay object': R742-01 to R742-03, R742-10 to "
    "R742-12, R742-14; 12 until step G12, which gives it to PK Zg 22: R743-05)")
_OLD_PH = _R742.FLAGS["PHWy42"][0]
_PH_NEW = _swap(
    _OLD_PH,
    "Neither is changed: Hallager 1996 and the Rapport are not held.",
    "Neither is changed: Hallager 1996 and the Rapport are not held (R743 sought both by open routes and found "
    "neither). Another document of the class Wy, PK Wy 22, the record PKZg22, has 'Clay object' since step G12 "
    "(R743-05): its first edition calls it 'Part of a pierced clay disc' and classes it Wy, and the value takes the "
    "material and no side on the kind (R743).")
# two flags that say of a source read or held in this round that it is not held (the second review's find)
_OLD_CR = _R737.FLAGS["CRZg3"][0]
_CR_NEW = _swap(
    _OLD_CR,
    "Not in GORILA (V 128); CMS XI is not held",
    "Not in GORILA (V 128). R743: CMS XI is now held and was read for this record. Its no. 311 (326, signed M. A. V. "
    "Gill) is an amygdaloid of white limestone in the Hermitage ('LENINGRAD · Eremitage, Antikenslg.', 'Inv. Nr. "
    "511', 'Weißer Kalkstein', 'Amygdaloid'; Younger has 'burnt amydaloid sealstone', the entry no word of burning), "
    "of unknown provenance, acquired in 1865 from the Ross collection ('Unbek. Herkunft', '1865 aus der Slg. Ross "
    "erworben'): the entry does not name Crete, the record's site. The record's own pictures, which carry the labels "
    "'XI-311a-1', 'XI-311b-1', 'XI-311a-2' and 'XI-311b-2', are four of the six pictures that the entry prints for "
    "this number: its two drawings and, of its four photographs, the two that by their look are of the impressions "
    "(the page has no captions; the volume's list of picture credits, p. XI, has photographs of the originals and of "
    "the impressions for the number). The entry describes the faces as 'a) Ornament. Ein Punkt und viele sich "
    "kreuzende Linien.' and 'b) Linienmotive. Drei parallele Linien werden von zwei anderen Linien gekreuzt. Mehrere "
    "kleinere Linien und ein Zickzack.'; it names no script and reads no sign, and the volume's index of motifs has "
    "the number under 'Ornament' (in '310–312') and no. 60 alone under 'Linearzeichen'. The volume's introduction "
    "(unsigned; the volume is 'bearbeitet von INGO PINI'), in its section on forgeries, doubtful pieces and seals of "
    "other cultures or times ('Fälschungen – Dubitandae – Siegel aus anderen Kulturen und/oder Zeiten'), finds the "
    "lines uncharacteristic of the date that it assumes: 'Die mehr oder weniger unregelmäßigen Linien auf den beiden "
    "Seiten des Kalkstein-Amygdaloids Nr. 331 erscheinen für die angenommene Entstehungszeit (SM I?) nicht "
    "charakteristisch' (XXII), with the note 'Entsprechende unregelmäßige Linearmotive sind öfter auf SBZ "
    "III(?)-Lentoiden belegt'; its index of dates has no. 311 under 'SM I–II' with a question mark. The print's 331 "
    "is, on the lead's reading, a misprint for 311: the passage goes by catalogue numbers and stands before nos 322 "
    "to 325, the volume's indexes have 311 and not 331 under limestone and under the amygdaloids, and its no. 331 is "
    "a three-sided prism ('Dreiseitiges Prisma', 'Vermutlich harter Stein'). So the edition that the list names as "
    "the first does not edit the lines as writing and, if its 331 is 311, finds them uncharacteristic of the date "
    "that it assumes for the seal; the one transcription held is Younger's (the lead's decision of 2026-12-11: the "
    "flag's text alone; no field of the record changes)")
_OLD_SAM = _R740.FLAGS["SAMWe4"][0]
_SAM_NEW = _swap(
    _OLD_SAM,
    "not among the doubtful documents; CMS is not held. The token is not changed",
    "not among the doubtful documents; CMS V Suppl. 3,2 is not held (R743: the flag said 'CMS is not held'; CMS XI "
    "and XII are held since R743, and not this volume). The token is not changed")
FLAGS_REPLACED = {"PE2": [(_OLD_PE2, _PE2_NEW)], "PEZg5": [(_OLD_ZG, _ZG_NEW)], "PHWy42": [(_OLD_PH, _PH_NEW)],
                  "CRZg3": [(_OLD_CR, _CR_NEW)], "SAMWe4": [(_OLD_SAM, _SAM_NEW)]}

# ------------------------------------------------------------------------------------------------------ new flags
_SURFACE = ("has PE 1 and PE 2 from 'a surface level at the southern end of the fourth parallel rectangular space in "
            "the north-western sector of the complex', where 'The pottery was mixed MM (from mudbricks), LM I, LM "
            "IIIB, and Byzantine in date' (23)")
# what the layer's own three context rows share (step G11's; R742's flags on PE Zg 6, PE Wy 5 and MA Zb 15)
_VALUE_RULE = ("The layer has written a context where a source gives, without reserve and in a value of the field, the "
               "date of the find context (step G11's PE Zg 6 and PE Wy 5) or of the piece by its find place (MA Zb "
               "15, whose date 'rests on the sherd and the sounding, not on a stratum': R742's flag there). ")
# the site's own convention for a context that Younger gives across two periods or phases (work counts in NOTES)
_LATER_VALUE = ("The site's own data renders, as a rule, a context that Younger gives across two periods or "
                "phases by the later one (KY Zg 1: LMIA for his 'MM IIIB-LM IA context'; IO Za 7: LMI for 'MM "
                "III-LM I context'). ")
_CLASS_QUESTION = ("whether the layer's own rows follow that convention is a rule for a class and a question for "
                   "the user")
_INFERRED = ("It has the two tablets come from an upper floor ('There is abundant evidence for the LM IB destruction "
             "of the site (burnt mudbricks, fragments of painted plaster) in the western side of the building. The "
             "tablets would originally have come from its second floor (see the comments below)', 23; 'the levels "
             "below the findspots of the two tablets from the main complex are free from Byzantine intrusions, "
             "suggesting that agricultural activity dredged the tablets up from a higher Minoan layer: hence the "
             "suggestion that they originate from the upper floor', 25), and it dates them with a reserve: '" + _P7
             + "' (7); '" + _P42 + "' (42). " + _VALUE_RULE + "Here the find context dates nothing, and the editors' "
             "date of the tablets is an inference with that reserve ('most likely', 'most probably'): the place was "
             "examined in R743 and the field left empty. ")
_PLATE = ("Its photograph is the photograph (a) of plate 50 of " + _SCHOEP + " ('(a) Wy22; (b) Zb23; (c) Zb24'), and "
          "its drawing the disc of the edition's fig. 21, (a) in the caption (265: 'Inscribed disc and sherds from "
          "Palaikastro 1994, (a) Wy22, (b) Zb24 (c) Zb23')")
FLAGS = {
    "PE1": [
        "context_kept_empty: the field context is empty and stays empty. " + _SMEA + " " + _SURFACE + "; of the "
        "pottery found with PE 1 its n. 12 has 'Dated MM, LM IIIB, 12th-13th cent. A.D.'. " + _INFERRED + "Younger, "
        "in both states of his page: 'found in a mixed deposit'. " + _STRIKE,
    ],
    "PE2": [
        "context_kept_empty: the field context is empty and stays empty. " + _SMEA + " " + _SURFACE + "; of the "
        "pottery found with PE 2 its n. 12 has 'Dated LM I, LM III, 12th-13th cent. A.D.'. " + _INFERRED + "Younger, "
        "in both states of his page: 'mixed deposit'. " + _STRIKE,
    ],
    "ANZb1": [
        "site_changed: the site's value of the field site is empty; since step G12 (R743-03) it is 'Anemospilia', a "
        "new value of the field. In " + _ARCHANES + ", the section on Linear A (330-337) has on p. 333: 'As we have "
        "already noted, incised Linear A signs were also found at Anemospilia, where they occur moreover on pithoi "
        "(fig. 297). The Linear A inscription incised on the clay basket from the east room of the sanctuary is of "
        "particular importance, though incomplete. The central position occupied by the vessel, which is discussed "
        "below in the chapter on Pottery, in the middle of the upper steps of the altar in the east room, is "
        "probably an indication of the importance of the inscription.' The record's own picture is the larger "
        "photograph of fig. 297: part of a round object mended from sherds (the figure's smaller photograph shows it "
        "whole), with one incised sign by its rim; and the record's name has AN. The parts of the book read for R743 "
        "speak of the sanctuary's inscribed pithoi in four other places. Its chapter on the sanctuary (268-313) has, "
        "as the site's first surface find, 'a pithos fragment with a Linear A inscription' (269), and of the pithoi "
        "of the antechamber, the central room and the east room: 'some of these pithoi bore traces of Linear A "
        "inscriptions carved on the lip or the cap. These may indicate the contents' (276). The section on Linear A "
        "has 'on pithoi and on a clay basket from Anemospilia' (331), and the list of references that closes the "
        "chapter on writing has 'SAKELLARAKIS - SAKELLARAKI 1979, 365 (pithos lid from Anemospilia)' (337). Three "
        "readings of the lead's follow, each likely and none stated by the book: the round piece of fig. 297 is a "
        "pithos lid, 'the cap' of p. 276; it is the lid of that reference, though the book has several inscribed "
        "pithoi; and the report of 1979 so cited is an earlier account of the piece. That report is not held (sought "
        "by open routes for R743 and not found). The chapter on the sanctuary and the section on Linear A, each read "
        "whole, do not read the sign and do not say where the piece was found: the record's TE is the site's. The "
        "name AN Zb 1 is in no other source held: neither state of Younger's pages has it, and the list of " + _DFZ
        + " (86) has no document under AN. That list has under ARKH an inscribed vase that is not published, 'ARKH Zb "
        "<10>', 'inédit', with the note 'Voir Rapport 1996-2000, p. 189 (dans Archanès, vol. I, p. 333, et vol. II, "
        "p. 421-423, fig. 388, seul le profil du vase est publié)': a vase of the same page 333 of which, in the "
        "Archanes volumes, only the profile is published, and so, on the lead's reading, the clay basket (290: 'a "
        "big clay basket without "
        "parallel, found in the middle of the upper step of the altar. This remarkable vessel was engraved with a "
        "Linear A inscription'; the book's list of references, 337, has 'SAKELLARAKIS 1995A, fig. p. 109 (inscribed "
        "clay basket from Anemospilia)' for it) and not the piece of fig. 297, which is photographed; the last state "
        "of Younger's page has 'ARKH Zb <10> (Del Freo & Zurbach 2011, p. 86). Inscription not published.' So, on "
        "that reading, the list files the sanctuary's other inscribed vessel under Archanes, and the book has the "
        "excavation of Anemospilia as 'the third important investigation at Archanes' (269). The other value for "
        "this record was therefore that of the layer's twelve records named ARKH, the site's 'Arkhalkhori', which is "
        "not right for them (p. 333 has 'The discovery of Linear A tablets at Archanes') and is not changed in this "
        "round. The record takes 'Anemospilia' on the ground on which step G11 gave PETS Wc 'Petsophas' (R742): the "
        "record's own name and a source that names the place. Here the name is the site's own, and that its AN "
        "stands for Anemospilia is the lead's inference from the record's link, which opens the book's page on the "
        "pithoi of Anemospilia; the place is the book's. If the twelve are given a value of their own, whether this "
        "record takes it is to be decided with them. " + _STRIKE,
        "context_kept_empty: the field context is empty and stays empty. The book that the record's own link opens "
        "(the flag site_changed above) dates the sanctuary in its chapter on it (268-313): 'a building of great "
        "significance was built in the MM IIB period' (271); 'only one building phase with no renovations or "
        "repairs, a fact verified by the moveable finds'; 'the rich group of vases found here constitutes a closed "
        "group of similar types dated to the MM IIB-IIIA phase'; 'There is no doubt that the building at Anemospilia "
        "was destroyed by an earthquake' (272). So the finds of the rooms have a date in the book, one phase that "
        "bridges two of the field's values: the field has MMII, MMIII, MMIIIA and MMIIIB, and no value for 'MM "
        "IIB-IIIA'. Nor does the book say where the piece of fig. 297 was found: in one of the rooms with pithoi (the "
        "antechamber, the central room and the east room, 275), or on the surface, as the site's first find was "
        "('the first surface find came to light: a pithos fragment with a Linear A inscription', 269). " + _VALUE_RULE
        + "Here the date is no value of the field and the find place is not known. " + _LATER_VALUE + "By that "
        "convention the finds of the rooms would be MMIIIA. No value is written in this round: the book does not "
        "say that the piece is from a room, and " + _CLASS_QUESTION + ". " + _STRIKE,
    ],
    "INZb1": [
        "site_changed: the site's value of the field site is empty; since step G12 (R743-04) it is 'Inatos', a new "
        "value of the field. " + _PERNA + " is headed 'ΕΠΙΓΡΑΦΗ ΓΡΑΜΜΙΚΗΣ ΓΡΑΦΗΣ Α ΑΠΟ ΤΟ ΣΠΗΛΑΙΟ ΤΗΣ ΕΙΛΕΙΘΥΙΑΣ "
        "ΣΤΗΝ ΙΝΑΤΟ (ΤΣΟΥΤΣΟΥΡΟΣ)' (a Linear A inscription from the cave of Eileithyia at Inatos, Tsoutsouros), with "
        "the name INA Zb 1; the same volume's catalogue of the vases, no. 18 (55), has 'Σπήλαιο Ινάτου. 7/9/1962. "
        "Σχισμή β΄ - Στρώμα β΄. Αγγείδια.' (the cave of Inatos; fissure B, layer B; small vases) and 'Νεοανακτορική "
        "περίοδος' (the Neopalatial period); the last state of Younger's page files the entry under the heading "
        "'INATOS, CAVE OF EILEITHYIA'; " + _DFZ + ", 86, list 'IN Zb 1'. The layer takes the ancient place, which the "
        "edition's title and Younger's heading name; Tsoutsouros is the modern place (Younger's page of 2019, in a "
        "comment on another text: 'Ancient Inatos (Einatos) was the port (modern Tsoutsouros) for Priansos'). The "
        "find place within the cave is not written in a field. " + _STRIKE,
        "context_kept_empty: the field context is empty and stays empty. The volume of the first edition (the flag "
        "site_changed above) dates the vase: its catalogue of the vases, no. 18 (55), has 'Νεοανακτορική περίοδος' "
        "(the Neopalatial period). Of the find group it has, in its text on the miniature vases (44): 'Η μεγαλύτερη "
        "ομάδα προέρχεται από την ασύλητη σχισμή Β΄' of the cave, '(7/9/1962. Σχισμή β - Στρώμα β. Αγγείδια)' (the "
        "largest group comes from the unlooted fissure B); it does not date the group, and dates one piece found "
        "with it under the same label, the skirt of a figurine 'που χρονολογείται στη Νεοανακτορική Περίοδο' (which "
        "is dated to the Neopalatial period). The date is a period: the field has MMIII, MMIIIA, MMIIIB, LMI, LMIA "
        "and LMIB, and no value for the Neopalatial period as a whole. " + _VALUE_RULE + "Here the catalogue dates "
        "the vase itself without reserve, but in no value of the field. " + _LATER_VALUE + "By that convention a "
        "context 'MM III-LM I', as the Neopalatial period is commonly written out, would be LMI. No value is "
        "written in this round: the date is the vase's and is given as a period, and " + _CLASS_QUESTION + ". "
        + _STRIKE,
    ],
    "PKZg22": [
        "concordance_uncertain_resolved: since R743 it is settled, by the record's own pictures, which object the "
        "record is. " + _PLATE
        + "; " + _DFZ + ", 91, give the same plate for the document ('PK Wy 22', 'SCHOEP 1998, p. 266-267, fig. 21, "
        "pl. 50a'). The record is the pierced clay disc, the edition's Wy 22; the handle, its Zb 24, is the record "
        "PKZb24, and Younger's 'probably the same pithos handle as PK Zb 24' does not hold. Since step G12 (R743-05) "
        "the support is 'Clay object' (the flag support_changed), and the edition's signs against Younger's VIN are "
        "an open variant (R743). R740's and R742's concordance_uncertain flag above describes the layer before R743. "
        + _STRIKE,
        "support_changed: the site's support 'Stone object' is not what the first edition says of the object that "
        "the record's own pictures show. " + _PLATE + ": the object that the edition describes under 'WY 22', 'Part "
        "of a pierced clay disc' (266), a surface find (264: 'part of a clay disc, a surface find at c.200 m to the "
        "east of the excavations (Wy 22)'). No source held says that the object is of stone: the site's value is the "
        "gloss of the class Zg in Younger's list of supports, 'Zg = stone objects', in the singular, and the name PK "
        "Zg 22 is his. Since step G12 (R743-05) the support is 'Clay object', the value that step G11 formed from "
        "the material (PE Zg 6's flag). The value takes the material from the edition and no side on the kind: the "
        "edition classes the disc Wy after Hallager's nomenclature, because it 'does not show any seal impressions "
        "on the edge as roundels do and is pierced, whereas roundels never are' (266 n. 92), thinks of a label "
        "('perhaps as a label', 266) and calls it 'a new type of (presumably) administrative document' (267). "
        "'Nodule', which step G11 took at PH Wy 42 from Younger's list of supports, is not taken: that list does not "
        "name this piece, and Younger has it as PK Zg 22. R742 had left the field 'until it is settled which object "
        "the record is'. " + _STRIKE,
        "context_kept_empty: the field context is empty and stays empty. " + _SCHOEP + " has the disc as a surface "
        "find ('part of a clay disc, a surface find at c.200 m to the east of the excavations (Wy 22)', 264; 'found "
        "by Iseut Cronin about 200 m northeast of Block B', 266), and of its three inscribed objects it has the "
        "handle alone from an archaeological context ('Although only the first of these objects was retrieved from "
        "an archaeological context (LM II–III A1 levels)', 264-266). The disc was found in no context that dates "
        "it, and the edition's entry of it (266-267) gives it no date. " + _STRIKE,
    ],
    "PKZb24": [
        "concordance_uncertain_resolved: since R743 the identification with PK Zg 22 that the last state of Younger's "
        "page proposes ('probably the same amphora handle as Zg 22 below') is settled, against it: the record "
        "PKZg22's own pictures are the first edition's photograph and drawing of the pierced clay disc, its Wy 22 ("
        + _SCHOEP + ", plate 50 (a) and fig. 21), and this record's own picture is the handle of the same figure, "
        "(b) in its caption ('(b) Zb24'). The two records are two objects, as the edition and the list of Del Freo "
        "and Zurbach 2011 have them, and this record's VIN is the edition's WINE logogram on the handle. R740's "
        "concordance_uncertain flag above describes the state before R743. " + _STRIKE,
        "context_kept_empty: the field context is empty and stays empty. " + _SCHOEP + " has the handle from an "
        "archaeological context, the only one of its three inscribed objects: 'Although only the first of these "
        "objects was retrieved from an archaeological context (LM II–III A1 levels)' (264-266); 'The handle of a "
        "medium-sized LM II–III A1 oval-mouthed amphora from the fill levels in Well 576' (267). " + _VALUE_RULE
        + "Here the find context has a date without reserve, but across two periods: the field has LMIIIA and no "
        "value for LM II or for the two together. " + _LATER_VALUE + "By that convention the field would be "
        "LMIIIA. No value is written in this round: the layer's own rows have not rendered a date across two "
        "periods, and " + _CLASS_QUESTION + ". " + _STRIKE,
    ],
}
FLAG_KINDS = ("site_changed", "support_changed", "concordance_uncertain_resolved", "context_kept_empty")
RESOLVED_FLAG_OF = {"PKZg22": "concordance_uncertain", "PKZb24": "concordance_uncertain"}   # the older flag's kind
# what the older flag describes: 'the layer' where a field of the record changes in step G12 (PK Zg 22's support),
# 'the state' where the record itself stays as it is (PK Zb 24)
RESOLVED_DESCRIBES = {"PKZg22": "the layer", "PKZb24": "the state"}
# the records whose empty context was examined and left empty, each with a flag of the kind context_kept_empty
CONTEXT_KEPT_EMPTY = ("ANZb1", "INZb1", "PE1", "PE2", "PKZb24", "PKZg22")
# R742 said the like inside its flags site_changed and support_changed, on these records (census by text)
CONTEXT_KEPT_EMPTY_R742 = ("DRAZg1", "LACHZa1", "THEZg5")

# ----------------------------------------------------------- the six records with a token '≈' of its own (census)
# record -> (the tokens on R742's layer, Younger's line, what the '≈' stands for, whether a sign is counted twice,
# whether step G12 changes the record, the source read)
APPROX = {
    "PEZc4": ("]A-JA[ ≈ ]JA-SI[", "]A-JA[ or ]JA-SI[ ? (both states; A and SI underlined)",
              "Younger's 'or' between two readings of the same two signs", True, True,
              "the first edition, 36-37, which holds ]JA-SI[ most likely (R743-02)"),
    "TRYZb1": ("]NE-MI[ ≈ ]MI-NE[", "]NE-MI[ or ]MI-NE[ (both states; all four signs underlined)",
               "Younger's 'or' between two orders of the same two signs", True, False,
               "none: Raison and Pope 1994, 293, the reference that Younger gives, is not held, and he states no "
               "preference"),
    "TELZb1": ("MU ≈ WA-TE ≈ NI", "BOS / TELA+TE / FIC (2019; the last state has the entry under HAR Zb 1)",
               "Younger's '/' between three separate signs", False, False,
               "Karnava 2005 (papers/TELZb1.pdf), 838: 'three signs', 'presumed logograms' ('FIG', 'TELA+TE', and a "
               "bull's head); the first edition, Oren et al. 1996, is not held"),
    "ARGZg1": ("WA ≈ VIN-MI", "WA/*131-MI (both states)",
               "Younger's '/', on the plainest reading of his line between two names of one first sign, before MI",
               True, False, "none: no edition is held (Protonotariou-Deilaki 1990, fig. 28)"),
    "CRZg3": ("VIN ≈ NI ≈ VIN+RA", "VINum+[•]/FIC, 'doubtful signs' (both states)",
              "Younger's '/' between two readings of one figure; the record has three tokens, and VIN+RA is in no "
              "source held (R737's open variant)", True, False,
              "CMS XI 311, read for R743: 'Ornament' and 'Linienmotive', a seal of white limestone; it names no "
              "script"),
    "PHWc46": ("*328-E ≈ TI", "*328 E, in the logogram column (both states)",
               "not Younger's: the TI is in no source held, and can only be another name of the first sign", True,
               False, "GORILA II 96 (the drawing has two signs; the page prints no transliteration)"),
}

# ------------------------------------------- the records named Zg that keep 'Stone object' after step G12 (census)
# record -> (what was read, the words, whether an edition was read on the page)
ZG_STONE = {
    "SIZg1": ("GORILA IV 168 (read for R743)", "HM 2615. Pierre ovoïde.", True),
    "KNZg<21>": ("GORILA IV 164 (read for R743)", "HM ? - Poids en pierre.", True),
    "HSZg1": ("GORILA V 16 (read for R743)", "Sparte M. –. Plaquette en schiste.", True),
    "CRZg3": ("CMS XI 311 (read for R743)", "Weißer Kalkstein / Amygdaloid", True),
    "CRZg4": ("CMS XII 96 (read for R743)", "Black and green serpentine / Reel-shaped seal", True),
    "ARGZg1": ("Younger, both states (R742)", "Grave Stele fragment from Argos, Tumulus C, gr. II", False),
    "ARMZg1": ("Younger (R742)", "a sealstone", False),
    "HTZg163": ("Younger (R742)", "pierced stone weight", False),
    "KNZg55": ("Younger (R742)", "steatite disk; in his last state, steatite disk seal", False),
    "MYZg1": ("Younger (R742)", "a grave stele fragment", False),
    "PEZg5": ("the emptied duplicate of PE Wy 5 (R741, R742)", "keeps the site's fields; the object is a lump of clay",
              False),
}

# ---------------------------------------------------------------------------------------- the counts the texts state
NEW_FACTS = {
    "clay_object": ["DRAZg1", "KYZg1", "PEZg6", "PKZg22", "THEZg5", "TROZg1", "TROZg2", "TYZg1"],
    "anemospilia": ["ANZb1"], "inatos": ["INZb1"], "empty_site": [],
    "zg_records": 26, "zg_stone_object": 11, "stone_object_not_zg": 0,
    "approx_own_token": ["ARGZg1", "CRZg3", "PHWc46", "TELZb1", "TRYZb1"], "approx_in_a_label_records": 17,
    "arkhalkhori_named_arkh": 12,
    "context_values": ["Geometric", "LBI", "LMI", "LMIA", "LMIB", "LMIIIA", "MMIA", "MMII", "MMIII", "MMIIIA",
                       "MMIIIB"],
}
PRE_FACTS = {"zg_stone_object": 12, "empty_site": ["ANZb1", "INZb1"],
             "approx_own_token": ["ARGZg1", "CRZg3", "PEZc4", "PHWc46", "TELZb1", "TRYZb1"],
             "approx_in_a_label_records": 17, "arkhalkhori_named_arkh": 12,
             "context_values": NEW_FACTS["context_values"]}
# the layer's places like PE 1's: open variants of the status OPEN_EDITION_VS_YOUNGER whose baseline has no divider
# and whose alternative is a word divider that an edition has and Younger lacks: record -> the number of such
# variants on R742's layer (DECISIONS names the number of records, and like_places() recounts them). In
# LIKE_IN_TRANSCRIPTION the variant says that the record's glyph string transcription has the divider (the token
# lists and parsedInscription have none); LIKE_OTHER_STATUS is the one like variant of another status
LIKE_PLACES = {"HT11b": 1, "HT14": 1, "HT16": 1, "HT24a": 1, "HT25b": 2, "HT32": 1, "HT96a": 1, "HT121": 1, "KH10": 1,
               "KH88": 1, "KH97a": 1, "KN32b": 1, "MA1a": 1, "MA1b": 1, "PH28b": 1, "PKZa15": 1}
LIKE_IN_TRANSCRIPTION = ["KH88", "KN32b", "MA1a", "MA1b"]
LIKE_OTHER_STATUS = {"HTWc3017": "OPEN_EDITION"}
# the site's convention for a context that Younger gives across two periods or phases, counted on the site's copy
# of his commentary where it is on the machine (span_contexts()): the records whose heading has such a context, by
# what the layer's field holds
SPAN_CONTEXTS = {
    "later": ["ARKHZc8", "ARKHZf9", "IOZa12", "IOZa6", "IOZa7", "IOZa8", "IOZb10", "KNZb52", "KNZf13", "KNZg55",
              "KYZg1", "MAZb8", "PHZb48", "PHZb<47>", "PRZa1", "SYZa10", "SYZa11", "SYZa12", "SYZa2", "SYZa3",
              "SYZa8", "SYZa9"],
    "empty": ["HSZg1"],
    "other": {"ARMZg1": "MMII", "HTZg163": "LMIB"},
}

# The round's local inputs. The site's papers and pictures, as the upstream intake holds them (LINA_R742_INPUTS,
# as R742); never committed
PAPER_PINS = {
    "papers/ANZb1.pdf": "6b0e9ef1c89a8c13a488d15898038f4437b19897fcda9afd175d6fa2d736d018",
    "papers/INZb1.pdf": "9e6fd109ab2f09d8b9954e49f7c9a530e3216d09d07c8078d69d7559228ad3be",
    "papers/TELZb1.pdf": "cb4ab92288a86b2a55b7bd9a125cc184c2bdf82c58b9a014ce6d28d926f239cb",
    "papers/PKZb24.pdf": "a85976d23d9e12aa48e72d685a9b9279735a6a40b9c450d0fc08bd34b7e13938",
    "papers/GORILA-Vol4.pdf": "28f5e2fb42492e2b4fc043cb891470bf24e468c6c6df64bbe8e66115108b9ece",
    "papers/GORILA-Vol5.pdf": "fbddb2d2edf7ac11f94c72b7b0031132b394b5e04d63b6cf00488ff36e1bcb90",
    "images/PKZg22-Inscription.jpg": "f61135816729bf458fc878e0d0f74eca3d01e64a9dc576c8d0f2884d5c30e7de",
    "images/PKZg22-Facsimile.jpg": "6ee1a371337af8f7687f561fbbd8774238251e5af8f7f4186575584ed55d532f",
    "images/PKZb24-Facsimile.jpg": "611869a149873c066174e3671a600642331ee606fe1af1bf7f4050684db98df7",
    "images/ANZb1-Inscription.png": "d10b5b31a0fed65d00165c71d4ad98888b235ca70954bff101c162e16c0911f6",
}
# The round's own downloads (LINA_R743_SOURCES): files offered free, each fetched once over https with the
# certificate check on, no login and no human check, from the Wayback Machine's captures of the free files; never
# committed
SOURCE_PINS = {
    "cms_xi/CMS_XI_Kleinere_europaeische_Sammlungen_1988.pdf":
        "bc8dd25d84e884ad46450ebbd7f034f1e28d5431ff519d14fa999d6431b00c4c",
    "cms_xii/CMS_XII_Nordamerika_I_Metropolitan_Museum_1972.pdf":
        "2c41a364cab81a3d0b9fe4ccd4d4a71c2d7e10c8007677e6caae875c381878b7",
    "platon_kretchron_1957/Platon_KretChron_11_1957_326-340.pdf":
        "a37d90eadb2f6b0fc71b5a2afe6034f2cf053a9267655522eaadddf3d7090e78",
}
SOURCE_URLS = {
    "cms_xi/CMS_XI_Kleinere_europaeische_Sammlungen_1988.pdf":
        "https://web.archive.org/web/20260228105920id_/https://books.ub.uni-heidelberg.de/propylaeum/catalog/download/"
        "336/464/80121",
    "cms_xii/CMS_XII_Nordamerika_I_Metropolitan_Museum_1972.pdf":
        "https://web.archive.org/web/20260115214312id_/https://books.ub.uni-heidelberg.de/propylaeum/catalog/download/"
        "332/456/80037",
    "platon_kretchron_1957/Platon_KretChron_11_1957_326-340.pdf":
        "https://web.archive.org/web/20231014101846id_/https://ir.lib.uth.gr/xmlui/bitstream/handle/11615/11129/"
        "article.pdf?sequence=1&isAllowed=y",
}

NOTES = {
    "the user's answers of 2026-12-06 (R743)": {
        "records": ["ANZb1", "CRZg3", "INZb1", "PE1", "PE2", "PEWy5", "PEZb3", "PEZc4", "PEZg5", "PHWy42", "PKZb24",
                    "PKZg22", "SAMWe4"],
        "note": "R742's report closed with six questions; the user answered 'push it. Go ahead and push R742 "
                "(f6ee3ad) now.' and '2-6: yes each' on 2026-12-06. 4 is this round. Every change is the lead's "
                "decision on that answer (DECISIONS), and each can be struck at the price of one more chain. The "
                "tables follow the round's independent review, which made its own reading of the sources before it "
                "saw the lead's and then read the tables in rounds before the build; what each round changed is in "
                "the round's document. After the re-runs a second reviewer read the documents and the tests; one of "
                "its findings changed the layer (two strings of CR Zg 3 and one of SAM We 4: DECISIONS). The three "
                "new strings went through a seventh round of the data review before the layer was built again: the "
                "first reviewer began it and found a passage of CMS XI's introduction (the note on CR Zg 3), and a "
                "second data reviewer, who read the pages before it saw the lead's text, finished it on the strings "
                "rewritten after that find. What the round's reviews found after that, and what followed the second "
                "build, is told in the round's document."},
    "step G12 (R743)": {
        "records": ["ANZb1", "INZb1", "PEZb3", "PEZc4", "PKZg22"],
        "note": "Step G12 runs after G11 and before H. Text, two records: PE Zb 3 (R743-01: one token becomes "
                "A-KA-RA, KI-TA-NA-SI-JA-SE and VIR+[?]+ZA; no glyph string changes) and PE Zc 4 (R743-02: three "
                "tokens become the one word JA-SI, which step H marks ]JA-SI[; both glyph strings lose the first "
                "reading and the '≈'). Fields outside the text, three records: AN Zb 1's site 'Anemospilia' "
                "(R743-03), IN Zb 1's site 'Inatos' (R743-04), PK Zg 22's support 'Clay object' (R743-05). Step H "
                "is R732's, unchanged: PE Zc 4 has one row where it had two."},
    "the first edition against Younger (R743)": {
        "records": ["KH94", "KH97a", "PE1", "PE2", "PEZb3", "PEZb7", "PKZg22"],
        "note": "The layer's rule, in R731's words for dividers: 'a correction where GORILA and Younger agree "
                "against the record', 'an open variant where they disagree', 'a note where a post-GORILA record "
                "rests on Younger alone'. PE 1 and PE 2 were the third case while their first edition was not read; "
                "with it read they are the second. PE 1: the edition has a divider after each of the two words of "
                "line 1 (two commas in its transliteration, a stroke at each place in both facsimiles), Younger has "
                "none; R654's variant on the line's segmentation is settled (two words, as the layer has had since "
                "step F), and the dividers are an open variant. PE 2: the edition has four signs that it sees and "
                "does not read where Younger has an uncounted gap, and by its count of the sign groups, which its "
                "normalised drawing fits, two sign groups where he has one (its printed line alone reads as one "
                "group, as GORILA's notation would have it); an open variant, and the token keeps its one [?] and "
                "its flag uncounted_gap. PE Zb "
                "3's divider is another case: the edition's two drawings have it, and its own printed text is on "
                "Younger's side. The like places for a divider: sixteen records of R742's layer hold an open variant "
                "of the status OPEN_EDITION_VS_YOUNGER in which an edition has a word divider that Younger and the "
                "record's token lists lack (LIKE_PLACES, recounted by like_places(): seventeen such variants, HT 25b "
                "having two), among them KH 97a, where a first edition of 2007 has a comma and a small stroke. In "
                "four of the sixteen the record's glyph string transcription has the divider (KH 88, KN 32b, MA 1a, "
                "MA 1b); HT Wc 3017 holds a like variant of the status OPEN_EDITION. They are not of one strength "
                "(HT 11b's is 'uncertain in GORILA'; KH 10's 'a partly preserved word divider'). For other readings: "
                "KH 94, where the first edition has two broken lines and the record Younger's one group, and PE Zb "
                "7 .a (R741), where the first edition has a complete sign and the record Younger's break before it. "
                "At none of these places is the edition's reading written as a token. Whether an edition's divider "
                "should be written against Younger where its print and its drawing agree is a rule for that whole "
                "class, and a question for the user."},
    "the first edition of the Petras inscriptions, read whole (R743)": {
        "records": ["PE1", "PE2", "PEWy5", "PEZb3", "PEZc4"],
        "note": "M. Tsipopoulou and E. Hallager, 'Inscriptions with Hieroglyphs and Linear A from Petras, Siteia', "
                "SMEA 37 (1996), 7-46: the file that R742 found and pinned (41 scanned pages, no text layer; printed "
                "page = PDF page + 5). R742 read pp. 7, 18, 38, 39, 42, 43 and 46, figs 16 and 17 and one caption. "
                "R743 read the rest, on the page images: the excavation (8-17, 24-25), the contexts (18, 23, with the "
                "plans and plates 19-22), PE 1 (25-30), PE 2 (30-33), PE Zb 3 (31, 34-36), PE Zc 4 (36-37) and the "
                "medallion PE H 1 (39-41). The lines of text and the drawings at issue were read on enlarged "
                "clips. PE 1: the editors would restore the number after AB 100/102 in line 2 'to 53' (29), and the "
                "record has 50 with the mark of damage in its glyph. PE 2: the edition has the record's signs in "
                "the record's order; it marks as doubtful the 1 and the fraction at the end of line 2, ZA and both "
                "fractions of line 3, and ME (dots under them; 'the reading of AB 17 and AB 13 must remain "
                "uncertain', 31), which the layer's texts do not carry; its second block has '*720' where its first "
                "has A702 and its table of signs 'A 702' (45), a misprint; below line 4 it has '.5-6 vacat' and "
                "'inf. mut.'. PE Zb 3: 'on the Central Court, immediately west of the northern column base' (23), LM "
                "IB destruction 'certainly', 'although the pithos and its inscription may have been earlier' (42): "
                "the record's LMIB stands. PE Zc 4: 'on the floor of Room E', 'the context – LM IB – can give no "
                "more than a terminus ad or ante quem' (18): the record's LMIB stands, as the date of the find "
                "context. Two errata of R742's documents, found in this reading: the edition's note 11 stands on p. "
                "18 and ends at the head of the notes of p. 23, the next page of text (pp. 19-22 are figures), where "
                "R742's account had its end on p. 19; and the quotation of p. 7 in R742's module and in three "
                "of the round's committed outputs prints a hyphen where the page has a dash ('deposits – a period'); "
                "those four files stay as committed, and R743's quotations have the dash. The editors' ground "
                "for the "
                "date of PE 1 and PE 2 is an argument, not a find context: the tablets lay in a surface level over "
                "levels 'free from Byzantine intrusions', 'hence the suggestion that they originate from the upper "
                "floor' (25; 23: 'would originally have come from its second floor')."},
    "the token '≈' (R743)": {
        "records": ["ARGZg1", "CRZg3", "PEZc4", "PHWc46", "TELZb1", "TRYZb1"],
        "note": "Six records of R742's layer hold a token '≈' of its own, the site's (APPROX). It is not one thing: "
                "at PE Zc 4 and TRY Zb 1 it renders Younger's 'or' between two readings of the same two signs, and "
                "the record counts the signs twice; at TEL Zb 1 it stands between three separate signs, and nothing "
                "is counted twice; at ARG Zg 1 and CR Zg 3 it renders Younger's '/', which on the plainest reading "
                "of his lines stands between two names of one sign, so that the record holds the sign twice (CR Zg 3 "
                "a third time, with a sign that no source held has: R737's open variant); at PH Wc 46 the TI after "
                "it is in no source held. Step G12 corrects PE Zc 4, where the first edition says which reading it "
                "holds most likely. The five others are not changed: no edition of TRY Zb 1, TEL Zb 1 or ARG Zg 1 "
                "could be had, CMS XI 311 names no script for CR Zg 3, and GORILA II 96 prints no transliteration "
                "for PH Wc 46. In seventeen other records '≈' stands inside the label of a fraction sign ('≈ ¹⁄₆', "
                "'≈ ¹⁄₄') and is no mark of a reading."},
    "the records named Zg that keep 'Stone object' (R743)": {
        "records": ["ARGZg1", "ARMZg1", "CRZg3", "CRZg4", "HSZg1", "HTZg163", "KNZg55", "KNZg<21>", "MYZg1", "PEZg5",
                    "SIZg1"],
        "note": "After step G12 eleven of the 26 records named Zg keep 'Stone object' (ZG_STONE). Five were read on "
                "their editions for R743, and each is of stone: SI Zg 1 (GORILA IV 168: 'HM 2615. Pierre ovoïde.'), "
                "KN Zg <21> (GORILA IV 164: 'HM ? - Poids en pierre.'), HS Zg 1 (GORILA V 16: 'Sparte M. –. "
                "Plaquette en schiste.'), CR Zg 3 (CMS XI 311: 'Weißer Kalkstein', 'Amygdaloid') and CR Zg 4 (CMS "
                "XII 96: 'Black and green serpentine', 'Reel-shaped seal'). Five rest on Younger's entries, as R742 "
                "left them, their editions not held (ARG Zg 1, ARM Zg 1, HT Zg 163, KN Zg 55, MY Zg 1). PE Zg 5 is "
                "the emptied duplicate of PE Wy 5 and keeps the site's fields."},
    "not changed (R743)": {
        "records": ["KHZc106", "KNWc43", "PE1", "PE2", "PHWg45", "SIZg1"],
        "note": "PH Wg 45 ('Nodule') and KN Wy 43, the record KNWc43 ('Roundel'), keep their supports: which class "
                "of sealed document each is, Hallager 1996 (The Minoan Roundel) and Olivier's Rapport 1991-1995 would "
                "say; no open copy of either was found, and neither is held. SI Zg 1 keeps the site 'Sitia', "
                "GORILA's heading of its section ('3. SITIA'); the find place is Hagia Photia: Platon 1957 (Kretika "
                "Chronika 11, 340, read for R743) reports near Hagia Photia of Siteia, in the lead's translation "
                "from the Greek, a curious object of the shape of a melon, with an incised fish on it, the fish "
                "that Younger describes under the inscription, and the first edition of the Petras inscriptions has "
                "the stone 'said to come from Hagia Photia' (7 n. 1). KH Zc 106 keeps the site 'Knossos' under a "
                "name with KH: no source held names the document. PE 1 and PE 2 keep their tokens (above)."},
    "the contexts (R743)": {
        "records": ["ANZb1", "ARMZg1", "DRAZg1", "HSZg1", "HTZg163", "INZb1", "IOZa7", "KYZg1", "LACHZa1", "PE1",
                    "PE2", "PKZb24", "PKZg22", "THEZg5"],
        "note": "The layer has written a context three times, in step G11, each time where a source gives the date "
                "without reserve and in a value of the field: twice the date of the find context (PE Zg 6, MMIII: "
                "'the only pure MM III deposit'; PE Wy 5, LMIB: 'found in LM IB contexts') and once the date of the "
                "piece by its find place (MA Zb 15, MMIII: Pelon dates the sherd, and R742's flag says that the date "
                "'rests on the sherd and the sounding, not on a stratum, which the field cannot say'). The field's "
                "other values are the site's. Six empty contexts were examined in R743 and stay empty, each with a "
                "flag of the kind context_kept_empty (CONTEXT_KEPT_EMPTY): PE 1 and PE 2 (a surface level with mixed "
                "pottery; the editors' LM IB, 'most likely', 7, 'most probably', 42, is an inference with a reserve, "
                "as R742 decided), PK Zg 22 (a surface find, with no date in its entry), AN Zb 1 (the book's 'MM "
                "IIB-IIIA phase' for the sanctuary's vases, and no word on where the piece was found), IN Zb 1 (the "
                "Neopalatial period, which the volume gives for the vase and for a figurine found with its group) "
                "and PK Zb 24 (the handle 'from the fill levels in Well 576', 'LM II–III A1 levels': the one of the "
                "six with a date of its find context given without reserve). The kind is R743's: R742 said the like "
                "inside its flags site_changed and support_changed, on DRA Zg 1, LACH Za 1 and THE Zg 5 "
                "(CONTEXT_KEPT_EMPTY_R742), so a census by the kind finds R743's six and not those three. The site's "
                "own data has a convention for a context that Younger gives across two periods or phases: the later "
                "one (KY Zg 1: LMIA for 'MM IIIB-LM IA context'; IO Za 7: LMI for 'MM III-LM I context'). It is "
                "counted by span_contexts() where the site's copy of his commentary is on the machine (the copy is "
                "not committed): of the layer's records with a file there, 25 have such a context in their heading, "
                "and 22 of them hold the later value (SPAN_CONTEXTS). The independent reviewer's recount on the two "
                "archived pages of 2019 has the same 25, one of them under the name IO Za 10, the layer's IO Zb 10 "
                "(a work count). The three that differ are leads: HS Zg 1 (empty, 'MH III-LH I "
                "context'), HT Zg 163 (LMIB, 'MM IIIB-LM IA context') and ARM Zg 1 (MMII, which is Younger's date of "
                "the seal, "
                "'most likely a MM II stamp seal', where its context is 'LM II/III A1-IIIA 1-2'). By the convention "
                "PK Zb 24 would be LMIIIA, IN Zb 1 LMI and, if its piece is from a room, AN Zb 1 MMIIIA. None is "
                "written: the layer's own three rows did not have to choose, and whether its rows follow the site's "
                "convention is a rule for a class, put to the user; it bears on the design that the user's answer 3 "
                "orders, which reads this field. The contexts of PE Zb 3 and PE Zc 4, LMIB, stand (the note on the "
                "first edition)."},
    "CR Zg 3 and CMS XI (R743)": {
        "records": ["CRZg3", "SAMWe4"],
        "note":
                "CMS XI (Kleinere europäische Sammlungen, 1988; 'bearbeitet von INGO PINI'), which Del Freo and "
                "Zurbach's list gives as the first edition of CR (?) Zg 3, is held since R743 (SOURCE_PINS). R737's "
                "flag said, and the source of R737's open variant says, that it is not held, and R740's flag on SAM "
                "We 4 said that CMS is not held; the round's second review found the three sentences after the "
                "re-runs, and the lead mended the two flags and marked the variant's sentence by a note (DECISIONS). "
                "Read on the page by the lead: no. 311's entry (326: the heading line 'XI LENINGRAD · Eremitage, "
                "Antikenslg.' and 'Nr. 311'; '311/Inv. Nr. 511', 'Weißer Kalkstein', 'Amygdaloid', 'L. 1,75. B. "
                "1,55. D. 0,8. Db. 0,2–0,25', 'Unbek. Herkunft', '1865 aus der Slg. Ross erworben'; the two "
                "descriptions; '(M. A. V. Gill)'; six pictures, two drawings and four photographs, without "
                "captions); no. 331's entry (344: 'Vermutlich harter Stein', 'Dreiseitiges Prisma mit annähernd "
                "ovalen Siegelflächen', 'b) Zeichen der hieroglyphischen/piktographischen Schrift.', signed J. H. "
                "Betts); the title page and the list of picture credits (XI: 'PHOTOS DER ORIGINALE' and 'PHOTOS DER "
                "ABDRÜCKE', each with the number among M. A. V. Gill's); and, on clips of the pages that the first "
                "data reviewer made in the seventh round, the heading of the introduction's section (XX), the "
                "passage on the limestone amygdaloid with its note 32 (XXII) and the lines of the indexes of motifs "
                "('LINEARZEICHEN 60'; 'ORNAMENT' with '310–312'), of materials ('KALKSTEIN 180 (?). 260. 278 (?). "
                "311'), of shapes ('AMYGDALOID' with 311 and without 331) and of dates ('SM I–II' with '311 (?)'). "
                "That the introduction is unsigned (no name at its head, XVII, or at its foot, XXIX; the foreword "
                "before it is signed INGO PINI, X) was seen on the page by the reviewer who finished the round, in "
                "the eighth round. The passage of the introduction is the first data reviewer's find, and the find "
                "already reads the print's number as the seal's: a search for 311 does not come upon it, because the "
                "print has 331 there, and the reviewer's log has 'the volume speaks of the seal in a second place', "
                "with the sentence on the order of the catalogue numbers, the two indexes ('no 331 in either') and "
                "no. 331's entry. The lead read the same pages, holds the 331 for a misprint on those three grounds "
                "and answers for the reading: the order (the section's last paragraph discusses some seals 'in der "
                "Reihenfolge der Katalognummern', XXI, and the numbers of its run ascend but for this one: 2, 6, 17, "
                "49, 60, 105, 152, 153, 193, 226, the print's 331, 322, 323, 324, 325, 329; the sentence on the "
                "order with no. 2, and nos 322 to 325, on the reviewer's clips; the others by the text layer; the "
                "whole run seen on the page by the reviewer who finished the round), the indexes, and no. 331's own "
                "entry. The reviewer who finished the round came to the same reading before it saw the lead's text, "
                "and adds the dates (the index of dates has 311 under 'SM I–II' with '(?)' and 331 under 'MM "
                "II–III'). Where the volume sees writing it says so (no. 60 under 'Linearzeichen'; no. 331's face "
                "b). Seven seals of the volume were acquired from the Ross collection in 1865, nos 311, 312, 314, "
                "315, 316, 324 and 325 (the entries' lines: seen on the page by the reviewer who finished the round, "
                "read by the lead in the text layer). The volume dates four of them without a question mark (312, "
                "314 and 315 under 'MM III–SM I', 316 under 'SM I–II') and holds two, nos 324 and 325, with their "
                "cataloguer, for imitations 'die vermutlich im frühen 19. Jh. geschnitten wurden' (XXII; its index "
                "of dates has them under 'Modern', each with '(?)'; the passage and the index's lines: seen on the "
                "page by the reviewer who finished the round, read by the lead in the text layer). It does not join "
                "no. 311 to them, and of no. 311 neither the introduction nor the entry says such a thing; Gill "
                "writes her doubt into the entry where she has one (nos 324 and 325; 'Zweifelhaft.' at nos 322 and "
                "323: seen on the page by the reviewer who finished the round, read by the lead in the text layer). "
                "The entry gives no provenance, the volume's index of provenances has the number neither under Crete "
                "nor under Melos (the reviewer who finished the round, on the page; the lead in the text layer), and "
                "the list writes 'CR (?)'; the record's field site has 'Crete', as it has for all four records named "
                "CR. The record's two pictures were seen by the lead (the labels 'XI-311a-1' and 'XI-311b-1' on the "
                "drawings, 'XI-311a-2' and 'XI-311b-2' on the photographs); both data reviewers compared them with "
                "the page by their pixels: each half of the two pictures (four tiles) has its place on the page (the "
                "fourth weakly in the first comparison), the two photographs in the page's middle column, which by "
                "their look are the photographs of the impressions. The entry has no word of burning, where Younger "
                "has 'burnt amydaloid sealstone'; by the first data reviewer's search of the text layer the volume "
                "says 'gebrannt' of other stones. CMS V Suppl. 3,2, SAM We 4's edition in the list, is not held (a "
                "search by file name); CMS Beiheft 5, which the round's search kept, is held and not pinned. Not "
                "changed: the record's tokens, its support 'Stone object' (white limestone), its site 'Crete' (no "
                "source held names a find place) and its open variant, which gains a note."},
    "sources (R743)": {
        "records": ["ANZb1", "CRZg3", "CRZg4", "HSZg1", "INZb1", "KNZg<21>", "PE1", "PE2", "PEZb3", "PEZc4",
                    "PKZb24", "PKZg22", "SIZg1", "TELZb1"],
        "note": "Read on the page image for this module: the first edition of the Petras inscriptions (ARTICLE_PINS, "
                "R742's); the papers that the site serves for AN Zb 1 (of the book, the title page and the contents, "
                "the chapter on the sanctuary, 268-313, and the section on Linear A, 330-337, each whole; its "
                "volume II, with the chapter on Pottery, is not held), IN Zb 1 (42-43, one passage of 44, and "
                "54-55), PK Zb 24 (264-267, fig. 21 and plate 50) and TEL Zb 1 (Karnava 2005, 837-838), and the "
                "pictures of the records ANZb1, PKZb24 and PKZg22 (PAPER_PINS); GORILA IV 164 and 168 and V 16; Del "
                "Freo and Zurbach 2011, 86-88 and 90-91 (R740's page images); Younger's archived pages (R736's). "
                "Found by open routes for this round and read on the page (SOURCE_PINS, with the addresses in "
                "SOURCE_URLS): CMS XI no. 311, with a passage of the volume's introduction, lines of its indexes, "
                "its title page, its list of picture credits and its no. 331, and CMS XII no. 96 (Heidelberg's "
                "Propylaeum offers the two volumes for free download, by its book pages as the Wayback Machine holds "
                "them) and "
                "Platon 1957, 340 (the University of Thessaly's repository). Each was fetched once over https with "
                "the certificate check on, with no login and no human check; the copies are the Wayback Machine's "
                "captures of the free files, because the hosts themselves answered the fetch with an "
                "automated-access check or a failed handshake, where the search stopped. Sought by open routes and "
                "not found: Hallager 1996; his 'Nomenclature of administrative Linear A documents'; Olivier's "
                "Rapport 1991-1995; Raison and Pope 1994; Oren et al. 1996; Protonotariou-Deilaki 1990; and "
                "Sakellarakis and Sakellaraki 1979, the report that the book's list of references cites for the "
                "pithos lid from Anemospilia (337; sought as the Praktika of the Archaeological Society at Athens "
                "for 1979, which is the lead's resolution of the reference)."},
    "leads, not acted on (R743)": {
        "records": ["ANZb1", "ARGZg1", "ARKH1a", "ARKH2", "ARKHZc8", "ARKHZf9", "ARMZg1", "CR(?)Zf1", "CRZf5", "CRZg3",
                    "CRZg4", "HSZg1", "HTZg163", "INZb1", "KH97a", "KNZg<21>", "PE1", "PE2", "PETSWc", "PEWs", "PEWy5",
                    "PEZb", "PEZb3", "PEZc4", "PHWc46", "PKZb24", "PKZb?", "SIZg1", "TRYZb1"],
        "note": "(1) The site's value 'Arkhalkhori' stands on fifteen records: the two axes AR Zf 1 and AR Zf 2, "
                "rightly, and the twelve records named ARKH, which are from Archanes (the book read for AN Zb 1 has "
                "the tablets 'at Archanes', from 'a rescue excavation at Tzami', 333; Del Freo and Zurbach 2011, 86, "
                "cite 'Archanès, vol. I' for ARKH Zc 8 and ARKH Zf 9), and ARG Zg 1, which Younger files under ARGOS. "
                "Not in the question as the user answered it; put to the user. If the twelve take a value of their "
                "own, AN Zb 1's 'Anemospilia' is to be weighed again with them: the book has Anemospilia among the "
                "excavations of Archanes (269). (2) The same page has the Archanes tablets 'in the deposits of an LM "
                "IA level', where four of the records have the context LMIB. (3) The record ARKHZc8 has the names "
                "ARKHZb<10> and ARKHZb10 beside its own (Younger's note of 2012: 'I once listed a text ARKH Zb 10, "
                "based on a preliminary report; this text is actually ARKH Zc 8'), while Del Freo and Zurbach 2011 "
                "list ARKH Zc 8 and ARKH Zb <10> as two documents, the second an unpublished vase that is, on the "
                "lead's reading, the clay basket of Anemospilia (290, 333). (4) Whether an edition's divider is "
                "written against Younger where its print and its drawing agree (PE 1's two; KH 97a; the like "
                "places): a rule for the class, put to the user. (5) The editors date PE 1 and PE 2 to LM IB by "
                "inference, and the edition's three other documents in Linear A (PE Zb 3, PE Zc 4, PE Wy 5) come "
                "from LM IB contexts; a script that bins Petras by its site alone (R458's EARLY group) does not see "
                "that. And three records have in their sources a date that is no single value of the field: AN "
                "Zb 1's 'MM IIB-IIIA', IN Zb 1's Neopalatial period and PK Zb 24's 'LM II–III A1 levels'. Both "
                "for the design that the user's answer 3 "
                "orders. (6) PE 1's and PE 2's token lists break their lines at the entries, not at the tablets' "
                "lines, which the glyph string transcription keeps. (7) PE 2's last line is a lone mark of damage, "
                "where the edition has two empty lines and then the break ('.5-6 vacat', 'inf. mut.'). (8) The image "
                "links of SI Zg 1 and KN Zg <21> open one page before the record's own. (9) Museum numbers: Younger "
                "has 91033 for PE 2, the edition 9103; the edition's entry of PE Zc 4 has 9191, its caption of fig. "
                "14 9101. (10) TRY Zb 1, ARG Zg 1, CR Zg 3 and PH Wc 46 still count a sign twice (above). (11) For "
                "the site's "
                "pull request: PE Zb 3's sign groups, PE Zc 4's one reading, the two sites and PK Zg 22's support "
                "are not in it. (12) The layer has no form that settles an open variant for its baseline; PE Wy 5's "
                "variant, whose baseline the first edition has, stays open for want of it. (13) On the lead's "
                "reading AN Zb 1's piece is the 'pithos lid from Anemospilia' of the book's list of references "
                "(337), and the report so cited, Sakellarakis and Sakellaraki 1979, 365, an earlier account of it, "
                "which may say where the lid was found and how its sign is read; it is not held. Whether the site's "
                "first surface find, 'a pithos fragment with a Linear A inscription' (269), is the piece of fig. 297 "
                "or another, the book does not say. (14) The site's own file missing-images.txt has, under the "
                "heading 'Uncertain if these even exist', five lines: 'PEWs', 'PEZb', 'PETS Wc, roundel found, Fall "
                "1993', 'MAZb??' and 'PK Zb ? (AIA meetings, 3 January 2004: pithos sherd, written retrograde)'; "
                "four of them are records of the layer (PEWs, PEZb, PETSWc, PKZb?). Found by the independent review "
                "of the pull request's later commits, and read by the lead. No flag of the layer has the file; PE "
                "Ws's support is one of the two fields with which R712's C16 moved in R742. (15) PK Zb 24: the "
                "edition dates the vessel LM II–III A1 and weighs the script: the logogram 'is common in Linear A "
                "and Linear B', and incised signs on clay containers are rare in Linear B, 'which suggests that we "
                "are dealing with a Linear A practice. If the date of the vessel and the type of script are "
                "correctly identified, Zb 24 adds to the list of signs for limited Linear A literacy during the LM "
                "II–III A period on Crete' (267-268). The edition's own attribution of the handle to Linear A has "
                "that 'If'. "
                "(16) Three contexts of the layer differ from Younger's own: HS Zg 1, HT Zg 163 and ARM Zg 1 (the "
                "note on the contexts). "
                "(17) R458's count of commodity signs on all supports takes PE Zb 3's ligature for a VIR sign of its "
                "early stratum (its commodity_base() reads the head of a token with '+'): 22 early commodity tokens "
                "for 21 in its section on the full period. That is not the test on tablets that R712's C16 reads, "
                "which does not move; found by the round's second review, and for the design that the user's answer "
                "3 orders. (18) The site 'Crete' stands on the four records named CR (CR (?) Zf 1, CR Zf 5, CR Zg 3, "
                "CR Zg 4). For CR Zg 3 the first edition has 'Unbek. Herkunft' and the list of 2011 'CR (?) Zg 3': "
                "whether a record without a known find place should carry a site is a question of the kind of (1)."},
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
    return (set(TEXT) | set(RESOLVED_VARIANTS) | set(OPEN_VARIANTS) | set(VARIANT_NOTES) | set(FLAGS_REPLACED)
            | set(FLAGS))


def _hit(v: dict, m: dict) -> bool:
    return v.get("locus") == m["locus"] and v.get("source", "").startswith(m["source_prefix"])


def _noted(rid: str, variants: list) -> list:
    """A record's inherited open variants with VARIANT_NOTES appended to the note of the variant at each locus (each
    locus found exactly once, its note free of 'R743:')."""
    out = copy.deepcopy(variants)
    for locus, text in VARIANT_NOTES.get(rid, []):
        hits = [v for v in out if v.get("locus") == locus]
        if len(hits) != 1 or "R743:" in hits[0].get("note", ""):
            raise AssertionError(f"R743 {rid}: the open variant at {locus} to note is not there once, unnoted")
        note = hits[0].get("note", "").rstrip()
        hits[0]["note"] = (note + ("" if note.endswith(".") else ".") + " " if note else "") + text
    return out


TEXT_KEYS = {"changes", "after_steps", "edits", "strings", "string_kind", "rule", "ref", "evidence", "metadata"}


def _check_tables() -> None:
    used = set()
    for rid, spec in TEXT.items():
        if set(spec) - TEXT_KEYS or spec.get("rule") not in RULES or not spec.get("changes"):
            raise AssertionError(f"{rid}: a G12 entry has unknown keys, no known rule or no change id")
        meta, edits = spec.get("metadata", []), spec.get("edits", [])
        if bool(meta) == bool(edits):
            raise AssertionError(f"{rid}: a G12 entry changes the text or a field outside it, one of the two")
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
        if not all(c in G12_CHANGES for c in spec["changes"]) or not set(spec["after_steps"]) <= EARLIER_STEPS:
            raise AssertionError(f"{rid}: an unknown change id or earlier step")
        used |= set(spec["changes"])
    if used != set(G12_CHANGES):
        raise AssertionError("every change id of step G12 is used by a record")
    for rid, vs in OPEN_VARIANTS.items():
        for v in vs:
            if (set(v) != {"locus", "baseline", "alternative", "status", "source"}
                    or not v["source"].startswith("R743:") or v["status"] not in VARIANT_STATUSES):
                raise AssertionError(f"{rid}: an open variant lacks a key, an 'R743:' source or a known status")
    for rid, entries in RESOLVED_VARIANTS.items():
        for e in entries:
            if (set(e) != {"match", "decision", "rows", "since", "reading", "glosses", "reads", "ref"}
                    or set(e["match"]) != {"locus", "source_prefix"} or len(e["reading"]) != len(e["glosses"])
                    or not e["rows"] or not all(len(r) == 5 and r[0] in EARLIER_STEPS for r in e["rows"])
                    or e["reads"] not in READS or not e["ref"].startswith("R743: ")):
                raise AssertionError(f"{rid}: a resolution has unknown keys, no row or a row of no earlier step")
            if rid in TEXT:
                raise AssertionError(f"{rid}: a variant that an earlier step settled is resolved on a record whose "
                                     f"text step G12 changes")
    for rid, notes in VARIANT_NOTES.items():
        if not all(text.startswith("R743: ") for _, text in notes):
            raise AssertionError(f"{rid}: a note on an inherited variant begins with 'R743: '")
    for rid, reps in FLAGS_REPLACED.items():
        for old, new in reps:
            if old == new or _kind(old) != _kind(new) or _kind(new) not in REPLACED_FLAG_KINDS:
                raise AssertionError(f"{rid}: a replaced flag changes its text and keeps its kind")
    want = collections.Counter((rid, FLAG_KIND_OF[m[1]]) for rid, s in TEXT.items() for m in s.get("metadata", []))
    want.update((rid, k + "_resolved") for rid, k in RESOLVED_FLAG_OF.items())
    want.update((rid, "context_kept_empty") for rid in CONTEXT_KEPT_EMPTY)
    got = collections.Counter((rid, _kind(f)) for rid, fl in FLAGS.items() for f in fl)
    if want != got or not all(_kind(f) in FLAG_KINDS and f.startswith(_kind(f) + ": ") and f.endswith(_STRIKE)
                              for fl in FLAGS.values() for f in fl):
        raise AssertionError("one flag per changed field, per settled concordance and per context examined, of its "
                             "kind, each ending with whose decision it is")
    if set(RESOLVED_DESCRIBES) != set(RESOLVED_FLAG_OF) or not set(RESOLVED_DESCRIBES.values()) <= {"the layer",
                                                                                                    "the state"}:
        raise AssertionError("each flag of a kind '_resolved' says what the older flag describes")
    for rid, k in RESOLVED_FLAG_OF.items():
        mine = [f for f in FLAGS[rid] if _kind(f) == k + "_resolved"]
        tail = f"{k} flag above describes {RESOLVED_DESCRIBES[rid]} before R743. " + _STRIKE
        if FLAGS[rid][0] != mine[0] or not mine[0].endswith(tail):
            raise AssertionError(f"{rid}: a flag of a kind '_resolved' comes first among the record's new flags and "
                                 f"names the older flag that it follows")
        if (RESOLVED_DESCRIBES[rid] == "the layer") != (rid in TEXT):
            raise AssertionError(f"{rid}: 'the layer before R743' is said where step G12 changes the record, and 'the "
                                 f"state' where it does not")
    for rid, fl in FLAGS.items():
        if rid in CONTEXT_KEPT_EMPTY and _kind(fl[-1]) != "context_kept_empty":
            raise AssertionError(f"{rid}: the flag context_kept_empty is the last of the record's new flags")
    if set(RESOLVED_VARIANTS) & set(TEXT):
        raise AssertionError("PE 1 is not a record of step G12")
    if any(s.get("metadata") and any(m[1] == "context" for m in s["metadata"]) for s in TEXT.values()):
        raise AssertionError("step G12 writes no context")
    if {r for r, v in APPROX.items() if v[4]} != {"PEZc4"} or sorted(APPROX) != PRE_FACTS["approx_own_token"]:
        raise AssertionError("of the six records with a token '≈' step G12 changes PE Zc 4 alone")
    if sorted(r for r in APPROX if r != "PEZc4") != NEW_FACTS["approx_own_token"]:
        raise AssertionError("the five that keep their '≈' are NEW_FACTS'")
    if sorted(ZG_STONE) != NOTES["the records named Zg that keep 'Stone object' (R743)"]["records"] or \
            len(ZG_STONE) != NEW_FACTS["zg_stone_object"]:
        raise AssertionError("ZG_STONE is the note's eleven")
    gone, added, changed = {r[0] for r in H_GONE}, {r[0] for r in H_ADDED}, {r[0] for r in H_CHANGED}
    if not (gone | added | changed) <= {r for r, s in TEXT.items() if s.get("edits")}:
        raise AssertionError("step H's rows move in records whose text step G12 changes")
    for k, n in NOTES.items():
        if set(n) != {"records", "note"} or n["records"] != sorted(set(n["records"])):
            raise AssertionError(f"NOTES[{k!r}]: each note names its records, sorted and once each")
    if set(NOTES["the user's answers of 2026-12-06 (R743)"]["records"]) != _named():
        raise AssertionError("the first note names exactly the records that R743's tables change")
    if set(NOTES["step G12 (R743)"]["records"]) != set(TEXT):
        raise AssertionError("NOTES['step G12 (R743)'] names exactly step G12's records")
    if set(NOTES["the token '≈' (R743)"]["records"]) != set(APPROX):
        raise AssertionError("the note on '≈' names exactly APPROX's records")


_check_tables()


# ---------------------------------------------------------------------------- the step

def in_step(rec: dict) -> bool:
    return _R741.in_step(rec)


def _simulate(rid: str, rec: dict):
    """One G12 record's checks, edits and fragments run on copies, in order: (lists, strings, failures)."""
    spec, bad = TEXT[rid], []
    lists = {f: list(rec.get(f) or []) for f in LISTS}
    strings = {f: rec.get(f) or "" for f in STRINGS}
    for kind, field, old, new, _ in spec.get("metadata", []):
        if rec.get(field) != old:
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
    """The failures of one G12 record against the tokens, fragments and field values its rows expect."""
    return _simulate(rid, rec)[2]


def apply_record(rid: str, rec: dict) -> list:
    """Apply one record's G12 corrections in place. Returns the log entries [(kind, locus, before, after, ref)]: the
    token rows, then the glyph-string rows (a parsedInscription and transcription with the same fragment list share
    one row, as in R728-R741), then the rows of the fields outside the text, each with its own ref."""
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


# ---------------------------------------------------------------------------- R743's annotation pass

def resolution_of(e: dict) -> dict:
    """The 'resolution' that R743 writes on a variant it resolves, from the variant's entry in RESOLVED_VARIANTS
    (R741's formula; the step is the earlier step whose rows wrote the reading, and the translatedWords text names
    the tokens that are not a divider, a line break or a lacuna)."""
    return {"round": "R743", "decision": e["decision"], "step": ", ".join(r[0] for r in e["rows"]),
            "reading": " ".join(e["reading"]), "reads": e["reads"], "ref": e["ref"],
            "translatedWords": f"in step since {e['since']}: " + "; ".join(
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
        bad.append(f"{rid}: R743's reading does not occur once with its glosses")
    return bad


def resolution_failures(rid: str, res: dict, corpus: dict, rows: set, r729, r730, r731, r732, r734, r735, r737,
                        r738=None, r740=None, r741=None) -> list:
    """The checks an inherited resolution's own round made, repeated on a layer (empty when all hold): R729's to
    R741's as R741 repeats them, and R743's own as R743 made them (R742 resolved none)."""
    r741 = r741 or _R741
    if res["round"] != "R743":
        return r741.resolution_failures(rid, res, corpus, rows, r729, r730, r731, r732, r734, r735, r737, r738, r740)
    es = [e for e in RESOLVED_VARIANTS.get(rid, []) if e["decision"] == res["decision"]]
    if len(es) != 1:
        return [f"{rid}: R743's resolution {res['decision']} is not in its table"]
    bad = _reading_failures(rid, es[0], corpus, rows)
    if resolution_of(es[0]) != res:
        bad.append(f"{rid}: the stored resolution is not the one R743's table yields")
    return bad


def annotate(corpus: dict, variants: dict, resolved: dict, flags: dict, log_rows: list, held: dict, decisions: list,
             r729=None, r730=None, r731=None, r732=None, r734=None, r735=None, r737=None, r738=None, r740=None,
             r741=None, r742=None):
    """R743's annotation pass, run by R710's build after step H. The inherited variants, resolutions and flags come from
    R742's tail, run on a copy of the corpus forked after step G11. In this order: (1) every inherited 'layer' entry
    (R729-R741) is re-checked against the new transliteratedWords and change log, and must hold; (2) every inherited
    resolution (R729-R741) is re-checked as its round made it; (3) the tokens and held marks that R731's to R741's
    notes point at, but for the checks that R737 superseded (which must fail as R737 recorded) and those that R741
    moved with the text (each fails on its record and holds on the record the text moved to); (4) the inherited
    variant that the first edition settles (RESOLVED_VARIANTS: R654's on PE 1) moves to 'resolved_variants' whole,
    with the rows of the earlier step that wrote its reading in the change log and the reading once with its
    glosses; (5) FLAGS_REPLACED: each old text found exactly once, the new text put in its place; (6) VARIANT_NOTES,
    then R743's own variants and flags, after the inherited ones: a flag of a kind '_resolved' follows the record's
    older flag of the kind it resolves, which must be the last of the record's inherited flags, and a flag
    context_kept_empty stands on a record whose context is empty. Any failure raises. `decisions` (R654's) is not
    read. Returns (variants, resolved, flags)."""
    r742 = r742 or _R742
    r741 = r741 or r742._R741
    r740 = r740 or r741._R740
    r738 = r738 or r740._R738
    r737 = r737 or r738._R737
    r729 = r729 or _load_mod("r729_for_r743", "analysis/r729_open_items_errata.py")
    r730 = r730 or _load_mod("r730_for_r743", "analysis/r730_complex_signs_errata.py")
    r731 = r731 or _load_mod("r731_for_r743", "analysis/r731_open_leads_errata.py")
    r732 = r732 or _load_mod("r732_for_r743", "analysis/r732_fields_round_errata.py")
    r734 = r734 or _load_mod("r734_for_r743", "analysis/r734_corrigenda_duplicates_errata.py")
    r735 = r735 or _load_mod("r735_for_r743", "analysis/r735_pr14_final_errata.py")
    variants = {k: copy.deepcopy(v) for k, v in variants.items()}
    resolved = {k: copy.deepcopy(v) for k, v in resolved.items()}
    flags = {k: list(v) for k, v in flags.items()}
    rows = {tuple(r[:6]) for r in log_rows}
    # 1. the inherited 'layer' entries: each must hold
    layer_fail = [(rid, x["locus"], x["layer"]["reading"]) for rid in sorted(set(variants) | set(resolved))
                  for x in variants.get(rid, []) + resolved.get(rid, [])
                  if "layer" in x and not r731._layer_holds(rid, x["layer"], corpus, log_rows)]
    if layer_fail:
        raise AssertionError(f"R743: inherited 'layer' entries fail on the new layer: {layer_fail}")
    # 2. the inherited resolutions
    for rid in sorted(resolved):
        for x in resolved[rid]:
            bad = r741.resolution_failures(rid, x["resolution"], corpus, rows, r729, r730, r731, r732, r734, r735,
                                           r737, r738, r740)
            if bad:
                raise AssertionError(f"R743: an inherited resolution fails on the new layer: {bad}")
    # 3. the notes of R731 to R741 (R742 wrote none with a token check)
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
                    raise AssertionError(f"R743: an inherited note ({rnd}) on {u['record']} does not point at its "
                                         f"tokens on {moving[key]['to']}, where the text moved")
                moved_ok.add(key)
                continue
            e = superseded.get(key)
            if (e is None or u.get("check") != e["check"] or set(bad) != set(e["check"])
                    or any(i >= len(tw) or tw[i] != tok for i, tok in e["now"].items())):
                raise AssertionError(f"R743: an inherited note ({rnd}) on {u['record']} no longer points at its "
                                     f"tokens ({bad})")
            failed.add(key)
    if failed != set(superseded) or moved_ok != set(moving):
        raise AssertionError("R743: a superseded or moved note check holds where it should fail")
    # 4. the inherited variant that the first edition settles
    for rid, entries in sorted(RESOLVED_VARIANTS.items()):
        for e in entries:
            hits = [x for x in variants.get(rid, []) if _hit(x, e["match"])]
            if len(hits) != 1:
                raise AssertionError(f"R743 {rid}: the variant to resolve is not open exactly once ({len(hits)})")
            bad = _reading_failures(rid, e, corpus, rows)
            if bad:
                raise AssertionError(f"R743 {'; '.join(bad)}")
            variants[rid].remove(hits[0])
            if not variants[rid]:
                del variants[rid]
            resolved.setdefault(rid, []).append({**hits[0], "resolution": resolution_of(e)})
    # 5. inherited flags whose text R743 replaces, in place
    for rid, reps in sorted(FLAGS_REPLACED.items()):
        for old, new in reps:
            n = flags.get(rid, []).count(old)
            if n != 1:
                raise AssertionError(f"R743 {rid}: the flag to replace occurs {n} times among the inherited flags")
            flags[rid][flags[rid].index(old)] = new
    # 6. notes on inherited open variants; R743's own variants and flags
    for rid in sorted(VARIANT_NOTES):
        variants[rid] = _noted(rid, variants.get(rid, []))
    for rid, vs in OPEN_VARIANTS.items():
        if rid not in corpus:
            raise AssertionError(f"R743: open variant on {rid}, which is not a record")
        variants[rid] = variants.get(rid, []) + copy.deepcopy(vs)
    for rid, fl in FLAGS.items():
        if rid not in corpus:
            raise AssertionError(f"R743: a flag on {rid}, which is not a record")
        older = RESOLVED_FLAG_OF.get(rid)
        if older and (not flags.get(rid) or _kind(flags[rid][-1]) != older):
            raise AssertionError(f"R743 {rid}: the record's last inherited flag is not the {older} flag that R743's "
                                 f"flag follows")
        if rid in CONTEXT_KEPT_EMPTY and corpus[rid].get("context"):
            raise AssertionError(f"R743 {rid}: the context said to be empty is {corpus[rid].get('context')!r}")
        flags[rid] = flags.get(rid, []) + list(fl)
    return variants, resolved, flags


# ---------------------------------------------------------------------------- censuses

def g12_edit(pre: dict, layer: dict, pre_undo: dict, undo: dict) -> dict:
    """Step G12's edit against R742's layer, field by field, step H's marks set aside on both layers: each of TEXT's
    records, with its edits and fragments run on R742's text, gives the new text in every field (the fields that stay
    are named); every other record's text is R742's; and outside the text the fields that differ are those that the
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
    """Step H on R742's layer against R743's, row by row, keyed by (record, token index): the rows that go, come and
    change (H_GONE, H_ADDED, H_CHANGED), no record that loses step H's class, R732-04's edge marks and the rows that
    keep a [?] inside a word (R738's lists, unmoved), and the withheld marks (the same)."""
    old, new = _R741._h_by_index(pre_rows), _R741._h_by_index(rows)
    edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] == edge_ref)
    inner = sorted((r[0], int(r[3].split()[1])) for r in rows if r[1] == "H" and r[6] != edge_ref and "-[?]-" in r[5])
    gone = [[*k, *old[k]] for k in sorted(set(old) - set(new))]
    added = [[*k, *new[k]] for k in sorted(set(new) - set(old))]
    changed = [[*k, *old[k], *new[k]] for k in sorted(set(old) & set(new)) if old[k] != new[k]]
    class_gone = sorted({k[0] for k in old} - {k[0] for k in new})
    return {"r742_rows": len(old), "r743_rows": len(new), "gone": gone, "added": added, "changed": changed,
            "as_recorded": (gone == [list(x) for x in H_GONE] and added == [list(x) for x in H_ADDED]
                            and changed == [list(x) for x in H_CHANGED]
                            and len(new) == len(old) - len(H_GONE) + len(H_ADDED)),
            "class_gone": class_gone,
            "edge": [list(x) for x in edge], "edge_as_recorded": edge == sorted(_R738.EDGE_ROWS_R738),
            "inner_losses": [list(x) for x in inner], "inner_losses_as_recorded": inner == sorted(_R738.INNER_LOSSES),
            "withheld": [len(pre_held), len(held)], "withheld_equal": pre_held == held}


ANNOTATION_KEYS = ("corrections", "open_variants", "resolved_variants", "flags")


def annotation_moves(pre: dict, layer: dict) -> dict:
    """The records whose 'r710' annotation moves between R742's layer and R743's, derived again key by key from R742's
    layer and R743's tables: the corrections gain G12 before H in TEXT's records and nowhere else (no record gains or
    loses H); the flags are R742's with FLAGS_REPLACED's texts in place and R743's after them; the open variants are
    R742's less the one that R743 resolves, with VARIANT_NOTES' notes, and R743's after them; the resolutions are
    R742's with R743's after them, each holding its variant's fields whole and the resolution that its table entry
    yields."""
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
        want = ([c for c in old if c != "H"] + ["G12"] + (["H"] if "H" in old else [])) if rid in TEXT else old
        if ann(layer, rid, "corrections") != want:
            wrong.setdefault(rid, []).append("corrections")
        reps = dict(FLAGS_REPLACED.get(rid, []))
        if ann(layer, rid, "flags") != [reps.get(f, f) for f in ann(pre, rid, "flags")] + FLAGS.get(rid, []):
            wrong.setdefault(rid, []).append("flags")
        settled = RESOLVED_VARIANTS.get(rid, [])
        keep = [v for v in copy.deepcopy(ann(pre, rid, "open_variants"))
                if not any(_hit(v, e["match"]) for e in settled)]
        gone = [v for e in settled for v in copy.deepcopy(ann(pre, rid, "open_variants")) if _hit(v, e["match"])]
        if ann(layer, rid, "open_variants") != _noted(rid, keep) + OPEN_VARIANTS.get(rid, []):
            wrong.setdefault(rid, []).append("open_variants")
        res, old_res = ann(layer, rid, "resolved_variants"), ann(pre, rid, "resolved_variants")
        new_res = res[len(old_res):]
        if (res[:len(old_res)] != old_res
                or [{k: v for k, v in x.items() if k != "resolution"} for x in new_res] != gone
                or [x.get("resolution") for x in new_res] != [resolution_of(e) for e in settled]):
            wrong.setdefault(rid, []).append("resolved_variants")
    return {"records": out, "as_named": set(out) == _named(), "not_as_the_tables_say": wrong,
            "holds": set(out) == _named() and not wrong}


def approx_census(layer: dict) -> dict:
    """The token '≈' on a layer: the records that hold it as a token of its own, with their tokens, and the number of
    records where it stands inside another token's label (a fraction's)."""
    own, inside = {}, set()
    for rid, rec in layer.items():
        tw = [t for t in rec.get("transliteratedWords") or [] if t != NL]
        if ALT in tw:
            own[rid] = " ".join(tw)
        elif any(ALT in t for t in tw):
            inside.add(rid)
    return {"own_token": dict(sorted(own.items())), "in_a_label_records": len(inside)}


def new_facts(layer: dict) -> dict:
    """The counts that the texts state about a layer (NEW_FACTS; PRE_FACTS names those of R742's layer), computed."""
    zg = {r for r in layer if "Zg" in r}
    so = {r for r in layer if layer[r].get("support") == "Stone object"}
    ac = approx_census(layer)
    return {"clay_object": sorted(r for r in layer if layer[r].get("support") == "Clay object"),
            "anemospilia": sorted(r for r in layer if layer[r].get("site") == "Anemospilia"),
            "inatos": sorted(r for r in layer if layer[r].get("site") == "Inatos"),
            "empty_site": sorted(r for r in layer if not layer[r].get("site")),
            "zg_records": len(zg), "zg_stone_object": len(zg & so), "stone_object_not_zg": len(so - zg),
            "approx_own_token": sorted(ac["own_token"]), "approx_in_a_label_records": ac["in_a_label_records"],
            "arkhalkhori_named_arkh": sum(1 for r in layer if r.startswith("ARKH")
                                          and layer[r].get("site") == "Arkhalkhori"),
            "context_values": sorted({layer[r].get("context") for r in layer if layer[r].get("context")})}


def like_places(layer: dict) -> dict:
    """The open variants of the status OPEN_EDITION_VS_YOUNGER whose baseline has no divider and whose alternative is
    a word divider, and whose source names an edition first (the divider is the edition's; where the source begins
    with Younger, the divider is his against the edition): 'records' gives each record with the number of such
    variants (on R742's layer LIKE_PLACES; R743 adds PE 1 and PE Zb 3), 'in_transcription' the records whose
    variant says that the record's transcription has the divider, and 'other_status' the variants of another
    status that are worded the same way (an edition's divider, no source of Younger's first)."""
    def like(v: dict) -> bool:
        src = v.get("source", "").split(": ", 1)[-1]
        return ("no divider" in v.get("baseline", "") and "word divider (U+10101)" in v.get("alternative", "")
                and not src.startswith("Younger"))
    recs, in_tr, other = {}, [], {}
    for rid, rec in layer.items():
        for v in (rec.get("r710") or {}).get("open_variants", []):
            if not like(v):
                continue
            if v.get("status") != "OPEN_EDITION_VS_YOUNGER":
                other[rid] = v.get("status")
                continue
            recs[rid] = recs.get(rid, 0) + 1
            if "transcription has it" in json.dumps(v, ensure_ascii=False) and rid not in in_tr:
                in_tr.append(rid)
    return {"records": dict(sorted(recs.items())), "variants": sum(recs.values()), "in_transcription": sorted(in_tr),
            "other_status": dict(sorted(other.items()))}


_PERIODS = ("EM", "MM", "LM", "EH", "MH", "LH", "EC", "MC", "LC", "EB", "MB", "LB")
_PERIOD = r"(?:" + "|".join(_PERIODS) + r")\s?(?:III|II|IV|I|V)\s?[ABC]?\d?"
_TWO_PERIODS = re.compile(r"(" + _PERIOD + r")\s?(?:-|–|/|to)\s?(" + _PERIOD + r"|(?:III|II|I)\s?[ABC]?\d?)", re.I)


def span_contexts(layer: dict, folder: Path | None = None) -> dict | None:
    """The site's convention for a context that Younger gives across two periods or phases ('MM IIIB-LM IA
    context'), counted on the site's copy of his commentary (one file per record, named by the record's key with
    every character that is no letter or digit written as its code between underscores). Taken: the records whose
    heading (the file's <dt>) has two period names joined by '-', '/' or 'to' within the 60 characters before the
    word 'context'. They are sorted by what the layer's field holds: the later of the two ('later'; a figure for a
    sub-phase, as in 'LM III A1', is dropped, since the field has none), nothing ('empty') or another value
    ('other', with the value). None when the folder is not on this machine."""
    folder = Path(folder) if folder is not None else COMMENTARY
    if not folder.is_dir():
        return None
    later, empty, other = [], [], {}
    for key, rec in layer.items():
        p = folder / ("".join(c if c.isalnum() else f"_{ord(c):x}_" for c in key) + ".html")
        if not p.is_file():
            continue
        text = p.read_bytes().decode("utf-8", errors="replace")
        m = re.search(r"<dt>(.*?)</dt>", text, flags=re.S | re.I)
        head = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1) if m else text[:1500])))
        i = head.lower().find("context")
        hits = list(_TWO_PERIODS.finditer(head[max(0, i - 60):i])) if i >= 0 else []
        if not hits:
            continue
        first, second = (re.sub(r"\s+", "", g).upper() for g in hits[-1].groups())
        want = re.sub(r"\d+$", "", second if second[:2] in _PERIODS else first[:2] + second)
        ctx = rec.get("context") or ""
        if not ctx:
            empty.append(key)
        elif ctx.upper() == want:
            later.append(key)
        else:
            other[key] = ctx
    return {"later": sorted(later), "empty": sorted(empty), "other": dict(sorted(other.items()))}


def zg_stone(layer: dict) -> dict:
    """ZG_STONE against a layer: the records named Zg whose support is 'Stone object' are exactly the table's."""
    got = sorted(r for r in layer if "Zg" in r and layer[r].get("support") == "Stone object")
    return {"records": got, "read_on_an_edition": sorted(r for r, v in ZG_STONE.items() if v[2]),
            "holds": got == sorted(ZG_STONE)}


def vocabulary(layer: dict) -> dict:
    """The values of the two fields that step G12 changes, with their counts."""
    return {f: dict(sorted(collections.Counter(rec.get(f) for rec in layer.values()).items(), key=lambda x: str(x[0])))
            for f in METADATA_FIELDS}


def _pins(folder: Path, pins: dict) -> dict | None:
    if not Path(folder).is_dir():
        return None
    return {f: (Path(folder) / f).is_file() and hashlib.sha256((Path(folder) / f).read_bytes()).hexdigest() == h
            for f, h in pins.items()}


def paper_pins() -> dict | None:
    """The site's papers and pictures against their pins (None when the folder is not on this machine)."""
    return _pins(PAPERS, PAPER_PINS)


def source_pins() -> dict | None:
    """The round's own downloads against their pins (None when the folder is not on this machine)."""
    return _pins(SOURCES, SOURCE_PINS)


def article_pins() -> dict | None:
    """The first edition of the Petras inscriptions against R742's pin and size (None when the folder is absent)."""
    return _R742.article_pins()


def log_text(rows: list) -> str:
    return _R741.log_text(rows)


def _jsonable(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def layer_strings(layer: dict, log_rows: list) -> dict:
    """Every string that R743 puts into the layer or its change log: the G12 rows, and per record the open variants,
    notes, resolutions and flags that R743's tables write."""
    ann = {}
    for rid in sorted(_named()):
        a = layer[rid].get("r710") or {}
        noted = {locus for locus, _ in VARIANT_NOTES.get(rid, [])}
        own = {"open_variants": [v for v in a.get("open_variants", []) if v.get("source", "").startswith("R743:")
                                 or v.get("locus") in noted],
               "resolutions": [x["resolution"] for x in a.get("resolved_variants", [])
                               if x["resolution"]["round"] == "R743"],
               "flags": [f for f in a.get("flags", []) if f in {n for _, n in FLAGS_REPLACED.get(rid, [])}
                         or f in FLAGS.get(rid, [])]}
        ann[rid] = {k: v for k, v in own.items() if v}
    return {"g12_rows": [list(r) for r in log_rows if r[1] == "G12"], "annotations": ann}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R743 -- THE FIRST EDITION OF THE PETRAS INSCRIPTIONS READ WHOLE, AND THE REMAINING DOUBTS ABOUT FIELDS "
      "OUTSIDE THE TEXT: STEP G12, AS DATA (post hoc)")
    w("=" * 78)
    w()
    w("DECISIONS  the user's answers of 2026-12-06, and the lead's decisions on them:")
    for k, v in DECISIONS.items():
        w(f"  {k}: {v}")
    w("RULES  the ground of each correction:")
    for k, v in RULES.items():
        w(f"  {k} ({', '.join(sorted({c for s in TEXT.values() if s['rule'] == k for c in s['changes']}))}): {v}")
    r710 = _load_mod("r710_for_r743", "analysis/r710_current_corpus.py")
    r732, r735 = r710.r732, r710.r735
    _, layer, log, *_ = r710.build()
    pre, pre_log = r710.build(with_r743=False)[1:3]                 # R742's layer
    undo, pre_undo = r735.h_undo(log.rows), r735.h_undo(pre_log.rows)
    layer_json = json.dumps(layer, ensure_ascii=False, indent=0) + "\n"
    committed = CURRENT.exists() and CURRENT.read_text(encoding="utf-8") == layer_json
    layer_sha = hashlib.sha256(layer_json.encode("utf-8")).hexdigest()
    log_sha = hashlib.sha256(log_text(log.rows).encode("utf-8")).hexdigest()
    pre_sha = hashlib.sha256((json.dumps(pre, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()
    pre_log_sha = hashlib.sha256(log_text(pre_log.rows).encode("utf-8")).hexdigest()
    if (pre_sha, pre_log_sha) != (PRE_R743_SHA256, PRE_R743_LOG_SHA256):
        raise SystemExit("R710's build(with_r743=False) is not R742's layer and change log")
    rows = [r for r in log.rows if r[1] == "G12"]
    w()
    w(f"STEP G12  {len(TEXT)} records, {len(rows)} rows:")
    for rid, _, kind, locus, before, after, _ in rows:
        w(f"  {rid:<8} {kind:<34} {locus:<34} '{show([before]).replace(NL, '/')}' -> "
          f"'{show([after]).replace(NL, '/')}'")
    edit = g12_edit(pre, layer, pre_undo, undo)
    for rid, e in edit["edits"].items():
        moving = ", ".join(f for f, x in e["fields"].items() if x["moves"]) or "none"
        w(f"          {rid:<8} text fields that move: {moving}; tokens {e['lengths'][0]} -> {e['lengths'][1]}"
          + (f"; other fields: {edit['other_fields'][rid]}" if rid in edit["other_fields"] else ""))
    w(f"          against R742's layer the content moves in {len(edit['records_that_move'])} records, those of TEXT, "
      f"each field as its rows give it (step H's marks set aside): {edit['holds']}")
    if not edit["holds"]:
        raise SystemExit(f"step G12 moves something its table does not name: {edit}")
    hr = step_h(pre_log.rows, log.rows, pre_log.held, log.held, r732.EDGE_REF)
    w(f"STEP H   R732's rule, unchanged: rows {hr['r742_rows']} -> {hr['r743_rows']}; gone "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["gone"]) or "none") + "; added "
      + (", ".join(f"{g[0]} {g[1]} {g[3]}" for g in hr["added"]) or "none") + "; changed "
      + (", ".join(f"{g[0]} {g[1]} {g[3]} -> {g[5]}" for g in hr["changed"]) or "none")
      + f"; records that lose the class: {', '.join(hr['class_gone']) or 'none'}; edge marks {len(hr['edge'])} (as "
      f"recorded: {hr['edge_as_recorded']}); inner losses as recorded: {hr['inner_losses_as_recorded']}; withheld "
      f"marks {hr['withheld'][0]} -> {hr['withheld'][1]} (the same marks: {hr['withheld_equal']})")
    if (not hr["as_recorded"] or hr["class_gone"] or not hr["edge_as_recorded"]
            or not hr["inner_losses_as_recorded"] or not hr["withheld_equal"]):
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
    res = r735.translated_words_residue(base, layer, undo, r710.r731)
    res_pre = r735.translated_words_residue(base, pre, pre_undo, r710.r731)
    w(f"TRANSLATEDWORDS R735's residue, stale in place: {res_pre['stale_in_place']} -> {res['stale_in_place']}; the "
      f"same census as on R742's layer: {res == res_pre}")
    ac_pre, ac = approx_census(pre), approx_census(layer)
    w(f"'≈'      as a token of its own: {len(ac_pre['own_token'])} records -> {len(ac['own_token'])} "
      f"({', '.join(f'{r} {t}' for r, t in ac['own_token'].items())}); inside a label: "
      f"{ac_pre['in_a_label_records']} records -> {ac['in_a_label_records']}")
    w()
    ann_pre, ann = r735.annotation_counts(pre), r735.annotation_counts(layer)
    moves = annotation_moves(pre, layer)
    w("RESOLVED (the first edition settles it; no row of step G12): " + "; ".join(
        f"{rid} {e['match']['locus']} ({e['match']['source_prefix']} {e['decision']}, {e['reads']}, the reading of "
        f"step {', '.join(r[0] for r in e['rows'])})" for rid, es in RESOLVED_VARIANTS.items() for e in es))
    w(f"OPEN VARIANTS (R743: {sum(len(v) for v in OPEN_VARIANTS.values())} in {len(OPEN_VARIANTS)} records; not "
      f"applied): " + "; ".join(f"{rid} {v['locus']} ({v['status']})" for rid, vs in OPEN_VARIANTS.items() for v in vs))
    w("VARIANT NOTES: " + "; ".join(f"{rid} {locus}" for rid, ns in VARIANT_NOTES.items() for locus, _ in ns))
    w("FLAGS REPLACED: " + "; ".join(f"{rid} {_kind(a)}" for rid, reps in FLAGS_REPLACED.items() for a, _ in reps))
    w("FLAGS: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
        _kind(f) for fl in FLAGS.values() for f in fl).items())) + f" ({sum(len(v) for v in FLAGS.values())} on "
      f"{len(FLAGS)} records)")
    w(f"LAYER    open variants {ann_pre['open_variants']} in {ann_pre['open_variant_records']} records -> "
      f"{ann['open_variants']} in {ann['open_variant_records']}; resolved {ann_pre['resolved_variants']} -> "
      f"{ann['resolved_variants']}; flags {ann_pre['flags']} on {ann_pre['flag_records']} records -> {ann['flags']} on "
      f"{ann['flag_records']}; corrections {len(pre_log.rows)} in {len(pre_log.by_rec)} records -> {len(log.rows)} in "
      f"{len(log.by_rec)}")
    w(f"         the annotations move in {len(moves['records'])} records, those that R743's tables name, each as its "
      f"table says: {moves['holds']}")
    if not moves["holds"]:
        raise SystemExit(f"the annotations do not move as R743's tables say: {moves}")
    w(f"         R710's build sha256 {layer_sha[:16]}..., change log {log_sha[:16]}... (R742's layer "
      f"{pre_sha[:16]}..., change log {pre_log_sha[:16]}...); the committed layer is this build: {committed}")
    facts_pre, facts = new_facts(pre), new_facts(layer)
    w(f"FACTS    on R742's layer: {facts_pre}")
    w(f"FACTS    on the new layer: {facts}")
    if facts != NEW_FACTS or any(facts_pre[k] != v for k, v in PRE_FACTS.items()):
        raise SystemExit("the numbers that the texts state are not the layers'")
    zs = zg_stone(layer)
    w(f"Zg       the records named Zg that keep 'Stone object': {len(zs['records'])}, the table's: {zs['holds']}; read "
      f"on an edition for R743: {', '.join(zs['read_on_an_edition'])}")
    if not zs["holds"]:
        raise SystemExit("the Zg records with 'Stone object' are not the table's")
    like_pre, like = like_places(pre), like_places(layer)
    like_new = sorted(set(like["records"]) - set(like_pre["records"]))
    w(f"LIKE     records with an open variant (OPEN_EDITION_VS_YOUNGER) in which an edition has a word divider that "
      f"Younger and the record's token lists lack: {len(like_pre['records'])} on R742's layer, with "
      f"{like_pre['variants']} such variants ({', '.join(f'{r} {n}' for r, n in like_pre['records'].items())}); the "
      f"record's transcription has the divider in {', '.join(like_pre['in_transcription'])}; of another status: "
      f"{', '.join(f'{r} ({s})' for r, s in like_pre['other_status'].items())}; on the new layer "
      f"{len(like['records'])} records, with {', '.join(like_new) or 'none'}")
    if (like_pre["records"] != LIKE_PLACES or like_pre["in_transcription"] != LIKE_IN_TRANSCRIPTION
            or like_pre["other_status"] != LIKE_OTHER_STATUS or like_new != ["PE1", "PEZb3"]
            or like["variants"] != like_pre["variants"] + 2 or like["other_status"] != LIKE_OTHER_STATUS):
        raise SystemExit("the like places are not the table's")
    kept_r742 = sorted(rid for rid in pre for f in (pre[rid].get("r710") or {}).get("flags", [])
                       if "context stays empty" in f)
    kept = sorted(rid for rid in layer for f in (layer[rid].get("r710") or {}).get("flags", [])
                  if _kind(f) == "context_kept_empty")
    w(f"CONTEXT  flags of the kind context_kept_empty: {len(kept)} ({', '.join(kept)}); R742's flags that say 'The "
      f"context stays empty' inside another kind: {', '.join(kept_r742)}")
    if kept != sorted(CONTEXT_KEPT_EMPTY) or kept_r742 != sorted(CONTEXT_KEPT_EMPTY_R742):
        raise SystemExit("the contexts kept empty are not the table's")
    sc = span_contexts(layer)
    if sc is None:
        w("SPANS    not on this machine (LINA_YOUNGER_COMMENTARY): the site's convention for a context across two "
          "periods is not recounted")
    else:
        w(f"SPANS    records whose heading in the site's copy of Younger's commentary gives a context across two "
          f"periods or phases: {len(sc['later']) + len(sc['empty']) + len(sc['other'])}; the layer has the later "
          f"one in {len(sc['later'])}, nothing in {len(sc['empty'])} ({', '.join(sc['empty'])}), another value in "
          f"{len(sc['other'])} ({', '.join(f'{r} {v}' for r, v in sc['other'].items())})")
        if sc != SPAN_CONTEXTS:
            raise SystemExit("the contexts across two periods are not the table's")
    for name, pins, env in (("PAPERS", paper_pins(), "LINA_R742_INPUTS"), ("SOURCES", source_pins(),
                                                                          "LINA_R743_SOURCES"),
                            ("ARTICLE", article_pins(), "LINA_R742_ARTICLE")):
        if pins is None:
            w(f"{name:<8} not on this machine ({env}): the pins are not checked")
        elif not all(pins.values()):
            raise SystemExit(f"{name}: the files are not the pinned ones: {pins}")
        else:
            w(f"{name:<8} the {len(pins)} files are the pinned ones")
    w()
    for k, note in NOTES.items():
        w(f"NOTE {k}: {note['note']}")
    result = {"round": "r743", "post_hoc": True, "decisions": DECISIONS, "rules": RULES,
              "decided": "the lead, on the user's answer 4 of 2026-12-06 (DECISIONS)",
              "text": TEXT, "resolved_variants": RESOLVED_VARIANTS, "open_variants": OPEN_VARIANTS,
              "variant_notes": VARIANT_NOTES, "flags_replaced": FLAGS_REPLACED, "flags": FLAGS,
              "h_gone": H_GONE, "h_added": H_ADDED, "h_changed": H_CHANGED, "approx": APPROX, "zg_stone": ZG_STONE,
              "new_facts": NEW_FACTS, "pre_facts": PRE_FACTS, "paper_pins": PAPER_PINS, "source_pins": SOURCE_PINS,
              "source_urls": SOURCE_URLS, "article_pins": ARTICLE_PINS, "notes": NOTES,
              "g12_rows": [list(r) for r in rows], "g12_edit": edit, "step_h": hr,
              "lost_signs": {"r742": ls_pre, "r743": ls}, "glyph_strings": {"r742": gs_pre, "r743": gs,
                                                                           "moves": gs_moves},
              "word_census": wc, "translated_words_residue": {"r742": res_pre, "r743": res},
              "approx_census": {"r742": ac_pre, "r743": ac},
              "annotations": {"r742": ann_pre, "r743": ann, "moves": moves},
              "corrections": {"r742": [len(pre_log.rows), len(pre_log.by_rec)],
                              "r743": [len(log.rows), len(log.by_rec)]},
              "facts": {"r742": facts_pre, "r743": facts}, "zg_stone_check": zs,
              "like_places": LIKE_PLACES, "like_in_transcription": LIKE_IN_TRANSCRIPTION,
              "like_other_status": LIKE_OTHER_STATUS, "like_places_check": {"r742": like_pre, "r743": like},
              "resolved_flag_of": RESOLVED_FLAG_OF, "resolved_describes": RESOLVED_DESCRIBES,
              "context_kept_empty": list(CONTEXT_KEPT_EMPTY),
              "context_kept_empty_r742": {"table": list(CONTEXT_KEPT_EMPTY_R742), "census": kept_r742},
              "span_contexts": {"table": SPAN_CONTEXTS, "census": sc},
              "vocabulary": {"r742": vocabulary(pre), "r743": vocabulary(layer)},
              "layer_strings": layer_strings(layer, log.rows),
              "layer": {"sha256": layer_sha, "changelog_sha256": log_sha, "committed": committed,
                        "r742_sha256": pre_sha, "r742_changelog_sha256": pre_log_sha, **ann},
              "input_hashes": {"baseline": text_sha(BASELINE),
                               "r743_module": text_sha(ROOT / "analysis" / "r743_petras_first_edition_errata.py")}}
    result = _jsonable(result)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
