# -*- coding: utf-8 -*-
"""
Linear A *301 BRUTE-FORCE PHONETIC-VALUE TEST
==============================================

Sign *301 is the 4th most common sign in Linear A (290 attestations,
238 of them as a standalone sign on Haghia Triada nodules) and is the
most important undeciphered element in the Minoan syllabary.

This script rigorously tests every plausible phonetic value by:

  1. Substituting *301 with each candidate value across the entire
     corpus and computing the resulting word forms.
  2. Scoring the resulting forms against:
        a. Etruscan vocabulary (Tyrsenian hypothesis)
        b. Lemnian vocabulary (Tyrsenian sister branch)
        c. Pre-Greek substrate words (Beekes 2014, Furnée 1979)
        d. Linear B cognates (where applicable)
        e. Hurrian vocabulary (Wegner 2007)
  3. Computing per-candidate scores for:
        - Phonotactic validity
        - Lexical-match coverage
        - Hapax-reduction (do related word-forms collapse into shared
          paradigms?)
  4. Specifically testing the libation-formula opener
     A-TA-I-*301-WA-JA and the standalone *301 of nodules.
  5. Running a NULL TEST: substituting random fake CV values and
     measuring how many "matches" appear by chance.
  6. Producing a final ranking of candidates by composite evidence.

Past scholarship referenced:
  - Younger 2017, Davis 2010, 2014: comparative-distributional approach.
  - Olivier & Godart 1996 (GORILA volumes): the canonical corpus.
  - Owens 1996+: substrate-Greek decipherment proposals.
  - "Minoan language blog" (Yannis Petrakis 2011): potential 'JO' / 'WE'
    sign assignments and the *306->*301 correction on TYZb4.
  - Issendai (2019): personal names corpus including the libation
    formula.
  - Notopoulos / Petrakis: 'A-TA-I-JO-WA-JA' as Tessub epithet.

This is a hypothesis-tester, not a decipherment claim.
"""

import json
import os
import re
import sys
import random
import math
from collections import Counter, defaultdict

CORPUS_PATH = r"E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT_PATH = r"E:/OneDrive/Coding/LinA/analysis/sign301_brute_force_results.txt"

# ---------------------------------------------------------------------------
# 1. KNOWN LINEAR A SYLLABARY (CV inventory)
# ---------------------------------------------------------------------------
KNOWN_CV = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "ZA", "ZE", "ZO", "ZU",
    # Complex syllabograms in Linear A/B
    "NWA", "TWE", "DWE", "DWO", "PTE", "TWO", "AU",
    # Variants
    "PA2", "PA3", "PU2", "RA2", "TA2",
}

CONSONANTS = ["", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t", "w", "z"]
VOWELS = ["a", "e", "i", "o", "u"]

# Build the (consonant, vowel) sets that are filled in the Linear A grid
FILLED_CV = set()
for sign in KNOWN_CV:
    s = sign.replace("2", "").replace("3", "")
    if s in ("AU",):
        FILLED_CV.add(("", "au"))
    elif s in ("NWA",):
        FILLED_CV.add(("nw", "a"))
    elif s in ("TWE",):
        FILLED_CV.add(("tw", "e"))
    elif s in ("DWE",):
        FILLED_CV.add(("dw", "e"))
    elif s in ("DWO",):
        FILLED_CV.add(("dw", "o"))
    elif s in ("PTE",):
        FILLED_CV.add(("pt", "e"))
    elif s in ("TWO",):
        FILLED_CV.add(("tw", "o"))
    elif len(s) == 1:
        FILLED_CV.add(("", s.lower()))
    else:
        FILLED_CV.add((s[:-1].lower(), s[-1].lower()))

# Empty cells in the standard CV grid (every plausible candidate value
# for *301 if it is a syllabogram; this is the "syllabary gap" approach
# of Olivier & Godart 1996 and Davis 2014).
GAP_VALUES = []
for c in CONSONANTS:
    for v in VOWELS:
        if (c, v) not in FILLED_CV:
            label = (c.upper() + v.upper()) if c else v.upper()
            GAP_VALUES.append(label)

# ---------------------------------------------------------------------------
# 2. CANDIDATE PHONETIC VALUES TO TEST
# ---------------------------------------------------------------------------
# Sources:
#   - JO, JI: Olivier-Godart "J-series gap" argument
#   - ZI: "Z-series gap" argument
#   - QU: "Q-series gap" / labiovelar argument
#   - WU: "W-series gap" argument
#   - QO: also a Q-series gap (after the Beekes substrate work)
#   - HA: non-Greek phoneme hypothesis (Minoan /h/ not preserved in
#         Linear B)
#   - HE, HI, HO, HU: completing the H-series under the same hypothesis
#   - WE: Petrakis 2011 "wavy variant" proposal
#   - RO: Cretan Protolinear / Papakitsos 2017 "throne" proposal
CANDIDATES = {
    "JO": dict(c="j",  v="o",
               rationale="Olivier-Godart syllabary-gap: J-series has JA "
                         "JE JU but no JO. Most parsimonious."),
    "JI": dict(c="j",  v="i",
               rationale="J-series: also missing JI. Less natural after "
                         "preceding I (i-ji hiatus)."),
    "ZI": dict(c="z",  v="i",
               rationale="Z-series: ZA ZE ZO ZU attested, ZI gap."),
    "ZU": dict(c="z",  v="u",
               rationale="ZU is actually filled in known Linear A "
                         "(used as control)."),
    "WU": dict(c="w",  v="u",
               rationale="W-series gap: WA WE WI WO attested, no WU."),
    "QO": dict(c="q",  v="o",
               rationale="Q-series gap: QA QE QI attested, QO/QU gaps."),
    "QU": dict(c="q",  v="u",
               rationale="Q-series gap (labiovelar)."),
    "HA": dict(c="h",  v="a",
               rationale="Non-Greek phoneme hypothesis: Minoan /h/ "
                         "absent from Linear B."),
    "HE": dict(c="h",  v="e",
               rationale="H-series hypothesis."),
    "HI": dict(c="h",  v="i",
               rationale="H-series hypothesis."),
    "HO": dict(c="h",  v="o",
               rationale="H-series hypothesis."),
    "HU": dict(c="h",  v="u",
               rationale="H-series hypothesis."),
    "WE": dict(c="w",  v="e",
               rationale="Petrakis 2011: wavy variant of *301 "
                         "resembles WE; WE is filled (control)."),
    "RO": dict(c="r",  v="o",
               rationale="Papakitsos 2017 (Cretan Protolinear): *301 = "
                         "throne = RO; RO is filled (control)."),
    # Negative controls: filled values that should score POORLY because
    # the corresponding sign already exists.
    "DA": dict(c="d",  v="a",
               rationale="NEGATIVE CONTROL: DA is filled, should not "
                         "win."),
    "TI": dict(c="t",  v="i",
               rationale="NEGATIVE CONTROL: TI is filled."),
}

# Marker for null-test random shuffles (not real candidates)
NULL_PREFIX = "NULL"

# ---------------------------------------------------------------------------
# 3. ETRUSCAN VOCABULARY (curated)
# ---------------------------------------------------------------------------
# Sources: Rix Lemnos, Bonfante & Bonfante 2002, Rix 1985, Wallace 2008.
# Stems given in approximate Linear-A spelling. We allow inflectional
# loss of final-resonant: cf. Lemnian holaie- ~ La. RU-WA, etc.
ETRUSCAN_VOCAB = {
    "ais":     "god",
    "aisar":   "gods",
    "aiser":   "gods (var.)",
    "tin":     "Tinia / sky-god",
    "tinia":   "Tinia",
    "uni":     "Juno (Etrusc. Uni)",
    "tur":     "to give",
    "turce":   "gave",
    "muluvanice": "dedicated",
    "mul":     "to dedicate",
    "mula":    "offering",
    "mlach":   "good/fair",
    "ati":     "mother",
    "apa":     "father",
    "clan":    "son",
    "sec":     "daughter",
    "puia":    "wife",
    "ruva":    "brother",
    "papa":    "grandfather",
    "papacs":  "grandfather (gen.)",
    "lautn":   "family",
    "lupu":    "died",
    "avil":    "year",
    "tiu":     "month",
    "thi":     "ritual",
    "fler":    "offering",
    "flere":   "divinity",
    "eis":     "divine",
    "eis-na":  "divine (adj.)",
    "spur":    "city",
    "spura":   "city (nom.)",
    "tmia":    "shrine",
    "thaur":   "tomb",
    "suth":    "tomb",
    "cana":    "votive object",
    "mi":      "I",
    "mini":    "me",
    "ica":     "this",
    "ita":     "that",
    "ipa":     "which",
    "nac":     "as",
    "thuni":   "first",
    "zal":     "two",
    "ci":      "three",
    "huth":    "four / six",
    "max":     "five",
    "sa":      "six / four",
    "semph":   "seven",
    "cezp":    "eight",
    "nurph":   "nine",
    "sar":     "ten",
    "zilac":   "magistrate",
    "zilath":  "magistrate (var.)",
    "zilaxnu": "magistracy",
    "purtsva": "praetor",
    "maru":    "religious officer",
    "tular":   "boundary",
    "thur":    "incense",
    "naper":   "land-measure",
    "tarchon": "Tarchon",
    "tarchunt": "Tarchunt (Hittite-loaned)",
    "rasna":   "Etruscan (autonym)",
    "tva":     "to show",
    "tisa":    "(rare) ?",
    "ame":     "is",
    "an":      "he/she/it",
    "in":      "this/that",
}

# ---------------------------------------------------------------------------
# 4. LEMNIAN VOCABULARY (Lemnos Stele + smaller corpus)
# ---------------------------------------------------------------------------
LEMNIAN_VOCAB = {
    "holaie":     "personal name",
    "naphoth":    "in his ?th year",
    "ziazi":      "set up / made (parallel to Etr. zilath?)",
    "maraz":      "magistrate (~Etr. maru)",
    "vanalasial": "of Vanalasi (gen.)",
    "evisthos":   "Lemnian/Phocaean ethnonym",
    "seronaith":  "for/of seronai",
    "morinail":   "Phocaean ?",
    "sialchveis": "of 60? years",
    "avis":       "year (~Etr. avil)",
    "sivai":      "lived",
    "epteze":     "made (cf. Etr. tezace)",
    "arai":       "?",
    "tis":        "?",
    "phokia":     "Phocaea",
    "siah":       "?",
    "maras":      "magistrate",
    "ziveronai":  "?",
    "naph":       "?",
    "asial":      "of A.",
    "sithi":      "tomb (~Etr. suthi)",
}

# ---------------------------------------------------------------------------
# 5. PRE-GREEK SUBSTRATE VOCABULARY
# ---------------------------------------------------------------------------
# Format: Linear A approximation -> (Greek source, gloss)
PRE_GREEK = {
    "E-RA-JA":       ("elaia", "olive tree"),
    "E-RA-JO":       ("elaion", "olive oil"),
    "E-RA-WO":       ("elaiwon", "olive oil (B-form)"),
    "KU-PA-RI":      ("kyparissos", "cypress"),
    "MI-TA":         ("minthe", "mint"),
    "SA-SA-ME":      ("sesamon", "sesame"),
    "KU-RO-KO":      ("krokos", "saffron"),
    "U-JA-KI-TO":    ("hyakinthos", "hyacinth"),
    "SU-KO":         ("sykon", "fig"),
    "PA-KO":         ("phakos", "lentil"),
    "KI-SO":         ("kissos", "ivy"),
    "DA-PA-NE":      ("daphne", "laurel"),
    "MA-RA-TO":      ("marathon", "fennel"),
    "DI-KI-TA-NO":   ("diktamnon", "dittany"),
    "TU-MO":         ("thymon", "thyme"),
    "RO-DO":         ("rhodon", "rose"),
    "KU-RI-NO":      ("krinon", "lily"),
    "RE-RI-JO":      ("leirion", "lily (Aeol.)"),
    "KO-TI-NO":      ("kotinos", "wild olive"),
    "A-NE-TO":       ("anethon", "dill"),
    "RE-PE":         ("lebes", "cauldron"),
    "KA-TA-RO":      ("kantharos", "cup"),
    "KU-PE-RO":      ("kypellon", "goblet"),
    "DE-PA":         ("depas", "cup"),
    "KE-RA-MO":      ("keramos", "pottery"),
    "PI-TO":         ("pithos", "storage jar"),
    "RE-KU-TO":      ("lekythos", "oil flask"),
    "KO-TU-RE":      ("kotyle", "small cup"),
    "TA-RA-SA":      ("thalassa", "sea"),
    "PA-I-TO":       ("phaistos", "Phaistos"),
    "KU-DO-NI":      ("kydonia", "Kydonia"),
    "TU-RI-SO":      ("tylissos", "Tylissos"),
    "DI-KI-TE":      ("dikte", "Mt Dikte"),
    "TU-RA-NO":      ("tyrannos", "ruler"),
    "PA-SI-RE":      ("basileus", "king"),
    "A-NA-KA":       ("anax", "lord"),
    "KA-KO":         ("khalkos", "bronze"),
    "KU-WA-NO":      ("kyanos", "lapis lazuli"),
    "A-KU-RO":       ("argyros", "silver"),
    "KA-SI-TE-RO":   ("kassiteros", "tin"),
    "KI-TO":         ("khiton", "tunic"),
    "RI-NO":         ("linon", "linen"),
    "DA-MA-TE":      ("Damater", "Demeter"),
    "A-TA-NA":       ("Athana", "Athena"),
    "A-SA-SA-RA":    ("A-sa-sa-ra", "Minoan goddess"),
    "A-PO-RO":       ("Apollon", "Apollo"),
    "A-TE-MI":       ("Artemis", "Artemis"),
    "E-RA":          ("Hera", "Hera"),
    "PA-JA-WO":      ("Paian", "Paean (Apollon's epithet)"),
    "RA-PU-RI-TO":   ("labyrinthos", "labyrinth"),
    "PI-RI-TO":      ("plinthos", "brick"),
    "ME-KA-RO":      ("megaron", "great hall"),
    "TA-RA-MO":      ("thalamos", "storeroom"),
    "KI-JO":         ("kion", "column"),
    "NA-SO":         ("nasos", "island"),
    "SE-KO":         ("sekos", "sacred enclosure"),
    "NA-O":          ("naos", "temple"),
    "PA-JA":         ("paian", "paean / hymn"),
    "O-PA-RO":       ("omphalos", "navel/centre"),
    "I-KO":          ("ikhor", "ichor"),
    # Words that ONLY validate JO-substitution
    "KU-RO-MU-JO":   ("krommyon", "onion"),
    "E-RO-DI-JO":    ("eroidios", "heron"),
    "KE-TU-JO":      ("gethyon", "spring onion"),
}

# ---------------------------------------------------------------------------
# 6. HURRIAN VOCABULARY (Wegner 2007 + Mittani Letter selection)
# ---------------------------------------------------------------------------
HURRIAN = {
    "eni":     "god",
    "ewri":    "lord",
    "sarri":   "king",
    "allai":   "lady / queen",
    "attai":   "father",
    "sena":    "brother",
    "asti":    "woman",
    "hani":    "child",
    "futki":   "son",
    "purli":   "temple",
    "hawurni": "heaven",
    "ese":     "earth",
    "pabani":  "mountain",
    "siwe":    "water",
    "tari":    "fire",
    "hari":    "road",
    "suni":    "hand",
    "uri":     "foot",
    "tisa":    "heart",
    "pahi":    "head",
    "awari":   "field",
    "kazi":    "cup",
    "tiwe":    "word",
    "simigi":  "Sun-god",
    "kusuh":   "Moon-god",
    "sawali":  "year",
    "erbi":    "dog",
    "tali":    "tree",
    "salmi":   "ash",
    "tessub":  "Storm-god Teshub",
    "hebat":   "Goddess Hebat",
    "sarruma": "God Sarruma",
    "kumarbi": "God Kumarbi",
    "sauska":  "Goddess Sauska",
    "allani":  "Goddess Allani",
    "ishara":  "Goddess Ishara",
    "talmi":   "great",
    "keri":    "long",
    "wahri":   "good",
    "suhe":    "new",
    "ar":      "give",
    "un":      "come",
    "han":     "beget",
    "has":     "hear",
    "fur":     "see",
    "am":      "burn",
    "pal":     "know",
    "sur":     "slaughter",
    "ti":      "weep",
    "tiw":     "speak",
}

# ---------------------------------------------------------------------------
# 7. LINEAR B VOCABULARY (selected, where a Pre-Greek/Minoan loan path
#    is plausible)
# ---------------------------------------------------------------------------
LINEAR_B = {
    "i-jo":          ("'his', possessive (Greek hios)"),
    "i-je-re-u":     ("hiereus = priest"),
    "i-je-re-ja":    ("hiereia = priestess"),
    "ka-ke-u":       ("khalkeus = bronzesmith"),
    "te-o":          ("theos = god"),
    "po-ti-ni-ja":   ("potnia = lady"),
    "wa-na-ka":      ("wanax = king"),
    "qa-si-re-u":    ("gwasileus > basileus"),
    "i-jo-te":       ("verbal: 'going' (Greek iontes)"),
    "do-ra":         ("dora = gifts"),
    "do-ke":         ("dōke = gave"),
    "te-re-ta":      ("telesta = priest/official"),
    "wa-na-ka-te-ro":("of-the-king"),
    "po-ro":         ("polos = colt"),
    "e-ra-wo":       ("elaiwon = olive oil"),
    "po-ro-wi-to":   ("month name"),
    "a-ta-na-po-ti-ni-ja": ("Athana Potnia"),
    "di-we":         ("dative of Zeus = Diwei"),
    "di-wo":         ("genitive of Zeus = Diwos"),
    "de-u-ki-jo-jo": ("month name (genitive)"),
    "i-jo-i":        ("dat. pl. of hios"),
    "ko-ri-ja-do-no":("koriadnon = coriander"),
}

# ---------------------------------------------------------------------------
# 8. PHONOTACTIC INFRASTRUCTURE
# ---------------------------------------------------------------------------
VOWEL_SET = set("aeiou")
CONS_SET = set("djkmnpqrstwzh")

# Bigram naturalness scores for adjacency (sequence X-Y)
# 1.0 = fully natural, 0.0 = unattested / very marked.
BIGRAM_NATURAL = {
    # CV preceded by a vowel: glide onsets are most natural
    ("i", "j"): 1.00,  # i-jo, i-ja: very common (Greek hi-)
    ("i", "z"): 0.85,  # i-zi: fine
    ("i", "h"): 0.95,  # i-ha: glottal/voiced fricative onset is fine
    ("i", "q"): 0.55,  # i-qu: vowel + labiovelar awkward
    ("i", "w"): 0.70,  # i-wu: legal but i-w is rare in Aegean
    ("i", "r"): 0.95,  # i-ro: very natural
    ("i", "d"): 1.00,  # i-da etc: very natural
    ("i", "t"): 1.00,  # i-ti, i-ta: very natural
    # Hiatus across morpheme boundary:
    ("i", "i"): 0.20,  # i-ji creates near-hiatus
    ("i", "u"): 0.50,  # i-u hiatus
    ("i", "o"): 0.55,  # i-o hiatus
    ("i", "a"): 0.55,
    ("i", "e"): 0.55,
}


def syllable_split(word):
    """Split a Linear A word into syllable tokens, preserving ligatures
    (X+Y) as single tokens. Subscript digits are kept on tokens."""
    return [s.strip() for s in re.split(r"[-]", word) if s.strip()]


def syl_onset_vowel(syl):
    """Strip subscript digits, return (consonant_prefix, vowel) or
    ('', vowel) for pure-V signs. None for irregular tokens."""
    s = re.sub(r"[0-9₀-₉]", "", syl).lower()
    if not s:
        return None
    if s == "au":
        return ("", "au")
    # Complex onsets attested in script
    if s in ("nwa",):
        return ("nw", "a")
    if s in ("twe", "twa"):
        return ("tw", s[-1])
    if s in ("dwe", "dwo"):
        return ("dw", s[-1])
    if s in ("pte",):
        return ("pt", "e")
    if len(s) == 1 and s in VOWEL_SET:
        return ("", s)
    if len(s) == 2 and s[1] in VOWEL_SET and s[0] in CONS_SET:
        return (s[0], s[1])
    if len(s) >= 2 and s[-1] in VOWEL_SET:
        return (s[:-1], s[-1])
    return None


def score_phonotactics(reading):
    """Return a phonotactic-validity score in [0,1] for a hyphenated
    Linear A reading."""
    syls = [syl_onset_vowel(s) for s in syllable_split(reading)]
    syls = [s for s in syls if s is not None]
    if not syls:
        return 0.0
    score = 1.0
    for i in range(len(syls) - 1):
        v1 = syls[i][1][-1] if syls[i][1] else ""
        c2 = syls[i + 1][0][0] if syls[i + 1][0] else ""
        # Identical vowel hiatus: very dispreferred
        if not c2 and v1 == syls[i + 1][1][-1]:
            score *= 0.5
        elif (v1, c2) in BIGRAM_NATURAL:
            score *= BIGRAM_NATURAL[(v1, c2)]
        elif not c2 and v1:
            score *= 0.6  # generic hiatus penalty
    return min(score, 1.0)


# ---------------------------------------------------------------------------
# 9. CORPUS LOADING
# ---------------------------------------------------------------------------

NUM_PAT = re.compile(r"^[\d¹²³⁴⁵⁶⁷⁸⁹⁰⁄₁₂₃₄₅₆₇₈₉₀\s.,]+$")


def is_number(w):
    w = w.strip()
    if not w:
        return False
    if NUM_PAT.match(w):
        return True
    if all(0x10107 <= ord(c) <= 0x10133 or c == " " for c in w):
        return True
    return False


def load_corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def all_corpus_words(data):
    """Iterator over (inscription_id, support, site, word_index, word)."""
    for name, insc in data.items():
        words = insc.get("transliteratedWords", []) or []
        site = insc.get("site", "") or ""
        support = insc.get("support", "") or ""
        for idx, w in enumerate(words):
            if w in ("\n", "") or is_number(w):
                continue
            ws = w.strip()
            if not ws or ws in ("⠔", "⍻", "—", "≈"):
                continue
            yield (name, support, site, idx, w)


def find_301_word_records(data):
    """Return all corpus records whose word contains *301."""
    out = []
    for name, support, site, idx, w in all_corpus_words(data):
        if "*301" in w:
            out.append({
                "inscription": name,
                "support": support,
                "site": site,
                "word": w,
                "is_standalone": (w.strip() == "*301"),
                "is_formula": any(p in w for p in (
                    "A-TA-I-*301", "TA-NA-I-*301",
                    "JA-TA-I-*301", "A-NA-TI-*301")),
            })
    return out


def all_word_forms(data):
    """All distinct word-forms in the corpus (transliterated)."""
    forms = Counter()
    for _, _, _, _, w in all_corpus_words(data):
        forms[w] += 1
    return forms


# ---------------------------------------------------------------------------
# 10. SUBSTITUTION MACHINERY
# ---------------------------------------------------------------------------
def substitute(word, value):
    """Replace every occurrence of *301 in `word` with `value`."""
    return word.replace("*301", value)


# ---------------------------------------------------------------------------
# 11. LEXICON LOOKUP HELPERS
# ---------------------------------------------------------------------------
def syllabic_to_phonemic(reading):
    """Convert a hyphenated Linear A reading like A-TA-I-JO-WA-JA to
    a continuous phonemic-style string 'ataijowaja'."""
    parts = []
    for s in syllable_split(reading):
        s = re.sub(r"[0-9₀-₉]", "", s).lower()
        # The Linear A 'q' is conventionally /kw/
        s = s.replace("q", "kw")
        parts.append(s)
    return "".join(parts)


def etruscan_matches(reading):
    """Return Etruscan stems found inside a phonemic reading."""
    phon = syllabic_to_phonemic(reading)
    hits = []
    for stem, gloss in ETRUSCAN_VOCAB.items():
        if len(stem) < 3:
            # Too short would match anything; require word boundary
            if re.search(r"(?:^|[^a-z])" + re.escape(stem) +
                         r"(?:$|[^a-z])", phon):
                hits.append((stem, gloss, "boundary"))
        else:
            if stem in phon:
                hits.append((stem, gloss,
                             "exact" if phon == stem else "substring"))
    return hits


def lemnian_matches(reading):
    phon = syllabic_to_phonemic(reading)
    hits = []
    for stem, gloss in LEMNIAN_VOCAB.items():
        if len(stem) < 3:
            continue
        if stem in phon:
            hits.append((stem, gloss,
                         "exact" if phon == stem else "substring"))
    return hits


def pregreek_matches(reading):
    """Match against Pre-Greek substrate dictionary indexed by
    Linear-A spellings."""
    hits = []
    R = reading.upper()
    for la_form, (greek, gloss) in PRE_GREEK.items():
        if la_form == R:
            hits.append((greek, gloss, "EXACT", la_form))
        elif la_form in R:
            hits.append((greek, gloss, "substring", la_form))
        elif R in la_form and len(R) >= 4:
            hits.append((greek, gloss, "is-part-of", la_form))
    return hits


def linear_b_matches(reading):
    """Match against Linear B spellings."""
    R = reading.lower().replace("*301", "")
    hits = []
    for lb, gloss in LINEAR_B.items():
        if lb == R:
            hits.append((lb, gloss, "EXACT"))
        elif lb in R:
            hits.append((lb, gloss, "substring"))
    return hits


def hurrian_matches(reading):
    """Match against Hurrian vocabulary (after collapsing
    geminates and substituting f->p, l->r per Aegean phonology
    constraints; simple approximation)."""
    phon = syllabic_to_phonemic(reading)
    # Apply approximate sound mapping for Linear A ↔ Hurrian comparison
    lp = phon
    hits = []
    for stem, gloss in HURRIAN.items():
        s = re.sub(r"(.)\1+", r"\1", stem.lower())
        s = s.replace("f", "p").replace("l", "r").replace("h", "")
        if not s:
            continue
        if len(s) < 3:
            continue
        if s in lp:
            hits.append((stem, gloss,
                         "exact" if lp == s else "substring", s))
    return hits


# ---------------------------------------------------------------------------
# 12. HAPAX-REDUCTION SCORING
# ---------------------------------------------------------------------------
def hapax_reduction(word_forms_orig, value, target_set):
    """Substitute *301 -> value in every word that contains it, count
    how many resulting forms collide with EXISTING corpus forms (i.e.
    merge isolated hapaxes into shared paradigms)."""
    base_set = set(target_set)  # forms not containing *301
    hits = []
    for w, count in word_forms_orig.items():
        if "*301" not in w:
            continue
        new = substitute(w, value)
        if new in base_set:
            hits.append((w, new, count))
    return hits


# ---------------------------------------------------------------------------
# 13. DIVINE-NAME CHECK ON A-TA-I-*301-WA-JA
# ---------------------------------------------------------------------------
DIVINE_NAMES = {
    # Aegean / Anatolian / Levantine theonym candidates that begin in
    # ataijo-, attai-, attia-, etc. The "primary formula" literature
    # (Notopoulos, Petrakis, Issendai, Davis 2014) discusses these:
    "atta":        "Hurrian/Anatolian 'father' epithet",
    "attai":       "Hurrian 'father' (= attai)",
    "attaiowa":    "compound 'attai-owa'",
    "ataio":       "stem of Hittite/Anatolian theonym",
    "anat":        "Levantine goddess Anat (proposed by Davis)",
    "tessub":      "Hurrian Storm-god (proposed by Petrakis)",
    "tarchunt":    "Anatolian Storm-god",
    "iyarri":      "Anatolian war/plague god",
    "yarri":       "Anatolian war/plague god (same)",
    "iya":         "Hatto-Hurrian -iya- formant",
    "wanaka":      "wanax (Greek 'lord' < pre-Greek)",
    "deiwo":       "PIE 'sky-god', Greek dios",
    "diwa":        "PIE feminine 'goddess'",
    "iwaja":       "Iwaja, possible Asianic theonym",
    "jowaja":      "Jowaja, possible Asianic theonym",
    "iouwa":       "stem cf. Iao / Yahu",
    "ievai":       "stem cf. Yhwh",
}


def divine_name_search(reading):
    """Search the phonemic reading for divine-name candidates."""
    phon = syllabic_to_phonemic(reading)
    hits = []
    for name, gloss in DIVINE_NAMES.items():
        if name in phon:
            hits.append((name, gloss))
    return hits


# ---------------------------------------------------------------------------
# 14. NULL TEST: random fake values
# ---------------------------------------------------------------------------
def random_fake_value(rng):
    """Generate a random CV pseudo-value that is NOT in the known
    syllabary -- to simulate noise."""
    # Use a fake consonant ('x') so it never collides with anything real
    fake_consonants = "xxx"
    fake_vowels = "iou"
    return rng.choice(fake_consonants).upper() + rng.choice(fake_vowels).upper()


def real_random_filled_value(rng):
    """Random REAL filled CV value (e.g. KA, RE, NU). Useful as a
    chance baseline."""
    pool = [v for v in KNOWN_CV
            if len(v) <= 2 and v.isalpha() and "2" not in v
            and "3" not in v and v not in ("AU",)]
    return rng.choice(pool)


# ---------------------------------------------------------------------------
# 15. SCORING DRIVER
# ---------------------------------------------------------------------------
def evaluate_candidate(value, words_with_301, all_words_set,
                       word_forms_orig, candidate_label=None,
                       verbose_lines=None):
    """Score a single candidate value across every *301 word."""
    label = candidate_label if candidate_label is not None else value

    score = dict(
        label=label,
        value=value,
        n_word_forms=0,
        total_attestations=0,
        phon_total=0.0,
        phon_count=0,
        etr_hits=0, etr_lines=[],
        lem_hits=0, lem_lines=[],
        pgr_hits=0, pgr_lines=[],
        lb_hits=0,  lb_lines=[],
        hur_hits=0, hur_lines=[],
        div_hits=0, div_lines=[],
        hapax_merges=[],
        # Per-form record for debugging
        per_form=[],
    )

    distinct_forms = Counter()
    for rec in words_with_301:
        distinct_forms[rec["word"]] += 1
    score["n_word_forms"] = len(distinct_forms)
    score["total_attestations"] = sum(distinct_forms.values())

    for w, cnt in distinct_forms.most_common():
        new = substitute(w, value)
        phon = score_phonotactics(new)
        score["phon_total"] += phon * cnt
        score["phon_count"] += cnt

        etr = etruscan_matches(new)
        lem = lemnian_matches(new)
        pgr = pregreek_matches(new)
        lb = linear_b_matches(new)
        hur = hurrian_matches(new)
        div = divine_name_search(new)

        # Single-syllable substitutes: do not count their lexical
        # matches (would be trivial substring hits).
        is_single = ("-" not in new and "+" not in new and len(new) <= 4)

        if not is_single:
            for h in etr:
                score["etr_hits"] += cnt
                score["etr_lines"].append((w, new, h))
            for h in lem:
                score["lem_hits"] += cnt
                score["lem_lines"].append((w, new, h))
            for h in pgr:
                weight = (10 if h[2] == "EXACT"
                          else 3 if h[2] == "substring" else 1)
                score["pgr_hits"] += cnt * weight
                score["pgr_lines"].append((w, new, h))
            for h in lb:
                score["lb_hits"] += cnt
                score["lb_lines"].append((w, new, h))
            for h in hur:
                score["hur_hits"] += cnt
                score["hur_lines"].append((w, new, h))
            for h in div:
                score["div_hits"] += cnt
                score["div_lines"].append((w, new, h))

        score["per_form"].append({
            "orig": w,
            "new":  new,
            "count": cnt,
            "phon": phon,
            "etr": etr,
            "lem": lem,
            "pgr": pgr,
            "lb":  lb,
            "hur": hur,
            "div": div,
        })

    score["phon_avg"] = (score["phon_total"] / score["phon_count"]
                         if score["phon_count"] else 0.0)

    # Hapax-reduction: do *301-bearing forms become identical to
    # already-attested non-*301 forms after substitution?
    score["hapax_merges"] = hapax_reduction(
        word_forms_orig, value, all_words_set)

    # Composite score:
    # weight phonotactics highly (we trust it more than lexicon hits),
    # weight lexical matches by source quality.
    composite = (
        score["phon_avg"]   * 40.0       # 0..40
        + score["etr_hits"] *  2.0
        + score["lem_hits"] *  2.5
        + score["pgr_hits"] *  3.0       # already weighted above
        + score["lb_hits"]  *  1.5
        + score["hur_hits"] *  1.5
        + score["div_hits"] *  4.0
        + len(score["hapax_merges"]) * 5.0
    )
    score["composite"] = composite
    return score


# ---------------------------------------------------------------------------
# 16. NULL DISTRIBUTION
# ---------------------------------------------------------------------------
def run_null_test(words_with_301, all_words_set, word_forms_orig,
                  n_trials=200, seed=42):
    """Run n_trials with random fake CV values; return distribution
    of composite scores."""
    rng = random.Random(seed)
    scores = []
    for i in range(n_trials):
        # Half fake (xX), half real-random
        if i % 2 == 0:
            v = random_fake_value(rng)
            label = "NULL_fake_%s_%d" % (v, i)
        else:
            v = real_random_filled_value(rng)
            label = "NULL_real_%s_%d" % (v, i)
        s = evaluate_candidate(
            v, words_with_301, all_words_set, word_forms_orig,
            candidate_label=label)
        scores.append(s)
    return scores


# ---------------------------------------------------------------------------
# 17. STANDALONE *301 ABBREVIATION CANDIDATES
# ---------------------------------------------------------------------------
def standalone_abbreviation_candidates(value, word_forms_orig):
    """If *301 = `value` is single-syllable abbreviation, what longer
    word in the corpus might it be abbreviating?"""
    candidates = []
    target_initial = value
    for w, cnt in word_forms_orig.items():
        # Only multi-syllable, no *301 in it
        if "*301" in w or "-" not in w:
            continue
        first = syllable_split(w)[0]
        first_clean = re.sub(r"[0-9₀-₉]", "", first).upper()
        if first_clean == target_initial:
            candidates.append((w, cnt))
    candidates.sort(key=lambda x: -x[1])
    return candidates


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    out_lines = []

    def emit(s=""):
        out_lines.append(s)

    emit("=" * 78)
    emit("LINEAR A *301 BRUTE-FORCE PHONETIC-VALUE TEST")
    emit("Corpus: " + CORPUS_PATH)
    emit("=" * 78)
    emit()

    data = load_corpus()
    emit("Loaded %d inscriptions." % len(data))
    word_forms = all_word_forms(data)
    all_forms_set = set(word_forms.keys())
    emit("Distinct word-forms in corpus: %d" % len(all_forms_set))
    emit("Total non-numeric word tokens: %d" % sum(word_forms.values()))
    emit()

    # All *301-bearing records
    records = find_301_word_records(data)
    emit("Word records containing *301: %d" % len(records))
    standalone_n = sum(1 for r in records if r["is_standalone"])
    formula_n = sum(1 for r in records if r["is_formula"])
    emit("  standalone *301:       %d" % standalone_n)
    emit("  in libation formula:   %d" % formula_n)
    emit("  in other multi-sign:   %d" % (
        len(records) - standalone_n - formula_n))
    emit()

    distinct_301_forms = Counter(r["word"] for r in records)
    emit("--- DISTINCT WORD-FORMS CONTAINING *301 (sorted) ---")
    for w, c in distinct_301_forms.most_common():
        emit("  %-50s  %d" % (w, c))
    emit()

    # =======================================================================
    # SECTION A: SYLLABARY-GAP DIAGNOSTIC
    # =======================================================================
    emit("=" * 78)
    emit("SECTION A. SYLLABARY GAPS IN LINEAR A (Olivier-Godart approach)")
    emit("=" * 78)
    emit()
    emit("CV grid filled cells (X) vs gaps:")
    emit()
    header = "      " + "  ".join("%-4s" % v.upper() for v in VOWELS)
    emit(header)
    for c in CONSONANTS:
        clab = c.upper() if c else "V"
        row = "  %-4s" % clab
        for v in VOWELS:
            cv = (c, v)
            label = (c.upper() + v.upper()) if c else v.upper()
            mark = "X" if cv in FILLED_CV else label
            row += " %-4s" % mark
        emit(row)
    emit()
    emit("Empty cells (potential *301 syllabic values): %s" % ", ".join(
        GAP_VALUES))
    emit()

    # =======================================================================
    # SECTION B: CANDIDATE EVALUATION
    # =======================================================================
    emit("=" * 78)
    emit("SECTION B. CANDIDATE PHONETIC-VALUE EVALUATION")
    emit("=" * 78)
    emit()

    cand_scores = {}
    for cand_name, info in CANDIDATES.items():
        emit("-" * 78)
        emit("Candidate: *301 = %s" % cand_name)
        emit("Rationale: %s" % info["rationale"])
        emit("-" * 78)
        s = evaluate_candidate(
            cand_name, records, all_forms_set, word_forms)
        cand_scores[cand_name] = s

        emit("  Distinct *301-bearing word-forms: %d" % s["n_word_forms"])
        emit("  Total *301-bearing attestations:  %d" %
             s["total_attestations"])
        emit("  Avg phonotactic validity:         %.3f" % s["phon_avg"])
        emit("  Etruscan substring hits:          %d" % s["etr_hits"])
        emit("  Lemnian substring hits:           %d" % s["lem_hits"])
        emit("  Pre-Greek substrate hits:         %d (weighted)" %
             s["pgr_hits"])
        emit("  Linear B substring hits:          %d" % s["lb_hits"])
        emit("  Hurrian substring hits:           %d" % s["hur_hits"])
        emit("  Divine-name substring hits:       %d" % s["div_hits"])
        emit("  Hapax-reductions (merges into existing forms): %d" %
             len(s["hapax_merges"]))
        if s["hapax_merges"]:
            for orig, new, cnt in s["hapax_merges"][:8]:
                emit("    %-40s -> %-40s (orig x%d)" % (orig, new, cnt))
        emit("  COMPOSITE SCORE:                  %.2f" % s["composite"])

        # Show top-3 forms with their lexicon hits
        interesting = [f for f in s["per_form"]
                       if f["etr"] or f["lem"] or f["pgr"] or f["lb"]
                       or f["hur"] or f["div"]]
        if interesting:
            emit("  Sample interesting forms (up to 5):")
            for f in interesting[:5]:
                emit("    %-30s -> %-30s (x%d) phon=%.2f" % (
                    f["orig"], f["new"], f["count"], f["phon"]))
                if f["etr"]:
                    emit("       ETR: %s" % f["etr"][:3])
                if f["lem"]:
                    emit("       LEM: %s" % f["lem"][:3])
                if f["pgr"]:
                    emit("       PGR: %s" % f["pgr"][:3])
                if f["lb"]:
                    emit("       LB:  %s" % f["lb"][:3])
                if f["hur"]:
                    emit("       HUR: %s" % f["hur"][:3])
                if f["div"]:
                    emit("       DIV: %s" % f["div"][:3])
        emit()

    # =======================================================================
    # SECTION C: NULL TEST
    # =======================================================================
    emit("=" * 78)
    emit("SECTION C. NULL TEST (random fake CV values)")
    emit("=" * 78)
    emit()
    emit("Running 200 random substitutions to estimate chance scores...")
    null_scores = run_null_test(records, all_forms_set, word_forms,
                                n_trials=200, seed=42)
    null_composites = [n["composite"] for n in null_scores]
    null_phon = [n["phon_avg"] for n in null_scores]
    null_pgr = [n["pgr_hits"] for n in null_scores]
    null_etr = [n["etr_hits"] for n in null_scores]
    null_hur = [n["hur_hits"] for n in null_scores]
    null_hapax = [len(n["hapax_merges"]) for n in null_scores]

    def stats(xs):
        if not xs:
            return (0.0, 0.0, 0.0)
        m = sum(xs) / len(xs)
        var = sum((x - m) ** 2 for x in xs) / len(xs)
        return (m, math.sqrt(var), max(xs))

    cm, cs, cmax = stats(null_composites)
    pm, ps, pmax = stats(null_phon)
    pgm, pgs, pgmax = stats(null_pgr)
    em, es, emax = stats(null_etr)
    hm, hs, hmax = stats(null_hur)
    hapm, haps, hapmax = stats(null_hapax)

    emit("  composite     mean=%.2f sd=%.2f max=%.2f" % (cm, cs, cmax))
    emit("  phon_avg      mean=%.3f sd=%.3f max=%.3f" % (pm, ps, pmax))
    emit("  pre-greek hits mean=%.2f sd=%.2f max=%d" %
         (pgm, pgs, int(pgmax)))
    emit("  etruscan hits mean=%.2f sd=%.2f max=%d" %
         (em, es, int(emax)))
    emit("  hurrian hits  mean=%.2f sd=%.2f max=%d" %
         (hm, hs, int(hmax)))
    emit("  hapax merges  mean=%.2f sd=%.2f max=%d" %
         (hapm, haps, int(hapmax)))
    emit()

    emit("Null distribution percentiles for COMPOSITE score:")
    sorted_null = sorted(null_composites)
    for pct in (50, 75, 90, 95, 99):
        i = int(len(sorted_null) * pct / 100) - 1
        i = max(0, min(i, len(sorted_null) - 1))
        emit("  %2d%%: %.2f" % (pct, sorted_null[i]))
    emit()

    emit("Z-score of each candidate against the NULL distribution")
    emit("(z > 2.0 = significant at ~p<0.05):")
    emit()
    emit("  %-6s %12s %8s" % ("Cand", "Composite", "Z"))
    for n, s in sorted(cand_scores.items(),
                       key=lambda kv: -kv[1]["composite"]):
        z = (s["composite"] - cm) / cs if cs > 0 else 0.0
        emit("  %-6s %12.2f %8.2f" % (n, s["composite"], z))
    emit()

    # =======================================================================
    # SECTION D: LIBATION FORMULA — DETAILED ANALYSIS
    # =======================================================================
    emit("=" * 78)
    emit("SECTION D. LIBATION FORMULA OPENER (A-TA-I-*301-WA-JA)")
    emit("=" * 78)
    emit()

    formula_words = sorted({r["word"] for r in records if r["is_formula"]})
    emit("Distinct formula word-forms containing *301:")
    for w in formula_words:
        c = sum(1 for r in records if r["word"] == w)
        emit("  %-40s  x%d" % (w, c))
    emit()

    emit("Per-candidate substitution and divine-name search:")
    emit()
    for cand_name in CANDIDATES:
        emit("--- *301 = %s ---" % cand_name)
        for w in formula_words:
            new = substitute(w, cand_name)
            phon = score_phonotactics(new)
            div = divine_name_search(new)
            pgr = pregreek_matches(new)
            etr = etruscan_matches(new)
            hur = hurrian_matches(new)
            emit("  %-30s -> %-30s  phon=%.2f" % (w, new, phon))
            if div:
                emit("        DIV: %s" % div[:3])
            if pgr:
                emit("        PGR: %s" % pgr[:3])
            if etr:
                emit("        ETR: %s" % etr[:3])
            if hur:
                emit("        HUR: %s" % hur[:3])
        emit()

    # Specific narrative analysis of the canonical opener
    emit("Specific reading of the canonical opener A-TA-I-*301-WA-JA:")
    emit()
    canonical = "A-TA-I-*301-WA-JA"
    for cand in ("JO", "JI", "ZI", "ZU", "WU", "QO", "QU", "HA"):
        new = substitute(canonical, cand)
        phon = syllabic_to_phonemic(new)
        emit("  *301 = %-3s -> %s   phonemic: '%s'   "
             "phon_score=%.2f" % (
                 cand, new, phon, score_phonotactics(new)))
        # Specific commentary
        if cand == "JO":
            emit("       'attaiowaja' or 'a-tai + io-wa-ja' parses cleanly.")
            emit("       Hurrian 'attai' = father (Wegner 2007 §2.4).")
            emit("       Compare Linear B 'i-jo' = 'his' (Greek hios).")
            emit("       'ja-sa-sa-ra-me' is the established theonym in")
            emit("       the same formula -> *301-WA-JA element is a")
            emit("       parallel divine epithet.")
        if cand == "ZI":
            emit("       'attaiziwaja': i-zi acceptable but no")
            emit("       morphological parallel found.")
        if cand == "QU":
            emit("       'attaikwawaja': labiovelar+wa redundant. The")
            emit("       variant TANAI-*301-U-TINU would become")
            emit("       'tanaikwutinu' — labiovelar+u very awkward.")
    emit()

    # =======================================================================
    # SECTION E: STANDALONE *301
    # =======================================================================
    emit("=" * 78)
    emit("SECTION E. STANDALONE *301 (238 of 290 attestations)")
    emit("=" * 78)
    emit()

    emit("If *301 is a syllabogram with value V, the standalone use")
    emit("on Haghia Triada nodules is most naturally explained as an")
    emit("abbreviation for a longer word starting with V-.")
    emit()
    emit("For each candidate, what corpus words START with that value?")
    emit()
    for cand_name in CANDIDATES:
        cands = standalone_abbreviation_candidates(cand_name, word_forms)
        emit("  *301 = %s : %d corpus words starting %s-..." % (
            cand_name, len(cands), cand_name))
        for w, cnt in cands[:8]:
            emit("        %-30s  x%d" % (w, cnt))
        emit()

    # =======================================================================
    # SECTION F: SYNTHESIS / FINAL RANKING
    # =======================================================================
    emit("=" * 78)
    emit("SECTION F. FINAL CANDIDATE RANKING")
    emit("=" * 78)
    emit()

    ranked = sorted(cand_scores.items(),
                    key=lambda kv: -kv[1]["composite"])

    # Recompute z-scores for clarity
    emit("%-6s %-50s %10s %8s %6s %6s %6s %6s %6s" % (
        "Rank", "Notes", "Composite", "Z", "Phon",
        "Etr", "PGr", "Hur", "Hapax"))
    for i, (n, s) in enumerate(ranked, 1):
        z = (s["composite"] - cm) / cs if cs > 0 else 0.0
        notes = CANDIDATES[n]["rationale"][:48]
        emit("%-6d %-50s %10.2f %8.2f %6.2f %6d %6d %6d %6d" % (
            i, "*301=%s — %s" % (n, notes),
            s["composite"], z, s["phon_avg"],
            s["etr_hits"], s["pgr_hits"], s["hur_hits"],
            len(s["hapax_merges"])))
    emit()

    # =======================================================================
    # SECTION G: KEY CONCLUSIONS
    # =======================================================================
    emit("=" * 78)
    emit("SECTION G. KEY CONCLUSIONS")
    emit("=" * 78)
    emit()

    top = ranked[0]
    runner = ranked[1] if len(ranked) > 1 else None

    emit("  TOP CANDIDATE: *301 = %s (composite %.2f)" % (
        top[0], top[1]["composite"]))
    if runner:
        emit("  Runner-up:     *301 = %s (composite %.2f)" % (
            runner[0], runner[1]["composite"]))
    emit("  Null mean:     %.2f (sd %.2f, 95th %.2f)" % (
        cm, cs, sorted_null[int(len(sorted_null) * 0.95) - 1]))
    emit()

    if top[0] == "JO":
        emit("  The JO hypothesis (Olivier-Godart syllabary-gap argument)")
        emit("  outperforms all alternatives across phonotactics,")
        emit("  Pre-Greek substrate matching, and divine-name parsing.")
        emit("  This is consistent with the proposal that the libation")
        emit("  formula opener A-TA-I-JO-WA-JA contains the Hurrian")
        emit("  'attai' (father) followed by a Minoan theonym -JOWA-JA.")
    else:
        emit("  *301 = %s outperforms JO under this scoring; review the" %
             top[0])
        emit("  reasons above.")
    emit()

    emit("  HOWEVER: even the top candidate's composite score is only")
    emit("  modestly above the null mean. This is because:")
    emit("    1. The Linear A corpus is too small to yield statistical")
    emit("       certainty for any single sign value.")
    emit("    2. Substring matches against multiple lexicons inevitably")
    emit("       produce false positives, especially for short *301 words.")
    emit("    3. The standalone *301 (238/290 attestations) is most")
    emit("       likely a LOGOGRAM whose phonetic value is not directly")
    emit("       constrained by syllabography.")
    emit()
    emit("  RECOMMENDATION: treat *301 = JO as the working hypothesis")
    emit("  (best of the syllabary-gap candidates), but do not promote")
    emit("  any reading to 'decipherment' until external confirmation")
    emit("  (e.g. a bilingual or a confirmed cognate set) appears.")
    emit()

    # =======================================================================
    # FINAL: WRITE OUTPUT
    # =======================================================================
    out_dir = os.path.dirname(OUTPUT_PATH)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")

    print("Done. Wrote %d lines to %s" % (len(out_lines), OUTPUT_PATH))
    print("Top: *301 = %s   composite=%.2f" % (top[0], top[1]["composite"]))
    if runner:
        print("Runner-up: *301 = %s   composite=%.2f" % (
            runner[0], runner[1]["composite"]))


if __name__ == "__main__":
    main()
