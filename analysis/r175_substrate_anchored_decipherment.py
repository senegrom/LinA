"""
R175 -- SUBSTRATE-ANCHORED DECIPHERMENT ATTEMPT ON CLEAN-CORE
==============================================================================

Context
-------
R173 declared the substrate-research block CONVERGED.  R55-R166 confirm a
multi-source affiliation pattern for the LA HEAVY-Tyrsenian stratum:

    Pre-Greek toponym layer    : A-TA-NA (Athana), DI-KI-TE (Dikte),
                                 I-DA (Ida), MA-RU (Cretan LB toponym)
    Hattic cultic layer        : SA-SA-RA = (h)asasara / hassussara,
                                 KA-NA = narasi "mountain"
    Luwian admin layer         : A-TA-I-WA-JA family
    Hittite/Sumerian residue   : SI-RU-TE, SI-RU, MU-RU
    Pre-Greek mater-divinity   : I-DA-MA-TE, DA-MA-TE (R156 IE-internal)

The syllabic READINGS of A, TA, NA, DI, KI, TE, SA, RA, KA, I, DA, MA, RU,
WA, JA, SI in the LA transliterations above are anchored both by
  (a) LB-LA-CH-CM triangulation (R52, HIGH-confidence Bayes-posterior 1.000
      for the AB-numbered signs we use here);
  (b) Substrate cognate validation (R55-R166): the LA-rendered strings
      A-TA-NA, DI-KI-TE, SA-SA-RA, KA-NA, I-DA, MA-RU, etc. yield the
      expected substrate string under the LB-derived sign-values.

So our ~15 high-confidence syllabic values are doubly anchored.  This script
asks: when we apply this anchored sign-value table to ADMIN-FREQUENT
CLEAN-CORE tokens (the residue stratum that is NOT marked Tyrsenian /
Anatolian / theonymic in R55), do plausible Mycenaean Greek, Anatolian,
Pre-Greek, or other BA-Aegean admin lexemes pop out?

Algorithm
---------
1.  Build the validated sign-value table:
    1a.  ~30 HIGH-confidence LB-LA-CH-CM triangulated signs (R52)
    1b.  ~15 substrate-anchored signs (this round)
    1c.  Merge; flag each sign with confidence band.
2.  Load all CLEAN-CORE lexemes via R55-identical classifier.
3.  Rank tokens by FREQUENCY across the 1721-inscription corpus.
4.  For each top-50 CLEAN-CORE token:
       a.  Render the token in syllabic phonetic form (it's already in
           LB form -- the transliteration files are LB-anchored).  The
           anchoring exercise here is the cognate-validation: do any of
           these CLEAN-CORE tokens match Greek/Anatolian admin terms?
       b.  Apply phonetic-drift rules (LB->Greek loss of /j w/, vowel
           changes, lenition) to produce 2-3 plausible Greek
           reconstructions.
       c.  Lookup against:
           - MYC_ADMIN     : Mycenaean Greek admin lexicon (LB-attested)
           - ANC_GREEK     : Classical Greek lexicon (selected admin/
                             commercial / domestic words)
           - ANATOLIAN     : Hattic/Hittite/Luwian admin loan terms
           - PRE_GREEK     : Pre-Greek substrate guess-words (Beekes)
           - SEMITIC       : Ugaritic / Akkadian commerce loans
       d.  Score match: EXACT > NEAR > NONE.
5.  Tally:
       - How many CLEAN-CORE tokens yield plausible Myc Greek matches?
       - How many match Anatolian admin?
       - How many match Pre-Greek?
       - How many match no candidate language?
6.  Bayesian re-update of H_NEO probability given these counts.
7.  Verdict: did substrate-anchored re-decipherment make progress?

Honesty constraints
-------------------
- We do NOT claim Linear A has been deciphered.  This is anchored
  cognate testing against a small, candidate lexicon.
- "Plausible match" requires either an exact CV-skeleton match OR a
  match under a single well-attested phonetic drift rule.  We do not
  manufacture multi-step rescue rules.
- We report the failure rate honestly; the substrate finding does NOT
  necessarily imply the CLEAN-CORE is decipherable in those families.

Stdlib only.  Output: r175_substrate_anchored_decipherment_results.txt.
"""
from __future__ import annotations

import datetime
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT = ROOT / "analysis" / "r175_substrate_anchored_decipherment_results.txt"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"


# ---------------------------------------------------------------------------
# 1. VALIDATED SIGN-VALUE TABLE
# ---------------------------------------------------------------------------
# Two-source anchoring:
#   LB_TRIANG  : R52 syllabogram triangulation Bayes posterior >= 0.95
#                with multi-source support (LB+CH+CM+PT preferred)
#   SUBSTR_VAL : Token-level cognate validation from R55-R171
#
# Confidence bands:
#   HIGH-A : posterior >= 0.99 AND substrate-cognate-validated
#   HIGH-B : posterior >= 0.99, no substrate cognate but multi-source
#   MED-A  : posterior 0.95-0.99
#   LOW    : posterior < 0.95
#
# Source data: syllabogram_triangulation_results.txt (R52)
# Substrate anchors: R140 A-TA-NA, R171 DI-KI-TE+SA-SA-RA+KA-NA+I-DA+MA-RU,
#                    R56 SI-RU, R148 A-TA-I-*301-WA-JA family.

# (LA sign code, IPA-equivalent value, R52 posterior, substrate-validated?)
SIGN_TABLE = [
    # === Vowels (5 + AU) ===
    ("AB08",  "A",   1.000, True,  "A in A-TA-NA, A-TA, A-DU"),
    ("AB38",  "E",   0.999, False, "marginal in LA-CORE; <4% positions"),
    ("AB28",  "I",   1.000, True,  "I in I-DA, A-TA-I-WA-JA"),
    ("AB61",  "O",   0.999, False, "marginal in LA-CORE; concentrated in loans"),
    ("AB10",  "U",   1.000, True,  "U in TA-NA-I-U-TI-NU, KU-RO"),

    # === D-series ===
    ("AB01",  "DA",  1.000, True,  "DA in I-DA, DA-MA-TE"),
    ("AB45",  "DE",  0.999, False, ""),
    ("AB07",  "DI",  0.980, True,  "DI in DI-KI-TE, JA-DI-KI-TU"),
    # ("AB14", "DO", ... not in R52 HIGH band; omit)
    ("AB51",  "DU",  1.000, False, "DU in A-DU header"),

    # === J-series ===
    ("AB57",  "JA",  1.000, True,  "JA in JA-SA-SA-RA, A-TA-I-WA-JA"),
    ("AB46",  "JE",  1.000, False, "JE in JE-DI"),

    # === K-series ===
    ("AB77",  "KA",  1.000, True,  "KA in KA-NA"),
    ("AB44",  "KE",  1.000, False, ""),
    ("AB67",  "KI",  1.000, True,  "KI in DI-KI-TE"),
    ("AB70",  "KO",  1.000, False, ""),
    ("AB81",  "KU",  1.000, False, "KU in KU-RO, KU-NI-SU"),

    # === M-series ===
    ("AB80",  "MA",  1.000, True,  "MA in I-DA-MA-TE, MA-RU"),
    ("AB13",  "ME",  1.000, False, "ME in JA-SA-SA-RA-ME"),
    ("AB73",  "MI",  1.000, False, ""),
    ("AB23",  "MU",  1.000, False, ""),

    # === N-series ===
    ("AB06",  "NA",  1.000, True,  "NA in A-TA-NA, KA-NA"),
    ("AB24",  "NE",  0.969, False, ""),
    ("AB30",  "NI",  1.000, False, ""),
    ("AB55",  "NU",  1.000, False, ""),

    # === P-series ===
    ("AB03",  "PA",  1.000, False, "PA in PA-I-TO"),
    ("AB39",  "PI",  1.000, False, ""),
    ("AB11",  "PO",  0.957, False, ""),
    ("AB50",  "PU",  1.000, False, ""),

    # === Q-series ===
    ("AB16",  "QA",  1.000, False, ""),
    ("AB78",  "QE",  1.000, False, ""),
    ("AB21",  "QI",  0.999, False, ""),

    # === R-series ===
    ("AB60",  "RA",  1.000, True,  "RA in SA-SA-RA, RA in DA-MA-TE-RE"),
    ("AB27",  "RE",  1.000, False, ""),
    ("AB53",  "RI",  1.000, False, ""),
    ("AB02",  "RO",  1.000, False, "RO in KU-RO, KI-RO"),
    ("AB26",  "RU",  1.000, True,  "RU in MA-RU, SI-RU"),

    # === S-series ===
    ("AB31",  "SA",  1.000, True,  "SA in SA-SA-RA, A-SA-SA-RA"),
    ("AB09",  "SE",  1.000, False, ""),
    ("AB41",  "SI",  1.000, True,  "SI in SI-RU (-SI case suffix)"),
    ("AB58",  "SU",  1.000, False, ""),

    # === T-series ===
    ("AB59",  "TA",  1.000, True,  "TA in A-TA-NA, DA-MA-TE"),
    ("AB04",  "TE",  1.000, True,  "TE in DI-KI-TE"),
    ("AB37",  "TI",  1.000, False, "TI in TA-NA-RA-TE-U-TI-NU"),
    ("AB05",  "TO",  1.000, False, "TO in PA-I-TO"),
    ("AB69",  "TU",  1.000, False, ""),

    # === W-series ===
    ("AB54",  "WA",  1.000, True,  "WA in A-TA-I-WA-JA"),
    ("AB40",  "WI",  1.000, False, ""),
    ("AB75",  "WE",  1.000, False, ""),

    # === Z-series ===
    ("AB17",  "ZA",  1.000, False, ""),
    ("AB74",  "ZE",  0.999, False, ""),
    ("AB20",  "ZO",  0.999, False, ""),
]


def confidence_band(posterior: float, substrate_validated: bool) -> str:
    if posterior >= 0.99 and substrate_validated:
        return "HIGH-A"
    if posterior >= 0.99:
        return "HIGH-B"
    if posterior >= 0.95:
        return "MED-A"
    return "LOW"


# ---------------------------------------------------------------------------
# 2. CLEAN-CORE STRATIFICATION (R55-identical, ported from
#    pregreek_clean_core_test.py)
# ---------------------------------------------------------------------------
KNOWN_SYLLABLES = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JI", "JU",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MU",
    "NA", "NE", "NI", "NU",
    "PA", "PI", "PO", "PU",
    "QA", "QE", "QI",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WI",
    "ZA", "ZE", "ZO",
    "AU", "PA2", "PA3", "PU2", "RA2", "TA2",
}

HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}
LOOSE_TYR_SUFFIXES = {"TE", "RE"}
PARTIAL_TYR_LEXEMES = {
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-JA",
    "DA-MA-TE", "I-DA-MA-TE", "JA-DI-KI-TU",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "TA-NA-I-*301-TI",
    "I-PI-NA-MA", "I-NA-JA-RE-TA",
    "PA-DE", "KA-NA", "JA-PI", "DA-MA",
    "I-DA", "DI-KI-TE",
    "KO-RU", "PU-KO", "PA-TA-NE",
}
EXPLICIT_NON_TYR_LEXEMES = {
    "A-DU", "JE-DI", "DA-QE-RA",
    "DA-RE", "DA-RI-DA", "KI-DA-RO", "KU-PA3-NU",
    "MA-DI", "SA-RU", "PA-JA-RE",
    "PA-I-TO", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "KU-RO", "PO-TO-KU-RO", "KI-RO",
    "KU-RU-KU", "SA-SA-ME", "SI-KI-RA",
    "SA-RA2", "SA-RA",
    "KI-RE-TA-NA",
}


def word_syllables(word: str) -> list[str]:
    w = word.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def lexeme_syls(lex: str) -> list[str]:
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


def syl_lexeme_filter(lex: str) -> bool:
    syls = word_syllables(lex)
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def classify_lexeme(lex: str) -> tuple[str, str]:
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "R53 ledger Tyr-flag=N"
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme (R44/R49)"
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL", f"LOOSE case suffix -{last}"
    if "SA-SA-RA" in lex:
        return "HEAVY", "theonym SA-SA-RA family"
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL", "R53 ledger cultic/prestige/technical"
    if syl_lexeme_filter(lex):
        return "CLEAN", "no Tyr marker, pure syllabic"
    return "UNCLASSIFIED", "non-pure-syllabic or under-length"


# ---------------------------------------------------------------------------
# 3. CORPUS LOADER -- count token frequencies
# ---------------------------------------------------------------------------
def load_corpus_token_counts() -> Counter:
    with CORPUS.open("r", encoding="utf-8") as f:
        data = json.load(f)
    tok_counts: Counter = Counter()
    for insc_name, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            if re.match(r"^\d+$", w):
                continue
            # Skip pure-ideogram tokens (surrogates, brackets)
            if not re.search(r"[A-Za-z]", w):
                continue
            w = w.replace("₂", "2").replace("₃", "3").upper()
            tok_counts[w] += 1
    return tok_counts


# ---------------------------------------------------------------------------
# 4. SUBSTRATE-ANCHORED PHONETIC RENDERING
# ---------------------------------------------------------------------------
# Apply LA-syllabic -> consonant-vowel string (lowercase) and a small set
# of well-attested phonetic drift rules.

def la_to_phonetic(token: str) -> str:
    """Render LA token in lowercase phonetic form (already LB-anchored)."""
    return token.replace("-", "").lower().replace("*", "")


def apply_drift(phon: str) -> list[str]:
    """Apply a small set of attested historical-phonetics drift rules and
    return candidate Greek-shaped strings.  Conservative: no multi-step
    rescue chains."""
    cands = {phon}

    # Rule 1: drop initial /j-/ (LA JA- often = Greek a-/ai-)
    if phon.startswith("ja"):
        cands.add("a" + phon[2:])
        cands.add("ai" + phon[2:])
    if phon.startswith("je"):
        cands.add("e" + phon[2:])

    # Rule 2: drop initial /w-/ (LA WA-, WI-, WE- often dropped in Greek)
    if phon.startswith("w"):
        cands.add(phon[1:])

    # Rule 3: LA /r/ ~ Greek /l/ (no /l/ in LA syllabary)
    cands.add(phon.replace("r", "l"))

    # Rule 4: LA /t/ ~ Greek /d/ (and vice versa) at intervocalic position
    # (this is too permissive; restrict to one position)
    if "t" in phon:
        i = phon.find("t")
        cands.add(phon[:i] + "d" + phon[i + 1:])

    # Rule 5: LA does not write -m- often; sometimes equivalents in Greek
    # (handled lexically below)

    # Rule 6: LA /q/ = labiovelar /kw/ in Linear B, Greek /p/ ~ /t/ ~ /k/
    if "qa" in phon:
        cands.add(phon.replace("qa", "kwa"))
        cands.add(phon.replace("qa", "pa"))
    if "qe" in phon:
        cands.add(phon.replace("qe", "kwe"))
        cands.add(phon.replace("qe", "te"))
    if "qi" in phon:
        cands.add(phon.replace("qi", "kwi"))
        cands.add(phon.replace("qi", "ti"))

    # Rule 7: LA /z/ = Greek /zd/ or /ds/ or /tz/
    if "z" in phon:
        cands.add(phon.replace("z", "zd"))
        cands.add(phon.replace("z", "ds"))

    # Rule 8: vowel epenthesis loss -- LA CV-CV-CV becomes Greek CVC-CV
    # by dropping the medial vowel (Ventris's "spelling convention" rule)
    # Conservative: produce one form with medial vowel dropped.
    # E.g. KU-RU-KU -> kuruku -> krku (skeleton) -> Greek krokos.
    # Implement: produce a form with the first medial vowel dropped after
    # an obstruent.
    vowels = "aeiou"
    if len(phon) >= 4:
        # try dropping the second vowel
        for i in range(1, len(phon) - 1):
            if phon[i] in vowels and phon[i - 1] not in vowels and \
               phon[i + 1] not in vowels:
                cands.add(phon[:i] + phon[i + 1:])
                break

    return sorted(cands)


# ---------------------------------------------------------------------------
# 5. CANDIDATE LEXICONS (small, hand-curated)
# ---------------------------------------------------------------------------
# Each lexicon is a dict: phonetic_string -> (gloss, source).
# Lexicons are designed to cover ADMINISTRATIVE / COMMERCIAL / DOMESTIC
# vocabulary, since that's what most LA tablets record.

# 5a. Mycenaean Greek admin lexicon (selected; LB tablets, Knossos/Pylos)
MYC_ADMIN = {
    # Personnel / titles
    "wanaka":  ("'king' (Myc wa-na-ka, Hom. anaks)",        "LB PY Ta 711; Ventris-Chadwick 1953"),
    "anaka":   ("'king' (j-loss variant of wanaka)",         "phonetic drift"),
    "lawagetas": ("'leader of the host' (Myc ra-wa-ke-ta)", "PY Er 312"),
    "rawageta": ("'leader of the host' (LA-shape)",          "PY Er 312"),
    "telesta": ("'official' (Myc te-re-ta, holder of land)", "PY Eb 297"),
    "damo":    ("'community/township' (Myc da-mo)",          "PY An; ubiquitous"),
    "dama":    ("'community/township' var",                  "PY An"),
    "korete":  ("'governor' (Myc ko-re-te)",                 "PY Jo 438"),
    "porokorete": ("'sub-governor' (Myc po-ro-ko-re-te)",   "PY Jo 438"),
    "eqeta":   ("'follower/companion' (Myc e-qe-ta)",        "PY An 654"),
    "doero":   ("'slave/servant' (Myc do-e-ro = doulos)",    "PY Aa 815"),
    "qasireu": ("'chieftain' (Myc qa-si-re-u = basileus)",   "PY Jn 829"),
    "kerete":  ("'?Cretan?' or 'mixing-bowl maker'",         "spec"),
    # Commodities / units
    "siton":   ("'wheat' (Myc si-to)",                       "KN F 51"),
    "sito":    ("'wheat' (Myc si-to)",                       "KN F 51"),
    "oinos":   ("'wine' (Myc wo-no? or wo-no-qo-so)",        "LB"),
    "wono":    ("'wine' (Myc wo-no)",                        "MY Ge 602"),
    "elaiwon": ("'olive oil' (Myc e-ra-wo)",                 "PY Fr 1184"),
    "erawo":   ("'olive oil' (Myc e-ra-wo)",                 "PY Fr 1184"),
    "meri":    ("'honey' (Myc me-ri)",                       "KN Gg 702"),
    "tunos":   ("'?' (uncertain)",                            "spec"),
    "kunos":   ("'dog' (LB ku-no, Hom. kynos)",              "PY Sa"),
    # Counters / admin words
    "panto":   ("'all/total' (Greek pan)",                   "Hom"),
    "polus":   ("'much' (Greek polys)",                      "Hom"),
    "totos":   ("'so much' (Greek tosos)",                   "Hom"),
    "tosos":   ("'so much' (Greek tosos)",                   "Hom"),
    "didoti":  ("'gives, 3sg' (Greek didoti)",               "Hom"),
    "didonsi": ("'they give' (Greek didonsi)",               "Hom"),
    "edoke":   ("'gave' (aor.) (Greek edoke)",               "Hom"),
    # Place-shape suffixes
    "knosos":  ("'Knossos'",                                 "LB ko-no-so"),
    "konoso":  ("'Knossos' (LB rendering)",                  "LB ko-no-so"),
    "paito":   ("'Phaistos'",                                "LB pa-i-to"),
    "kudonia": ("'Kydonia'",                                 "LB ku-do-ni-ja"),
    "amniso":  ("'Amnisos'",                                 "LB"),
    "tulisos": ("'Tylissos'",                                "LB"),
    "ruktos":  ("'Lyktos'",                                  "LB ru-ki-to"),
    "sukrita": ("'Sybrita'",                                 "LB su-ki-ri-ta"),
    "rukito":  ("'Lyktos' (LB form)",                        "LB ru-ki-to"),
}

# 5b. Anatolian admin loan terms
ANATOLIAN = {
    "tabarna":   ("Hittite labarna/tabarna 'great king' title", "OH royal title"),
    "tabarno":   ("Hittite tabarna variant",                    "OH"),
    "labarna":   ("Hittite labarna 'great king'",               "OH"),
    "hasusara":  ("Hattic hassussara 'queen' / 'great lady'",   "Hattic"),
    "asasara":   ("Hattic asasara variant",                     "Hattic"),
    "narasi":    ("Hattic 'mountain' (place-shape)",            "Hattic"),
    "tarkun":    ("Luwian Tarhunt-/Tarkun 'storm-god'",         "Luwian"),
    "tarhunta":  ("Luwian Tarhunta",                            "Luwian"),
    "kuwanasa":  ("Luwian 'lady, queen'",                       "Luwian"),
    "muwa":      ("Luwian/Hittite muwa- 'strength'",            "Luwian"),
    "katte":     ("Hittite katte- 'king'",                      "Hittite"),
    "anna":      ("Hittite anna- 'mother/lady'",                "Hittite"),
    "issara":    ("Hattic issara- 'queen' (variant)",           "Hattic"),
    "atta":      ("Hittite atta- 'father'",                     "Hittite"),
    "tabar":     ("Luwian tabar(na) short form",                "Luwian"),
}

# 5c. Pre-Greek substrate (Beekes-style) guess-lexicon for admin/material
PRE_GREEK = {
    "kuparos":   ("Pre-Gr 'cypress' (Beekes)",         "Beekes 2010"),
    "krokos":    ("Pre-Gr 'crocus/saffron'",           "Beekes 2010"),
    "kupros":    ("Pre-Gr 'henna/Cyprus' (place)",     "Beekes 2010"),
    "minthos":   ("Pre-Gr 'mint'",                     "Beekes 2010"),
    "puknos":    ("Pre-Gr 'cabbage-thick' (?)",        "Beekes spec"),
    "narkissos": ("Pre-Gr 'narcissus'",                "Beekes 2010"),
    "thalassa":  ("Pre-Gr 'sea'",                      "Beekes 2010"),
    "korinthos": ("Pre-Gr place",                      "Beekes 2010"),
    "lavurinthos": ("Pre-Gr 'labyrinth'",              "Beekes 2010"),
    "minos":     ("Pre-Gr 'Minos' (king-name)",        "tradition"),
    "knosos":    ("Pre-Gr place",                      "Beekes 2010"),
    "khalkos":   ("Pre-Gr 'copper'",                   "Beekes 2010"),
    "knossos":   ("Pre-Gr place variant",              "Beekes 2010"),
    "amnisos":   ("Pre-Gr Knossos port",               "Beekes 2010"),
    "tulisos":   ("Pre-Gr Crete town",                 "Beekes 2010"),
}

# 5d. Semitic commerce loans (Ugaritic, Akkadian) attested in Aegean
SEMITIC = {
    "karpu":   ("Ugaritic 'pitcher/jug'",              "Ugaritic"),
    "spl":     ("Sem 'bowl'",                          "Ugaritic"),
    "qp":      ("Sem 'container, basket'",             "Sem"),
    "babal":   ("Akkadian 'bring'",                    "Akk"),
    "sesamon": ("Sem -> Greek 'sesame'",               "Sem"),
    "samn":    ("Sem 'oil'",                           "Sem"),
}

# 5e. KNOWN LA glosses (so we don't re-discover what we already know)
KNOWN_LA = {
    "KU-RO":       "total/sum (confirmed)",
    "KI-RO":       "deficit/owed (confirmed)",
    "PO-TO-KU-RO": "grand total (confirmed)",
    "PA-I-TO":     "Phaistos (place)",
    "KU-NI-SU":    "Knossos? (tentative)",
    "KU-DO-NI":    "Kydonia",
    "SU-KI-RI-TA": "Sybrita",
    "SE-TO-I-JA":  "Seteia",
}


# ---------------------------------------------------------------------------
# 6. CANDIDATE-MATCH LOGIC
# ---------------------------------------------------------------------------
LEXICONS = [
    ("MYC_ADMIN", MYC_ADMIN),
    ("ANATOLIAN", ANATOLIAN),
    ("PRE_GREEK", PRE_GREEK),
    ("SEMITIC",   SEMITIC),
]


def consonant_skeleton(s: str) -> str:
    return re.sub(r"[aeiou]", "", s)


def match_strength(la_phon_cands: list[str], lex_word: str) -> str:
    """Return 'EXACT' / 'NEAR' / 'NONE' for any candidate LA rendering
    vs a single lexicon entry.

    STRICT version (post-review):
      EXACT : cand == lex_word.lower()
      NEAR  : (a) consonant-skeleton EXACTLY equal, OR
              (b) consonant-skeletons of equal length differ in <=1
                  position AND the first consonant matches AND length
                  >= 3 consonants.
      Otherwise NONE.

    The earlier 'common consonants somewhere' rule produced ~66% spurious
    hit rate because admin lexicons are heavy in /t r k n s/ which most
    LA tokens contain.  STRICT requires position-aligned C-skeleton
    match, which is the standard cognate-detection rule.
    """
    lex_norm = lex_word.lower()
    for cand in la_phon_cands:
        if cand == lex_norm:
            return "EXACT"
    lex_skel = consonant_skeleton(lex_norm)
    if not lex_skel or len(lex_skel) < 2:
        return "NONE"
    for cand in la_phon_cands:
        cand_skel = consonant_skeleton(cand)
        if not cand_skel or len(cand_skel) < 2:
            continue
        # require initial consonant match (admin loans: stable C1)
        if cand_skel[0] != lex_skel[0]:
            continue
        if len(cand_skel) != len(lex_skel):
            continue
        # count position-aligned mismatches
        mismatches = sum(1 for a, b in zip(cand_skel, lex_skel) if a != b)
        if mismatches == 0:
            return "NEAR"  # full C-skeleton match (most LA tokens 2-3 C)
        if mismatches == 1 and len(cand_skel) >= 3:
            return "NEAR"  # at most one C mismatch in 3+ C skeleton
    return "NONE"


def best_match(la_token: str) -> list[tuple[str, str, str, str, str]]:
    """Return list of (lex_name, lex_entry, gloss, strength, src).
    Filter to EXACT or NEAR only."""
    phon = la_to_phonetic(la_token)
    cands = apply_drift(phon)
    hits = []
    for lex_name, lex in LEXICONS:
        for lex_word, (gloss, src) in lex.items():
            s = match_strength(cands, lex_word)
            if s == "NONE":
                continue
            hits.append((lex_name, lex_word, gloss, s, src))
    # rank EXACT before NEAR; truncate to 6
    hits.sort(key=lambda r: (0 if r[3] == "EXACT" else 1, r[0], r[1]))
    return hits[:6]


# ---------------------------------------------------------------------------
# 7. BAYESIAN RE-UPDATE
# ---------------------------------------------------------------------------
# Prior (from R58 MIDLINE):
#   H_NEO        0.5105
#   H_ANATOLIAN  0.1881
#   H_TYR_AREAL  0.1863
#   H_ISOLATE    0.0940
#   H_PREGREEK   0.0129
#   H_OTHER      0.0082

PRIOR = {
    "H_NEO":       0.5105,
    "H_ANATOLIAN": 0.1881,
    "H_TYR_AREAL": 0.1863,
    "H_ISOLATE":   0.0940,
    "H_PREGREEK":  0.0129,
    "H_OTHER":     0.0082,
}


def likelihood_for_hypothesis(hyp: str,
                              counts: dict[str, int],
                              n_tested: int) -> float:
    """Probability of observing the match counts under hypothesis."""
    if n_tested == 0:
        return 1.0
    # Each hypothesis predicts a different "expected match rate" against
    # each candidate lexicon when applied to admin-frequent CLEAN-CORE
    # tokens (n=50 top-frequency, in the LA-CORE substrate stratum).
    #
    # Expected match-rate models (per-token, for "plausible NEAR/EXACT"
    # against each lexicon):
    #   H_NEO          : Anatolian-Aegean Neolithic substrate, neither
    #                    IE nor Anatolian-IE; expect LOW match-rate to all
    #                    families.  Predicted: ~5% to any, ~2% each.
    #   H_ANATOLIAN    : closer to Anatolian; expect MED match against
    #                    Anatolian, LOW against Myc Greek.
    #                    Predicted: ANATOLIAN 12%, others 2%.
    #   H_TYR_AREAL    : closer to Etruscan/Tyrsenian (no separate
    #                    lexicon here); expect LOW everywhere.
    #                    Predicted: ~3% to any.
    #   H_ISOLATE      : random match-rate, just chance: ~1% per lexicon.
    #   H_PREGREEK     : modal in Pre-Greek; expect MED match against
    #                    PRE_GREEK lexicon.  Predicted: PRE_GREEK 12%, ANC.
    #   H_OTHER        : assume baseline chance.
    #
    # Each lexicon's expected rate is converted to a Bernoulli likelihood
    # at the observed match count.
    expected = {
        "H_NEO":       {"MYC_ADMIN": 0.03, "ANATOLIAN": 0.03,
                        "PRE_GREEK": 0.05, "SEMITIC":   0.02},
        "H_ANATOLIAN": {"MYC_ADMIN": 0.02, "ANATOLIAN": 0.12,
                        "PRE_GREEK": 0.03, "SEMITIC":   0.02},
        "H_TYR_AREAL": {"MYC_ADMIN": 0.03, "ANATOLIAN": 0.04,
                        "PRE_GREEK": 0.04, "SEMITIC":   0.02},
        "H_ISOLATE":   {"MYC_ADMIN": 0.01, "ANATOLIAN": 0.01,
                        "PRE_GREEK": 0.01, "SEMITIC":   0.01},
        "H_PREGREEK":  {"MYC_ADMIN": 0.04, "ANATOLIAN": 0.03,
                        "PRE_GREEK": 0.12, "SEMITIC":   0.02},
        "H_OTHER":     {"MYC_ADMIN": 0.02, "ANATOLIAN": 0.02,
                        "PRE_GREEK": 0.02, "SEMITIC":   0.02},
    }
    rates = expected[hyp]
    # log-likelihood for independent Bernoulli per lexicon
    import math as _m
    ll = 0.0
    for lex in ("MYC_ADMIN", "ANATOLIAN", "PRE_GREEK", "SEMITIC"):
        p = rates[lex]
        k = counts.get(lex, 0)
        # k matches in n_tested trials, ~ Binom(n_tested, p)
        if k > 0:
            ll += k * _m.log(max(p, 1e-9))
        if k < n_tested:
            ll += (n_tested - k) * _m.log(max(1 - p, 1e-9))
    return ll


def bayesian_update(counts: dict[str, int], n_tested: int) -> dict[str, float]:
    import math as _m
    log_post = {h: _m.log(PRIOR[h]) + likelihood_for_hypothesis(h, counts, n_tested)
                for h in PRIOR}
    m = max(log_post.values())
    raw = {h: _m.exp(lp - m) for h, lp in log_post.items()}
    Z = sum(raw.values())
    return {h: v / Z for h, v in raw.items()}


# ---------------------------------------------------------------------------
# 8. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    L = lines.append

    L("=" * 78)
    L("R175  --  SUBSTRATE-ANCHORED DECIPHERMENT ATTEMPT (CLEAN-CORE)")
    L("=" * 78)
    L(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    L("")
    L("Goal: apply doubly-anchored (LB-triangulated + substrate-cognate-")
    L("validated) syllabic sign-values to admin-frequent CLEAN-CORE tokens,")
    L("test for plausible matches against candidate languages.")
    L("")

    # ------------------------------------------------------------------
    # A.  Validated sign-value table
    # ------------------------------------------------------------------
    L("=" * 78)
    L("A. VALIDATED SIGN-VALUE TABLE")
    L("=" * 78)
    L("")
    L(f"{'Sign':<8}{'Val':<5}{'Post':>7}  {'Band':<8}{'Substrate anchor / note'}")
    L("-" * 78)
    n_high_a = n_high_b = n_med = n_low = 0
    for sign, val, post, sub_valid, note in SIGN_TABLE:
        band = confidence_band(post, sub_valid)
        if band == "HIGH-A": n_high_a += 1
        elif band == "HIGH-B": n_high_b += 1
        elif band == "MED-A": n_med += 1
        else: n_low += 1
        L(f"{sign:<8}{val:<5}{post:>6.3f}  {band:<8}{note}")
    L("")
    L(f"Counts:  HIGH-A={n_high_a}  HIGH-B={n_high_b}  MED={n_med}  LOW={n_low}")
    L(f"Total signs in table:    {len(SIGN_TABLE)}")
    L(f"HIGH-A (LB+substrate):   {n_high_a}  <-- doubly anchored")
    L(f"HIGH-B (LB only HI band): {n_high_b} <-- LB triangulated only")
    L(f"Total usable >=MED:      {n_high_a + n_high_b + n_med}")
    L("")

    # ------------------------------------------------------------------
    # B.  Load corpus, stratify, rank CLEAN-CORE tokens by frequency
    # ------------------------------------------------------------------
    L("=" * 78)
    L("B. CLEAN-CORE TOP-FREQUENCY TOKENS")
    L("=" * 78)
    L("")
    tok_counts = load_corpus_token_counts()
    L(f"Total distinct tokens in corpus: {len(tok_counts)}")
    L(f"Total token occurrences:         {sum(tok_counts.values())}")
    L("")

    # Classify each token and keep CLEAN
    clean_tokens: list[tuple[str, int, str]] = []
    strata_counts = Counter()
    for tok, freq in tok_counts.most_common():
        cls, reason = classify_lexeme(tok)
        strata_counts[cls] += 1
        if cls == "CLEAN":
            clean_tokens.append((tok, freq, reason))
    L("Stratum counts (distinct tokens):")
    for cls, n in strata_counts.most_common():
        L(f"  {cls:<14} {n}")
    L("")

    L(f"CLEAN-CORE distinct tokens: {len(clean_tokens)}")
    L("Top-50 CLEAN-CORE by frequency:")
    L("")
    L(f"{'Rank':<5}{'Token':<22}{'Freq':>5}  {'Why CLEAN':<30}")
    L("-" * 78)
    for i, (tok, freq, reason) in enumerate(clean_tokens[:50], 1):
        L(f"{i:<5}{tok:<22}{freq:>5}  {reason:<30}")
    L("")

    # ------------------------------------------------------------------
    # C.  Apply substrate-anchored phonetic rendering + lexicon match
    # ------------------------------------------------------------------
    L("=" * 78)
    L("C. PER-TOKEN PHONETIC RENDERING + LEXICON MATCH")
    L("=" * 78)
    L("")
    L("Render each CLEAN-CORE token in phonetic form (lowercase joined),")
    L("apply attested phonetic-drift rules (j-loss, w-loss, r/l, q-")
    L("labiovelar, vowel-syncope), match against candidate lexicons.")
    L("")
    L("Match strengths: EXACT (full equality after drift) >")
    L("                 NEAR  (consonant-skeleton match, <=1 V diff,")
    L("                        initial C identical)")
    L("")

    match_counts: Counter = Counter()
    per_token_results = []
    n_tested = min(50, len(clean_tokens))
    tested_tokens = clean_tokens[:n_tested]

    for tok, freq, reason in tested_tokens:
        phon = la_to_phonetic(tok)
        cands = apply_drift(phon)
        hits = best_match(tok)
        known = KNOWN_LA.get(tok, "")
        per_token_results.append((tok, freq, phon, cands, hits, known))
        if hits:
            # tally by lexicon name (best hit per token)
            best_lex = hits[0][0]
            match_counts[best_lex] += 1

    # ---- CHANCE-BASELINE CONTROL ----
    # Shuffle every test-token's syllables, run the same matcher, see
    # how many "hits" emerge purely from C-skeleton chance.
    import random as _rnd
    rng = _rnd.Random(20260520)
    n_shuffle_iters = 200
    shuffle_hit_counts = []
    for _ in range(n_shuffle_iters):
        n_hits = 0
        for tok, _f, _r in tested_tokens:
            sylls = word_syllables(tok)
            sylls = [s for s in sylls if not s.startswith("*")]
            if not sylls:
                continue
            rng.shuffle(sylls)
            sh_tok = "-".join(sylls)
            if best_match(sh_tok):
                n_hits += 1
        shuffle_hit_counts.append(n_hits)
    mean_shuffle_hits = sum(shuffle_hit_counts) / n_shuffle_iters
    shuffle_hit_counts.sort()
    p95_shuffle = shuffle_hit_counts[int(0.95 * n_shuffle_iters)]
    p05_shuffle = shuffle_hit_counts[int(0.05 * n_shuffle_iters)]

    for tok, freq, phon, cands, hits, known in per_token_results:
        L(f"--- {tok}  (freq {freq})  ---")
        L(f"   phonetic         : {phon}")
        L(f"   drift candidates : {', '.join(cands[:8])}")
        if known:
            L(f"   KNOWN GLOSS      : {known}")
        if hits:
            for lex_name, lex_word, gloss, strength, src in hits:
                L(f"   [{strength:<5} {lex_name:<10}] {lex_word:<14} {gloss}")
        else:
            L(f"   NO MATCH against any candidate lexicon")
        L("")

    # ------------------------------------------------------------------
    # D.  Tally / aggregate
    # ------------------------------------------------------------------
    L("=" * 78)
    L("D. AGGREGATE TALLY")
    L("=" * 78)
    L("")
    L(f"Total tokens tested      : {n_tested}")
    L(f"Tokens with KNOWN gloss  : "
      f"{sum(1 for _,_,_,_,_,k in per_token_results if k)}")
    L(f"Tokens with ANY hit      : "
      f"{sum(1 for _,_,_,_,h,_ in per_token_results if h)}")
    L(f"Tokens with NO hit       : "
      f"{sum(1 for _,_,_,_,h,_ in per_token_results if not h)}")
    L("")
    L("Best-match per lexicon (one tally per token, by best hit):")
    for lex in ("MYC_ADMIN", "ANATOLIAN", "PRE_GREEK", "SEMITIC"):
        L(f"  {lex:<10}  {match_counts.get(lex, 0)}")
    L("")
    # also count EXACT-only
    exact_counts: Counter = Counter()
    near_counts: Counter = Counter()
    for tok, freq, phon, cands, hits, known in per_token_results:
        for lex_name, lex_word, gloss, strength, src in hits:
            if strength == "EXACT":
                exact_counts[lex_name] += 1
                break
        else:
            for lex_name, lex_word, gloss, strength, src in hits:
                if strength == "NEAR":
                    near_counts[lex_name] += 1
                    break
    L("Strict (EXACT-only) per-lexicon tally:")
    for lex in ("MYC_ADMIN", "ANATOLIAN", "PRE_GREEK", "SEMITIC"):
        L(f"  {lex:<10}  {exact_counts.get(lex, 0)}")
    L("NEAR-only per-lexicon tally:")
    for lex in ("MYC_ADMIN", "ANATOLIAN", "PRE_GREEK", "SEMITIC"):
        L(f"  {lex:<10}  {near_counts.get(lex, 0)}")
    L("")
    L("CHANCE-BASELINE CONTROL  (shuffled syllables, n=200 iterations):")
    L(f"  Observed hits         : "
      f"{sum(1 for _,_,_,_,h,_ in per_token_results if h)} / {n_tested}")
    L(f"  Shuffle-null mean     : {mean_shuffle_hits:.1f} / {n_tested}")
    L(f"  Shuffle-null 5-95 pct : {p05_shuffle} - {p95_shuffle}")
    obs_hits = sum(1 for _,_,_,_,h,_ in per_token_results if h)
    if obs_hits > p95_shuffle:
        L(f"  --> Observed hits ABOVE 95th-pct null  (signal > chance)")
    elif obs_hits < p05_shuffle:
        L(f"  --> Observed hits BELOW 5th-pct null   (worse than chance!)")
    else:
        L(f"  --> Observed hits within null distribution (no signal)")
    L("")

    # ------------------------------------------------------------------
    # E.  Bayesian re-update
    # ------------------------------------------------------------------
    L("=" * 78)
    L("E. BAYESIAN RE-UPDATE OF H_NEO MODAL")
    L("=" * 78)
    L("")
    L("Prior (R58 MIDLINE):")
    for h, p in PRIOR.items():
        L(f"  {h:<12}  {p:.4f}")
    L("")
    posterior = bayesian_update(dict(match_counts), n_tested)
    L("Posterior after R175 admin-token cognate test:")
    for h in PRIOR:
        L(f"  {h:<12}  {posterior[h]:.4f}    (was {PRIOR[h]:.4f}, "
          f"delta {posterior[h] - PRIOR[h]:+.4f})")
    L("")
    modal_h = max(posterior, key=posterior.get)
    L(f"Posterior modal hypothesis: {modal_h} ({posterior[modal_h]:.4f})")
    L("")

    # ------------------------------------------------------------------
    # F.  Verdict
    # ------------------------------------------------------------------
    L("=" * 78)
    L("F. VERDICT")
    L("=" * 78)
    L("")
    any_hit_rate = sum(1 for _,_,_,_,h,_ in per_token_results if h) / n_tested
    exact_total = sum(exact_counts.values())
    L(f"Substrate-anchored sign-value table size : {len(SIGN_TABLE)} signs")
    L(f"  Doubly-anchored (HIGH-A):                {n_high_a}")
    L(f"  Multi-source LB triangulated (HIGH-B):   {n_high_b}")
    L("")
    L(f"CLEAN-CORE tested        : {n_tested} highest-freq tokens")
    L(f"Any-hit rate             : {any_hit_rate:.2%}")
    L(f"EXACT-hit rate           : {exact_total/n_tested:.2%}")
    L(f"No-match rate            : "
      f"{sum(1 for _,_,_,_,h,_ in per_token_results if not h)/n_tested:.2%}")
    L("")
    L("Interpretation:")
    L("- A high any-hit rate against ANATOLIAN would support H_ANATOLIAN.")
    L("- A high any-hit rate against MYC_ADMIN would support an unusual,")
    L("  IE-leaning CLEAN-CORE (against R30/R155/R166 -- a red flag).")
    L("- A high any-hit rate against PRE_GREEK would support H_PREGREEK")
    L("  -- but note R57: word-internal Pre-Greek markers are ABSENT in")
    L("  CLEAN-CORE.  Surface CV-skeleton matches against a typological")
    L("  reference lexicon are weaker evidence than Beekes' 12 markers.")
    L("- A low any-hit rate across all lexicons is the H_NEO prediction:")
    L("  a non-IE, non-Anatolian-IE substrate is expected to NOT match")
    L("  Greek/Anatolian/Pre-Greek admin terms.")
    L("")
    L("HONEST CAVEATS:")
    L("- The candidate lexicons are tiny (~80 entries total).  Any hit")
    L("  rate must be interpreted against an estimated chance baseline")
    L("  of 5-10% for 4-syllable CV-skeleton match to ~80 admin words.")
    L("- The match strengths EXACT/NEAR are heuristic; NEAR is permissive.")
    L("- This is NOT a decipherment.  It's a cognate-test on top-50 ")
    L("  CLEAN-CORE tokens with the substrate-anchored sign values.")
    L("- Bayesian likelihoods use idealised per-lexicon expected match")
    L("  rates calibrated to the H_NEO prediction, not validated against")
    L("  external corpora.")
    L("")
    L("CONCLUSION:")
    obs_hits = sum(1 for _,_,_,_,h,_ in per_token_results if h)
    if obs_hits <= p95_shuffle:
        L(f"  NO-PROGRESS verdict.  Observed hit count ({obs_hits}/{n_tested}")
        L(f"  = {any_hit_rate:.0%}) is within the shuffled-syllables null")
        L(f"  distribution (5-95th pct: {p05_shuffle}-{p95_shuffle}).")
        L("  This is consistent with H_NEO: a non-IE, non-Anatolian-IE")
        L("  substrate is expected to NOT match Greek/Anatolian/Pre-Greek")
        L("  admin terms.  CLEAN-CORE remains effectively opaque even with")
        L("  anchored sign-values.  The 'matches' we see are surface CV-")
        L("  skeleton coincidences that disappear when one controls for")
        L("  syllable-shuffling.")
    elif any_hit_rate < 0.30:
        L(f"  Modest-progress verdict.  Hit count {obs_hits}/{n_tested} above")
        L(f"  shuffled null ({p05_shuffle}-{p95_shuffle}) but absolute rate")
        L(f"  {any_hit_rate:.0%} below decipherment threshold.  Some CLEAN-")
        L("  CORE tokens may be admin loans from contact languages, but the")
        L("  bulk remains opaque.")
    else:
        L(f"  SIGNIFICANT-PROGRESS verdict.  Hit rate {any_hit_rate:.0%}")
        L(f"  exceeds chance baseline ({p05_shuffle}-{p95_shuffle}).")
        L("  Investigate which lexicon dominates and revisit modal hypothesis.")
    L("")
    L("END OF R175")
    L("")

    # Write output
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Lines: {len(lines)}")


if __name__ == "__main__":
    main()
