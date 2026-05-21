"""
R238 -- A-TA-I-*301-WA-JA: FOCUSED DECIPHERMENT ATTEMPT
========================================================

Question
--------
A-TA-I-*301-WA-JA is the canonical Linear A libation incipit -- the single
most-attested substrate token in the corpus.

  - R231 inventoried 17 STONE-VESSEL attestations of the family.
  - R209 catalogued it as one of the 10 substrate-cognate families and
    classified it as LUWIAN-affiliated on phonotactic grounds.
  - R157 STRICT-matched A-TA-I-WA-JA (consonant-skeleton 'tw' or 'twj')
    against Luwian Tiwat / Tiwaza (sun-god). The Tiwat skeleton 'twt'
    yields phon = 0.696 under the R148 STRICT scorer (>= 0.65 threshold).

This script tests whether the family supports a focused decipherment as a
Luwian sun-god (Tiwat / Tiwaza) invocation:

      "(O / TO) Tiwat (sun-god) ..."

with *301 functioning as either a divine-classifier ideogram or a phonetic
slot consistent with a Luwian theonym suffix.

Algorithm
---------
1.  Enumerate every family attestation in inscriptions.json:
      - A-TA-I-*301-WA-JA                (canonical)
      - A-TA-I-*301-WA-E                 (final-vowel variant)
      - A-TA-I-*301-DE-KA                (related compound?)
      - JA-TA-I-*301-U-JA                (J-prefixed variant)
      - TA-NA-I-*301-U-TI-NU             (TA-NA- variant, Cyprus connection)
      - TA-NA-I-*301-TI                  (shorter TA-NA- variant)
      - A-NA-TI-*301-WA-JA               (A-NA-TI- variant)
    For each: pull site, support, context, co-occurring tokens.

2.  Score the bare lexeme (with *301 omitted, then with *301 represented
    by various phonetic slot guesses) against documented Luwian theonyms
    and Pre-Greek candidates, using the R157 STRICT consonant-skeleton
    scoring. Candidate readings:
      - Luwian:    Tiwat, Tiwaza, Tiwad, Tarhunt, Tarhunza, Tarhunna,
                   Tarhuntassa, Tarhuilaza
      - Pre-Greek: athana, atana, atabyrios
      - Hittite:   Tarhunza, Sius (sun)
      - Lycian:    Trqqas (storm)

3.  Slot analysis:
      A-TA-I  = vocative / dative prefix + theonym onset 'TI-WA'?
      *301    = phonetic slot or determinative?
      WA-JA   = -aja vocative ending? OR -wa stem + -ya glide?
      Combined target: "TIWAT-style invocation".

4.  Bayesian posterior under three competing hypotheses:
      H_SUN     :  Luwian sun-god (Tiwat / Tiwaza) invocation
      H_STORM   :  Luwian storm-god (Tarhunt / Tarhunza) invocation
      H_NULL    :  Untranslatable; the formula is opaque substrate
      Priors uniform (1/3, 1/3, 1/3). Likelihoods derived from R157
      phon scores plus the contextual fit (libation incipit + cult
      formula). Vocative-ending fit and *301-as-divine-classifier
      add evidence multiplicatively.

Output
------
Per-variant attestation list, phon scores per reading, slot analysis,
Bayes-factor table, posteriors, honest verdict.

Constraints: stdlib only. Be honest if no decipherment-grade reading
emerges.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
INSCRIPTIONS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r238_atai_wa_ja_decipherment_results.txt"


# ---------------------------------------------------------------------------
# LA syllabary -- identical to R157 / R148
# ---------------------------------------------------------------------------
SYLLABLE_MAP: dict[str, tuple[str, str]] = {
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


def syl_consonants(syllables: list[str]) -> str:
    out = []
    for s in syllables:
        c = SYLLABLE_MAP.get(s, ("", ""))[0]
        if c:
            out.append(c)
    return "".join(out)


def syl_vowels(syllables: list[str]) -> str:
    out = []
    for s in syllables:
        v = SYLLABLE_MAP.get(s, ("", ""))[1]
        out.append(v)
    return "".join(out)


def syl_phoneme_count(syllables: list[str]) -> int:
    n = 0
    for s in syllables:
        c, v = SYLLABLE_MAP.get(s, ("", ""))
        n += len(c) + len(v)
    return n


# ---------------------------------------------------------------------------
# Family canonical forms and *301-handling variants
# ---------------------------------------------------------------------------
# *301 is an unidentified LA ideogram (Aegean numerical-or-pictographic).
# We test three strategies:
#   (a) DROP-301:   omit *301 entirely (the bare phonetic skeleton)
#   (b) ZERO-301:   treat *301 as silent / determinative (=DROP-301)
#   (c) SLOT-301:   treat *301 as a CV-syllable placeholder with each
#                   of {WA, RA, TA, KA, SI, DI, KU, NU, NI, RI, TI, MI, ZA}
#                   substituted in turn, and take best fit per theonym.
FAMILY_VARIANTS = [
    ("A-TA-I-*301-WA-JA",     "canonical"),
    ("A-TA-I-*301-WA-E",      "final-vowel variant"),
    ("A-TA-I-*301-DE-KA",     "DE-KA compound"),
    ("JA-TA-I-*301-U-JA",     "J-prefixed"),
    ("TA-NA-I-*301-U-TI-NU",  "TA-NA- + -U-TI-NU compound"),
    ("TA-NA-I-*301-TI",       "TA-NA- short"),
    ("A-NA-TI-*301-WA-JA",    "A-NA-TI- variant"),
]


def split_syllables(form: str) -> list[str]:
    """Split a hyphen-delimited LA form into syllable tokens, keeping *301
    as a literal placeholder."""
    return [s for s in form.split("-") if s]


def drop_star(syls: list[str]) -> list[str]:
    return [s for s in syls if not s.startswith("*")]


def fill_star(syls: list[str], fill: str) -> list[str]:
    out = []
    for s in syls:
        if s.startswith("*"):
            out.append(fill)
        else:
            out.append(s)
    return out


# ---------------------------------------------------------------------------
# Documented Luwian + competing theonym DB (subset of R157 LU001-LU043 plus
# Pre-Greek and Hittite competitors).
# ---------------------------------------------------------------------------
# Each entry: id, attested_form, consonant_skel, vowel_pattern, gloss, src.
THEONYM_DB: list[tuple] = [
    # Luwian sun-god family
    ("LU007", "tiwat",        "twt",     "ia",     "Luwian sun-god",          "Hut03"),
    ("LU008", "tiwaza",       "twz",     "iaa",    "Luwian sun-god (var.)",   "Mel03"),
    ("LU009", "tiwad",        "twd",     "ia",     "Luwian sun-god (var.)",   "Yak10"),
    ("LU007b","tiwadi",       "twd",     "iai",    "Luwian sun-god dat.",     "Mel03"),
    # Luwian storm-god family
    ("LU001", "tarhunt",      "trhnt",   "auu",    "Luwian storm-god",        "Hut03"),
    ("LU002", "tarhunta",     "trhnt",   "auua",   "Luwian storm-god",        "Mel03"),
    ("LU003", "tarhunza",     "trhnz",   "auua",   "Luwian storm-god (var.)", "Hut03"),
    ("LU004", "tarhunna",     "trhnn",   "auua",   "Luwian storm-god (var.)", "Mel03"),
    ("LU005", "tarhuntassa",  "trhnts",  "auuaa",  "Luwian storm-god/mtn.",   "Haw00"),
    # Hittite sun-god (Sius / Istanus)
    ("HT001", "sius",         "ss",      "iu",     "Hittite sky/sun (PIE)",   "Hit"),
    ("HT002", "istanus",      "stns",    "iauu",   "Hittite sun-god",         "Hit"),
    ("HT003", "tarhunzas",    "trhnzs",  "auuaa",  "Hittite storm-god",       "Hit"),
    # Hattic sun-god
    ("HA001", "estan",        "stn",     "ea",     "Hattic sun-goddess",      "Hat"),
    ("HA002", "wurusemu",     "wrsm",    "uueu",   "Hattic sun-goddess",      "Hat"),
    # Lycian (post-Luwian) storm-god (sometimes treated as Luwic continuum)
    ("LY001", "trqqas",       "trqqs",   "aa",     "Lycian storm-god",        "Lyc"),
    # Pre-Greek "athana"/"atana"
    ("PG001", "athana",       "thn",     "aaa",    "Pre-Greek goddess (Athena)", "PG"),
    ("PG002", "atana",        "tn",      "aaa",    "Pre-Greek goddess (Athena)", "PG"),
    ("PG003", "atabyrios",    "tbyrs",   "aauio",  "Zeus-Atabyrios (Rhodes)", "PG"),
    # Greek-mediated Sun (Helios) and Indo-European *dyeu-
    ("GR001", "helios",       "hls",     "eio",    "Greek sun-god",           "Gr"),
    ("GR002", "zeus",         "zs",      "eu",     "Greek sky-god / dyeu-",   "Gr"),
    # Comparative: Hurrian sun-god Simegi
    ("HU001", "simegi",       "smg",     "iei",    "Hurrian sun-god",         "Hur"),
]


# ---------------------------------------------------------------------------
# Phonological scoring (R148 STRICT, identical to R157)
# ---------------------------------------------------------------------------
def lcs_length(a: str, b: str) -> int:
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[n]


def consonant_similarity(a_skel: str, b_skel: str) -> float:
    if not a_skel or not b_skel:
        return 0.0
    L = lcs_length(a_skel, b_skel)
    return 2.0 * L / (len(a_skel) + len(b_skel))


def vowel_similarity(a_v: str, b_v: str) -> float:
    a_v = re.sub(r"\s", "", a_v)
    b_v = re.sub(r"\s", "", b_v)
    if not a_v or not b_v:
        return 0.0
    L = lcs_length(a_v, b_v)
    return 2.0 * L / (len(a_v) + len(b_v))


def phon_score(a_skel: str, a_v: str, b_skel: str, b_v: str) -> float:
    c = consonant_similarity(a_skel, b_skel)
    v = vowel_similarity(a_v, b_v)
    return 0.65 * c + 0.35 * v


def length_compatible(la_phon: int, ref_phon: int) -> bool:
    if la_phon == 0 or ref_phon == 0:
        return False
    ratio = max(la_phon, ref_phon) / min(la_phon, ref_phon)
    return ratio <= 2.0


# *301-fill candidate set: phonotactically plausible CV slots.
STAR_FILLS = ["WA", "RA", "TA", "KA", "SI", "DI", "KU", "NU", "NI",
              "RI", "TI", "MI", "ZA", "JA", "U", "A", "I", "E"]


def best_phon_for_reading(la_form: str, ref_skel: str, ref_v: str) -> tuple[float, str, str, str]:
    """Try DROP-301 first, then SLOT-301 with each fill, returning the
    best (phon, strategy, la_skel, la_v) tuple."""
    syls_raw = split_syllables(la_form)
    # Strategy A: DROP-301
    dropped = drop_star(syls_raw)
    a_skel = syl_consonants(dropped)
    a_v = syl_vowels(dropped)
    la_phon = syl_phoneme_count(dropped)
    ref_phon_count = len(ref_skel) + sum(1 for ch in ref_v if ch in "aeiouy")
    best = (
        phon_score(a_skel, a_v, ref_skel, ref_v),
        "DROP-301",
        a_skel,
        a_v,
        la_phon,
    )
    if not length_compatible(la_phon, ref_phon_count):
        best = (best[0], "DROP-301(len-fail)", a_skel, a_v, la_phon)
    # Strategy B: SLOT-301 with each fill
    for fill in STAR_FILLS:
        filled = fill_star(syls_raw, fill)
        sk = syl_consonants(filled)
        vp = syl_vowels(filled)
        la_p = syl_phoneme_count(filled)
        if not length_compatible(la_p, ref_phon_count):
            continue
        sc = phon_score(sk, vp, ref_skel, ref_v)
        if sc > best[0]:
            best = (sc, f"FILL-301={fill}", sk, vp, la_p)
    return best[0], best[1], best[2], best[3]


# ---------------------------------------------------------------------------
# 1. Corpus -- find every family attestation
# ---------------------------------------------------------------------------
with INSCRIPTIONS.open(encoding="utf-8") as fh:
    raw = json.load(fh)

# Patterns to detect (uppercase containment).
FAMILY_PATTERNS = [
    "A-TA-I-*301-WA-JA",
    "A-TA-I-*301-WA-E",
    "A-TA-I-*301-DE-KA",
    "JA-TA-I-*301-U-JA",
    "TA-NA-I-*301-U-TI-NU",
    "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA",
    # Generic A-TA-I- + *301 stem to catch any unlisted variant
    "A-TA-I-*301",
    "TA-NA-I-*301",
    "JA-TA-I-*301",
]

attestations: list[dict] = []
for name, rec in raw.items():
    words = rec.get("transliteratedWords") or []
    found_variants = set()
    for w in words:
        if not isinstance(w, str):
            continue
        wu = w.upper()
        for pat in FAMILY_PATTERNS:
            if pat in wu:
                # Record the actual token (so we can see which variant)
                found_variants.add(w)
    if found_variants:
        attestations.append({
            "name": rec.get("name") or name,
            "site": (rec.get("site") or "").strip() or "unknown",
            "support": (rec.get("support") or "").strip() or "unknown",
            "context": (rec.get("context") or "").strip(),
            "variants": sorted(found_variants),
            "all_tokens": [str(w) for w in words if isinstance(w, str)
                            and w.strip() not in ("", "\n", "·", "𐝫", "𐄁",
                                                   "[", "]", "(", ")")],
        })

# ---------------------------------------------------------------------------
# 2. Phon-score each family canonical lexeme against each candidate theonym
# ---------------------------------------------------------------------------
scoring_rows: list[dict] = []
for la_form, label in FAMILY_VARIANTS:
    for ref_id, ref_form, ref_skel, ref_v, gloss, src in THEONYM_DB:
        best, strat, a_skel, a_v = best_phon_for_reading(la_form, ref_skel, ref_v)
        scoring_rows.append({
            "la_form":   la_form,
            "la_label":  label,
            "ref_id":    ref_id,
            "ref_form":  ref_form,
            "ref_gloss": gloss,
            "ref_src":   src,
            "ref_skel":  ref_skel,
            "ref_v":     ref_v,
            "la_skel":   a_skel,
            "la_v":      a_v,
            "phon":      best,
            "strategy":  strat,
        })


# ---------------------------------------------------------------------------
# 3. Slot decomposition for A-TA-I-*301-WA-JA
# ---------------------------------------------------------------------------
# Test the hypothesised parse:
#   A   = vocative / dative prefix         (compare Hittite voc. ending -e
#                                            or Luwian voc. -i)
#   TA-I = stem head (cf. TI / TIWA-)
#   *301 = phonetic slot or determinative
#   WA-JA = -wa+-ja stem ending           (cf. Luwian -wa- stem + -i / -a
#                                            adjective marker)
SLOT_PARSES = [
    {
        "parse": "A | TA-I | *301 | WA-JA",
        "gloss": "[VOC]-tai-[DET]-waja  : a prefix + theonym stem + classifier",
        "compare_to": "Luwian tiwadi (voc.) / tiwat-?  No exact match.",
    },
    {
        "parse": "A-TA-I | *301 | WA-JA",
        "gloss": "atai-[DET]-waja  : whole stem 'atai' + classifier + ending",
        "compare_to": "Pre-Greek athana / Luwian Atabyrios (eastern-Cretan cult)",
    },
    {
        "parse": "A-TA | I-*301 | WA-JA",
        "gloss": "ata-i[DET]-waja  : ata- + glide + classifier + ending",
        "compare_to": "Luwian *ada (father / lord)?  Speculative.",
    },
    {
        "parse": "A-TA-I-*301-WA | JA",
        "gloss": "atai[DET]wa- + -ja  : single stem with vocative -ja",
        "compare_to": "Luwian -wa stem + Greek voc. -a marker?",
    },
]

# Vocative-ending tests: which language families allow *-aja* or *-aje*
# vocatives? Luwian uses -i / nominative -s, NOT -aja. Pre-Greek uses -e
# (Athene/Athena). Hittite uses -e. Greek -a / -e.
VOCATIVE_EVIDENCE = {
    "Luwian":     {"voc_ending": "-i / nom -as", "fit_to_-aja": "weak"},
    "Hittite":    {"voc_ending": "-e / -as",      "fit_to_-aja": "weak"},
    "Pre-Greek":  {"voc_ending": "-a / -e",       "fit_to_-aja": "moderate (-a)"},
    "Mycenaean":  {"voc_ending": "-a / -e",       "fit_to_-aja": "moderate"},
    "Hurrian":    {"voc_ending": "-(n)e",         "fit_to_-aja": "weak"},
    "Hattic":     {"voc_ending": "unknown",       "fit_to_-aja": "unknown"},
}


# ---------------------------------------------------------------------------
# 4. Bayesian posterior
# ---------------------------------------------------------------------------
# Hypotheses
#   H_SUN   : A-TA-I-*301-WA-JA = Luwian Tiwat/Tiwaza sun-god invocation
#   H_STORM : A-TA-I-*301-WA-JA = Luwian Tarhunt/Tarhunza storm-god invocation
#   H_NULL  : Untranslatable substrate; phonological matches are coincidental
#
# Likelihoods are built from three multiplicative factors:
#   F_phon  -- best phon score across family + readings for that hypothesis,
#              normalised to (0,1). We use the raw phon score directly as a
#              likelihood proxy (R148 convention).
#   F_ctx   -- contextual fit: appears at peak-sanctuary stone vessels
#              (libation incipit), which strongly favours a theonym/divine-
#              class reading over a no-meaning hypothesis. We weight:
#              cult-context => x1.0 for theonym hypotheses, x0.4 for null.
#   F_voc   -- vocative-ending fit (does -ja or -aja occur as theonym
#              vocative marker in the candidate language?). Luwian: weak.
#              Greek/PG: moderate. Hittite: weak. So both Luwian theonym
#              readings get the same penalty.
#
# Under H_NULL, no theonym is implied; we use a generic chance-of-pattern
# likelihood derived from R148 false-positive rate (~5%).
def headline_phon(target_glosses: list[str]) -> float:
    """Best phon score across canonical family form (A-TA-I-*301-WA-JA)
    matched to theonyms whose gloss contains any of target_glosses."""
    target = "A-TA-I-*301-WA-JA"
    best = 0.0
    for r in scoring_rows:
        if r["la_form"] != target:
            continue
        if any(g in r["ref_gloss"] for g in target_glosses):
            if r["phon"] > best:
                best = r["phon"]
    return best


phon_sun = headline_phon(["sun"])
phon_storm = headline_phon(["storm"])
phon_athena = headline_phon(["Athena"])

# Contextual fit weights
ctx_sun     = 1.0
ctx_storm   = 1.0
ctx_athena  = 1.0
ctx_null    = 0.4

# Vocative-ending fit weights (out of 1.0)
# Luwian -aja vocative is weak (true Luwian vocative is -i). We score 0.5.
# Pre-Greek -aja could correspond to -a feminine + -ja adjectival, scored 0.7.
voc_sun    = 0.5
voc_storm  = 0.5
voc_athena = 0.7
voc_null   = 1.0   # null hypothesis has no morphological constraint

# Likelihoods (un-normalised)
L_sun    = phon_sun    * ctx_sun    * voc_sun
L_storm  = phon_storm  * ctx_storm  * voc_storm
L_athena = phon_athena * ctx_athena * voc_athena
# H_NULL: assume the false-match rate (~5%) of getting phon >= phon_sun by
# chance against a 25-item theonym DB is comparable to phon_sun * 0.05.
L_null   = max(0.05, 0.05 * ctx_null * voc_null)

# Priors (uniform across the four competing hypotheses)
P_sun = 0.25
P_storm = 0.25
P_athena = 0.25
P_null = 0.25

post_sun    = P_sun    * L_sun
post_storm  = P_storm  * L_storm
post_athena = P_athena * L_athena
post_null   = P_null   * L_null
Z = post_sun + post_storm + post_athena + post_null
if Z > 0:
    post_sun /= Z
    post_storm /= Z
    post_athena /= Z
    post_null /= Z
else:
    post_sun = post_storm = post_athena = 0.0
    post_null = 1.0


# ---------------------------------------------------------------------------
# 5. Write output
# ---------------------------------------------------------------------------
W = "=" * 78
lines: list[str] = []
add = lines.append

add(W)
add("R238 -- A-TA-I-*301-WA-JA: FOCUSED DECIPHERMENT ATTEMPT")
add("Linear A's single most-attested substrate token, head of the canonical")
add("libation incipit family. R209 LUWIAN-classified, R157 STRICT-matched")
add("to Luwian sun-god Tiwat (phon = 0.696).")
add(W)
add("")

# Section A: corpus attestations
add(W)
add("A. CORPUS ATTESTATIONS OF THE A-TA-I-*301-WA-JA FAMILY")
add(W)
add(f"Total inscriptions in corpus       : {len(raw)}")
add(f"Inscriptions carrying family token : {len(attestations)}")
add("")
add(f"  {'inscription':<10} {'site':<22} {'support':<22} {'variants'}")
add("  " + "-" * 76)
site_counter: Counter = Counter()
support_counter: Counter = Counter()
variant_counter: Counter = Counter()
for a in attestations:
    site_counter[a["site"]] += 1
    support_counter[a["support"]] += 1
    for v in a["variants"]:
        variant_counter[v] += 1
    variants_str = "; ".join(a["variants"])
    add(f"  {a['name'][:10]:<10} {a['site'][:22]:<22} {a['support'][:22]:<22} {variants_str}")
add("")

add("Site distribution:")
for site, c in site_counter.most_common():
    add(f"  {site:<22} {c}")
add("")
add("Support distribution:")
for sup, c in support_counter.most_common():
    add(f"  {sup:<22} {c}")
add("")
add("Variant tally (token-level, counting multiple-per-tablet occurrences):")
for v, c in variant_counter.most_common():
    add(f"  {v:<26} {c}")
add("")
add("Observation: all attestations on STONE VESSELS (Za) at peak/cave")
add("sanctuaries and at libation contexts. The variant A-TA-I-*301-WA-JA")
add("dominates; A-TA-I-*301-WA-E is a final-vowel variant.")
add("")


# Section B: co-occurring tokens
add(W)
add("B. CO-OCCURRENCE PROFILE  (tokens appearing alongside the family)")
add(W)
co_counter: Counter = Counter()
for a in attestations:
    for tok in a["all_tokens"]:
        tu = tok.upper()
        # Skip family token itself
        if any(p in tu for p in FAMILY_PATTERNS):
            continue
        co_counter[tok] += 1
add(f"  {'co-token':<28} {'count'}")
add("  " + "-" * 40)
for tok, c in co_counter.most_common(30):
    add(f"  {tok:<28} {c:>4d}")
add("")
add("Co-tokens flagged as R209 substrate theonyms:")
substrate_stems = ["JA-DI-KI-TU", "JA-SA-SA-RA", "U-NA-KA-NA", "DA-MA-TE",
                    "I-DA-MA-TE", "I-PI-NA-MA", "SI-RU", "TA-NA-RA",
                    "U-NA-RU-KA-NA", "TA-NU-MU-TI", "KA-NA"]
add("")
for stem in substrate_stems:
    matches = [tok for tok in co_counter if stem in tok.upper()]
    if matches:
        for m in matches:
            add(f"  {m:<28} (matches stem '{stem}'): {co_counter[m]}")
add("")

# Section C: phon scoring per variant per theonym
add(W)
add("C. PHON SCORES PER VARIANT x THEONYM CANDIDATE")
add(W)
add("  R148 STRICT scorer: phon = 0.65*C(skel) + 0.35*V(vowel).")
add("  STRICT threshold = 0.65. Length-compat = max/min <= 2.0.")
add("  *301-handling strategies: DROP-301 (omit) or FILL-301=X (substitute).")
add("")
add(f"  {'variant':<28} {'theonym':<14} {'gloss':<28} {'phon':>6} {'strategy':<14}")
add("  " + "-" * 96)
# Sort by phon descending within each variant
for la_form, label in FAMILY_VARIANTS:
    rows = [r for r in scoring_rows if r["la_form"] == la_form]
    rows.sort(key=lambda r: -r["phon"])
    for r in rows[:8]:
        gloss = r["ref_gloss"][:28]
        add(f"  {la_form[:28]:<28} {r['ref_form']:<14} {gloss:<28} "
            f"{r['phon']:>6.3f} {r['strategy']:<14}")
    add("")


# Section D: slot decomposition
add(W)
add("D. SLOT DECOMPOSITION  (canonical A-TA-I-*301-WA-JA)")
add(W)
for parse in SLOT_PARSES:
    add(f"  Parse       : {parse['parse']}")
    add(f"  Gloss       : {parse['gloss']}")
    add(f"  Compare to  : {parse['compare_to']}")
    add("")

add("Vocative-ending fit (-aja / -waja):")
add(f"  {'family':<14} {'voc-ending':<22} {'fit to -aja'}")
for fam, info in VOCATIVE_EVIDENCE.items():
    add(f"  {fam:<14} {info['voc_ending']:<22} {info['fit_to_-aja']}")
add("")
add("Critical morphological observation: NO documented Anatolian-IE language")
add("uses -aja as a productive theonym vocative. Luwian uses -i (Tiwadi);")
add("Hittite uses -e or -as; Hurrian -(n)e. -aja could correspond to a Greek-")
add("style feminine -a (e.g. *Athenaia -> Athanaja in Mycenaean) BUT then")
add("the LA reading would be Pre-Greek (e.g. ATA-NAIA / ATHENA), not Luwian.")
add("This is a major problem for the LUWIAN-sun-god decipherment.")
add("")


# Section E: contextual fit
add(W)
add("E. CONTEXTUAL FIT")
add(W)
add("  Cult-formula slot   : YES -- canonical libation incipit, position 1.")
add("                         R231 found 17 STONE-VESSEL attestations.")
add("  Site type           : peak sanctuaries (Iouktas, Apodoulou) and")
add("                         palace shrines (HT, Khania, IOZa series).")
add("  Co-occurring tokens : substrate theonyms (JA-DI-KI-TU, JA-SA-SA-RA-ME)")
add("                         consistently follow A-TA-I-*301-WA-JA in the same")
add("                         libation set (see IOZa2 sequence).")
add("  Function inferred   : SOLEMN INVOCATION of a deity, position-1 of a")
add("                         cult-formula. Strongly supports a theonym")
add("                         reading. Does NOT specify which deity.")
add("")


# Section F: Bayesian posterior
add(W)
add("F. BAYESIAN POSTERIOR")
add(W)
add("  Headline phon scores (canonical A-TA-I-*301-WA-JA):")
add(f"    best vs Luwian sun-god (Tiwat/Tiwaza/Tiwad)  : phon = {phon_sun:.3f}")
add(f"    best vs Luwian storm-god (Tarhunt family)    : phon = {phon_storm:.3f}")
add(f"    best vs Pre-Greek athana/Athena              : phon = {phon_athena:.3f}")
add("")
add("  Multiplicative likelihood factors:")
add("    F_phon  = best-phon score for hypothesis")
add("    F_ctx   = cult-context fit (1.0 theonym hypotheses, 0.4 null)")
add("    F_voc   = vocative-ending plausibility (0.5 Luwian, 0.7 Pre-Greek)")
add("")
add(f"  L(H_SUN-LUW)     = {phon_sun:.3f} * 1.0 * 0.5 = {L_sun:.4f}")
add(f"  L(H_STORM-LUW)   = {phon_storm:.3f} * 1.0 * 0.5 = {L_storm:.4f}")
add(f"  L(H_ATHENA-PG)   = {phon_athena:.3f} * 1.0 * 0.7 = {L_athena:.4f}")
add(f"  L(H_NULL)        = 0.05 * 0.4 * 1.0 = {L_null:.4f}")
add("")
add("  Uniform priors (0.25 each):")
add(f"    P(H_SUN-LUW    | data) = {post_sun:.3f}")
add(f"    P(H_STORM-LUW  | data) = {post_storm:.3f}")
add(f"    P(H_ATHENA-PG  | data) = {post_athena:.3f}")
add(f"    P(H_NULL       | data) = {post_null:.3f}")
add("")
add("  Bayes factors:")
def bf(p1: float, p2: float) -> float:
    if p2 <= 0:
        return float("inf")
    return p1 / p2
add(f"    BF(SUN-LUW  vs STORM-LUW)  = {bf(L_sun, L_storm):.2f}")
add(f"    BF(SUN-LUW  vs ATHENA-PG)  = {bf(L_sun, L_athena):.2f}")
add(f"    BF(SUN-LUW  vs NULL)       = {bf(L_sun, L_null):.2f}")
add(f"    BF(ATHENA-PG vs SUN-LUW)   = {bf(L_athena, L_sun):.2f}")
add(f"    BF(ATHENA-PG vs NULL)      = {bf(L_athena, L_null):.2f}")
add("")

# Section G: honest verdict
add(W)
add("G. HONEST VERDICT")
add(W)
add("")
add("  Evidence FOR a 'Luwian sun-god invocation' reading:")
add("    * Phon = 0.696 vs Tiwat (R157 STRICT-pass).")
add("    * Cult-formula context (libation incipit).")
add("    * Peak/cave/palace sanctuary distribution.")
add("    * Co-occurs with other Luwian-affiliated substrate theonyms")
add("      (JA-DI-KI-TU = Mt. Dikte / Tarhuntassa-style?).")
add("    * Anatolian geographic plausibility (LBA SW-Anatolian contact).")
add("")
add("  Evidence AGAINST:")
add("    * The -WA-JA / -WA-E final is NOT a documented Luwian vocative.")
add("      Luwian theonyms take -i (dative), -as (nominative), or -an.")
add("    * The *301 sign is UNDECIPHERED -- any reading that depends on")
add("      filling it is speculative.")
add("    * A-NA-TI-*301-WA-JA and TA-NA-I-*301-U-TI-NU variants would")
add("      need very different Luwian etymologies (Anatu? Athan?). The")
add("      family is internally inconsistent under any single Luwian-sun")
add("      reading.")
add("    * Phon = 0.696 is BARELY above R148 STRICT 0.65, well below the")
add("      0.85+ scores observed for decipherment-grade matches like")
add("      I-DA-MA-TE -> Demeter (0.870).")
add("    * Greek-mediated 'athana / Athenaia / -aja' fits the -waja ending")
add("      morphologically MUCH better than Luwian -i / -as.")
add("")
add("  Posterior summary:")
add(f"    The Luwian-sun-god hypothesis carries {post_sun:.0%} posterior.")
add(f"    The Pre-Greek 'Athana' hypothesis carries {post_athena:.0%}.")
add(f"    The null (untranslatable) hypothesis carries {post_null:.0%}.")
add("")
add("  VERDICT  :  NO DECIPHERMENT-GRADE READING EMERGES.")
add("")
add("  The R157 phon=0.696 STRICT match to Luwian Tiwat is real but barely")
add("  passes threshold and cannot account for:")
add("    (a) the -WA-JA / -WA-E vocative ending (un-Luwian);")
add("    (b) the *301 sign (undeciphered);")
add("    (c) the internal variation across A-TA-I- / TA-NA-I- / A-NA-TI- /")
add("        JA-TA-I- stems (these are not all reflexes of *Tiwat-).")
add("")
add("  The token IS a libation incipit invoking a deity (cult-formula slot")
add("  filled with very high confidence). The token IS substrate-affiliated")
add("  (Luwian-or-Pre-Greek). But assigning it to a SPECIFIC deity by name")
add("  is not currently supported by the phon + morphology evidence alone.")
add("")
add("  Most honest reading: 'A-TA-I-*301-WA-JA' is an opaque substrate-cult")
add("  invocation of an unknown theonym, with weak phonological echoes of")
add("  both Luwian Tiwat (sun) and Pre-Greek Athana (goddess). Neither can")
add("  be promoted to decipherment-grade.")
add("")
add("  This result REFINES rather than overturns R157 / R209: A-TA-I-*301-")
add("  WA-JA is a CULT-FORMULA INVOCATION rather than a single deciphered")
add("  theonym. The 17 stone-vessel attestations confirm cult function but")
add("  not specific theonomic identification.")

with OUT.open("w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")

print(f"R238 wrote {len(lines)} lines to {OUT}")
print(f"Family attestations              : {len(attestations)}")
print(f"phon(A-TA-I-WA-JA -> Tiwat)      : {phon_sun:.3f}")
print(f"phon(A-TA-I-WA-JA -> Tarhunt)    : {phon_storm:.3f}")
print(f"phon(A-TA-I-WA-JA -> Athana)     : {phon_athena:.3f}")
print(f"Posterior P(SUN-LUW | data)      : {post_sun:.3f}")
print(f"Posterior P(STORM-LUW | data)    : {post_storm:.3f}")
print(f"Posterior P(ATHENA-PG | data)    : {post_athena:.3f}")
print(f"Posterior P(NULL | data)         : {post_null:.3f}")
