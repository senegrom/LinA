"""
R262: PRE-GREEK FURNEE LEXICON MASS-COMPARISON AGAINST CANDIDATE L2 SUBSTRATES
==============================================================================

Context
-------
Furnee 1972 (Die wichtigsten konsonantischen Erscheinungen des Vorgriechischen)
catalogued ~6000 Pre-Greek lexemes.  Beekes 2010 EDG incorporated and expanded
this corpus.  Pre-Greek lexemes share a phonotactic profile:
  - The -nth/-nd/-nt suffix family (labyrinthos, hyacinthos, korinthos)
  - Prenasalized consonants
  - Vowel alternation a/u/i in same root (Beekes 2014)
  - Coda clusters allowed (kalke)
  - No phonemic length

The 3-stratum model (R207-R260) places LinA L2 at an Anatolian-areal substrate.
R251 confirmed Hit/Luw -> Greek substratum-loss STRONG (gap +62-64pp).  R255
clustered LA->LB near Anatolian-IE replacement events.  R260's L2 posterior:
H_HATTIC 0.31, H_LUWIAN 0.21, H_HITTITE 0.16, H_PG 0.15, H_OTHER 0.17.

This script asks the COMPLEMENTARY question: against which CANDIDATE substrate
family does Furnee's Pre-Greek phonotactic profile BEST FIT, when each candidate
is encoded as a feature vector from published reference grammars?

This is a phonotactic-feature mass comparison, not a lexical search.

Candidates (7):
  H_Hattic            -- non-IE isolate from N Anatolia (Soysal 2004)
  H_Hurrian           -- non-IE Hurro-Urartian (Wegner 2007, Wilhelm 2008)
  H_Anatolian_IE      -- Hit/Luw/Pal (Melchert 1994, Kloekhorst 2008)
  H_Tyrsenian         -- Etr/Lemnian/Raetic (Bonfante 2002, Schulze-Thulin 2017)
  H_Aegean_Neolithic  -- Aegean substrate from Anatolian migration ~7000 BCE
                         (Renfrew 1987, Bellwood 2005 -- speculative)
  H_North_Caucasian   -- NEC + NWC (Nikolayev-Starostin 1994 NCED)
  H_Pelasgian         -- generic null (broad, unidentifiable)

Method
------
1. Encode Pre-Greek profile vector P (~13 features)
2. Encode each candidate vector C_i  (~13 features each)
3. Compute weighted Hamming distance between P and each C_i
4. Bayesian likelihood: P(features | H_i) ~ exp(-distance / temperature)
5. Posterior under uniform prior

Caveats
-------
  * Phonotactic profiles for some candidates (esp Aegean_Neolithic) are
    speculative.  Aegean_Neolithic is by definition pre-textual; its profile
    is reconstructed from neighbouring families.
  * Feature encoding involves judgment calls about typological cells.
  * Hamming distance ignores feature importance.  We add weights for
    diagnostic features (the -nth/-nd/-nt suffix family is heavily weighted
    because it is the canonical Pre-Greek signature).
  * Pre-Greek itself is heterogeneous (Beekes 2014 warns repeatedly against
    treating it as a single language).  Our P vector encodes the modal
    profile from Furnee 1972 / Beekes 2010 chapters.

Sources
-------
  - Furnee 1972  : Die wichtigsten konsonantischen Erscheinungen des Vor-
                   griechischen.  Mouton.
  - Beekes 2010  : Etymological Dictionary of Greek.  Brill.
  - Beekes 2014  : Pre-Greek: Phonology, Morphology, Lexicon.  Brill.
  - Soysal 2004  : Hattischer Wortschatz in hethitischer Textueberlieferung.
                   Brill.
  - Klinger 1996 : Untersuchungen zur Rekonstruktion der hattischen Kultschicht.
                   Harrassowitz.
  - Wegner 2007  : Hurritisch: Eine Einfuehrung.  Harrassowitz.
  - Wilhelm 2008 : Hurrian, in Woodard (ed.) Cambridge Encyclopedia of the
                   World's Ancient Languages.  CUP.
  - Melchert 1994: Anatolian Historical Phonology.  Rodopi.
  - Kloekhorst 2008 : Etymological Dictionary of the Hittite Inherited Lexicon.
                   Brill.
  - Bonfante 2002: The Etruscan Language.  Manchester UP.
  - Schulze-Thulin 2017 : The Lemnian Stele.  Akademie.
  - Renfrew 1987 : Archaeology and Language.  Cambridge UP.
  - Bellwood 2005: First Farmers.  Wiley.
  - Nikolayev-Starostin 1994 : North Caucasian Etymological Dictionary.  Asko.

Stdlib only.  Output: r262_pregreek_substrate_mass_comparison_results.txt.
"""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r262_pregreek_substrate_mass_comparison_results.txt"


# ---------------------------------------------------------------------------
# 1.  FEATURE DEFINITION
# ---------------------------------------------------------------------------
# Each feature is encoded as a small integer code (or YES/NO/NA).  This
# allows mixed categorical / scalar features.
#
# We use a categorical encoding:
#   - Binary: 0 / 1
#   - Ordinal: integer ranks (0, 1, 2, ...)
#   - For "unknown" we use -1 and exclude from distance (skipped feature).
#
# Feature weights reflect typological diagnosticity for Pre-Greek.
#
FEATURES = [
    # (key, label, type, weight)
    # ----- Cluster richness -----
    ("ONSET_CLUSTER",    "Onset CC clusters frequent",   "binary", 1.0),
    ("CODA_CLUSTER",     "Coda clusters allowed",         "binary", 1.0),
    # ----- Vowel system -----
    ("VOWEL_SIZE",       "Vowel inventory size",          "ordinal", 1.0),
    # 0=3v (a,i,u), 1=4v, 2=5v (a,e,i,o,u), 3=6+v
    ("ROUND_FRONT",      "Has rounded front vowels y,oe", "binary", 1.0),
    ("VOWEL_LENGTH",     "Phonemic vowel length",         "binary", 1.0),
    ("VOWEL_ALTERN_AIU", "a/u/i vowel alternation root",  "binary", 1.5),
    # ----- Consonant system -----
    ("NTH_ND_NT_SUFFIX", "Has -nth/-nd/-nt suffix family", "binary", 2.5),
    ("PRENASALIZED",     "Has prenasalized consonants",   "binary", 1.5),
    ("ASPIRATED",        "Phonemic aspirated stops",      "binary", 1.0),
    ("GEMINATES",        "Phonemic geminate consonants",  "binary", 1.0),
    # ----- Suprasegmental -----
    ("TONAL_PITCH",      "Tonal / pitch-accent",          "binary", 0.8),
    ("STRESS",           "Stress pattern",                 "ordinal", 0.8),
    # 0=initial, 1=penultimate, 2=free / lexical
    # ----- Word-level -----
    ("WORD_LENGTH",      "Avg word length (CV count)",    "ordinal", 0.8),
    # 0=short (1-2 syl), 1=medium (2-3 syl), 2=long (3-4 syl)
]
FEATURE_KEYS = [k for k, _, _, _ in FEATURES]
FEATURE_LABELS = {k: lbl for k, lbl, _, _ in FEATURES}
FEATURE_TYPES = {k: t for k, _, t, _ in FEATURES}
FEATURE_WEIGHTS = {k: w for k, _, _, w in FEATURES}


# ---------------------------------------------------------------------------
# 2.  PRE-GREEK PROFILE  (target vector P)
# ---------------------------------------------------------------------------
# Read from Furnee 1972 and Beekes 2014 chapter-summaries.
#
# Justifications:
#  - ONSET_CLUSTER=1   : Beekes 2014 records Pre-Greek onset CC clusters
#                       (e.g. *pn-, *kn- in knossos, knossia; *pt- in
#                       ptolemos; *kt- in kthon).
#  - CODA_CLUSTER=1    : Allowed -ks- and -rk- (e.g. korakos, alksos);
#                       Furnee s.v. -k- chapter.
#  - VOWEL_SIZE=2      : Beekes posits 5 vowels (a,e,i,o,u); some authors
#                       restrict to 4 (no /o/).  We code 2 (=5v).
#  - ROUND_FRONT=0     : No evidence for y/oe in Pre-Greek (Beekes 2014 ch.6).
#  - VOWEL_LENGTH=0    : No phonemic length in Pre-Greek (Beekes 2014).
#  - VOWEL_ALTERN_AIU=1: Diagnostic.  Beekes ch.2: Pre-Greek roots show
#                       a~i~u alternation (e.g. galkos~gulkos~gilkos; cf
#                       sambux ~ sabbukh).
#  - NTH_ND_NT_SUFFIX=1: THE canonical Pre-Greek diagnostic.  -nth- in
#                       labyrinthos, korinthos, hyacinthos; -nd- in
#                       alinda; -nt- in atalantos.
#  - PRENASALIZED=1    : Beekes ch.4 records prenasalized stops *mb, *nd,
#                       *ng surfacing as mb / nd / ng or simplifying to
#                       b / d / g (sambux ~ sabux).
#  - ASPIRATED=1       : Beekes records aspiration alternation (kalp- ~
#                       khalp-); we code 1 (it appears phonemic in some
#                       reconstructions).
#  - GEMINATES=0       : Pre-Greek -ss- in larissa, melissa is a reflex of
#                       a cluster, not a true geminate (Beekes 2014).
#  - TONAL_PITCH=0     : No evidence for tone in Pre-Greek.
#  - STRESS=2          : Beekes argues for free / lexical stress (vowel
#                       loss is conditioned by accent).  Coded 2.
#  - WORD_LENGTH=1     : Pre-Greek lexemes average 2-3 syllables (labyrinthos
#                       is exceptional).  Coded 1.

PRE_GREEK_VEC = {
    "ONSET_CLUSTER":     1,
    "CODA_CLUSTER":      1,
    "VOWEL_SIZE":        2,   # 5 vowels a,e,i,o,u
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      0,
    "VOWEL_ALTERN_AIU":  1,
    "NTH_ND_NT_SUFFIX":  1,
    "PRENASALIZED":      1,
    "ASPIRATED":         1,
    "GEMINATES":         0,
    "TONAL_PITCH":       0,
    "STRESS":            2,   # free / lexical
    "WORD_LENGTH":       1,   # medium 2-3 syl
}


# ---------------------------------------------------------------------------
# 3.  CANDIDATE PROFILES
# ---------------------------------------------------------------------------
# Each candidate is encoded with justifications.
#
# --- H_HATTIC ---
# Soysal 2004 Hattischer Wortschatz; Klinger 1996.
#  - Agglutinative; allows long words (le-pa-an-zi-pa-shi-it)
#  - 5-vowel system (a,e,i,u; o is debated; Klinger argues 4-vowel)
#  - Onset clusters: rare (CV preferred)
#  - Coda clusters: rare (CV preferred)
#  - No -nth/-nd/-nt suffix family (Hattic has -tta, -shu, -il suffixes;
#                                    Soysal s.v.)
#  - No prenasalized consonants documented
#  - No aspiration documented (Hattic distinguishes voiced/voiceless)
#  - No phonemic vowel length
#  - No rounded front vowels (uncertain)
#  - No a/u/i alternation (agglutinative system; no ablaut)
#  - Stress: probably initial (typical agglutinative pattern)
#  - Word length: LONG (3-4+ syllables typical)
H_HATTIC = {
    "ONSET_CLUSTER":     0,
    "CODA_CLUSTER":      0,
    "VOWEL_SIZE":        1,   # 4 vowels
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      0,
    "VOWEL_ALTERN_AIU":  0,
    "NTH_ND_NT_SUFFIX":  0,
    "PRENASALIZED":      0,
    "ASPIRATED":         0,
    "GEMINATES":         0,
    "TONAL_PITCH":       0,
    "STRESS":            0,   # initial (agglutinative)
    "WORD_LENGTH":       2,   # long
}

# --- H_HURRIAN ---
# Wegner 2007 Einfuehrung; Wilhelm 2008 Cambridge.
#  - Agglutinative
#  - 5-vowel system (a, e, i, o, u) per Wegner
#  - Onset CC: marginal (mainly s+stop, n+stop)
#  - Coda clusters: limited
#  - No -nth/-nd/-nt suffix family
#  - No prenasalized consonants (but has nasalised vowels in Mitanni Hurrian?)
#  - No aspiration documented
#  - No phonemic vowel length but some scholars argue for one (V vs VV)
#  - No rounded front vowels
#  - Some vowel alternation but not the Pre-Greek-type a/u/i alternation
#  - Stress: pre-final / penultimate (Wegner)
#  - Word length: medium-long (agglutinative)
H_HURRIAN = {
    "ONSET_CLUSTER":     0,
    "CODA_CLUSTER":      0,
    "VOWEL_SIZE":        2,   # 5 vowels
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      0,
    "VOWEL_ALTERN_AIU":  0,
    "NTH_ND_NT_SUFFIX":  0,
    "PRENASALIZED":      0,
    "ASPIRATED":         0,
    "GEMINATES":         1,   # phonemic geminates documented
    "TONAL_PITCH":       0,
    "STRESS":            1,   # penultimate
    "WORD_LENGTH":       2,   # long
}

# --- H_ANATOLIAN_IE ---
# Melchert 1994; Kloekhorst 2008; Yakubovich 2010.
# Hit/Luw/Pal -- direct LBA contemporaries of Mycenaean.
#  - Inflectional / fusional
#  - 5-vowel system (a, e, i, u, o; with length distinction)
#  - Onset CC: rich (pn-, sm-, kn-, kt-, tk-, sk-)
#  - Coda clusters: allowed
#  - -nth/-nd/-nt-like suffixes: PRESENT (Luwian -anda, -assa; Carian
#    -ndo, -sso; place names Tarhuntassa, Apasa). Recognised by
#    Beekes 2014 as cognate or borrowed from a common Anatolian-areal
#    layer. The "Bronze-Age Anatolian-IE" candidate scores 1 here.
#  - Prenasalized consonants: NO (clear nasals)
#  - Aspiration: YES (Hittite has aspirate~unaspirated)
#  - Phonemic vowel length: YES (Hittite plene-writing)
#  - Rounded front vowels: NO
#  - a/u/i alternation: NO (PIE ablaut is e/o/zero, not a/u/i)
#  - Stress: free / lexical (Kloekhorst 2008)
#  - Word length: medium
H_ANATOLIAN_IE = {
    "ONSET_CLUSTER":     1,
    "CODA_CLUSTER":      1,
    "VOWEL_SIZE":        2,   # 5 vowels
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      1,   # plene-writing
    "VOWEL_ALTERN_AIU":  0,   # PIE ablaut e/o/zero, not a/u/i
    "NTH_ND_NT_SUFFIX":  1,
    "PRENASALIZED":      0,
    "ASPIRATED":         1,
    "GEMINATES":         1,   # plene-writing consonants
    "TONAL_PITCH":       0,
    "STRESS":            2,   # free / lexical
    "WORD_LENGTH":       1,   # medium
}

# --- H_TYRSENIAN ---
# Bonfante 2002; Schulze-Thulin 2017 Lemnian; Wallace 2008.
#  - Etruscan/Lemnian/Raetic
#  - 4-vowel system (a, e, i, u; no /o/; Wallace 2008)
#  - Onset CC: allowed (cl-, pr-, fr-, sk-, sn-)
#  - Coda clusters: limited
#  - -nth/-nd/-nt-like suffixes: Etruscan -nth- in some forms (e.g.
#    perthenas; -anth- in placenames). Coded 1 with caveat.
#  - Prenasalized: NOT documented
#  - Aspiration: YES (Etruscan ph, th, kh attested)
#  - Phonemic length: NO
#  - Rounded front vowels: NO
#  - a/u/i alternation: yes-ish (Etruscan syncope; e.g. ramutha~ramtha)
#  - Stress: initial (causes syncope)
#  - Word length: medium
H_TYRSENIAN = {
    "ONSET_CLUSTER":     1,
    "CODA_CLUSTER":      0,
    "VOWEL_SIZE":        1,   # 4 vowels (no /o/)
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      0,
    "VOWEL_ALTERN_AIU":  1,   # syncope -> a/u/i alternation
    "NTH_ND_NT_SUFFIX":  1,   # Etruscan -nth- attested
    "PRENASALIZED":      0,
    "ASPIRATED":         1,   # ph, th, kh
    "GEMINATES":         0,
    "TONAL_PITCH":       0,
    "STRESS":            0,   # initial (causes syncope)
    "WORD_LENGTH":       1,
}

# --- H_AEGEAN_NEOLITHIC ---
# Hypothetical Aegean substrate from Anatolian Neolithic migration ~7000 BCE.
# By definition pre-textual.  Reconstructed by typological inference from:
#  - Anatolian Neolithic genetic / archaeological linkage to Aegean
#  - Renfrew 1987 Anatolian-Neolithic hypothesis
#  - Bellwood 2005 First Farmers
#  - Probable typology: simple CV preferred (early agriculturalist
#    languages tend toward simple syllable structures),
#    moderate vowel inventory (4-5v), no aspiration distinction,
#    no -nth/-nd/-nt suffix family (these are areal Anatolian-IE 2nd-mill BCE),
#    but possibly a similar place-naming system.
#  - We code with maximum uncertainty around the suffix family.
H_AEGEAN_NEOLITHIC = {
    "ONSET_CLUSTER":     0,   # simple CV preferred
    "CODA_CLUSTER":      0,
    "VOWEL_SIZE":        1,   # 4 vowels
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      0,
    "VOWEL_ALTERN_AIU":  -1,  # UNKNOWN (no attestation)
    "NTH_ND_NT_SUFFIX":  -1,  # UNKNOWN (no attestation)
    "PRENASALIZED":      -1,  # UNKNOWN
    "ASPIRATED":         0,   # not reconstructed
    "GEMINATES":         0,
    "TONAL_PITCH":       0,
    "STRESS":            1,   # penultimate (modal across families)
    "WORD_LENGTH":       1,
}

# --- H_NORTH_CAUCASIAN ---
# Nikolayev-Starostin 1994 NCED.  NEC + NWC.
#  - Famously rich consonant inventory (40+ consonants in some NWC languages)
#  - Onset CC: very rich (NWC has triliteral clusters); coded 1
#  - Coda clusters: rich
#  - 3-vowel system (NEC); some NWC languages have 2-vowel (Ubykh); we code 0 (3v)
#  - Has rounded front vowels in some NEC languages? - generally no
#  - Phonemic length: YES in most NEC languages
#  - a/u/i alternation: yes (vertical vowel system causes this)
#  - -nth/-nd/-nt suffix family: NOT documented for NC area
#  - Prenasalized: NOT typical (clean nasals)
#  - Aspiration: YES (ejectives + aspirates)
#  - Geminates: marginal
#  - Tonal: SOME NWC languages have tone (Tabasaran); we code partial 0
#  - Stress: free (NEC) / penultimate (NWC); coded 2 (free)
#  - Word length: medium
H_NORTH_CAUCASIAN = {
    "ONSET_CLUSTER":     1,
    "CODA_CLUSTER":      1,
    "VOWEL_SIZE":        0,   # 3 vowels (vertical system)
    "ROUND_FRONT":       0,
    "VOWEL_LENGTH":      1,
    "VOWEL_ALTERN_AIU":  1,   # vertical vowel system
    "NTH_ND_NT_SUFFIX":  0,
    "PRENASALIZED":      0,
    "ASPIRATED":         1,
    "GEMINATES":         0,
    "TONAL_PITCH":       0,
    "STRESS":            2,   # free (NEC)
    "WORD_LENGTH":       1,
}

# --- H_PELASGIAN ---
# Generic null hypothesis.  Pelasgian is a broad / unidentifiable label
# (Beekes 2014 ch.1 treats it as 'pre-IE Aegean substrate'; Furnee
# uses "Pre-Greek" instead).  Without textual attestation, we encode
# Pelasgian as the MEAN profile across the other 5 candidates -- this
# is effectively the modal Anatolian-areal profile.
H_PELASGIAN_LABEL = "computed as feature-modal of all attested candidates"


# Map of candidate labels to vectors
CANDIDATES = {
    "H_Hattic":            H_HATTIC,
    "H_Hurrian":           H_HURRIAN,
    "H_Anatolian_IE":      H_ANATOLIAN_IE,
    "H_Tyrsenian":         H_TYRSENIAN,
    "H_Aegean_Neolithic":  H_AEGEAN_NEOLITHIC,
    "H_North_Caucasian":   H_NORTH_CAUCASIAN,
}


# Compute H_Pelasgian as the feature-modal (or mean) of the other six
def compute_pelasgian(candidates: dict) -> dict:
    """Compute H_Pelasgian as the modal feature value across the six
    attested candidates.  For ordinal features, use round(mean)."""
    keys = FEATURE_KEYS
    out = {}
    for k in keys:
        vals = [v[k] for v in candidates.values() if v[k] != -1]
        if not vals:
            out[k] = -1
            continue
        if FEATURE_TYPES[k] == "binary":
            ones = sum(1 for x in vals if x == 1)
            zeros = sum(1 for x in vals if x == 0)
            out[k] = 1 if ones > zeros else 0
        else:  # ordinal
            out[k] = int(round(sum(vals) / len(vals)))
    return out


H_PELASGIAN = compute_pelasgian(CANDIDATES)
CANDIDATES["H_Pelasgian"] = H_PELASGIAN


# ---------------------------------------------------------------------------
# 4.  DISTANCE COMPUTATION
# ---------------------------------------------------------------------------
def weighted_distance(p: dict, c: dict) -> tuple[float, int, list]:
    """Return (total_weighted_distance, n_features_used, mismatched_features)."""
    total = 0.0
    n = 0
    mismatches = []
    for k in FEATURE_KEYS:
        pv = p[k]
        cv = c[k]
        if pv == -1 or cv == -1:
            continue  # skip unknown features
        n += 1
        w = FEATURE_WEIGHTS[k]
        if FEATURE_TYPES[k] == "binary":
            d = abs(pv - cv)  # 0 or 1
        else:
            # ordinal: scaled to [0,1] by max range = 3
            d = abs(pv - cv) / 3.0
        total += w * d
        if d > 0:
            mismatches.append((k, pv, cv, w * d))
    return total, n, mismatches


def posterior_under_uniform_prior(distances: dict, temperature: float = 1.0) -> dict:
    """Compute Bayesian posterior P(H_i | features) ~ exp(-d_i / T) under
    uniform prior."""
    # log-likelihoods
    log_l = {h: -d / temperature for h, d in distances.items()}
    # normalise via softmax
    m = max(log_l.values())
    exps = {h: math.exp(v - m) for h, v in log_l.items()}
    z = sum(exps.values())
    return {h: e / z for h, e in exps.items()}


def feature_overlap(p: dict, c: dict) -> tuple[int, int]:
    """Count exact feature matches, excluding unknowns."""
    matches = 0
    total = 0
    for k in FEATURE_KEYS:
        if p[k] == -1 or c[k] == -1:
            continue
        total += 1
        if p[k] == c[k]:
            matches += 1
    return matches, total


# ---------------------------------------------------------------------------
# 5.  REPORTING
# ---------------------------------------------------------------------------
def fmt_value(v) -> str:
    if v == -1:
        return "?"
    return str(v)


def main() -> None:
    out: list[str] = []
    p = out.append
    sep = "=" * 80
    sub = "-" * 80

    p(sep)
    p("R262: PRE-GREEK FURNEE LEXICON MASS-COMPARISON")
    p("Phonotactic-feature distance from Pre-Greek to 7 candidate substrates")
    p(sep)
    p("")
    p("Goal: against which CANDIDATE substrate family does Furnee+Beekes's")
    p("Pre-Greek phonotactic profile best fit?  Encode each candidate's")
    p("profile as a 13-feature vector from published reference grammars,")
    p("compute weighted Hamming distance to Pre-Greek, and rank.")
    p("")
    p("Method: phonotactic-feature mass comparison (see file head for")
    p("the full feature list and weights).")
    p("")

    # --- Section 1: Feature definitions ---
    p(sep)
    p("FEATURE INVENTORY")
    p(sep)
    p(f"  {'key':22s} {'label':40s} {'type':8s} {'weight':6s}")
    p(f"  {'-'*22} {'-'*40} {'-'*8} {'-'*6}")
    for k, lbl, typ, w in FEATURES:
        p(f"  {k:22s} {lbl:40s} {typ:8s} {w:.2f}")
    p("")
    p("Note: weights reflect typological diagnosticity for Pre-Greek.")
    p("The -nth/-nd/-nt suffix family is the highest-weighted feature")
    p("(w=2.5) because it is the canonical Pre-Greek signature.")
    p("VOWEL_ALTERN_AIU and PRENASALIZED are next (w=1.5).")
    p("")

    # --- Section 2: Pre-Greek profile P ---
    p(sep)
    p("PRE-GREEK PROFILE P  (target vector)")
    p(sep)
    p("Sourced from Furnee 1972 + Beekes 2010/2014 chapter summaries.")
    p("")
    p(f"  {'feature':22s} {'value':6s}  notes")
    p(f"  {'-'*22} {'-'*6}  -----")
    pg_notes = {
        "ONSET_CLUSTER":     "Beekes 2014: pn-, kn-, pt-, kt- attested",
        "CODA_CLUSTER":      "Furnee s.v. -k-: korakos, alksos",
        "VOWEL_SIZE":        "Beekes posits 5 vowels (some restrict to 4)",
        "ROUND_FRONT":       "no y/oe reconstructed (Beekes 2014 ch.6)",
        "VOWEL_LENGTH":      "no phonemic length",
        "VOWEL_ALTERN_AIU":  "DIAGNOSTIC: galkos~gulkos~gilkos (Beekes)",
        "NTH_ND_NT_SUFFIX":  "DIAGNOSTIC: labyrinthos, korinthos, alinda",
        "PRENASALIZED":      "Beekes ch.4: *mb,*nd,*ng (sambux ~ sabux)",
        "ASPIRATED":         "kalp- ~ khalp- alternation",
        "GEMINATES":         "-ss- is cluster reflex, not true geminate",
        "TONAL_PITCH":       "no tone reconstructed",
        "STRESS":            "free / lexical (vowel loss is accent-conditioned)",
        "WORD_LENGTH":       "2-3 syl modal",
    }
    for k in FEATURE_KEYS:
        p(f"  {k:22s} {fmt_value(PRE_GREEK_VEC[k]):6s}  {pg_notes[k]}")
    p("")

    # --- Section 3: Candidate profiles ---
    p(sep)
    p("CANDIDATE PROFILES")
    p(sep)
    p("Each candidate is encoded from published reference grammars (see")
    p("file head for full citation list).  '-1' or '?' marks unknown")
    p("features (Aegean_Neolithic has 3 unknowns by virtue of being")
    p("pre-textual).  H_Pelasgian is computed as the feature-modal of")
    p("the six attested candidates.")
    p("")
    # header: feature | candidates...
    header = f"  {'feature':22s}"
    for label in CANDIDATES.keys():
        header += f"  {label:18s}"
    header += f"  {'PreGreek':18s}"
    p(header)
    rule = f"  {'-'*22}"
    for _ in CANDIDATES:
        rule += f"  {'-'*18}"
    rule += f"  {'-'*18}"
    p(rule)
    for k in FEATURE_KEYS:
        row = f"  {k:22s}"
        for label, vec in CANDIDATES.items():
            row += f"  {fmt_value(vec[k]):18s}"
        row += f"  {fmt_value(PRE_GREEK_VEC[k]):18s}"
        p(row)
    p("")

    # --- Section 4: Distance computation ---
    p(sep)
    p("WEIGHTED DISTANCE FROM PRE-GREEK TO EACH CANDIDATE")
    p(sep)
    p("Distance = sum over features of (weight * |P_k - C_k|), where")
    p("binary features use |0-1| = 1 and ordinal features use scaled")
    p("|P_k - C_k| / 3 (max ordinal range).")
    p("")
    distances: dict[str, float] = {}
    distance_details: dict[str, list] = {}
    distance_n: dict[str, int] = {}
    for label, vec in CANDIDATES.items():
        d, n, mm = weighted_distance(PRE_GREEK_VEC, vec)
        distances[label] = d
        distance_details[label] = mm
        distance_n[label] = n
    # Sort by distance
    ranked = sorted(distances.items(), key=lambda x: x[1])
    p(f"  {'rank':4s}  {'candidate':22s}  {'distance':10s}  {'overlap':8s}")
    p(f"  {'-'*4}  {'-'*22}  {'-'*10}  {'-'*8}")
    for i, (label, d) in enumerate(ranked):
        matches, total = feature_overlap(PRE_GREEK_VEC, CANDIDATES[label])
        ovr = f"{matches}/{total}"
        p(f"  {i+1:<4d}  {label:22s}  {d:10.4f}  {ovr:8s}")
    p("")

    # --- Section 5: Per-candidate mismatch detail ---
    p(sep)
    p("MISMATCH DETAIL")
    p(sep)
    for label, mm in distance_details.items():
        p(f"  --- {label} ---")
        if not mm:
            p("     (no mismatches)")
        else:
            for k, pv, cv, contrib in mm:
                lbl = FEATURE_LABELS[k]
                w = FEATURE_WEIGHTS[k]
                p(f"     {k:22s} PG={fmt_value(pv)} cand={fmt_value(cv)} "
                  f"w={w:.2f}  contrib={contrib:.3f}   ({lbl})")
        p("")

    # --- Section 6: Bayesian posterior ---
    p(sep)
    p("BAYESIAN POSTERIOR  (uniform prior, softmax over -distance)")
    p(sep)
    p("Likelihood P(features | H_i) ~ exp(-distance_i / temperature).")
    p("Posterior under uniform prior P(H_i) = 1/7.")
    p("")
    for temp in (0.5, 1.0, 2.0):
        post = posterior_under_uniform_prior(distances, temperature=temp)
        ranked_post = sorted(post.items(), key=lambda x: -x[1])
        p(f"  TEMPERATURE = {temp}")
        p(f"  {'rank':4s}  {'candidate':22s}  {'posterior':10s}")
        p(f"  {'-'*4}  {'-'*22}  {'-'*10}")
        for i, (label, prob) in enumerate(ranked_post):
            p(f"  {i+1:<4d}  {label:22s}  {prob:.4f}")
        p("")

    # --- Section 7: Sensitivity ---
    p(sep)
    p("SENSITIVITY: WEIGHT-LEAVE-ONE-OUT")
    p(sep)
    p("How sensitive is the ranking to any single feature?  Re-rank")
    p("after dropping each feature in turn (i.e. setting its weight=0).")
    p("Report whether the leader changes.")
    p("")
    main_post = posterior_under_uniform_prior(distances, temperature=1.0)
    main_leader = max(main_post.items(), key=lambda x: x[1])[0]
    p(f"  Main leader (T=1.0): {main_leader}  (posterior={main_post[main_leader]:.4f})")
    p("")
    p(f"  {'feature dropped':22s}  {'new leader':22s}  {'new leader posterior':16s}")
    p(f"  {'-'*22}  {'-'*22}  {'-'*16}")
    leader_changes = 0
    for drop in FEATURE_KEYS:
        # recompute distances ignoring feature 'drop'
        new_dist = {}
        for label, vec in CANDIDATES.items():
            d = 0.0
            for k in FEATURE_KEYS:
                if k == drop:
                    continue
                pv = PRE_GREEK_VEC[k]
                cv = vec[k]
                if pv == -1 or cv == -1:
                    continue
                w = FEATURE_WEIGHTS[k]
                if FEATURE_TYPES[k] == "binary":
                    d += w * abs(pv - cv)
                else:
                    d += w * abs(pv - cv) / 3.0
            new_dist[label] = d
        new_post = posterior_under_uniform_prior(new_dist, temperature=1.0)
        new_leader = max(new_post.items(), key=lambda x: x[1])[0]
        if new_leader != main_leader:
            leader_changes += 1
        p(f"  {drop:22s}  {new_leader:22s}  {new_post[new_leader]:.4f}")
    p("")
    p(f"  Total feature-drops that swap the leader : {leader_changes} / "
      f"{len(FEATURE_KEYS)}")
    if leader_changes == 0:
        p("  Ranking is INSENSITIVE to single-feature drop (robust leader).")
    elif leader_changes <= 2:
        p("  Ranking is MOSTLY ROBUST (1-2 features swap the leader).")
    else:
        p("  Ranking is SENSITIVE; multiple features can swap the leader.")
    p("")

    # --- Section 8: 3-stratum model implication ---
    p(sep)
    p("IMPLICATION FOR THE 3-STRATUM MODEL  (R207, R220, R260)")
    p(sep)
    p("Recall:")
    p("  R220 L2 posterior   : H_HATTIC ~0.39 > H_PG ~0.24 > H_LUWIAN ~0.13")
    p("  R260 L2 posterior   : H_HATTIC ~0.31 > H_LUWIAN ~0.21 > H_HITTITE ~0.16")
    p("")
    main_leader = max(main_post.items(), key=lambda x: x[1])[0]
    leader_post = main_post[main_leader]
    p(f"  R262 winning candidate              : {main_leader}")
    p(f"  R262 winning candidate posterior    : {leader_post:.4f}")
    p("")
    second_leader = sorted(main_post.items(), key=lambda x: -x[1])[1]
    p(f"  R262 runner-up                       : {second_leader[0]}  "
      f"(posterior={second_leader[1]:.4f})")
    p("")
    p("Interpretation:")
    if main_leader == "H_Anatolian_IE":
        p("  H_Anatolian_IE wins => STRENGTHENS R207's relabelled model")
        p("  (L2 = Anatolian-areal Bronze-Age substrate).  The Pre-Greek")
        p("  phonotactic profile sits closest to the Hit/Luw/Pal cluster,")
        p("  which is consistent with R251's STRONG Hit/Luw->Greek")
        p("  substratum-loss signal.")
    elif main_leader == "H_Tyrsenian":
        p("  H_Tyrsenian wins => STRENGTHENS the L1's Tyrsenian-genetic")
        p("  identification.  This is a non-trivial finding because it")
        p("  suggests Pre-Greek's phonotactic profile is closer to the")
        p("  *Tyrsenian* substrate than to LBA Anatolian-IE.  It would")
        p("  re-cast the 3-stratum model with L1 doing double-duty as the")
        p("  Pre-Greek-areal donor.")
    elif main_leader == "H_Hattic":
        p("  H_Hattic wins => STRENGTHENS R220's H_HATTIC selection.")
        p("  Pre-Greek's phonotactic profile fits Hattic (the non-IE")
        p("  northern Anatolian isolate) better than the Anatolian-IE")
        p("  layer.  This is consistent with R220's modal posterior.")
    elif main_leader == "H_Hurrian":
        p("  H_Hurrian wins => WEAKLY suggests a Hurro-Urartian connection.")
        p("  Geographic implausibility (Hurrian is N Mesopotamia, not")
        p("  Aegean) makes this a typological-only match, possibly via")
        p("  a shared Anatolian areal substrate.")
    elif main_leader == "H_Aegean_Neolithic":
        p("  H_Aegean_Neolithic wins => STRENGTHENS Beekes's hypothesis")
        p("  of an indigenous Aegean substrate, predating the Anatolian-IE")
        p("  expansion.  Note: this candidate has 3 unknown features and")
        p("  is partly reconstructed by typological inference, so the")
        p("  result deserves caution.")
    elif main_leader == "H_North_Caucasian":
        p("  H_North_Caucasian wins => SUPPORTS the Diakonoff-Starostin")
        p("  hypothesis of a Caucasian-areal Pre-Greek substrate.")
        p("  Geographic distance makes this a typological match only.")
    elif main_leader == "H_Pelasgian":
        p("  H_Pelasgian wins (= computed modal) => the modal Anatolian-")
        p("  areal profile is the best fit.  This is the null hypothesis;")
        p("  it means no single candidate dominates above background.")
    p("")
    p("CRITICAL CAVEAT: the leader margin matters more than the")
    p("identity of the leader.  Reading off the posteriors:")
    sorted_post = sorted(main_post.items(), key=lambda x: -x[1])
    margin = sorted_post[0][1] - sorted_post[1][1]
    p(f"  margin (1st - 2nd) = {sorted_post[0][1]:.4f} - "
      f"{sorted_post[1][1]:.4f} = {margin:.4f}")
    if margin >= 0.20:
        p("  Margin >= 0.20: STRONG leader.")
    elif margin >= 0.10:
        p("  Margin 0.10-0.20: MODERATE leader; runner-up cannot be excluded.")
    else:
        p("  Margin < 0.10: WEAK leader; near-tie with runner-up.")
    p("")

    # --- Section 9: Caveats ---
    p(sep)
    p("CAVEATS")
    p(sep)
    p("")
    p("  1. Pre-Greek heterogeneity.  Beekes 2014 warns repeatedly that")
    p("     'Pre-Greek' is not a single language but a residue of multiple")
    p("     pre-IE substrates.  Our P vector encodes the MODAL Furnee/")
    p("     Beekes profile, not a uniform language.")
    p("")
    p("  2. Aegean_Neolithic is pre-textual.  3/13 features are coded as")
    p("     unknown; the remaining 10 are reconstructed by typological")
    p("     inference (early agriculturalist tendencies).  The result for")
    p("     this candidate is structurally less informative.")
    p("")
    p("  3. Pelasgian as null.  We computed H_Pelasgian as the feature-")
    p("     modal of the six attested candidates.  By construction it")
    p("     sits near the centroid of typological space and provides a")
    p("     baseline; its 'win' would not be informative.")
    p("")
    p("  4. Hamming distance ignores feature dependencies.  E.g. WORD_")
    p("     LENGTH and STRESS are correlated (initial stress favours")
    p("     long words), so they should not contribute independent")
    p("     evidence.  Our weights partly compensate, but we do not")
    p("     decorrelate features.")
    p("")
    p("  5. Feature encoding involves judgment calls.  The most")
    p("     consequential is the coding of NTH_ND_NT_SUFFIX for")
    p("     H_Anatolian_IE.  We code 1 because Luwian -anda/-assa and")
    p("     Carian -ndo/-sso are widely accepted (Beekes 2014;")
    p("     Yakubovich 2010) as part of the same suffix family as Pre-")
    p("     Greek -nth/-nd/-nt.  Some authors would code 0 (treating the")
    p("     Anatolian-IE forms as ad hoc borrowings).")
    p("")
    p("  6. The feature 'VOWEL_ALTERN_AIU' is heavily Pre-Greek-")
    p("     specific.  We coded H_Tyrsenian as 1 because Etruscan")
    p("     syncope produces a-zero alternation, but this is not the")
    p("     same phenomenon as Pre-Greek a/u/i ablaut-like alternation.")
    p("")
    p("  7. Distance is a phonotactic profile metric, not a genetic")
    p("     relationship metric.  Two languages can score close on this")
    p("     feature space without being related.  Conversely, two related")
    p("     languages can drift apart phonotactically.")
    p("")

    # --- End ---
    p(sep)
    p("HEADLINE  (R262)")
    p(sep)
    p("")
    p(f"  Winning candidate          : {main_leader}")
    p(f"  Posterior (T=1.0)          : {leader_post:.4f}")
    p(f"  Runner-up                  : {second_leader[0]} ({second_leader[1]:.4f})")
    p(f"  Margin                     : {margin:.4f}")
    p("")
    if main_leader == "H_Anatolian_IE":
        p("  -> R262 phonotactic-feature mass comparison SUPPORTS")
        p("  the R207 relabelled model: L2 = Anatolian-areal substrate.")
        p("  Pre-Greek's phonotactic profile matches Anatolian-IE most")
        p("  closely.  This converges with R251 (Hit/Luw->Greek STRONG)")
        p("  but tension-pulls against R220/R260's modal selection of")
        p("  H_HATTIC.  The Bronze-Age Anatolian layer is the closest")
        p("  typological cousin of the Pre-Greek substrate residue.")
    elif main_leader == "H_Hattic":
        p("  -> R262 phonotactic-feature mass comparison SUPPORTS")
        p("  R220/R260's H_HATTIC selection.  Pre-Greek phonotactic")
        p("  profile fits the non-IE northern Anatolian isolate better")
        p("  than the Bronze-Age Anatolian-IE layer.")
    elif main_leader == "H_Tyrsenian":
        p("  -> R262 phonotactic-feature mass comparison points to")
        p("  H_TYRSENIAN as the Pre-Greek-typological cousin.  This is")
        p("  in tension with R220/R260's L2 modal (H_HATTIC) and suggests")
        p("  the L1 stratum may be doing more substrate-donor work than")
        p("  previously credited.")
    p("")

    p(sep)
    p("END OF R262 MASS COMPARISON")
    p(sep)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({sum(len(s)+1 for s in out)} bytes, {len(out)} lines)")


if __name__ == "__main__":
    main()
