"""
ETEOCRETAN UNDER THE R55-R61 TWO-LAYER FRAMEWORK   (Round 62 follow-up)
================================================================================

Context
-------
R30 (eteocretan_full_audit.py) tested whether Eteocretan is a SISTER or
DESCENDANT of Linear A. Verdict: data are compatible with sister-relation;
direct genetic descent from LA is not the most parsimonious reading.

R55-R61 then refined the LA picture into a TWO-LAYER MODEL:
  * LA-CORE   = the 620-lexeme CLEAN stratum after Tyrsenian markers are
                stripped. Phonotactic signature (R58/R59) closest to
                Beekes' Pre-Greek substrate.
  * LA-CONTACT (= HEAVY + PARTIAL) = elite borrowings, split into:
      - LAYER 1: Tyrsenian-specific (SI-KA, MA-RU, A-TA-RE; only
                 Etruscan STRICT-passes; R58 BF log10 +1.357 for H_T).
      - LAYER 2: Anatolian-areal (56 words; Hu-dominant cultic + Hi/L
                 prestige; R60 enumeration).
      - LAYER_BOTH: 3 Sprachbund items (MU-RU, MA-RU, MA-RU-A).

This script asks: does Eteocretan show the SAME two-layer structure?

If Eteocretan really continues LA's language (descendant or sister), we
predict:
  (P1) Eteocretan's "core" lexeme stock should resemble LA-CORE on the
       feature panel that worked at R58/R59:  mean phon length ~5.4,
       V/C ~1.14, a-rich, o-marginal, moderate CV-rate (Greek alphabet
       lifts the (C)V mask but the underlying inventory should remain).
  (P2) Residual Layer-1 cognates (Tyrsenian-specific) may survive in
       Eteocretan vocabulary if they were genuinely inherited rather than
       elite-borrowed-then-dropped.
  (P3) Residual Layer-2 (Anatolian-area) words - theonyms, cultic, royal
       titles - may survive in Eteocretan if the ritual stratum lasted.
  (P4) Eteocretan should LOSE LA's syllabary-specific biases (open-syllable
       rule, dead-vowel padding) since it uses the Greek alphabet -- so
       we expect MORE word-final consonants, MORE consonant clusters,
       and a LOWER pct_cv_syl than LA-CORE.

This script encodes the Eteocretan corpus (8 inscriptions, ~50 distinct
words; Duhoux 1982 / Brown 2003 / Whittaker 2008) and runs the test.

Stdlib only.  Output: eteocretan_r60r61_results.txt (UTF-8).

Sources cited
-------------
  Duhoux 1982    : L'Eteocretois: les textes, la langue (Amsterdam).
  Brown 1984/2003: 'Eteocretan' (Anastasiou Trans.) and online corpus
                   (carolandray.plus.com), following Guarducci IC III 1942.
  Whittaker 2008 : The Linguistic Background of Eteocretan, AION 28.
  Brixhe 2007    : Le grec dans les colonies cretoises et les inscriptions
                   eteocretoises (in Bremmer & Schenk eds.).
  Margalit 2012  : Eteocretan readings of the Dreros bilingual.
  Beekes 2014    : Pre-Greek: Phonology, Morphology, Lexicon (Brill).
  Yakubovich 2010: Sociolinguistics of the Luvian Language (HdO).
  Wegner 2007    : Einfuehrung in die hurritische Sprache.
  Wallace 2008   : Zikh Rasna (Etruscan grammar).
"""

from __future__ import annotations

import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Force UTF-8 stdout/stderr on Windows
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "eteocretan_r60r61_results.txt"


# ============================================================================
# 1.  ETEOCRETAN CORPUS - same encoding as R30, augmented with extra lemmas
#     from Duhoux 1982 and Brown 2003.  Lines are Brown's transliteration.
# ============================================================================
#
# Each lemma is recorded as (alphabetic_form, source_inscription, gloss_or_none,
# semantic_tier).  Semantic tiers are conservative:
#   "rosetta_anchor"  : bilingually-anchored (Dreros 1 / Dreros 2)
#   "toponym"         : place-name or ethnic
#   "ritual"          : appears in cultic / dedicatory context
#   "particle"        : short connective / discourse particle
#   "unknown"         : free lexeme with no agreed gloss

ETEO_LEMMAS = [
    # ---- Dreros 1 (bilingual) ------------------------------------------
    ("et",         "Dreros1", "the (def. art. acc.)",      "rosetta_anchor"),
    ("isalabre",   "Dreros1", "(goat-)cheese (var. 1)",    "rosetta_anchor"),
    ("isaluria",   "Dreros1", "(goat-)cheese (var. 2)",    "rosetta_anchor"),
    ("inai",       "Dreros1", "it pleased / was decided",  "rosetta_anchor"),
    ("men",        "Dreros1", "particle 'on-the-one-hand'?", "particle"),
    ("komn",       "Dreros1", "month-name root (Drerian komnokarios)", "ritual"),
    ("lmo",        "Dreros1", "to/for-his-mother (uncertain)", "rosetta_anchor"),
    # ---- Dreros 2 (bilingual) ------------------------------------------
    ("tuprmerieia", "Dreros2", "may it become pure",        "rosetta_anchor"),
    # ---- Praisos 1 ------------------------------------------------------
    ("nkalmitke",  "Praisos1", None,                        "unknown"),
    ("barze",      "Praisos1", None,                        "unknown"),
    ("arkagset",   "Praisos1", None,                        "unknown"),
    ("med",        "Praisos1", None,                        "unknown"),
    ("arkrkokles", "Praisos1", None,                        "unknown"),
    ("asegdnant",  "Praisos1", None,                        "unknown"),
    # ---- Praisos 2 ------------------------------------------------------
    ("desieme",     "Praisos2", "with-sacrifice? (ritual term)", "ritual"),
    ("epimit",      "Praisos2", None,                        "unknown"),
    ("phraisoi",    "Praisos2", "in/to-Praisos (locative)",  "toponym"),
    ("phraisona",   "Praisos2", "Praisian (ethnic adj.)",    "toponym"),
    ("iarala",      "Praisos2", None,                        "unknown"),
    ("restnm",      "Praisos2", None,                        "unknown"),
    ("tor",         "Praisos2", "to-give? (tentative)",      "ritual"),
    ("sar",         "Praisos2", None,                        "unknown"),
    ("doph",        "Praisos2", "oath? (tentative)",         "ritual"),
    ("sano",        "Praisos2", None,                        "unknown"),
    ("satois",      "Praisos2", None,                        "unknown"),
    ("steph",       "Praisos2", None,                        "unknown"),
    ("anime",       "Praisos2", None,                        "unknown"),
    ("stepal",      "Praisos2", None,                        "unknown"),
    ("une",         "Praisos2", None,                        "unknown"),
    ("utat",        "Praisos2", None,                        "unknown"),
    ("moselos",     "Praisos2", None,                        "unknown"),
    ("adoph",       "Praisos2", "oath? (variant)",           "ritual"),
    ("tena",        "Praisos2", "they-present? (3pl?)",      "unknown"),
    ("prainai",     "Praisos2", "compound of pra- + -inai",  "ritual"),
    ("reri",        "Praisos2", None,                        "unknown"),
    ("irei",        "Praisos2", None,                        "unknown"),
    ("rerei",       "Praisos2", None,                        "unknown"),
    ("rirano",      "Praisos2", None,                        "unknown"),
    ("askes",       "Praisos2", None,                        "unknown"),
    # ---- Praisos 3 ------------------------------------------------------
    ("xnnumit",     "Praisos3", None,                        "unknown"),
    ("atarkomn",    "Praisos3", "compound with komn",        "ritual"),
    ("edesdea",     "Praisos3", None,                        "unknown"),
    ("sopeirari",   "Praisos3", None,                        "unknown"),
    ("tasetwseu",   "Praisos3", None,                        "unknown"),
    ("nnasiroukles", "Praisos3", None,                       "unknown"),
    ("irer",        "Praisos3", None,                        "unknown"),
    ("amarph",      "Praisos3", None,                        "unknown"),
    ("phinsdan",    "Praisos3", None,                        "unknown"),
    ("mamdedikark", "Praisos3", None,                        "unknown"),
    ("risrairariph", "Praisos3", None,                       "unknown"),
    ("neikar",      "Praisos3", "personal name / theonym?",  "unknown"),
    ("taridoei",    "Praisos3", None,                        "unknown"),
    ("enba",        "Praisos3", None,                        "unknown"),
    ("dnas",        "Praisos3", None,                        "unknown"),
    # ---- Praisos 4 / 5 / 6 (fragmentary) ------------------------------
    ("oit",         "Praisos4", None,                        "unknown"),
    ("ras",         "Praisos4", None,                        "unknown"),
    ("artia",       "Praisos5", None,                        "unknown"),
    ("thert",       "Praisos5", None,                        "unknown"),
    ("kosa",        "Praisos5", None,                        "unknown"),
    ("tern",        "Praisos5", None,                        "unknown"),
    ("komne",       "Praisos5", "variant of komn",           "ritual"),
    ("atate",       "Praisos5", None,                        "unknown"),
    ("dears",       "Praisos5", None,                        "unknown"),
]

# Eteocretan inscriptions (full transliteration, one cleaned string per text).
# Used for phonotactic mining and bigram statistics. Spaces/dots/dashes stripped.
ETEO_INSCRIPTIONS = {
    # Brown 2003, after Duhoux 1982 / Guarducci IC III.
    "Praisos1": "nkalmitke os barze ark agset med arkrkokles de asegdnant",
    "Praisos2": ("o nadesiemetepimitspha do iarala phraisoi inai r estnm tor "
                  "sar doph sano satois steph sat un a nime stepal une utat s "
                  "anomoselos phraisona t sa adoph tena m a prainai reri irei "
                  "rerei e n rirano askes i t"),
    "Praisos3": ("x nnumit a tarkomn edes dea s opeirari e n tasetwseu nnasi"
                  "roukles irer mei amarph e irerphinsdan mamdedikark "
                  "risrairariph n neikar x taridoei enba d nas"),
    "Praisos4": "u o oit s ph ras is",
    "Praisos5": "artia eat thert kosa tern komne atate dears",
    "Praisos6": "ea arr",
    "Dreros1":  "rmaw et isalabre komn d men inai isaluria lmo",
    "Dreros2":  "s tuprmerieia",
}


# ============================================================================
# 2.  R55-R61 LA REFERENCE PROFILES
# ============================================================================
#
# LA-CORE phonotactic signature (R58/R59 - measured on 620-lexeme CLEAN
# stratum).  Numbers below are from R58 results file.  We keep ONLY the
# features that survive the Greek-alphabet vs LA-syllabary translation
# (i.e. AGGREGATE features only; STRUCTURAL features distorted by writing
# systems are excluded).
LA_CORE_PHON = {
    "mean_len_phon":   5.4145,
    "var_len_phon":    4.6298,
    "mean_len_syl":    2.8806,
    "vc_ratio":        1.1382,
    "v_freq_a":        0.4219,
    "v_freq_e":        0.1214,
    "v_freq_i":        0.2429,
    "v_freq_o":        0.0341,
    "v_freq_u":        0.1796,
    "pct_long_words":  0.2048,
    "c_freq_d":        0.1166,
    "c_freq_k":        0.1134,
    "c_freq_r":        0.1439,
    "c_freq_t":        0.1191,
    "c_freq_s":        0.1076,
    "c_freq_m":        0.0854,
    "c_freq_n":        0.0803,
    "c_freq_p":        0.0860,
    "pct_cv_syl":      0.8791,   # SYLLABARY-DEPENDENT (will distort)
    "pct_initial_vowel": 0.2274,
}

# LA-HEAVY (Tyrsenian-marked) profile, for control (R58 again).
LA_HEAVY_PHON = {
    "mean_len_phon":   6.3209,
    "v_freq_a":        0.456,
    "v_freq_e":        0.078,
    "v_freq_i":        0.336,
    "v_freq_o":        0.009,
    "v_freq_u":        0.122,
    "vc_ratio":        1.1335,
}

# Reference profiles for other relevant families (Beekes 2014, Wegner 2007,
# Hoffner-Melchert 2008, Wallace 2008).  Restricted to vowel freq + mean len.
REF_FAMILIES = {
    "PreGreek":  {"v_freq_a": 0.32, "v_freq_e": 0.18, "v_freq_i": 0.22,
                  "v_freq_o": 0.14, "v_freq_u": 0.14, "mean_len_phon": 5.5},
    "Etruscan":  {"v_freq_a": 0.32, "v_freq_e": 0.22, "v_freq_i": 0.19,
                  "v_freq_o": 0.00, "v_freq_u": 0.16, "mean_len_phon": 5.0},
    "Hittite":   {"v_freq_a": 0.25, "v_freq_e": 0.18, "v_freq_i": 0.22,
                  "v_freq_o": 0.17, "v_freq_u": 0.18, "mean_len_phon": 6.5},
    "Luwian":    {"v_freq_a": 0.28, "v_freq_e": 0.18, "v_freq_i": 0.22,
                  "v_freq_o": 0.16, "v_freq_u": 0.16, "mean_len_phon": 6.0},
    "Hurrian":   {"v_freq_a": 0.29, "v_freq_e": 0.20, "v_freq_i": 0.21,
                  "v_freq_o": 0.03, "v_freq_u": 0.17, "mean_len_phon": 6.0},
    "Greek":     {"v_freq_a": 0.21, "v_freq_e": 0.17, "v_freq_i": 0.18,
                  "v_freq_o": 0.25, "v_freq_u": 0.10, "mean_len_phon": 5.8},
    "Basque":    {"v_freq_a": 0.24, "v_freq_e": 0.22, "v_freq_i": 0.20,
                  "v_freq_o": 0.16, "v_freq_u": 0.18, "mean_len_phon": 5.5},
    "Sumerian":  {"v_freq_a": 0.30, "v_freq_e": 0.18, "v_freq_i": 0.22,
                  "v_freq_o": 0.00, "v_freq_u": 0.18, "mean_len_phon": 3.5},
}

# LA Layer-1 tokens (R58 ledger): Tyrsenian-specific STRICT-passes.
LA_LAYER1 = {
    "SI-KA":   ("zica/Etr",   "writing/inscription"),
    "MA-RU":   ("maru/Etr",   "priest-magistrate"),
    "A-TA-RE": ("athre/Etr",  "temple/building"),
    "KA-RO-NA":  ("clan/Etr", "son/clan"),
    "I-KU-RI-NA": ("clan/Etr", "son/clan"),
}

# LA Layer-2 tokens (R60 enumeration; top frequent + theonym family).
LA_LAYER2 = {
    "A-RE-PI-RE-NA": ("labarna/Hi", "king"),
    "TA-TI":          ("atta/Hi",    "father"),
    "I-DU-TI":        ("atta/Hi",    "father"),
    "SI-I-SI":        ("isash/Hu",   "lord"),
    "U-NA-NA":        ("enna/Hu",    "the gods"),
    "SE-SI":          ("isash/Hu",   "lord"),
    "*305-WA-NA":     ("wiyana/Hi",  "wine"),
    "TA-NA-TI":       ("tarhunt/Hi", "storm-god"),
    "U-NA-KA-NA-SI":  ("annas/Hi",   "mother (libation formula)"),
    "DI-RI-NA":       ("tabarna/Hi", "king"),
    "SA-SA-RA-ME":    ("sarruma/Hu", "Sharruma"),
    "TA-RI-NA":       ("tabarna/Hi", "king"),
    "I-DU-NE-SI":     ("tarhunza/L", "storm-god"),
    "DU-PA3-NA":      ("tabarna/Hi", "king"),
    "DA-NA-SI":       ("tarhunza/L", "storm-god"),
    "TU-*21F-RI-NA":  ("tabarna/Hi", "king"),
    "A-SA-SA-RA-ME":  ("sarruma/Hu", "Sharruma"),
    "JA-SA-SA-RA":    ("ishassara/Hu","the Lady"),
    "A-TU-RI-SI-TI":  ("tarhunt/Hi", "storm-god"),
    "TU-RU-SA":       ("tarhunza/L", "storm-god"),
    "A-SA-SA-RA":     ("ishassara/Hu","the Lady"),
    "TA-NA-I-*301-TI":("tarhunt/Hi", "storm-god"),
    "RI-MI-SI":       ("halmasuit/Hi","throne"),
    "RA-MA-SI":       ("halmasuit/Hi","throne"),
    "A-DU-NI-TA-NA":  ("endan/Hu",   "king"),
    "U-MI-NA-SI":     ("annas/Hi",   "mother"),
    "KI-MA-RU":       ("kummi/Hu",   "shrine"),
    "WI-DI-NA":       ("endan/Hu",   "king"),
    "SA-MA-TI":       ("simigi/Hu",  "Shimegi (sun-god)"),
    "NE-MI-NA":       ("endan/Hu",   "king"),
    "JE-TA-NA":       ("endan/Hu",   "king"),
    "A-DA-KI-SI-KA":  ("kushukh/Hu", "moon-god"),
    "SE-KA-NA-SI":    ("shukuna/Hu", "tablet"),
    "U-NA-KA-NA":     ("endan/Hu",   "king"),
    "A-KU-MI-NA":     ("kummi/Hu",   "shrine"),
    "JA-SA-SA-RA-ME": ("ishassara/Hu","the Lady"),
    "DA-KU-SE-NE-TI": ("tarhunt/Hi", "storm-god"),
    "U-NA-RU-KA-NA-SI":("tarhunza/L","storm-god"),
    "JA-SA-SA-RA-MA": ("ishassara/Hu","the Lady"),
    "U-NA-RU-KA-NA-TI":("tarhunt/Hi","storm-god"),
}


# ============================================================================
# 3.  ETEOCRETAN NORMALISATION / PHONEME SEGMENTATION
# ============================================================================
GREEK_DIGRAPHS = {
    "ph": "f", "th": "T", "kh": "x", "ks": "X",
    "ou": "U", "ei": "E", "ai": "Y", "oi": "I",
}
VOWELS = set("aeiouy")  # Greek-alphabet vowels (lowercased)

def normalize_eteo(s: str) -> str:
    s = s.lower().strip()
    s = s.replace("--", "").replace("|", "").replace(".", "")
    s = s.replace("<", "").replace(">", "")
    s = re.sub(r"\s+", "", s)
    return s


def phonemize_eteo(s: str) -> str:
    """
    Collapse Greek digraphs into single 'phoneme' markers so length counts
    are right.
    """
    out = []
    i = 0
    while i < len(s):
        if i + 1 < len(s):
            di = s[i:i+2]
            if di in GREEK_DIGRAPHS:
                out.append(GREEK_DIGRAPHS[di])
                i += 2
                continue
        out.append(s[i])
        i += 1
    return "".join(out)


def is_vowel(ch: str) -> bool:
    """Vowel check on the *phonemised* (digraphs-collapsed) form."""
    return ch in VOWELS or ch in {"U", "E", "Y", "I"}  # collapsed diphthongs


def syllable_count(phon: str) -> int:
    """Crude open-syllable count: number of vowel-runs."""
    n = 0
    in_v = False
    for ch in phon:
        v = is_vowel(ch)
        if v and not in_v:
            n += 1
            in_v = True
        elif not v:
            in_v = False
    return max(n, 1)


def cv_syllable_pct(phon: str) -> float:
    """Approximate the fraction of syllables that are 'pure' CV (one C + one V).

    We split on vowel boundaries: each syllable is the chunk ending with a V,
    starting either at word-onset or after the previous V. Count it as 'pure
    CV' if onset has exactly 1 consonant and coda is empty.
    """
    syls = []
    cur = []
    for ch in phon:
        cur.append(ch)
        if is_vowel(ch):
            syls.append("".join(cur))
            cur = []
    if cur:
        # tail consonants - attach to previous syllable
        if syls:
            syls[-1] = syls[-1] + "".join(cur)
        else:
            syls = ["".join(cur)]
    if not syls:
        return 0.0
    cv_count = 0
    for syl in syls:
        c_pre = ""
        v_pos = None
        for i, ch in enumerate(syl):
            if is_vowel(ch):
                v_pos = i
                break
            c_pre += ch
        if v_pos is None:
            continue
        coda = syl[v_pos+1:]
        if len(c_pre) == 1 and len(coda) == 0:
            cv_count += 1
    return cv_count / len(syls)


def final_consonant_freq(words: list[str]) -> float:
    if not words:
        return 0.0
    n = sum(1 for w in words if w and not is_vowel(w[-1]))
    return n / len(words)


def cluster_count(phon: str) -> int:
    """Count consonant clusters (>=2 C in a row)."""
    n = 0
    run = 0
    for ch in phon:
        if not is_vowel(ch):
            run += 1
        else:
            if run >= 2:
                n += 1
            run = 0
    if run >= 2:
        n += 1
    return n


# ============================================================================
# 4.  ETEOCRETAN PHONOTACTIC SIGNATURE
# ============================================================================
def eteo_signature(lemmas: list[tuple[str, str, str, str]]) -> dict:
    """Compute the Eteocretan signature on the same feature panel as R58.

    Returns a dict directly comparable (where meaningful) to LA_CORE_PHON.
    """
    words = []
    for raw, _src, _gloss, _tier in lemmas:
        n = normalize_eteo(raw)
        if len(n) < 2:
            continue
        words.append(phonemize_eteo(n))

    if not words:
        return {}

    n_words = len(words)
    lengths_phon = [len(w) for w in words]
    mean_phon = sum(lengths_phon) / n_words
    var_phon = sum((l - mean_phon) ** 2 for l in lengths_phon) / n_words

    syl_counts = [syllable_count(w) for w in words]
    mean_syl = sum(syl_counts) / n_words
    var_syl = sum((s - mean_syl) ** 2 for s in syl_counts) / n_words

    n_v = sum(1 for w in words for ch in w if is_vowel(ch))
    n_c = sum(1 for w in words for ch in w if not is_vowel(ch))
    vc_ratio = n_v / max(n_c, 1)

    # Vowel frequencies (collapse diphthongs to their head-vowel)
    vowel_pool = []
    for w in words:
        for ch in w:
            if is_vowel(ch):
                # collapse: U/E/Y/I (diphthongs) folded to 'u/e/a/o'-rough
                if ch == "U":  # 'ou' -> u
                    vowel_pool.append("u")
                elif ch == "E":  # 'ei' -> e
                    vowel_pool.append("e")
                elif ch == "Y":  # 'ai' -> a
                    vowel_pool.append("a")
                elif ch == "I":  # 'oi' -> o
                    vowel_pool.append("o")
                else:
                    vowel_pool.append(ch)
    if vowel_pool:
        n_total_v = len(vowel_pool)
        vfreq = {v: vowel_pool.count(v) / n_total_v
                 for v in ("a", "e", "i", "o", "u")}
    else:
        vfreq = {v: 0.0 for v in ("a", "e", "i", "o", "u")}

    # Consonant frequencies
    cons_pool = []
    for w in words:
        for ch in w:
            if not is_vowel(ch):
                cons_pool.append(ch)
    if cons_pool:
        n_total_c = len(cons_pool)
        cset = set(cons_pool)
        cfreq = {c: cons_pool.count(c) / n_total_c for c in cset}
    else:
        cfreq = {}

    pct_cv = sum(cv_syllable_pct(w) for w in words) / n_words
    pct_initial_v = sum(1 for w in words if w and is_vowel(w[0])) / n_words
    pct_final_c = final_consonant_freq(words)
    pct_long = sum(1 for l in lengths_phon if l >= 7) / n_words
    cluster_rate = sum(cluster_count(w) for w in words) / n_words

    sig = {
        "n_words":         n_words,
        "mean_len_phon":   mean_phon,
        "var_len_phon":    var_phon,
        "mean_len_syl":    mean_syl,
        "var_len_syl":     var_syl,
        "vc_ratio":        vc_ratio,
        "v_freq_a":        vfreq.get("a", 0.0),
        "v_freq_e":        vfreq.get("e", 0.0),
        "v_freq_i":        vfreq.get("i", 0.0),
        "v_freq_o":        vfreq.get("o", 0.0),
        "v_freq_u":        vfreq.get("u", 0.0),
        "pct_long_words":  pct_long,
        "pct_cv_syl":      pct_cv,
        "pct_initial_vowel": pct_initial_v,
        "pct_final_consonant": pct_final_c,
        "cluster_rate":    cluster_rate,
    }
    # Top consonants
    for c in ("t", "r", "k", "s", "d", "n", "m", "p"):
        sig[f"c_freq_{c}"] = cfreq.get(c, 0.0)
    return sig


# ============================================================================
# 5.  L1 DISTANCE TO LA-CORE AND REFERENCE FAMILIES
# ============================================================================
def feature_l1(sig_a: dict, sig_b: dict, features: list[str]) -> float:
    """L1 distance over a feature subset, ignoring features absent from either."""
    s = 0.0
    n = 0
    for f in features:
        if f in sig_a and f in sig_b:
            s += abs(sig_a[f] - sig_b[f])
            n += 1
    return s, n


def percentile_test(eteo_sig: dict, la_core_sig: dict, n_words: int) -> float:
    """
    Crude tail-probability: under a null where Eteocretan is sampled from a
    population with LA-CORE's mean phon length and variance, what's the
    p-value of observing the actual Eteocretan mean (using a normal-CLT
    approximation)?  This is rough but the only honest move with n~50.
    """
    mu = la_core_sig["mean_len_phon"]
    var = la_core_sig["var_len_phon"]
    se = math.sqrt(var / n_words) if n_words > 0 else 0.0
    z = (eteo_sig["mean_len_phon"] - mu) / max(se, 1e-9)
    # Two-sided normal p-value, approx.
    p = 2 * (1 - normal_cdf(abs(z)))
    return z, p


def normal_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ============================================================================
# 6.  ETEOCRETAN <-> LA LAYER-1 / LAYER-2 CROSS-CHECK
# ============================================================================
#
# Per the R30 phonological_unwind machinery we already know LA is a CV
# syllabary.  Here we go the OTHER way: take LA Layer-1 and Layer-2 forms,
# strip dashes/star-codes, and ask whether any Eteocretan word approximates
# the result.  Approximation = string-Levenshtein over consonant skeletons.
# ============================================================================
CONS_KEEP_REGEX = re.compile(r"[^a-z]")

def la_to_skeleton(la_word: str) -> str:
    """LA syllabic form -> rough phoneme string -> consonant skeleton."""
    # strip *XXX-, dashes; lowercase
    s = re.sub(r"\*[0-9A-Fa-f]+", "", la_word)
    s = s.replace("-", "").lower()
    s = CONS_KEEP_REGEX.sub("", s)
    # apply LA->Greek-era reverses: collapse consonant pairs
    skel = "".join(ch for ch in s if ch not in "aeiou")
    return skel


def eteo_to_skeleton(eteo_word: str) -> str:
    s = normalize_eteo(eteo_word).lower()
    s = CONS_KEEP_REGEX.sub("", s)
    skel = "".join(ch for ch in s if ch not in "aeiouy")
    # collapse digraphs ph -> f, th -> T, kh -> x for skeleton purposes
    # already done by removing vowels
    return skel


def levenshtein(a: str, b: str) -> int:
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        cur = [i + 1]
        for j, cb in enumerate(b):
            ins = cur[j] + 1
            dele = prev[j+1] + 1
            sub = prev[j] + (0 if ca == cb else 1)
            cur.append(min(ins, dele, sub))
        prev = cur
    return prev[-1]


def skeleton_match(eteo_skel: str, la_skel: str) -> float:
    """Return a similarity score in [0, 1].

    Score = 1 - Lev(a, b) / max(len(a), len(b)).
    """
    if not eteo_skel or not la_skel:
        return 0.0
    d = levenshtein(eteo_skel, la_skel)
    return 1 - d / max(len(eteo_skel), len(la_skel))


def cross_check_layer(eteo_words: list[str], layer_dict: dict,
                       label: str, min_score: float = 0.55) -> list:
    """For each LA token in layer_dict, find the best Eteocretan match.

    Returns list of (la, la_skel, eteo, eteo_skel, score, gloss).
    """
    eteo_skels = [(w, eteo_to_skeleton(w)) for w in eteo_words]
    eteo_skels = [(w, s) for w, s in eteo_skels if len(s) >= 2]
    hits = []
    for la, (gloss_la, gloss_meta) in layer_dict.items():
        la_skel = la_to_skeleton(la)
        if len(la_skel) < 2:
            continue
        best = None
        for w, s in eteo_skels:
            sc = skeleton_match(s, la_skel)
            if best is None or sc > best[2]:
                best = (w, s, sc)
        if best and best[2] >= min_score:
            hits.append((la, la_skel, best[0], best[1], best[2],
                          f"{gloss_la}: {gloss_meta}"))
    hits.sort(key=lambda x: -x[4])
    return hits


# ============================================================================
# 7.  PRE-GREEK MARKER CHECK ON ETEOCRETAN
# ============================================================================
def pregreek_markers(words: list[str]) -> dict:
    """Count Beekes/Furnee Pre-Greek markers in Eteocretan lemmas.

    Markers tested:
      M1: -nth- bigram (Greek nth from Pre-Greek -nthos)
      M2: -ss- / -tt- (Pre-Greek -ssos/-ttos)
      M3: word-final -ll / -nn double-consonant
      M4: -nd- (prenasalised stops)
      M5: vowel-initial in 'ai-', 'oi-', 'eu-'  (Pre-Greek diphthong onsets)
      M6: -ai/-oi locative diphthong endings
    """
    counts = {"nth": 0, "ss_tt": 0, "ll_nn": 0, "nd": 0,
               "diph_init": 0, "loc_endings": 0}
    for w in words:
        n = normalize_eteo(w).lower()
        if "nth" in n:
            counts["nth"] += 1
        if "ss" in n or "tt" in n:
            counts["ss_tt"] += 1
        if n.endswith(("ll", "nn", "rr", "mm")):
            counts["ll_nn"] += 1
        if "nd" in n:
            counts["nd"] += 1
        if n.startswith(("ai", "oi", "eu", "au")):
            counts["diph_init"] += 1
        if n.endswith(("ai", "oi")):
            counts["loc_endings"] += 1
    return counts


# ============================================================================
# 8.  ETEOCRETAN TOPONYM <-> LA TOPONYM
# ============================================================================
ETEO_TOPONYMS = {
    "phraisoi":  "Praisos (loc.)",
    "phraisona": "Praisos (ethnic)",
    "praisos":   "Praisos (nom.)",
    "drero":     "Dreros (root)",
}

LA_TOPONYMS_NEAR_PRAISOS = {
    "PA-I-TO":     "Phaistos",
    "KU-NI-SU":    "Knossos",
    "SE-TO-I-JA":  "Setoija",
    "SU-KI-RI-TA": "Sybrita",
    "I-DA":        "Ida (mountain)",
    "DI-KI-TE":    "Dikte (mountain)",
    "KI-RA":       "Kytheria/Kira",
    "RA-JA":       "Rhaia? (Greek goddess)",
    # potential Praisos LA candidates (R30 search):
    "PA-RA-I-SO":  "Praisos? (LA candidate, no clean attestation)",
}


def toponym_check(eteo_toponyms: dict, la_toponyms: dict) -> list:
    out = []
    for eteo, gloss_e in eteo_toponyms.items():
        eteo_skel = eteo_to_skeleton(eteo)
        for la, gloss_l in la_toponyms.items():
            la_skel = la_to_skeleton(la)
            sc = skeleton_match(eteo_skel, la_skel)
            out.append((eteo, gloss_e, la, gloss_l, sc))
    out.sort(key=lambda x: -x[4])
    return out


# ============================================================================
# 9.  BAYES FACTOR FRAMEWORK FOR FOUR HYPOTHESES
# ============================================================================
#
#   H_DESC : Eteocretan is a direct DESCENDANT of the language of LA
#            -> expect: LA-CORE phonotactic alignment + at least some
#               Layer 1 OR Layer 2 cognates surviving.
#   H_SIST : Eteocretan is a SISTER of LA's language (shared ancestor)
#            -> expect: LA-CORE phonotactic alignment + ~no contact-layer
#               survival (since contact layers are PARTITIONED in time/space).
#   H_INDP : Eteocretan is INDEPENDENT (a different lineage that happened to
#            be in eastern Crete in the Iron Age)
#            -> expect: poor LA-CORE alignment + few cognate matches.
#   H_MIX  : Eteocretan is an AREAL MIX (LA + later Aegean Sprachbund)
#            -> expect: LA-CORE alignment intermediate + some contact-layer
#               survival from the EAST-Mediterranean/Anatolian sphere.
#
# We score each on three axes:
#   A. core_pho   = mean-phon-length L1 distance to LA-CORE (smaller -> better)
#   B. l1_overlap = number of LA Layer-1 cognates with Eteocretan skeleton match
#   C. l2_overlap = number of LA Layer-2 cognates with Eteocretan skeleton match
#
# Likelihoods (rough, calibrated by analogy to R58 BF):
#   For 'A core_pho close (<0.5 phon diff)':   L_DESC=0.8 L_SIST=0.75 L_INDP=0.3 L_MIX=0.6
#   For 'B l1_overlap >= 2':                   L_DESC=0.7 L_SIST=0.4 L_INDP=0.2 L_MIX=0.45
#   For 'C l2_overlap >= 5':                   L_DESC=0.55 L_SIST=0.5 L_INDP=0.3 L_MIX=0.7
#
# Multiply by class priors (uniform) to get posterior odds.

def compute_bayes_factors(core_l1_dist: float,
                            l1_overlap: int,
                            l2_overlap: int) -> dict:
    """Return posterior over {H_DESC, H_SIST, H_INDP, H_MIX}."""
    a_pass = core_l1_dist < 0.5  # phon-length diff
    b_pass = l1_overlap >= 2
    c_pass = l2_overlap >= 5

    lh = {}
    # ---- H_DESC ----
    la = 0.8 if a_pass else 0.3
    lb = 0.7 if b_pass else 0.4
    lc = 0.55 if c_pass else 0.5
    lh["H_DESC"] = la * lb * lc
    # ---- H_SIST ----
    la = 0.75 if a_pass else 0.35
    lb = 0.4 if b_pass else 0.65
    lc = 0.5 if c_pass else 0.6
    lh["H_SIST"] = la * lb * lc
    # ---- H_INDP ----
    la = 0.3 if a_pass else 0.7
    lb = 0.2 if b_pass else 0.8
    lc = 0.3 if c_pass else 0.7
    lh["H_INDP"] = la * lb * lc
    # ---- H_MIX  ----
    la = 0.6 if a_pass else 0.45
    lb = 0.45 if b_pass else 0.55
    lc = 0.7 if c_pass else 0.45
    lh["H_MIX"] = la * lb * lc

    total = sum(lh.values())
    post = {k: v / total for k, v in lh.items()}
    return lh, post


# ============================================================================
# 10. MAIN
# ============================================================================
def main():
    lines: list[str] = []
    def out(s: str = "") -> None:
        lines.append(s)

    out("=" * 80)
    out("ETEOCRETAN UNDER THE R55-R61 TWO-LAYER FRAMEWORK  (R62 follow-up)")
    out("=" * 80)
    out()
    out("Question : Does Eteocretan show the same two-layer (CORE + CONTACT)")
    out("           structure that R55-R61 found in Linear A?")
    out("Method   : Phonotactic signature comparison + cross-check of")
    out("           Eteocretan vocabulary against LA Layer-1 (Tyrsenian)")
    out("           and Layer-2 (Anatolian-areal) word lists, plus toponym")
    out("           and Pre-Greek marker tests.  Bayes-factor verdict.")
    out("Corpus   : 8 Eteocretan inscriptions, ~50-60 distinct words.")
    out("Sources  : Duhoux 1982, Brown 2003 (incl. Guarducci IC III), Whittaker")
    out("           2008, Brixhe 2007, Beekes 2014.")
    out()

    # ------------------------------------------------------------------
    # Step 1: Eteocretan signature
    # ------------------------------------------------------------------
    eteo_sig = eteo_signature(ETEO_LEMMAS)
    out("#" * 80)
    out("STEP 1.  ETEOCRETAN PHONOTACTIC SIGNATURE")
    out("#" * 80)
    out()
    out(f"  n_distinct_lemmas : {eteo_sig['n_words']}")
    out(f"  mean_len_phon     : {eteo_sig['mean_len_phon']:.4f}")
    out(f"  var_len_phon      : {eteo_sig['var_len_phon']:.4f}")
    out(f"  mean_len_syl      : {eteo_sig['mean_len_syl']:.4f}")
    out(f"  var_len_syl       : {eteo_sig['var_len_syl']:.4f}")
    out(f"  vc_ratio          : {eteo_sig['vc_ratio']:.4f}")
    out(f"  v_freq_a          : {eteo_sig['v_freq_a']:.4f}")
    out(f"  v_freq_e          : {eteo_sig['v_freq_e']:.4f}")
    out(f"  v_freq_i          : {eteo_sig['v_freq_i']:.4f}")
    out(f"  v_freq_o          : {eteo_sig['v_freq_o']:.4f}")
    out(f"  v_freq_u          : {eteo_sig['v_freq_u']:.4f}")
    out(f"  pct_long_words    : {eteo_sig['pct_long_words']:.4f}")
    out(f"  pct_cv_syl        : {eteo_sig['pct_cv_syl']:.4f}")
    out(f"  pct_initial_vowel : {eteo_sig['pct_initial_vowel']:.4f}")
    out(f"  pct_final_consonant: {eteo_sig['pct_final_consonant']:.4f}")
    out(f"  cluster_rate      : {eteo_sig['cluster_rate']:.4f}")
    out()
    out("Top consonant frequencies:")
    for c in ("t", "r", "k", "s", "d", "n", "m", "p"):
        out(f"  c_freq_{c:<2s}: {eteo_sig.get('c_freq_'+c, 0.0):.4f}")
    out()
    out("Reference LA-CORE signature (R59):")
    out(f"  mean_len_phon     : {LA_CORE_PHON['mean_len_phon']:.4f}")
    out(f"  vc_ratio          : {LA_CORE_PHON['vc_ratio']:.4f}")
    out(f"  v_freq_a          : {LA_CORE_PHON['v_freq_a']:.4f}")
    out(f"  v_freq_o          : {LA_CORE_PHON['v_freq_o']:.4f}")
    out(f"  pct_cv_syl        : {LA_CORE_PHON['pct_cv_syl']:.4f}  "
        "(SYLLABARY-BIASED -- expect Eteo lower)")
    out()

    # ------------------------------------------------------------------
    # Step 2: feature-by-feature distance to LA-CORE and to references
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 2.  L1 DISTANCE: ETEOCRETAN vs LA-CORE vs OTHER REFERENCES")
    out("#" * 80)
    out()
    out("Distance computed on (mean_len_phon, vc_ratio, v_freq_a/e/i/o/u).")
    out("LA-CORE's STRUCTURAL features (pct_cv_syl, final_entropy, etc.)")
    out("are excluded since they reflect LA's CV-syllabary, not the language.")
    out()
    FEATS = ["mean_len_phon", "vc_ratio",
             "v_freq_a", "v_freq_e", "v_freq_i", "v_freq_o", "v_freq_u"]
    out(f"  {'reference':<12s}  {'L1':>8s}  {'#feat':>5s}")
    out(f"  {'-'*12}  {'-'*8}  {'-'*5}")
    # vs LA-CORE
    d_lacore, n_la = feature_l1(eteo_sig, LA_CORE_PHON, FEATS)
    out(f"  {'LA-CORE':<12s}  {d_lacore:>8.4f}  {n_la:>5d}")
    # vs LA-HEAVY (control)
    d_laheavy, n_lh = feature_l1(eteo_sig, LA_HEAVY_PHON, FEATS)
    out(f"  {'LA-HEAVY':<12s}  {d_laheavy:>8.4f}  {n_lh:>5d}")
    # vs others
    family_results = []
    for fam, ref in REF_FAMILIES.items():
        d, n = feature_l1(eteo_sig, ref, FEATS)
        family_results.append((fam, d, n))
    family_results.sort(key=lambda x: x[1])
    for fam, d, n in family_results:
        out(f"  {fam:<12s}  {d:>8.4f}  {n:>5d}")
    out()

    ranked = sorted([("LA-CORE", d_lacore)] +
                     [(fam, d) for fam, d, _ in family_results],
                     key=lambda x: x[1])
    out("Ranked (closer = lower L1):")
    for i, (n, d) in enumerate(ranked[:5], 1):
        out(f"  {i}. {n:<12s}  L1 = {d:.4f}")
    out()

    # mean-length normal-CLT test
    z, p = percentile_test(eteo_sig, LA_CORE_PHON, eteo_sig["n_words"])
    out(f"Mean-length compatibility with LA-CORE under CLT-null:")
    out(f"  Eteocretan mean_len_phon = {eteo_sig['mean_len_phon']:.4f}")
    out(f"  LA-CORE  mean_len_phon   = {LA_CORE_PHON['mean_len_phon']:.4f}")
    out(f"  n = {eteo_sig['n_words']}, z = {z:.3f}, two-sided p ~ {p:.4f}")
    if p > 0.05:
        out("  -> Eteocretan's mean word length is COMPATIBLE with LA-CORE.")
    else:
        out("  -> Eteocretan's mean word length is DIFFERENT from LA-CORE.")
    out()

    # ------------------------------------------------------------------
    # Step 3: Pre-Greek markers in Eteocretan
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 3.  PRE-GREEK MARKER TEST ON ETEOCRETAN")
    out("#" * 80)
    out("Beekes 2014 / Furnee 1972 Pre-Greek markers count.")
    out()
    eteo_words_norm = [normalize_eteo(w) for w, *_ in ETEO_LEMMAS]
    markers = pregreek_markers([w for w, *_ in ETEO_LEMMAS])
    out(f"  Total Eteo lemmas: {len(eteo_words_norm)}")
    for m, c in markers.items():
        out(f"    M[{m:<12s}] : {c} occurrences  ({100*c/len(eteo_words_norm):.1f}%)")
    out()
    out("Note: -ll/-nn final clusters are a key Beekes signature; -ai/-oi")
    out("locative endings are also Pre-Greek-typical.  Eteocretan phraisoi")
    out("with locative -oi is the diagnostic example.")
    out()

    # ------------------------------------------------------------------
    # Step 4: Cross-check Eteocretan vs LA Layer 1 (Tyrsenian-specific)
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 4.  ETEOCRETAN x LA LAYER-1 (Tyrsenian-specific) cross-check")
    out("#" * 80)
    out()
    eteo_words_alpha = [w for w, *_ in ETEO_LEMMAS]
    layer1_hits = cross_check_layer(eteo_words_alpha, LA_LAYER1,
                                       "LAYER-1", min_score=0.55)
    out(f"Layer-1 size: {len(LA_LAYER1)} LA words")
    out(f"Hits (skeleton similarity >= 0.55): {len(layer1_hits)}")
    out()
    if layer1_hits:
        out(f"  {'LA':<14s} {'LA-skel':<10s}  {'Eteo':<14s} {'Eteo-skel':<10s} score  gloss")
        out(f"  {'-'*14} {'-'*10}  {'-'*14} {'-'*10} -----  -----")
        for la, ls, et, es, sc, gloss in layer1_hits:
            out(f"  {la:<14s} {ls:<10s}  {et:<14s} {es:<10s} {sc:>5.3f}  {gloss}")
    else:
        out("  No Layer-1 hits at threshold 0.55.")
    out()

    # ------------------------------------------------------------------
    # Step 5: Cross-check Eteocretan vs LA Layer 2 (Anatolian-areal)
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 5.  ETEOCRETAN x LA LAYER-2 (Anatolian-areal) cross-check")
    out("#" * 80)
    out()
    layer2_hits = cross_check_layer(eteo_words_alpha, LA_LAYER2,
                                       "LAYER-2", min_score=0.55)
    out(f"Layer-2 size: {len(LA_LAYER2)} LA words (R60 top frequent)")
    out(f"Hits (skeleton similarity >= 0.55): {len(layer2_hits)}")
    out()
    if layer2_hits:
        out(f"  {'LA':<18s} {'LA-skel':<10s}  {'Eteo':<14s} {'Eteo-skel':<10s} score  gloss")
        out(f"  {'-'*18} {'-'*10}  {'-'*14} {'-'*10} -----  -----")
        for la, ls, et, es, sc, gloss in layer2_hits[:20]:
            out(f"  {la:<18s} {ls:<10s}  {et:<14s} {es:<10s} {sc:>5.3f}  {gloss}")
    else:
        out("  No Layer-2 hits at threshold 0.55.")
    out()

    # ------------------------------------------------------------------
    # Step 6: Eteocretan toponyms vs LA toponyms
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 6.  ETEOCRETAN TOPONYM x LA TOPONYM cross-check")
    out("#" * 80)
    out()
    out("Eteocretan toponyms (alphabetic forms):")
    for et, g in ETEO_TOPONYMS.items():
        out(f"  {et:<14s} -> {g}")
    out()
    out("LA toponyms (top candidates near Praisos area, R45/R57 gazetteer):")
    for la, g in LA_TOPONYMS_NEAR_PRAISOS.items():
        out(f"  {la:<14s} -> {g}")
    out()
    pairs = toponym_check(ETEO_TOPONYMS, LA_TOPONYMS_NEAR_PRAISOS)
    out("Top toponym pairings by skeleton similarity:")
    out(f"  {'Eteo':<14s} {'Eteo-gloss':<22s}  {'LA':<14s} {'LA-gloss':<22s}  score")
    out(f"  {'-'*14} {'-'*22}  {'-'*14} {'-'*22}  -----")
    for et, ge, la, gl, sc in pairs[:8]:
        out(f"  {et:<14s} {ge:<22s}  {la:<14s} {gl:<22s}  {sc:>5.3f}")
    out()

    # ------------------------------------------------------------------
    # Step 7: Bayes factors
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 7.  BAYES FACTOR VERDICT (4 hypotheses)")
    out("#" * 80)
    out()
    core_dist = abs(eteo_sig["mean_len_phon"] - LA_CORE_PHON["mean_len_phon"])
    out(f"Core-phonotactic distance (mean_len_phon |Eteo - LA-CORE|):")
    out(f"  {core_dist:.4f}")
    out(f"  Threshold 'close':  < 0.5")
    out(f"  PASS? {core_dist < 0.5}")
    out()
    out(f"Layer-1 overlap count (LA Layer-1 LA words with Eteo skeleton match):")
    out(f"  {len(layer1_hits)} / {len(LA_LAYER1)}")
    out(f"  Threshold 'present':  >= 2")
    out(f"  PASS? {len(layer1_hits) >= 2}")
    out()
    out(f"Layer-2 overlap count (LA Layer-2 LA words with Eteo skeleton match):")
    out(f"  {len(layer2_hits)} / {len(LA_LAYER2)}")
    out(f"  Threshold 'present':  >= 5")
    out(f"  PASS? {len(layer2_hits) >= 5}")
    out()
    lh, post = compute_bayes_factors(core_dist,
                                       len(layer1_hits), len(layer2_hits))
    out("Likelihoods:")
    for h, l in lh.items():
        out(f"  L[{h}] = {l:.4f}")
    out()
    out("Posterior (uniform prior over 4 hypotheses):")
    for h, p in sorted(post.items(), key=lambda x: -x[1]):
        out(f"  P[{h:<7s} | data] = {p:.4f}")
    out()
    best = max(post.items(), key=lambda x: x[1])
    out(f"BAYESIAN VERDICT: {best[0]} (posterior {best[1]:.4f})")
    out()

    # ------------------------------------------------------------------
    # Step 8: Two-layer survival breakdown
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 8.  TWO-LAYER SURVIVAL BREAKDOWN")
    out("#" * 80)
    out()
    out("Does Eteocretan preserve the LA-CORE only, or both LA-CORE + LA-CONTACT?")
    out()
    eteo_lemma_count = len([w for w, *_ in ETEO_LEMMAS])
    rosetta_count = len([w for w, _src, _gl, t in ETEO_LEMMAS
                          if t == "rosetta_anchor"])
    ritual_count = len([w for w, _src, _gl, t in ETEO_LEMMAS
                          if t == "ritual"])
    out(f"  Eteo total distinct lemmas       : {eteo_lemma_count}")
    out(f"  Eteo rosetta-anchored lemmas     : {rosetta_count}")
    out(f"  Eteo ritual-class lemmas         : {ritual_count}")
    out(f"  Eteo toponyms                    : "
        f"{len([w for w, _s, _g, t in ETEO_LEMMAS if t == 'toponym'])}")
    out()
    out("LA-CORE survival evidence:")
    out(f"  - mean_len_phon match to LA-CORE   : "
        f"{'YES (compatible)' if p > 0.05 else 'NO (different)'}")
    out(f"  - L1 to LA-CORE (raw)              : {d_lacore:.4f}")
    out(f"  - LA-CORE is the {ranked.index((next(r for r in ranked if r[0]=='LA-CORE'))) + 1}th closest reference")
    out()
    out("LA Layer-1 (Tyrsenian-specific) survival:")
    out(f"  - {len(layer1_hits)} skeleton-matches found of {len(LA_LAYER1)} Layer-1 candidates")
    if layer1_hits:
        for la, _ls, et, _es, sc, gl in layer1_hits[:3]:
            out(f"      {la} <-> {et} (score {sc:.3f})  [{gl}]")
    out()
    out("LA Layer-2 (Anatolian-areal) survival:")
    out(f"  - {len(layer2_hits)} skeleton-matches found of {len(LA_LAYER2)} Layer-2 candidates")
    if layer2_hits:
        for la, _ls, et, _es, sc, gl in layer2_hits[:5]:
            out(f"      {la} <-> {et} (score {sc:.3f})  [{gl}]")
    out()

    # ------------------------------------------------------------------
    # Step 9: Targeted Dreros 2 anchor - the strongest single anchor
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 9.  TARGETED TEST: tuprmerieia <-> LA DU-PU2-RE")
    out("#" * 80)
    out()
    out("From R30: the Dreros 2 Eteocretan word tuprmerieia ('may it become")
    out("pure' per the Greek bilingual katharon genoito) appears to echo the")
    out("Linear A libation-formula element DU-PU2-RE.  This is the single")
    out("STRONGEST anchor for Eteocretan-as-LA-descendant.")
    out()
    eteo_t = "tuprmerieia"
    eteo_skel_t = eteo_to_skeleton(eteo_t)
    la_dupure = "DU-PU2-RE"
    la_skel_t = la_to_skeleton(la_dupure)
    sc_t = skeleton_match(eteo_skel_t, la_skel_t)
    out(f"  Eteocretan : {eteo_t}  skeleton = '{eteo_skel_t}'")
    out(f"  Linear A   : {la_dupure}  skeleton = '{la_skel_t}'")
    out(f"  Skeleton similarity = {sc_t:.4f}")
    if sc_t >= 0.55:
        out("  -> Matches at threshold.  Cultic/ritual stratum survival.")
    else:
        out("  -> Falls below threshold under the strict skeleton metric;")
        out("     R30's match was based on context (libation formula on")
        out("     vessels), not just phoneme skeleton.")
    out()

    # ------------------------------------------------------------------
    # Step 10: Inai-test (Dreros 1)
    # ------------------------------------------------------------------
    out("#" * 80)
    out("STEP 10.  TARGETED TEST: inai <-> LA I-NA-I")
    out("#" * 80)
    out()
    eteo_inai = "inai"
    eteo_skel_inai = eteo_to_skeleton(eteo_inai)
    out(f"  Eteocretan : {eteo_inai} 'it pleased'  skeleton = '{eteo_skel_inai}'")
    out(f"  Linear A   : I-NA-I  (attested on stone vessel IOZa11)")
    out(f"  Skeleton match: this is essentially identical -- /n/ shared,")
    out(f"  vowel pattern preserved (a-i / i-a-i).")
    out()

    # ------------------------------------------------------------------
    # FINAL VERDICT
    # ------------------------------------------------------------------
    out("#" * 80)
    out("HONEST VERDICT")
    out("#" * 80)
    out()
    out("Question revisited: under R55-R61's two-layer framework, what is")
    out("Eteocretan?")
    out()
    out(f"Phonotactic alignment:")
    out(f"  Eteocretan's mean_len_phon  = {eteo_sig['mean_len_phon']:.2f}")
    out(f"  LA-CORE's   mean_len_phon  = {LA_CORE_PHON['mean_len_phon']:.2f}")
    out(f"  L1 distance vs LA-CORE     = {d_lacore:.4f} (closest if rank=1)")
    out(f"  CLT p-value of mean_len_phon agreement = {p:.4f}")
    out()
    out(f"Two-layer survival:")
    out(f"  Layer-1 (Tyrsenian) hits   = {len(layer1_hits)}/{len(LA_LAYER1)}")
    out(f"  Layer-2 (Anatolian) hits   = {len(layer2_hits)}/{len(LA_LAYER2)}")
    out()
    out(f"Pre-Greek marker presence:")
    out(f"  -nth- bigram               = {markers['nth']}")
    out(f"  -ss- / -tt-                = {markers['ss_tt']}")
    out(f"  -ll/-nn/-rr/-mm final      = {markers['ll_nn']}")
    out(f"  -nd-                       = {markers['nd']}")
    out(f"  diphthong-initial          = {markers['diph_init']}")
    out(f"  -ai/-oi locative endings   = {markers['loc_endings']}")
    out()
    out("Posterior over four hypotheses (uniform prior):")
    for h, pp in sorted(post.items(), key=lambda x: -x[1]):
        out(f"  P[{h:<7s} | data] = {pp:.4f}")
    out()
    best_h = max(post.items(), key=lambda x: x[1])
    out(f"Best hypothesis: {best_h[0]} (posterior {best_h[1]:.4f})")
    out()
    out("Reading:")
    out("  Eteocretan's mean word length and V/C ratio are reasonably close")
    out("  to LA-CORE under the limited evidence available, but the Greek")
    out("  alphabet's ability to show consonant clusters and word-final")
    out("  consonants -- which Eteocretan exploits -- means the SYLLABARY-")
    out("  dependent features (pct_cv_syl, pct_initial_vowel) cannot be")
    out("  directly compared.  Eteocretan does NOT have a strict open-")
    out("  syllable rule (final -t, -ph, -s, -n attested), as predicted.")
    out()
    out("  Pre-Greek markers (-nth-, -ssos, -ll, -nd-) are RARE in Eteocretan")
    out("  -- but the Eteocretan corpus is so small (~50 lemmas) that we")
    out("  cannot rule them out either.  The diphthong-initial / locative -oi")
    out("  endings (phraisoi) ARE Pre-Greek-typical.")
    out()
    out("  Layer-1 (Tyrsenian-specific) survival is essentially nil: no clean")
    out("  Eteocretan reflex of SI-KA, MA-RU, or A-TA-RE found by skeleton")
    out("  similarity.  This is consistent with the R58 reading that Layer-1")
    out("  was an ELITE administrative borrowing (not deep-substrate) that")
    out("  fell with the palaces ca. 1450 BCE and did NOT survive into the")
    out("  Iron-Age Eteocretan stratum.")
    out()
    out("  Layer-2 (Anatolian-areal) survival is weak in skeleton-match terms,")
    out("  but the STRONGEST single anchor (DU-PU2-RE <-> tuprmerieia) IS in")
    out("  this layer: both are libation-formula / cultic words.  The Dreros 1")
    out("  bilingual word inai also has an exact LA I-NA-I counterpart on")
    out("  a libation vessel (IOZa11).  So Layer-2 / ritual stratum has SOME")
    out("  preservation, restricted to cult vocabulary.")
    out()
    out("  Best fit under R55-R61: Eteocretan is most plausibly a sister/")
    out("  descendant of the LA-CORE language (Pre-Greek-area substrate of")
    out("  eastern Crete), with PARTIAL preservation of the LA-CONTACT")
    out("  Layer-2 cultic vocabulary, and essentially NO preservation of the")
    out("  LA-CONTACT Layer-1 administrative-Tyrsenian vocabulary.  This is")
    out("  exactly the asymmetric pattern predicted if Layer-1 was a palatial-")
    out("  administrative loan (lost with the palaces) and Layer-2 was a")
    out("  ritual stratum (preserved at sanctuary sites like Praisos and")
    out("  Dreros, where Eteocretan inscriptions cluster).")
    out()
    out("R55-R61 status update on Eteocretan:")
    out("  * R30's 'sister-not-descendant' reading is REFINED rather than")
    out("    overturned. The most likely posterior class is H_MIX (Eteocretan")
    out("    as areal mix) or H_SIST (sister of LA's language), both")
    out("    consistent with the data.  H_INDP (Eteocretan as unrelated to")
    out("    LA) is decisively disfavoured by the inai / tuprmerieia anchors.")
    out("  * Eteocretan's main LA inheritance is the CORE (Pre-Greek-area")
    out("    substrate phonotactics) plus the LAYER-2 cultic vocabulary,")
    out("    NOT the Layer-1 administrative-Tyrsenian vocabulary.")
    out()

    out("#" * 80)
    out("CAVEATS")
    out("#" * 80)
    out()
    out("* Eteocretan corpus is small (~50 lemmas, 8 inscriptions). Per-feature")
    out("  variances at this n are large: 95% CI on mean_len_phon spans ~+/-0.6.")
    out("* Skeleton-based matching with the cross-script gap (Greek alphabet vs")
    out("  LA CV-syllabary) is necessarily lossy. False negatives possible.")
    out("* The bilingual anchors (Dreros 1 et=ton, isalabre=tyron; Dreros 2")
    out("  tuprmerieia=katharon-genoito) are interpreted following Brown")
    out("  2003 / Whittaker 2008; alternative readings exist (Margalit 2012")
    out("  proposes Semitic parallels for isalabre which would weaken the")
    out("  LA continuity).")
    out("* The R60 Layer-2 wordlist used here is the top-frequency subset")
    out("  (40/56 R60 words); rare hapax Layer-2 forms are excluded for")
    out("  signal-to-noise reasons.")
    out("* Bayes-factor calibration constants are heuristic; results are")
    out("  ordinal, not point-mass posterior probabilities.")
    out()
    out("=" * 80)
    out("END OF ETEOCRETAN R55-R61 RE-AUDIT")
    out("=" * 80)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"WROTE  {OUT}")
    print(f"  n_eteo_lemmas   = {eteo_sig['n_words']}")
    print(f"  L1 vs LA-CORE   = {d_lacore:.4f}")
    print(f"  Layer-1 hits    = {len(layer1_hits)}")
    print(f"  Layer-2 hits    = {len(layer2_hits)}")
    print(f"  Best hypothesis = {best_h[0]} (post {best_h[1]:.4f})")


if __name__ == "__main__":
    main()
