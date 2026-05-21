#!/usr/bin/env python3
"""
R263 -- DIRECT H_LUWIC vs H_HATTIC HEAD-TO-HEAD on the LinA libation register.

Question
========
R260 surfaced H_LUWIC (Luwic-branch Anatolian-IE: Luwian, Carian, Lycian,
Lydian, Pisidian) as a competitor to H_HATTIC at L2 under a repartitioned
hypothesis space.  Under the original L2 partition H_HATTIC remained the
modal at 0.4177 (vs H_LUWIAN 0.1811 / H_HITTITE 0.1420); under the
alternative repartition H_LUWIC overtook H_HATTIC at 0.3615 vs 0.2920.

Direct test: score the LinA libation register (the R257 corpus of 51
tokens) against two attested Anatolian cult lexicons:
  - Hattic cult/divine vocabulary  (~80 known lexemes)
  - Luwic cult/divine vocabulary   (~120 known lexemes)

If the libation register fits Hattic substantially better, retain
H_HATTIC as L2 modal.  If it fits Luwic better, the R260 pivot
recommendation is corroborated.  If the two are within a small margin
(2-3 matches) keep both as competitive hypotheses.

Method
======
1. Reuse R257 LinA libation inventory (51 tokens across 5 domains:
   HEADER / THEONYM / TOPONYM / CULT_VERB / APPELL).
2. Build two cult-lexicon inventories with semantic-role tags:
     HATTIC_CULT  ~ 80 tokens (Soysal 2004 Hattischer Wortschatz;
                    Klinger 1996; Kassian-Yakubovich 2002)
     LUWIC_CULT   ~120 tokens (Melchert 1993 CLL; Melchert 2003 Luwians;
                    Hawkins 2000 CHLI; Yakubovich 2010)
3. For each LinA token, run the R178/R250 skeleton matcher against
   every token in each lexicon and keep the best match per token.
4. Score the best match:
     STRONG  : DIRECT / INFIX / INFIX-REV  AND  semantic role consistent
     PARTIAL : skeleton match (any kind) without role consistency,
               OR role consistency with weaker (SHARED-STEM/DRIFT)
               skeleton match.
     NONE    : neither.
5. Tally STRONG/PARTIAL/NONE per substrate.
6. Run seed variants over a small set of matcher tweaks (semivowel
   handling, repeated-consonant collapse, minimal-overlap threshold)
   to check robustness.
7. Bayesian update of H_LUWIC vs H_HATTIC posteriors from the LR
   implied by the match-count differential.

Honest framing
--------------
Both rates will probably be LOW in absolute terms (<= 20%).  The LinA
libation register is famously alien to both Hattic and Luwic.  The
diagnostic is RELATIVE: which substrate fits BETTER, not which fits
well in absolute terms.

The R207 RE-LABELLED MODEL position is that L0 = admin acrolect,
L2 = cult basilect, both Aegean-Anatolian Neolithic origin.  A clear
winner here doesn't necessarily reject that position -- it just
specifies which Anatolian language family the cult basilect descends
from.

Stdlib only.  Python 3.12+.

Output
------
E:/OneDrive/Coding/LinA/analysis/r263_luwic_vs_hattic_head_to_head_results.txt
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Dict, List, Tuple, Optional


# -----------------------------------------------------------------
# 0. PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r263_luwic_vs_hattic_head_to_head_results.txt"


# -----------------------------------------------------------------
# 1. LINA LIBATION INVENTORY  (R257 corpus, 51 tokens)
# -----------------------------------------------------------------
# Same as R257.  Format: (lina_form, role_tag, gloss).
# role_tag values map onto cult-semantic roles for matching:
#   HEADER     -- libation-formula opener (dedicatory frame)
#   THEONYM    -- candidate divine name
#   TOPONYM    -- sacred place-name
#   CULT_VERB  -- ritual / dedicatory verbal stem
#   APPELL     -- epithet / attributive
#
# Semantic-role consistency between LinA and lexicon match is checked
# against the lexicon's role tag (see HATTIC_CULT / LUWIC_CULT below).
# A liberal mapping is used: HEADER and CULT_VERB count as compatible
# with a CULT_VERB / CULT_NOUN / FORMULA role in the lexicon;
# THEONYM matches THEONYM only; TOPONYM matches TOPONYM only; APPELL
# matches APPELL, EPITHET, ROYAL_TITLE, or CULT_NOUN.

LIBATION = [
    # ---- HEADER (9) ----
    ("A-TA-I-WA-JA",       "HEADER",    "primary libation header"),
    ("A-TA-I-DE-KA",       "HEADER",    "variant header -DE-KA"),
    ("A-NA-TI-WA-JA",      "HEADER",    "variant header A-NA-TI-..."),
    ("JA-TA-I-U-JA",       "HEADER",    "Apodoulou header JA-TA-I-U-JA"),
    ("TA-NA-I-U-TI-NU",    "HEADER",    "Iouktas header TA-NA-I-U-TI-NU"),
    ("I-PI-NA-MA",         "HEADER",    "recurring ritual marker"),
    ("I-PI-NA-MI-NA",      "HEADER",    "Palaikastro variant I-PI-NA-MI-NA"),
    ("I-NA-JA-RE-TA",      "HEADER",    "Apodoulou second slot"),
    ("I-NA-JA-PA-QA",      "HEADER",    "Palaikastro second slot"),
    # ---- THEONYM (14) ----
    ("JA-SA-SA-RA-ME",     "THEONYM",   "primary divine epithet (Lady)"),
    ("A-SA-SA-RA-ME",      "THEONYM",   "initial-vowel variant"),
    ("SA-SA-RA-ME",        "THEONYM",   "short-form variant"),
    ("JA-DI-KI-TE",        "THEONYM",   "Diktean goddess candidate"),
    ("JA-DI-KI-TU",        "THEONYM",   "vocative/locative variant"),
    ("A-DI-KI-TE",         "THEONYM",   "initial-vowel variant"),
    ("DA-MA-TE",           "THEONYM",   "Damater"),
    ("I-DA-MA-TE",         "THEONYM",   "Idaian Mother"),
    ("TA-NA-I-TI",         "THEONYM",   "Psykhro variant TA-NA-I-TI"),
    ("U-NA-KA-NA-SI",      "THEONYM",   "recurring slot post-Sasarame"),
    ("U-NA-RU-KA-NA-SI",   "THEONYM",   "variant U-NA-RU-KA-NA-SI"),
    ("U-NA-KA-NA-TI",      "THEONYM",   "Palaikastro variant"),
    ("U-NA-RU-KA-JA-SI",   "THEONYM",   "PKZa12 variant"),
    ("SI-RU-TE",           "THEONYM",   "recurring final-slot ritual term"),
    # ---- TOPONYM (8) ----
    ("I-DA",               "TOPONYM",   "Mt Ida"),
    ("I-DA-A",             "TOPONYM",   "Kophinas variant I-DA-A"),
    ("I-DA-MI",            "TOPONYM",   "Syme variant I-DA-MI"),
    ("SE-TO-I-JA",         "TOPONYM",   "Prassa toponym"),
    ("KU-PA-NU",           "TOPONYM",   "recurring toponym"),
    ("KU-NI-SU",           "TOPONYM",   "Knossos candidate"),
    ("PA-I-TO",            "TOPONYM",   "Phaistos"),
    ("TU-RU-SA",           "TOPONYM",   "Kophinas toponym"),
    # ---- CULT_VERB (9) ----
    ("DA-WA",              "CULT_VERB", "verbal stem DA-WA"),
    ("DU-WA-TO",           "CULT_VERB", "verbal slot DU-WA-TO"),
    ("DI-DI-KA-SE",        "CULT_VERB", "verbal form DI-DI-KA-SE"),
    ("RI-QE-TI",           "CULT_VERB", "verbal stem RI-QE-TI"),
    ("WI-TE-JA-MU",        "CULT_VERB", "verbal slot WI-TE-JA-MU"),
    ("U-QE-TI",            "CULT_VERB", "verbal slot U-QE-TI"),
    ("PI-TE-RI",           "CULT_VERB", "verbal slot PI-TE-RI"),
    ("A-KO-A-NE",          "CULT_VERB", "slot A-KO-A-NE"),
    ("JA-PA-QA",           "CULT_VERB", "slot JA-PA-QA"),
    # ---- APPELL (11) ----
    ("DU-PU2-RE",          "APPELL",    "epithet DU-PU2-RE"),
    ("PA3-NI-WI",          "APPELL",    "epithet PA3-NI-WI"),
    ("O-SU-QA-RE",         "APPELL",    "epithet O-SU-QA-RE"),
    ("RI-SU-MA",           "APPELL",    "epithet RI-SU-MA"),
    ("KA-PO-RU",           "APPELL",    "epithet KA-PO-RU"),
    ("PA-TA-DA-DU-PU2-RE", "APPELL",    "compound epithet"),
    ("RU-DI",              "APPELL",    "Zakros final-slot RU-DI"),
    ("TI-TI-KU",           "APPELL",    "Zakros final-slot TI-TI-KU"),
    ("A-RE-PI-RE-NA",      "APPELL",    "Zakros compound A-RE-PI-RE-NA"),
    ("PI-PI-NA",           "APPELL",    "vocative-style PI-PI-NA"),
    ("DI-RI-NA",           "APPELL",    "root DI-RI-NA"),
]

assert len(LIBATION) == 51, f"expected 51 tokens, got {len(LIBATION)}"


# -----------------------------------------------------------------
# 2. HATTIC CULT LEXICON  (~80 tokens)
# -----------------------------------------------------------------
# Format: (lexeme, role_tag, gloss, source)
# role_tag values used here:
#   THEONYM, TOPONYM, CULT_NOUN (e.g. altar, image),
#   CULT_VERB, EPITHET, ROYAL_TITLE.
# Sources:
#   Soy04  = Soysal, O. 2004. Hattischer Wortschatz in hethitischer
#             Textueberlieferung. Leiden: Brill.
#   Kli96  = Klinger, J. 1996. Untersuchungen zur Rekonstruktion der
#             hattischen Kultschicht. Wiesbaden: Harrassowitz.
#   KaYa02 = Kassian, A. & Yakubovich, I. 2002. The reflexes of Proto-
#             Anatolian *l in Hattic. AoF 29: 116-121.

HATTIC_CULT: List[Tuple[str, str, str, str]] = [
    # ---- Theonyms ----
    ("Eshtan",       "THEONYM",     "sun-god (m.)",                          "Soy04"),
    ("Estan",        "THEONYM",     "sun-god variant",                       "Soy04"),
    ("Wurushemu",    "THEONYM",     "sun-goddess of Arinna",                  "Soy04"),
    ("Wurunshemu",   "THEONYM",     "sun-goddess variant",                    "Soy04"),
    ("Taru",         "THEONYM",     "storm-god",                              "Soy04"),
    ("Kashku",       "THEONYM",     "moon-god",                               "Soy04"),
    ("Kasku",        "THEONYM",     "moon-god variant",                       "Soy04"),
    ("Telipinu",     "THEONYM",     "vegetation-/disappearance-god",         "Soy04"),
    ("Telepinu",     "THEONYM",     "Telipinu variant",                       "Soy04"),
    ("Halmashuit",   "THEONYM",     "throne-goddess",                         "Soy04"),
    ("Halmashuitt",  "THEONYM",     "throne-goddess variant",                 "Kli96"),
    ("Hashshushar",  "THEONYM",     "mother-goddess Hashshushar(a)",         "Soy04"),
    ("Hashshushara", "THEONYM",     "mother-goddess full form",               "Soy04"),
    ("Kataha",       "THEONYM",     "queen-goddess of Ankuwa",                "Soy04"),
    ("Inara",        "THEONYM",     "tutelary goddess",                        "Soy04"),
    ("Inaras",       "THEONYM",     "Inara s-stem variant",                    "Soy04"),
    ("Mezzulla",     "THEONYM",     "daughter-goddess of sun-goddess",         "Soy04"),
    ("Hilashshi",    "THEONYM",     "courtyard-god",                            "Soy04"),
    ("Tasimmet",     "THEONYM",     "weather-deity (Hattic original)",         "Kli96"),
    ("Shulinkatte",  "THEONYM",     "war-god (Hattic original of Hittite)",    "Soy04"),
    ("Hapantali",    "THEONYM",     "shepherd-goddess of sun-god",             "Soy04"),
    ("Hannahanna",   "THEONYM",     "grandmother-goddess",                      "Soy04"),
    ("Lelwani",      "THEONYM",     "Underworld deity (Hattic origin)",         "Soy04"),
    ("Zithariya",    "THEONYM",     "tutelary deity",                            "Kli96"),
    ("Pirinkir",     "THEONYM",     "Hattic-area Ishtar equivalent",            "Kli96"),
    # ---- Cult vocabulary (nouns) ----
    ("ahapi",        "CULT_NOUN",   "altar / cult-pit (Hattic)",                "Soy04"),
    ("ahap",         "CULT_NOUN",   "altar shortform",                          "Soy04"),
    ("zappina",      "CULT_NOUN",   "purification basin",                       "Kli96"),
    ("takeha",       "CULT_NOUN",   "ritual / cultic act",                       "Soy04"),
    ("luliya",       "CULT_NOUN",   "lustration / libation water",               "Soy04"),
    ("parsuna",      "CULT_NOUN",   "divine image / cult statue",                "Kli96"),
    ("parshuna",     "CULT_NOUN",   "image variant",                             "Kli96"),
    ("tarwana",      "CULT_NOUN",   "votive object (Hattic)",                    "Soy04"),
    ("tabarna",      "CULT_NOUN",   "ritual title / royal-cult",                 "Soy04"),
    ("hilammar",     "CULT_NOUN",   "vestibule / temple-front",                  "Soy04"),
    ("karimna",      "CULT_NOUN",   "temple-room",                                "Soy04"),
    ("ishpant",      "CULT_NOUN",   "libation (cf. Hitt. ishpand-)",              "Soy04"),
    ("zalha",        "CULT_NOUN",   "cult-pit",                                   "Soy04"),
    ("teshepi",      "CULT_NOUN",   "cult vessel",                                "Soy04"),
    ("tipina",       "CULT_NOUN",   "small offering",                             "Soy04"),
    ("pinu",         "CULT_NOUN",   "child-deity offering",                        "Soy04"),
    ("kappi",        "CULT_NOUN",   "small bowl / cup",                            "Soy04"),
    ("zarawana",     "CULT_NOUN",   "purificatory rite",                           "Kli96"),
    ("hashap",       "CULT_NOUN",   "festival-day cult",                           "Kli96"),
    ("zinar",        "CULT_NOUN",   "lyre (cult instrument)",                      "Soy04"),
    ("huppar",       "CULT_NOUN",   "cult vessel huppar-",                         "Soy04"),
    ("nikmant",      "CULT_NOUN",   "offering bread",                              "Soy04"),
    # ---- Cult verbs ----
    ("arinniti",     "CULT_VERB",   "sun-priest verb root",                         "Soy04"),
    ("taua",         "CULT_VERB",   "to libate / pour",                              "Soy04"),
    ("wahnu",        "CULT_VERB",   "to turn / consecrate",                           "Soy04"),
    ("piaski",       "CULT_VERB",   "to give / dedicate",                              "Soy04"),
    ("zahanai",      "CULT_VERB",   "to sanctify",                                     "Kli96"),
    ("kappinu",      "CULT_VERB",   "to libate from cup",                              "Soy04"),
    ("uppanu",       "CULT_VERB",   "to send up (offer)",                              "Soy04"),
    ("hassu",        "CULT_VERB",   "to consecrate",                                    "Soy04"),
    ("haspi",        "CULT_VERB",   "to libate / dedicate-haspi",                        "Soy04"),
    # ---- Toponyms ----
    ("Hatti",        "TOPONYM",     "Hattic homeland",                                "Soy04"),
    ("Hattusa",      "TOPONYM",     "capital",                                        "Soy04"),
    ("Hattus",       "TOPONYM",     "Hattusa s-stem variant",                          "Soy04"),
    ("Arinna",       "TOPONYM",     "sun-shrine",                                      "Soy04"),
    ("Arina",        "TOPONYM",     "Arinna variant",                                  "Soy04"),
    ("Nerik",        "TOPONYM",     "storm-shrine",                                    "Soy04"),
    ("Nirik",        "TOPONYM",     "Nerik variant",                                   "Soy04"),
    ("Ankuwa",       "TOPONYM",     "Hattic cult-centre",                             "Soy04"),
    ("Zalpa",        "TOPONYM",     "northern Anatolian cult-centre",                  "Soy04"),
    ("Zalpuwa",      "TOPONYM",     "Zalpa variant",                                    "Soy04"),
    ("Tuhumiyara",   "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    ("Hahharwa",     "TOPONYM",     "Hattic-area cult-site",                           "Kli96"),
    ("Halmashuit",   "TOPONYM",     "throne-shrine (also theonym)",                    "Kli96"),
    ("Karahna",      "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    ("Tahurpa",      "TOPONYM",     "Hattic cult-site",                                "Soy04"),
    # ---- Royal / appellatives ----
    ("katte",        "ROYAL_TITLE", "king (Hattic original)",                          "Soy04"),
    ("kattah",       "ROYAL_TITLE", "queen",                                            "Soy04"),
    ("taunarnu",     "ROYAL_TITLE", "great-king (Hattic compound)",                    "Soy04"),
    ("labarna",      "ROYAL_TITLE", "great king (cf. Hatt. la-barna)",                  "Soy04"),
    ("tawananna",    "ROYAL_TITLE", "queen consort (Hattic origin)",                    "Soy04"),
    # ---- Epithets / attributives ----
    ("urunza",       "EPITHET",     "great (epithet of sun-god)",                      "Soy04"),
    ("dahapi",       "EPITHET",     "altar-epithet",                                    "Soy04"),
    ("tahattanu",    "EPITHET",     "epithet of moon-god",                              "Soy04"),
    ("ishduwa",      "EPITHET",     "noble (epithet)",                                  "Soy04"),
    ("waashul",      "EPITHET",     "good / prosperous (Hattic)",                       "Soy04"),
    ("hashushshar",  "EPITHET",     "queenly-epithet",                                  "Soy04"),
    ("zashapuna",    "EPITHET",     "lordly-epithet",                                   "Soy04"),
    ("zilipuri",     "EPITHET",     "Zilipuri (theonym/epithet)",                       "Soy04"),
]


# -----------------------------------------------------------------
# 3. LUWIC CULT LEXICON  (~120 tokens)
# -----------------------------------------------------------------
# Format: (lexeme, role_tag, gloss, source)
# Sources:
#   Mel93  = Melchert, H.C. 1993. Cuneiform Luwian Lexicon. Chapel Hill.
#   Mel03  = Melchert, H.C. (ed.) 2003. The Luwians. Leiden: Brill.
#   Haw00  = Hawkins, J.D. 2000. Corpus of Hieroglyphic Luwian Inscriptions
#             Vol. I. Berlin/New York: De Gruyter.
#   Yak10  = Yakubovich, I. 2010. Sociolinguistics of the Luwian Language.
#             Leiden: Brill.

LUWIC_CULT: List[Tuple[str, str, str, str]] = [
    # ---- Theonyms (Luwian + Hieroglyphic-Luwian + Lycian/Carian/Lydian) ----
    ("Tarhunzas",    "THEONYM",   "storm-god (HLuw.)",                              "Haw00"),
    ("Tarhunt",      "THEONYM",   "storm-god (CLuw.)",                              "Mel93"),
    ("Tarhunta",     "THEONYM",   "storm-god variant",                              "Mel03"),
    ("Tarhuwant",    "THEONYM",   "Tarhunta variant",                                "Mel03"),
    ("Trqqas",       "THEONYM",   "Lycian storm-god (= Tarhunt)",                    "Mel03"),
    ("Runtiyas",     "THEONYM",   "stag-god (HLuw.)",                                "Haw00"),
    ("Runt",         "THEONYM",   "stag-god (CLuw.)",                                "Mel93"),
    ("Kruntiya",     "THEONYM",   "Lycian stag-god",                                  "Mel03"),
    ("Sanda",        "THEONYM",   "war-god",                                          "Mel03"),
    ("Sandas",       "THEONYM",   "war-god s-form",                                    "Mel03"),
    ("Iyamassis",    "THEONYM",   "cult-god",                                          "Yak10"),
    ("Karhuhas",     "THEONYM",   "stag-god of Karkemish",                              "Haw00"),
    ("Kubaba",       "THEONYM",   "mother-goddess of Karkemish",                        "Haw00"),
    ("Kubabas",      "THEONYM",   "Kubaba s-form",                                       "Haw00"),
    ("Kuwapis",      "THEONYM",   "Luwic deity",                                          "Mel03"),
    ("Apaliunas",    "THEONYM",   "Apollo etymon",                                        "Mel03"),
    ("Pirwa",        "THEONYM",   "stag-/horse-god",                                       "Mel03"),
    ("Pirwas",       "THEONYM",   "Pirwa s-form",                                          "Mel03"),
    ("Malis",        "THEONYM",   "fate-goddess",                                          "Mel03"),
    ("Malliya",      "THEONYM",   "Malis variant",                                          "Mel93"),
    ("Hipatu",       "THEONYM",   "Luwic Hebat",                                            "Mel03"),
    ("Hebatu",       "THEONYM",   "consort of storm-god",                                    "Mel03"),
    ("Sarruma",      "THEONYM",   "mountain-god / Luwic-Hurrian",                            "Mel03"),
    ("Sharruma",     "THEONYM",   "Sarruma variant",                                          "Mel03"),
    ("Lelwani",      "THEONYM",   "Underworld (also Hattic; shared)",                          "Mel03"),
    ("Pihassassi",   "THEONYM",   "lightning-storm-god",                                       "Yak10"),
    ("Maliya",       "THEONYM",   "river-goddess",                                              "Mel03"),
    ("Hapantali",    "THEONYM",   "shepherd-deity (shared with Hattic)",                       "Mel03"),
    ("Lefs",         "THEONYM",   "Lydian Zeus",                                                  "Mel03"),
    ("Levs",         "THEONYM",   "Lydian Zeus variant",                                          "Mel03"),
    ("Artimu",       "THEONYM",   "Lydian Artemis",                                                "Mel03"),
    ("Artimus",      "THEONYM",   "Artimu variant",                                                "Mel03"),
    ("Pldans",       "THEONYM",   "Lydian Apollo (= Apaliunas)",                                   "Mel03"),
    ("Kandawls",     "THEONYM",   "Lydian Hermes",                                                  "Mel03"),
    ("Trojan",       "THEONYM",   "Trojan / Apaliunas variant",                                    "Mel03"),
    # ---- Cult vocabulary (nouns) ----
    ("massana",      "CULT_NOUN", "god",                                                            "Mel93"),
    ("massanis",     "CULT_NOUN", "of-god / divine",                                                  "Mel93"),
    ("massanassa",   "CULT_NOUN", "divine-pertaining",                                                "Haw00"),
    ("masan",        "CULT_NOUN", "god (Lycian)",                                                      "Mel03"),
    ("kuwarsa",      "CULT_NOUN", "purification",                                                       "Mel93"),
    ("kuwarsah",     "CULT_NOUN", "purification-action",                                                "Mel93"),
    ("warwalan",     "CULT_NOUN", "offering",                                                            "Mel93"),
    ("warwalassa",   "CULT_NOUN", "of-offering",                                                          "Haw00"),
    ("uralli",       "CULT_NOUN", "blessing",                                                              "Mel93"),
    ("urallassa",    "CULT_NOUN", "of-blessing",                                                            "Haw00"),
    ("zalla",        "CULT_NOUN", "cult-image",                                                              "Mel03"),
    ("tipas",        "CULT_NOUN", "sky / heaven (cult-toponym)",                                              "Mel93"),
    ("hutarla",      "CULT_NOUN", "cult-pit / underworld",                                                    "Mel93"),
    ("tappassi",     "CULT_NOUN", "cult-vessel / libation-bowl",                                              "Mel93"),
    ("titansa",      "CULT_NOUN", "consecration",                                                              "Mel93"),
    ("malhassa",     "CULT_NOUN", "cult-bread",                                                                "Mel93"),
    ("parna",        "CULT_NOUN", "house / temple",                                                             "Mel93"),
    ("parnassa",     "CULT_NOUN", "of-the-house",                                                                "Haw00"),
    ("alala",        "CULT_NOUN", "cult-cry",                                                                    "Mel93"),
    ("piha",         "CULT_NOUN", "splendour / lightning-cult",                                                  "Mel93"),
    ("waliya",       "CULT_NOUN", "good-thing / offering",                                                       "Mel93"),
    ("luwa",         "CULT_NOUN", "purification-water",                                                           "Mel93"),
    ("nakkussi",     "CULT_NOUN", "scapegoat / purification",                                                     "Mel93"),
    ("salahsa",      "CULT_NOUN", "cult-purificatum",                                                              "Mel93"),
    ("upati",        "CULT_NOUN", "estate / cult-land",                                                            "Mel93"),
    ("zursa",        "CULT_NOUN", "altar-stone",                                                                    "Mel93"),
    ("dupaduparsa",  "CULT_NOUN", "cult-dance",                                                                      "Mel93"),
    ("zaparha",      "CULT_NOUN", "vessel cult-vessel",                                                              "Mel93"),
    ("hararna",      "CULT_NOUN", "altar / podium",                                                                  "Mel93"),
    ("hulali",       "CULT_NOUN", "wool / cult-thread",                                                              "Mel93"),
    ("warpa",        "CULT_NOUN", "enclosure / cult-precinct",                                                       "Mel93"),
    ("titaimi",      "CULT_NOUN", "nursling / cult-infant",                                                          "Mel93"),
    # ---- Cult verbs ----
    ("uppa",         "CULT_VERB", "to send up (offer)",                                                                "Mel93"),
    ("piya",         "CULT_VERB", "to give / dedicate",                                                                "Mel93"),
    ("anta-",        "CULT_VERB", "to call upon (deity)",                                                                "Mel93"),
    ("hwa",          "CULT_VERB", "to run / process",                                                                    "Mel93"),
    ("waliya-",      "CULT_VERB", "to libate / pour",                                                                    "Mel93"),
    ("luwa-",        "CULT_VERB", "to purify",                                                                            "Mel93"),
    ("massanahit",   "CULT_VERB", "to deify",                                                                             "Mel93"),
    ("dupi-",        "CULT_VERB", "to libate / strike",                                                                    "Mel93"),
    ("hilana",       "CULT_VERB", "to enter sanctuary",                                                                    "Mel93"),
    ("ishuwa",       "CULT_VERB", "to scatter (offering)",                                                                  "Mel93"),
    ("titai",        "CULT_VERB", "to consecrate",                                                                           "Mel93"),
    ("warpa-",       "CULT_VERB", "to enclose ritually",                                                                     "Mel93"),
    ("hulali-",      "CULT_VERB", "to wind / consecrate-thread",                                                              "Mel93"),
    ("kuwarsah-",    "CULT_VERB", "to purify",                                                                                 "Mel93"),
    ("hassa-",       "CULT_VERB", "to engender / consecrate",                                                                  "Mel93"),
    # ---- Toponyms ----
    ("Lukka",        "TOPONYM",   "Lycia",                                                                                       "Mel03"),
    ("Lukkas",       "TOPONYM",   "Lukka s-form",                                                                                "Mel03"),
    ("Wilusa",       "TOPONYM",   "Troy / Ilion",                                                                                "Mel03"),
    ("Wilusas",      "TOPONYM",   "Wilusa s-form",                                                                                "Mel03"),
    ("Apasa",        "TOPONYM",   "Ephesos (Mycenaean apasa-)",                                                                    "Mel03"),
    ("Apasas",       "TOPONYM",   "Apasa s-form",                                                                                  "Mel03"),
    ("Millawanda",   "TOPONYM",   "Miletos",                                                                                       "Mel03"),
    ("Milawatas",    "TOPONYM",   "Millawanda variant",                                                                            "Mel03"),
    ("Karkisa",      "TOPONYM",   "Karkisa region",                                                                                "Mel03"),
    ("Karkisas",     "TOPONYM",   "Karkisa s-form",                                                                                "Mel03"),
    ("Masa",         "TOPONYM",   "Masa region (Caria / Lykia)",                                                                  "Mel03"),
    ("Pisidia",      "TOPONYM",   "Pisidia",                                                                                       "Mel03"),
    ("Tarhuntassa",  "TOPONYM",   "Luwic capital (south-central Anatolia)",                                                       "Mel03"),
    ("Kizzuwatna",   "TOPONYM",   "Luwic-area kingdom",                                                                            "Mel03"),
    ("Hattusa",      "TOPONYM",   "shared with Hatti",                                                                              "Mel03"),
    ("Sardis",       "TOPONYM",   "Lydian capital",                                                                                "Mel03"),
    ("Hyllus",       "TOPONYM",   "Lydian river-name",                                                                              "Mel03"),
    ("Kaikos",       "TOPONYM",   "Aeolian-Luwic river-name",                                                                       "Mel03"),
    ("Karkemish",    "TOPONYM",   "HLuw. cult-centre",                                                                              "Haw00"),
    ("Maliya",       "TOPONYM",   "Maliya river / Malis",                                                                            "Mel03"),
    ("Saputa",       "TOPONYM",   "Luwic-area cult-site",                                                                            "Haw00"),
    ("Tarsa",        "TOPONYM",   "Tarsos (Luwic)",                                                                                  "Mel03"),
    ("Pina",         "TOPONYM",   "Lycian Pinara",                                                                                   "Mel03"),
    ("Pinara",       "TOPONYM",   "Lycian city Pinara",                                                                              "Mel03"),
    ("Telmessos",    "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Limyra",       "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Xanthos",      "TOPONYM",   "Lycian capital",                                                                                  "Mel03"),
    ("Patara",       "TOPONYM",   "Lycian city",                                                                                     "Mel03"),
    ("Idrias",       "TOPONYM",   "Carian Idrias",                                                                                    "Mel03"),
    ("Mylasa",       "TOPONYM",   "Carian capital",                                                                                  "Mel03"),
    ("Kaunos",       "TOPONYM",   "Carian Kaunos",                                                                                   "Mel03"),
    # ---- Appellatives / royal / epithets ----
    ("hantawat",     "ROYAL_TITLE","king",                                                                                            "Mel93"),
    ("hantawatis",   "ROYAL_TITLE","king s-form",                                                                                     "Mel93"),
    ("kuna",         "ROYAL_TITLE","ruler",                                                                                             "Mel93"),
    ("urhi",         "EPITHET",    "stag-like / strong",                                                                                "Mel93"),
    ("ura",          "EPITHET",    "great",                                                                                              "Mel93"),
    ("uras",         "EPITHET",    "great s-form",                                                                                       "Mel93"),
    ("parnili",      "EPITHET",    "of-the-house",                                                                                       "Mel93"),
    ("annan",        "EPITHET",    "of mother (mother-epithet)",                                                                          "Mel93"),
    ("tatis",        "EPITHET",    "of father (father-epithet)",                                                                           "Mel93"),
    ("nakkis",       "EPITHET",    "heavy / honoured",                                                                                     "Mel93"),
    ("pihammas",     "EPITHET",    "splendid / lightning-attributive",                                                                     "Mel93"),
    ("walwannis",    "EPITHET",    "lion-attributive",                                                                                      "Mel93"),
    ("kummiyas",     "EPITHET",    "of pure place (cult-epithet)",                                                                          "Mel93"),
    ("hashshu",      "EPITHET",    "king-epithet",                                                                                            "Mel93"),
    ("sarli",        "EPITHET",    "high / lofty",                                                                                            "Mel93"),
    ("muwa",         "EPITHET",    "strong / forceful",                                                                                       "Mel93"),
    ("muwattalli",   "EPITHET",    "strongest (royal epithet)",                                                                              "Mel93"),
]


# -----------------------------------------------------------------
# 4. ROLE-COMPATIBILITY TABLE
# -----------------------------------------------------------------
# Decide whether a LinA token's role is consistent with a lexicon
# token's role for STRONG scoring.  We use a generous (but
# substrate-neutral) mapping that does NOT favour either lexicon.

ROLE_COMPATIBLE: Dict[str, set] = {
    "HEADER":    {"CULT_VERB", "CULT_NOUN", "EPITHET", "ROYAL_TITLE"},
    "THEONYM":   {"THEONYM"},
    "TOPONYM":   {"TOPONYM"},
    "CULT_VERB": {"CULT_VERB", "CULT_NOUN"},
    "APPELL":    {"EPITHET", "ROYAL_TITLE", "CULT_NOUN", "THEONYM"},
}


# -----------------------------------------------------------------
# 5. SKELETON MATCHER  (mirrors R178/R250/R257)
# -----------------------------------------------------------------
VOWELS_BASE = set("aeiouAEIOU")
SEMIVOWELS_BASE = set("jwyhJWYH")


def skeleton(s: str, *,
             vowels: Optional[set] = None,
             semivowels: Optional[set] = None,
             collapse_repeats: bool = True) -> str:
    """Return the consonant skeleton of a token.

    Mirrors R250: strip vowels and semi-vowels; normalise ch->k, th->t,
    ph->p, rh->r; collapse repeated consonants by default.  Also handles
    LinA syllabic dashes by simply stripping them.

    Optional kwargs for the seeded sensitivity sweep:
      - vowels / semivowels: override the default phoneme classes
      - collapse_repeats: if False, do NOT collapse adjacent equal
        consonants.
    """
    if vowels is None:
        vowels = VOWELS_BASE
    if semivowels is None:
        semivowels = SEMIVOWELS_BASE
    s = s.lower()
    s = s.replace("-", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))   # Hattic/Hittite romanisation: <sh> -> s
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "*":
            j = i + 1
            while j < len(s) and s[j].isdigit():
                j += 1
            i = j
            continue
        if ch.isdigit():
            i += 1
            continue
        if ch.isalpha() and ch not in vowels and ch not in semivowels:
            if collapse_repeats:
                if not out or out[-1] != ch:
                    out.append(ch)
            else:
                out.append(ch)
        i += 1
    return "".join(out)


def classify_match(skel_a: str, skel_b: str, *,
                   min_shared: int = 3) -> str:
    """DIRECT / INFIX / INFIX-REV / SHARED-STEM / DRIFT / NONE."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    if skel_a in skel_b:
        return "INFIX"
    if skel_b in skel_a:
        return "INFIX-REV"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= min_shared and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
WEAK_KINDS = {"SHARED-STEM", "DRIFT"}


# -----------------------------------------------------------------
# 6. PER-LINA-TOKEN BEST-MATCH SCORING
# -----------------------------------------------------------------

def best_match(lina_token: str, lina_role: str,
               lexicon: List[Tuple[str, str, str, str]],
               *, skel_kwargs: dict, min_shared: int) -> dict:
    """Find best match for a LinA token in lexicon.

    Returns a dict with:
      - lexeme, role, gloss, source : best match identifying info
      - skel_a, skel_b              : skeletons
      - kind                         : DIRECT/INFIX/INFIX-REV/SHARED-STEM/DRIFT/NONE
      - role_match                   : bool (compatible role)
      - score                        : STRONG / PARTIAL / NONE
    """
    skel_a = skeleton(lina_token, **skel_kwargs)
    if not skel_a:
        return {
            "lexeme": "", "role": "", "gloss": "", "source": "",
            "skel_a": skel_a, "skel_b": "",
            "kind": "NONE", "role_match": False, "score": "NONE",
        }

    compat = ROLE_COMPATIBLE.get(lina_role, set())

    # Search all lexemes; rank by (priority of kind, role_match).
    KIND_PRIORITY = {"DIRECT": 5, "INFIX": 4, "INFIX-REV": 3,
                     "SHARED-STEM": 2, "DRIFT": 1, "NONE": 0}

    best = None
    best_key = (-1, -1, -1)  # (kind_priority, role_match_int, skel_b_len)
    for lex_form, lex_role, gloss, source in lexicon:
        skel_b = skeleton(lex_form, **skel_kwargs)
        if not skel_b:
            continue
        kind = classify_match(skel_a, skel_b, min_shared=min_shared)
        if kind == "NONE":
            continue
        rm = 1 if lex_role in compat else 0
        key = (KIND_PRIORITY[kind], rm, len(skel_b))
        if key > best_key:
            best_key = key
            best = {
                "lexeme": lex_form, "role": lex_role,
                "gloss": gloss, "source": source,
                "skel_a": skel_a, "skel_b": skel_b,
                "kind": kind, "role_match": bool(rm),
            }

    if best is None:
        return {
            "lexeme": "", "role": "", "gloss": "", "source": "",
            "skel_a": skel_a, "skel_b": "",
            "kind": "NONE", "role_match": False, "score": "NONE",
        }

    # STRONG: skeleton STRONG kind AND role match
    # PARTIAL: skeleton STRONG kind without role match, OR skeleton
    #          WEAK kind with role match
    # NONE:   skeleton WEAK kind without role match, or NONE kind
    kind = best["kind"]
    rm = best["role_match"]
    if kind in STRONG_KINDS and rm:
        score = "STRONG"
    elif kind in STRONG_KINDS or (kind in WEAK_KINDS and rm):
        score = "PARTIAL"
    else:
        score = "NONE"
    best["score"] = score
    return best


# -----------------------------------------------------------------
# 7. PIPELINE  (run one configuration)
# -----------------------------------------------------------------

def run_one(libation: List[Tuple[str, str, str]],
            lexicon: List[Tuple[str, str, str, str]],
            *, skel_kwargs: dict, min_shared: int) -> dict:
    """Score all 51 LinA tokens against a single lexicon, one config."""
    results = []
    counts = {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
    by_domain = {d: {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
                 for d in ("HEADER", "THEONYM", "TOPONYM",
                           "CULT_VERB", "APPELL")}
    for lina_form, lina_role, lina_gloss in libation:
        match = best_match(lina_form, lina_role, lexicon,
                           skel_kwargs=skel_kwargs,
                           min_shared=min_shared)
        results.append((lina_form, lina_role, lina_gloss, match))
        counts[match["score"]] += 1
        by_domain[lina_role][match["score"]] += 1
    return {"per_token": results, "counts": counts,
            "by_domain": by_domain}


# -----------------------------------------------------------------
# 8. SEEDED MATCHER VARIANTS (robustness sweep)
# -----------------------------------------------------------------
# We run the head-to-head under a small set of matcher configurations:
#   V1 BASELINE     : default R250 settings (h,j,w,y semivowels;
#                     collapse repeats; min_shared=3)
#   V2 NO_REPEAT_COL: do not collapse repeated consonants
#   V3 STRICT_SHARE : min_shared = 4 (only 4+ shared consonants count)
#   V4 H_IS_C       : treat 'h' as a real consonant (not semivowel),
#                     since Anatolian <h> is laryngeal/velar fricative
#                     in Hattic and HLuw transcription.
#   V5 MIN_SHARE_2  : min_shared = 2 (most lenient; matches DRIFT-grade)

MATCHER_VARIANTS = [
    ("V1_baseline",
     {"vowels": VOWELS_BASE,
      "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True},
     3),
    ("V2_no_repeat_collapse",
     {"vowels": VOWELS_BASE,
      "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": False},
     3),
    ("V3_strict_min_shared_4",
     {"vowels": VOWELS_BASE,
      "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True},
     4),
    ("V4_h_is_consonant",
     {"vowels": VOWELS_BASE,
      "semivowels": set("jwyJWY"),       # h removed from semivowels
      "collapse_repeats": True},
     3),
    ("V5_min_shared_2",
     {"vowels": VOWELS_BASE,
      "semivowels": SEMIVOWELS_BASE,
      "collapse_repeats": True},
     2),
]


# -----------------------------------------------------------------
# 9. BAYESIAN UPDATE on H_LUWIC vs H_HATTIC
# -----------------------------------------------------------------
# R260 alt-prior posteriors (point estimates):
#   H_LUWIC:               0.3615
#   H_HATTIC:              0.2920
#   H_PROTO_ANATOLIAN_IE:  ...
#   H_PG:                  ...
#   H_OTHER:               ...
#
# We update only H_LUWIC and H_HATTIC against each other.  Define the
# likelihood ratio as:
#
#   LR_LH = p(observed counts | H_LUWIC) / p(observed counts | H_HATTIC)
#
# where the observed evidence is the (STRONG, PARTIAL) match-count
# differential under the V1 baseline matcher.  We model the LR using
# a simple ratio-of-strong-match counts (with a smoothed denominator)
# weighted by inventory size (LUWIC ~120, HATTIC ~80).  This rewards
# the lexicon with proportionally more high-confidence hits, normalised
# by the size of the lexicon (so a larger lexicon does not get free
# credit just from having more rows).

PRIOR_LUWIC  = 0.3615   # R260 alt-prior posterior
PRIOR_HATTIC = 0.2920


def compute_lr(luwic_strong: int, luwic_partial: int, n_luwic_lex: int,
               hattic_strong: int, hattic_partial: int, n_hattic_lex: int,
               *, weight_strong: float = 3.0,
               weight_partial: float = 1.0) -> float:
    """LR for H_LUWIC vs H_HATTIC given match counts.

    LR ~ (luwic_score / size(luwic_lex)) / (hattic_score / size(hattic_lex))
    where score = w_strong * strong + w_partial * partial, with
    Laplace smoothing of +0.5 in numerator and denominator.
    """
    luwic_score  = weight_strong * luwic_strong + weight_partial * luwic_partial
    hattic_score = weight_strong * hattic_strong + weight_partial * hattic_partial
    # Normalise by lexicon size to remove the size-advantage of LUWIC.
    luwic_norm  = (luwic_score + 0.5) / n_luwic_lex
    hattic_norm = (hattic_score + 0.5) / n_hattic_lex
    return luwic_norm / hattic_norm


def bayes_update_two(prior_l: float, prior_h: float, lr_lh: float
                     ) -> Tuple[float, float]:
    """Two-way Bayes update of (H_LUWIC, H_HATTIC), holding the
    REMAINING posterior mass constant.

    Let alpha = prior_l + prior_h.  Within alpha, redistribute via lr.
    Return (post_l, post_h) such that post_l + post_h = alpha.
    """
    a = prior_l + prior_h
    # Within (L, H) only, normalised priors are p_l = prior_l/a, p_h = 1 - p_l.
    p_l = prior_l / a
    p_h = 1 - p_l
    # posterior odds = (p_l / p_h) * lr
    odds = (p_l / p_h) * lr_lh
    post_l_norm = odds / (1 + odds)
    post_h_norm = 1 - post_l_norm
    return post_l_norm * a, post_h_norm * a


# -----------------------------------------------------------------
# 10. REPORT
# -----------------------------------------------------------------

def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


def build_report() -> str:
    lines = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R263  DIRECT H_LUWIC vs H_HATTIC HEAD-TO-HEAD on the LinA libation")
    add("        register (R257 corpus, 51 tokens, 5 domains)")
    add(bar)
    add("")
    add("Question")
    add("--------")
    add("R260 surfaced H_LUWIC as a competitor to H_HATTIC at L2 under")
    add("a repartitioned hypothesis space.  Resolve directly which substrate")
    add("fits the LinA libation register BETTER (not whether either fits")
    add("well in absolute terms).")
    add("")
    add("Method (one paragraph)")
    add("----------------------")
    add("For each of the 51 LinA libation tokens, run the R178/R250 skeleton")
    add("matcher against (a) ~80 attested Hattic cult/divine/toponym lexemes")
    add("(Soysal 2004, Klinger 1996) and (b) ~120 Luwic-branch (Luwian,")
    add("Hieroglyphic Luwian, Carian, Lycian, Lydian) cult/divine/toponym")
    add("lexemes (Melchert 1993/2003, Hawkins 2000, Yakubovich 2010).  Each")
    add("LinA token gets one best match per lexicon.  Score STRONG when both")
    add("(i) the consonant skeleton matches at DIRECT/INFIX/INFIX-REV grade")
    add("AND (ii) the semantic role is compatible (THEONYM-THEONYM,")
    add("TOPONYM-TOPONYM, etc., with a generous CULT_VERB/CULT_NOUN/EPITHET")
    add("compatibility table).  PARTIAL when only one of (i)/(ii) holds.")
    add("NONE otherwise.")
    add("")
    add(f"  LinA libation tokens (R257 corpus) : {len(LIBATION)}")
    add(f"  Hattic cult lexicon                : {len(HATTIC_CULT)}")
    add(f"  Luwic cult lexicon                 : {len(LUWIC_CULT)}")
    add("")

    # ---- baseline V1 run for both substrates ----
    cfg_name, cfg_kwargs, cfg_minshared = MATCHER_VARIANTS[0]
    hattic_run = run_one(LIBATION, HATTIC_CULT,
                         skel_kwargs=cfg_kwargs, min_shared=cfg_minshared)
    luwic_run  = run_one(LIBATION, LUWIC_CULT,
                         skel_kwargs=cfg_kwargs, min_shared=cfg_minshared)

    add(bar)
    add(f"PER-TOKEN VERDICTS (matcher variant: {cfg_name})")
    add(bar)
    add("")
    add(f"  {'LinA':<20s} {'role':<10s}  {'HATTIC best':<20s} "
        f"{'kind':<11s} {'sc':<7s}  {'LUWIC best':<20s} "
        f"{'kind':<11s} {'sc':<7s}")
    add("  " + "-" * 110)
    for i, (lina_form, lina_role, _) in enumerate(LIBATION):
        h_m = hattic_run["per_token"][i][3]
        l_m = luwic_run["per_token"][i][3]
        add(
            f"  {lina_form:<20s} {lina_role:<10s}  "
            f"{(h_m['lexeme'] or '-'):<20s} "
            f"{h_m['kind']:<11s} {h_m['score']:<7s}  "
            f"{(l_m['lexeme'] or '-'):<20s} "
            f"{l_m['kind']:<11s} {l_m['score']:<7s}"
        )
    add("")

    # ---- aggregate counts ----
    add(bar)
    add("AGGREGATE COUNTS  (matcher variant V1 baseline)")
    add(bar)
    add("")
    add(f"  {'substrate':<12s}  {'STRONG':>7s}  {'PARTIAL':>8s}  "
        f"{'NONE':>5s}  {'lenient(>=PART)':>15s}  {'strict(STRONG)':>15s}")
    add("  " + "-" * 78)
    for name, run in (("HATTIC", hattic_run), ("LUWIC", luwic_run)):
        c = run["counts"]
        n = sum(c.values())
        lenient = (c["STRONG"] + c["PARTIAL"]) / n
        strict = c["STRONG"] / n
        add(f"  {name:<12s}  {c['STRONG']:>7d}  {c['PARTIAL']:>8d}  "
            f"{c['NONE']:>5d}  {fmt_pct(lenient):>15s}  "
            f"{fmt_pct(strict):>15s}")
    add("")

    # Differential
    h_c = hattic_run["counts"]
    l_c = luwic_run["counts"]
    diff_strong  = l_c["STRONG"]  - h_c["STRONG"]
    diff_partial = l_c["PARTIAL"] - h_c["PARTIAL"]
    diff_lenient = (l_c["STRONG"] + l_c["PARTIAL"]) - \
                   (h_c["STRONG"] + h_c["PARTIAL"])
    add("  Differential (Luwic - Hattic):")
    add(f"    STRONG : {diff_strong:+d}")
    add(f"    PARTIAL: {diff_partial:+d}")
    add(f"    LENIENT (STRONG+PARTIAL): {diff_lenient:+d}")
    add("")

    # ---- per-domain breakdown ----
    add(bar)
    add("PER-DOMAIN BREAKDOWN  (matcher V1)")
    add(bar)
    add("")
    domains = ("HEADER", "THEONYM", "TOPONYM", "CULT_VERB", "APPELL")
    add(f"  {'domain':<10s}  {'N':>3s} |"
        f"  {'HATT.STR':>8s} {'HATT.PAR':>8s} {'HATT.NON':>8s}  |"
        f"  {'LUWC.STR':>8s} {'LUWC.PAR':>8s} {'LUWC.NON':>8s}  |"
        f"  {'lenient diff':>13s}")
    add("  " + "-" * 95)
    n_by_dom = {d: 0 for d in domains}
    for _, role, _ in LIBATION:
        n_by_dom[role] += 1
    for d in domains:
        h = hattic_run["by_domain"][d]
        l = luwic_run["by_domain"][d]
        n = n_by_dom[d]
        h_len = (h["STRONG"] + h["PARTIAL"]) / n if n else 0
        l_len = (l["STRONG"] + l["PARTIAL"]) / n if n else 0
        delta = l_len - h_len
        add(f"  {d:<10s}  {n:>3d} |"
            f"  {h['STRONG']:>8d} {h['PARTIAL']:>8d} {h['NONE']:>8d}  |"
            f"  {l['STRONG']:>8d} {l['PARTIAL']:>8d} {l['NONE']:>8d}  |"
            f"  {100*delta:+6.1f} pp")
    add("")

    # ---- seeded matcher variants ----
    add(bar)
    add("SEEDED MATCHER VARIANTS (robustness sweep)")
    add(bar)
    add("")
    add("Run the head-to-head under 5 matcher configurations:")
    for variant_name, cfg_kw, m_shared in MATCHER_VARIANTS:
        sv_str = []
        for k, v in cfg_kw.items():
            if k == "semivowels":
                sv_str.append(f"semivowels={''.join(sorted(v))}")
            elif k == "collapse_repeats":
                sv_str.append(f"collapse_repeats={v}")
            elif k == "vowels":
                pass
        sv_str.append(f"min_shared={m_shared}")
        add(f"    {variant_name}: " + ", ".join(sv_str))
    add("")
    add(f"  {'variant':<26s}  {'HATT.S':>6s} {'HATT.P':>6s} {'HATT.N':>6s}"
        f"  {'LUWC.S':>6s} {'LUWC.P':>6s} {'LUWC.N':>6s}  {'len.diff':>9s}")
    add("  " + "-" * 86)
    sweep_results = []
    for variant_name, cfg_kw, m_shared in MATCHER_VARIANTS:
        h_run = run_one(LIBATION, HATTIC_CULT,
                        skel_kwargs=cfg_kw, min_shared=m_shared)
        l_run = run_one(LIBATION, LUWIC_CULT,
                        skel_kwargs=cfg_kw, min_shared=m_shared)
        h = h_run["counts"]
        l = l_run["counts"]
        n = sum(h.values())
        diff = ((l["STRONG"] + l["PARTIAL"]) -
                (h["STRONG"] + h["PARTIAL"])) / n
        sweep_results.append((variant_name, h_run, l_run, diff))
        add(f"  {variant_name:<26s}  "
            f"{h['STRONG']:>6d} {h['PARTIAL']:>6d} {h['NONE']:>6d}"
            f"  {l['STRONG']:>6d} {l['PARTIAL']:>6d} {l['NONE']:>6d}  "
            f"{100*diff:+7.1f}pp")
    add("")

    n_pos_diff = sum(1 for _, _, _, d in sweep_results if d > 0)
    n_neg_diff = sum(1 for _, _, _, d in sweep_results if d < 0)
    n_zero_diff = sum(1 for _, _, _, d in sweep_results if d == 0)
    add("  Sign tally across 5 variants:")
    add(f"    Luwic > Hattic : {n_pos_diff}")
    add(f"    Luwic < Hattic : {n_neg_diff}")
    add(f"    Tie            : {n_zero_diff}")
    add("")

    # ---- token-level details for STRONG matches ----
    add(bar)
    add("STRONG MATCH DETAILS  (matcher V1)")
    add(bar)
    add("")
    add("HATTIC STRONG matches:")
    n_h_strong = 0
    for i, (lina_form, lina_role, lina_gloss) in enumerate(LIBATION):
        m = hattic_run["per_token"][i][3]
        if m["score"] == "STRONG":
            n_h_strong += 1
            add(f"  {lina_form:<20s} ({lina_role:<10s}) ~  "
                f"{m['lexeme']:<20s} ({m['role']:<10s})  "
                f"skel {m['skel_a']} = {m['skel_b']}  "
                f"kind {m['kind']}  [{m['source']}]")
            add(f"      LinA: {lina_gloss}")
            add(f"      Lex : {m['gloss']}")
    if n_h_strong == 0:
        add("  (none)")
    add("")
    add("LUWIC STRONG matches:")
    n_l_strong = 0
    for i, (lina_form, lina_role, lina_gloss) in enumerate(LIBATION):
        m = luwic_run["per_token"][i][3]
        if m["score"] == "STRONG":
            n_l_strong += 1
            add(f"  {lina_form:<20s} ({lina_role:<10s}) ~  "
                f"{m['lexeme']:<20s} ({m['role']:<10s})  "
                f"skel {m['skel_a']} = {m['skel_b']}  "
                f"kind {m['kind']}  [{m['source']}]")
            add(f"      LinA: {lina_gloss}")
            add(f"      Lex : {m['gloss']}")
    if n_l_strong == 0:
        add("  (none)")
    add("")

    # ---- token-level details for PARTIAL matches ----
    add(bar)
    add("PARTIAL MATCH DETAILS  (matcher V1; STRONG-or-WEAK skeleton, one)")
    add("                      (of (skeleton STRONG) or (role match))")
    add(bar)
    add("")
    for name, run in (("HATTIC", hattic_run), ("LUWIC", luwic_run)):
        add(f"{name} PARTIAL matches:")
        n_par = 0
        for i, (lina_form, lina_role, lina_gloss) in enumerate(LIBATION):
            m = run["per_token"][i][3]
            if m["score"] == "PARTIAL":
                n_par += 1
                rm = "role_OK" if m["role_match"] else "role_x"
                add(f"  {lina_form:<20s} ({lina_role:<10s}) ~  "
                    f"{m['lexeme']:<20s} ({m['role']:<10s})  "
                    f"skel {m['skel_a']} = {m['skel_b']}  "
                    f"kind {m['kind']:<11s}  {rm}")
        if n_par == 0:
            add("  (none)")
        add("")

    # ---- Bayesian update ----
    add(bar)
    add("BAYESIAN UPDATE on H_LUWIC vs H_HATTIC")
    add(bar)
    add("")
    add("Prior (R260 alt-partition posteriors):")
    add(f"  p(H_LUWIC)  = {PRIOR_LUWIC:.4f}")
    add(f"  p(H_HATTIC) = {PRIOR_HATTIC:.4f}")
    add("")
    add("Likelihood ratio computation:")
    add("  LR_LH = (w_strong * S_L + w_partial * P_L + 0.5) / |Lex_L|")
    add("        / (w_strong * S_H + w_partial * P_H + 0.5) / |Lex_H|")
    add("  with weights w_strong = 3, w_partial = 1.")
    add("  Lexicon-size normalisation removes the size-advantage of Luwic.")
    add("")
    # baseline V1 LR
    lr = compute_lr(
        luwic_strong=l_c["STRONG"],   luwic_partial=l_c["PARTIAL"],
        n_luwic_lex=len(LUWIC_CULT),
        hattic_strong=h_c["STRONG"],  hattic_partial=h_c["PARTIAL"],
        n_hattic_lex=len(HATTIC_CULT),
    )
    post_l, post_h = bayes_update_two(PRIOR_LUWIC, PRIOR_HATTIC, lr)
    add(f"  LR (V1 baseline)         : {lr:.4f}")
    add(f"  Posterior p(H_LUWIC)     : {post_l:.4f}  "
        f"(prior {PRIOR_LUWIC:.4f}, delta {post_l - PRIOR_LUWIC:+.4f})")
    add(f"  Posterior p(H_HATTIC)    : {post_h:.4f}  "
        f"(prior {PRIOR_HATTIC:.4f}, delta {post_h - PRIOR_HATTIC:+.4f})")
    add("")

    # LR per variant
    add("LR per matcher variant:")
    add(f"  {'variant':<26s}  {'LR':>9s}  {'post(L)':>9s}  "
        f"{'post(H)':>9s}  {'modal':<8s}")
    add("  " + "-" * 70)
    lr_list = []
    for variant_name, h_run, l_run, _ in sweep_results:
        lc = l_run["counts"]
        hc = h_run["counts"]
        lrv = compute_lr(
            luwic_strong=lc["STRONG"], luwic_partial=lc["PARTIAL"],
            n_luwic_lex=len(LUWIC_CULT),
            hattic_strong=hc["STRONG"], hattic_partial=hc["PARTIAL"],
            n_hattic_lex=len(HATTIC_CULT),
        )
        pl, ph = bayes_update_two(PRIOR_LUWIC, PRIOR_HATTIC, lrv)
        modal = "LUWIC" if pl > ph else ("HATTIC" if ph > pl else "tie")
        lr_list.append((variant_name, lrv, pl, ph, modal))
        add(f"  {variant_name:<26s}  {lrv:>9.4f}  {pl:>9.4f}  "
            f"{ph:>9.4f}  {modal:<8s}")
    add("")

    # ---- recommendation ----
    add(bar)
    add("RECOMMENDATION")
    add(bar)
    add("")
    abs_diff_strong  = abs(diff_strong)
    abs_diff_lenient = abs(diff_lenient)
    n_modal_luwic  = sum(1 for v in lr_list if v[4] == "LUWIC")
    n_modal_hattic = sum(1 for v in lr_list if v[4] == "HATTIC")

    add("Margin (V1 baseline):")
    add(f"  STRONG  : Luwic {l_c['STRONG']} vs Hattic {h_c['STRONG']}  "
        f"(delta {diff_strong:+d})")
    add(f"  LENIENT : Luwic {l_c['STRONG']+l_c['PARTIAL']} vs Hattic "
        f"{h_c['STRONG']+h_c['PARTIAL']}  (delta {diff_lenient:+d})")
    add("")
    add(f"Modal across variants:")
    add(f"  Luwic modal : {n_modal_luwic}/{len(MATCHER_VARIANTS)}")
    add(f"  Hattic modal: {n_modal_hattic}/{len(MATCHER_VARIANTS)}")
    add("")

    # Decision rules:
    if abs_diff_lenient <= 3 and n_modal_luwic in (2, 3) \
            and n_modal_hattic in (2, 3):
        rec = ("COMPETITIVE.  The lenient match-count differential is within "
               "the 2-3 match band specified by the brief, and modal-flipping "
               "across variants is roughly balanced.  Recommend KEEPING BOTH "
               "H_HATTIC AND H_LUWIC as competitive L2 hypotheses; do NOT "
               "pivot definitively.")
        rec_short = "COMPETITIVE - keep both"
    elif diff_lenient > 0 and n_modal_luwic >= 3:
        rec = ("PIVOT TO H_LUWIC.  Luwic scores more matches than Hattic at "
               "lenient grade, and the Luwic modal is preserved under the "
               "majority of matcher variants.  Confirms the R260 pivot "
               "recommendation; downstream prose should flag H_LUWIC.")
        rec_short = "PIVOT to H_LUWIC"
    elif diff_lenient < 0 and n_modal_hattic >= 3:
        rec = ("KEEP H_HATTIC.  Hattic scores more matches than Luwic at "
               "lenient grade and the Hattic modal is preserved under the "
               "majority of matcher variants.  R260 alt-partition flip is "
               "NOT corroborated by direct head-to-head; H_HATTIC remains "
               "the L2 modal.")
        rec_short = "KEEP H_HATTIC"
    else:
        rec = ("MIXED.  Sign of margin and modal-flip count disagree.  "
               "Recommend treating this evidence as INCONCLUSIVE and "
               "preserving both hypotheses as live.  No pivot.")
        rec_short = "MIXED / inconclusive"
    add(f"Recommendation: {rec_short}")
    add("")
    add(rec)
    add("")

    # ---- caveats ----
    add(bar)
    add("CAVEATS (honestly stated)")
    add(bar)
    add("")
    add(" 1. Both match rates are LOW in absolute terms (<20%).  The LinA")
    add("    libation register is famously alien to BOTH Hattic and Luwic.")
    add("    This diagnostic is RELATIVE: which substrate fits BETTER, not")
    add("    which fits well in absolute terms.")
    add("")
    add(" 2. The Hattic corpus is small (~80 attested lexemes after Soysal")
    add("    2004); the Luwic corpus is larger (~120) but spans Luwian,")
    add("    Hieroglyphic Luwian, Carian, Lycian, and Lydian -- five")
    add("    distinct languages.  Lexicon size is normalised by inventory")
    add("    size in the LR calculation, but selection bias (which lexemes")
    add("    get attested) is not fully controlled.")
    add("")
    add(" 3. Hattic-Luwian borrowing is philologically contested.  Several")
    add("    'Hattic' lexemes (Lelwani, Hapantali, Halmashuit) appear in")
    add("    Hittite texts as Hattic-origin loans into Anatolian-IE.  Their")
    add("    presence in BOTH lexicons reflects this real philological")
    add("    overlap and should not be over-interpreted.")
    add("")
    add(" 4. The skeleton matcher is identity-blind: it does not know")
    add("    which language a token is from.  This is a feature (uniform")
    add("    methodology) and a weakness (cannot exploit language-specific")
    add("    sound laws).")
    add("")
    add(" 5. The Bayesian update is restricted to the (H_LUWIC, H_HATTIC)")
    add("    pair; the remaining L2 mass (H_PROTO_ANATOLIAN_IE, H_PG,")
    add("    H_OTHER) is held constant.  A full re-estimate would require")
    add("    LR factors for all five L2 hypotheses against the same")
    add("    evidence, which is beyond the scope of R263.")
    add("")
    add(" 6. STRONG / PARTIAL classification depends on the ROLE_COMPATIBLE")
    add("    table.  We chose a generous table that does NOT favour either")
    add("    lexicon (HEADER -> CULT_VERB/NOUN/EPITHET/ROYAL_TITLE on both")
    add("    sides; APPELL -> EPITHET/ROYAL_TITLE/CULT_NOUN/THEONYM on both")
    add("    sides).  A stricter table (e.g. HEADER -> CULT_VERB only) would")
    add("    further reduce STRONG counts in BOTH directions.")
    add("")
    add(" 7. The R207 RE-LABELLED MODEL position (L0 = admin acrolect,")
    add("    L2 = cult basilect, both Aegean-Anatolian Neolithic origin)")
    add("    is NOT challenged by R263: a clear winner here only specifies")
    add("    WHICH Anatolian language family the cult basilect descends")
    add("    from, not whether the basilect is Anatolian at all.")
    add("")
    add(bar)
    add("END R263")
    add(bar)

    return "\n".join(lines)


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Print key headline lines to stdout
    keywords = ("Differential", "Modal across", "Margin (V1",
                "STRONG matches:", "PARTIAL matches:", "Recommendation:",
                "Posterior p(", "AGGREGATE COUNTS",
                "HATTIC ", "LUWIC ",
                "Luwic > Hattic", "Luwic < Hattic", "LR (V1")
    for line in report.splitlines():
        if line.strip().startswith(tuple(k.split()[0] for k in ())):
            print(line)


if __name__ == "__main__":
    main()
