"""
R166 -- PG vs HATTIC sign-level co-occurrence analysis.

After R150-R165 the L2 substrate is best modelled as a PRE-GREEK + HATTIC
blend (each ~35%, with a Hittite/Sumerian/Luwian minority).  R163-R165
confirm LB continuity for the PG and Hattic families.

Fresh angle: at the SIGN LEVEL (not the family-DB-score level), are
PG-attributed LA tokens and Hattic-attributed LA tokens distinguishable
from each other and from the rest of CLEAN-CORE?

Two competing hypotheses:
  (A) PG and Hattic are DISTINCT substrate languages contributing to L2.
      => PG token sign distribution differs from Hattic sign distribution;
         each shows characteristic over-represented signs.  JS(PG, Hattic)
         should be comparable to JS(PG, CLEAN) and JS(Hattic, CLEAN).
  (B) PG and Hattic are a PRE-MIXED contact-zone substrate (or our DB
      hits are noise picking up the same shared sub-stratum).
      => PG and Hattic sign distributions look identical to each other,
         and both differ from CLEAN in the SAME direction.
         JS(PG, Hattic) << JS(PG, CLEAN) ~ JS(Hattic, CLEAN).

ALGORITHM
---------
1.  PG stratum = LA-CORE tokens from R158's STRICT-PG families:
       DI-KI-TE family   (5 tokens)
       A-TA-NA family    (3 tokens)
2.  Hattic stratum = LA-CORE tokens from R158's STRICT-Hattic families:
       SA-SA-RA family   (7 tokens, big)
       KA-NA family      (8 tokens)
       TA-NA-RA-TE-U-TI-NU  (1 token)
3.  CLEAN-CORE control = all CLEAN tokens that are NOT in the HEAVY-substrate
    families (i.e. NOT in any R158 STRICT family from any DB).  We use
    la_core_extraction.py-style HEAVY/PARTIAL/CLEAN classification PLUS the
    full R158 STRICT-family token registry as additional HEAVY items.

4.  For each stratum, compute:
       - unigram sign frequency
       - initial-sign distribution
       - final-sign distribution
       - bigram (adjacent-sign-pair) frequency
       - token length distribution

5.  Tests:
       - Chi-square on unigram distribution (PG vs Hattic, PG vs CLEAN,
         Hattic vs CLEAN), with cells collapsed when expected < 5.
       - Jensen-Shannon divergence for each pair, on unigram + initial +
         final + bigram distributions.
       - Mutual information I(SIGN ; STRATUM) over the 3 strata.
       - Signature signs: signs whose log-lift in stratum X relative to
         CLEAN is largest (positive = enriched in X, negative = depleted).

6.  Verdict heuristic:
       JS(PG, Hattic) close to 0    => (B) pre-mixed
       JS(PG, Hattic) >= min(JS(PG, CLEAN), JS(Hattic, CLEAN))
                                      => (A) distinct

CONSTRAINTS
-----------
- Stdlib only.
- N small.  PG stratum has 5 attestation-distinct tokens; Hattic 12-16.
  Bigrams are sparse.  Chi-square asymptotics may fail; we report both
  the test statistic with caveats and the JS divergence (which is robust
  to sparse cells but has its own caveats with low N).
- We weight by LA-corpus attestation count to put SIGNAL where it is
  actually written.
"""

from __future__ import annotations

import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r166_pg_hattic_sign_cooccurrence_results.txt"


# ---------------------------------------------------------------------------
# Known Linear A syllabograms (from la_core_extraction.py).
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


# ---------------------------------------------------------------------------
# R158 STRICT-family token registry (per R158 + R163 listings).
# Each entry: token -> (family, R158-affiliation)
# ---------------------------------------------------------------------------
R158_PG_FAMILIES = {
    "DI-KI-TE family": [
        "DI-KI-TE", "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    ],
    "A-TA-NA family": [
        "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE",
    ],
}

R158_HATTIC_FAMILIES = {
    "SA-SA-RA family": [
        "SA-SA-RA", "SA-SA-RA-ME",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "A-SA-SA-RA", "A-SA-SA-RA-ME",
    ],
    "KA-NA family": [
        "KA-NA", "U-NA-KA-NA", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA",
        "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "JA-SA-U-NA-KA-NA-SI", "KA-NA-NI-TI",
    ],
    "TA-NA-RA-TE-U-TI-NU": [
        "TA-NA-RA-TE-U-TI-NU",
    ],
}

# All R158 STRICT-family tokens (to exclude from CLEAN-CORE control)
R158_HEAVY_OTHER_FAMILIES = {
    "Hittite":  ["SE-KA-NA-SI", "TA-NU-MU-TI", "SI-RU-TE"],
    "Sumerian": ["SI-RU", "MA-RU", "MU-RU", "TA-NU-NI-KI-NA"],
    "Luwian":   [
        "A-TA-I-WA-JA", "A-TA-I-*301-WA-JA", "TA-NA-I-U-TI-NU",
        "JA-TA-I-U-JA", "A-NA-TI-WA-JA",
    ],
}


def all_substrate_tokens() -> set[str]:
    s: set[str] = set()
    for fam in R158_PG_FAMILIES.values():
        s.update(fam)
    for fam in R158_HATTIC_FAMILIES.values():
        s.update(fam)
    for fam in R158_HEAVY_OTHER_FAMILIES.values():
        s.update(fam)
    return s


# Tyrsenian HEAVY / PARTIAL lexemes from la_core_extraction.py.  We exclude
# these from CLEAN-CORE control.
HEAVILY_TYR_LEXEMES = {
    "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "A-TA", "TA-NA",
    "TU-RU-SA", "MU-RU-ME", "PA-RE",
    "MA-KA-RI-TE",
}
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
STRICT_TYR_SUFFIXES = {"SI", "TI", "NA"}


# ---------------------------------------------------------------------------
# Token parsing
# ---------------------------------------------------------------------------
def syllables_of(token: str) -> list[str]:
    """Return the list of (pure-syllabic) parts of a token. Drops logograms (*NNN)."""
    t = token.replace("₂", "2").replace("₃", "3")
    parts = [p for p in t.split("-") if p]
    out: list[str] = []
    for p in parts:
        if p.startswith("*"):
            continue  # logogram, drop from sign analysis
        if p in KNOWN_SYLLABLES:
            out.append(p)
        else:
            # unknown syllable; skip
            pass
    return out


def is_pure_syllabic(token: str) -> bool:
    """All hyphen-parts (after dropping logograms) are known syllabograms."""
    t = token.replace("₂", "2").replace("₃", "3")
    parts = [p for p in t.split("-") if p and not p.startswith("*")]
    if not parts:
        return False
    return all(p in KNOWN_SYLLABLES for p in parts)


# ---------------------------------------------------------------------------
# Load LA corpus & build token attestation Counter
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with CORPUS.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_token_attestations(data) -> Counter:
    c: Counter = Counter()
    for _, insc in data.items():
        tws = insc.get("transliteratedWords") or []
        for w in tws:
            if not w or w in ("\n", "—"):
                continue
            w = str(w).strip()
            if not w:
                continue
            # numeric / ideogram-only / non-letter
            import re as _re
            if _re.match(r"^\d+$", w):
                continue
            if not _re.search(r"[A-Za-z]", w):
                continue
            w = w.replace("₂", "2").replace("₃", "3")
            c[w] += 1
    return c


# ---------------------------------------------------------------------------
# Build the 3 strata
# ---------------------------------------------------------------------------
def build_strata(att: Counter) -> tuple[
    dict[str, int],  # PG token -> attestations
    dict[str, int],  # Hattic token -> attestations
    dict[str, int],  # CLEAN control token -> attestations
]:
    """Return PG, Hattic, CLEAN-CORE control sets weighted by attestations."""
    pg_tokens: dict[str, int] = {}
    for _fam, toks in R158_PG_FAMILIES.items():
        for t in toks:
            pg_tokens[t] = att.get(t, 0)

    hattic_tokens: dict[str, int] = {}
    for _fam, toks in R158_HATTIC_FAMILIES.items():
        for t in toks:
            hattic_tokens[t] = att.get(t, 0)

    # CLEAN-CORE control: pure-syllabic tokens NOT in any heavy / partial set
    substrate_set = all_substrate_tokens()
    exclude = substrate_set | HEAVILY_TYR_LEXEMES | PARTIAL_TYR_LEXEMES
    clean_tokens: dict[str, int] = {}
    for tok, n in att.items():
        if tok in exclude:
            continue
        if not is_pure_syllabic(tok):
            continue
        # require >= 2 syllables (matches la_core_extraction.py "usable CV pattern" rule)
        syls = syllables_of(tok)
        if len(syls) < 2:
            continue
        # Additional STRICT-Tyrsenian-suffix filter: drop tokens ending in
        # SI / TI / NA with >=2 syllables (those are PARTIAL/HEAVY-Tyr in la_core_extraction.py).
        # We keep tokens with these endings ONLY if length is >= 3 syllables AND last sign is
        # NOT one of the suffixes -- to make the CLEAN-CORE control purer.
        # Actually la_core_extraction.py says: any >=2 syllable token ending in -SI/-TI/-NA is HEAVY.
        # So drop them from CLEAN.
        if syls[-1] in STRICT_TYR_SUFFIXES:
            continue
        # Drop SA-SA-RA family substring (la_core_extraction.py rule 4)
        if "SA-SA-RA" in tok:
            continue
        # Drop tokens that contain a HEAVY cognate
        if any(c in tok for c in ("MA-RU", "MU-RU", "SI-KA", "A-TA-RE", "TU-RU-SA")):
            continue
        clean_tokens[tok] = n
    return pg_tokens, hattic_tokens, clean_tokens


# ---------------------------------------------------------------------------
# Per-stratum distributional features
# ---------------------------------------------------------------------------
def stratum_unigram_counts(stratum: dict[str, int]) -> Counter:
    """Sum of sign occurrences across the stratum, attestation-weighted."""
    c: Counter = Counter()
    for tok, n in stratum.items():
        # If a token has 0 attestations, still count it ONCE so we don't
        # erase R158-listed-but-unattested type tokens.
        weight = max(n, 1)
        for s in syllables_of(tok):
            c[s] += weight
    return c


def stratum_initial_counts(stratum: dict[str, int]) -> Counter:
    c: Counter = Counter()
    for tok, n in stratum.items():
        weight = max(n, 1)
        syls = syllables_of(tok)
        if syls:
            c[syls[0]] += weight
    return c


def stratum_final_counts(stratum: dict[str, int]) -> Counter:
    c: Counter = Counter()
    for tok, n in stratum.items():
        weight = max(n, 1)
        syls = syllables_of(tok)
        if syls:
            c[syls[-1]] += weight
    return c


def stratum_bigram_counts(stratum: dict[str, int]) -> Counter:
    c: Counter = Counter()
    for tok, n in stratum.items():
        weight = max(n, 1)
        syls = syllables_of(tok)
        for a, b in zip(syls, syls[1:]):
            c[(a, b)] += weight
    return c


def stratum_length_counts(stratum: dict[str, int]) -> Counter:
    """Token-length distribution (in number of syllables)."""
    c: Counter = Counter()
    for tok, n in stratum.items():
        weight = max(n, 1)
        c[len(syllables_of(tok))] += weight
    return c


# ---------------------------------------------------------------------------
# Statistical helpers
# ---------------------------------------------------------------------------
def normalise(counts: Counter, keys: list[str] | None = None) -> dict[str, float]:
    if keys is None:
        keys = list(counts.keys())
    total = sum(counts.get(k, 0) for k in keys)
    if total == 0:
        return {k: 0.0 for k in keys}
    return {k: counts.get(k, 0) / total for k in keys}


def jensen_shannon(p: dict, q: dict) -> float:
    """JS divergence in bits, base 2.  p,q over same key set."""
    keys = set(p) | set(q)
    m = {k: 0.5 * (p.get(k, 0.0) + q.get(k, 0.0)) for k in keys}

    def kl(a, b):
        s = 0.0
        for k in keys:
            ak = a.get(k, 0.0)
            bk = b.get(k, 0.0)
            if ak > 0 and bk > 0:
                s += ak * math.log2(ak / bk)
        return s

    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def chi_square(obs1: Counter, obs2: Counter, keys: list = None) -> tuple[float, int, str]:
    """
    Pearson chi-square on the 2-row contingency table.
    Returns (chi2_stat, df, asymptotic-applicability flag).
    """
    if keys is None:
        keys = sorted(set(obs1) | set(obs2))

    n1 = sum(obs1.get(k, 0) for k in keys)
    n2 = sum(obs2.get(k, 0) for k in keys)
    if n1 == 0 or n2 == 0:
        return (0.0, 0, "ZERO-SAMPLE")

    chi2 = 0.0
    df_used = 0
    low_cell = 0
    for k in keys:
        o1 = obs1.get(k, 0)
        o2 = obs2.get(k, 0)
        n_k = o1 + o2
        if n_k == 0:
            continue
        e1 = n_k * n1 / (n1 + n2)
        e2 = n_k * n2 / (n1 + n2)
        if e1 < 5 or e2 < 5:
            low_cell += 1
        if e1 > 0:
            chi2 += (o1 - e1) ** 2 / e1
        if e2 > 0:
            chi2 += (o2 - e2) ** 2 / e2
        df_used += 1
    df = max(0, df_used - 1)

    flag = "OK"
    if low_cell > df_used / 5:
        flag = f"ASYMPTOTIC-VIOLATED ({low_cell}/{df_used} cells with E<5)"
    return chi2, df, flag


def chi2_p_approx(chi2: float, df: int) -> float:
    """
    Approximate p-value for chi-square via the lower regularised gamma function.
    Stdlib only.
    """
    if df <= 0 or chi2 <= 0:
        return 1.0
    # Wilson-Hilferty approximation: ((chi2/df)^(1/3) - (1 - 2/(9*df))) / sqrt(2/(9*df)) ~ N(0,1)
    a = 2.0 / (9 * df)
    z = ((chi2 / df) ** (1.0 / 3.0) - (1.0 - a)) / math.sqrt(a)
    return 0.5 * math.erfc(z / math.sqrt(2))


def mutual_information(strata_counts: dict[str, Counter]) -> tuple[float, dict[str, float]]:
    """
    Compute I(SIGN ; STRATUM) in bits.
    Returns (MI, per-sign-contribution).
    Each strata_counts[stratum] is a Counter over signs (attestation-weighted).
    """
    # Joint distribution P(sign, stratum)
    total = 0
    for c in strata_counts.values():
        total += sum(c.values())
    if total == 0:
        return 0.0, {}

    # P(stratum)
    p_strat = {s: sum(c.values()) / total for s, c in strata_counts.items()}
    # P(sign)
    all_signs: set = set()
    for c in strata_counts.values():
        all_signs.update(c.keys())
    p_sign = {sign: 0.0 for sign in all_signs}
    for c in strata_counts.values():
        for sign, n in c.items():
            p_sign[sign] += n / total

    mi = 0.0
    contrib: dict[str, float] = defaultdict(float)
    for s, c in strata_counts.items():
        ps = p_strat[s]
        if ps == 0:
            continue
        for sign, n in c.items():
            p_joint = n / total
            psign = p_sign[sign]
            if p_joint > 0 and psign > 0 and ps > 0:
                term = p_joint * math.log2(p_joint / (psign * ps))
                mi += term
                contrib[sign] += term
    return mi, dict(contrib)


def signature_signs(
    stratum_counts: Counter,
    reference_counts: Counter,
    min_total: int = 2,
    pseudo: float = 0.5,
) -> list[tuple[str, float, int, int]]:
    """
    Return signs sorted by log-lift in stratum vs reference, descending.
    Each entry: (sign, log2_lift, stratum_count, ref_count).
    Pseudo-count smoothing to avoid log(0).
    """
    n_strat = sum(stratum_counts.values())
    n_ref = sum(reference_counts.values())
    if n_strat == 0 or n_ref == 0:
        return []
    all_signs = set(stratum_counts) | set(reference_counts)
    rows = []
    for s in all_signs:
        c_s = stratum_counts.get(s, 0)
        c_r = reference_counts.get(s, 0)
        if c_s + c_r < min_total:
            continue
        p_s = (c_s + pseudo) / (n_strat + pseudo * len(all_signs))
        p_r = (c_r + pseudo) / (n_ref + pseudo * len(all_signs))
        lift = math.log2(p_s / p_r)
        rows.append((s, lift, c_s, c_r))
    rows.sort(key=lambda x: -x[1])
    return rows


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------
def main():
    out_lines: list[str] = []

    def p(s: str = ""):
        out_lines.append(s)

    p("=" * 78)
    p("R166 -- PG vs HATTIC SIGN-LEVEL CO-OCCURRENCE ANALYSIS")
    p("Are R158 PG-attributed tokens and Hattic-attributed tokens distinguishable")
    p("from each other and from CLEAN-CORE at the sign level?")
    p("=" * 78)
    p()

    data = load_corpus()
    att = build_token_attestations(data)
    p(f"LA corpus tokens (transliterated, normalised): {len(att)} unique forms, {sum(att.values())} occurrences")
    p()

    pg_toks, hat_toks, clean_toks = build_strata(att)

    p("STRATUM SIZES")
    p("-" * 78)
    p(f"  PG stratum     : {len(pg_toks)} distinct tokens, sum attestations = {sum(pg_toks.values())}")
    p(f"  Hattic stratum : {len(hat_toks)} distinct tokens, sum attestations = {sum(hat_toks.values())}")
    p(f"  CLEAN-CORE     : {len(clean_toks)} distinct tokens, sum attestations = {sum(clean_toks.values())}")
    p()

    p("STRATUM MEMBERSHIPS")
    p("-" * 78)
    p("PG tokens (token -> attestations):")
    for fam, toks in R158_PG_FAMILIES.items():
        p(f"  [{fam}]")
        for t in toks:
            p(f"     {t:32s}  att={pg_toks.get(t, 0)}")
    p()
    p("Hattic tokens (token -> attestations):")
    for fam, toks in R158_HATTIC_FAMILIES.items():
        p(f"  [{fam}]")
        for t in toks:
            p(f"     {t:32s}  att={hat_toks.get(t, 0)}")
    p()
    # show top-15 CLEAN-CORE tokens by attestation, for context only
    top_clean = sorted(clean_toks.items(), key=lambda kv: -kv[1])[:15]
    p("Top 15 CLEAN-CORE tokens (token -> attestations):")
    for t, n in top_clean:
        p(f"     {t:32s}  att={n}")
    p()

    # =====================================================================
    # A. Unigram sign distributions
    # =====================================================================
    pg_uni = stratum_unigram_counts(pg_toks)
    hat_uni = stratum_unigram_counts(hat_toks)
    clean_uni = stratum_unigram_counts(clean_toks)

    p("=" * 78)
    p("A. UNIGRAM SIGN-FREQUENCY DISTRIBUTIONS")
    p("=" * 78)
    p()
    # Build table of top signs union
    all_signs = sorted(set(pg_uni) | set(hat_uni) | set(clean_uni))
    n_pg = sum(pg_uni.values())
    n_hat = sum(hat_uni.values())
    n_cl = sum(clean_uni.values())
    p(f"  total sign-tokens: PG={n_pg}  Hattic={n_hat}  CLEAN={n_cl}")
    p()
    p("  sign  |  PG(n)  PG(%)  | Hattic(n) Hattic(%) | CLEAN(n)  CLEAN(%)")
    p("  ----- | ------- ------ | --------- --------- | --------- --------")
    for s in all_signs:
        ppg = pg_uni.get(s, 0)
        ph = hat_uni.get(s, 0)
        pc = clean_uni.get(s, 0)
        # only show if at least one stratum >= 2 to keep readable
        if max(ppg, ph, pc) < 2:
            continue
        p(f"  {s:5s} | {ppg:5d}   {100*ppg/n_pg if n_pg else 0:5.2f}% | {ph:7d}   {100*ph/n_hat if n_hat else 0:5.2f}% | {pc:7d}   {100*pc/n_cl if n_cl else 0:5.2f}%")
    p()

    # =====================================================================
    # B. Initial-sign distributions
    # =====================================================================
    pg_init = stratum_initial_counts(pg_toks)
    hat_init = stratum_initial_counts(hat_toks)
    clean_init = stratum_initial_counts(clean_toks)

    p("=" * 78)
    p("B. INITIAL-SIGN DISTRIBUTIONS")
    p("=" * 78)
    p()
    p("  sign  | PG  | Hattic | CLEAN")
    p("  ----- | --- | ------ | -----")
    all_init = sorted(set(pg_init) | set(hat_init) | set(clean_init))
    for s in all_init:
        a = pg_init.get(s, 0)
        b = hat_init.get(s, 0)
        c = clean_init.get(s, 0)
        if a + b + c < 2:
            continue
        p(f"  {s:5s} | {a:3d} | {b:6d} | {c:5d}")
    p()

    # =====================================================================
    # C. Final-sign distributions
    # =====================================================================
    pg_fin = stratum_final_counts(pg_toks)
    hat_fin = stratum_final_counts(hat_toks)
    clean_fin = stratum_final_counts(clean_toks)

    p("=" * 78)
    p("C. FINAL-SIGN DISTRIBUTIONS")
    p("=" * 78)
    p()
    p("  sign  | PG  | Hattic | CLEAN")
    p("  ----- | --- | ------ | -----")
    all_fin = sorted(set(pg_fin) | set(hat_fin) | set(clean_fin))
    for s in all_fin:
        a = pg_fin.get(s, 0)
        b = hat_fin.get(s, 0)
        c = clean_fin.get(s, 0)
        if a + b + c < 2:
            continue
        p(f"  {s:5s} | {a:3d} | {b:6d} | {c:5d}")
    p()

    # =====================================================================
    # D. Pairwise chi-square on unigrams
    # =====================================================================
    p("=" * 78)
    p("D. PAIRWISE CHI-SQUARE TESTS (UNIGRAM DISTRIBUTION)")
    p("=" * 78)
    p()
    def report_chi2(name_a, ca, name_b, cb):
        keys = sorted(set(ca) | set(cb))
        chi2, df, flag = chi_square(ca, cb, keys)
        p_val = chi2_p_approx(chi2, df)
        p(f"  {name_a:10s} vs {name_b:10s}  chi2 = {chi2:8.2f}   df = {df:3d}   p ~ {p_val:.4f}   [{flag}]")
    report_chi2("PG",     pg_uni,    "Hattic",  hat_uni)
    report_chi2("PG",     pg_uni,    "CLEAN",   clean_uni)
    report_chi2("Hattic", hat_uni,   "CLEAN",   clean_uni)
    p()
    p("  Initial-sign distributions:")
    report_chi2("PG",     pg_init,   "Hattic",  hat_init)
    report_chi2("PG",     pg_init,   "CLEAN",   clean_init)
    report_chi2("Hattic", hat_init,  "CLEAN",   clean_init)
    p()
    p("  Final-sign distributions:")
    report_chi2("PG",     pg_fin,    "Hattic",  hat_fin)
    report_chi2("PG",     pg_fin,    "CLEAN",   clean_fin)
    report_chi2("Hattic", hat_fin,   "CLEAN",   clean_fin)
    p()
    p("  Caveat: with N this small and many sparse cells, the Wilson-Hilferty p-value")
    p("  is approximate.  Treat flagged tests (ASYMPTOTIC-VIOLATED) as exploratory.")
    p()

    # =====================================================================
    # E. JS divergence matrix
    # =====================================================================
    p("=" * 78)
    p("E. JENSEN-SHANNON DIVERGENCE (BITS)")
    p("=" * 78)
    p()
    pairs = [
        ("PG",     "Hattic", pg_uni,   hat_uni,   pg_init,   hat_init,   pg_fin,   hat_fin),
        ("PG",     "CLEAN",  pg_uni,   clean_uni, pg_init,   clean_init, pg_fin,   clean_fin),
        ("Hattic", "CLEAN",  hat_uni,  clean_uni, hat_init,  clean_init, hat_fin,  clean_fin),
    ]
    p("  pair                     JS(unigram)  JS(initial)  JS(final)")
    p("  ----------------------   -----------  -----------  ---------")
    js_uni: dict[tuple[str, str], float] = {}
    for a, b, uA, uB, iA, iB, fA, fB in pairs:
        all_sigs_u = set(uA) | set(uB)
        all_sigs_i = set(iA) | set(iB)
        all_sigs_f = set(fA) | set(fB)
        pA_u = normalise(uA, list(all_sigs_u))
        pB_u = normalise(uB, list(all_sigs_u))
        pA_i = normalise(iA, list(all_sigs_i))
        pB_i = normalise(iB, list(all_sigs_i))
        pA_f = normalise(fA, list(all_sigs_f))
        pB_f = normalise(fB, list(all_sigs_f))
        j_u = jensen_shannon(pA_u, pB_u)
        j_i = jensen_shannon(pA_i, pB_i)
        j_f = jensen_shannon(pA_f, pB_f)
        js_uni[(a, b)] = j_u
        p(f"  {a:7s} <-> {b:7s}        {j_u:6.4f}       {j_i:6.4f}       {j_f:6.4f}")
    p()
    p("  Interpretation:")
    p("    JS = 0   identical distributions")
    p("    JS = 1   maximally divergent (over binary distributions)")
    p()

    # =====================================================================
    # F. Bigram analysis
    # =====================================================================
    pg_bi = stratum_bigram_counts(pg_toks)
    hat_bi = stratum_bigram_counts(hat_toks)
    clean_bi = stratum_bigram_counts(clean_toks)

    p("=" * 78)
    p("F. BIGRAM CO-OCCURRENCE")
    p("=" * 78)
    p()
    p("  Top 15 bigrams in each stratum (attestation-weighted):")
    def topbi(name, c, n):
        p(f"  -- {name} (total {sum(c.values())} bigram-tokens) --")
        for bg, cnt in c.most_common(n):
            p(f"     {bg[0]:5s}-{bg[1]:5s}   n={cnt}")
        p()
    topbi("PG", pg_bi, 15)
    topbi("Hattic", hat_bi, 15)
    topbi("CLEAN", clean_bi, 15)

    # JS of bigrams (treating each pair as a key)
    all_bi = set(pg_bi) | set(hat_bi) | set(clean_bi)
    pgB = normalise(pg_bi, list(all_bi))
    hatB = normalise(hat_bi, list(all_bi))
    clB = normalise(clean_bi, list(all_bi))
    j_pgh = jensen_shannon(pgB, hatB)
    j_pgc = jensen_shannon(pgB, clB)
    j_hac = jensen_shannon(hatB, clB)
    p("  Bigram JS divergence:")
    p(f"     PG     <-> Hattic   = {j_pgh:6.4f}")
    p(f"     PG     <-> CLEAN    = {j_pgc:6.4f}")
    p(f"     Hattic <-> CLEAN    = {j_hac:6.4f}")
    p()

    # =====================================================================
    # G. Signature signs per stratum (log-lift vs CLEAN)
    # =====================================================================
    p("=" * 78)
    p("G. SIGNATURE SIGNS (log2 lift vs CLEAN-CORE, pseudo-count 0.5)")
    p("=" * 78)
    p()
    sig_pg = signature_signs(pg_uni, clean_uni, min_total=2)
    sig_hat = signature_signs(hat_uni, clean_uni, min_total=2)
    p("  PG signature signs (top 12 over-represented vs CLEAN):")
    for s, lift, c_s, c_r in sig_pg[:12]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   PG={c_s:3d}   CLEAN={c_r:4d}")
    p()
    p("  PG depleted signs (bottom 6 vs CLEAN):")
    for s, lift, c_s, c_r in sig_pg[-6:]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   PG={c_s:3d}   CLEAN={c_r:4d}")
    p()
    p("  Hattic signature signs (top 12 over-represented vs CLEAN):")
    for s, lift, c_s, c_r in sig_hat[:12]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   Hattic={c_s:3d}   CLEAN={c_r:4d}")
    p()
    p("  Hattic depleted signs (bottom 6 vs CLEAN):")
    for s, lift, c_s, c_r in sig_hat[-6:]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   Hattic={c_s:3d}   CLEAN={c_r:4d}")
    p()

    # PG vs Hattic head-to-head signature signs
    sig_pg_v_h = signature_signs(pg_uni, hat_uni, min_total=2)
    p("  PG vs HATTIC head-to-head (top 8 PG-favouring signs):")
    for s, lift, c_s, c_r in sig_pg_v_h[:8]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   PG={c_s:3d}   Hattic={c_r:3d}")
    p()
    p("  PG vs HATTIC head-to-head (top 8 Hattic-favouring signs):")
    for s, lift, c_s, c_r in sig_pg_v_h[-8:]:
        p(f"     {s:5s}  lift = {lift:+6.2f}   PG={c_s:3d}   Hattic={c_r:3d}")
    p()

    # =====================================================================
    # H. Mutual information I(SIGN ; STRATUM)
    # =====================================================================
    p("=" * 78)
    p("H. MUTUAL INFORMATION I(SIGN ; STRATUM)")
    p("=" * 78)
    p()
    # 3-way MI: PG, Hattic, CLEAN
    mi_all, contrib_all = mutual_information({
        "PG": pg_uni, "Hattic": hat_uni, "CLEAN": clean_uni,
    })
    p(f"  3-way MI (PG, Hattic, CLEAN)  = {mi_all:.4f} bits")
    # Normalise: report as fraction of H(STRATUM)
    totals = {"PG": sum(pg_uni.values()), "Hattic": sum(hat_uni.values()), "CLEAN": sum(clean_uni.values())}
    T = sum(totals.values())
    h_strat = 0.0
    for v in totals.values():
        if v > 0:
            p_v = v / T
            h_strat -= p_v * math.log2(p_v)
    p(f"  H(STRATUM)                    = {h_strat:.4f} bits")
    if h_strat > 0:
        p(f"  MI / H(STRATUM)               = {mi_all/h_strat:.4f}  (fraction of stratum entropy explained by sign)")
    p()
    p("  Top 10 signs by MI contribution (sign distinguishes strata most):")
    top_mi = sorted(contrib_all.items(), key=lambda kv: -kv[1])[:10]
    for s, v in top_mi:
        p(f"     {s:5s}  MI contrib = {v:.4f} bits")
    p()
    # 2-way MI (PG vs Hattic only)
    mi_ph, contrib_ph = mutual_information({"PG": pg_uni, "Hattic": hat_uni})
    p(f"  2-way MI (PG vs Hattic only)  = {mi_ph:.4f} bits")
    p("  Top 8 signs distinguishing PG from Hattic:")
    top_mi_ph = sorted(contrib_ph.items(), key=lambda kv: -kv[1])[:8]
    for s, v in top_mi_ph:
        p(f"     {s:5s}  MI contrib = {v:.4f} bits")
    p()

    # =====================================================================
    # I. Token length distributions
    # =====================================================================
    pg_len = stratum_length_counts(pg_toks)
    hat_len = stratum_length_counts(hat_toks)
    clean_len = stratum_length_counts(clean_toks)
    p("=" * 78)
    p("I. TOKEN LENGTH (syllables)")
    p("=" * 78)
    p()
    p("  syllables |  PG  | Hattic | CLEAN")
    p("  --------- | ---- | ------ | -----")
    all_lens = sorted(set(pg_len) | set(hat_len) | set(clean_len))
    for L in all_lens:
        p(f"  {L:9d} | {pg_len.get(L,0):4d} | {hat_len.get(L,0):6d} | {clean_len.get(L,0):5d}")
    # weighted means
    def wmean(c: Counter):
        n = sum(c.values())
        if n == 0:
            return 0.0
        return sum(k * v for k, v in c.items()) / n
    p()
    p(f"  Mean length (syl, attestation-weighted): PG = {wmean(pg_len):.2f}   Hattic = {wmean(hat_len):.2f}   CLEAN = {wmean(clean_len):.2f}")
    p()

    # =====================================================================
    # J. Verdict
    # =====================================================================
    p("=" * 78)
    p("J. VERDICT  --  ARE PG AND HATTIC DISTINGUISHABLE AT SIGN LEVEL?")
    p("=" * 78)
    p()
    j_pg_hat = js_uni[("PG", "Hattic")]
    j_pg_cl  = js_uni[("PG", "CLEAN")]
    j_hat_cl = js_uni[("Hattic", "CLEAN")]
    p(f"  JS(PG, Hattic) = {j_pg_hat:.4f}")
    p(f"  JS(PG, CLEAN)  = {j_pg_cl:.4f}")
    p(f"  JS(Hattic, CLEAN) = {j_hat_cl:.4f}")
    p()
    # Decision logic.
    # If PG and Hattic are DISTINCT languages:
    #   - both should look 'different' from CLEAN-CORE (substrate signal)
    #   - AND PG/Hattic should look different from EACH OTHER
    #     ratio = JS(PG, Hattic) / mean(JS(PG, CLEAN), JS(Hattic, CLEAN)) >> small
    # If they are PRE-MIXED:
    #   - they both differ from CLEAN
    #   - but PG and Hattic look similar to each other  ratio << 1
    mean_cl = 0.5 * (j_pg_cl + j_hat_cl)
    ratio = j_pg_hat / mean_cl if mean_cl > 0 else float("inf")
    p(f"  JS(PG, Hattic) / mean(JS(PG, CLEAN), JS(Hattic, CLEAN)) = {ratio:.3f}")
    p()
    if ratio >= 0.75:
        verdict = "DISTINGUISHABLE: PG and Hattic look about as different from each other as either looks from CLEAN-CORE."
        regime = "consistent with TWO DISTINCT substrate languages"
    elif ratio >= 0.35:
        verdict = "PARTIALLY DISTINGUISHABLE: PG and Hattic differ from each other less strongly than each does from CLEAN."
        regime = "consistent with PARTIAL OVERLAP -- some shared substrate features but two distinguishable sources"
    else:
        verdict = "NOT WELL DISTINGUISHED at sign level: PG and Hattic look similar to each other relative to how each differs from CLEAN."
        regime = "consistent with PRE-MIXED or SINGLE shared substrate (or signal too weak to resolve)"
    p(f"  Sign-level verdict: {verdict}")
    p(f"  Substrate-model regime: {regime}")
    p()
    p("  Bigram corroboration:")
    p(f"     JS_bigram(PG, Hattic) = {j_pgh:.4f}")
    p(f"     JS_bigram(PG, CLEAN)  = {j_pgc:.4f}")
    p(f"     JS_bigram(Hattic, CLEAN) = {j_hac:.4f}")
    p()

    # Honest caveats
    p("  HONEST CAVEATS:")
    p(f"   1. PG stratum has {len(pg_toks)} type tokens with sum attestations {sum(pg_toks.values())}.")
    p(f"      Hattic stratum has {len(hat_toks)} type tokens with sum attestations {sum(hat_toks.values())}.")
    p("      Bigrams are sparse; chi-square asymptotics may fail.")
    p("   2. The PG stratum is dominated by DI-KI-TE/A-TA-NA forms (DI, KI, TE, A, TA, NA).")
    p("      The Hattic stratum is dominated by SA-SA-RA + KA-NA + U-NA-* forms.")
    p("      The signature-sign over/under-representation reflects family-level vocabulary,")
    p("      not a phonotactic SIGNATURE of the source language per se.")
    p("   3. Three of the PG attestations (JA-DI-KI-TU, A-DI-KI-TE, A-DI-KI-TE-TE) and many")
    p("      of the Hattic attestations carry the JA-/A- prefix which is itself an")
    p("      Aegean-areal article/vocative marker; it is not diagnostic of EITHER PG or")
    p("      Hattic source individually.")
    p("   4. CLEAN-CORE here is the surface LA corpus minus all substrate/Tyrsenian/cultic")
    p("      tokens; it is itself a *substrate-language* (LA-CORE) sample, not a neutral")
    p("      reference.  Differences between PG/Hattic and CLEAN partly reflect substrate-vs-")
    p("      core differences, not absolute distance.")
    p()
    p("=" * 78)
    p("END OF R166")
    p("=" * 78)

    OUT.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
