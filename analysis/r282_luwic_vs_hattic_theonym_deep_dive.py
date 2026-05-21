#!/usr/bin/env python3
"""
R282 -- H_LUWIC vs H_HATTIC THEONYM-LEVEL DEEP DIVE

Question
========
R277 narrowed L2 from H_ANATOLIAN_IE umbrella to H_LUWIC sub-bucket
primarily based on R263's THEONYM_CULT row under R273's symmetric
matcher (Luwic modal 5/5 across variants; Hattic strict rate dropped
to 2.0%).  R279 found that this narrowing is NOT geographically
corroborated by toponyms (Fisher p=1.0).  STATE_R280.md flagged this
as the second top open question.

R282 takes the theonym dimension to a finer-grained test:

  Build TWO HARDER, THEONYM-ONLY inventories.
  - H_LUWIC theonyms     : ~30 Luwic-branch (Luwian/HLuw/Lycian/
                            Lydian/Carian/Cilician) divine names
  - H_HATTIC theonyms    : ~25 Hattic divine names

  Both with the R273 symmetric matcher (min_skel_len=3 on BOTH sides).

  For each LinA libation token (R257 inventory, 51 tokens), find the
  best Luwic vs best Hattic match.  Tally STRONG / PARTIAL / NONE and
  compute the Luwic-vs-Hattic differential.

  This is HARDER than R263 because:
  (a) Theonym-only (drops cult-noun and cult-verb columns where Hattic
      and Luwic overlap heavily, e.g. taua/titai, ahapi/piha).
  (b) Symmetric matcher floor on BOTH sides (kills 2-character
      DIRECT/INFIX matches that drove R263 ASYM).
  (c) Inventories restricted to attested theonyms, not full cult
      vocabularies.

Hypotheses
==========
  H_LUWIC_DOMINANT : Luwic STRONG > Hattic STRONG by >= 3.
                     STRENGTHENS the R277 narrowing.
  H_INDETERMINATE  : Luwic STRONG within 2 of Hattic STRONG.
                     Confirms R279 INDETERMINATE.  Keeps both as
                     competitive L2 hypotheses.
  H_HATTIC_REVERSE : Hattic STRONG > Luwic STRONG.  REVERSES the
                     R277 narrowing; R263 may have been driven by
                     non-theonym cult-vocab artefacts.

Method
======
1.  Lift the R257 / R263 LinA libation inventory (51 tokens).
2.  Build LUWIC_THEONYMS (~30 tokens, theonyms only) and
    HATTIC_THEONYMS (~25 tokens, theonyms only) from:
      Melchert 2003 The Luwians, Hawkins 2000 CHLI, Yakubovich 2010,
      Hutter 2003;
      Klinger 1996, Soysal 2004 Hattischer Wortschatz,
      Kassian-Yakubovich 2002.
3.  R273 symmetric matcher (min_skel_len=3 floored on BOTH sides for
    DIRECT and INFIX/INFIX-REV).
4.  Per LinA token, find the best Luwic theonym match and best Hattic
    theonym match.
5.  Classify each best match as STRONG (DIRECT/INFIX/INFIX-REV with
    both skel-len >= 3) / PARTIAL (any weaker match) / NONE.
6.  Aggregate counts.  Sign-tally and Bayesian LR.

Honest framing
==============
- Many "Luwic" theonyms inherit from older Anatolian roots:
  Tarhunt (Luwic storm-god) descends from Hattic Taru.  This will
  make some LinA tokens score equally on both sides.  We do NOT
  suppress this overlap; we just count strong matches on each side
  separately.
- "Distinctive" Luwic theonyms (Apaliunas, Iyamassis) are FEW.
  "Distinctive" Hattic theonyms (Wurushemu, Halmashuit) are also FEW.
  The test will be data-poor on both sides.
- The R263 THEONYM_CULT 5/5 modal-Luwic finding may have been driven
  by a small number of specific cognate hits (Sarruma, ishuwa,
  titai-as-cult-verb).  R282 looks at theonym-only matches to see
  whether the THEONYM signal alone supports H_LUWIC.

Stdlib only, Python 3.14.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/analysis/r263_luwic_vs_hattic_head_to_head.py
  E:/OneDrive/Coding/LinA/analysis/r273_stricter_floor_retest.py

Output:
  E:/OneDrive/Coding/LinA/analysis/r282_luwic_vs_hattic_theonym_deep_dive_results.txt
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -----------------------------------------------------------------
# 0.  PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = (ROOT / "analysis"
            / "r282_luwic_vs_hattic_theonym_deep_dive_results.txt")


# -----------------------------------------------------------------
# 1.  R257 / R263 LinA LIBATION INVENTORY (51 tokens)
# -----------------------------------------------------------------
LIBATION: List[Tuple[str, str, str]] = [
    # HEADER (9)
    ("A-TA-I-WA-JA",       "HEADER",    "primary libation header"),
    ("A-TA-I-DE-KA",       "HEADER",    "variant header -DE-KA"),
    ("A-NA-TI-WA-JA",      "HEADER",    "variant header A-NA-TI-..."),
    ("JA-TA-I-U-JA",       "HEADER",    "Apodoulou header JA-TA-I-U-JA"),
    ("TA-NA-I-U-TI-NU",    "HEADER",    "Iouktas header"),
    ("I-PI-NA-MA",         "HEADER",    "recurring ritual marker"),
    ("I-PI-NA-MI-NA",      "HEADER",    "Palaikastro variant"),
    ("I-NA-JA-RE-TA",      "HEADER",    "Apodoulou second slot"),
    ("I-NA-JA-PA-QA",      "HEADER",    "Palaikastro second slot"),
    # THEONYM (14)
    ("JA-SA-SA-RA-ME",     "THEONYM",   "primary divine epithet (Lady)"),
    ("A-SA-SA-RA-ME",      "THEONYM",   "initial-vowel variant"),
    ("SA-SA-RA-ME",        "THEONYM",   "short-form variant"),
    ("JA-DI-KI-TE",        "THEONYM",   "Diktean goddess candidate"),
    ("JA-DI-KI-TU",        "THEONYM",   "vocative/locative variant"),
    ("A-DI-KI-TE",         "THEONYM",   "initial-vowel variant"),
    ("DA-MA-TE",           "THEONYM",   "Damater"),
    ("I-DA-MA-TE",         "THEONYM",   "Idaian Mother"),
    ("TA-NA-I-TI",         "THEONYM",   "Psykhro variant"),
    ("U-NA-KA-NA-SI",      "THEONYM",   "recurring post-Sasarame slot"),
    ("U-NA-RU-KA-NA-SI",   "THEONYM",   "variant U-NA-RU-KA-NA-SI"),
    ("U-NA-KA-NA-TI",      "THEONYM",   "Palaikastro variant"),
    ("U-NA-RU-KA-JA-SI",   "THEONYM",   "PKZa12 variant"),
    ("SI-RU-TE",           "THEONYM",   "recurring final-slot ritual term"),
    # TOPONYM (8)
    ("I-DA",               "TOPONYM",   "Mt Ida"),
    ("I-DA-A",             "TOPONYM",   "Kophinas variant I-DA-A"),
    ("I-DA-MI",            "TOPONYM",   "Syme variant I-DA-MI"),
    ("SE-TO-I-JA",         "TOPONYM",   "Prassa toponym"),
    ("KU-PA-NU",           "TOPONYM",   "recurring toponym"),
    ("KU-NI-SU",           "TOPONYM",   "Knossos candidate"),
    ("PA-I-TO",            "TOPONYM",   "Phaistos"),
    ("TU-RU-SA",           "TOPONYM",   "Kophinas toponym"),
    # CULT_VERB (9)
    ("DA-WA",              "CULT_VERB", "verbal stem DA-WA"),
    ("DU-WA-TO",           "CULT_VERB", "verbal slot DU-WA-TO"),
    ("DI-DI-KA-SE",        "CULT_VERB", "verbal form DI-DI-KA-SE"),
    ("RI-QE-TI",           "CULT_VERB", "verbal stem RI-QE-TI"),
    ("WI-TE-JA-MU",        "CULT_VERB", "verbal slot WI-TE-JA-MU"),
    ("U-QE-TI",            "CULT_VERB", "verbal slot U-QE-TI"),
    ("PI-TE-RI",           "CULT_VERB", "verbal slot PI-TE-RI"),
    ("A-KO-A-NE",          "CULT_VERB", "slot A-KO-A-NE"),
    ("JA-PA-QA",           "CULT_VERB", "slot JA-PA-QA"),
    # APPELL (11)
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
# 2.  LUWIC THEONYM INVENTORY (theonyms only; ~30 tokens)
# -----------------------------------------------------------------
# Format: (lexeme, gloss, source).  All entries are DIVINE NAMES from
# Luwic-branch languages: Luwian (CLuw/HLuw), Lycian, Lydian, Carian,
# Cilician.  Sources:
#   Mel93 = Melchert 1993 CLL
#   Mel03 = Melchert 2003 The Luwians
#   Haw00 = Hawkins 2000 CHLI
#   Yak10 = Yakubovich 2010 Sociolinguistics of Luwian
#   Hut03 = Hutter 2003 Aspects of Luwian Religion (chap. in Mel03)
LUWIC_THEONYMS: List[Tuple[str, str, str]] = [
    ("Tarhunzas",    "HLuw storm-god",                                  "Haw00"),
    ("Tarhunt",      "CLuw storm-god",                                  "Mel93"),
    ("Tarhunta",     "Tarhunt variant",                                 "Mel03"),
    ("Tarhuwant",    "Tarhunt variant",                                 "Mel03"),
    ("Trqqas",       "Lycian Tarhunt (Trqqas)",                         "Mel03"),
    ("Trqqnt",       "Lycian Tarhunt 2nd form",                         "Mel03"),
    ("Runtiyas",     "HLuw stag-god",                                   "Haw00"),
    ("Runt",         "CLuw stag-god",                                   "Mel93"),
    ("Kruntiya",     "Lycian stag-god",                                 "Mel03"),
    ("Sanda",        "war-god (Cilician)",                              "Mel03"),
    ("Sandas",       "Sanda s-form",                                    "Mel03"),
    ("Sandes",       "Cilician Sanda variant",                          "Mel03"),
    ("Iyamassis",    "Luwian cult-god (Yalburt)",                       "Yak10"),
    ("Iyamasi",      "Iyamassis variant",                               "Yak10"),
    ("Karhuhas",     "stag-god of Karkemish",                           "Haw00"),
    ("Kubaba",       "mother-goddess of Karkemish",                     "Haw00"),
    ("Kubabas",      "Kubaba s-form",                                   "Haw00"),
    ("Kuwapis",      "HLuw deity",                                      "Mel03"),
    ("Kuwapas",      "Kuwapis variant",                                 "Mel03"),
    ("Apaliunas",    "proto-Apollo (Wilusa treaty)",                    "Mel03"),
    ("Apuluna",      "Apaliunas variant",                               "Mel03"),
    ("Pirwa",        "Luwic stag/horse-god",                            "Mel03"),
    ("Pirwas",       "Pirwa s-form",                                    "Mel03"),
    ("Malis",        "Luwic fate-goddess",                              "Mel03"),
    ("Maliya",       "Luwic river-/mother-goddess",                     "Mel03"),
    ("Malliya",      "Maliya variant",                                  "Mel93"),
    ("Maliyas",      "Maliya s-form",                                   "Mel93"),
    ("Hipatu",       "Luwic Hebat",                                     "Mel03"),
    ("Hebatu",       "consort of storm-god (Luwic)",                    "Mel03"),
    ("Sarruma",      "Luwic-Hurrian mountain-god",                      "Mel03"),
    ("Sharruma",     "Sarruma variant",                                 "Mel03"),
    ("Pihassassi",   "lightning-storm-god (Luwian)",                    "Yak10"),
    ("Wansa",        "Lydian Zeus / Wansa",                             "Mel03"),
    ("Lefs",         "Lydian Zeus",                                     "Mel03"),
    ("Levs",         "Lydian Zeus variant",                             "Mel03"),
    ("Artimu",       "Lydian Artemis",                                  "Mel03"),
    ("Artimus",      "Lydian Artemis s-form",                           "Mel03"),
    ("Pldans",       "Lydian Apollo (= Apaliunas)",                     "Mel03"),
    ("Kandawls",     "Lydian Hermes",                                   "Mel03"),
    ("Tarwiya",      "Luwian deity Tarwiya",                            "Mel93"),
    ("Mussa",        "Lycian deity Mussa",                              "Mel03"),
    ("Karipta",      "Luwian deity Karipta",                            "Mel93"),
    ("Karpa",        "Luwic deity Karpa-/Karpasa-",                     "Mel93"),
    ("Hapantali",    "shepherd-goddess (Luwic/Hattic shared)",          "Mel03"),
    ("Tatis",        "Luwian divine epithet 'of father'",               "Mel93"),
    ("Annari",       "Luwian deity",                                    "Mel93"),
    ("Yarris",       "Luwian war-god / Apaliunas variant",              "Yak10"),
]

assert len(LUWIC_THEONYMS) >= 30, \
    f"expected >= 30 Luwic theonyms, got {len(LUWIC_THEONYMS)}"


# -----------------------------------------------------------------
# 3.  HATTIC THEONYM INVENTORY (theonyms only; ~25 tokens)
# -----------------------------------------------------------------
# Format: (lexeme, gloss, source).
#   Soy04  = Soysal 2004 Hattischer Wortschatz
#   Kli96  = Klinger 1996
#   KaYa02 = Kassian & Yakubovich 2002
HATTIC_THEONYMS: List[Tuple[str, str, str]] = [
    ("Eshtan",       "Hattic sun-god",                                  "Soy04"),
    ("Estan",        "Hattic sun-god variant",                          "Soy04"),
    ("Eshtanu",      "Hattic sun-god u-stem",                           "Soy04"),
    ("Wurushemu",    "Hattic sun-goddess of Arinna",                    "Soy04"),
    ("Wurunshemu",   "Wurushemu variant",                               "Soy04"),
    ("Taru",         "Hattic storm-god (source of Tarhunt root)",       "Soy04"),
    ("Tarus",        "Taru s-form",                                     "Soy04"),
    ("Kashku",       "Hattic moon-god",                                 "Soy04"),
    ("Kasku",        "Kashku variant",                                  "Soy04"),
    ("Telipinu",     "Hattic vegetation-/disappearance-god",            "Soy04"),
    ("Telepinu",     "Telipinu variant",                                "Soy04"),
    ("Halmashuit",   "Hattic throne-goddess",                           "Soy04"),
    ("Halmashuitt",  "Halmashuit variant",                              "Kli96"),
    ("Hashshushar",  "Hattic mother-goddess",                           "Soy04"),
    ("Hashshushara", "Hashshushar full form",                           "Soy04"),
    ("Hashushshar",  "Hashshushar variant",                             "Soy04"),
    ("Kataha",       "Hattic queen-goddess of Ankuwa",                  "Soy04"),
    ("Inara",        "Hattic tutelary goddess",                         "Soy04"),
    ("Inaras",       "Inara s-stem",                                    "Soy04"),
    ("Mezzulla",     "Hattic daughter-goddess",                         "Soy04"),
    ("Hilashshi",    "Hattic courtyard-god",                            "Soy04"),
    ("Tasimmet",     "Hattic weather-deity",                            "Kli96"),
    ("Shulinkatte",  "Hattic war-god",                                  "Soy04"),
    ("Hapantali",    "shepherd-goddess (Luwic/Hattic shared)",          "Soy04"),
    ("Hannahanna",   "Hattic grandmother-goddess",                      "Soy04"),
    ("Lelwani",      "Hattic Underworld deity",                         "Soy04"),
    ("Lelwanis",     "Lelwani s-form",                                  "Soy04"),
    ("Zithariya",    "Hattic tutelary deity",                           "Kli96"),
    ("Pirinkir",     "Hattic-area Ishtar equivalent",                   "Kli96"),
    ("Wurunkatte",   "Hattic vegetation-/war-god",                      "Soy04"),
    ("Wahashuwush",  "Hattic goddess",                                  "Kli96"),
    ("Zilipuri",     "Hattic deity/epithet",                            "Soy04"),
    ("Zashapuna",    "Hattic lordly deity",                             "Soy04"),
]

assert len(HATTIC_THEONYMS) >= 25, \
    f"expected >= 25 Hattic theonyms, got {len(HATTIC_THEONYMS)}"


# -----------------------------------------------------------------
# 4.  R273 SYMMETRIC SKELETON MATCHER (min_skel_len applied to BOTH
#     sides for DIRECT, INFIX, INFIX-REV)
# -----------------------------------------------------------------
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R263/R273 consonant skeleton."""
    s = s.lower()
    s = s.replace("-", "")
    # Romanisation normalisations:
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    # Strip subscripted-sign markers PU2, PA3 etc (digit after letter)
    out_chars = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch.isdigit() or ('0' <= ch <= '9'):
            i += 1
            continue
        # Strip subscript-unicode digits
        if '₀' <= ch <= '₉':
            i += 1
            continue
        if ch == "*":
            j = i + 1
            while j < len(s) and s[j].isdigit():
                j += 1
            i = j
            continue
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            # collapse adjacent identical consonants
            if not out_chars or out_chars[-1] != ch:
                out_chars.append(ch)
        i += 1
    return "".join(out_chars)


def classify_match_symmetric(skel_a: str, skel_b: str, min_len: int) -> str:
    """DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT > NONE.

    R273-style symmetric floor: min_len applies to BOTH sides for
    DIRECT, INFIX, INFIX-REV.  A short side demotes a strong kind to
    PARTIAL (DIRECT-LO / DRIFT-LO).
    """
    if not skel_a or not skel_b:
        return "NONE"
    # DIRECT (symmetric floor)
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        else:
            return "DIRECT-LO"
    # INFIX: source contained in target.  Floor BOTH (the short side
    # is the source here; the target is always >= source length).
    if skel_a in skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX"
        else:
            return "DRIFT-LO"
    # INFIX-REV: target contained in source.
    if skel_b in skel_a:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "INFIX-REV"
        else:
            return "DRIFT-LO"
    # SHARED-STEM: shared substring of length >= 3
    best_sub_len = 0
    for i in range(len(skel_a)):
        for j in range(i + 3, len(skel_a) + 1):
            sub = skel_a[i:j]
            if sub in skel_b and len(sub) > best_sub_len:
                best_sub_len = len(sub)
    if best_sub_len >= 3:
        return "SHARED-STEM"
    # DRIFT: shared 2-character substring
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
WEAK_KINDS = {"SHARED-STEM", "DRIFT", "DIRECT-LO", "DRIFT-LO"}

KIND_PRIORITY = {
    "DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
    "SHARED-STEM": 4, "DRIFT": 3,
    "DIRECT-LO": 2, "DRIFT-LO": 1, "NONE": 0,
}


def best_match(lina_form: str,
               lexicon: List[Tuple[str, str, str]],
               min_len: int) -> dict:
    """Find best theonym match in lexicon for LinA token."""
    skel_a = skeleton(lina_form)
    if not skel_a:
        return {
            "lexeme": "", "gloss": "", "source": "",
            "skel_a": skel_a, "skel_b": "",
            "kind": "NONE", "score": "NONE",
        }
    best_key = (-1, -1)
    best = None
    for lex_form, gloss, source in lexicon:
        skel_b = skeleton(lex_form)
        if not skel_b:
            continue
        kind = classify_match_symmetric(skel_a, skel_b, min_len)
        if kind == "NONE":
            continue
        key = (KIND_PRIORITY[kind], len(skel_b))
        if key > best_key:
            best_key = key
            best = {
                "lexeme": lex_form, "gloss": gloss, "source": source,
                "skel_a": skel_a, "skel_b": skel_b,
                "kind": kind,
            }
    if best is None:
        return {
            "lexeme": "", "gloss": "", "source": "",
            "skel_a": skel_a, "skel_b": "",
            "kind": "NONE", "score": "NONE",
        }
    # Score: STRONG = kind in STRONG_KINDS; PARTIAL = WEAK; else NONE
    if best["kind"] in STRONG_KINDS:
        best["score"] = "STRONG"
    elif best["kind"] in WEAK_KINDS:
        best["score"] = "PARTIAL"
    else:
        best["score"] = "NONE"
    return best


# -----------------------------------------------------------------
# 5.  RUN BOTH LEXICONS AT min_len=3 (R273 floor)
# -----------------------------------------------------------------
def run(libation: List[Tuple[str, str, str]],
        lexicon: List[Tuple[str, str, str]],
        min_len: int) -> dict:
    results = []
    counts = {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
    by_domain = {d: {"STRONG": 0, "PARTIAL": 0, "NONE": 0}
                 for d in ("HEADER", "THEONYM", "TOPONYM",
                           "CULT_VERB", "APPELL")}
    for lina_form, role, gloss in libation:
        m = best_match(lina_form, lexicon, min_len)
        results.append((lina_form, role, gloss, m))
        counts[m["score"]] += 1
        by_domain[role][m["score"]] += 1
    return {"per_token": results, "counts": counts,
            "by_domain": by_domain}


# -----------------------------------------------------------------
# 6.  REVERSE LOOKUP: per-theonym which LinA tokens hit it as STRONG
# -----------------------------------------------------------------
def per_theonym_attribution(per_token_rows: List[Tuple],
                            ) -> Dict[str, List[str]]:
    """For each lexicon theonym that received a STRONG match, list
    the LinA tokens that matched it."""
    out: Dict[str, List[str]] = {}
    for lina, role, _gloss, m in per_token_rows:
        if m["score"] == "STRONG" and m["lexeme"]:
            out.setdefault(m["lexeme"], []).append(f"{lina} ({role})")
    return out


# -----------------------------------------------------------------
# 7.  STATISTICS  (Fisher exact 2x2, stdlib only)
# -----------------------------------------------------------------
def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1 = a + b
    r2 = c + d
    c1 = a + c
    if r1 == 0 or r2 == 0 or c1 == 0 or (b + d) == 0:
        return 1.0

    def log_choose(n_, k_):
        if k_ < 0 or k_ > n_:
            return float("-inf")
        return (math.lgamma(n_ + 1) - math.lgamma(k_ + 1)
                - math.lgamma(n_ - k_ + 1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


# -----------------------------------------------------------------
# 8.  BAYESIAN UPDATE (priors taken from R277 single-L2 posterior)
# -----------------------------------------------------------------
# Under R277 single-L2 narrowing, H_LUWIC dominates within Anatolian.
# We take R277's post-narrowing pair (H_LUWIC vs H_HATTIC) using R277
# THEONYM_CULT row corrected values (Hattic 0.20, Luwic 0.78) as a
# proxy for prior likelihood ratio.  The R282 evidence updates these
# theonym-only counts.
#
# Note: R263's posterior under V1 symmetric was Luwic 5/5 modal.
# Here we use R263's R277-corrected ratio as our prior log-odds, then
# update via the R282 theonym-only LR.
PRIOR_LUWIC  = 0.7800     # R277 corrected (theonym row)
PRIOR_HATTIC = 0.2000     # R277 corrected (theonym row)


def compute_lr_theonym(luwic_strong: int, luwic_partial: int, n_luwic_lex: int,
                       hattic_strong: int, hattic_partial: int, n_hattic_lex: int,
                       *, w_strong: float = 3.0,
                       w_partial: float = 1.0) -> float:
    """LR for H_LUWIC vs H_HATTIC.  Normalised by inventory size."""
    luwic_score  = w_strong * luwic_strong + w_partial * luwic_partial
    hattic_score = w_strong * hattic_strong + w_partial * hattic_partial
    luwic_norm  = (luwic_score + 0.5) / n_luwic_lex
    hattic_norm = (hattic_score + 0.5) / n_hattic_lex
    return luwic_norm / hattic_norm


def bayes_update_two(prior_l: float, prior_h: float, lr_lh: float
                     ) -> Tuple[float, float]:
    a = prior_l + prior_h
    p_l = prior_l / a
    p_h = 1 - p_l
    odds = (p_l / p_h) * lr_lh
    post_l_norm = odds / (1 + odds)
    post_h_norm = 1 - post_l_norm
    return post_l_norm * a, post_h_norm * a


# -----------------------------------------------------------------
# 9.  REPORT
# -----------------------------------------------------------------
def fmt_pct(x: float) -> str:
    return f"{100*x:5.1f}%"


def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R282 -- H_LUWIC vs H_HATTIC THEONYM-LEVEL DEEP DIVE")
    add(bar)
    add("")
    add("Question")
    add("--------")
    add("R277 narrowed L2 from H_ANATOLIAN_IE umbrella to H_LUWIC sub-bucket")
    add("primarily based on R263's THEONYM_CULT row under R273's symmetric")
    add("matcher.  R279 found this narrowing is NOT geographically corroborated")
    add("by toponyms (Fisher p=1.0).  R282 takes the theonym dimension to a")
    add("finer test: build theonym-only inventories (drop cult-noun /")
    add("cult-verb columns where Hattic-Luwic overlap is heavy) and re-run")
    add("the head-to-head under the R273 symmetric matcher (min_skel_len=3")
    add("on BOTH sides for DIRECT and INFIX/INFIX-REV).")
    add("")
    add("Three competing hypotheses:")
    add("  H_LUWIC_DOMINANT : Luwic STRONG > Hattic STRONG by >= 3.")
    add("                     STRENGTHENS the R277 narrowing.")
    add("  H_INDETERMINATE  : Luwic STRONG within 2 of Hattic STRONG.")
    add("                     Confirms R279 INDETERMINATE.")
    add("  H_HATTIC_REVERSE : Hattic STRONG > Luwic STRONG.")
    add("                     REVERSES the R277 narrowing.")
    add("")
    add(f"  LinA libation tokens (R257):     {len(LIBATION)}")
    add(f"  Luwic theonym inventory:         {len(LUWIC_THEONYMS)}")
    add(f"  Hattic theonym inventory:        {len(HATTIC_THEONYMS)}")
    add(f"  Matcher floor (min_skel_len):    3 (symmetric, both sides)")
    add("")

    min_len = 3
    luwic_run = run(LIBATION, LUWIC_THEONYMS, min_len)
    hattic_run = run(LIBATION, HATTIC_THEONYMS, min_len)

    # ---- A. Per-LinA-token attribution table ----
    add(bar)
    add("PART A.  PER-LinA-TOKEN ATTRIBUTION TABLE")
    add("           (best Luwic vs best Hattic match, R273 symmetric floor=3)")
    add(bar)
    add("")
    add(f"  {'LinA':<22s} {'role':<10s}  "
        f"{'LUWIC best':<14s} {'kind':<10s} {'sc':<7s}  "
        f"{'HATTIC best':<14s} {'kind':<10s} {'sc':<7s}  "
        f"{'verdict':<14s}")
    add("  " + "-" * 116)

    def classify_row(l_score: str, h_score: str) -> str:
        if l_score == "STRONG" and h_score == "STRONG":
            return "BOTH-STRONG"
        if l_score == "STRONG":
            return "LUWIC-only"
        if h_score == "STRONG":
            return "HATTIC-only"
        if l_score == "PARTIAL" and h_score == "PARTIAL":
            return "both-partial"
        if l_score == "PARTIAL":
            return "luwic-partial"
        if h_score == "PARTIAL":
            return "hattic-partial"
        return "neither"

    n_luwic_only  = 0
    n_hattic_only = 0
    n_both_strong = 0
    n_neither     = 0
    n_both_part   = 0
    n_l_part_only = 0
    n_h_part_only = 0
    per_token_verdicts = []
    for i, (lina, role, gloss) in enumerate(LIBATION):
        l_m = luwic_run["per_token"][i][3]
        h_m = hattic_run["per_token"][i][3]
        v = classify_row(l_m["score"], h_m["score"])
        per_token_verdicts.append(v)
        if v == "BOTH-STRONG":   n_both_strong += 1
        elif v == "LUWIC-only":  n_luwic_only += 1
        elif v == "HATTIC-only": n_hattic_only += 1
        elif v == "both-partial":n_both_part += 1
        elif v == "luwic-partial": n_l_part_only += 1
        elif v == "hattic-partial": n_h_part_only += 1
        else: n_neither += 1
        add(
            f"  {lina:<22s} {role:<10s}  "
            f"{(l_m['lexeme'] or '-'):<14s} {l_m['kind']:<10s} "
            f"{l_m['score']:<7s}  "
            f"{(h_m['lexeme'] or '-'):<14s} {h_m['kind']:<10s} "
            f"{h_m['score']:<7s}  "
            f"{v:<14s}"
        )
    add("")

    add("Cross-tabulation:")
    add(f"  BOTH STRONG     : {n_both_strong:>3d}")
    add(f"  LUWIC only      : {n_luwic_only:>3d}")
    add(f"  HATTIC only     : {n_hattic_only:>3d}")
    add(f"  both partial    : {n_both_part:>3d}")
    add(f"  luwic partial   : {n_l_part_only:>3d}")
    add(f"  hattic partial  : {n_h_part_only:>3d}")
    add(f"  neither         : {n_neither:>3d}")
    add(f"  total           : {len(LIBATION):>3d}")
    add("")

    # ---- B. Aggregate counts ----
    add(bar)
    add("PART B.  AGGREGATE COUNTS")
    add(bar)
    add("")
    add(f"  {'substrate':<10s}  {'STRONG':>7s}  {'PARTIAL':>8s}  "
        f"{'NONE':>5s}  {'strict':>7s}  {'lenient':>7s}")
    add("  " + "-" * 70)
    for name, run_ in (("LUWIC", luwic_run), ("HATTIC", hattic_run)):
        c = run_["counts"]
        n = sum(c.values())
        strict = c["STRONG"] / n if n else 0.0
        lenient = (c["STRONG"] + c["PARTIAL"]) / n if n else 0.0
        add(f"  {name:<10s}  {c['STRONG']:>7d}  {c['PARTIAL']:>8d}  "
            f"{c['NONE']:>5d}  {fmt_pct(strict):>7s}  {fmt_pct(lenient):>7s}")
    add("")

    l_c = luwic_run["counts"]
    h_c = hattic_run["counts"]
    diff_strong = l_c["STRONG"] - h_c["STRONG"]
    diff_partial = l_c["PARTIAL"] - h_c["PARTIAL"]
    diff_lenient = ((l_c["STRONG"] + l_c["PARTIAL"]) -
                    (h_c["STRONG"] + h_c["PARTIAL"]))
    add("Differential (Luwic - Hattic):")
    add(f"  STRONG  : {diff_strong:+d}")
    add(f"  PARTIAL : {diff_partial:+d}")
    add(f"  LENIENT : {diff_lenient:+d}")
    add("")

    # ---- C. Per-domain breakdown ----
    add(bar)
    add("PART C.  PER-DOMAIN BREAKDOWN")
    add(bar)
    add("")
    domains = ("HEADER", "THEONYM", "TOPONYM", "CULT_VERB", "APPELL")
    n_by_dom = {d: 0 for d in domains}
    for _, role, _ in LIBATION:
        n_by_dom[role] += 1

    add(f"  {'domain':<10s}  {'N':>3s} |"
        f"  {'LUW.STR':>7s} {'LUW.PAR':>7s} {'LUW.NON':>7s}  |"
        f"  {'HAT.STR':>7s} {'HAT.PAR':>7s} {'HAT.NON':>7s}  |"
        f"  {'L-H strict':>12s}")
    add("  " + "-" * 96)
    for d in domains:
        l = luwic_run["by_domain"][d]
        h = hattic_run["by_domain"][d]
        n = n_by_dom[d]
        l_strict = l["STRONG"] / n if n else 0.0
        h_strict = h["STRONG"] / n if n else 0.0
        delta = l_strict - h_strict
        add(f"  {d:<10s}  {n:>3d} |"
            f"  {l['STRONG']:>7d} {l['PARTIAL']:>7d} {l['NONE']:>7d}  |"
            f"  {h['STRONG']:>7d} {h['PARTIAL']:>7d} {h['NONE']:>7d}  |"
            f"  {100*delta:+10.1f}pp")
    add("")

    # ---- D. Per-theonym attribution ----
    add(bar)
    add("PART D.  PER-THEONYM ATTRIBUTION (which LinA tokens hit each)")
    add(bar)
    add("")
    luwic_attrib = per_theonym_attribution(luwic_run["per_token"])
    hattic_attrib = per_theonym_attribution(hattic_run["per_token"])
    add("LUWIC theonyms that received >= 1 STRONG match:")
    if not luwic_attrib:
        add("  (none)")
    else:
        # Sort by number of LinA hits, descending
        for theonym in sorted(luwic_attrib,
                              key=lambda t: (-len(luwic_attrib[t]), t)):
            hits = luwic_attrib[theonym]
            add(f"  {theonym:<14s} ({len(hits)} LinA hits): "
                f"{', '.join(hits)}")
    add("")
    add("HATTIC theonyms that received >= 1 STRONG match:")
    if not hattic_attrib:
        add("  (none)")
    else:
        for theonym in sorted(hattic_attrib,
                              key=lambda t: (-len(hattic_attrib[t]), t)):
            hits = hattic_attrib[theonym]
            add(f"  {theonym:<14s} ({len(hits)} LinA hits): "
                f"{', '.join(hits)}")
    add("")

    # ---- E. Specific tests requested by the brief ----
    add(bar)
    add("PART E.  SPECIFIC TESTS (per R282 brief)")
    add(bar)
    add("")

    def show_specific(name: str, lina_tokens: List[str],
                      target: str, lexicon: List[Tuple[str, str, str]],
                      side: str):
        add(f"  Test: {name}")
        add(f"    Target theonym: {target}  (skel = {skeleton(target)})  "
            f"[{side}]")
        target_skel = skeleton(target)
        for lt in lina_tokens:
            lt_skel = skeleton(lt)
            kind = classify_match_symmetric(lt_skel, target_skel, 3)
            add(f"      {lt:<24s} skel={lt_skel:<6s} "
                f"-> {kind:<11s} vs {target}")
        add("")

    show_specific(
        "1. APALIUNAS (Wilusa treaty; proto-Apollo)",
        ["A-PA-NI", "PI-PI-NA", "A-RE-PI-RE-NA", "PI-TE-RI"],
        "Apaliunas", LUWIC_THEONYMS, "Luwic"
    )
    show_specific(
        "2. TARHUNT/TARHUNZAS (Luwic storm-god)",
        ["TI-TI-KU", "TA-NU", "TA-NA-I-TI", "TA-NA-I-U-TI-NU",
         "TI-TI-KU", "TU-RU-SA"],
        "Tarhunt", LUWIC_THEONYMS, "Luwic"
    )
    show_specific(
        "3. MALIYA (Luwic mother-goddess)",
        ["MA-LI-A?(unattested)", "DA-MA-TE", "I-DA-MA-TE",
         "RI-SU-MA", "I-PI-NA-MA"],
        "Maliya", LUWIC_THEONYMS, "Luwic"
    )
    show_specific(
        "4. HASHSHUSHAR (Hattic mother-goddess)",
        ["JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
         "U-NA-KA-NA-SI"],
        "Hashshushar", HATTIC_THEONYMS, "Hattic"
    )
    show_specific(
        "5. TARU (Hattic storm-god; source of Tarhunt root)",
        ["TA-NA-I-TI", "TU-RU-SA", "TA-NA-I-U-TI-NU"],
        "Taru", HATTIC_THEONYMS, "Hattic"
    )
    show_specific(
        "6. SARRUMA (Luwic-Hurrian mountain-god)",
        ["JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME"],
        "Sarruma", LUWIC_THEONYMS, "Luwic"
    )
    show_specific(
        "7. HANNAHANNA (Hattic grandmother-goddess)",
        ["U-NA-KA-NA-SI", "U-NA-KA-NA-TI", "U-NA-RU-KA-NA-SI",
         "TA-NA-I-TI"],
        "Hannahanna", HATTIC_THEONYMS, "Hattic"
    )
    show_specific(
        "8. INARA (Hattic tutelary goddess)",
        ["U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-JA-SI",
         "A-NA-TI-WA-JA", "I-NA-JA-RE-TA"],
        "Inara", HATTIC_THEONYMS, "Hattic"
    )

    # ---- F. Statistical test ----
    add(bar)
    add("PART F.  STATISTICAL TEST (Fisher exact 2x2)")
    add(bar)
    add("")
    # 2x2: rows = substrate (Luwic/Hattic), cols = STRONG / not-STRONG
    a = l_c["STRONG"]
    b = sum(luwic_run["counts"].values()) - a
    c = h_c["STRONG"]
    d = sum(hattic_run["counts"].values()) - c
    p_fisher = fisher_exact_2x2(a, b, c, d)
    add(f"  Luwic   : STRONG = {a:>3d} / {a+b:>3d}  "
        f"({fmt_pct(a/(a+b) if (a+b) else 0)})")
    add(f"  Hattic  : STRONG = {c:>3d} / {c+d:>3d}  "
        f"({fmt_pct(c/(c+d) if (c+d) else 0)})")
    add(f"  Fisher exact (2x2) p = {p_fisher:.4g}")
    if p_fisher <= 0.05:
        add("    -> Reject H0 of equal STRICT theonym match rate.")
    else:
        add("    -> Cannot reject H0 of equal STRICT theonym match rate.")
    add("")
    # Lenient (STRONG+PARTIAL) Fisher
    a2 = l_c["STRONG"] + l_c["PARTIAL"]
    b2 = l_c["NONE"]
    c2 = h_c["STRONG"] + h_c["PARTIAL"]
    d2 = h_c["NONE"]
    p_fisher_len = fisher_exact_2x2(a2, b2, c2, d2)
    add(f"  Luwic   : LENIENT = {a2:>3d} / {a2+b2:>3d}  "
        f"({fmt_pct(a2/(a2+b2) if (a2+b2) else 0)})")
    add(f"  Hattic  : LENIENT = {c2:>3d} / {c2+d2:>3d}  "
        f"({fmt_pct(c2/(c2+d2) if (c2+d2) else 0)})")
    add(f"  Fisher exact (lenient) p = {p_fisher_len:.4g}")
    if p_fisher_len <= 0.05:
        add("    -> Reject H0 of equal LENIENT theonym match rate.")
    else:
        add("    -> Cannot reject H0 of equal LENIENT theonym match rate.")
    add("")

    # ---- G. Bayesian update ----
    add(bar)
    add("PART G.  BAYESIAN UPDATE on H_LUWIC vs H_HATTIC")
    add(bar)
    add("")
    add("Priors (taken from R277 THEONYM_CULT corrected row):")
    add(f"  p(H_LUWIC)  = {PRIOR_LUWIC:.4f}")
    add(f"  p(H_HATTIC) = {PRIOR_HATTIC:.4f}")
    add("")
    add("Likelihood ratio (theonym-only, R273 symmetric floor=3):")
    add(f"  LR = (3*S_L + 1*P_L + 0.5)/|Lex_L|")
    add(f"      / (3*S_H + 1*P_H + 0.5)/|Lex_H|")
    add(f"  with weights w_strong=3, w_partial=1, "
        f"and Laplace +0.5 smoothing.")
    add("")
    lr = compute_lr_theonym(
        luwic_strong=l_c["STRONG"],   luwic_partial=l_c["PARTIAL"],
        n_luwic_lex=len(LUWIC_THEONYMS),
        hattic_strong=h_c["STRONG"], hattic_partial=h_c["PARTIAL"],
        n_hattic_lex=len(HATTIC_THEONYMS),
    )
    post_l, post_h = bayes_update_two(PRIOR_LUWIC, PRIOR_HATTIC, lr)
    add(f"  LR (Luwic / Hattic, theonym-only): {lr:.4f}")
    add(f"  Posterior p(H_LUWIC)  : {post_l:.4f}  "
        f"(prior {PRIOR_LUWIC:.4f}; delta {post_l - PRIOR_LUWIC:+.4f})")
    add(f"  Posterior p(H_HATTIC) : {post_h:.4f}  "
        f"(prior {PRIOR_HATTIC:.4f}; delta {post_h - PRIOR_HATTIC:+.4f})")
    add("")

    # ---- H. Per-domain Bayesian (THEONYM domain in isolation) ----
    add("Per-domain Bayesian LR (Luwic / Hattic) by LinA domain:")
    add(f"  {'domain':<10s}  {'L.STR':>5s} {'L.PAR':>5s}  "
        f"{'H.STR':>5s} {'H.PAR':>5s}  {'LR':>8s}  "
        f"{'modal':<8s}")
    add("  " + "-" * 60)
    for d in domains:
        l = luwic_run["by_domain"][d]
        h = hattic_run["by_domain"][d]
        if (l["STRONG"] + l["PARTIAL"] + h["STRONG"] + h["PARTIAL"]) == 0:
            add(f"  {d:<10s}  {0:>5d} {0:>5d}  {0:>5d} {0:>5d}  "
                f"{'(no data)':>8s}  {'-':<8s}")
            continue
        lr_d = compute_lr_theonym(
            luwic_strong=l["STRONG"],   luwic_partial=l["PARTIAL"],
            n_luwic_lex=len(LUWIC_THEONYMS),
            hattic_strong=h["STRONG"], hattic_partial=h["PARTIAL"],
            n_hattic_lex=len(HATTIC_THEONYMS),
        )
        modal = "LUWIC" if lr_d > 1.0 else (
            "HATTIC" if lr_d < 1.0 else "tie")
        add(f"  {d:<10s}  {l['STRONG']:>5d} {l['PARTIAL']:>5d}  "
            f"{h['STRONG']:>5d} {h['PARTIAL']:>5d}  "
            f"{lr_d:>8.4f}  {modal:<8s}")
    add("")

    # ---- I. STRONG match details ----
    add(bar)
    add("PART I.  STRONG MATCH DETAILS")
    add(bar)
    add("")
    add("LUWIC STRONG matches (per LinA token):")
    for i, (lina, role, gloss) in enumerate(LIBATION):
        m = luwic_run["per_token"][i][3]
        if m["score"] == "STRONG":
            add(f"  {lina:<22s} ({role:<10s})  ~  "
                f"{m['lexeme']:<14s}  skel {m['skel_a']} ~ "
                f"{m['skel_b']}  [{m['kind']}, {m['source']}]")
            add(f"      LinA gloss : {gloss}")
            add(f"      Lex  gloss : {m['gloss']}")
    if not [1 for i in range(len(LIBATION))
            if luwic_run["per_token"][i][3]["score"] == "STRONG"]:
        add("  (none)")
    add("")
    add("HATTIC STRONG matches (per LinA token):")
    for i, (lina, role, gloss) in enumerate(LIBATION):
        m = hattic_run["per_token"][i][3]
        if m["score"] == "STRONG":
            add(f"  {lina:<22s} ({role:<10s})  ~  "
                f"{m['lexeme']:<14s}  skel {m['skel_a']} ~ "
                f"{m['skel_b']}  [{m['kind']}, {m['source']}]")
            add(f"      LinA gloss : {gloss}")
            add(f"      Lex  gloss : {m['gloss']}")
    if not [1 for i in range(len(LIBATION))
            if hattic_run["per_token"][i][3]["score"] == "STRONG"]:
        add("  (none)")
    add("")

    # ---- J. Verdict ----
    add(bar)
    add("PART J.  VERDICT")
    add(bar)
    add("")
    add("Decision rule (per the R282 brief):")
    add("  Luwic STRONG > Hattic STRONG by >= 3 -> STRENGTHENS H_LUWIC (LR > 1.5)")
    add("  Luwic STRONG within 2 of Hattic     -> CONFIRMS R279 INDETERMINATE")
    add("  Hattic STRONG > Luwic STRONG        -> REVERSES R277 narrowing")
    add("")
    add(f"Observed (theonym-only, R273 symm floor=3):")
    add(f"  LUWIC  STRONG : {l_c['STRONG']:>3d}")
    add(f"  HATTIC STRONG : {h_c['STRONG']:>3d}")
    add(f"  Differential  : {diff_strong:+d}  (Luwic - Hattic)")
    add(f"  LR            : {lr:.4f}")
    add(f"  Posterior p(L): {post_l:.4f}  vs  p(H): {post_h:.4f}")
    add("")
    if diff_strong >= 3 and lr >= 1.5:
        verdict_short = "STRENGTHENS H_LUWIC"
        verdict = ("STRENGTHENS H_LUWIC.  Theonym-only test under the "
                   "R273 symmetric matcher reproduces the R277 narrowing "
                   "direction at >= 3 STRONG margin with LR >= 1.5.  The "
                   "R263 theonym signal that drove R277 is NOT an artefact "
                   "of cult-noun/cult-verb overlap; it is preserved when "
                   "restricting to attested divine names on both sides.")
    elif diff_strong <= -3 and lr <= 1.0 / 1.5:
        verdict_short = "REVERSES R277 narrowing"
        verdict = ("REVERSES the R277 H_LUWIC narrowing.  Theonym-only "
                   "Hattic STRONG > Luwic STRONG by >= 3 with LR <= 0.67.  "
                   "R263's THEONYM_CULT row driving R277 may have been "
                   "powered by non-theonym cult-vocab artefacts; the "
                   "theonym sub-signal itself favours H_HATTIC under "
                   "this tighter test.")
    elif abs(diff_strong) <= 2:
        verdict_short = "INDETERMINATE (confirms R279)"
        verdict = ("INDETERMINATE.  Theonym-only Luwic vs Hattic STRONG "
                   "counts are within 2; the theonym register alone does "
                   "NOT discriminate H_LUWIC from H_HATTIC under R273 "
                   "symmetric matching.  This independently confirms the "
                   "R279 geographic verdict (Fisher p=1.0) that the L2 "
                   "Anatolian sub-family choice is not strongly preferred "
                   "by data.  R277's narrowing of L2 to H_LUWIC should be "
                   "qualified: it was driven by cult-vocab overlap on "
                   "CULT_VERB / APPELL columns, not by distinctive "
                   "Luwic theonym matches.")
    else:
        verdict_short = "WEAK DIRECTIONAL (insufficient for confident pivot)"
        verdict = ("WEAK DIRECTIONAL.  Theonym-only Luwic vs Hattic STRONG "
                   "differential lies in 2 < |delta| < 3 range, or LR "
                   "outside the >= 1.5 / <= 0.67 band.  The signal points "
                   "one direction but does not meet the R282 strength "
                   "thresholds.  Recommend treating R277 narrowing as a "
                   "WEAK qualifier; keep H_HATTIC as a live competitor.")
    add(f"Verdict: {verdict_short}")
    add("")
    add(verdict)
    add("")

    # ---- K. Caveats ----
    add(bar)
    add("PART K.  CAVEATS")
    add(bar)
    add("")
    add(" 1. SHARED ROOTS.  Luwic Tarhunt descends from Hattic Taru "
        "(Soysal 2004).")
    add("    LinA tokens with t-r-... profile (TU-RU-SA, TA-NA-I-TI) score "
        "similarly")
    add("    against BOTH Luwic Tarhunt and Hattic Taru; they cannot be "
        "uniquely")
    add("    attributed.  Such tokens are visible in the 'BOTH-STRONG' "
        "verdict count.")
    add("")
    add(" 2. TINY DISTINCTIVE INVENTORIES.  Genuinely-distinctive Luwic "
        "theonyms")
    add("    (Apaliunas, Iyamassis, Pihassassi) are 3-5 lexemes; "
        "distinctive Hattic")
    add("    theonyms (Wurushemu, Halmashuit, Hashshushar) are 4-6 "
        "lexemes.  Power")
    add("    to detect a sub-family signal here is intrinsically low.")
    add("")
    add(" 3. MATCHER FLOOR NOISE.  Even at min_skel_len=3 with symmetric "
        "floor, the")
    add("    Anatolian-IE inventory has many 3-consonant skeletons "
        "(t-r, k-p, etc.)")
    add("    that mechanically match 3-consonant LinA tokens.  R273 "
        "showed admin")
    add("    drops faster than libation under tighter floors; the same "
        "may be true")
    add("    here at the THEONYM-only level.")
    add("")
    add(" 4. LINA THEONYM IDENTIFICATION.  The 14 LinA THEONYM tokens are "
        "tagged")
    add("    THEONYM on positional grounds (post-header slot in libation "
        "formulae),")
    add("    not on direct Greek translation.  Some may be epithets or "
        "cult-actions,")
    add("    not divine names; this would weaken the THEONYM-to-THEONYM "
        "comparison.")
    add("")
    add(" 5. ROLE COMPATIBILITY NOT ENFORCED.  R263 used a role-compat "
        "table to")
    add("    insist on THEONYM-to-THEONYM, etc.  R282 drops this for "
        "simplicity:")
    add("    any LinA token (regardless of its R257 domain) is scored "
        "against the")
    add("    full theonym lexicon.  This is a SIMPLIFICATION; it would "
        "be worth")
    add("    restricting to the 14 LinA THEONYM tokens in a follow-up.")
    add("")
    add(" 6. WANSA / MUSSA / KARIPTA LUWIC ADDITIONS.  Wansa (Lydian "
        "Zeus), Mussa")
    add("    (Lycian deity), Karipta (Luwian) are added per the brief, "
        "expanding")
    add("    the distinctive-Luwic side by 3 lexemes.  This favours "
        "H_LUWIC very")
    add("    slightly via the LR's |Lex_L| normalisation but does not "
        "compensate")
    add("    for the inherent ambiguity of Tarhunt/Taru and "
        "Hapantali/Lelwani overlap.")
    add("")
    add(" 7. R250 APALIUNAS REPORT.  R250 scored Apaliunas -> Apollon as "
        "MATCHED.")
    add("    That match is between attested Luwic theonym and attested "
        "Greek")
    add("    theonym, NOT between Luwic and LinA.  R282 asks the *separate* "
        "question:")
    add("    do any LinA libation tokens skeleton-match Apaliunas?  This is "
        "tested")
    add("    in PART E above (PI-PI-NA, A-RE-PI-RE-NA, PI-TE-RI vs "
        "Apaliunas).")
    add("")
    add(" 8. THE R277 NARROWING IS NOT FALSIFIED, ONLY QUALIFIED.  Even "
        "an")
    add("    INDETERMINATE verdict here is consistent with H_LUWIC at "
        "L2, given")
    add("    R263 V1 baseline and R277's R263-row correction.  R282 is a "
        "STRESS")
    add("    test of the theonym sub-signal, not a re-do of the full "
        "R263 stack.")
    add("")
    add(bar)
    add("END R282")
    add(bar)

    return "\n".join(lines)


def main() -> None:
    report = build_report()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    # Print headline lines to stdout
    keywords = (
        "Verdict:", "Differential (", "LR (Luwic", "Posterior p(",
        "STRONG  :", "LR ", "BOTH STRONG", "LUWIC only", "HATTIC only",
        "Fisher exact (2x2)",
        "LUWIC ", "HATTIC ",
    )
    for line in report.splitlines():
        s = line.strip()
        for kw in keywords:
            if s.startswith(kw):
                print(line)
                break


if __name__ == "__main__":
    main()
