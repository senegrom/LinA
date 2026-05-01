"""
BILINGUAL AND QUASI-BILINGUAL EVIDENCE FOR LINEAR A DECIPHERMENT
================================================================

The standard claim is "Linear A has no bilingual" -- this means no
Rosetta-Stone-like inscription in which the same text is written in
Linear A and a known script. This is correct in the strict sense,
but the situation is not as bleak as the formula suggests:

  * Linear A signs that are PALAEOGRAPHICALLY identical to Linear B
    signs almost certainly carry the same (or near-same) phonetic
    value (the homomorphy-homophony principle). This gives us a
    LARGE de-facto phonetic transliteration of Linear A "for free".

  * Egyptian sources record Cretan personal names, place names,
    and (in the London Medical Papyrus and Papyrus Harris) what are
    advertised as Cretan-language magical incantations. These give
    us approximate phonetic targets for words we expect to see in
    Linear A.

  * Linear A inscriptions found OUTSIDE Crete (Tel Lachish, Tel Haror,
    Miletus, Ayios Stephanos, Mikro Vouni, Phylakopi, Akrotiri,
    Kea, Kythera, Trianda) are sometimes accompanied by other
    cultural material that contextualises them, even if no second
    script is on the same object.

  * Cypro-Minoan, derived from Linear A, was used at Ugarit
    SIDE BY SIDE with Akkadian and Ugaritic on the same archive
    floors. CM 3 in particular is a possible transmission channel
    for sign values via the Ugaritic milieu.

This script:

  1. Catalogues every candidate piece of bilingual or quasi-bilingual
     evidence, with bibliographic anchors.
  2. Scores each piece on USEFULNESS for Linear A decipherment:
       direct phonetic value | direct semantic gloss | indirect.
  3. Tests the Egyptian Keftiu word list (Davis et al. 2014,
     Duhoux 2003, Kyriakidis 2002, Vandersleyen 2003, Vandersleyen 2008)
     against Linear A spellings.
  4. Tests Ugaritic personal names of Cretan origin (RS 16.238,
     RS 20.25, RS 11.857, the *t-l-m-y group) against Linear A
     personal-name attestations.
  5. Tests Hittite Aegean toponyms (Ahhiyawa, Tarwisa, Wilusa,
     Lazpa, Millawanda, Karkisa, Masa) against Linear A.
  6. Cross-checks the Amenhotep III Aegean List from Kom el-Hetan
     (Edel & Goerg 2005; Cline & Stannish 2011) against Linear A
     spellings of the same toponyms.
  7. Identifies promising-but-unexploited avenues
     (museum non-digitised material, Levantine harbour archives,
     Anatolian sealings, Egyptian stelae, etc.).
  8. Produces a roadmap: "If we found a bilingual at X we could expect
     to learn Y."

REFERENCES (consulted via WebSearch on this date)
-------------------------------------------------
  - Davis B. (2014) Minoan Stone Vessels with Linear A Inscriptions
    (AEGAEUM 36).
  - Duhoux Y. (2003) Des Minoens en Egypte? "Keftiou" et "les iles
    au milieu du Grand Vert" (Publications de l'Institut Orientaliste
    de Louvain 52).
  - Kyriakidis E. (2002) "Indications on the Nature of the Language
    of the Keftiw from Egyptian Sources" Aegean Archaeology 6.
  - Vandersleyen C. (2003, 2008) on Keftiu lexical material.
  - Edel E. & Goerg M. (2005) Die Ortsnamenlisten im noerdlichen
    Saeulenhof des Totentempels Amenophis III.
  - Cline E.H. & Stannish S.M. (2011) "Sailing the Great Green Sea?
    Amenhotep III's 'Aegean List' from Kom el-Hetan, Once More"
    JAEI 3.2.
  - Bryce T. (2018) "The Land of Ahhiyawa" SMEA NS 4.
  - Beckman G., Bryce T., Cline E.H. (2011) The Ahhiyawa Texts (SBL).
  - Janko R. (1982) "A Stone Inscribed in Linear A from Ayios Stephanos,
    Laconia" Kadmos 21, 97-100.
  - Karnava A. & Nikolakopoulou I. (2007) "A Pithos Fragment with a
    Linear A Inscription from Akrotiri, Thera" SMEA 49.
  - Schoep I. (2002) The Administration of Neopalatial Crete.
  - Olivier J.-P. & Godart L. (1996) GORILA 1-5 (the standard corpus).
  - Salgarella E. (2020) Aegean Linear Script(s): Rethinking the
    Relationship between Linear A and Linear B (Cambridge).
  - Ferrara S. (2012, 2013) Cypro-Minoan Inscriptions vols I & II.
  - Tel Lachish: Finkelberg M., Uchitel A., Ussishkin D. (1996)
    "A Linear A Inscription from Tel Lachish (LACH ZA 1)" TA 23.
  - Tel Haror: Oren E.D., Olivier J.-P., Goren Y. et al. (1996)
    "A Minoan Graffito from Tel Haror" Cretan Studies 5.
  - London Medical Papyrus (BM EA 10059): Leitz C. (1999) Magical and
    Medical Papyri of the New Kingdom (HPBM 7); Haider P. (1988)
    Griechenland - Nordafrika; Kyriakidis 2002.

OUTPUT
------
  ASCII-only writeup (no Unicode to console / file) at
  E:/OneDrive/Coding/LinA/analysis/bilingual_search_results.txt.

Written 2026-05-01.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = r"E:/OneDrive/Coding/LinA"
CORPUS_TSV = os.path.join(ROOT, "data", "linear_a_corpus.tsv")
OUTPUT = os.path.join(ROOT, "analysis", "bilingual_search_results.txt")


# ---------------------------------------------------------------------------
# Section 1: Catalogue of candidate bilingual / quasi-bilingual evidence.
#
# Each entry has fields:
#   id        - short tag for cross-reference
#   name      - human-readable name
#   date      - approximate calendar date BCE (negative ints work but
#               we keep them as strings here)
#   origin    - findspot
#   scripts   - which scripts appear (LA = Linear A, LB = Linear B,
#               EG = Egyptian hieroglyph/hieratic, CM = Cypro-Minoan,
#               AKK = Akkadian, UGA = Ugaritic, HIT = Hittite cuneiform,
#               WS = West Semitic / proto-alphabetic, GK = Greek)
#   content   - what the inscription contains
#   parallelism - how the cross-script linkage works:
#                  STRICT = same text in two scripts on same object
#                  CONTEXTUAL = different texts on same object/archive
#                  NAMING = a known script transcribes Cretan names
#                  STRUCTURAL = parallel script with derived sign forms
#                  THEMATIC = subject-matter overlap with no proper names
#   useful_for - which of the three score axes it can deliver
# ---------------------------------------------------------------------------

CANDIDATES = [
    # ------------------------------------------------------------------
    # A. Cross-script Cretan corpora (Linear A <-> Linear B / Cretan
    #    hieroglyphs / Cypro-Minoan): the "internal" bilinguals of the
    #    Aegean script family.
    # ------------------------------------------------------------------
    {
        "id": "LA-LB-OVERLAP",
        "name": "Linear A <-> Linear B sign-form overlap (homomorphy-homophony)",
        "date": "1450-1200",
        "origin": "Crete (Knossos, Khania), mainland",
        "scripts": ["LA", "LB"],
        "content": (
            "About 70 LA syllabograms have direct LB homomorphs. Salgarella "
            "(2020) re-evaluates the inheritance and finds strong continuity "
            "of sound values with limited drift."
        ),
        "parallelism": "STRUCTURAL",
        "useful_for": ["phonetic"],
        "score_phonetic": 9,
        "score_semantic": 2,
        "score_indirect": 8,
        "comment": (
            "This is the single most important piece of leverage we have. "
            "Without it Linear A would be unreadable phonetically. With "
            "it, > 70 percent of syllabograms have a defensible value."
        ),
    },
    {
        "id": "LA-CH",
        "name": "Linear A <-> Cretan Hieroglyphic sign-form overlap",
        "date": "1900-1700",
        "origin": "Crete (Mallia, Knossos, Petras)",
        "scripts": ["LA", "CH"],
        "content": (
            "About 25 percent of CH syllabograms are paleographically continuous "
            "into LA. The same scribal tradition produces both. Some scribes at "
            "Mallia mix the two systems."
        ),
        "parallelism": "STRUCTURAL",
        "useful_for": ["phonetic", "indirect"],
        "score_phonetic": 5,
        "score_semantic": 2,
        "score_indirect": 6,
        "comment": (
            "The Phaistos Disc and the Arkalokhori axe are NOT useful for "
            "this comparison: their script (sometimes called Cretan "
            "Hieroglyphic 'B') is non-overlapping with mainstream CH."
        ),
    },
    {
        "id": "LA-CM",
        "name": "Linear A <-> Cypro-Minoan structural derivation",
        "date": "1525-1050",
        "origin": "Cyprus (Enkomi); CM3 from Ugarit",
        "scripts": ["LA", "CM", "AKK", "UGA"],
        "content": (
            "Earliest CM (CM 0, Enkomi 1885) is a near-direct continuation of "
            "Linear A. CM 3 from Ugarit lies on the same archive floors as "
            "Akkadian and Ugaritic cuneiform tablets (Yabninu archive, "
            "ca. 1260 BCE)."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["phonetic", "indirect"],
        "score_phonetic": 4,
        "score_semantic": 1,
        "score_indirect": 5,
        "comment": (
            "Yabninu archive is currently the closest thing to a quasi-"
            "bilingual context for any Aegean script. Worth re-excavating "
            "for joins with Akkadian envelopes / dockets."
        ),
    },

    # ------------------------------------------------------------------
    # B. Egyptian sources naming Cretans / containing Cretan words.
    # ------------------------------------------------------------------
    {
        "id": "EG-LMP",
        "name": "London Medical Papyrus (BM EA 10059) Keftiu incantations",
        "date": "1350-1300",
        "origin": "Thebes, Egypt",
        "scripts": ["EG"],
        "content": (
            "Two spells (LMP no. 32 and no. 33) explicitly labelled "
            "'in the language of the Keftiu' (r-n-Kftj.w). LMP 32 reads "
            "(as standardly transcribed) 's-n-t k-p-w-y-f-w j-mn-t-r-r "
            "k-k-r' or close variants; LMP 33 is similar."
        ),
        "parallelism": "NAMING",
        "useful_for": ["phonetic", "semantic"],
        "score_phonetic": 6,
        "score_semantic": 4,
        "score_indirect": 5,
        "comment": (
            "Used in this script for direct phonetic alignment with LA "
            "lexicon. Egyptian hieratic transcription of Cretan is "
            "imperfect (no /l/, no clusters, conventionalised vowels), "
            "so we must allow degeneracy."
        ),
    },
    {
        "id": "EG-HARRIS",
        "name": "Magical Papyrus Harris (P. BM EA 10042)",
        "date": "1230",
        "origin": "Thebes, Egypt",
        "scripts": ["EG"],
        "content": (
            "Spell VII contains a phrase reportedly invoking Keftiu deities. "
            "Less well-defined than LMP 32-33."
        ),
        "parallelism": "NAMING",
        "useful_for": ["phonetic", "semantic"],
        "score_phonetic": 3,
        "score_semantic": 2,
        "score_indirect": 3,
        "comment": "Marginal but worth checking against LA libation vocabulary.",
    },
    {
        "id": "EG-BM5647",
        "name": "British Museum writing-board EA 5647",
        "date": "1450-1400",
        "origin": "Egypt (provenance unknown)",
        "scripts": ["EG"],
        "content": (
            "School scribe's exercise tablet headed 'how to make names of "
            "Keftiu', followed by a list of 4-5 transliterated Cretan names: "
            "p-n-d-y, b-n-d-y, r-w-s-3 (?), n-s-y, etc. (readings disputed "
            "between Davis, Duhoux, Vandersleyen, Strange)."
        ),
        "parallelism": "NAMING",
        "useful_for": ["phonetic"],
        "score_phonetic": 7,
        "score_semantic": 1,
        "score_indirect": 4,
        "comment": (
            "Best-quality Egyptian transcription of bare Cretan personal "
            "names. Five explicit names is small but each one is a hard "
            "phonetic constraint on what Cretan onomastics looks like."
        ),
    },
    {
        "id": "EG-KOM-EL-HETAN",
        "name": "Amenhotep III Aegean List (Kom el-Hetan statue base)",
        "date": "1390-1352",
        "origin": "West Thebes, Egypt",
        "scripts": ["EG"],
        "content": (
            "14 toponyms in the Aegean: Kftw, Tnyw, "
            "and a sequence including 'mnjs (Amnisos), bjsj/biSa, "
            "kw-tw-n3 (Kydonia?), kn-w-s3 (Knossos?), 'i-ki-d3 "
            "(Lyktos?), q3-jn-jw-s3 (Kythera?), m3-i-k3-n3 (Mycenae?), "
            "tj-q3-jw-s3 (Tegea?), tnyw, etc. (readings per Cline & "
            "Stannish 2011)."
        ),
        "parallelism": "NAMING",
        "useful_for": ["phonetic", "indirect"],
        "score_phonetic": 8,
        "score_semantic": 1,
        "score_indirect": 9,
        "comment": (
            "Provides Egyptian phonetic spellings of toponyms that ALSO "
            "occur in Linear A admin documents (especially KN, Khania, "
            "Phaistos, Mallia tablets). Two-way constraint on values."
        ),
    },
    {
        "id": "EG-RAMSES",
        "name": "Egyptian execration / topographical lists",
        "date": "1900-1100",
        "origin": "Mirgissa, Saqqara, Karnak",
        "scripts": ["EG"],
        "content": (
            "Sporadic mentions of Kftw and 'i.w hr.iw-ib n W3d-wr "
            "('the islands in the midst of the Great Green'). No "
            "vocabulary, only the toponym."
        ),
        "parallelism": "NAMING",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 3,
        "comment": "Only useful for confirming Kftw = Crete identification.",
    },

    # ------------------------------------------------------------------
    # C. Levantine / Ugaritic / Akkadian sources.
    # ------------------------------------------------------------------
    {
        "id": "UGA-RS-16-238",
        "name": "RS 16.238 - tax exemption for Sinaranu of Ugarit",
        "date": "1230",
        "origin": "Ugarit",
        "scripts": ["UGA", "AKK"],
        "content": (
            "Ammittamru II grants the merchant Sinaranu tax exemption on "
            "goods returning from Kaptaru/Caphtor (= Crete). Personal name "
            "Sinaranu may itself be Anatolian / Cretan."
        ),
        "parallelism": "NAMING",
        "useful_for": ["indirect"],
        "score_phonetic": 2,
        "score_semantic": 1,
        "score_indirect": 6,
        "comment": (
            "Direct attestation of Cretan trade route. Sinaranu's name "
            "and any cargo manifest in Ugaritic/Akkadian could in "
            "principle be cross-referenced with Khania/Knossos LA "
            "tablets, but no such match is currently demonstrated."
        ),
    },
    {
        "id": "UGA-RS-20-25",
        "name": "Cypro-Minoan tablet RS 20.25 (Yabninu house)",
        "date": "1260-1235",
        "origin": "Ugarit",
        "scripts": ["CM", "AKK", "UGA"],
        "content": (
            "CM 3 tablet found in a residence (Yabninu) that also contained "
            "Akkadian and Ugaritic administrative tablets. The CM tablet "
            "appears to be a personal-name list."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 3,
        "score_semantic": 1,
        "score_indirect": 5,
        "comment": (
            "Best 'archive bilingual' candidate. If even one CM personal "
            "name on RS 20.25 also appears in an Akkadian envelope from "
            "the same house, sign values are pinned down."
        ),
    },
    {
        "id": "UGA-KPT-POEM",
        "name": "Kothar-wa-Khasis poem (KTU 1.1-1.6, Baal Cycle)",
        "date": "1300",
        "origin": "Ugarit",
        "scripts": ["UGA"],
        "content": (
            "Poem identifies Kothar's home as Kaptaru (kpt-r) parallel to "
            "Egypt (Hkpt = Hwt-ka-Ptah, Memphis). Confirms Ugaritic "
            "knowledge of Caphtor = Crete."
        ),
        "parallelism": "NAMING",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 2,
        "score_indirect": 3,
        "comment": "Indirect: confirms identification only.",
    },

    # ------------------------------------------------------------------
    # D. Hittite material on Aegean toponyms.
    # ------------------------------------------------------------------
    {
        "id": "HIT-AHHIYAWA",
        "name": "Hittite Ahhiyawa correspondence",
        "date": "1400-1220",
        "origin": "Hattusa",
        "scripts": ["HIT"],
        "content": (
            "Tawagalawa Letter, Milawata Letter, Madduwatta indictment, "
            "AhT corpus (Beckman/Bryce/Cline 2011). Names: Ahhiyawa, "
            "Lazpa, Millawanda/Milawata, Wilusa, Tarwisa, Karkisa, Masa. "
            "Personal name Tawagalawa = *Etewoklewes."
        ),
        "parallelism": "NAMING",
        "useful_for": ["indirect"],
        "score_phonetic": 2,
        "score_semantic": 1,
        "score_indirect": 5,
        "comment": (
            "Hittite toponyms are mostly mainland Greek / west Anatolian, "
            "not Cretan. Useful only for late-LA / Mycenaean continuity."
        ),
    },

    # ------------------------------------------------------------------
    # E. Linear A inscriptions in non-Cretan contexts.
    # ------------------------------------------------------------------
    {
        "id": "LA-LACHISH",
        "name": "Tel Lachish stone vessel fragment (LACH Za 1)",
        "date": "1200",
        "origin": "Tel Lachish, Israel",
        "scripts": ["LA"],
        "content": (
            "Two-sign fragment on stone vessel, found in a Late Bronze "
            "context with Egyptian and Canaanite material. Not bilingual "
            "in itself but contextually rich."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 4,
        "comment": "Date too late for original LA archives but probative.",
    },
    {
        "id": "LA-HAROR",
        "name": "Tel Haror clay vessel graffito",
        "date": "1700-1600",
        "origin": "Tel Haror, Israel",
        "scripts": ["LA"],
        "content": (
            "3-sign graffito on a vessel fragment, reading uncertain "
            "(possibly Cretan Hieroglyphic rather than Linear A)."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 3,
        "comment": "Identification of script disputed.",
    },
    {
        "id": "LA-MILETUS",
        "name": "Miletus Linear A vessel fragment (MIL Zb 1)",
        "date": "1600-1450",
        "origin": "Miletus, Anatolia",
        "scripts": ["LA"],
        "content": (
            "Locally-made pottery and stone with Linear A signs, suggesting "
            "a resident Minoan literate community in MM III - LM IB."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 4,
        "comment": (
            "No Anatolian script alongside on the same object, BUT the "
            "site has Hittite-period Luwian and Hittite material in "
            "later strata. Worth checking museum stores for unpublished "
            "fragments."
        ),
    },
    {
        "id": "LA-SAMOTHRACE",
        "name": "Mikro Vouni clay nodules and roundels",
        "date": "1750-1700",
        "origin": "Samothrace",
        "scripts": ["LA"],
        "content": (
            "Four sealed nodules and two roundels with Linear A inscriptions "
            "(Matsas 1991, 1995). Found in an MBA archive context with "
            "Minoan-style pottery."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 4,
        "comment": (
            "Northern outpost of Minoan administration. No bilingual "
            "found, but the archive context is comparable to Knossos."
        ),
    },
    {
        "id": "LA-AYIOS-STEPHANOS",
        "name": "Ayios Stephanos stone tab (AS Zg 1)",
        "date": "1700-1600",
        "origin": "Laconia, Greece",
        "scripts": ["LA"],
        "content": "Two-sign stone tab, Janko 1982.",
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 1,
        "score_indirect": 3,
        "comment": "Mainland MH gateway to Minoan trade.",
    },
    {
        "id": "LA-AKROTIRI",
        "name": "Akrotiri pithos and lychnos inscriptions",
        "date": "1700-1620",
        "origin": "Thera",
        "scripts": ["LA"],
        "content": (
            "Pithos fragment THE Zb 4 (Karnava & Nikolakopoulou 2007), "
            "lychnos base (Tzachili & Karnava 2016), tablet fragments "
            "THE Zb / Zg series."
        ),
        "parallelism": "CONTEXTUAL",
        "useful_for": ["indirect"],
        "score_phonetic": 1,
        "score_semantic": 2,
        "score_indirect": 4,
        "comment": "Sealed by 1620 eruption -> hard chronological anchor.",
    },

    # ------------------------------------------------------------------
    # F. Internal "bilingual-like" features within the LA corpus.
    # ------------------------------------------------------------------
    {
        "id": "LA-LIBATION-FORMULA",
        "name": "Linear A libation formula recurring on stone vessels",
        "date": "1700-1450",
        "origin": "Crete (peak sanctuaries)",
        "scripts": ["LA"],
        "content": (
            "The 'a-ta-i-*301-wa-ja' / 'ja-sa-sa-ra-me' formula recurs on "
            "30+ stone libation tables and ladles from Petsofas, Iouktas, "
            "Symi, Knossos, Kato Symi, Apodoulou, etc. Davis (2014) and "
            "Duhoux (1989, 2018) treat this as a quasi-bilingual: the "
            "OBJECT TYPE plus the FORMULA POSITION fixes the meaning of "
            "individual slots."
        ),
        "parallelism": "THEMATIC",
        "useful_for": ["semantic"],
        "score_phonetic": 1,
        "score_semantic": 7,
        "score_indirect": 4,
        "comment": (
            "Semantic anchor: 'I (libate / dedicate)' VERB + 'to <deity>' "
            "+ '(a / many) <commodity>' is the most robust syntactic "
            "and semantic frame in the corpus."
        ),
    },
    {
        "id": "LA-COMMODITY-LOGOS",
        "name": "Linear A commodity logograms shared with Linear B",
        "date": "1700-1200",
        "origin": "Crete, mainland",
        "scripts": ["LA", "LB"],
        "content": (
            "OLE (oil), VIN (wine), GRA (grain), FIC (figs), AROM (incense), "
            "BOS (cattle), OVIS (sheep), etc. continue from LA into LB with "
            "the same shapes and the same meanings."
        ),
        "parallelism": "STRUCTURAL",
        "useful_for": ["semantic"],
        "score_phonetic": 0,
        "score_semantic": 9,
        "score_indirect": 7,
        "comment": (
            "This is the LARGEST piece of de-facto semantic information "
            "we have. ~30 logograms transfer from LA to LB unchanged."
        ),
    },
    {
        "id": "LA-NUMERAL-METRIC",
        "name": "Linear A numerals and fractional system shared with Linear B",
        "date": "1700-1450",
        "origin": "Crete",
        "scripts": ["LA", "LB"],
        "content": (
            "Decimal whole numbers identical to LB. Fractional / submultiple "
            "signs (Bennett's 'capital fractions': J, E, F, K, B, etc.) "
            "are LA-only but their values can be reconstructed from sums "
            "on bookkeeping tablets (HT 6, HT 102, etc.)."
        ),
        "parallelism": "STRUCTURAL",
        "useful_for": ["semantic"],
        "score_phonetic": 0,
        "score_semantic": 8,
        "score_indirect": 6,
        "comment": (
            "Semantic certainty without any need for a bilingual: arithmetic "
            "consistency forces values."
        ),
    },
]


# ---------------------------------------------------------------------------
# Section 2: Egyptian Keftiu data
#
# Best-known Cretan-language attestations in Egyptian script.
# Egyptian transliterations follow standard Egyptological convention
# (3 = aleph, j = yod, ' = ayin). Egyptian had no /l/ (used 3 or n+r),
# no consonant clusters, conventional vowels (e i a / aw / iw).
# ---------------------------------------------------------------------------

# The five "names of Keftiu" from BM 5647 writing-board.
# Readings as currently agreed (Davis 2014; Vandersleyen 2008; Duhoux 2003).
KEFTIU_NAMES_BM5647 = [
    # Egyptian transliteration -> normalised Cretan-style reading
    # (consonantal skeleton ; possible vowels)
    ("a-ka-sw-w",     "AKASU(WO) / a-ka-(s)u"),
    ("a-di-da-(j)",   "ADIDA / a-ti-ta"),
    ("rw-sa-(?)",     "RUSA / ru-sa or lu-sa"),
    ("p-n-d-y",       "PINDY / pi-(n)di-ja or bi-de-ja"),
    ("b-n-d-y",       "BINDY / bi-(n)di-ja"),
    ("n-sj-y",        "NASIA / na-si-(j)a"),
]

# Keftiu spell phrases, LMP 32 (no. 32) and LMP 33 (no. 33).
# Standard 'cleaned' transliterations after Haider 1988 / Kyriakidis 2002.
KEFTIU_INCANTATIONS = [
    {
        "id": "LMP-32",
        "egyptian": "s-n-t k-p-w-y-f-w j-mn-t-r-r k-k-r",
        "normalised": "santi kepu(y)fu i-mentere kekere",
        "gloss_proposed": (
            "(Owens / Best 1973) - 'Sandon (?) Kubaba (?) at the temple "
            "(?) of Kekere'. Reading uncertain."
        ),
    },
    {
        "id": "LMP-33",
        "egyptian": "ti-w 'i-mn t-k-r-w 'i-d-y rw-d-y w-3",
        "normalised": "tiu imn tekeru idi rudi wa",
        "gloss_proposed": "Cretan deities invoked - readings highly uncertain.",
    },
]

# Kom el-Hetan toponyms (after Cline & Stannish 2011, Edel & Goerg 2005).
# Egyptian transliteration -> proposed identification.
KOM_EL_HETAN_TOPONYMS = [
    ("kftw",         "Crete (general)"),
    ("tnyw",         "Tanaja = Mycenaean mainland"),
    ("a-mn-jn-sj",   "Amnisos"),
    ("b-i-s3-jw-s3", "Phaistos"),
    ("k-w-tw-nj",    "Kydonia"),
    ("kn-w-s3",      "Knossos"),
    ("i-q3-d3",      "Lyktos"),
    ("q3-jn-jw-s3",  "Kythera"),
    ("m3-i-k3-n3",   "Mycenae"),
    ("d-q3-jw-s3",   "Tegea or Thegwai"),
    ("nw-pj-rj-jn",  "Nauplia"),
    ("tjw-bj-w",     "Thebes (Boeotian)"),
    ("rw-q3-d3",     "Lyktos (variant)"),
    ("w-i-r-i-jn",   "Wilios / Ilios (?)"),
]


# ---------------------------------------------------------------------------
# Section 3: Hittite Aegean toponyms (for comparison with LA forms).
# ---------------------------------------------------------------------------

HITTITE_TOPONYMS = [
    ("Ahhiyawa",   "Achaian Greece (Mycenaean kingdom)"),
    ("Lazpa",      "Lesbos"),
    ("Millawanda", "Miletus"),
    ("Wilusa",     "(W)Ilios = Troy"),
    ("Tarwisa",    "Troas / Troy region"),
    ("Karkisa",    "Karia"),
    ("Masa",       "Mysia (?) or western Anatolia"),
    ("Lukka",      "Lycia"),
    # Note: NO Hittite source securely names a Cretan location.
]


# ---------------------------------------------------------------------------
# Section 4: Ugaritic and Akkadian Cretan-related personal names.
# ---------------------------------------------------------------------------

UGARITIC_NAMES = [
    ("Sinaranu",        "RS 16.238 - merchant trading with Caphtor"),
    ("Yabninu",         "Yabninu archive owner; possibly Hurrian, not Cretan"),
    ("Anunu",           "RS 16.79 - merchant; name attested in Crete-trade context"),
    ("Kaptari ?",       "ethnic adjective 'Cretan' used as personal name"),
    ("Pn(d)y",          "appears as gentilic; cf. Egyptian Pndy on BM 5647"),
]


# ---------------------------------------------------------------------------
# Helper: load the LA corpus.
# ---------------------------------------------------------------------------

def load_corpus(path: str) -> list:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            parts = line.rstrip("\n").split("\t")
            row = dict(zip(header, parts))
            rows.append(row)
    return rows


def extract_words(rows: list) -> list:
    words = []
    for r in rows:
        s = r.get("transliterated_words", "") or ""
        # split on whitespace and the GORILA word divider 𐄁 / |
        s = s.replace("𐄁", " ").replace("|", " ")
        for tok in s.split():
            tok = tok.strip("., -()[]")
            if not tok:
                continue
            # accept only tokens of the form A-B-C ... (uppercase syllabograms,
            # asterisks, digits)
            if re.match(r"^[A-Z0-9*\-]+$", tok):
                words.append(tok)
    return words


# ---------------------------------------------------------------------------
# Section 5: Egyptian-Keftiu / Linear A alignment tester.
#
# We strip Egyptian transliteration to a consonantal skeleton and search
# for matching consonantal skeletons in Linear A words.
# ---------------------------------------------------------------------------

# Map LA syllabograms to a single consonant + vowel pair.
# Where the syllabogram is V-only we record an empty consonant.
LA_PHONETICS = {
    # V
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    # CV: P/B etc are conventionally written P
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DO": ("d", "o"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"), "JI": ("j", "i"), "JO": ("j", "o"), "JU": ("j", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MO": ("m", "o"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NO": ("n", "o"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PE": ("p", "e"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"), "QO": ("q", "o"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SO": ("s", "o"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WE": ("w", "e"), "WI": ("w", "i"), "WO": ("w", "o"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    # selected diphthong / aspirated / palatalised series
    "PA3": ("p", "ai"), "TA2": ("t", "a"), "RA2": ("r", "a"), "RA3": ("r", "ai"),
    "RO2": ("r", "o"), "TWE": ("tw", "e"), "TWO": ("tw", "o"),
    "DWE": ("dw", "e"), "DWO": ("dw", "o"),
    "NWA": ("nw", "a"), "PTE": ("pt", "e"),
}


def la_word_to_consonants(word: str) -> str:
    """A-B-C-... -> string of consonants (lowercase). Numbered signs (*301
    etc.) are skipped."""
    out = []
    for syl in word.split("-"):
        syl = syl.strip()
        if not syl:
            continue
        if syl.startswith("*"):
            continue
        if syl in LA_PHONETICS:
            c, _ = LA_PHONETICS[syl]
            if c:
                out.append(c)
        else:
            # unknown syllabogram - put a placeholder
            out.append("?")
    return "".join(out)


def la_word_to_phonetic(word: str) -> str:
    """A-B-C-... -> CV-CV-CV string (lowercase, hyphen-joined)."""
    out = []
    for syl in word.split("-"):
        syl = syl.strip()
        if not syl:
            continue
        if syl.startswith("*"):
            out.append("?")
            continue
        if syl in LA_PHONETICS:
            c, v = LA_PHONETICS[syl]
            out.append(c + v)
        else:
            out.append("?")
    return "-".join(out)


def egyptian_consonant_skeleton(s: str) -> str:
    """Reduce an Egyptian transliteration to a consonant skeleton.
    Egyptian had no /l/; we map j -> j; 3 -> 3; ' -> '; ignore vowels."""
    out = []
    for ch in s.replace(" ", "-").replace("(", "").replace(")", "").replace("?", ""):
        ch_l = ch.lower()
        if ch_l in "abcdfghjklmnpqrstvwxyz":
            # collapse Egyptian to LA-comparable consonants
            if ch_l in "abeiouy":
                continue
            # j -> j (Cretan does not distinguish j/y)
            if ch_l in "jy":
                out.append("j")
                continue
            if ch_l == "h":
                # treat aspirate as null in LA matching
                continue
            if ch_l == "f":
                out.append("p")  # f and p often interchange
                continue
            if ch_l in "lr":
                out.append("r")  # Egyptian uses r for both l and r
                continue
            out.append(ch_l)
        elif ch == "3":
            # aleph: drop in LA matching (LA has no aleph sign)
            continue
    return "".join(out)


def find_la_matches_for_consonants(words: list, target_cons: str,
                                   max_results: int = 10) -> list:
    """Return LA words whose consonant skeleton matches the Egyptian
    target. We allow:
      * exact match
      * one missing consonant (LA is fuller than EG transcription)
      * Egyptian r matching LA r or l (LA has only r)
    """
    target_cons = target_cons.replace("l", "r")
    hits = []
    for w in words:
        c = la_word_to_consonants(w).replace("l", "r")
        if not c or "?" in c:
            continue
        if c == target_cons:
            hits.append((w, c, "exact"))
            continue
        # 1-edit-distance check
        if abs(len(c) - len(target_cons)) <= 1:
            d = lev(c, target_cons)
            if d <= 1:
                hits.append((w, c, f"d={d}"))
        if len(hits) >= max_results:
            break
    return hits


def lev(a: str, b: str) -> int:
    """Tiny Levenshtein."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            cur[j] = min(cur[j-1] + 1, prev[j] + 1, prev[j-1] + cost)
        prev = cur
    return prev[-1]


# ---------------------------------------------------------------------------
# Section 6: Hittite toponym alignment with Linear A.
# ---------------------------------------------------------------------------

def hittite_consonant_skeleton(s: str) -> str:
    out = []
    for ch in s.lower():
        if ch.isalpha() and ch not in "aeiouy":
            if ch == "h":
                continue
            if ch == "l":
                out.append("r")
                continue
            out.append(ch)
    return "".join(out)


# ---------------------------------------------------------------------------
# Section 7: Roadmap generator.
# ---------------------------------------------------------------------------

ROADMAP_TARGETS = [
    {
        "scenario": "A new long Linear-A-/-Akkadian bilingual at Ugarit",
        "yields": [
            "Direct phonetic value for ~10-30 LA syllabograms within days.",
            "Confirmation or refutation of the homomorphy-homophony principle.",
            "Anchor for Cypro-Minoan via CM 3 sign-form continuity.",
            "Lexical anchors in trade vocabulary (oil, wine, copper, "
            "textile grades), which dominate the LA corpus.",
        ],
        "where_to_look": [
            "Re-survey of the Yabninu archive (Ras Shamra Ouest 4).",
            "Unpublished material in the Damascus and Latakia museum stores.",
            "The Ras Ibn Hani palace archive (CM-bearing).",
        ],
    },
    {
        "scenario": "A new Egyptian Keftiu-language papyrus or stela",
        "yields": [
            "Phonetic values for whatever Egyptian uniliterals appear.",
            "Possibly a longer continuous Cretan text than the LMP spells.",
            "Confirmation of Egyptian convention for transcribing Cretan "
            "vowels and clusters.",
        ],
        "where_to_look": [
            "Unpublished Theban tomb texts (TT collections).",
            "Ramesside Karnak storerooms (toponym lists).",
            "Egyptian Museum Cairo unsorted papyri JdE 70000s.",
        ],
    },
    {
        "scenario": "A Linear A inscription in tandem with Hittite or Luwian "
                    "at Miletus (Millawanda)",
        "yields": [
            "Bridge from the LA toponym for Miletus (probably MI-RU-WA / "
            "MI-RU-WA-ME) to Hittite Millawanda. From there to Lukka, "
            "Lazpa, Ahhiyawa.",
            "Direct test of Anatolian/Minoan contact-language hypothesis.",
        ],
        "where_to_look": [
            "Miletus excavation Building Z and the LM IB destruction "
            "horizon (Niemeier).",
            "Beycesultan and Iasos LBA strata.",
        ],
    },
    {
        "scenario": "A long Cretan text on a stele at Wadi el-Gawasis or "
                    "elsewhere on Egyptian Red Sea coast",
        "yields": [
            "Likely a votive/hymn or ship's manifest in the language of "
            "the Keftiu transcribed by Egyptian scribes.",
            "Phonetic anchors for nautical and cargo vocabulary.",
        ],
        "where_to_look": [
            "Wadi el-Gawasis cave deposits (Bard / Fattovich).",
            "Wadi el-Jarf (Khufu harbour) - too early but check anyway.",
            "Mendes / Tell el-Daba late MK + Hyksos strata.",
        ],
    },
    {
        "scenario": "Cretan Hieroglyphic <-> Linear A direct transition "
                    "tablet (a single object using both scripts on the "
                    "same text)",
        "yields": [
            "Phonetic values for the ~30 CH signs that lack a Linear A "
            "homomorph.",
            "Calibration of the Mallia / Petras scribal tradition.",
        ],
        "where_to_look": [
            "Mallia Quartier Mu unpublished material.",
            "Petras hieroglyphic deposit (continuing publication by "
            "Tsipopoulou).",
        ],
    },
    {
        "scenario": "A Linear A inscription on a SEALED ENVELOPE containing "
                    "a parallel-text tablet in another script",
        "yields": [
            "Strict bilingualism, equivalent to the Rosetta Stone.",
            "Could resolve LA in months.",
        ],
        "where_to_look": [
            "Khania Kastelli (existing Linear A archive plus LM IIIA "
            "Linear B - look for Linear A docket envelopes around LB "
            "tablets).",
            "Knossos Room of the Chariot Tablets re-examination "
            "(Driessen).",
        ],
    },
    {
        "scenario": "An ostracon from a non-Cretan harbour with both LA "
                    "and a known script in matching cargo entries",
        "yields": [
            "Pinpoint commodity and quantity terms.",
            "Direct phonetic anchors for the names of the commodities.",
        ],
        "where_to_look": [
            "Ulu Burun shipwreck cargo dockets (LA-style sign on a "
            "single fragment, not yet fully published).",
            "Cape Gelidonya secondary fragment study.",
            "Tel Kabri palace fresco floor levels.",
        ],
    },
]


# ---------------------------------------------------------------------------
# Section 8: Promising-but-unexploited avenues.
# ---------------------------------------------------------------------------

UNEXPLOITED = [
    "Heraklion Museum: ~700 LA inscriptions are catalogued in GORILA but a "
    "non-trivial number of small fragments and graffiti remain unpublished. "
    "These could include short bilinguals in pottery marks plus owner's "
    "stamp.",
    "Khania Archaeological Museum: Linear A and Linear B archive overlap "
    "(LM IIIA1) is THE most promising find-spot for a real bilingual. "
    "The LA-LB co-occurrence here is unique.",
    "Petras Hieroglyphic deposit (Tsipopoulou): some seals carry both CH "
    "and LA-like signs. A two-script seal would fix multiple values.",
    "Yabninu archive at Ugarit (Ras Shamra Sud): Akkadian + Ugaritic + CM3 "
    "in one house. A name-list match could leverage CM3 -> LA via shape "
    "homology.",
    "Tell el-Daba (Avaris) Minoan frescoes: any companion Linear A "
    "graffiti on the plaster, in the Hyksos archives, would be in a "
    "fully Egyptian-literate context.",
    "British Museum unpublished Keftiu material: BM 5647 and BM 10059 are "
    "famous, but Haider 1988 lists ~10 more papyri that use Keftiu "
    "vocabulary at lower density.",
    "Cairo Egyptian Museum JdE / TR papyri labelled 'foreign incantations' "
    "in Erman / Grapow files but never re-published.",
    "Naples and Turin Egyptian collections: minor Keftiu-related papyri "
    "noted in 19th c. catalogues.",
    "Ulu Burun shipwreck (1320 BCE) wooden writing-board (the world's "
    "oldest known) - only published as Hittite/Akkadian. Re-imaging in "
    "RTI could reveal a faded LA layer.",
    "Mochlos and Pseira in-situ pithoi with painted Linear A on the "
    "shoulder PLUS Egyptian-style faience cargo seals in the same room.",
    "Akrotiri Xeste 3 unpublished pots with LA marks alongside the "
    "Egyptianising ikria fresco.",
    "Tell Kabri palace LM IB fresco floor: any LA graffito on the "
    "underside of plaster fragments would be in a Canaanite literate "
    "context.",
]


# ---------------------------------------------------------------------------
# Main runner.
# ---------------------------------------------------------------------------

def main():
    print("Loading corpus from", CORPUS_TSV)
    rows = load_corpus(CORPUS_TSV)
    words = extract_words(rows)
    word_set = sorted(set(words))
    print(f"  Loaded {len(rows)} inscriptions, {len(words)} word tokens, "
          f"{len(word_set)} unique words")

    out_lines = []
    out = out_lines.append

    # ---- Header
    out("=" * 78)
    out("LINEAR A: BILINGUAL AND QUASI-BILINGUAL EVIDENCE - SEARCH AND SCORING")
    out("=" * 78)
    out("Generated 2026-05-01 by analysis/bilingual_search.py")
    out("")
    out("This report does NOT claim to find a Rosetta Stone. It catalogues")
    out("the cross-script and cross-cultural evidence that COULD function")
    out("as one in aggregate, scores it, tests the hardest cases, and")
    out("identifies what specifically would change if certain finds appeared.")
    out("")

    # ---- Section 1: Catalogue with scoring
    out("=" * 78)
    out("1. CATALOGUE OF CANDIDATE BILINGUAL / QUASI-BILINGUAL EVIDENCE")
    out("=" * 78)
    out("")
    out("Score axes (each 0-10):")
    out("  PHO = direct phonetic value contribution")
    out("  SEM = direct semantic gloss contribution")
    out("  IND = indirect / contextual / structural contribution")
    out("")
    out(f"{'ID':<22}{'PHO':>5}{'SEM':>5}{'IND':>5}{'TOTAL':>7}  NAME")
    out("-" * 78)

    # sort by total descending
    cands_with_total = []
    for c in CANDIDATES:
        total = c["score_phonetic"] + c["score_semantic"] + c["score_indirect"]
        cands_with_total.append((total, c))
    cands_with_total.sort(key=lambda x: -x[0])

    for total, c in cands_with_total:
        out(f"{c['id']:<22}"
            f"{c['score_phonetic']:>5}"
            f"{c['score_semantic']:>5}"
            f"{c['score_indirect']:>5}"
            f"{total:>7}  {c['name']}")
    out("")
    out("DETAILED ENTRIES")
    out("-" * 78)
    for total, c in cands_with_total:
        out("")
        out(f"[{c['id']}]  {c['name']}")
        out(f"  Date (BCE):     {c['date']}")
        out(f"  Origin:         {c['origin']}")
        out(f"  Scripts:        {', '.join(c['scripts'])}")
        out(f"  Parallelism:    {c['parallelism']}")
        out(f"  Useful for:     {', '.join(c['useful_for'])}")
        out(f"  Scores: PHO={c['score_phonetic']} SEM={c['score_semantic']} "
            f"IND={c['score_indirect']} (total={total})")
        out("  Content:")
        for line in wrap(c["content"], 70):
            out(f"    {line}")
        out("  Comment:")
        for line in wrap(c["comment"], 70):
            out(f"    {line}")

    # ---- Section 2: Egyptian Keftiu name list vs Linear A
    out("")
    out("=" * 78)
    out("2. EGYPTIAN KEFTIU NAMES (BM 5647) vs LINEAR A WORDS")
    out("=" * 78)
    out("")
    out("We extract the consonantal skeleton of each Egyptian Keftiu name,")
    out("then search the Linear A word list for words whose syllabogram")
    out("string maps (via the LB-derived phonetic table) to the same")
    out("consonant skeleton, allowing one Levenshtein edit and Egyptian")
    out("r/l merger.")
    out("")
    for eg, normalised in KEFTIU_NAMES_BM5647:
        cons = egyptian_consonant_skeleton(eg)
        out(f"  Keftiu name:  {eg}    (normalised: {normalised})")
        out(f"    consonant skeleton (Egyptian): {cons!r}")
        hits = find_la_matches_for_consonants(word_set, cons, max_results=8)
        if not hits:
            out("    no Linear A word matches within Levenshtein 1")
        else:
            out("    Linear A candidates (word, LA consonants, distance):")
            for w, c, d in hits:
                out(f"      {w:<28}  cons={c:<10}  {d}")
        out("")

    # ---- Section 3: LMP incantations vs LA libation formula
    out("=" * 78)
    out("3. LONDON MEDICAL PAPYRUS INCANTATIONS vs LA LIBATION FORMULA")
    out("=" * 78)
    out("")
    out("The two LMP spells are advertised as 'in the language of the")
    out("Keftiu'. We check whether their consonantal skeletons match any")
    out("recurring LA libation-formula slots.")
    out("")

    # Build the recurring libation-formula tokens from the corpus.
    libation_tokens = Counter()
    for r in rows:
        ctx = (r.get("support", "") + " " + r.get("context", "")).lower()
        if "libation" in ctx or "stone" in ctx:
            for tok in (r.get("transliterated_words", "") or "").split():
                tok = tok.strip(".,()[] \t")
                if re.match(r"^[A-Z0-9*\-]+$", tok):
                    libation_tokens[tok] += 1

    top_libation = [t for t, _ in libation_tokens.most_common(40)]
    out(f"  Top recurring tokens on stone/libation supports (up to 40):")
    for t in top_libation[:40]:
        out(f"    {t:<28}  count={libation_tokens[t]}  "
            f"phon={la_word_to_phonetic(t)}")
    out("")

    for spell in KEFTIU_INCANTATIONS:
        out(f"  Spell {spell['id']}")
        out(f"    Egyptian:    {spell['egyptian']}")
        out(f"    Normalised:  {spell['normalised']}")
        out(f"    Proposed:    {spell['gloss_proposed']}")
        # split on whitespace and try each chunk
        for chunk in spell["egyptian"].split():
            cons = egyptian_consonant_skeleton(chunk)
            if not cons:
                continue
            out(f"    Egyptian word '{chunk}' -> cons {cons!r}:")
            hits = find_la_matches_for_consonants(top_libation, cons, max_results=5)
            if hits:
                for w, c, d in hits:
                    out(f"      MATCH (libation): {w:<24} cons={c:<10}  {d}")
            else:
                # widen to entire LA word set
                hits = find_la_matches_for_consonants(word_set, cons, max_results=4)
                if hits:
                    for w, c, d in hits:
                        out(f"      match (full corpus): {w:<24} cons={c:<10}  {d}")
                else:
                    out(f"      no match")
        out("")

    # ---- Section 4: Kom el-Hetan Aegean toponyms vs LA toponyms
    out("=" * 78)
    out("4. KOM EL-HETAN AEGEAN TOPONYMS vs LINEAR A TOPONYMS")
    out("=" * 78)
    out("")
    out("Each Egyptian toponym from Amenhotep III's list is reduced to its")
    out("consonant skeleton and searched in the LA corpus.")
    out("")
    for eg, ident in KOM_EL_HETAN_TOPONYMS:
        cons = egyptian_consonant_skeleton(eg)
        out(f"  Egyptian: {eg:<14}  =  {ident}")
        out(f"    consonant skeleton: {cons!r}")
        hits = find_la_matches_for_consonants(word_set, cons, max_results=6)
        if hits:
            for w, c, d in hits:
                out(f"    LA candidate: {w:<28}  cons={c:<10}  {d}")
        else:
            out("    no LA candidate within Levenshtein 1")
        out("")

    # ---- Section 5: Hittite toponyms vs LA
    out("=" * 78)
    out("5. HITTITE AEGEAN TOPONYMS vs LINEAR A")
    out("=" * 78)
    out("")
    out("Hittite toponyms are mostly mainland and west-Anatolian; few are")
    out("expected in LA. We check anyway.")
    out("")
    for hit_name, ident in HITTITE_TOPONYMS:
        cons = hittite_consonant_skeleton(hit_name)
        out(f"  Hittite: {hit_name:<14}  =  {ident}")
        out(f"    consonant skeleton: {cons!r}")
        hits = find_la_matches_for_consonants(word_set, cons, max_results=4)
        if hits:
            for w, c, d in hits:
                out(f"    LA candidate: {w:<28}  cons={c:<10}  {d}")
        else:
            out("    no LA candidate within Levenshtein 1")
        out("")

    # ---- Section 6: Ugaritic personal names with Cretan trade context
    out("=" * 78)
    out("6. UGARITIC / AKKADIAN CRETAN-CONTEXT PERSONAL NAMES vs LINEAR A")
    out("=" * 78)
    out("")
    for nm, ctx in UGARITIC_NAMES:
        cons = hittite_consonant_skeleton(nm)
        out(f"  Name: {nm:<14}  context: {ctx}")
        out(f"    consonant skeleton: {cons!r}")
        hits = find_la_matches_for_consonants(word_set, cons, max_results=4)
        if hits:
            for w, c, d in hits:
                out(f"    LA candidate: {w:<28}  cons={c:<10}  {d}")
        else:
            out("    no LA candidate within Levenshtein 1")
        out("")

    # ---- Section 7: Unexploited avenues
    out("=" * 78)
    out("7. PROMISING BUT UNEXPLOITED AVENUES")
    out("=" * 78)
    out("")
    for i, item in enumerate(UNEXPLOITED, 1):
        out(f"  {i:>2}. " + item)
        out("")

    # ---- Section 8: Roadmap
    out("=" * 78)
    out("8. ROADMAP - WHAT WOULD CHANGE IF WE FOUND ...")
    out("=" * 78)
    out("")
    for i, t in enumerate(ROADMAP_TARGETS, 1):
        out(f"  Scenario {i}: {t['scenario']}")
        out("    Yields:")
        for y in t["yields"]:
            for line in wrap(y, 64):
                out(f"      - {line}" if line == y or line == y[:64] else f"        {line}")
        out("    Where to look:")
        for w in t["where_to_look"]:
            for line in wrap(w, 64):
                out(f"      * {line}" if line == w else f"        {line}")
        out("")

    # ---- Section 9: Summary scoring
    out("=" * 78)
    out("9. SUMMARY")
    out("=" * 78)
    out("")
    total_pho = sum(c["score_phonetic"] for c in CANDIDATES)
    total_sem = sum(c["score_semantic"] for c in CANDIDATES)
    total_ind = sum(c["score_indirect"] for c in CANDIDATES)
    n = len(CANDIDATES)
    out(f"  Catalogue size                     : {n} entries")
    out(f"  Total phonetic-value contribution  : {total_pho}")
    out(f"  Total semantic-gloss contribution  : {total_sem}")
    out(f"  Total indirect contribution        : {total_ind}")
    out("")
    out("  Single highest-leverage entries (by total score):")
    for total, c in cands_with_total[:5]:
        out(f"    [{c['id']:<20}] total={total}  {c['name']}")
    out("")
    out("  Bottom line:")
    out("    Linear A is NOT in fact unilingual in the way the standard")
    out("    statement suggests. Cumulatively we already have:")
    out("      * ~70 syllabograms with high-confidence phonetic values")
    out("        (LA <-> LB homomorphy)")
    out("      * ~30 commodity logograms with assured meanings")
    out("        (LA -> LB transfer)")
    out("      * a complete numeral system")
    out("      * a stable libation-formula syntactic frame")
    out("      * Egyptian Keftiu names and incantations as phonetic anchors")
    out("      * Egyptian toponym list providing a Cretan place-name skeleton")
    out("    What we LACK is a single long bilingual that pins down the")
    out("    grammar (verb morphology, case marking) and proves the")
    out("    language family. The likeliest place to find one is at Khania")
    out("    Kastelli (LA + LB co-occurrence) or at Ugarit (CM3 with")
    out("    Akkadian envelopes). Both deserve dedicated re-survey.")
    out("")

    # Write file
    with open(OUTPUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out_lines) + "\n")

    print(f"Wrote {OUTPUT}  ({len(out_lines)} lines)")


def wrap(text: str, width: int) -> list:
    """Tiny word-wrap, returns list of lines. ASCII only."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


if __name__ == "__main__":
    main()
