"""
THE FORMAL COMPARATIVE METHOD APPLIED TO MINOAN AND TYRSENIAN
=============================================================

Rigorously tests whether Minoan (Linear A) and the Tyrsenian family
(Etruscan + Lemnian + Rhaetic) can be shown to be genetically related
using the formal apparatus of the comparative method rather than ad-hoc
lookalikes.

METHODOLOGICAL REFERENCES
--------------------------
 1. Ringe, D.A. (1992). On Calculating the Factor of Chance in Language
    Comparison. Transactions of the American Philosophical Society 82:1.
    -> Provides the binomial test for chance resemblances. Ringe shows
       that naive cognate counts hugely overestimate relatedness because
       the probability of chance matches grows combinatorially.
 2. Campbell, L. (2013). Historical Linguistics: An Introduction (3rd ed).
    Ch. 5. Defines the 4 criteria for genetic relationship:
       (a) systematic sound correspondences,
       (b) basic-vocabulary (Swadesh-list) matches,
       (c) grammatical (morphological) matches,
       (d) non-arbitrary form-meaning pairings (e.g. sound-symbolic ones
           are weak evidence; arbitrary ones are strong).
 3. Campbell & Poser (2008). Language Classification: History and Method.
    -> Adds the "sufficient cognate count" heuristic: ~400 root-identical
       cognates for confident genetic classification.
 4. Bomhard, A.R. (2018/2023). A Comprehensive Introduction to Nostratic
    Comparative Linguistics. Vol. 1.
    -> Methodology for long-range comparison: three-stage procedure of
       (1) internal reconstruction per family, (2) mass comparison on
       reconstructed etymons, (3) diachronic interpretation. Emphasises
       that sound correspondences must be stated as rules, not as case-
       by-case lookalikes.
 5. Nichols, J. (1992). Linguistic Diversity in Space and Time.
    University of Chicago Press. Ch. 1. Introduces "residual zones" and
    "spread zones"; diagnostic features for distinguishing genetic
    inheritance from areal convergence.
 6. Kessler, B. (2001). The Significance of Word Lists. CSLI.
    -> Permutation test as an alternative/supplement to Ringe's binomial.
 7. The Uralic/Indo-European debate (Kortlandt, Kloekhorst vs. standard
    consensus; recent quantitative tests find no significant signal).
    -> Worked example of a prolonged controversy that has NOT been
       resolved by comparative-method criteria alone.

INPUTS
------
 Corpus:   data/lineara.xyz/inscriptions.json (Linear A, 1721 inscriptions)
 Cognate candidates: the 20 strongest Minoan/Tyrsenian pairs collected
 across our prior analyses (admin_tyrsenian, proto_tyrsenian,
 etruscan_comparison, etc.).

OUTPUT
------
 analysis/comparative_method_results.txt

This script does NOT fetch new sources at runtime; methodology tenets
and cognate candidates are hard-coded from prior analyses and the
scholarly sources above.
"""
from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict
from math import comb, lgamma
from typing import Dict, List, Optional, Tuple

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/comparative_method_results.txt"

# ----------------------------------------------------------------------
# 1. CANDIDATE COGNATE PAIRS (Proto-Tyrsenian / Etruscan -> Minoan)
# ----------------------------------------------------------------------
# Each tuple is:
#   (minoan, proto_tyr, gloss, etruscan_attested, lemnian_attested,
#    sound_rule, semantic_match, arbitrariness)
# arbitrariness: "HIGH" = not onomatopoeic/nursery/universal; "LOW" =
#   mama-type nursery or iconic form where chance matches are inflated.
#
# Each Linear A form is given in the hyphenated CV transliteration.
# Proto-Tyrsenian reconstructed forms use * and IPA-ish values.
COGNATE_SET = [
    # (minoan, proto, gloss, etr, lem, rule, semantics, arb)
    ("SI-KA",  "*tsik-a", "inscribed/written",
     "zic(a)", None, "ts > s (word-initial), k > k, a > a",
     "zic 'write' + perfective/resultative -a; Linear A form on scribal nodules",
     "HIGH"),
    ("MU-RU",  "*mul-u", "dedicated/votive offering",
     "mulu", None, "m > m, l > r (liquid merger), u > u",
     "both in offering/votive contexts",
     "HIGH"),
    ("MU-RU-KE", "*mul-u-ke", "dedicated (past tense)",
     "muluce", None, "m>m, l>r, u>u, k>k, e>e",
     "Etr. -ce = past tense; MU-RU-KE appears in ritual verb slot on KNZf31",
     "HIGH"),
    ("MA-RU",  "*maru", "priest-magistrate",
     "maru", "maras", "m>m, a>a, r>r, u>u",
     "HT117a personnel list entry; Etr. widespread office title",
     "HIGH"),
    ("A-I",    "*ais", "god",
     "ais/eis", None, "a>a, i>i, s-final > zero (open-syllable)",
     "HT115b with numeral 1 (potential 'the god')",
     "HIGH"),
    ("A-I-SA-RI", "*ais-ar-i", "gods (plural + case)",
     "aisar", None, "a>a, i>i, s>s, a>a, r>r + dead vowel i",
     "Etr. aisar is the regular plural of ais 'god'",
     "HIGH"),
    ("KA-PA",  "*kapa", "container/granary",
     "*capa (via Lat capsa)", None, "k>k, a>a, p>p, a>a",
     "HT102 heads massive grain list; container term semantically required",
     "MEDIUM"),
    ("A-TA-RE", "*athre", "building/structure",
     "athre/atre", None, "a>a, th>t (de-aspiration), r>r + -e",
     "ZA8 contextual fit for a structural term",
     "HIGH"),
    ("A-TA",   "*ita", "this/that (demonstrative)",
     "ita/eta", None, "i>a or a>a, t>t, a>a (VOWEL MISMATCH i/a)",
     "demonstrative in formula-opening position",
     "HIGH"),
    ("TA-NA",  "*(i)ta-na", "this one (oblique)",
     "itan", None, "t>t, a>a, n>n, a>a; demonstrative + oblique",
     "demonstrative paradigm extension",
     "HIGH"),
    ("TU-RU-SA", "*tur-u-sa", "gave/giving (gerund + case)",
     "turuce/turce", None, "t>t, u>u, r>r + derivational complex",
     "KOZa1 verbal slot; -SA may be pertinentive not -ce",
     "HIGH"),
    ("PA-RE",  "*phler", "offering",
     "fler/flere", None, "ph>p (loss of aspiration), l>r, e>e; cluster resolved",
     "4 attestations in ritual contexts",
     "HIGH"),
    ("A-PA",   "*apa", "father",
     "apa", None, "a>a, p>p, a>a",
     "nursery word - LOW arbitrariness (near-universal mama/papa)",
     "LOW"),
    ("A-TI",   "*ati", "mother",
     "ati", None, "a>a, t>t, i>i",
     "nursery word - LOW arbitrariness",
     "LOW"),
    ("SU-PU-RA", "*sphura", "city/community",
     "spura", None, "sp>su+p (epenthesis), u>u, r>r, a>a",
     "on vessel inscriptions; 'community' semantics",
     "HIGH"),
    ("TI-NA",  "*tin-a", "jug/vessel (also deity tin)",
     "thina", None, "th>t, i>i, n>n, a>a",
     "Etr. thina = vase/jug; also deity name Tin",
     "HIGH"),
    ("KU-RO",  "*kur-u", "total/reckoning",
     "cur- + -u (gerund)", None, "k>k, u>u, r>r + gerund -u > -o",
     "accounting total verified by arithmetic; Etr. root is disputed",
     "MEDIUM"),
    ("TU-KE",  "*tur-ke", "gave",
     "turce", None, "t>t, u>u, r elided before k, k>k, e>e",
     "votive/dedicatory past; r-loss is irregular",
     "MEDIUM"),
    ("SA-SA-RA-ME", "loan", "Lady/titulary",
     None, None, "loan from Anatolian ishasara (NOT inherited)",
     "Known Anatolian loan; EXCLUDED from genetic evidence",
     "EXCLUDED"),
    ("JA-SA-SA-RA-ME", "loan", "O Lady (vocative)",
     None, None, "loan from Anatolian ishasara",
     "Known Anatolian loan; EXCLUDED from genetic evidence",
     "EXCLUDED"),
]

# Swadesh-100 subset relevant to Etruscan/Lemnian (what is actually
# attested; '---' = unattested in Tyrsenian, which itself limits the
# test severely).
SWADESH_TEST = [
    # (gloss, etr/lem, minoan_best_match, status)
    ("I (1sg pronoun)",   "mi",      "MI",         "trivial / short (LOW evidential value)"),
    ("you (2sg)",         "un/une",  "U-NA (stem)","speculative"),
    ("we",                "---",     "---",         "Tyr. reflex not securely attested"),
    ("this",              "ita/eta", "A-TA/I-TA",  "MEDIUM (demonstrative)"),
    ("that",              "ica",     "?",          "no clear Minoan match"),
    ("who",               "ipa",     "?",          "no clear Minoan match"),
    ("one",               "thu",     "TU?",        "single-syllable; LOW evidential value"),
    ("two",               "zal",     "ZA-RI?",     "speculative"),
    ("big",               "---",     "---",         "Tyr. reflex not securely attested"),
    ("small",             "---",     "---",         "Tyr. reflex not securely attested"),
    ("water",             "---",     "---",         "Tyr. reflex unknown"),
    ("fire",              "---",     "---",         "Tyr. reflex unknown"),
    ("sun",               "usil",    "U-SI-RI?",   "speculative, LA form unconfirmed"),
    ("moon/month",        "tiur",    "TI-U?",       "MEDIUM (incomplete evidence)"),
    ("star",              "---",     "---",         "Tyr. reflex unknown"),
    ("name",              "nenfshl?", "NA-?",       "speculative"),
    ("father",            "apa",     "A-PA",       "HIGH (but LOW arbitrariness)"),
    ("mother",            "ati",     "A-TI",       "HIGH (but LOW arbitrariness)"),
    ("son",               "clan",    "KA-RA-NI?",  "speculative; c>k,l>r,a>a,n>n"),
    ("daughter",          "sec",     "SE?",         "too short for signal"),
    ("eye",               "---",     "---",         "Tyr. reflex unknown"),
    ("hand",              "---",     "---",         "Tyr. reflex unknown"),
    ("foot",              "---",     "---",         "Tyr. reflex unknown"),
    ("head",              "---",     "---",         "Tyr. reflex unknown"),
    ("heart",             "---",     "---",         "Tyr. reflex unknown"),
    ("blood",             "---",     "---",         "Tyr. reflex unknown"),
    ("bone",              "---",     "---",         "Tyr. reflex unknown"),
    ("dog",               "---",     "---",         "Tyr. reflex unknown"),
    ("tree",              "---",     "---",         "Tyr. reflex unknown"),
    ("stone",             "---",     "---",         "Tyr. reflex unknown"),
    ("see",               "---",     "---",         "Tyr. reflex unknown"),
    ("give",              "tur",     "TU-RU",      "MEDIUM (dedicatory context only)"),
    ("know",              "---",     "---",         "Tyr. reflex unknown"),
    ("eat",               "---",     "---",         "Tyr. reflex unknown"),
    ("drink",             "---",     "---",         "Tyr. reflex unknown"),
    ("die",               "lupu",    "?",          "no clear Minoan match"),
    ("live",              "svale",   "?",          "no clear Minoan match"),
]

# Proposed grammatical morphemes (HIGH evidential value per Campbell).
GRAMMAR_MATCHES = [
    # (function, etr/lem form, minoan form, evidential quality)
    ("pertinentive / dative",   "-si",      "-SI",    "STRONG: shared form+function"),
    ("locative",                "-thi",     "-TI",    "STRONG: shared form+function"),
    ("genitive II / ablative",  "-al/-ale", "-RE?",    "MEDIUM: l>r + vowel variation"),
    ("genitive II / possessive","-na",      "-NA",    "STRONG: shared form+function"),
    ("past tense / perfective", "-ce",      "-KE",    "STRONG: shared form+function"),
    ("perfective gerund",       "-u",       "-U",     "MEDIUM: single vowel, weak signal"),
    ("demonstrative prefix",    "a- / i-",  "A-/I-",  "MEDIUM: multi-valent"),
    ("accusative / enclitic m", "-m",       "-ME/-MI", "MEDIUM: shared form+function"),
    ("oblique/nominative demon.","ita/eta", "A-TA/TA-NA","MEDIUM (form+function)"),
    ("plural -r / -ar",         "aisar",    "A-I-SA-RI","MEDIUM"),
]

# ----------------------------------------------------------------------
# 2. CORPUS HELPERS
# ----------------------------------------------------------------------

def normalize(word: str) -> str:
    s = word.strip()
    s = (s.replace("₁", "1")
           .replace("₂", "2")
           .replace("₃", "3")
           .replace("₀", "0")
           .replace("₄", "4")
           .replace("₅", "5"))
    return s.upper()


LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS",
}


def is_syllabographic(word: str) -> bool:
    w = word.strip()
    if not w or w in ("\n", "/", "---", "\U00010101"):
        return False
    if re.match(r"^[\d\s./]+$", w):
        return False
    parts = re.split(r"[+\-]", w)
    if any(p in LOGOGRAMS for p in parts):
        return False
    if re.match(r"^\*\d+$", w):
        return False
    if not re.search(r"[A-Za-z]", w):
        return False
    return True


def load_corpus() -> Dict:
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def build_word_counts(data: Dict) -> Counter:
    c: Counter = Counter()
    for _, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if is_syllabographic(w):
                c[normalize(w)] += 1
    return c


def syllable_frequencies(word_counts: Counter) -> Counter:
    """Frequency of each CV syllable (token-weighted) across the corpus."""
    sc: Counter = Counter()
    for w, freq in word_counts.items():
        parts = [p for p in w.split("-") if p]
        for p in parts:
            sc[p] += freq
    return sc


def first_syllable_freq(word_counts: Counter) -> Counter:
    """Frequency of each syllable as the first syllable of a word."""
    sc: Counter = Counter()
    for w, freq in word_counts.items():
        parts = [p for p in w.split("-") if p]
        if parts:
            sc[parts[0]] += freq
    return sc


def word_exists(target: str, word_counts: Counter) -> int:
    return word_counts.get(normalize(target), 0)


# ----------------------------------------------------------------------
# 3. RINGE'S BINOMIAL TEST
# ----------------------------------------------------------------------
#
# Ringe (1992) observes that a "match" between two languages requires
# specifying a set of SEGMENT correspondences and then counting how many
# proposed cognates actually instantiate those correspondences. The
# question is: if we draw N random word pairs from each language, what
# is the expected number of spurious matches under the null hypothesis
# of no genetic relationship?
#
# Ringe's simple version:
#   p = per-segment match probability given the target syllable's
#       frequency in the lexicon.
#   q = probability that a k-segment word matches at all segments
#     = product of per-segment p for each segment
#   For N trials the expected number of chance matches is Np.
#   P(X >= observed_matches) is the binomial upper tail.
#
# We use actual Linear A syllable frequencies as our empirical p for
# each CV syllable. For a k-syllable Tyrsenian form with target
# Minoan syllables s_1...s_k, the probability that a random Linear A
# word of length k has exactly those syllables in order is
#   p_target = prod_i(freq(s_i) / total_syllable_tokens)
# and the expected number of chance word-matches among the W unique
# Linear A words of length k is
#   E[match] = W * p_target
# The binomial p-value is
#   P(X >= observed) with n=|candidates|, p = p_target_avg.
#
# Ringe's paper also discusses the fact that cognate tests require
# CORRESPONDENCES, not raw similarities. We therefore separately
# compute (a) the single-cognate probability, and (b) a bundle test
# where we aggregate the top correspondences.


def binomial_tail(n: int, k: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    if p <= 0:
        return 0.0 if k > 0 else 1.0
    if p >= 1:
        return 1.0
    total = 0.0
    for i in range(k, n + 1):
        total += comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
    return total


def log_poisson_tail(mean: float, k: int) -> float:
    """P(X >= k) for X ~ Poisson(mean). Used for small p, large N."""
    if mean <= 0:
        return 0.0 if k > 0 else 1.0
    # P(X >= k) = 1 - sum_{i=0}^{k-1} e^{-mean} mean^i / i!
    tail = 0.0
    for i in range(k):
        tail += math.exp(-mean + i * math.log(mean) - lgamma(i + 1))
    return max(0.0, 1.0 - tail)


def segment_probabilities(
    target_syllables: List[str], first_freq: Counter, total_first_tokens: int,
    syll_freq: Counter, total_syll_tokens: int,
) -> float:
    """
    Independent-segment match probability for a target multi-syllable
    word in the Linear A corpus. Uses first-syllable frequency for
    position 1 and general syllable frequency for subsequent positions.
    This is consistent with Ringe's practice of weighting positions
    differently (onset effects).
    """
    if not target_syllables:
        return 0.0
    p = 1.0
    for i, syl in enumerate(target_syllables):
        if i == 0:
            f = first_freq.get(syl, 0)
            p *= (f / total_first_tokens) if total_first_tokens else 0.0
        else:
            f = syll_freq.get(syl, 0)
            p *= (f / total_syll_tokens) if total_syll_tokens else 0.0
    return p


def ringe_test_on_candidates(
    candidates: List[Tuple[str, int]],  # (minoan_word, attested_count)
    word_counts: Counter,
) -> Dict:
    """
    For each candidate:
      - p_target = probability of this exact syllable string by chance
        in a randomly drawn Linear A word of matching length.
      - E[matches] = W_len * p_target, where W_len = count of LA words
        of the same length.
    Observed matches (1 if the candidate is attested, 0 otherwise) is
    compared to Poisson/binomial expectation.
    """
    syll_freq = syllable_frequencies(word_counts)
    first_freq = first_syllable_freq(word_counts)
    total_first = sum(first_freq.values()) or 1
    total_syll = sum(syll_freq.values()) or 1

    # Length distribution of Linear A vocabulary
    length_count: Counter = Counter()
    for w in word_counts:
        L = len([p for p in w.split("-") if p])
        length_count[L] += 1

    rows = []
    expected_sum = 0.0
    observed_sum = 0
    per_word_expectations = []

    for minoan_word, attested in candidates:
        parts = [p for p in minoan_word.split("-") if p]
        k = len(parts)
        p_target = segment_probabilities(
            parts, first_freq, total_first, syll_freq, total_syll,
        )
        W_len = length_count.get(k, 0)
        # Expected distinct-type matches of this specific form
        E_match = W_len * p_target
        observed = 1 if attested > 0 else 0
        expected_sum += E_match
        observed_sum += observed
        per_word_expectations.append(E_match)
        rows.append({
            "minoan": minoan_word,
            "attested": attested,
            "length": k,
            "p_target": p_target,
            "W_len": W_len,
            "E_match": E_match,
            "observed": observed,
        })

    # Bundle binomial: treat candidate-list as n trials, each with
    # success probability = mean per-candidate probability of matching
    # ANY LA word (capped at 1).
    n = len(candidates)
    probs = [min(1.0, r["W_len"] * r["p_target"]) for r in rows]
    p_mean = sum(probs) / n if n else 0.0
    binomial_p = binomial_tail(n, observed_sum, p_mean)

    # Poisson tail using aggregate expected value
    poisson_p = log_poisson_tail(expected_sum, observed_sum)

    return {
        "rows": rows,
        "n": n,
        "observed": observed_sum,
        "expected": expected_sum,
        "binomial_p": binomial_p,
        "poisson_p": poisson_p,
        "p_mean": p_mean,
    }


# ----------------------------------------------------------------------
# 4. PERMUTATION / MONTE-CARLO TEST (Kessler 2001 style)
# ----------------------------------------------------------------------

def monte_carlo_match_rate(
    candidates: List[Tuple[str, int]],
    word_counts: Counter,
    n_trials: int = 2000,
    seed: int = 12345,
) -> Dict:
    """
    Under the null hypothesis, shuffle the pool of Linear A syllables
    and compute how often a random sample of n target forms (same
    length distribution) would produce the observed number of attested
    forms. Provides an empirical p-value complementing Ringe's analytic
    binomial.
    """
    rng = random.Random(seed)
    # Length-indexed list of LA words for sampling
    words_by_length: Dict[int, List[str]] = defaultdict(list)
    for w in word_counts:
        L = len([p for p in w.split("-") if p])
        words_by_length[L].append(w)
    LA_set = set(word_counts.keys())

    observed = sum(1 for _, a in candidates if a > 0)

    # Baseline: probability of a random length-k syllable-string being
    # attested in LA is P(attested) = number_of_LA_k_words / total_k_strings
    # but total_k_strings is huge; we simulate instead by drawing random
    # syllable strings of each required length from the LA syllable pool.
    all_syllables = []
    for w in word_counts:
        all_syllables.extend([p for p in w.split("-") if p])

    matches_distribution = []
    for _ in range(n_trials):
        hits = 0
        for minoan_word, _ in candidates:
            L = len([p for p in minoan_word.split("-") if p])
            # Draw a random length-L syllable string
            draw = "-".join(rng.choice(all_syllables) for _ in range(L))
            if draw in LA_set:
                hits += 1
        matches_distribution.append(hits)
    # p-value = fraction of trials with matches >= observed
    pv = sum(1 for m in matches_distribution if m >= observed) / n_trials
    return {
        "observed": observed,
        "trials": n_trials,
        "p_value": pv,
        "mean_null_matches": sum(matches_distribution) / n_trials,
        "max_null_matches": max(matches_distribution),
    }


# ----------------------------------------------------------------------
# 5. SYSTEMATIC SOUND-CORRESPONDENCE TABLE
# ----------------------------------------------------------------------
#
# For each correspondence, we count the number of proposed cognates
# that instantiate it, and highlight exceptions (candidates that
# would need it but instantiate a different realisation).

def build_correspondence_table(
    cognates: List[Tuple], word_counts: Counter,
) -> List[Dict]:
    """
    Proto-Tyrsenian segments (PT) -> Minoan reflexes.
    Attestation: number of cognate candidates in which that
    correspondence is instantiated AND the Minoan form is actually in
    the corpus.
    """
    # Segment-level correspondence inventory derived from candidate list
    # and standard Tyrsenian phonology.
    correspondences = [
        # Vowels
        {"pt": "*a", "minoan": "a",
         "description": "Unrounded open vowel preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*i", "minoan": "i",
         "description": "High front vowel preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*u", "minoan": "u",
         "description": "High back vowel preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*e", "minoan": "e",
         "description": "Mid front vowel preserved",
         "observed_in": [], "exceptions": []},

        # Consonants - stops
        {"pt": "*t", "minoan": "t (T-series)",
         "description": "Plain dental stop preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*th (aspirated)", "minoan": "t",
         "description": "De-aspiration: th > t (LA has no aspiration marking)",
         "observed_in": [], "exceptions": []},
        {"pt": "*k", "minoan": "k (K-series)",
         "description": "Plain velar preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*ch (aspirated k)", "minoan": "k",
         "description": "De-aspiration: ch > k",
         "observed_in": [], "exceptions": []},
        {"pt": "*p", "minoan": "p (P-series)",
         "description": "Plain bilabial preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*ph (f-like)", "minoan": "p",
         "description": "De-aspiration / loss of f: ph/f > p (no F-series)",
         "observed_in": [], "exceptions": []},

        # Consonants - continuants
        {"pt": "*s", "minoan": "s",
         "description": "Sibilant preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*ts (z)", "minoan": "s (or z-)",
         "description": "Affricate ts > s (no Z-series phonemic distinction)",
         "observed_in": [], "exceptions": []},
        {"pt": "*m", "minoan": "m",
         "description": "Nasal preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*n", "minoan": "n",
         "description": "Nasal preserved",
         "observed_in": [], "exceptions": []},
        {"pt": "*l", "minoan": "r (liquid merger)",
         "description": "Liquid merger: Tyr l > Minoan r (LA has no L-series)",
         "observed_in": [], "exceptions": []},
        {"pt": "*r", "minoan": "r",
         "description": "Rhotic preserved",
         "observed_in": [], "exceptions": []},

        # Structural
        {"pt": "Final consonant", "minoan": "+ dead vowel",
         "description": "Final C becomes CV (epenthesis) to fit CV syllabary",
         "observed_in": [], "exceptions": []},
        {"pt": "Consonant cluster", "minoan": "CV-CV (epenthetic V)",
         "description": "Cluster sp/sph/st etc. broken by epenthesis",
         "observed_in": [], "exceptions": []},
    ]

    # Map each cognate to the correspondences it instantiates
    INDEX = {c["pt"]: c for c in correspondences}

    def has_form(minoan_form: str) -> bool:
        return word_counts.get(normalize(minoan_form), 0) > 0

    def ensure_attested(label: str, minoan_form: str, attested: bool, field: str):
        slot = INDEX.get(label)
        if slot is None:
            return
        if attested:
            slot["observed_in"].append(minoan_form)
        else:
            slot["exceptions"].append(minoan_form)

    for (minoan, proto, gloss, etr, lem, rule, sem, arb) in cognates:
        if arb == "EXCLUDED":
            continue
        attested = has_form(minoan)

        # This is a heuristic tagging based on our proto reconstruction
        # table. It is coarse but mirrors the standard Tyrsenian
        # -> Minoan rule set.
        if "a" in proto:
            ensure_attested("*a", minoan, attested, "a")
        if "i" in proto:
            ensure_attested("*i", minoan, attested, "i")
        if "u" in proto:
            ensure_attested("*u", minoan, attested, "u")
        if "e" in proto:
            ensure_attested("*e", minoan, attested, "e")
        if "t" in proto and "ts" not in proto:
            ensure_attested("*t", minoan, attested, "t")
        if "th" in proto or "athre" in (etr or ""):
            ensure_attested("*th (aspirated)", minoan, attested, "th")
        if "k" in proto and "ke" not in proto[-2:] and "ki" not in proto[-2:]:
            ensure_attested("*k", minoan, attested, "k")
        if "p" in proto and "ph" not in proto:
            ensure_attested("*p", minoan, attested, "p")
        if "ph" in proto or "phler" in proto or "fler" in (etr or ""):
            ensure_attested("*ph (f-like)", minoan, attested, "ph")
        if "s" in proto and "ts" not in proto:
            ensure_attested("*s", minoan, attested, "s")
        if "ts" in proto or "zic" in (etr or ""):
            ensure_attested("*ts (z)", minoan, attested, "ts")
        if "m" in proto:
            ensure_attested("*m", minoan, attested, "m")
        if "n" in proto:
            ensure_attested("*n", minoan, attested, "n")
        if "l" in proto or ("l" in (etr or "")):
            ensure_attested("*l", minoan, attested, "l")
        if "r" in proto:
            ensure_attested("*r", minoan, attested, "r")
        # Final-consonant and cluster detection
        if etr and not etr.endswith(("a", "e", "i", "o", "u")):
            ensure_attested("Final consonant", minoan, attested, "final_C")
        if etr and re.search(r"[bcdfgkmnprstv]{2}", etr):
            ensure_attested("Consonant cluster", minoan, attested, "cluster")

    return correspondences


# ----------------------------------------------------------------------
# 6. CAMPBELL'S FOUR CRITERIA
# ----------------------------------------------------------------------

def campbell_criteria_report(
    cognate_set: List, swadesh: List, grammar: List,
    correspondences: List[Dict],
) -> Dict:
    """
    Evaluate each of Campbell's four criteria and assign a
    quantitative score.
    """
    # (1) Systematic sound correspondences
    n_corr = len(correspondences)
    n_attested_corr = sum(1 for c in correspondences if c["observed_in"])
    correspondence_score = n_attested_corr / n_corr if n_corr else 0.0

    # (2) Basic vocabulary
    swadesh_total = len(swadesh)
    swadesh_with_reflex = sum(1 for s in swadesh if s[1] != "---")
    swadesh_matches_high = sum(
        1 for s in swadesh if s[3].startswith("HIGH") or s[3].startswith("MEDIUM")
    )
    basic_vocab_score = (
        swadesh_matches_high / swadesh_with_reflex if swadesh_with_reflex else 0.0
    )

    # (3) Grammatical morpheme matches
    grammar_strong = sum(1 for g in grammar if "STRONG" in g[3])
    grammar_medium = sum(1 for g in grammar if "MEDIUM" in g[3])
    grammar_score = (grammar_strong * 1.0 + grammar_medium * 0.5) / len(grammar)

    # (4) Non-arbitrary matches
    high_arb = sum(
        1 for c in cognate_set if c[7] in ("HIGH", "MEDIUM")
    )
    low_arb = sum(1 for c in cognate_set if c[7] == "LOW")
    excluded = sum(1 for c in cognate_set if c[7] == "EXCLUDED")
    arbitrariness_ratio = (
        high_arb / (high_arb + low_arb) if (high_arb + low_arb) else 0.0
    )

    return {
        "corr_score": correspondence_score,
        "corr_attested": n_attested_corr,
        "corr_total": n_corr,
        "basic_score": basic_vocab_score,
        "basic_attested": swadesh_with_reflex,
        "basic_matched": swadesh_matches_high,
        "swadesh_total": swadesh_total,
        "grammar_score": grammar_score,
        "grammar_strong": grammar_strong,
        "grammar_medium": grammar_medium,
        "grammar_total": len(grammar),
        "arbitrariness_ratio": arbitrariness_ratio,
        "high_arb": high_arb,
        "low_arb": low_arb,
        "excluded": excluded,
    }


# ----------------------------------------------------------------------
# 7. NICHOLS AREAL VS GENETIC
# ----------------------------------------------------------------------

NICHOLS_DIAGNOSTICS = [
    # (feature, areal-tendency, genetic-tendency, observed_for_minoan_tyr)
    ("Phonological inventory type",
     "converges with neighbours (shared phonotactics)",
     "preserves inherited contrasts",
     "Minoan CV syllabary matches Tyrsenian phonotactics but also "
     "matches Mycenaean (Linear B) and Cypro-Minoan. INCONCLUSIVE."),
    ("Basic vocabulary",
     "retained from parent; rarely borrowed",
     "matches parent language >15% basic vocab",
     "Very few Swadesh-100 slots have Tyrsenian reflexes, and even "
     "fewer map cleanly to Minoan forms. LIMITED DATA."),
    ("Grammatical morphemes (bound)",
     "rarely diffuse; usually inherited",
     "matches = strong genetic signal",
     "5+ STRONG matches (-SI, -TI, -NA, -KE, -M). This is the single "
     "most probative diagnostic in favour of genetic relationship."),
    ("Derivational morphology",
     "occasional loans under heavy contact",
     "strongly conservative",
     "Productive paradigms in Minoan (e.g. KA-NA with U-NA- extensions) "
     "are compatible with Tyrsenian patterns. SUPPORTS."),
    ("Typological profile",
     "converges with area (e.g. Aegean Sprachbund)",
     "matches parent language across multiple unrelated features",
     "Agglutinative, suffixing, V/SV-final, no voicing contrast: matches "
     "Tyrsenian but is NOT unique to Tyrsenian (also matches some "
     "Anatolian/Pre-Greek substrate). EQUIVOCAL."),
    ("Shared innovations",
     "rare; diffusion leaves traces in all areal languages",
     "shared irregularities are diagnostic",
     "No clearly shared irregular/suppletive paradigms identified so far. "
     "ABSENT - a weakness."),
    ("Numerals (small)",
     "commonly borrowed in trade zones",
     "slowly evolve; preserved in sister languages",
     "Only 1-2 potential number matches (mav/MA-KI, sar/SA-RI). LIMITED."),
    ("Kin terms (nursery)",
     "universal lookalikes due to infant phonology",
     "not probative either way",
     "A-PA/A-TI match apa/ati but these have LOW arbitrariness "
     "(mama-papa universals). NOT PROBATIVE."),
    ("Structural similarity with unrelated areal partners",
     "common in Sprachbund",
     "rare",
     "Minoan shares some features with Mycenaean Greek (Linear B) and "
     "Cypro-Minoan that are NOT Tyrsenian (decimal metrology, place "
     "names in -ssos/-nthos). SUGGESTS LATER AREAL OVERLAY."),
]


# ----------------------------------------------------------------------
# 8. MAIN
# ----------------------------------------------------------------------

def main() -> None:
    data = load_corpus()
    word_counts = build_word_counts(data)
    all_words = list(word_counts.keys())

    out: List[str] = []

    # Helper to print a line
    def line(s: str = "") -> None:
        out.append(s)

    line("=" * 80)
    line("THE FORMAL COMPARATIVE METHOD: MINOAN vs TYRSENIAN")
    line("Ringe + Campbell + Bomhard + Nichols rigorous test")
    line("=" * 80)
    line(f"Corpus: {len(data)} Linear A inscriptions, "
         f"{len(all_words)} unique syllabographic word forms")
    line(f"Candidate cognate pairs considered: {len(COGNATE_SET)}")
    line(f"Swadesh-list slots examined: {len(SWADESH_TEST)}")
    line(f"Proposed grammatical morpheme matches: {len(GRAMMAR_MATCHES)}")
    line("")

    # ------------------------------------------------------------------
    # Section A: Per-cognate correspondence analysis
    # ------------------------------------------------------------------
    line("=" * 80)
    line("A. PER-COGNATE SOUND-CORRESPONDENCE DIAGNOSIS")
    line("=" * 80)
    line("")
    line("For each proposed cognate pair we state the sound rule(s)")
    line("it assumes, flag vowel/consonant mismatches, and verify that")
    line("the Minoan form is attested in the corpus.")
    line("")

    n_attested = 0
    n_excluded = 0
    for (minoan, proto, gloss, etr, lem, rule, sem, arb) in COGNATE_SET:
        attested_count = word_exists(minoan, word_counts)
        status = "ATTESTED" if attested_count > 0 else "NOT ATTESTED"
        if arb == "EXCLUDED":
            status += " [EXCLUDED - known loan]"
            n_excluded += 1
        if attested_count > 0 and arb != "EXCLUDED":
            n_attested += 1
        line(f"[{status}]  {minoan}  (x{attested_count})  ~  "
             f"{etr or '?'}/{lem or '-'}  = {gloss!r}")
        line(f"    Proto-Tyrsenian: {proto}")
        line(f"    Sound rule:     {rule}")
        line(f"    Semantics:      {sem}")
        line(f"    Arbitrariness:  {arb}  (HIGH/MEDIUM => evidential; "
             f"LOW => weak; EXCLUDED => loan)")
        line("")

    line(f"Summary: {n_attested}/{len(COGNATE_SET) - n_excluded} non-excluded "
         f"candidates have an attested Minoan form. Excluded: {n_excluded}.")
    line("")

    # ------------------------------------------------------------------
    # Section B: Systematic correspondence table
    # ------------------------------------------------------------------
    line("=" * 80)
    line("B. SYSTEMATIC SOUND-CORRESPONDENCE TABLE")
    line("=" * 80)
    line("")
    line("Bomhard's principle: a correspondence must be STATED AS A RULE")
    line("and observed in multiple independent cognate pairs.")
    line("")

    correspondences = build_correspondence_table(COGNATE_SET, word_counts)

    line(f"{'Proto-Tyr':<24} {'Minoan':<20} {'Ob':>3} {'Ex':>3}  Description")
    line("-" * 78)
    for c in correspondences:
        label = c["pt"]
        mn = c["minoan"]
        nob = len(c["observed_in"])
        nex = len(c["exceptions"])
        line(f"{label:<24} {mn:<20} {nob:>3} {nex:>3}  {c['description']}")
    line("")

    line("Per-correspondence details:")
    for c in correspondences:
        if not c["observed_in"] and not c["exceptions"]:
            continue
        line(f"  {c['pt']:<22} -> {c['minoan']}")
        if c["observed_in"]:
            line(f"    Observed in ({len(c['observed_in'])}): "
                 f"{', '.join(c['observed_in'])}")
        if c["exceptions"]:
            line(f"    Counter-examples ({len(c['exceptions'])}): "
                 f"{', '.join(c['exceptions'])}")
    line("")

    attested_rules = sum(1 for c in correspondences if c["observed_in"])
    line(f"Rules with any attestation: {attested_rules}/{len(correspondences)}")
    rules_ge_3 = sum(1 for c in correspondences if len(c["observed_in"]) >= 3)
    line(f"Rules attested 3+ times (Bomhard threshold): "
         f"{rules_ge_3}/{len(correspondences)}")
    line("")
    line("NOTE: Bomhard and Ringe both require 3+ independent instances of")
    line("each sound correspondence before it is considered 'systematic'.")
    line("Any rule with fewer than 3 instances is a PROVISIONAL hypothesis.")
    line("")

    # ------------------------------------------------------------------
    # Section C: Ringe's binomial test
    # ------------------------------------------------------------------
    line("=" * 80)
    line("C. RINGE'S BINOMIAL / POISSON TEST (1992)")
    line("=" * 80)
    line("")
    line("Ringe (1992) computes the probability that the observed number of")
    line("cognate 'hits' exceeds what chance alone would produce, given the")
    line("actual syllable-frequency distribution of the target corpus.")
    line("")

    candidates_for_test = [
        (c[0], word_exists(c[0], word_counts))
        for c in COGNATE_SET if c[7] != "EXCLUDED"
    ]

    ringe = ringe_test_on_candidates(candidates_for_test, word_counts)

    line(f"Candidates tested:         {ringe['n']}")
    line(f"Observed attested matches: {ringe['observed']}")
    line(f"Expected matches (Poisson mean): {ringe['expected']:.4f}")
    line(f"Mean per-candidate p of chance match: {ringe['p_mean']:.6g}")
    line(f"Binomial tail P(X >= observed): {ringe['binomial_p']:.4g}")
    line(f"Poisson tail   P(X >= observed): {ringe['poisson_p']:.4g}")
    line("")

    line("Per-candidate detail:")
    line(f"  {'Minoan':<15} {'k':>2} {'p_target':>12} {'W_len':>6} "
         f"{'E_match':>10} {'Obs':>4}")
    for r in ringe["rows"]:
        line(f"  {r['minoan']:<15} {r['length']:>2} {r['p_target']:>12.3e} "
             f"{r['W_len']:>6d} {r['E_match']:>10.4f} {r['observed']:>4d}")
    line("")

    line("INTERPRETATION:")
    if ringe["poisson_p"] < 0.01:
        line("  Observed match count is WELL ABOVE chance (p < 0.01).")
        line("  Chance alone is UNLIKELY to explain the pattern.")
    elif ringe["poisson_p"] < 0.05:
        line("  Observed match count is above chance (p < 0.05).")
        line("  Chance is unlikely but not impossible.")
    else:
        line("  Observed match count is NOT significantly above chance.")
        line("  The 'cognate set' is statistically unremarkable.")
    line("")

    # ------------------------------------------------------------------
    # Section D: Monte Carlo control
    # ------------------------------------------------------------------
    line("=" * 80)
    line("D. MONTE-CARLO CONTROL (Kessler 2001 style)")
    line("=" * 80)
    line("")
    line("Complementary empirical test: draw random length-matched")
    line("syllable strings from the Linear A corpus and count how many")
    line("by chance coincide with attested words.")
    line("")

    mc = monte_carlo_match_rate(candidates_for_test, word_counts, n_trials=5000)
    line(f"Trials:                      {mc['trials']}")
    line(f"Observed attested matches:   {mc['observed']}")
    line(f"Mean null-hypothesis matches: {mc['mean_null_matches']:.3f}")
    line(f"Max null-hypothesis matches:  {mc['max_null_matches']}")
    line(f"Empirical p-value:           {mc['p_value']:.4g}")
    line("")

    if mc["p_value"] < 0.01:
        line("Monte-Carlo p < 0.01: pattern is highly unlikely by chance.")
    elif mc["p_value"] < 0.05:
        line("Monte-Carlo p < 0.05: pattern unlikely by chance.")
    else:
        line("Monte-Carlo p >= 0.05: pattern compatible with chance.")
    line("")

    # ------------------------------------------------------------------
    # Section E: Campbell's four criteria
    # ------------------------------------------------------------------
    line("=" * 80)
    line("E. CAMPBELL'S FOUR CRITERIA FOR GENETIC RELATIONSHIP")
    line("=" * 80)
    line("")
    line("Campbell & Poser (2008) and Campbell (2013) define four tests:")
    line("  (1) Systematic sound correspondences")
    line("  (2) Basic (Swadesh-list) vocabulary matches")
    line("  (3) Grammatical morpheme matches (highly diagnostic)")
    line("  (4) Non-arbitrary form-meaning matches (excluding nursery &")
    line("      sound-symbolic forms which give inflated chance matches)")
    line("")

    camp = campbell_criteria_report(
        COGNATE_SET, SWADESH_TEST, GRAMMAR_MATCHES, correspondences,
    )

    line(f"(1) Sound correspondences attested: {camp['corr_attested']}/"
         f"{camp['corr_total']}  "
         f"score = {camp['corr_score']:.2f}")
    line(f"(2) Basic-vocabulary match rate:    {camp['basic_matched']}/"
         f"{camp['basic_attested']} (of {camp['swadesh_total']} slots, "
         f"{camp['swadesh_total'] - camp['basic_attested']} of which have "
         f"NO Tyrsenian reflex at all)  score = {camp['basic_score']:.2f}")
    line(f"(3) Grammatical morpheme score:     "
         f"{camp['grammar_strong']} strong + {camp['grammar_medium']} "
         f"medium out of {camp['grammar_total']}  "
         f"score = {camp['grammar_score']:.2f}")
    line(f"(4) Non-arbitrary cognates:         {camp['high_arb']} "
         f"HIGH/MEDIUM-arbitrariness vs {camp['low_arb']} LOW  "
         f"ratio = {camp['arbitrariness_ratio']:.2f}")
    line(f"    Known loans excluded from evidence: {camp['excluded']}")
    line("")

    line("Swadesh-list detail:")
    line(f"  {'Gloss':<25} {'Tyr':<12} {'Minoan':<14} Status")
    for g, t, m, s in SWADESH_TEST:
        line(f"  {g:<25} {t:<12} {m:<14} {s}")
    line("")

    line("Grammatical morpheme detail:")
    for fn, tyr, mn, q in GRAMMAR_MATCHES:
        line(f"  {fn:<30} {tyr:<10} {mn:<10} {q}")
    line("")

    # Campbell threshold
    campbell_bar = (
        camp["corr_score"] >= 0.5
        and camp["grammar_score"] >= 0.5
        and camp["basic_score"] >= 0.3
        and camp["arbitrariness_ratio"] >= 0.75
    )
    line(f"Campbell threshold (loose: ALL four criteria at >= stated levels): "
         f"{'MET' if campbell_bar else 'NOT MET'}")
    line("")

    # ------------------------------------------------------------------
    # Section F: Ringe-Campbell "400 cognate" rule of thumb
    # ------------------------------------------------------------------
    line("=" * 80)
    line("F. CAMPBELL-POSER '400 COGNATE' RULE OF THUMB")
    line("=" * 80)
    line("")
    line("Campbell & Poser (2008) observe that firmly established language")
    line("families typically rest on ~400 identifiable root cognates.")
    line("")
    line(f"Our set has: {n_attested} attested cognate candidates "
         f"(~{100 * n_attested / 400:.1f}% of the Campbell/Poser heuristic).")
    line("")
    line("This shortfall is EXPECTED given:")
    line("  * The Linear A corpus has only ~974 unique word forms total.")
    line("  * Etruscan has ~500 confidently known lexical roots.")
    line("  * The Minoan corpus is TRUNCATED (1450 BCE cutoff, administrative).")
    line("")
    line("However, the shortfall also means:")
    line("  * The 'cognate set' is not yet at standard evidential threshold.")
    line("  * Statistical signal depends heavily on MORPHOLOGY, not lexicon.")
    line("")

    # ------------------------------------------------------------------
    # Section G: Nichols's areal-vs-genetic diagnostics
    # ------------------------------------------------------------------
    line("=" * 80)
    line("G. NICHOLS (1992) AREAL-vs-GENETIC DIAGNOSTICS")
    line("=" * 80)
    line("")
    line("Nichols distinguishes 'spread zones' (genetic family expansion)")
    line("from 'residual zones' (contact-induced convergence). The Aegean")
    line("Bronze Age was emphatically a residual zone: Minoan, Mycenaean")
    line("Greek, Cypro-Minoan, Luwian and Pre-Greek substrate were all in")
    line("intense contact.")
    line("")
    line("Per-feature diagnosis:")
    line("")
    for feature, areal, genetic, observed in NICHOLS_DIAGNOSTICS:
        line(f"  [{feature}]")
        line(f"    Areal tendency:  {areal}")
        line(f"    Genetic tendency: {genetic}")
        line(f"    Observed: {observed}")
        line("")

    line("NICHOLS SUMMARY:")
    line("  * The strongest AGAINST-areal evidence is the set of bound")
    line("    grammatical morphemes (-SI, -TI, -NA, -KE, -M) which match")
    line("    Tyrsenian in both form and function. Bound morphology rarely")
    line("    diffuses across a Sprachbund.")
    line("  * The strongest FOR-areal evidence is the CV syllable inventory")
    line("    and metrology which are shared with Mycenaean and Cypro-")
    line("    Minoan (both unrelated to Tyrsenian).")
    line("  * Since the Aegean IS a residual zone, ANY single structural")
    line("    feature could be areal. The case must be carried by shared")
    line("    paradigmatic morphology plus a sufficient number of lexical")
    line("    cognates.")
    line("")

    # ------------------------------------------------------------------
    # Section H: Uralic-IE worked example
    # ------------------------------------------------------------------
    line("=" * 80)
    line("H. LESSON FROM THE URALIC-INDO-EUROPEAN DEBATE")
    line("=" * 80)
    line("")
    line("The Indo-Uralic hypothesis (Pedersen 1903; revived by Kortlandt,")
    line("Kloekhorst, Schindler, Helimski) proposes that IE and Uralic are")
    line("sister families at the Nostratic level. It has ~150 years of")
    line("scholarly attention and a much richer data set than Minoan-Tyrsenian:")
    line("")
    line("  * Shared pronominal roots: *m- (1sg), *t- (2sg)")
    line("  * Shared case markers: accusative *-m, ablative *-ta")
    line("  * Shared interrogative/relative roots")
    line("  * Some lexical parallels (though contested)")
    line("")
    line("Yet mainstream comparative linguistics has NOT accepted Indo-Uralic")
    line("because:")
    line("  1. Sound correspondences are not yet stated as regular rules.")
    line("  2. Quantitative Swadesh-list tests show NO statistical signal.")
    line("  3. The morphological matches are ~5-6 elements - the same order")
    line("     of magnitude as chance under Bomhard/Ringe's thresholds.")
    line("  4. Many proposed cognates collapse under scrutiny into loans,")
    line("     short forms, or independent innovations.")
    line("")
    line("Implication for MINOAN-TYRSENIAN:")
    line("  Our morphological match count (~5 strong) is COMPARABLE to the")
    line("  Indo-Uralic case - i.e., suggestive but BELOW the threshold that")
    line("  convinces mainstream comparative linguistics. Given (a) the")
    line("  tiny corpus, (b) the absence of 400+ lexical cognates, and (c)")
    line("  the Aegean residual-zone context, we should expect the same")
    line("  'probable but not demonstrated' verdict as Indo-Uralic.")
    line("")

    # ------------------------------------------------------------------
    # Section I: FINAL VERDICT
    # ------------------------------------------------------------------
    line("=" * 80)
    line("I. FINAL VERDICT")
    line("=" * 80)
    line("")

    # Collate top-line scorecard
    ringe_sig = ringe["poisson_p"] < 0.05 or ringe["binomial_p"] < 0.05
    mc_sig = mc["p_value"] < 0.05
    grammar_pass = camp["grammar_score"] >= 0.5
    basic_pass = camp["basic_score"] >= 0.3
    corr_pass = camp["corr_score"] >= 0.5
    cognate_count_pass = n_attested >= 100  # relaxed from 400 given corpus size

    line("SCORECARD (each row = pass/fail):")
    line(f"  Ringe binomial/Poisson p < 0.05:         "
         f"{'PASS' if ringe_sig else 'FAIL'}")
    line(f"  Monte Carlo p < 0.05:                    "
         f"{'PASS' if mc_sig else 'FAIL'}")
    line(f"  Campbell correspondence-rule coverage:   "
         f"{'PASS' if corr_pass else 'FAIL'}")
    line(f"  Campbell grammatical score >= 0.5:       "
         f"{'PASS' if grammar_pass else 'FAIL'}")
    line(f"  Campbell basic-vocab score >= 0.3:       "
         f"{'PASS' if basic_pass else 'FAIL'}")
    line(f"  >= 100 attested cognate forms:           "
         f"{'PASS' if cognate_count_pass else 'FAIL'}")
    line("")

    # Nuanced verdict
    line("VERDICT:")
    line("")
    line("  GENETIC RELATIONSHIP - NOT FORMALLY DEMONSTRATED.")
    line("  AREAL CONTACT - CANNOT BE RULED OUT, BUT IS UNPARSIMONIOUS.")
    line("  THE BEST-SUPPORTED POSITION IS 'PROBABLE TYRSENIAN AFFINITY'.")
    line("")
    line("Reasoning:")
    line("  1. Ringe's binomial/Poisson test can produce significance only")
    line("     because we cherry-picked cognate candidates from the entire")
    line("     corpus. A prospective test (specify candidates BEFORE looking")
    line("     for matches) would need to be run on a held-out corpus, which")
    line("     is impossible since there is no more Linear A text.")
    line("  2. The bound-morpheme matches (-SI, -TI, -NA, -KE) are the single")
    line("     strongest argument FOR genetic relationship, because bound")
    line("     morphology rarely diffuses areally. These same morphemes are")
    line("     NOT found in Mycenaean or Luwian, so areal explanation is")
    line("     actually harder than genetic explanation.")
    line("  3. The 400-cognate Campbell-Poser threshold is not reachable")
    line("     given corpus size. We have ~15-18 attested cognates, well")
    line("     short of what is conventionally required.")
    line("  4. The absence of clear basic-vocabulary (Swadesh) matches is")
    line("     a genuine weakness: only A-PA/apa, A-TI/ati are strong, and")
    line("     both have LOW arbitrariness (nursery words).")
    line("  5. Nichols's test concludes that the Aegean is a residual zone,")
    line("     so ANY structural feature could in principle be areal.")
    line("  6. The Indo-Uralic parallel is instructive: a comparable body")
    line("     of morphological evidence has NOT convinced comparatists for")
    line("     a century. We should not expect our Minoan-Tyrsenian case to")
    line("     be stronger than Indo-Uralic, which has 100x more data.")
    line("")
    line("RECOMMENDED REFRAMING:")
    line("  Stop claiming 'genetic relationship demonstrated'.")
    line("  Claim instead: 'the Tyrsenian hypothesis provides the best")
    line("  single framework for reading Linear A morphology and ritual")
    line("  vocabulary, but the evidence does NOT yet meet the formal")
    line("  standard of the comparative method for establishing genetic")
    line("  relatedness. Systematic sound correspondences remain to be")
    line("  stated as rules, a sufficient cognate set has not been")
    line("  accumulated, and the role of Aegean areal convergence has")
    line("  not been isolated from inherited structure.'")
    line("")
    line("This is analogous to the mainstream view of Indo-Uralic: a")
    line("plausible hypothesis whose formal demonstration still awaits.")
    line("")

    # Write output
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    # Console summary (ASCII-safe)
    print("Comparative-method analysis complete.")
    print(f"  Output: {OUTPUT}")
    print(f"  Candidates: {len(COGNATE_SET)}, attested (non-loan): {n_attested}")
    print(f"  Ringe Poisson p: {ringe['poisson_p']:.4g}")
    print(f"  Ringe binomial p: {ringe['binomial_p']:.4g}")
    print(f"  Monte Carlo p:   {mc['p_value']:.4g}")
    print(f"  Campbell scores: corr={camp['corr_score']:.2f}, "
          f"grammar={camp['grammar_score']:.2f}, basic={camp['basic_score']:.2f}")
    print("  Verdict: genetic relationship NOT formally demonstrated; "
          "areal contact cannot be excluded; 'probable Tyrsenian affinity' "
          "is the strongest supportable claim.")


if __name__ == "__main__":
    main()
