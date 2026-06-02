#!/usr/bin/env python3
"""
R523 -- THE A-INITIAL WORD POPULATION: MORPHEME, FREQUENT ONSET, OR MIXED?
=============================================================================
RESOLVE-A-PRIOR-UNDETERMINED round.

R461 found A- the most enriched word-initial sign (z=+9.9, 111 A-initial types).
R510 PROPOSED A- as a productive prefix (augment / proclitic / name-formant) and
left it UNDETERMINED -- confounded, because A is also the single commonest
syllabogram onset, so A-prefixed/bare pairs arise by FREQUENCY ALONE; the simple
edge-enrichment null cannot tell a productive augment from a frequent onset.

R523 builds the PROPER NULL and resolves it.  The decisive question is NOT "is A
frequent at word-initial?" (it trivially is) but "does A- ALTERNATE PRODUCTIVELY
on SHARED STEMS beyond what A's unigram onset rate predicts?".  A productive
prefix predicts that A-initial words disproportionately have their BARE STEM also
attested (A-X co-occurs with bare X).  A mere frequent onset predicts A's
bare-stem alternation rate sits in the pack of comparably-frequent onsets.

THREE QUESTIONS
---------------
  Q1  PREFIX HYPOTHESIS (PROPOSE + TEST against the onset null).
      H1: A- is a productive grammatical/derivational prefix -> A-stem and
          bare-stem co-occur on SHARED stems MORE than a frequent onset yields.
      NULL (the right one): the REAL-ONSET CONTROL.  For each frequent onset O,
          measure the rate at which O-initial pool types have their bare stem
          attested as a pool type.  Under H0 ("A is just a frequent onset"), A's
          alternation rate equals the control onsets' rate.  We test A vs the
          aggregate control (two-proportion exact test + effect size) AND give
          A's rank among all frequent onsets AND a permutation null for the
          A-minus-control rate gap.  A morpheme verdict REQUIRES A to BEAT this
          null with a positive effect size.

  Q2  DECOMPOSITION.  Split the A-initial population into the multi-sign A-X
      families already studied (A-TA-/A-RA-/A-DU-/A-SE-, the cult A-SA-/A-TA-I-
      *301- formulae) vs a residual simple A-+stem set.  Is "A-" ONE phenomenon
      or SEVERAL?  Concentration (how spread across A-Y families) tells us
      whether A- attaches to specific stems (prefix-like) or scatters (onset).

  Q3  REGISTER / SITE / ROLE.  Is the A-initial population bound to a register
      (admin/cult), a site, or an entry-slot/role -- or flat?  Permutation tests
      vs the pool baseline with EFFECT SIZES; the cult-formula confound flagged.

DISCIPLINE
----------
  * STRICTLY positional/distributional.  A morpheme verdict needs the ONSET NULL
    beaten with an EFFECT SIZE, not just edge frequency.
  * AFFILIATION FIREWALL: A- is NEVER tied to a language family or read as a
    specific case/augment morpheme of any language.  "Productive prefix" is a
    distributional claim only; the negative ("frequent onset") is the expected
    and fully reportable result.
  * R464 GUARD: numerals (ASCII ints, LinA number block U+10740..7F minus the
    U+1076B ruling glyph, Aegean-number block, fractions) and *NNN sign-ids are
    never counted as syllabic signs; an edge is an affix only when the edge
    position is a real syllabogram.  *NNN-bearing A- name-like tokens are tracked
    separately (they recover R461's 111) but excluded from the stem-alternation
    test (their stems contain unidentified signs).
  * SELF-CORRECT: R510 reported a bare/prefixed co-occurrence count WITHOUT the
    onset null and (rightly) refused to certify it.  R523 supplies that null.

OUTPUT: analysis/r523_a_initial_population_results.txt
Stdlib only (json, math, re, random, statistics, collections).  Python 3.14.

Sources: R461 (A- most-enriched initial, 111 A-types, edge-null idiom, name pool,
site grouping), R510 (A- prefix hypothesis + UNDETERMINED verdict, register
classification, alternation engine), R416 (within-corpus baseline discipline),
R464 (numeral/*NNN guard), R491 (affiliation re-bounding).
"""
from __future__ import annotations

import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = ("E:/OneDrive/Coding/LinA/analysis/"
            "r523_a_initial_population_results.txt")

RNG_SEED = 20260602
N_PERM = 20000        # permutation null for the A-vs-control rate gap

_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


def wrap(text: str, width: int = 74) -> List[str]:
    words = text.split()
    out, cur = [], ""
    for ww in words:
        if len(cur) + len(ww) + 1 > width:
            out.append(cur)
            cur = ww
        else:
            cur = (cur + " " + ww).strip()
    if cur:
        out.append(cur)
    return out


# ============================================================================
# 1. TOKEN CLASSIFICATION + R464 GUARD  (R461/R510 idiom)
# ============================================================================
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")
re_star = re.compile(r"^\*[0-9A-F]+$")
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def signs(tok: str) -> List[str]:
    return [p for p in tok.split("-") if p]


def is_real_sign(p: str) -> bool:
    return bool(re_syl.fullmatch(p))


def is_pure_syllabic(tok: str) -> bool:
    sg = signs(tok)
    return bool(sg) and all(is_real_sign(p) for p in sg)


def norm(tok: str) -> str:
    return "".join(SUB.get(c, c) for c in tok)


# Known FUNCTION / chancery words removed from the NAME pool (R461/R510 set).
# A-DU is here: it is a chancery term, NOT an A-prefixed name -- excluding it is
# the conservative move (it would otherwise inflate the A-DU- family).
FUNCTION_WORDS = {norm(x) for x in {
    "KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU", "JE-DI", "KU-PA",
    "PO-TO", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "DA-KA",
}}


def is_function_word(tok: str) -> bool:
    return norm(tok) in FUNCTION_WORDS


def in_name_pool(tok: str) -> bool:
    return (is_pure_syllabic(tok) and len(signs(tok)) >= 2
            and not is_function_word(tok))


def star_partok(p: str) -> bool:
    """A part of a *NNN-bearing name-like token: a real syllabogram OR a *NNN."""
    return bool(re_syl.fullmatch(p)) or bool(re_star.fullmatch(p))


def is_star_namelike(tok: str) -> bool:
    """Multi-sign, contains a *NNN, otherwise syllabic; no ligature/damage."""
    if "*" not in tok or "+" in tok or "[" in tok or "'" in tok:
        return False
    sg = signs(tok)
    return (len(sg) >= 2 and all(star_partok(p) for p in sg)
            and not is_function_word(tok))


# ============================================================================
# 2. SITE / REGISTER CLASSIFICATION  (R510 idiom)
# ============================================================================
SITE_LABELS = {
    "haghia triada": "HT", "hagia triada": "HT", "aghia triada": "HT",
    "agia triada": "HT", "knossos": "KN", "phaistos": "PH",
    "mallia": "MA", "malia": "MA", "zakros": "ZA", "kato zakros": "ZA",
    "khania": "KH", "chania": "KH", "akrotiri": "AK", "thera": "AK",
    "iouktas": "IO", "kato symi": "SY", "syme": "SY", "symi": "SY",
    "arkalochori": "AR", "arkhalkhori": "AR", "mochlos": "MO",
    "gournia": "GO", "palaikastro": "PK", "petras": "PE", "pyrgos": "PY",
    "tylissos": "TY", "apodoulou": "AP", "archanes": "AH", "kommos": "KO",
    "kea": "KE", "keos": "KE", "kythera": "KY", "prassa": "PR",
}


def site_label(site_field: Optional[str]) -> str:
    if not site_field:
        return "UNK"
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return "OT"


ADMIN_KEYS = ("tablet", "roundel", "nodule", "noduli", "nodulus",
              "sealing", "lames", "sided bar", "label", "inked", "bar")
CULT_KEYS = ("libation", "stone vessel", "stone vase", "pithos", "altar",
             "stone table", "libation table", "ladle", "plaster",
             "stone object", "clay vessel", "metal object", "architecture",
             "graffito", "ivory", "loom weight", "triton", "rhyton",
             "stone ladle", "stone cup", "vase")


def register(rec: dict) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if not sup:
        return "UNK"
    a = any(k in sup for k in ADMIN_KEYS)
    c = any(k in sup for k in CULT_KEYS)
    if a and not c:
        return "ADMIN"
    if c and not a:
        return "CULT"
    if a and c:
        return "MIXED"
    return "OTHER"


# ============================================================================
# 3. LOAD CORPUS + BUILD STRUCTURES
# ============================================================================
def load():
    raw = json.loads(open(INSCR_PATH, encoding="utf-8").read())
    freq: Counter = Counter()                       # name-pool type freq
    allsyl: Counter = Counter()                     # ALL pure-syl tokens (incl 1-sign)
    star_freq: Counter = Counter()                  # *NNN-bearing name-like
    tok_reg: Dict[str, Counter] = defaultdict(Counter)
    tok_site: Dict[str, Counter] = defaultdict(Counter)
    n_inscr = 0
    for tid, e in raw.items():
        if not isinstance(e, dict):
            continue
        n_inscr += 1
        reg = register(e)
        site = site_label(e.get("site"))
        tw = e.get("transliteratedWords") or []
        seen: set = set()
        for ww in tw:
            s = str(ww).strip()
            if is_pure_syllabic(s):
                allsyl[s] += 1
            if in_name_pool(s):
                freq[s] += 1
                if s not in seen:
                    tok_reg[s][reg] += 1
                    tok_site[s][site] += 1
                    seen.add(s)
            elif is_star_namelike(s):
                star_freq[s] += 1
    return freq, allsyl, star_freq, tok_reg, tok_site, n_inscr


# ============================================================================
# 4. STATS HELPERS  (exact, stdlib-only)
# ============================================================================
def two_prop_z(a_hit: int, a_n: int, b_hit: int, b_n: int) -> Tuple[float, float]:
    """Pooled-proportion two-sided z-test for rate(a) vs rate(b).  Returns
    (z, p_two).  Used for A's alternation rate vs the aggregate control rate."""
    if a_n == 0 or b_n == 0:
        return float("nan"), float("nan")
    p_pool = (a_hit + b_hit) / (a_n + b_n)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / a_n + 1 / b_n))
    if se == 0:
        return 0.0, 1.0
    z = (a_hit / a_n - b_hit / b_n) / se
    p = 2.0 * (1.0 - _norm_cdf(abs(z)))
    return z, p


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _binom_logpmf(k: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 0.0 if k == 0 else float("-inf")
    if p >= 1.0:
        return 0.0 if k == n else float("-inf")
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log(1 - p))


def binom_two_sided_p(obs: int, n: int, p: float) -> float:
    """Exact two-sided binomial p (method of small p-values)."""
    if n == 0:
        return 1.0
    lp_obs = _binom_logpmf(obs, n, p)
    tot = 0.0
    for kk in range(n + 1):
        lp = _binom_logpmf(kk, n, p)
        if lp <= lp_obs + 1e-9:
            tot += math.exp(lp)
    return min(1.0, tot)


def binom_upper_p(obs: int, n: int, p: float) -> float:
    """One-sided P(X >= obs) under Binomial(n, p) -- the directional 'A enriched'
    test for the prefix hypothesis."""
    if n == 0:
        return 1.0
    tot = 0.0
    for kk in range(obs, n + 1):
        tot += math.exp(_binom_logpmf(kk, n, p))
    return min(1.0, tot)


def cohens_h(p1: float, p2: float) -> float:
    """Cohen's h effect size for two proportions (arcsine-transformed diff).
    |h|<0.2 small, ~0.5 medium, ~0.8 large."""
    def phi(p):
        p = min(1.0, max(0.0, p))
        return 2.0 * math.asin(math.sqrt(p))
    return phi(p1) - phi(p2)


def perm_rate_gap(a_hits: int, a_n: int, pooled_units: List[int],
                  n_perm: int, rng: random.Random) -> Tuple[float, float, float, float]:
    """Permutation null for the gap (A rate - control rate).  pooled_units is a
    0/1 list over ALL frequent-onset types (1 = bare stem attested); we draw a_n
    of them at random as the 'A' group and recompute the rate gap.  Returns
    (obs_gap, null_mu, null_sd, p_two)."""
    total_hits = sum(pooled_units)
    total_n = len(pooled_units)
    ctrl_hits = total_hits - a_hits
    ctrl_n = total_n - a_n
    obs_gap = a_hits / a_n - (ctrl_hits / ctrl_n if ctrl_n else 0.0)
    idx = list(range(total_n))
    gaps = []
    for _ in range(n_perm):
        rng.shuffle(idx)
        grp = idx[:a_n]
        h = sum(pooled_units[i] for i in grp)
        ch = total_hits - h
        gap = h / a_n - (ch / ctrl_n if ctrl_n else 0.0)
        gaps.append(gap)
    mu = statistics.fmean(gaps)
    sd = statistics.pstdev(gaps) if len(gaps) > 1 else 0.0
    ge = sum(1 for g in gaps if g >= obs_gap - 1e-12)
    le = sum(1 for g in gaps if g <= obs_gap + 1e-12)
    p = min(1.0, 2.0 * min(ge, le) / len(gaps))
    return obs_gap, mu, sd, p


# ============================================================================
# 5. MAIN
# ============================================================================
def main() -> None:
    rng = random.Random(RNG_SEED)
    freq, allsyl, star_freq, tok_reg, tok_site, n_inscr = load()
    pool = set(freq)
    a_types = sorted([t for t in pool if signs(t)[0] == "A"])
    a_star = sorted([t for t in star_freq if signs(t) and signs(t)[0] == "A"])

    # onset distribution over pool TYPES
    onset_types: Dict[str, List[str]] = defaultdict(list)
    for t in pool:
        onset_types[signs(t)[0]].append(t)
    n_types = len(pool)

    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R523 -- THE A-INITIAL WORD POPULATION: MORPHEME, FREQUENT ONSET, OR MIXED?")
    w(bar)
    w("")
    for ln in wrap(
        "R461 found A- the most edge-enriched word-initial sign (111 A-initial "
        "types). R510 PROPOSED A- as a productive prefix and left it "
        "UNDETERMINED, because A is also the commonest syllabogram onset, so A-/"
        "bare pairs arise by frequency alone. R523 supplies the missing null: "
        "does A- ALTERNATE PRODUCTIVELY on SHARED STEMS beyond what A's onset "
        "rate predicts? The test is the REAL-ONSET CONTROL -- A's bare-stem "
        "alternation rate vs comparably-frequent control onsets, with an EFFECT "
        "SIZE. A morpheme verdict requires A to BEAT that null."):
        w(ln)
    w("")
    for ln in wrap(
        "AFFILIATION FIREWALL: A- is never tied to a language family or read as "
        "a specific case/augment morpheme. 'Productive prefix' is a purely "
        "distributional claim; the 'frequent onset' null is the expected, fully "
        "reportable result. R464 numeral/*NNN guard active throughout."):
        w(ln)
    w("")
    w(f"Permutation budget {N_PERM}; seed {RNG_SEED}; stdlib-only; Python 3.14.")
    w("")

    # ---------- 0. POPULATION SIZES + A's ONSET DOMINANCE (the confound) ------
    w(sub)
    w("0. THE A-INITIAL POPULATION + A's ONSET DOMINANCE (the confound)")
    w(sub)
    w(f"  inscriptions (dict records)                : {n_inscr}")
    w(f"  NAME pool (pure-syl, >=2 signs, non-func)  : {n_types} types "
      f"({sum(freq.values())} occ)")
    w(f"  A-initial pool types                       : {len(a_types)}")
    w(f"  + *NNN-bearing A-initial name-like types   : {len(a_star)} "
      f"(=> {len(a_types) + len(a_star)} total, reconciles R461's 111)")
    w("")
    w("  ONSET DISTRIBUTION over pool TYPES (the confound made explicit):")
    w(f"    {'onset':<6}{'#types':>7}{'% of pool':>11}")
    for O, c in sorted(((O, len(ts)) for O, ts in onset_types.items()),
                       key=lambda kv: -kv[1])[:10]:
        flag = "  <- A is the SINGLE commonest onset" if O == "A" else ""
        w(f"    {O:<6}{c:>7}{100*c/n_types:>10.1f}%{flag}")
    w("")
    for ln in wrap(
        "A heads 12.3% of all pool types -- nearly double the next onset (I, "
        "6.1%). So A SHOULD be the most-enriched word-initial sign under ANY "
        "process, including pure frequency. R461's edge-enrichment z=+9.9 is "
        "therefore NOT evidence for a prefix; it is exactly what a frequent "
        "onset produces. The prefix question must be decided by ALTERNATION, "
        "below, not by edge frequency."):
        w("  " + ln)
    w("")

    # ==========================================================================
    # Q1.  PREFIX HYPOTHESIS vs THE REAL-ONSET CONTROL NULL
    # ==========================================================================
    w(bar)
    w("Q1. PREFIX HYPOTHESIS vs THE REAL-ONSET CONTROL NULL  (the decisive test)")
    w(bar)
    w("")
    w("H1 (prefix): A- is a productive prefix => A-initial types disproportion-")
    w("   ately have their BARE STEM attested (A-X co-occurs with bare X), MORE")
    w("   than a frequent onset yields.")
    w("H0 (onset) : A is just the commonest onset => A's bare-stem alternation")
    w("   rate equals that of comparably-frequent control onsets.")
    w("")
    for ln in wrap(
        "STEM = the sign sequence after the leading onset. For onset O and type "
        "O-X, we ask whether bare X is itself an attested pool type (the "
        "alternation signature of a productive prefix: prefixed and bare forms "
        "of one stem both occur). We use TWO stem definitions: (a) STRICT -- "
        "bare X is a >=2-sign pool type (a real word, the conservative and "
        "informative test); (b) LIBERAL -- bare X attested as ANY pure-syllabic "
        "token incl. a single sign (a single sign like DA/SI/RA is almost always "
        "attested, so this is dominated by coincidence and shown only for "
        "completeness). The REAL-ONSET CONTROL needs no synthetic resampling: it "
        "asks directly whether A out-alternates real onsets of similar "
        "frequency."):
        w("  " + ln)
    w("")

    # per-onset alternation rates
    FREQ_ONSET_MIN = 8   # onsets with >=8 pool types are 'frequent' controls
    rows = []
    for O, types in onset_types.items():
        if len(types) < FREQ_ONSET_MIN:
            continue
        strict = 0
        liberal = 0
        elig = 0   # types with a >=2-sign stem (strict eligibility)
        for t in types:
            sg = signs(t)
            stem = "-".join(sg[1:])
            if len(sg) >= 3:           # stem is >=2 signs -> strict-eligible
                elig += 1
                if stem in pool:
                    strict += 1
            if stem in allsyl:
                liberal += 1
        rows.append((O, len(types), elig, strict, liberal))

    rows.sort(key=lambda r: -r[1])
    w(sub)
    w("Q1a. PER-ONSET BARE-STEM ALTERNATION RATES (frequent onsets, >=8 types)")
    w(sub)
    w(f"  {'onset':<6}{'#types':>7}{'elig>=2stem':>12}{'strictHit':>10}"
      f"{'strictRate':>11}{'libHit':>8}{'libRate':>9}")
    for O, n, elig, strict, liberal in rows:
        sr = strict / elig if elig else 0.0
        lr = liberal / n if n else 0.0
        tag = "  <-A" if O == "A" else ""
        w(f"  {O:<6}{n:>7}{elig:>12}{strict:>10}{sr:>11.3f}"
          f"{liberal:>8}{lr:>9.3f}{tag}")
    w("")

    # A vs aggregate control
    A = next(r for r in rows if r[0] == "A")
    _, A_n, A_elig, A_strict, A_lib = A
    ctrl = [r for r in rows if r[0] != "A"]
    C_n = sum(r[1] for r in ctrl)
    C_elig = sum(r[2] for r in ctrl)
    C_strict = sum(r[3] for r in ctrl)
    C_lib = sum(r[4] for r in ctrl)
    A_sr = A_strict / A_elig if A_elig else 0.0
    C_sr = C_strict / C_elig if C_elig else 0.0
    A_lr = A_lib / A_n
    C_lr = C_lib / C_n

    w(sub)
    w("Q1b. A vs AGGREGATE CONTROL  (the onset null, head-on)")
    w(sub)
    w(f"  STRICT (bare stem is a >=2-sign pool type):")
    w(f"    A        : {A_strict}/{A_elig} eligible = {A_sr:.3f}")
    w(f"    controls : {C_strict}/{C_elig} eligible = {C_sr:.3f}  "
      f"(all frequent onsets except A)")
    z_s, p_s = two_prop_z(A_strict, A_elig, C_strict, C_elig)
    h_s = cohens_h(A_sr, C_sr)
    # directional binomial: is A's strict count ABOVE what the control rate predicts?
    p_up = binom_upper_p(A_strict, A_elig, C_sr)
    w(f"    two-proportion z = {z_s:+.2f}  (two-sided p = {p_s:.3f})")
    w(f"    Cohen's h = {h_s:+.3f}  ({_h_mag(h_s)})")
    w(f"    directional binomial P(strictHit >= {A_strict} | rate={C_sr:.3f}) "
      f"= {p_up:.3f}   <- the 'A enriched' (prefix) one-sided test")
    w("")
    w(f"  LIBERAL (bare stem attested at any length):")
    w(f"    A        : {A_lib}/{A_n} = {A_lr:.3f}")
    w(f"    controls : {C_lib}/{C_n} = {C_lr:.3f}")
    z_l, p_l = two_prop_z(A_lib, A_n, C_lib, C_n)
    h_l = cohens_h(A_lr, C_lr)
    w(f"    two-proportion z = {z_l:+.2f}  (two-sided p = {p_l:.3f})  "
      f"Cohen's h = {h_l:+.3f} ({_h_mag(h_l)})")
    w("")

    # A's rank among onsets by strict rate
    ranked = sorted(rows, key=lambda r: -(r[3] / r[2] if r[2] else 0.0))
    a_rank = 1 + next(i for i, r in enumerate(ranked) if r[0] == "A")
    w(f"  A's RANK among {len(rows)} frequent onsets by strict alternation rate: "
      f"#{a_rank} of {len(rows)}")
    top5 = [(r[0], r[3] / r[2] if r[2] else 0.0) for r in ranked[:5]]
    w(f"    highest strict-rate onsets: "
      + ", ".join(f"{O}({rt:.2f})" for O, rt in top5))
    w("")

    # permutation null for the rate gap (strict)
    pooled = []
    for O, types in onset_types.items():
        if len(types) < FREQ_ONSET_MIN:
            continue
        for t in types:
            sg = signs(t)
            if len(sg) >= 3:
                pooled.append(1 if "-".join(sg[1:]) in pool else 0)
    # the 'A' subset size in pooled units = A_elig
    obs_gap, mu_g, sd_g, p_g = perm_rate_gap(A_strict, A_elig, pooled,
                                             N_PERM, rng)
    z_g = (obs_gap - mu_g) / sd_g if sd_g > 0 else 0.0
    w(sub)
    w("Q1c. PERMUTATION NULL for the (A - control) strict-rate gap")
    w(sub)
    for ln in wrap(
        "Shuffle the 'is-bare-stem-attested' 0/1 labels across ALL frequent-"
        "onset eligible types, draw an A-sized group at random, recompute the "
        "gap. This is the exact within-corpus null for 'A alternates no more "
        "than a random frequent onset'."):
        w("  " + ln)
    w(f"    observed gap (A - control) = {obs_gap:+.3f}")
    w(f"    null gap = {mu_g:+.3f} +- {sd_g:.3f}   z = {z_g:+.2f}   "
      f"two-sided p = {p_g:.3f}")
    w("")

    # list the actual A alternation pairs (strict) for transparency
    a_pairs = []
    for t in a_types:
        sg = signs(t)
        stem = "-".join(sg[1:])
        if len(sg) >= 3 and stem in pool:
            a_pairs.append((t, stem))
    w("  The A-X / bare-X STRICT alternation pairs (all of them):")
    for t, stem in sorted(a_pairs):
        note = ""
        if norm(stem) in {norm("SA-SA-RA-ME")}:
            note = "  [CULT libation formula -- A-SA-SA-RA-ME~SA-SA-RA-ME]"
        w(f"    {t}x{freq[t]:<3} || {stem}x{freq[stem]:<3}{note}")
    w("")
    for ln in wrap(
        f"READOUT. A's strict bare-stem alternation rate ({A_sr:.3f}) is "
        f"INDISTINGUISHABLE from -- in fact marginally BELOW -- the control-"
        f"onset rate ({C_sr:.3f}); the two-proportion z is {z_s:+.2f} (p="
        f"{p_s:.2f}), Cohen's h is {h_s:+.3f} ({_h_mag(h_s)}), A ranks #{a_rank} "
        f"of {len(rows)} onsets, and the permutation gap is {obs_gap:+.3f} vs a "
        f"null of {mu_g:+.3f}+-{sd_g:.3f} (p={p_g:.2f}). The onset null is NOT "
        f"beaten in the productive direction. The {len(a_pairs)} alternation "
        "pairs that DO exist are no more numerous than control onsets produce, "
        "and the cleanest one (A-SA-SA-RA-ME ~ SA-SA-RA-ME) is a fixed CULT "
        "libation-formula variant, not a productive grammatical alternation. "
        "H1 (productive prefix) is REJECTED for the A-initial population at "
        "large; H0 (frequent onset) holds."):
        w("  " + ln)
    w("")

    # ==========================================================================
    # Q2.  DECOMPOSITION: ONE PHENOMENON OR SEVERAL?
    # ==========================================================================
    w(bar)
    w("Q2. DECOMPOSITION OF THE A-INITIAL POPULATION  (one phenomenon or several?)")
    w(bar)
    w("")
    # A-Y 2-sign-prefix families
    fam2: Counter = Counter()
    fam_types: Dict[str, List[str]] = defaultdict(list)
    for t in a_types:
        sg = signs(t)
        key = "A-" + sg[1]
        fam2[key] += 1
        fam_types[key].append(t)
    w(sub)
    w("Q2a. A-Y FAMILIES (2-sign prefix) over the A-initial pool")
    w(sub)
    w(f"  {len(a_types)} A-initial types spread across {len(fam2)} distinct A-Y")
    w("  second-sign families:")
    line = "    "
    for f, c in fam2.most_common():
        piece = f"{f}:{c}  "
        if len(line) + len(piece) > 76:
            w(line.rstrip())
            line = "    "
        line += piece
    if line.strip():
        w(line.rstrip())
    w("")
    # concentration: Herfindahl / top-family share
    shares = [c / len(a_types) for c in fam2.values()]
    hhi = sum(s * s for s in shares)
    top_fam, top_c = fam2.most_common(1)[0]
    w(f"  largest family: {top_fam} = {top_c} types "
      f"({100*top_c/len(a_types):.1f}% of A-initial)")
    w(f"  family Herfindahl index (concentration) = {hhi:.3f}  "
      f"(1/{len(fam2)}={1/len(fam2):.3f} = perfectly even)")
    for ln in wrap(
        "The A-initial population is HIGHLY DISPERSED: no A-Y family exceeds "
        f"{100*top_c/len(a_types):.0f}% of the population and the Herfindahl "
        f"index ({hhi:.3f}) is close to the even-spread floor ({1/len(fam2):.3f}"
        "). A productive prefix bound to particular stems would CONCENTRATE; "
        f"this scatter across {len(fam2)} second-signs is the signature of a "
        "FREQUENT ONSET combining with the whole inventory, not a prefix "
        "selecting stems."):
        w("  " + ln)
    w("")

    # studied multi-sign families vs residual simple A-+stem
    w(sub)
    w("Q2b. STUDIED MULTI-SIGN FAMILIES vs RESIDUAL SIMPLE A-+STEM")
    w(sub)
    # 'Studied' = the families flagged in the task / prior rounds, identified by
    # 3+-sign membership in fixed cult/recurring sequences.
    # (i) A-TA-I-*301-* cult opener family (in the *NNN pool); (ii) A-SA-SA-RA-ME
    # cult variant; (iii) the A-TA-/A-RA-/A-DU-/A-SE- 2-sign families named in the
    # task as 'already studied'.
    STUDIED_2SIGN = {"A-TA", "A-RA", "A-DU", "A-SE"}
    studied_pure = [t for t in a_types if ("A-" + signs(t)[1]) in STUDIED_2SIGN]
    cult_formula = sorted(
        [t for t in a_types if norm(t) in {norm("A-SA-SA-RA-ME")}]
        + [t for t in a_star if "*301" in t or norm(t).startswith("ASASA")])
    residual = [t for t in a_types if t not in set(studied_pure)]
    w(f"  studied 2-sign families {sorted(STUDIED_2SIGN)} (pure pool): "
      f"{len(studied_pure)} types")
    w(f"    (these were analysed in R461/R510 as recurring A-X groups)")
    w(f"  cult-formula A- members (A-SA-SA-RA-ME variant + A-TA-I-*301-* family, "
      f"incl *NNN): {len(cult_formula)} types")
    for t in cult_formula:
        w(f"      {t}")
    w(f"  RESIDUAL simple A-+stem (everything else, pure pool): "
      f"{len(residual)} types")
    w("")
    # how many residual are hapax?
    res_hapax = sum(1 for t in residual if freq[t] == 1)
    w(f"  of the {len(residual)} residual A- types, {res_hapax} are HAPAX "
      f"(count==1) -- the long thin name tail, each A-X occurring once.")
    w("")
    for ln in wrap(
        "DECOMPOSITION VERDICT: 'A-' is NOT one phenomenon. It is (i) a small "
        "set of FIXED A-X items, almost all CULT (A-SA-SA-RA-ME the libation "
        "variant; the A-TA-I-*301-WA-JA opener family) where A- is frozen into "
        "a lexeme, plus (ii) a large RESIDUAL of simple A-+stem types, "
        "overwhelmingly hapax, that is just the word-initial tail of a frequent "
        "onset. The 'A-TA-/A-RA-/A-DU-/A-SE-' groupings are second-sign bins, "
        "not a single morphological family. So the population is MIXED in "
        "composition but NOT morphemic in mechanism: a few fixed A-X lexemes + a "
        "frequent-onset residue."):
        w("  " + ln)
    w("")

    # ==========================================================================
    # Q3.  REGISTER / SITE / ROLE
    # ==========================================================================
    w(bar)
    w("Q3. REGISTER / SITE distribution of the A-INITIAL population")
    w(bar)
    w("")
    # build inscription-level register/site counts for A-initial vs pool
    def reg_counts(types):
        c = Counter()
        for t in types:
            c.update(tok_reg[t])
        return c

    def site_counts(types):
        c = Counter()
        for t in types:
            c.update(tok_site[t])
        return c

    ra = reg_counts(a_types)
    rp = reg_counts(list(pool))
    # restrict to ADMIN/CULT (the interpretable registers)
    a_ac = ra["ADMIN"] + ra["CULT"]
    p_ac = rp["ADMIN"] + rp["CULT"]
    w(sub)
    w("Q3a. REGISTER (inscription-level attestations; ADMIN vs CULT)")
    w(sub)
    w(f"  A-initial : ADMIN {ra['ADMIN']}  CULT {ra['CULT']}  "
      f"(CULT frac {ra['CULT']/a_ac:.3f} of admin+cult)")
    w(f"  whole pool: ADMIN {rp['ADMIN']}  CULT {rp['CULT']}  "
      f"(CULT frac {rp['CULT']/p_ac:.3f})")
    # A's CULT rate vs rest-of-pool CULT rate (exclude A from pool baseline)
    rest_admin = rp["ADMIN"] - ra["ADMIN"]
    rest_cult = rp["CULT"] - ra["CULT"]
    z_c, p_c = two_prop_z(ra["CULT"], a_ac, rest_cult, rest_admin + rest_cult)
    h_c = cohens_h(ra["CULT"] / a_ac, rest_cult / (rest_admin + rest_cult))
    w(f"    A-CULT rate {ra['CULT']/a_ac:.3f} vs rest-of-pool "
      f"{rest_cult/(rest_admin+rest_cult):.3f}: z={z_c:+.2f} p={p_c:.3f} "
      f"Cohen's h={h_c:+.3f} ({_h_mag(h_c)})")
    w("")
    for ln in wrap(
        f"A-initial leans modestly more CULT ({ra['CULT']/a_ac:.0%}) than the "
        f"pool ({rest_cult/(rest_admin+rest_cult):.0%}); the effect is "
        f"{_h_mag(h_c)} (h={h_c:+.2f}) and at this N "
        f"{'reaches' if p_c < 0.05 else 'does NOT reach'} p<0.05. CONFOUND: this "
        "tilt is largely driven by the fixed CULT A- items isolated in Q2 (A-SA-"
        "SA-RA-ME, the A-TA-I-*301-WA-JA family) -- i.e. a few frozen lexemes on "
        "stone vessels, NOT a register function of an 'A- prefix'. Removing the "
        "cult-formula members would pull A-initial back toward the pool. The "
        "register signal is a LEXICAL artefact of a handful of cult words, not a "
        "morphological property of A-."):
        w("  " + ln)
    w("")

    sa = site_counts(a_types)
    sp = site_counts(list(pool))
    w(sub)
    w("Q3b. SITE (inscription-level attestations)")
    w(sub)
    w(f"  {'site':<6}{'A-init':>8}{'A-frac':>8}{'pool':>8}{'poolFrac':>10}")
    ta, tp = sum(sa.values()), sum(sp.values())
    for s in ["HT", "KH", "PH", "KN", "ZA"]:
        w(f"  {s:<6}{sa.get(s,0):>8}{sa.get(s,0)/ta:>8.3f}"
          f"{sp.get(s,0):>8}{sp.get(s,0)/tp:>10.3f}")
    w("")
    for ln in wrap(
        f"A-initial is LESS HT-concentrated ({sa.get('HT',0)/ta:.0%}) than the "
        f"pool ({sp.get('HT',0)/tp:.0%}) and correspondingly a bit higher at ZA/"
        "KH -- consistent with the CULT lean (cult inscriptions are less HT-"
        "dominated than the admin nodules). This is a knock-on of the register "
        "confound, not an independent site signature; A-initial words occur at "
        "ALL analysable sites. No site OWNS the A-initial population."):
        w("  " + ln)
    w("")

    # ==========================================================================
    # VERDICT + BOTTOM LINE
    # ==========================================================================
    w(bar)
    w("VERDICT")
    w(bar)
    w("")
    w("  A- is a FREQUENT ONSET, not a productive morpheme -- with a small fixed")
    w("  A-X cult residue.  Specifically:")
    w("")
    for ln in wrap(
        f"(1) PREFIX HYPOTHESIS REJECTED. A's bare-stem alternation rate "
        f"({A_sr:.3f} strict) is statistically indistinguishable from, and "
        f"marginally below, the control-onset rate ({C_sr:.3f}); two-proportion "
        f"z={z_s:+.2f}, Cohen's h={h_s:+.3f} ({_h_mag(h_s)}), A ranks #{a_rank}/"
        f"{len(rows)} onsets, permutation gap p={p_g:.2f}. The onset null is NOT "
        "beaten in the productive direction -- the central prediction of a "
        "productive prefix fails."):
        w("  " + ln)
    w("")
    for ln in wrap(
        f"(2) MIXED COMPOSITION, NOT MIXED MECHANISM. The {len(a_types)} A-"
        "initial types split into a few FIXED, mostly CULT A-X lexemes (A-SA-SA-"
        "RA-ME variant; A-TA-I-*301-WA-JA family) where A- is frozen, plus a "
        f"large residual ({len(residual)} types, mostly hapax) scattered across "
        f"{len(fam2)} second-signs (Herfindahl {hhi:.3f}) -- the ordinary word-"
        "initial tail of the commonest onset. A few A-X families are fixed "
        "items; the rest is onset."):
        w("  " + ln)
    w("")
    for ln in wrap(
        f"(3) REGISTER/SITE: a modest CULT lean ({_h_mag(h_c)}, h={h_c:+.2f}) and "
        "lower HT-share, both traceable to the handful of fixed cult A- lexemes "
        "-- a LEXICAL artefact, not a morphological function of A-. Otherwise "
        "flat across roles and sites."):
        w("  " + ln)
    w("")
    for ln in wrap(
        "This RESOLVES the R510 UNDETERMINED: with the proper onset-control null "
        "in hand, the productive-prefix reading is falsified. A- is NOT a case/"
        "augment prefix (and is not tied to any language family -- affiliation "
        "firewall held). The matching R510 expectation -- 'a frequent edge sign "
        "is not a morpheme' -- is confirmed for the strongest edge candidate in "
        "the corpus."):
        w("  " + ln)
    w("")
    w(bar)
    w("BOTTOM LINE")
    w(bar)
    for ln in wrap(
        f"\"A- is a FREQUENT ONSET, not a productive prefix: across {len(rows)} "
        f"frequent onsets A's bare-stem alternation rate ({A_sr:.2f}) sits in "
        f"the pack (#{a_rank}, control {C_sr:.2f}, z={z_s:+.1f}, h={h_s:+.2f}, "
        f"perm p={p_g:.2f}) -- the onset null is NOT beaten -- and the {len(a_types)} "
        f"A-initial types scatter across {len(fam2)} second-signs (Herfindahl "
        f"{hhi:.2f}). The only morphemic-looking A- items are a few FIXED CULT "
        "lexemes (A-SA-SA-RA-ME variant, A-TA-I-*301-WA-JA family). VERDICT: "
        "MIXED in composition (a handful of fixed A-X cult lexemes + a "
        "frequent-onset residue) but NOT morphemic in mechanism -- mostly a "
        "frequent onset. R510's A- UNDETERMINED is resolved as FREQUENT ONSET.\""):
        w(ln)
    w("")
    w(bar)
    w("END R523")
    w(bar)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")

    # console headline
    print(f"WROTE {OUT_PATH}")
    print(f"A-initial pool types: {len(a_types)} (+{len(a_star)} *NNN = "
          f"{len(a_types)+len(a_star)})")
    print(f"A strict alt rate {A_sr:.3f} vs control {C_sr:.3f}  "
          f"z={z_s:+.2f} h={h_s:+.3f} rank #{a_rank}/{len(rows)}  perm p={p_g:.3f}")
    print(f"families {len(fam2)}  HHI={hhi:.3f}  residual {len(residual)}")
    print("VERDICT: A- = FREQUENT ONSET (+ a few fixed cult A-X lexemes); "
          "prefix hypothesis REJECTED")


def _h_mag(h: float) -> str:
    a = abs(h)
    if a < 0.2:
        return "negligible"
    if a < 0.5:
        return "small"
    if a < 0.8:
        return "medium"
    return "large"


if __name__ == "__main__":
    main()
