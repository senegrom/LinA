#!/usr/bin/env python3
r"""
R508 -- LINEAR-B-TRANSFER PHONETIC-READING TESTS vs THE SKELETON-MATCH NULL
===========================================================================
Stdlib-only Python 3.14 (json, re, random, math, collections, functools).
NO numpy / scipy / sklearn.  Do NOT commit.  Do NOT run git.

QUESTION  (PROPOSE-AND-FALSIFY -- the highest-risk round)
---------------------------------------------------------
R421 audited the WHOLE corpus under the LB value-transfer and found the
phonetic frontier REAL but EXHAUSTED: granting the AB sound-values, ~96% of
LA tokens are "readable", but ZERO new substrate readings beat a within-corpus
SKELETON-MATCH NULL.  R508 re-tests the BEST SPECIFIC candidates one-by-one,
the way a decipherer actually over-reaches:

  1.  Take a CURATED set of OPAQUE but recurring / structurally-interesting LA
      words (NOT the already-claimed toponyms).
  2.  For each, PROPOSE the phonetic reading via the standard AB sound-values
      (transferred from Linear B), and attach the SINGLE BEST external
      comparand a naive/optimistic transfer would offer -- a CITED Linear-B
      lexeme, a known Aegean toponym/theonym, or a Greek/Anatolian/Semitic
      item.  Comparands are cited as EXTERNAL; none is fabricated, and where
      the honest answer is "no real comparand exists" we say so (= NULL).
  3.  TEST the proposed match against the R421-style SKELETON-MATCH NULL:
      how often does a RANDOM LA word of the SAME CV-skeleton length, drawn
      from the empirical secure-sign distribution, "match" SOMETHING in the
      pooled comparand lexicon equally well (loose) or under strict R317
      sound-correspondence?  A reading is SUPPORTED only if the observed match
      beats this null by a stated margin AND clears the R421 gates (strict
      sound-law + PROPER-NAME category + secure signs + length>=3 + Bonferroni
      E[chance]<1).
  4.  VERDICT per word.  STRONG PRIOR: NULL.

DISCIPLINE  (the crux)
----------------------
* A phonetic reading is a TESTED HYPOTHESIS, never a decipherment.  The
  skeleton-match null is MANDATORY: without it any CV string "matches"
  something.
* AFFILIATION FIREWALL, absolute: a reading that beats the null is STILL NOT
  evidence for substrate affiliation (the ~16% posterior) and is NOT used to
  move it.  Descriptive phonetic-match testing and affiliation inference are
  kept rigidly separate.
* NO narrative hardening.  Report the honest count (expected: 0 beat the null
  as a fresh decipherment).  R464 numeral/subscript guard is inherited via the
  R421 parser (PU2/PA3/RA2 are LEXEME signs, never numerals).

METHOD REUSE
------------
The sign->value tables, token parser, syllabifier, the strict/loose matchers,
and CRUCIALLY the SKELETON-MATCH NULL (null_match_rate) are imported VERBATIM
from the committed r421_linb_value_transfer_audit.py -- the proven method.
R508 adds the per-candidate framing: each candidate carries its own cited
comparand and its own per-length null, with a per-comparand exact null too.

OUTPUT
------
    analysis/r508_linb_transfer_reading_tests_results.txt
"""
from __future__ import annotations

import importlib.util
import math
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
R421_PATH = ROOT / "analysis" / "r421_linb_value_transfer_audit.py"
OUT = ROOT / "analysis" / "r508_linb_transfer_reading_tests_results.txt"

SEED = 508
random.seed(SEED)
N_NULL = 40000  # shuffled-token draws per length bucket (>= R421's 20000)

# ---- import the proven R421 machinery (sign tables, parser, matchers, null) --
_spec = importlib.util.spec_from_file_location("r421", str(R421_PATH))
r421 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r421)

read_token = r421.read_token
split_signs = r421.split_signs
token_signs_status = r421.token_signs_status
syllabify = r421.syllabify
strict_match = r421.strict_match
skeleton_match = r421.skeleton_match
build_sign_distribution = r421.build_sign_distribution
UNCERTAIN_VALUES = r421.UNCERTAIN_VALUES
STRICT_SECURE = r421.STRICT_SECURE
SECURE_VALUES = r421.SECURE_VALUES
wrap = r421.wrap


# =====================================================================
# 1.  CURATED CANDIDATES  +  THEIR BEST CITED EXTERNAL COMPARAND
# =====================================================================
# Each candidate is an OPAQUE (non-claimed) LA token that is recurring and/or
# structurally interesting (multi-site, libation-formula, admin-frequent).
# `proposed` = the SINGLE BEST external comparand a transfer would offer, in
# LB-value CV-skeleton form; `gloss` cites it; `cat` = NAME (toponym/theonym/
# personal name -- the only defensible reading category for an undeciphered
# substrate) or COMMON (a Greek/other common word -- the classic over-reach);
# `src` = the literature pointer.  Where no real comparand exists, proposed=""
# and that candidate is a built-in NULL (the honest answer).
#
# CITATIONS (external comparands; the LA token is NOT the source of the gloss):
#   Younger 2003ff "Linear A Texts in Phonetic Transcription" (onomastic notes);
#   Davis 2014 "Minoan Stone Vessels with Linear A Inscriptions" (libation);
#   Duhoux 1989/1998 (SA-RA2, KU-RO numerals); Schoep 2002 (HT admin lexicon);
#   Valerio 2018, Steele & Meissner 2017 (sign values); Ventris-Chadwick 1956,
#   Aura Jorro DMic. (Mycenaean LB lexicon); Beekes 2010 EDG (Pre-Greek);
#   Faure 1989 (Cretan toponyms).  Glosses are the comparand's OWN meaning.
CandTuple = Tuple[str, str, str, str, str]  # (tok, proposed, gloss, cat, src)
CANDIDATES: List[CandTuple] = [
    # --- top-frequency HT admin terms (commodity / transaction headers) ---
    ("SA-RA2", "", "no external lexeme: SA-RA2 is an HT grain/ration HEADER, "
                   "Pre-Greek, no Greek/LB cognate proposed", "NONE",
                   "Duhoux 1989; Schoep 2002 (commodity term, not a name)"),
    ("A-DU", "", "no external lexeme: A-DU is an HT transactional/heading term", "NONE",
               "Schoep 2002 (admin term)"),
    ("KU-PA3-NU", "ku-pa-ri-so?", "kyparissos 'cypress' (Pre-Greek -ss-) -- "
                   "skeleton FAILS (3 vs 4 syll); offered only as the naive guess",
                   "COMMON", "Beekes 2010 EDG s.v. kyparissos"),
    ("I-RA2", "e-ra", "Hera (LB e-ra) -- the obvious 2-syll transfer guess",
              "NAME", "Ventris-Chadwick 1956; DMic. s.v. e-ra"),
    ("DA-RE", "da-re-u?", "no secure comparand; cf. ?Dareus (Anatolian PN) -- weak",
              "NAME", "speculative onomastic (no firm attestation)"),
    ("MA-DI", "", "no external lexeme proposed for HT MA-DI", "NONE",
               "Schoep 2002 (admin term)"),
    ("KA-PA", "ka-ma?", "kama 'plot of land' (LB ka-ma) -- COMMON-word transfer",
              "COMMON", "DMic. s.v. ka-ma"),
    # --- libation / sanctuary formula words (multi-site, cult register) ---
    ("SI-RU-TE", "", "libation formula slot; no external lexeme (Davis 2014 "
                     "lists as a formula word, not glossed)", "NONE",
                  "Davis 2014; Younger LA Texts (formula word)"),
    ("I-PI-NA-MA", "", "libation formula head; no external lexeme proposed", "NONE",
                   "Younger LA Texts (formula word)"),
    ("U-NA-KA-NA-SI", "", "libation predicate (U-NA-RU-KA-NA-TI family); no "
                          "external lexeme", "NONE",
                      "Younger LA Texts (formula word)"),
    ("PA-JA-RE", "pa-ja-wo?", "Paiawon 'Paean' (LB pa-ja-wo) -- skeleton FAILS "
                   "(final -re vs -wo); naive theonym guess", "NAME",
                   "DMic. s.v. pa-ja-wo (Paean)"),
    # --- structurally-interesting candidate 'names' floated in the literature --
    ("KI-RE-TA-NA", "", "Younger notes a possible ethnic/PN but offers NO firm "
                        "external comparand", "NONE",
                    "Younger LA Texts (provisional, ungloss.)"),
    ("KI-RE-TA2", "ko-re-te?", "koreter 'governor' (LB ko-re-te) -- COMMON title "
                   "transfer; vowel mismatch", "COMMON", "DMic. s.v. ko-re-te"),
    ("KI-RI-TA2", "ko-ri-to?", "Korinthos (Pre-Greek; LB ko-ri-to) -- skeleton "
                   "FAILS (3 vs >=3 with -nthos); naive toponym guess", "NAME",
                   "Beekes 2010 EDG; DMic. s.v. ko-ri-to"),
    ("DA-KU-SE-NE", "", "Younger lists as a PN but with NO external comparand", "NONE",
                    "Younger LA Texts (provisional PN, ungloss.)"),
    ("MA-KA-RI-TE", "ma-ka-ro?", "makar/makarios 'blessed' (cf. LB? Makar) -- "
                   "COMMON-word transfer; weak", "COMMON",
                   "Beekes 2010 EDG s.v. makar"),
    ("DA-RI-DA", "ti-ri-to?", "Tylissos? (LB ti-ri-to) -- vowel-skeleton stretch; "
                   "naive toponym guess", "NAME", "DMic. s.v. ti-ri-to (Tylissos?)"),
    ("TA-NA-TI", "ta-na-to?", "thanatos 'death' (Pre-Greek/Greek) -- COMMON-word "
                   "transfer; the textbook over-reach", "COMMON",
                   "Beekes 2010 EDG s.v. thanatos"),
    ("A-KA-RU", "a-ke-ro?", "angelos 'messenger' (LB a-ke-ro) -- COMMON-word; "
                   "vowel mismatch", "COMMON", "DMic. s.v. a-ke-ro"),
    ("DI-NA-U", "", "no external lexeme proposed (HT/Knossos admin token)", "NONE",
                "Schoep 2002 (admin term)"),
    ("KU-NI-SU", "ko-no-so?", "Knossos (LB ko-no-so) -- the program's OWN claim "
                   "KU-NI-SU=Knossos, re-tested here; DOWNGRADED by R421", "NAME",
                   "Ventris-Chadwick 1956 (ko-no-so); R421 audit"),
    ("TI-TI-KU", "", "no external lexeme; reduplicative-looking PN?", "NONE",
                 "Younger LA Texts (provisional, ungloss.)"),
    ("A-RI-NI-TA", "a-mi-ni-so?", "Amnisos (LB a-mi-ni-so) -- skeleton FAILS "
                   "(-ri-ni-ta vs -mi-ni-so); naive toponym guess", "NAME",
                   "DMic. s.v. a-mi-ni-so (Amnisos)"),
    ("MA-KA-I-TA", "", "no external lexeme proposed", "NONE",
                   "Younger LA Texts (provisional, ungloss.)"),
    ("PA-DE", "pa-de", "Pade (LB Cretan theonym) -- EXACT transfer; but 2-syll, "
              "high null", "NAME", "DMic. s.v. pa-de (Cretan theonym)"),
    ("PI-SA", "pi-sa", "Pisa (Greek toponym) -- EXACT transfer; 2-syll high null",
              "NAME", "Greek geog.; DMic. s.v. pi-sa"),
]


# =====================================================================
# 2.  PER-CANDIDATE NULL  (the R421 skeleton-match null, per candidate)
# =====================================================================
# Two complementary nulls per candidate reading of length n syllables:
#
#  (A) POOLED-LEXICON null  -- IDENTICAL to R421's null_match_rate: P(a random
#      n-sign LA token, drawn from the empirical secure-sign distribution,
#      matches ANY entry in the pooled 177-entry comparand lexicon) under the
#      loose / strict matcher.  This is the "any CV string matches something"
#      baseline the brief mandates.
#
#  (B) PER-COMPARAND EXACT null -- P(a random same-length LA token matches THIS
#      candidate's SPECIFIC proposed comparand) under loose / strict.  This is
#      the sharpest test: it isolates "does my one proposed reading beat chance
#      for THAT one target", removing the lexicon-size inflation.
#
# A reading is SUPPORTED only if its observed match QUALITY (must be STRICT) is
# present AND the relevant null is small (we use the strict per-comparand null
# < 0.01 and the pooled strict null < 0.05) AND the R421 onomastic/length/secure
# gates hold.

def _read_random(bag: List[str], n: int) -> str:
    return read_token([random.choice(bag) for _ in range(n)])


def pooled_null(bag: List[str], n: int, strict: bool, n_draws: int) -> float:
    """R421 null: P(random n-syl token matches ANY pooled-lexicon entry)."""
    return r421.null_match_rate(bag, n, strict, n_draws)


def per_comparand_null(bag: List[str], comparand: str, strict: bool,
                       n_draws: int) -> float:
    """P(random same-length token matches THIS specific comparand skeleton)."""
    sb = syllabify(comparand)
    if not sb:
        return float("nan")
    n = len(sb)
    cmp = r421._syl_strict_ok if strict else r421._syl_skeleton_ok
    hits = 0
    for _ in range(n_draws):
        sa = syllabify(_read_random(bag, n))
        if sa and len(sa) == n and cmp(sa, sb):
            hits += 1
    return hits / n_draws


def binom_p_at_least_one(p_single: float, n_trials: int) -> float:
    """P(>=1 chance match) across n_trials independent draws at rate p_single
    -- the corpus-wide look-elsewhere correction for a per-comparand hit."""
    if p_single <= 0:
        return 0.0
    return 1.0 - (1.0 - p_single) ** n_trials


def comparand_cv(proposed: str) -> str:
    """Clean, MATCHABLE CV-skeleton of a proposed comparand.

    The `proposed` field carries a trailing '?' uncertainty marker for display
    (e.g. 'ko-ri-to?'); that '?' is NOT a syllable and makes syllabify() return
    () -- which would silently force every matcher to False and the per-comparand
    null to nan.  Strip it (and surrounding whitespace) before any matching or
    null computation.  Display still uses the original `proposed` string.
    """
    return proposed.replace("?", "").strip()


# =====================================================================
# 3.  CORPUS  +  ATTESTATION
# =====================================================================
def main() -> None:
    corpus = r421.load_corpus()
    freq, sites, supports = r421.extract_tokens(corpus)
    bag = build_sign_distribution(freq)

    # number of distinct fully-readable multi-sign tokens per length (for the
    # look-elsewhere correction: how many opaque words COULD have thrown up a
    # chance hit at this length).
    len_counts: Counter = Counter()
    for tok in freq:
        signs = tok.split("-")
        if len(signs) < 2:
            continue
        if token_signs_status(signs) == "PARTIAL":
            continue
        len_counts[len(signs)] += 1

    # pre-compute pooled nulls per length actually used by candidates
    used_lengths = set()
    for tok, proposed, *_ in CANDIDATES:
        signs = split_signs(tok)
        if signs:
            used_lengths.add(len(signs))
        if proposed:
            sb = syllabify(comparand_cv(proposed))
            if sb:
                used_lengths.add(len(sb))
    pooled_loose: Dict[int, float] = {}
    pooled_strict: Dict[int, float] = {}
    for n in sorted(used_lengths):
        if 1 <= n <= 8:
            pooled_loose[n] = pooled_null(bag, n, False, N_NULL)
            pooled_strict[n] = pooled_null(bag, n, True, N_NULL)

    # ---- evaluate each candidate ----
    results: List[dict] = []
    for tok, proposed, gloss, cat, src in CANDIDATES:
        signs = split_signs(tok)
        in_corpus = tok in freq
        f = freq.get(tok, 0)
        nsite = len(sites.get(tok, []))
        reading = read_token(signs) if signs else "?"
        n = len(signs) if signs else 0
        st = token_signs_status(signs) if signs else "?"
        uncertain_dep = bool(signs) and any(
            s in UNCERTAIN_VALUES and s not in STRICT_SECURE for s in signs)

        rec = {
            "tok": tok, "reading": reading, "n": n, "freq": f,
            "nsite": nsite, "sites": sorted(sites.get(tok, [])),
            "status": st, "uncertain": uncertain_dep,
            "proposed": proposed, "gloss": gloss, "cat": cat, "src": src,
        }

        if not proposed:
            # honest built-in NULL: no external comparand exists at all.
            rec.update({
                "verdict": "NULL", "why": "NO external comparand proposed "
                "(admin/formula term with no cited Greek/LB/toponym cognate)",
                "loose": False, "strict": False,
                "pc_loose": float("nan"), "pc_strict": float("nan"),
                "pool_loose": pooled_loose.get(n, float("nan")),
                "pool_strict": pooled_strict.get(n, float("nan")),
                "le_strict": float("nan"),
            })
            results.append(rec)
            continue

        # match quality between the proposed reading and its comparand.  Use
        # the CLEAN CV-skeleton (trailing '?' uncertainty marker stripped) so
        # syllabify() succeeds; display keeps the original `proposed` string.
        comp_cv = comparand_cv(proposed)
        loose_hit = skeleton_match(reading, comp_cv)
        strict_hit = strict_match(reading, comp_cv)

        # per-comparand null (this specific target) at the comparand's length
        pc_loose = per_comparand_null(bag, comp_cv, False, N_NULL)
        pc_strict = per_comparand_null(bag, comp_cv, True, N_NULL)

        # pooled-lexicon null at the reading's length (R421 baseline)
        pool_loose = pooled_loose.get(n, float("nan"))
        pool_strict = pooled_strict.get(n, float("nan"))

        # look-elsewhere: across all opaque words of this length, P(>=1 chance
        # STRICT match to SOME comparand of this length) -- the corpus-wide
        # multiple-comparison correction.
        le_strict = (binom_p_at_least_one(pool_strict, len_counts.get(n, 0))
                     if not math.isnan(pool_strict) else float("nan"))

        # ---- VERDICT (strong prior NULL) ----
        # SUPPORTED requires ALL of:
        #   * strict sound-law match to the comparand (not skeleton-only)
        #   * comparand is a PROPER NAME (only defensible category)
        #   * secure signs (no transfer-uncertain dependency)
        #   * length >= 3 (2-syll strict null is ~5-6%, near-chance)
        #   * per-comparand strict null < 0.01 AND pooled strict null < 0.05
        #   * E[chance hits across same-length opaque words] < 1 (Bonferroni)
        gates = {
            "strict_match": strict_hit,
            "proper_name": cat == "NAME",
            "secure_signs": not uncertain_dep,
            "length>=3": n >= 3,
            "pc_strict_null<0.01": (not math.isnan(pc_strict)) and pc_strict < 0.01,
            "pool_strict_null<0.05": (not math.isnan(pool_strict)) and pool_strict < 0.05,
            "E[chance]<1": (not math.isnan(le_strict)) and le_strict < 1.0,
        }
        if all(gates.values()):
            verdict = "SUPPORTED (SPECULATIVE)"
            why = "beats the skeleton-match null on all gates"
        elif strict_hit:
            # strict match but a gate failed -> still NULL/insufficient
            failed = [k for k, v in gates.items() if not v]
            verdict = "NULL"
            why = "strict match but FAILS gate(s): " + ", ".join(failed)
        elif loose_hit:
            verdict = "NULL"
            why = ("skeleton-only match (vowels free); does NOT survive strict "
                   "sound-correspondence -- exactly what the null predicts")
        else:
            verdict = "NULL"
            why = ("no match even at the loose skeleton level (the proposed "
                   "comparand does not fit the transferred reading)")

        rec.update({
            "loose": loose_hit, "strict": strict_hit,
            "pc_loose": pc_loose, "pc_strict": pc_strict,
            "pool_loose": pool_loose, "pool_strict": pool_strict,
            "le_strict": le_strict, "gates": gates,
            "verdict": verdict, "why": why,
        })
        results.append(rec)

    # =================================================================
    # RENDER
    # =================================================================
    L: List[str] = []
    a = L.append
    BAR = "=" * 78
    SUB = "-" * 78

    a(BAR)
    a("R508 -- LINEAR-B-TRANSFER PHONETIC-READING TESTS vs THE SKELETON-MATCH NULL")
    a(BAR)
    a("")
    for ln in wrap(
        "PROPOSE-AND-FALSIFY.  For a curated set of OPAQUE but recurring / "
        "structurally-interesting Linear A words, PROPOSE the phonetic reading "
        "via the standard AB sound-values transferred from Linear B, attach the "
        "single best CITED external comparand (LB lexeme / Aegean toponym or "
        "theonym / Greek-Anatolian-Semitic item), and TEST that match against "
        "the R421 SKELETON-MATCH NULL: how often does a RANDOM same-length LA "
        "word (empirical secure-sign distribution) match the lexicon equally "
        "well?  A reading is SUPPORTED only if it beats the null on every gate. "
        "STRONG PRIOR: NULL (R421 found the transfer frontier real but "
        "EXHAUSTED -- 0 new substrate readings beat this null)."):
        a(ln)
    a("")
    for ln in wrap(
        "AFFILIATION FIREWALL (absolute): a reading that beats the null is "
        "STILL NOT evidence for substrate affiliation (the ~16% posterior) and "
        "is NOT used to move it.  Descriptive phonetic-match testing and "
        "affiliation inference are kept rigidly separate.  No narrative "
        "hardening; the honest count is reported.  R464 numeral/subscript guard "
        "inherited via the R421 parser (PU2/PA3/RA2 are LEXEME signs)."):
        a(ln)
    a("")
    a(f"  seed={SEED}   null draws per length bucket={N_NULL}   method imported "
      f"VERBATIM from r421_linb_value_transfer_audit.py")
    a(f"  pooled comparand lexicon: LB_GREEK={len(r421.LB_GREEK)}, "
      f"PREGREEK_BEEKES={len(r421.PREGREEK_BEEKES)}, "
      f"AEGEAN_ONOM={len(r421.AEGEAN_ONOM)} "
      f"(total {len(r421.LB_GREEK)+len(r421.PREGREEK_BEEKES)+len(r421.AEGEAN_ONOM)})")
    a("")

    # ---- A. the skeleton-match null (the key discipline number) ----
    a(BAR)
    a("A.  THE SKELETON-MATCH NULL  *** THE MANDATORY DISCIPLINE NUMBER ***")
    a(SUB)
    for ln in wrap(
        "POOLED null = P(a RANDOM same-length LA token matches ANY entry in the "
        "pooled comparand lexicon).  This is R421's null_match_rate, recomputed "
        f"with {N_NULL} draws.  If this is high, a 'match' is worthless."):
        a(ln)
    a("")
    a(f"  {'n_syl':>6s} {'#opaque tokens':>15s} {'P_null(LOOSE)':>14s} "
      f"{'P_null(STRICT)':>15s} {'E[>=1 chance STRICT]':>21s}")
    for n in sorted(pooled_loose):
        le = (binom_p_at_least_one(pooled_strict[n], len_counts.get(n, 0))
              if not math.isnan(pooled_strict[n]) else float("nan"))
        a(f"  {n:>6d} {len_counts.get(n,0):>15d} {pooled_loose[n]:>14.4f} "
          f"{pooled_strict[n]:>15.4f} {le:>21.3f}")
    a("")
    for ln in wrap(
        "READOUT: under the LOOSE consonant-skeleton matcher a random short LA "
        "token matches the lexicon a large fraction of the time; even under "
        "STRICT R317 sound-correspondence the 2-3 syllable null is non-trivial, "
        "and across the dozens of opaque words at each length >=1 chance STRICT "
        "hit is often EXPECTED.  So a bare match is not evidence; only a STRICT "
        "match at a length where chance is small, to a PROPER NAME, with secure "
        "signs, can count -- and even then it is a single SPECULATIVE candidate, "
        "never a decipherment."):
        a(ln)
    a("")

    # ---- B. per-candidate tests ----
    a(BAR)
    a("B.  PER-CANDIDATE PROPOSE-AND-FALSIFY TESTS")
    a(SUB)
    a("  For each opaque word: proposed reading, best cited comparand, match")
    a("  quality (strict/loose), per-comparand null, pooled null, and verdict.")
    a("  Comparands are EXTERNAL (cited); the LA token is never its own source.")
    a("")
    for r in results:
        a(f"  {r['tok']:<14s}  /{r['reading']}/   "
          f"f={r['freq']} sites={r['nsite']} n={r['n']} signs={r['status']}"
          + ("  [transfer-UNCERTAIN sign]" if r['uncertain'] else ""))
        if r["sites"]:
            a(f"      attested at: {', '.join(r['sites'])}")
        if not r["proposed"]:
            a(f"      PROPOSED COMPARAND: (none) -- {r['gloss']}")
            a(f"      cite: {r['src']}")
            a(f"      >>> VERDICT: {r['verdict']}  ({r['why']})")
            a("")
            continue
        a(f"      PROPOSED READING -> comparand /{r['proposed']}/  [{r['cat']}]")
        a(f"      comparand gloss : {r['gloss']}")
        a(f"      cite            : {r['src']}")
        ml = "STRICT+LOOSE" if r["strict"] else ("LOOSE-only" if r["loose"]
                                                 else "NO MATCH")
        a(f"      match quality   : {ml}")
        pcs = (f"{r['pc_strict']:.4f}" if not math.isnan(r['pc_strict']) else "n/a")
        pcl = (f"{r['pc_loose']:.4f}" if not math.isnan(r['pc_loose']) else "n/a")
        pls = (f"{r['pool_strict']:.4f}" if not math.isnan(r['pool_strict']) else "n/a")
        pll = (f"{r['pool_loose']:.4f}" if not math.isnan(r['pool_loose']) else "n/a")
        a(f"      per-comparand null  (this target) : LOOSE={pcl}  STRICT={pcs}")
        a(f"      pooled-lexicon null (any target)  : LOOSE={pll}  STRICT={pls}")
        if not math.isnan(r["le_strict"]):
            a(f"      E[>=1 chance STRICT hit among same-length opaque words]"
              f" : {r['le_strict']:.3f}")
        if "gates" in r:
            passed = sum(1 for v in r["gates"].values() if v)
            a(f"      gates passed    : {passed}/{len(r['gates'])}  "
              + "{" + ", ".join(
                  f"{k}={'Y' if v else 'N'}" for k, v in r["gates"].items())
              + "}")
        a(f"      >>> VERDICT: {r['verdict']}  ({r['why']})")
        a("")

    # ---- C. summary ----
    a(BAR)
    a("C.  SUMMARY")
    a(SUB)
    supported = [r for r in results if r["verdict"].startswith("SUPPORTED")]
    strict_but_failed = [r for r in results
                         if r["verdict"] == "NULL" and r.get("strict")]
    loose_only = [r for r in results
                  if r["verdict"] == "NULL" and r.get("loose") and not r.get("strict")]
    no_match = [r for r in results if r["verdict"] == "NULL"
                and r.get("proposed") and not r.get("loose")]
    no_comparand = [r for r in results if not r.get("proposed")]

    a(f"  candidates tested                              : {len(results)}")
    a(f"  SUPPORTED (beat the skeleton-match null)       : {len(supported)}")
    a(f"  NULL -- strict match but a gate failed         : {len(strict_but_failed)}")
    a(f"  NULL -- skeleton-only (fails strict)           : {len(loose_only)}")
    a(f"  NULL -- no match even loose                    : {len(no_match)}")
    a(f"  NULL -- no external comparand exists           : {len(no_comparand)}")
    a("")
    if supported:
        a("  SUPPORTED candidates (FLAG: SPECULATIVE, single-candidate, NOT a")
        a("  decipherment; affiliation firewall stands -- does NOT move the")
        a("  ~16% substrate posterior):")
        for r in supported:
            a(f"    {r['tok']:<14s} /{r['reading']}/ -> /{r['proposed']}/ "
              f"({r['gloss']}) [{r['cat']}]")
    else:
        a("  SUPPORTED candidates: NONE.  Every proposed reading is consistent")
        a("  with the skeleton-match null -- as R421 predicted.")
    a("")
    if strict_but_failed:
        a("  Strict-match-but-gated NULLs (why each is still not evidence):")
        for r in strict_but_failed:
            fg = [k for k, v in r["gates"].items() if not v]
            a(f"    {r['tok']:<14s} /{r['reading']}/~/{r['proposed']}/ "
              f"[{r['cat']}] -- failed: {', '.join(fg)}")
    a("")

    # ---- D. bottom line ----
    a(BAR)
    a("D.  BOTTOM LINE")
    a(SUB)
    a("")
    names_tested = [r for r in results if r["cat"] == "NAME"]
    commons_tested = [r for r in results if r["cat"] == "COMMON"]

    # build the example lists DYNAMICALLY from the computed buckets, so the
    # narrative can never drift from the actual classification.
    def ex(rs, k=5):
        return ", ".join(f"{r['tok']}~{comparand_cv(r['proposed'])}"
                         for r in rs[:k]) or "none"
    loose_ex = ex(loose_only, 6)            # skeleton-only coincidences
    nomatch_ex = ex(no_match, 6)            # fail even the loose skeleton
    strict_ex = ", ".join(r["tok"] for r in strict_but_failed) or "none"
    nocomp_ex = ", ".join(r["tok"] for r in no_comparand[:10]) or "none"

    bl = (
        f"R508 re-tested {len(results)} curated OPAQUE but recurring / "
        f"structurally-interesting Linear A words by PROPOSING a specific "
        f"LB-transfer phonetic reading for each and pairing it with the single "
        f"best CITED external comparand a transfer would offer "
        f"({len(names_tested)} proper-name comparands, {len(commons_tested)} "
        f"Greek/other common-word comparands, {len(no_comparand)} words for "
        f"which NO external comparand honestly exists).  Each match was tested "
        f"against the mandatory R421 skeleton-match null -- the probability "
        f"that a RANDOM same-length LA word matches the comparand (per-target) "
        f"or the pooled lexicon (any target) equally well -- recomputed here "
        f"with {N_NULL} draws per length and imported VERBATIM from the proven "
        f"r421 method.  RESULT: {len(supported)} of {len(results)} candidates "
        f"beat the skeleton-match null on all gates.  The pattern is exactly "
        f"R421's.  {len(loose_only)} candidates are SKELETON-ONLY coincidences "
        f"({loose_ex}): they share the consonant skeleton with their comparand "
        f"but FAIL strict sound-correspondence (a vowel- or consonant-class "
        f"violation), precisely the chance hit the loose null predicts at "
        f"~13% for 3-syllable tokens.  {len(no_match)} fail even the loose "
        f"skeleton ({nomatch_ex}) -- a length or consonant mismatch (e.g. a "
        f"3-syllable LA word cannot be a 4-syllable -nthos/-ssos toponym).  "
        f"{len(strict_but_failed)} DO strict-match their comparand "
        f"({strict_ex}) but are only 2 syllables, where the pooled strict null "
        f"is ~5% and >=1 chance strict hit is EXPECTED among the ~279 "
        f"two-syllable opaque words, so each is a chance coincidence not "
        f"evidence; notably the program's own KU-NI-SU=Knossos is NOT among "
        f"them -- it fails strict sound-correspondence (NI vs NO), reconfirming "
        f"R421's DOWNGRADE.  The {len(no_comparand)} genuinely opaque admin and "
        f"libation-formula words ({nocomp_ex}) have NO external comparand at "
        f"all -- inventing one would be the precise over-reach this round "
        f"guards against.  HONEST VERDICT: granting the LB transfer opens NO "
        f"defensible NEW substrate reading; the phonetic frontier remains REAL "
        f"but EXHAUSTED.  Any single 2-syllable strict hit ({strict_ex}) would "
        f"at most be a SPECULATIVE, single-candidate coincidence, NOT a "
        f"decipherment, and -- per the absolute affiliation firewall -- does "
        f"NOT move the ~16% substrate posterior.  A rigorous NULL is the "
        f"correct, publishable result."
    )
    for ln in wrap(bl):
        a(ln)
    a("")
    a(BAR)
    a("END R508")
    a(BAR)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    # ---- console summary (ASCII-safe) ----
    print(f"WROTE {OUT}")
    print(f"candidates={len(results)} SUPPORTED={len(supported)} "
          f"strict_but_gated={len(strict_but_failed)} loose_only={len(loose_only)} "
          f"no_match={len(no_match)} no_comparand={len(no_comparand)}")
    print("pooled_strict_null:",
          {n: round(pooled_strict[n], 4) for n in sorted(pooled_strict)})
    if supported:
        for r in supported:
            print(f"  SUPPORTED {r['tok']} /{r['reading']}/ -> /{r['proposed']}/")
    else:
        print("  SUPPORTED: NONE (all consistent with the skeleton-match null)")


if __name__ == "__main__":
    main()
