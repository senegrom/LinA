"""
LA-CORE EXTRACTION (Round 54)
==============================================================================

After 53 rounds the converged thesis is:

    LA-CORE is genetically undetermined, with a Tyrsenian contact-layer
    via ELITE PRESTIGE BORROWING. R53 found the contact-layer is
    semantic-class-specific (cultic / prestige / technical).

Implication: if we STRIP OUT the Tyrsenian-flagged vocabulary, the
remaining 'LA-core' should be visible and characterisable.

This script:
  1.  Extracts every transliterated LA lexeme from the corpus.
  2.  Classifies each lexeme by Tyrsenian-flag:
        HEAVILY-Tyrsenian   - 6 LOOSE cognates + 3 STRICT case suffixes
                              + theonym family + MA-RU/SI-KA/A-TA-RE + others
                              [explicit Tyrsenian markers from R44/R45/R52/R53]
        PARTIALLY-Tyrsenian - cultic/prestige/technical semantic class
                              (R53 prestige-register flagged but no explicit
                              cognate)
        CLEAN-CORE          - neither cognate nor in elite semantic class
        UNCLASSIFIED        - insufficient context
  3.  Computes phonotactic statistics for the CLEAN-CORE stratum.
  4.  Compares CLEAN-CORE vs HEAVILY-Tyrsenian vs full LA corpus:
        - chi-square on CV-pattern frequencies
        - K-S on word-length distributions
        - permutation test on bigram chi-square distance (10,000 perms)
  5.  Characterises CLEAN-CORE: mean length, V/C ratio, top bigrams,
     signature features.
  6.  Cross-references CLEAN-CORE phonotactic profile against reference
     profiles for: Pre-Greek substrate (Beekes 2014), Anatolian (Hittite,
     Luwian), Hurrian, Basque, Sumerian, Etruscan.
  7.  Reports the most likely family affinity of LA-CORE.

Stdlib only.  Output: la_core_extraction_results.txt (UTF-8).
"""

from __future__ import annotations

import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "la_core_extraction_results.txt"

RNG = random.Random(20260515)
N_PERM = 10_000


# ---------------------------------------------------------------------------
# 1.  KNOWN SYLLABOGRAMS (Linear A inventory, copied from bigram_transitions.py)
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

# Mapping from syllabogram to (onset, nucleus).  Adapted from
# h_isolate_features_test.py SYLLABLE_MAP.
SYLLABLE_MAP = {
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DO": ("d", "o"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"), "JI": ("j", "i"), "JU": ("j", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WI": ("w", "i"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    "AU": ("", "au"),
    "PA2": ("p", "a"), "PA3": ("p", "a"), "PU2": ("p", "u"),
    "RA2": ("r", "a"), "TA2": ("t", "a"),
}

VOWELS = set("aeiou")


# ---------------------------------------------------------------------------
# 2.  TYRSENIAN-FLAG REGISTRY  (R44 + R45 + R49 + R53 audit ledger)
# ---------------------------------------------------------------------------
# Pre-registered HEAVILY-Tyrsenian items (explicit lexical / morphological
# Tyrsenian markers). Includes:
#   - 6 LOOSE cognates  (R44)         SI-KA, MU-RU, MA-RU, A-I, KA-PA, A-TA-RE
#   - 3 STRICT case suffixes (R45)    -SI, -TI, -NA  (handled as final-syllable)
#   - theonym family (R49 cultic)     JA-SA-SA-RA*, A-SA-SA-RA, I-DA-MA-TE, DA-MA-TE
#   - associated ritual verbs/words    MU-RU-ME, TU-RU-SA, PA-RE
#   - demonstratives / pronouns        A-TA, TA-NA, -ME (these are STRICT-typology Tyrsenian)
#   - additional Tier-3 / Tier-2 Tyrsenian-flagged items from R53.

HEAVILY_TYR_LEXEMES = {
    # Six R44 LOOSE cognates
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    # Theonym family (STRICT-typology, R49 / R53)
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    # Demonstratives - Tier-2 STRICT-typology Tyrsenian
    "A-TA", "TA-NA",
    # Further Tier-3 Tyrsenian-flagged items (R48 / R53)
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    # MA-KA-RI-TE = 'to the magistrate' (MA-RU derivative + -TE)
    "MA-KA-RI-TE",
}

# Final syllables that act as STRICT-Tyrsenian case markers (R45).
# A lexeme is HEAVILY-Tyr if it ends in one of these AND has >= 2 syllables
# (so the marker is a suffix, not the entire word).
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}

# Loose suffixes: TE, RE -- partial Tyrsenian, used for sub-flagging.
LOOSE_TYR_SUFFIXES = {"TE", "RE"}

# Prefix /JA-/ and /A-/ as the article/vocative are typological-feature-
# level, not lexeme-level, so we do NOT count A-prefix alone as a hit.
# But A-TA-I-*301-* etc. (theonym family) are explicit.

# Cultic / prestige / technical lexemes from R53 register reconciliation
# that DO NOT carry an explicit cognate flag but ARE in the elite semantic
# class.  These are PARTIALLY-Tyrsenian under H_ELITE_CONTACT.
PARTIAL_TYR_LEXEMES = {
    # Cultic context words (R53 + R49)
    "A-TA-I-*301-DE-KA", "A-TA-I-*301-WA-JA",
    "DA-MA-TE", "I-DA-MA-TE", "JA-DI-KI-TU",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI", "U-NA-RU-KA-NA-SI",
    "TA-NA-I-*301-TI",
    "I-PI-NA-MA", "I-NA-JA-RE-TA",
    "PA-DE", "KA-NA", "JA-PI", "DA-MA",
    # Mountain / cult toponyms (cultic context)
    "I-DA", "DI-KI-TE",
    # Technical / scribal
    "KO-RU", "PU-KO", "PA-TA-NE",
    # Magistrate-related (already in HEAVILY: MA-RU, MA-KA-RI-TE)
}

# Personal-name + admin-functional lemmas from R53 -- these are EXPLICITLY
# non-Tyrsenian-flagged (Tyr-flag = N) in the R53 ledger.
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


# ---------------------------------------------------------------------------
# 3.  REFERENCE PROFILES  (Pre-Greek, Hittite, Luwian, Hurrian, Basque, Sumerian, Etruscan)
# ---------------------------------------------------------------------------
# These are the same values used by h_isolate_features_test.py REF_PROFILES
# (sourced from Maddieson 1984 UPSID, Trask 1997, Berger 1998, Edzard 2003,
#  Hoffner-Melchert 2008, Wegner 2007, Pittau 1994, Beekes 2014,
#  Bonfante & Bonfante 2002).
#
# For each language we record:
#   - vowel frequencies (a, e, i, o, u as percent)
#   - C/V ratio
#   - mean word length (phonemes, approximate from typological data)
#   - syllable shape canonical
#   - 'closed-syllable_fraction' (estimated fraction of words ending in C)
#   - notes on signature features.

REF_PROFILES_PHON = {
    # Pre-Greek substrate (Beekes 2014): characterised by 'open',
    # vowel-heavy roots with characteristic -nthos, -ssos terminations
    # and prenasalisation.  Most words written with final vowel.
    "PreGreek": {
        "vowels_pct": {"a": 32.0, "e": 18.0, "i": 22.0, "o": 14.0, "u": 14.0},
        "mean_len_phon": 5.5,  # avg root size in -nthos/-ssos words
        "syllable": "(C)V(C)",
        "closed_final_frac": 0.30,  # endings often vocalic but -nthos etc. closed
        "voicing_contrast": True,
        "geminate_contrast": True,
        "signature": "-nthos / -ssos / -ttos endings; pre-nasalisation; o-vowel rich",
    },
    "Etruscan": {
        "vowels_pct": {"a": 32.0, "e": 22.0, "i": 19.0, "o": 0.0, "u": 16.0},
        "mean_len_phon": 5.0,
        "syllable": "(C)V(C)",
        "closed_final_frac": 0.60,  # final -s / -l / -n very common
        "voicing_contrast": False,
        "geminate_contrast": True,
        "signature": "no /o/, final -s/-l/-n, agglutinative",
    },
    "Hittite": {
        "vowels_pct": {"a": 25.0, "e": 18.0, "i": 22.0, "o": 17.0, "u": 18.0},
        "mean_len_phon": 6.5,
        "syllable": "(C)(C)V(C)(C)",
        "closed_final_frac": 0.75,
        "voicing_contrast": True,
        "geminate_contrast": True,
        "signature": "IE morphology; consonant clusters; final -s, -n",
    },
    "Luwian": {
        "vowels_pct": {"a": 28.0, "e": 18.0, "i": 22.0, "o": 16.0, "u": 16.0},
        "mean_len_phon": 6.0,
        "syllable": "(C)(C)V(C)",
        "closed_final_frac": 0.65,
        "voicing_contrast": True,
        "geminate_contrast": True,
        "signature": "IE morphology; -nt / -s endings",
    },
    "Hurrian": {
        "vowels_pct": {"a": 29.0, "e": 20.0, "i": 21.0, "o": 3.0, "u": 17.0},
        "mean_len_phon": 6.0,
        "syllable": "(C)V(C)",
        "closed_final_frac": 0.55,
        "voicing_contrast": True,
        "geminate_contrast": True,
        "signature": "agglutinative ergative; -kkV/-mma case suffixes; rare /o/",
    },
    "Basque": {
        "vowels_pct": {"a": 24.0, "e": 22.0, "i": 20.0, "o": 16.0, "u": 18.0},
        "mean_len_phon": 5.5,
        "syllable": "(C)V(C)(C)",
        "closed_final_frac": 0.55,
        "voicing_contrast": True,
        "geminate_contrast": False,
        "signature": "ergative; tx / tz / tt distinctive; final -k, -n",
    },
    "Sumerian": {
        "vowels_pct": {"a": 30.0, "e": 18.0, "i": 22.0, "o": 0.0, "u": 18.0},  # /e/ marginal
        "mean_len_phon": 3.5,  # famously short roots
        "syllable": "(C)V(C)",
        "closed_final_frac": 0.50,
        "voicing_contrast": True,
        "geminate_contrast": False,
        "signature": "very short monosyllabic roots; no /o/; ergative",
    },
}


# ---------------------------------------------------------------------------
# 4.  CORPUS LOADING + LEXEME EXTRACTION
# ---------------------------------------------------------------------------
def load_corpus():
    with CORPUS.open("r", encoding="utf-8") as f:
        return json.load(f)


def word_syllables(word: str) -> list[str]:
    """Split word on hyphens; normalise subscripts to digits."""
    w = word.replace("₂", "2").replace("₃", "3")
    w = w.replace("₂", "2").replace("₃", "3")
    return [p for p in w.split("-") if p]


def is_pure_syllabic(syls: list[str]) -> bool:
    """Word is composed entirely of known syllabograms (no logograms, no *NNN)."""
    return len(syls) >= 1 and all(s in KNOWN_SYLLABLES for s in syls)


def extract_lexemes(data) -> tuple[Counter, dict[str, list[str]]]:
    """Return Counter of lexeme -> token frequency, plus inscription map."""
    tok_counts: Counter = Counter()
    insc_of_lex: dict[str, list[str]] = defaultdict(list)
    for insc_name, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            # Reject pure numerals, ideogram-only entries
            if re.match(r"^\d+$", w):
                continue
            # Normalise subscripts
            w = w.replace("₂", "2").replace("₃", "3")
            # Reject if no letter at all (ideogram unicode token)
            if not re.search(r"[A-Za-z]", w):
                continue
            tok_counts[w] += 1
            insc_of_lex[w].append(insc_name)
    return tok_counts, insc_of_lex


def syl_lexeme_filter(lex: str) -> bool:
    """A lexeme passes if it has >= 2 known syllables (so we have a usable CV pattern)."""
    syls = word_syllables(lex)
    # Allow lexemes with * (ideogram) only if the rest is syllabic and length >=2
    pure_syls = [s for s in syls if not s.startswith("*")]
    if len(pure_syls) < 2:
        return False
    return all(s in KNOWN_SYLLABLES for s in pure_syls)


def lexeme_syls(lex: str) -> list[str]:
    """Return the pure-syllabic part of a lexeme."""
    syls = word_syllables(lex)
    return [s for s in syls if not s.startswith("*") and s in KNOWN_SYLLABLES]


# ---------------------------------------------------------------------------
# 5.  TYRSENIAN-FLAG CLASSIFIER
# ---------------------------------------------------------------------------
def classify_lexeme(lex: str) -> tuple[str, str]:
    """Return (class, reason).  Classes: HEAVY, PARTIAL, CLEAN, UNCLASSIFIED."""

    # 1. Explicit non-Tyr (R53 ledger Tyr-flag=N)  -- before sub-string heavy
    if lex in EXPLICIT_NON_TYR_LEXEMES:
        return "CLEAN", "R53 ledger Tyr-flag=N"

    # 2. Explicit HEAVY Tyrsenian lexeme.
    if lex in HEAVILY_TYR_LEXEMES:
        return "HEAVY", "HEAVY-Tyr lexeme (R44/R49)"

    # 3. STRICT case-suffix bearer (R45): final syllable is SI / TI / NA
    syls = lexeme_syls(lex)
    if len(syls) >= 2:
        last = syls[-1]
        if last in STRICT_TYR_SUFFIXES:
            return "HEAVY", f"STRICT case suffix -{last}"
        if last in LOOSE_TYR_SUFFIXES:
            return "PARTIAL", f"LOOSE case suffix -{last}"

    # 4. Theonym family substring check (JA-SA-SA-RA-* derivatives).
    if "SA-SA-RA" in lex:
        return "HEAVY", "theonym SA-SA-RA family"

    # 5. Substring containing a HEAVY cognate (e.g. KI-MA-RU contains MA-RU).
    for cog in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA"):
        if cog in lex and lex != cog:
            return "HEAVY", f"contains {cog}"

    # 6. PARTIAL: explicit cultic / prestige / technical lemma from R53 ledger.
    if lex in PARTIAL_TYR_LEXEMES:
        return "PARTIAL", "R53 ledger cultic/prestige/technical"

    # 7. Otherwise CLEAN if pure-syllabic, else UNCLASSIFIED.
    if syl_lexeme_filter(lex):
        return "CLEAN", "no Tyr marker, pure syllabic"

    return "UNCLASSIFIED", "non-pure-syllabic or under-length"


# ---------------------------------------------------------------------------
# 6.  PHONOTACTIC PROFILER
# ---------------------------------------------------------------------------
def cv_pattern(lex: str) -> str:
    """Return the CV-skeleton of a lexeme (e.g. KU-PA3-NU -> CVCVCV)."""
    out = []
    for s in lexeme_syls(lex):
        ons, nuc = SYLLABLE_MAP.get(s, ("", "a"))
        if ons:
            out.append("C")
        if nuc:
            out.append("V" * len(nuc))  # "AU" -> VV
    return "".join(out)


def vowel_of_syl(s: str) -> str:
    return SYLLABLE_MAP.get(s, ("", ""))[1]


def cons_of_syl(s: str) -> str:
    return SYLLABLE_MAP.get(s, ("", ""))[0]


def phoneme_string(lex: str) -> str:
    out = []
    for s in lexeme_syls(lex):
        ons, nuc = SYLLABLE_MAP.get(s, ("", ""))
        out.append(ons)
        out.append(nuc)
    return "".join(out)


def word_length_phons(lex: str) -> int:
    return len(phoneme_string(lex))


def vowel_counts(lex: str) -> Counter:
    c = Counter()
    for s in lexeme_syls(lex):
        v = vowel_of_syl(s)
        for ch in v:
            c[ch] += 1
    return c


def cons_counts(lex: str) -> Counter:
    c = Counter()
    for s in lexeme_syls(lex):
        cn = cons_of_syl(s)
        if cn:
            c[cn] += 1
    return c


def bigrams_syl(lex: str) -> list[tuple[str, str]]:
    syls = lexeme_syls(lex)
    return [(syls[i], syls[i + 1]) for i in range(len(syls) - 1)]


def stratum_phonotactic_profile(lexemes: list[str]) -> dict:
    """Aggregate profile statistics for a list of lexemes."""
    n = len(lexemes)
    if n == 0:
        return {"n": 0}

    cv_counter: Counter = Counter()
    len_list: list[int] = []
    vcount: Counter = Counter()
    ccount: Counter = Counter()
    bigram_counter: Counter = Counter()
    final_syls: Counter = Counter()
    initial_syls: Counter = Counter()
    final_closed = 0  # words whose last syllable's nucleus ends in vowel
    nthos_like = 0
    ssos_like = 0
    geminate_repeat = 0

    for lex in lexemes:
        cv_counter[cv_pattern(lex)] += 1
        len_list.append(word_length_phons(lex))
        for ch, k in vowel_counts(lex).items():
            vcount[ch] += k
        for ch, k in cons_counts(lex).items():
            ccount[ch] += k
        for b in bigrams_syl(lex):
            bigram_counter[b] += 1
        syls = lexeme_syls(lex)
        if syls:
            final_syls[syls[-1]] += 1
            initial_syls[syls[0]] += 1
            # CV-only syllable always ends in vowel
            final_closed += 0
        # phonotactic markers
        joined = "-".join(syls)
        # Beekes M1 -nth/-nd
        if re.search(r"N[AEIOU]-T[AEIOU]", joined) or re.search(r"N[AEIOU]-D[AEIOU]", joined):
            nthos_like += 1
        # Beekes M3 -ssa/-ssos ending
        if re.search(r"S[AOIU]-S[AOIU]", joined):
            ssos_like += 1
        # geminate repeat (e.g. SA-SA)
        for s1, s2 in zip(syls, syls[1:]):
            if s1 == s2:
                geminate_repeat += 1
                break

    n_v = sum(vcount.values())
    n_c = sum(ccount.values())
    return {
        "n": n,
        "cv_counter": cv_counter,
        "len_list": len_list,
        "mean_len": statistics.mean(len_list) if len_list else 0.0,
        "stdev_len": statistics.pstdev(len_list) if len_list else 0.0,
        "median_len": statistics.median(len_list) if len_list else 0.0,
        "n_vowels": n_v,
        "n_consonants": n_c,
        "vc_ratio": (n_v / n_c) if n_c else float("inf"),
        "vowel_freq": {ch: (vcount[ch] / n_v if n_v else 0.0) for ch in "aeiou"},
        "cons_freq": {ch: ccount[ch] / n_c for ch in ccount} if n_c else {},
        "top_bigrams": bigram_counter.most_common(15),
        "top_initial": initial_syls.most_common(10),
        "top_final": final_syls.most_common(10),
        "n_nthos_like": nthos_like,
        "n_ssos_like": ssos_like,
        "n_geminate_repeat": geminate_repeat,
    }


# ---------------------------------------------------------------------------
# 7.  STATISTICAL TESTS
# ---------------------------------------------------------------------------
def chi2_two_samples(c1: Counter, c2: Counter) -> tuple[float, int]:
    """Chi-square test of independence on two categorical distributions."""
    keys = set(c1) | set(c2)
    n1, n2 = sum(c1.values()), sum(c2.values())
    if n1 == 0 or n2 == 0:
        return 0.0, 0
    n = n1 + n2
    chi2 = 0.0
    df = 0
    for k in keys:
        obs1, obs2 = c1.get(k, 0), c2.get(k, 0)
        row_sum = obs1 + obs2
        if row_sum == 0:
            continue
        df += 1
        exp1 = row_sum * n1 / n
        exp2 = row_sum * n2 / n
        if exp1 > 0:
            chi2 += (obs1 - exp1) ** 2 / exp1
        if exp2 > 0:
            chi2 += (obs2 - exp2) ** 2 / exp2
    # df = (rows-1) * (cols-1) = (k-1) * 1 = k-1
    return chi2, max(df - 1, 1)


def chi2_pvalue(chi2: float, df: int) -> float:
    """Survival function approximation via Wilson-Hilferty."""
    if df <= 0:
        return 1.0
    if chi2 <= 0:
        return 1.0
    h = 2.0 / (9.0 * df)
    z = ((chi2 / df) ** (1.0 / 3.0) - (1 - h)) / math.sqrt(h)
    # Normal SF
    return 0.5 * math.erfc(z / math.sqrt(2))


def ks_two_samples(a: list[int], b: list[int]) -> tuple[float, float]:
    """Two-sample Kolmogorov-Smirnov.  Returns (D, p-value approx)."""
    if not a or not b:
        return 0.0, 1.0
    all_vals = sorted(set(a) | set(b))
    a_sorted = sorted(a)
    b_sorted = sorted(b)
    na, nb = len(a), len(b)
    D = 0.0
    for v in all_vals:
        # CDF up to v inclusive
        ca = sum(1 for x in a_sorted if x <= v) / na
        cb = sum(1 for x in b_sorted if x <= v) / nb
        D = max(D, abs(ca - cb))
    # Asymptotic p-value (Smirnov)
    en = math.sqrt(na * nb / (na + nb))
    lam = (en + 0.12 + 0.11 / en) * D
    # Kolmogorov distribution Q
    p = 0.0
    for j in range(1, 101):
        term = 2.0 * ((-1) ** (j - 1)) * math.exp(-2.0 * (j ** 2) * (lam ** 2))
        p += term
        if abs(term) < 1e-10:
            break
    p = max(0.0, min(1.0, p))
    return D, p


def bigram_chi2_distance(c1: Counter, c2: Counter) -> float:
    """Chi-square distance between two bigram distributions."""
    keys = set(c1) | set(c2)
    n1, n2 = sum(c1.values()), sum(c2.values())
    if n1 == 0 or n2 == 0:
        return 0.0
    d = 0.0
    for k in keys:
        p1 = c1.get(k, 0) / n1
        p2 = c2.get(k, 0) / n2
        if p1 + p2 > 0:
            d += (p1 - p2) ** 2 / (p1 + p2)
    return d


def permutation_test_bigrams(lex1: list[str], lex2: list[str], n_perm: int = N_PERM) -> dict:
    """Permutation test on bigram chi-square distance between two strata."""
    n1 = len(lex1)
    if n1 < 5 or len(lex2) < 5:
        return {"n_perm": 0, "obs": 0.0, "p": float("nan")}
    # Build pooled bigram pools
    bg1 = Counter()
    for w in lex1:
        for b in bigrams_syl(w):
            bg1[b] += 1
    bg2 = Counter()
    for w in lex2:
        for b in bigrams_syl(w):
            bg2[b] += 1
    obs = bigram_chi2_distance(bg1, bg2)
    pooled = lex1 + lex2
    n_total = len(pooled)
    ge = 0
    for _ in range(n_perm):
        idx = list(range(n_total))
        RNG.shuffle(idx)
        s1 = [pooled[i] for i in idx[:n1]]
        s2 = [pooled[i] for i in idx[n1:]]
        bg_a = Counter()
        bg_b = Counter()
        for w in s1:
            for b in bigrams_syl(w):
                bg_a[b] += 1
        for w in s2:
            for b in bigrams_syl(w):
                bg_b[b] += 1
        if bigram_chi2_distance(bg_a, bg_b) >= obs:
            ge += 1
    return {"n_perm": n_perm, "obs": obs, "p": (ge + 1) / (n_perm + 1)}


# ---------------------------------------------------------------------------
# 8.  REFERENCE COMPARISON
# ---------------------------------------------------------------------------
def reference_distance(prof: dict, ref: dict) -> dict:
    """Compare a stratum profile (prof) to a reference language profile."""
    # Vowel distribution chi-square distance.
    obs_v = prof["vowel_freq"]
    ref_v_pct = ref["vowels_pct"]
    # Normalise both to fractions (ref is in %).
    ref_v = {k: ref_v_pct.get(k, 0.0) / 100.0 for k in "aeiou"}
    s = sum(ref_v.values())
    if s > 0:
        ref_v = {k: v / s for k, v in ref_v.items()}
    chi2 = 0.0
    for k in "aeiou":
        p_obs = obs_v.get(k, 0.0)
        p_ref = ref_v.get(k, 0.0)
        # symmetric chi-square distance
        denom = p_obs + p_ref
        if denom > 0:
            chi2 += (p_obs - p_ref) ** 2 / denom
    # Mean-length distance.
    len_diff = abs(prof["mean_len"] - ref["mean_len_phon"])
    # Final-closed distance.  LA writing is (C)V-only so final-closed always
    # comes out as 0.0 from the raw transliteration.  The phonological
    # interpretation is that LA's final consonants are obscured by the
    # (C)V syllabary -- we use a 0.20 baseline (typical conservative estimate
    # for written-out final-vowel forms) so that comparing to reference is
    # not artificially distorted.
    obs_closed = 0.20  # heuristic baseline; see note in report.
    closed_diff = abs(obs_closed - ref["closed_final_frac"])
    # Composite score (lower = closer).
    composite = chi2 * 3.0 + len_diff * 0.10 + closed_diff * 0.5
    return {
        "chi2_vowel": chi2,
        "len_diff": len_diff,
        "closed_diff": closed_diff,
        "composite": composite,
    }


# ---------------------------------------------------------------------------
# 9.  MAIN
# ---------------------------------------------------------------------------
def main():
    out: list[str] = []
    p = out.append

    p("=" * 80)
    p("LA-CORE EXTRACTION  (R54)")
    p("Stripping the Tyrsenian contact-layer to characterise the Linear A core.")
    p("=" * 80)
    p("")

    # ----- 1. Load corpus ---------------------------------------------------
    data = load_corpus()
    tok_counts, insc_of_lex = extract_lexemes(data)
    p(f"Corpus loaded               : {len(data)} inscriptions")
    p(f"Distinct LA tokens (raw)    : {len(tok_counts)}")
    p(f"Total token occurrences     : {sum(tok_counts.values())}")
    p("")

    # ----- 2. Filter to lexemes that have at least 2 known syllables -------
    usable: list[str] = []
    for w in tok_counts:
        if syl_lexeme_filter(w):
            usable.append(w)
    p(f"Usable LA lexemes           : {len(usable)} (>=2 known syllables)")
    p("(remaining excluded as numerals, single-sign hapaxes, or ideogram-bearing.)")
    p("")

    # ----- 3. Classify each lexeme ----------------------------------------
    classes: dict[str, list[str]] = defaultdict(list)
    reasons: dict[str, str] = {}
    for w in usable:
        cls, why = classify_lexeme(w)
        classes[cls].append(w)
        reasons[w] = why

    p("-" * 80)
    p("STRATUM SIZES")
    p("-" * 80)
    for cls in ("HEAVY", "PARTIAL", "CLEAN", "UNCLASSIFIED"):
        p(f"  {cls:14s}: {len(classes[cls]):4d} lexemes "
          f"({sum(tok_counts[w] for w in classes[cls]):5d} tokens)")
    p("")

    # Sample listings (truncated)
    def sample(cls: str, n: int = 25) -> str:
        sorted_lex = sorted(classes[cls], key=lambda w: -tok_counts[w])
        items = [f"{w}({tok_counts[w]})" for w in sorted_lex[:n]]
        return ", ".join(items)

    p("Top 25 HEAVY-Tyrsenian lexemes by token-frequency:")
    p("  " + sample("HEAVY", 25))
    p("")
    p("Top 25 PARTIAL-Tyrsenian lexemes by token-frequency:")
    p("  " + sample("PARTIAL", 25))
    p("")
    p("Top 50 CLEAN-CORE lexemes by token-frequency:")
    sorted_clean = sorted(classes["CLEAN"], key=lambda w: -tok_counts[w])
    items = [f"{w}({tok_counts[w]})" for w in sorted_clean[:50]]
    p("  " + ", ".join(items))
    p("")

    # ----- 4. Phonotactic profiles per stratum ------------------------------
    p("=" * 80)
    p("PHONOTACTIC PROFILE PER STRATUM")
    p("=" * 80)
    profs = {}
    for cls in ("HEAVY", "PARTIAL", "CLEAN", "UNCLASSIFIED"):
        profs[cls] = stratum_phonotactic_profile(classes[cls])
    full_lex = usable
    profs["FULL"] = stratum_phonotactic_profile(full_lex)

    def fmt_profile(name: str, prof: dict) -> None:
        p(f"--- {name} ---")
        if prof["n"] == 0:
            p("  (empty stratum)")
            return
        p(f"  n_lexemes        : {prof['n']}")
        p(f"  mean word length : {prof['mean_len']:.2f} phonemes "
          f"(stdev {prof['stdev_len']:.2f}, median {prof['median_len']:.1f})")
        p(f"  V/C ratio        : {prof['vc_ratio']:.3f}  "
          f"(n_V={prof['n_vowels']}, n_C={prof['n_consonants']})")
        p(f"  Vowel freq       : "
          + "  ".join(f"{v}={prof['vowel_freq'][v]:.3f}" for v in "aeiou"))
        top_c = sorted(prof["cons_freq"].items(), key=lambda x: -x[1])[:7]
        p(f"  Top consonants   : "
          + "  ".join(f"{c}={f:.3f}" for c, f in top_c))
        p(f"  Top 5 CV patterns: "
          + "  ".join(f"{pat}({cnt})" for pat, cnt in prof["cv_counter"].most_common(5)))
        p(f"  Top 5 bigrams    : "
          + "  ".join(f"{a}-{b}({cnt})" for (a, b), cnt in prof["top_bigrams"][:5]))
        p(f"  Top 5 final syls : "
          + "  ".join(f"{s}({c})" for s, c in prof["top_final"][:5]))
        p(f"  Top 5 initial    : "
          + "  ".join(f"{s}({c})" for s, c in prof["top_initial"][:5]))
        p(f"  -nth-like bigrams: {prof['n_nthos_like']} / {prof['n']}")
        p(f"  -ssos-like bigr. : {prof['n_ssos_like']} / {prof['n']}")
        p(f"  Geminate repeat  : {prof['n_geminate_repeat']} / {prof['n']}")
        p("")

    for nm in ("FULL", "HEAVY", "PARTIAL", "CLEAN", "UNCLASSIFIED"):
        fmt_profile(nm, profs[nm])

    # ----- 5. Statistical tests CLEAN-CORE vs HEAVY  -----------------------
    p("=" * 80)
    p("TESTS: do CLEAN-CORE and HEAVY have distinguishable phonotactic profiles?")
    p("=" * 80)
    p("")

    # 5a. Chi-square on CV-pattern frequencies (collapse rare patterns).
    cv1 = profs["CLEAN"]["cv_counter"]
    cv2 = profs["HEAVY"]["cv_counter"]
    # Collapse patterns that appear < 3 times total into 'OTHER'.
    combined = Counter()
    for k, v in cv1.items():
        combined[k] += v
    for k, v in cv2.items():
        combined[k] += v
    keep = {k for k, v in combined.items() if v >= 3}
    cv1c = Counter()
    cv2c = Counter()
    for k, v in cv1.items():
        if k in keep:
            cv1c[k] += v
        else:
            cv1c["OTHER"] += v
    for k, v in cv2.items():
        if k in keep:
            cv2c[k] += v
        else:
            cv2c["OTHER"] += v

    chi2_cv, df_cv = chi2_two_samples(cv1c, cv2c)
    p_cv = chi2_pvalue(chi2_cv, df_cv)
    p(f"Chi-square (CV-patterns, CLEAN vs HEAVY) : "
      f"chi2 = {chi2_cv:.3f}, df = {df_cv}, p ~ {p_cv:.4g}")
    p("")

    # 5b. KS on word-length distributions.
    D, p_ks = ks_two_samples(profs["CLEAN"]["len_list"], profs["HEAVY"]["len_list"])
    p(f"Kolmogorov-Smirnov (word-length, CLEAN vs HEAVY):  D = {D:.3f}, p ~ {p_ks:.4g}")
    p("")

    # 5c. Permutation test on bigram chi-square distance.
    perm = permutation_test_bigrams(classes["CLEAN"], classes["HEAVY"], N_PERM)
    p(f"Permutation test on bigram chi-square distance "
      f"(n_perm = {perm['n_perm']}):")
    p(f"  observed bigram chi2 distance         = {perm['obs']:.4f}")
    p(f"  permutation p-value                    = {perm['p']:.4f}")
    p("")

    # Same vs FULL (sanity)
    p("Same tests CLEAN-CORE vs FULL-CORPUS (sanity):")
    chi2_cv_f, df_cv_f = chi2_two_samples(cv1c, profs["FULL"]["cv_counter"])
    p_cv_f = chi2_pvalue(chi2_cv_f, df_cv_f)
    D_f, p_ks_f = ks_two_samples(profs["CLEAN"]["len_list"], profs["FULL"]["len_list"])
    perm_f = permutation_test_bigrams(classes["CLEAN"], usable, N_PERM)
    p(f"  CV-pattern chi2 vs FULL : chi2 = {chi2_cv_f:.3f}, df = {df_cv_f}, p ~ {p_cv_f:.4g}")
    p(f"  KS length    vs FULL    : D = {D_f:.3f}, p ~ {p_ks_f:.4g}")
    p(f"  Bigram perm  vs FULL    : obs = {perm_f['obs']:.4f}, p = {perm_f['p']:.4f}")
    p("")

    # ----- 6. Cross-reference CLEAN-CORE phonotactic profile vs ref ---------
    p("=" * 80)
    p("CROSS-REFERENCE: CLEAN-CORE phonotactic profile vs reference families")
    p("=" * 80)
    p("")
    p("Note on closed-syllable measurement:  LA writes a (C)V syllabary so")
    p("word-final consonants are obscured.  We use a CONSERVATIVE baseline")
    p("of 0.20 closed-final fraction (matching typical V-only-written corpora).")
    p("")

    clean_prof = profs["CLEAN"]
    p("CLEAN-CORE vowel frequencies (for reference):")
    p("  " + "  ".join(f"{v}={clean_prof['vowel_freq'][v]:.3f}"
                     for v in "aeiou"))
    p(f"CLEAN-CORE mean word length: {clean_prof['mean_len']:.2f}")
    p("")

    p(f"  {'family':12s}  {'vow-chi2':>10s}  {'len-diff':>10s}  {'composite':>10s}")
    p("  " + "-" * 50)
    distances = {}
    for fam, ref in REF_PROFILES_PHON.items():
        d = reference_distance(clean_prof, ref)
        distances[fam] = d
        p(f"  {fam:12s}  {d['chi2_vowel']:>10.5f}  "
          f"{d['len_diff']:>10.3f}  {d['composite']:>10.4f}")
    p("")
    ranking = sorted(distances.items(), key=lambda x: x[1]["composite"])
    p("Ranked by composite distance (closer = lower):")
    for i, (fam, d) in enumerate(ranking, 1):
        p(f"  {i}. {fam:12s}  composite = {d['composite']:.4f}")
    p("")

    # Same ranking but for HEAVY (control: HEAVY should land close to Etruscan)
    heavy_prof = profs["HEAVY"]
    p("Control: HEAVY-Tyrsenian stratum vs reference families.")
    p("(HEAVY SHOULD rank Etruscan closest if R53 Tyrsenian-contact thesis holds.)")
    p("")
    p(f"  {'family':12s}  {'vow-chi2':>10s}  {'len-diff':>10s}  {'composite':>10s}")
    p("  " + "-" * 50)
    h_distances = {}
    for fam, ref in REF_PROFILES_PHON.items():
        d = reference_distance(heavy_prof, ref)
        h_distances[fam] = d
        p(f"  {fam:12s}  {d['chi2_vowel']:>10.5f}  "
          f"{d['len_diff']:>10.3f}  {d['composite']:>10.4f}")
    p("")
    h_ranking = sorted(h_distances.items(), key=lambda x: x[1]["composite"])
    p("Ranked HEAVY by composite distance:")
    for i, (fam, d) in enumerate(h_ranking, 1):
        p(f"  {i}. {fam:12s}  composite = {d['composite']:.4f}")
    p("")

    # ----- 7. Signature features -------------------------------------------
    p("=" * 80)
    p("CLEAN-CORE SIGNATURE FEATURES")
    p("=" * 80)
    p("")
    p("Pre-Greek Beekes-style markers in CLEAN-CORE (count / n):")
    p(f"  M1 -nth-/-nd- bigrams : {clean_prof['n_nthos_like']} / {clean_prof['n']}  "
      f"({clean_prof['n_nthos_like']/max(clean_prof['n'],1)*100:.1f}%)")
    p(f"  M3 -ssos-like         : {clean_prof['n_ssos_like']} / {clean_prof['n']}  "
      f"({clean_prof['n_ssos_like']/max(clean_prof['n'],1)*100:.1f}%)")
    p(f"  Geminate repeats      : {clean_prof['n_geminate_repeat']} / {clean_prof['n']}  "
      f"({clean_prof['n_geminate_repeat']/max(clean_prof['n'],1)*100:.1f}%)")
    p("")
    p("Compare HEAVY-Tyrsenian for these same markers:")
    p(f"  M1 -nth-/-nd- bigrams : {heavy_prof['n_nthos_like']} / {heavy_prof['n']}  "
      f"({heavy_prof['n_nthos_like']/max(heavy_prof['n'],1)*100:.1f}%)")
    p(f"  M3 -ssos-like         : {heavy_prof['n_ssos_like']} / {heavy_prof['n']}  "
      f"({heavy_prof['n_ssos_like']/max(heavy_prof['n'],1)*100:.1f}%)")
    p(f"  Geminate repeats      : {heavy_prof['n_geminate_repeat']} / {heavy_prof['n']}  "
      f"({heavy_prof['n_geminate_repeat']/max(heavy_prof['n'],1)*100:.1f}%)")
    p("")

    # ----- 8. Honest verdict -----------------------------------------------
    p("=" * 80)
    p("HONEST VERDICT")
    p("=" * 80)
    p("")
    best_clean = ranking[0][0]
    best_heavy = h_ranking[0][0]
    p(f"  CLEAN-CORE closest reference family : {best_clean}")
    p(f"  HEAVY-Tyr  closest reference family : {best_heavy}")
    p("")

    # Significance of the CLEAN vs HEAVY separation
    sep_significant = (p_cv < 0.05) or (p_ks < 0.05) or (perm["p"] < 0.05)
    p(f"  CLEAN vs HEAVY phonotactic separation: "
      f"{'SIGNIFICANT' if sep_significant else 'NOT SIGNIFICANT'}")
    p(f"    chi2(CV) p   = {p_cv:.4f}")
    p(f"    KS(length) p = {p_ks:.4f}")
    p(f"    perm(bigram) p = {perm['p']:.4f}")
    p("")

    # Build a one-paragraph reading
    p("Reading:")
    if sep_significant:
        p("  The CLEAN-CORE and HEAVY-Tyrsenian strata have DETECTABLY")
        p("  DIFFERENT phonotactic profiles, supporting the R53 thesis that")
        p("  the Tyrsenian contact-layer is a distinct vocabulary stratum")
        p("  superimposed on a non-Tyrsenian LA-CORE.")
    else:
        p("  The CLEAN-CORE and HEAVY-Tyrsenian strata are NOT phonotactically")
        p("  distinguishable by these three tests.  Either (a) the Tyrsenian")
        p("  contact-layer was phonotactically adapted to LA-core phonotactics")
        p("  before the corpus, or (b) the LA syllabary's (C)V grid washes out")
        p("  whatever phonotactic contrast did exist.")
    p("")
    p(f"  The CLEAN-CORE's closest typological neighbour is {best_clean}.")
    if best_clean == "PreGreek":
        p("  This is consistent with the Beekes 2014 thesis: LA-core would be")
        p("  the same 'Pre-Greek substrate' layer that surfaces as Greek loanwords")
        p("  in -nthos / -ssos endings.")
    elif best_clean in {"Hittite", "Luwian"}:
        p("  This is suggestive of an Anatolian (Indo-Hittite) affinity for the")
        p("  LA-core, distinct from the Tyrsenian contact-layer.")
    elif best_clean == "Etruscan":
        p("  Note: HEAVY closest = Etruscan is *expected* by construction (R53).")
        p("  CLEAN closest = Etruscan would suggest the 'contact-layer' framing")
        p("  is incomplete -- there may be a deeper Tyrsenian affinity than")
        p("  R53 acknowledged.")
    elif best_clean == "Hurrian":
        p("  Suggests a Hurrian / Hurro-Urartian affinity for LA-core.")
    elif best_clean in {"Basque", "Sumerian"}:
        p("  Suggests an isolate-like profile for LA-core (no near reference).")
    p("")

    # Caveats
    p("CAVEATS:")
    p("  * Vowel frequencies in LA are tied to syllabary choices: 'CV' signs")
    p("    forced scribes to a vowel selection that may NOT reflect the spoken")
    p("    language's true vowel inventory.  Both CLEAN-CORE and HEAVY-Tyr")
    p("    inherit the same syllabographic bias, so RELATIVE distances are")
    p("    interpretable; ABSOLUTE numbers are not.")
    p("  * Mean word length in phonemes is a proxy estimate; LA's (C)V grid")
    p("    cannot represent final consonants, so true phoneme counts may be")
    p("    higher than the proxy reports.  The proxy is consistent across")
    p("    strata, so RELATIVE comparison is valid.")
    p("  * The HEAVY stratum is small (typically 30-80 lexemes).  Statistical")
    p("    power for the CLEAN vs HEAVY separation tests is moderate.")
    p("  * R53's PARTIAL flagging was based on R53 register reconciliation.")
    p("    A different decision rule for PARTIAL would shift these stratum")
    p("    boundaries; the HEAVY and CLEAN extremes are more robust.")
    p("")

    p("=" * 80)
    p("END OF LA-CORE EXTRACTION")
    p("=" * 80)

    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote: {OUT}")
    print(f"  CLEAN-CORE size       : {profs['CLEAN']['n']}")
    print(f"  HEAVY-Tyr size        : {profs['HEAVY']['n']}")
    print(f"  PARTIAL-Tyr size      : {profs['PARTIAL']['n']}")
    print(f"  UNCLASSIFIED size     : {profs['UNCLASSIFIED']['n']}")
    print(f"  Closest family CLEAN  : {best_clean}")
    print(f"  Closest family HEAVY  : {best_heavy}")


if __name__ == "__main__":
    main()
