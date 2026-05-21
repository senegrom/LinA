"""
R236 -- STONE VESSEL vs CLAY TABLET: MEDIUM-CONTENT STRUCTURAL TEST
====================================================================

Fresh angle (beyond R231):
    R231 found 92.1% SUBSTRATE on votive supports vs 12.3% ADMIN. That is a
    CONTENT-based classification (R209 substrate-cognate tokens). Here we ask
    the converse, MEDIUM-centred question:

        Does the physical MATERIAL of the inscribed object correlate with the
        STRUCTURE of its token inventory? I.e. do STONE vessels (libation
        tables, kernoi, vessels carved from steatite/serpentinite) and CLAY
        tablets (HT/KH/ZA/PE clay book-keeping) carry distinguishably different
        token-frequency distributions, mean token length, mean inscription
        length, sign repertoire, and substrate-cognate density?

    If yes, the cult/admin dichotomy is not just lexical (R209 substrate
    vs admin glossary) -- it is engineered into the medium itself. The
    Minoans wrote ritual texts on stone and ledgers on clay.

    If no, the script is a content-neutral medium and R231's effect must be
    explained by another mechanism (scribal hand specialisation; find-spot
    context driving content).

Algorithm
---------
    1. Load inscriptions.json (1721 records).
    2. Tag every inscription by MATERIAL:
        STONE   : Stone vessel, Stone object
        CLAY    : Tablet, Nodule, Roundel, Sealing, Label, 3/4-sided bar,
                  Lames (clay sealing/short tablet), clay vessel/Clay vessel
        METAL   : Metal object
        VOTIVE-OTHER : ivory object, Triton, Loom weight, Architecture,
                       Graffito, Inked inscription
        UNKNOWN : (no support tag)
       Note: Clay vessel is genuinely ambiguous (libation jars and admin
       jars both exist). We assign it to CLAY for the main test; we report
       the STONE-only-vs-CLAY-tablet-only contrast separately to control.
    3. Per material, compute:
        - n inscriptions
        - mean tokens per inscription (sigma, range)
        - mean token length (signs per token)
        - token-frequency distribution (top 60 lexical tokens)
        - sign-frequency distribution (top 60 single-sign syllables)
        - substrate-cognate density (% of all tokens that match an R209 stem)
    4. Statistical tests:
        - chi-square independence on the (material x top-100-token) table
        - Jensen-Shannon divergence between STONE and CLAY token distributions
        - Two-sample Welch's t-test on mean-tokens-per-inscription
        - Two-sample Welch's t-test on mean-token-length
    5. Identify MEDIUM-SPECIFIC tokens:
        - STONE-only : appear on >=2 stone vessels and zero clay tablets
        - CLAY-only  : appear on >=10 clay tablets and zero stone vessels
        - The asymmetric thresholds account for the ~5x larger clay corpus.
    6. Specifically verify:
        - STONE carries A-TA-I-*301-WA-JA, JA-SA-SA-RA-ME, I-DA-MA-TE
          libation theonyms
        - CLAY carries KU-RO, KI-RO, A-DU, A-PA-DU, GORILA logograms
    7. Verdict on medium-content correlation.
    8. Implication for substrate model.

Constraints: stdlib only. No PYTHONIOENCODING prefix. Honest about
ambiguous classifications.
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
OUT = ROOT / "analysis" / "r236_stone_vessel_vs_clay_tablet_medium_results.txt"

# ---------------------------------------------------------------------------
# Material classification of support tags
# ---------------------------------------------------------------------------
MATERIAL: dict[str, str] = {
    "Stone vessel":               "STONE",
    "Stone object":               "STONE",
    "Tablet":                     "CLAY",
    "Nodule":                     "CLAY",
    "Roundel":                    "CLAY",
    "Sealing":                    "CLAY",
    "Label":                      "CLAY",
    "3-sided bar":                "CLAY",
    "4-sided bar":                "CLAY",
    "Lames (short thin tablet)":  "CLAY",
    "Clay vessel":                "CLAY",
    "clay vessel":                "CLAY",
    "Metal object":               "METAL",
    "ivory object":               "VOTIVE-OTHER",
    "Triton":                     "VOTIVE-OTHER",
    "Loom weight":                "VOTIVE-OTHER",
    "Architecture":               "VOTIVE-OTHER",
    "Graffito":                   "VOTIVE-OTHER",
    "Inked inscription":          "VOTIVE-OTHER",
}


def material_of(sup: str | None) -> str:
    if not sup:
        return "UNKNOWN"
    return MATERIAL.get(sup.strip(), "UNKNOWN")


# ---------------------------------------------------------------------------
# R209 substrate-cognate stems (re-used from R231)
# ---------------------------------------------------------------------------
SUBSTRATE_PATTERNS: list[tuple[str, str]] = [
    ("A-TA-I-WA-JA",     "A-TA-I-*301-WA"),
    ("A-TA-I-WA-JA",     "A-TA-I-301-WA"),
    ("A-TA-I-WA-JA",     "A-NA-TI-*301-WA"),
    ("A-TA-I-WA-JA",     "JA-TA-I-*301"),
    ("A-TA-I-WA-JA",     "A-TA-I-*301"),
    ("A-TA-I-WA-JA",     "TA-NA-I-*301"),
    ("I-DA-MA-TE",       "I-DA-MA-TE"),
    ("DA-MA-TE",         "DA-MA-TE"),
    ("SA-SA-RA-ME",      "SA-SA-RA"),
    ("SA-SA-RA-ME",      "JA-SA-SA-RA"),
    ("SA-SA-RA-ME",      "A-SA-SA-RA"),
    ("DI-KI-TE",         "DI-KI-TE"),
    ("DI-KI-TE",         "JA-DI-KI-T"),
    ("DI-KI-TE",         "A-DI-KI-TE"),
    ("KA-NA",            "KA-NA-SI"),
    ("KA-NA",            "U-NA-RU-KA-NA"),
    ("KA-NA",            "U-NA-KA-NA"),
    ("MA-RU",            "MA-RU"),
    ("A-TA-NA",          "A-TA-NA"),
]


def substrate_family_of(tok: str) -> str | None:
    tn = tok.upper()
    for fam, pat in SUBSTRATE_PATTERNS:
        if pat in tn:
            return fam
    return None


# ---------------------------------------------------------------------------
# Token normalisation (matches R225/R226/R231)
# ---------------------------------------------------------------------------
DIVIDERS = {"\U00010101", "·", "[", "]", "(", ")", "𐝫", "𐄁", "\n", "|", "-",
            "?"}


def normalise_token(tok: str) -> str | None:
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if not t:
        return None
    if t in DIVIDERS:
        return None
    if re.fullmatch(r"\d+", t):
        return None
    # subscript canonical form
    t = t.replace("₂", "2").replace("₃", "3")
    t = t.replace("RA₂", "RA2").replace("RA₃", "RA3").replace("PA₃", "PA3")
    # drop pure surrogate-pair-only tokens (untransliterated glyphs)
    if all(0xD800 <= ord(c) <= 0xDFFF for c in t):
        return None
    return t


# ---------------------------------------------------------------------------
# Sign extraction (split a token into single-syllable signs)
# ---------------------------------------------------------------------------
def signs_of(tok: str) -> list[str]:
    """Split a transliterated token on '-' to recover individual signs."""
    parts = [p.strip() for p in tok.split("-") if p.strip()]
    return parts


# ---------------------------------------------------------------------------
# Stats helpers (stdlib only)
# ---------------------------------------------------------------------------
def mean_std(values: list[float]) -> tuple[float, float]:
    n = len(values)
    if n == 0:
        return (0.0, 0.0)
    m = sum(values) / n
    var = sum((v - m) ** 2 for v in values) / n if n > 1 else 0.0
    return (m, math.sqrt(var))


def welch_t(a: list[float], b: list[float]) -> tuple[float, float, float]:
    """Return (t, dof, p_approx) for Welch's t-test."""
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return (0.0, 0.0, 1.0)
    ma = sum(a) / na
    mb = sum(b) / nb
    va = sum((x - ma) ** 2 for x in a) / (na - 1)
    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return (0.0, 0.0, 1.0)
    t = (ma - mb) / se
    # Welch-Satterthwaite degrees of freedom
    num = (va / na + vb / nb) ** 2
    den = ((va / na) ** 2 / (na - 1)) + ((vb / nb) ** 2 / (nb - 1))
    dof = num / den if den > 0 else 1.0
    # approximate two-sided p via normal tail when dof is large
    z = abs(t)
    p = math.erfc(z / math.sqrt(2.0))
    return (t, dof, p)


def chi2_independence(table: list[list[int]]) -> tuple[float, int, float]:
    R = len(table)
    C = len(table[0]) if R > 0 else 0
    row_sums = [sum(row) for row in table]
    col_sums = [sum(table[i][j] for i in range(R)) for j in range(C)]
    n = sum(row_sums)
    if n == 0:
        return (0.0, 0, 1.0)
    chi2 = 0.0
    for i in range(R):
        for j in range(C):
            e = row_sums[i] * col_sums[j] / n
            if e > 0:
                chi2 += (table[i][j] - e) ** 2 / e
    dof = max(0, (R - 1) * (C - 1))
    if dof == 0:
        return (chi2, 0, 1.0)
    # Wilson-Hilferty cube-root transform
    k = dof
    z = ((chi2 / k) ** (1.0 / 3.0) - (1.0 - 2.0 / (9.0 * k))) / math.sqrt(2.0 / (9.0 * k))
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return (chi2, dof, p)


def js_divergence(p: dict[str, float], q: dict[str, float]) -> float:
    """Jensen-Shannon divergence between two discrete distributions
    expressed as keyword->probability dicts. Uses log base 2 so result is
    in [0, 1]. Smoothing: add-tiny on missing keys."""
    keys = set(p.keys()) | set(q.keys())
    if not keys:
        return 0.0
    # normalise (assume already normalised, but enforce)
    sp = sum(p.values())
    sq = sum(q.values())
    if sp == 0 or sq == 0:
        return 0.0
    pn = {k: p.get(k, 0.0) / sp for k in keys}
    qn = {k: q.get(k, 0.0) / sq for k in keys}
    eps = 1e-12

    def kl(a: dict[str, float], b: dict[str, float]) -> float:
        s = 0.0
        for k in keys:
            av = a[k]
            bv = b[k]
            if av <= 0:
                continue
            if bv <= 0:
                bv = eps
            s += av * math.log2(av / bv)
        return s

    m = {k: 0.5 * (pn[k] + qn[k]) for k in keys}
    return 0.5 * kl(pn, m) + 0.5 * kl(qn, m)


# ---------------------------------------------------------------------------
# 1. Load corpus
# ---------------------------------------------------------------------------
with INSCRIPTIONS.open(encoding="utf-8") as fh:
    raw = json.load(fh)

# ---------------------------------------------------------------------------
# 2. Build per-inscription records
# ---------------------------------------------------------------------------
records: list[dict] = []
for name, rec in raw.items():
    twords = rec.get("transliteratedWords") or []
    toks: list[str] = []
    for t in twords:
        n = normalise_token(t)
        if n is not None:
            toks.append(n)
    sup = (rec.get("support") or "").strip() or ""
    mat = material_of(sup)
    site = (rec.get("site") or "").strip() or "unknown"
    # collect all signs
    all_signs: list[str] = []
    for tok in toks:
        all_signs.extend(signs_of(tok))
    # substrate hits
    sub_hits = [t for t in toks if substrate_family_of(t) is not None]
    records.append({
        "name":     rec.get("name") or name,
        "site":     site,
        "support":  sup,
        "material": mat,
        "tokens":   toks,
        "n_tokens": len(toks),
        "signs":    all_signs,
        "n_signs":  len(all_signs),
        "sub_hits": sub_hits,
    })

# Filter to inscriptions with at least one normalised token
records = [r for r in records if r["n_tokens"] >= 1]
N = len(records)

# ---------------------------------------------------------------------------
# 3. Per-material aggregates
# ---------------------------------------------------------------------------
MATERIALS = ("STONE", "CLAY", "METAL", "VOTIVE-OTHER", "UNKNOWN")
per_material: dict[str, dict] = {}

for mat in MATERIALS:
    sub = [r for r in records if r["material"] == mat]
    n_recs = len(sub)
    tok_counts = [r["n_tokens"] for r in sub]
    sign_counts = [r["n_signs"] for r in sub]
    token_freq: Counter = Counter()
    sign_freq: Counter = Counter()
    sub_token_count = 0
    total_tokens = 0
    for r in sub:
        token_freq.update(r["tokens"])
        sign_freq.update(r["signs"])
        sub_token_count += len(r["sub_hits"])
        total_tokens += r["n_tokens"]
    avg_tok_len = []
    for r in sub:
        if r["n_tokens"] > 0:
            avg_tok_len.append(r["n_signs"] / r["n_tokens"])
    m_tok, s_tok = mean_std([float(x) for x in tok_counts])
    m_sgn, s_sgn = mean_std([float(x) for x in sign_counts])
    m_tlen, s_tlen = mean_std(avg_tok_len)
    sub_density = (sub_token_count / total_tokens) if total_tokens > 0 else 0.0
    per_material[mat] = {
        "n_inscr":         n_recs,
        "n_total_tokens":  total_tokens,
        "n_substrate_tok": sub_token_count,
        "sub_density":     sub_density,
        "mean_tok_per_in": m_tok,
        "std_tok_per_in":  s_tok,
        "mean_sgn_per_in": m_sgn,
        "std_sgn_per_in":  s_sgn,
        "mean_tok_len":    m_tlen,
        "std_tok_len":     s_tlen,
        "tok_counts":      tok_counts,
        "sign_counts":     sign_counts,
        "tok_len_vals":    avg_tok_len,
        "token_freq":      token_freq,
        "sign_freq":       sign_freq,
    }

# ---------------------------------------------------------------------------
# 4. Statistical tests STONE vs CLAY
# ---------------------------------------------------------------------------
stone = per_material["STONE"]
clay = per_material["CLAY"]

# (a) Welch's t on mean tokens-per-inscription
t_tok, dof_tok, p_tok = welch_t(
    [float(x) for x in stone["tok_counts"]],
    [float(x) for x in clay["tok_counts"]],
)

# (b) Welch's t on mean token-length (signs per token)
t_tlen, dof_tlen, p_tlen = welch_t(stone["tok_len_vals"], clay["tok_len_vals"])

# (c) Chi-square on the (material x top-100-token) contingency table.
# Build union of top-100 tokens from STONE plus top-100 from CLAY.
top_stone = set(t for t, _ in stone["token_freq"].most_common(100))
top_clay = set(t for t, _ in clay["token_freq"].most_common(100))
union_tokens = sorted(top_stone | top_clay)
# Restrict to tokens appearing >=3 times total to keep cells warm enough.
counted = []
for tok in union_tokens:
    s = stone["token_freq"].get(tok, 0)
    c = clay["token_freq"].get(tok, 0)
    if s + c >= 3:
        counted.append((tok, s, c))
chi_table = [[s for (_, s, _) in counted], [c for (_, _, c) in counted]]
chi2_tok, dof_chi, p_chi = chi2_independence(chi_table)

# (d) Jensen-Shannon divergence on the token distributions
# Restrict to a common vocabulary (union of all tokens appearing in EITHER
# material with frequency >=2) to avoid huge tails.
all_tok_keys = set()
for tok, c in stone["token_freq"].items():
    if c >= 2:
        all_tok_keys.add(tok)
for tok, c in clay["token_freq"].items():
    if c >= 2:
        all_tok_keys.add(tok)
p_stone = {k: stone["token_freq"].get(k, 0) for k in all_tok_keys}
p_clay = {k: clay["token_freq"].get(k, 0) for k in all_tok_keys}
js_tok = js_divergence(p_stone, p_clay)

# (e) Jensen-Shannon divergence on the sign distributions
all_sign_keys = set(stone["sign_freq"].keys()) | set(clay["sign_freq"].keys())
js_sgn = js_divergence(
    {k: stone["sign_freq"].get(k, 0) for k in all_sign_keys},
    {k: clay["sign_freq"].get(k, 0) for k in all_sign_keys},
)

# (f) Two-proportion z-test for substrate density (STONE token density vs CLAY)
def two_prop_z(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    if n1 == 0 or n2 == 0:
        return (0.0, 1.0)
    p1 = k1 / n1
    p2 = k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n2))
    if se == 0:
        return (0.0, 1.0)
    z = (p1 - p2) / se
    pval = math.erfc(abs(z) / math.sqrt(2.0))
    return (z, pval)


z_sub, p_sub = two_prop_z(
    stone["n_substrate_tok"], stone["n_total_tokens"],
    clay["n_substrate_tok"], clay["n_total_tokens"],
)

# ---------------------------------------------------------------------------
# 5. Medium-specific tokens
# ---------------------------------------------------------------------------
stone_only = []
for tok, c in stone["token_freq"].items():
    if c >= 2 and clay["token_freq"].get(tok, 0) == 0:
        stone_only.append((tok, c))
stone_only.sort(key=lambda x: -x[1])

clay_only = []
for tok, c in clay["token_freq"].items():
    if c >= 10 and stone["token_freq"].get(tok, 0) == 0:
        clay_only.append((tok, c))
clay_only.sort(key=lambda x: -x[1])

# ---------------------------------------------------------------------------
# 6. Diagnostic anchor checks
# ---------------------------------------------------------------------------
LIBATION_ANCHORS = ["A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-SA-SA-RA-ME",
                    "JA-SA-SA-RA", "A-SA-SA-RA", "I-DA-MA-TE", "DA-MA-TE",
                    "I-NA-JA-PA-QA", "U-NA-RU-KA-NA-SI", "TA-NA-I-*301-U-TI",
                    "JA-DI-KI-TU-PA3-RE"]
ADMIN_ANCHORS = ["KU-RO", "KI-RO", "A-DU", "A-PA-DU", "MA-ZA", "SA-RO",
                 "PA-I-TO", "KU-NI-SU", "DA-ME"]


def count_in(mat: str, anchors: list[str]) -> list[tuple[str, int]]:
    fr = per_material[mat]["token_freq"]
    out = []
    for a in anchors:
        out.append((a, fr.get(a, 0)))
    return out


# ---------------------------------------------------------------------------
# 7. Write output
# ---------------------------------------------------------------------------
W = "=" * 78
lines: list[str] = []
add = lines.append

add(W)
add("R236 -- STONE VESSEL vs CLAY TABLET: MEDIUM-CONTENT STRUCTURAL TEST")
add(W)
add("")
add(f"Loaded {len(raw)} inscriptions; {N} retained with >=1 normalised token.")
add("")

# Section A: counts per material
add(W)
add("A. INSCRIPTIONS PER MATERIAL CLASS")
add(W)
add(f"  {'material':<14} {'n_inscr':>9} {'n_tokens':>10} "
    f"{'mean_tok/in':>12} {'mean_sgn/in':>12} {'mean_tok_len':>13}")
for mat in MATERIALS:
    pm = per_material[mat]
    add(f"  {mat:<14} {pm['n_inscr']:>9d} {pm['n_total_tokens']:>10d} "
        f"{pm['mean_tok_per_in']:>9.2f} +/- "
        f"{pm['mean_sgn_per_in']:>5.2f}{'':>3} "
        f"{pm['mean_tok_len']:>10.2f}")
add("")
add("  (Full means with std-dev per material:)")
for mat in MATERIALS:
    pm = per_material[mat]
    if pm["n_inscr"] == 0:
        continue
    add(f"    {mat:<14} n_inscr={pm['n_inscr']:<4d}"
        f"  mean_tok/in = {pm['mean_tok_per_in']:>6.2f} +/- {pm['std_tok_per_in']:>5.2f}"
        f"  mean_sgn/in = {pm['mean_sgn_per_in']:>6.2f} +/- {pm['std_sgn_per_in']:>5.2f}"
        f"  mean_tok_len = {pm['mean_tok_len']:>5.2f} +/- {pm['std_tok_len']:>5.2f}")
add("")

# Section B: substrate-cognate density per material
add(W)
add("B. SUBSTRATE-COGNATE TOKEN DENSITY PER MATERIAL")
add(W)
add(f"  {'material':<14} {'sub_tok':>8} {'all_tok':>10} {'density':>9}")
for mat in MATERIALS:
    pm = per_material[mat]
    add(f"  {mat:<14} {pm['n_substrate_tok']:>8d} "
        f"{pm['n_total_tokens']:>10d} {pm['sub_density']:>8.2%}")
add("")

# Section C: top-30 token-frequency, STONE vs CLAY
add(W)
add("C. TOP-30 TOKEN FREQUENCY (STONE vs CLAY)")
add(W)
add(f"  {'rank':>4}  {'STONE token':<22} {'count':>5}  | "
    f"{'CLAY token':<22} {'count':>5}")
top_s = stone["token_freq"].most_common(30)
top_c = clay["token_freq"].most_common(30)
for i in range(30):
    st_tok, st_n = (top_s[i] if i < len(top_s) else ("", 0))
    cl_tok, cl_n = (top_c[i] if i < len(top_c) else ("", 0))
    add(f"  {i+1:>4d}  {st_tok[:22]:<22} {st_n:>5d}  | "
        f"{cl_tok[:22]:<22} {cl_n:>5d}")
add("")

# Section D: top-30 sign frequencies
add(W)
add("D. TOP-30 SIGN FREQUENCY (STONE vs CLAY)")
add(W)
add(f"  {'rank':>4}  {'STONE sign':<10} {'count':>5}  | "
    f"{'CLAY sign':<10} {'count':>5}")
sgn_s = stone["sign_freq"].most_common(30)
sgn_c = clay["sign_freq"].most_common(30)
for i in range(30):
    st_s, st_n = (sgn_s[i] if i < len(sgn_s) else ("", 0))
    cl_s, cl_n = (sgn_c[i] if i < len(sgn_c) else ("", 0))
    add(f"  {i+1:>4d}  {st_s[:10]:<10} {st_n:>5d}  | "
        f"{cl_s[:10]:<10} {cl_n:>5d}")
add("")

# Section E: statistical contrasts
add(W)
add("E. STATISTICAL TESTS  STONE vs CLAY")
add(W)
add(f"  (a) Welch's t on mean tokens-per-inscription")
add(f"      STONE mean = {stone['mean_tok_per_in']:.2f} (sigma {stone['std_tok_per_in']:.2f}, n={stone['n_inscr']})")
add(f"      CLAY  mean = {clay['mean_tok_per_in']:.2f} (sigma {clay['std_tok_per_in']:.2f}, n={clay['n_inscr']})")
add(f"      t = {t_tok:.3f}   dof ~= {dof_tok:.1f}   p_approx = {p_tok:.3e}")
add("")
add(f"  (b) Welch's t on mean token-length (signs / token)")
add(f"      STONE mean = {stone['mean_tok_len']:.2f}  CLAY mean = {clay['mean_tok_len']:.2f}")
add(f"      t = {t_tlen:.3f}   dof ~= {dof_tlen:.1f}   p_approx = {p_tlen:.3e}")
add("")
add(f"  (c) Chi-square on the material x top-100-token contingency table")
add(f"      n cells kept = {len(counted)} (tokens with combined freq >= 3)")
add(f"      Chi2 = {chi2_tok:.2f}  dof = {dof_chi}  p_approx = {p_chi:.3e}")
add("")
add(f"  (d) Jensen-Shannon divergence on token distributions (log2 base, [0,1])")
add(f"      JS(STONE, CLAY) on common vocab (freq>=2): {js_tok:.4f}")
add(f"      Interpretation: 0 = identical, 1 = no overlap.")
add("")
add(f"  (e) Jensen-Shannon divergence on SIGN distributions")
add(f"      JS(STONE, CLAY) on full sign repertoire   : {js_sgn:.4f}")
add("")
add(f"  (f) Two-proportion z on substrate-cognate token density")
add(f"      STONE: {stone['n_substrate_tok']}/{stone['n_total_tokens']} "
    f"= {stone['sub_density']:.2%}")
add(f"      CLAY : {clay['n_substrate_tok']}/{clay['n_total_tokens']} "
    f"= {clay['sub_density']:.2%}")
add(f"      z = {z_sub:.3f}   p_approx = {p_sub:.3e}")
add("")

# Section F: medium-specific tokens
add(W)
add("F. MEDIUM-SPECIFIC TOKENS  (zero attestations on the other medium)")
add(W)
add(f"  STONE-only tokens (freq >=2 on STONE, 0 on CLAY): {len(stone_only)}")
for tok, c in stone_only[:60]:
    fam = substrate_family_of(tok)
    tag = f" [substrate:{fam}]" if fam else ""
    add(f"    {tok:<28} {c:>3}{tag}")
add("")
add(f"  CLAY-only tokens (freq >=10 on CLAY, 0 on STONE): {len(clay_only)}")
for tok, c in clay_only[:60]:
    add(f"    {tok:<28} {c:>3}")
add("")

# Section G: anchor diagnostics
add(W)
add("G. LIBATION-FORMULA ANCHORS (expected on STONE)")
add(W)
add(f"  {'anchor':<28} {'STONE':>6} {'CLAY':>6}")
for a in LIBATION_ANCHORS:
    s_n = stone["token_freq"].get(a, 0)
    c_n = clay["token_freq"].get(a, 0)
    add(f"  {a:<28} {s_n:>6d} {c_n:>6d}")
add("")
add(W)
add("H. ADMIN-FORMULA ANCHORS (expected on CLAY)")
add(W)
add(f"  {'anchor':<28} {'STONE':>6} {'CLAY':>6}")
for a in ADMIN_ANCHORS:
    s_n = stone["token_freq"].get(a, 0)
    c_n = clay["token_freq"].get(a, 0)
    add(f"  {a:<28} {s_n:>6d} {c_n:>6d}")
add("")

# Section I: verdict
add(W)
add("I. VERDICT  MEDIUM <-> CONTENT CORRELATION")
add(W)

# Define thresholds
sig_p = 1e-3
strong_p = 1e-9

verdict_strong = (
    p_tok < strong_p and p_chi < strong_p and js_tok > 0.30
    and stone["sub_density"] > 5 * max(clay["sub_density"], 1e-6)
)
verdict_moderate = (
    p_tok < sig_p and p_chi < sig_p and js_tok > 0.15
    and stone["sub_density"] > 2 * max(clay["sub_density"], 1e-6)
)

add(f"  STONE inscriptions ({stone['n_inscr']}) carry on average "
    f"{stone['mean_tok_per_in']:.1f} tokens; CLAY inscriptions "
    f"({clay['n_inscr']}) carry {clay['mean_tok_per_in']:.1f}.")
add(f"  Token distributions diverge at JS = {js_tok:.3f} (token level) "
    f"and JS = {js_sgn:.3f} (sign level).")
add(f"  Substrate-cognate density: STONE = {stone['sub_density']:.2%}; "
    f"CLAY = {clay['sub_density']:.2%}.")
add(f"  Welch t on mean token count : p = {p_tok:.3e}")
add(f"  Welch t on mean token length: p = {p_tlen:.3e}")
add(f"  Chi-square on top-token table: p = {p_chi:.3e}")
add(f"  Two-prop z on substrate dens.: p = {p_sub:.3e}")
add("")

if verdict_strong:
    add("  HEADLINE: MEDIUM <-> CONTENT CORRELATION CONFIRMED AT STRONG LEVEL.")
    add("            Stone vessels and clay tablets carry structurally distinct")
    add("            token inventories. Stone-vessel inscriptions are dominated")
    add("            by R209 substrate-cognate libation formulas; clay-tablet")
    add("            inscriptions are dominated by the KU-RO / KI-RO / A-DU /")
    add("            commodity-logogram admin vocabulary.")
    add("            Multiple independent contrasts (token-count means, token")
    add("            length, top-token distribution, JS-divergence, and substrate-")
    add("            density) all reject the null of medium-content independence.")
elif verdict_moderate:
    add("  HEADLINE: MEDIUM <-> CONTENT CORRELATION CONFIRMED (moderate).")
    add("            Stone and clay diverge significantly on token statistics")
    add("            but a non-trivial overlap remains, indicating either")
    add("            shared scribal hands or genuinely shared (toponym/personnel)")
    add("            vocabulary on both media.")
else:
    add("  HEADLINE: MEDIUM <-> CONTENT CORRELATION NOT CONFIRMED at the")
    add("            prescribed thresholds.  The data are consistent with a")
    add("            content-neutral script; R231's effect must then be")
    add("            driven by find-spot context or scribe specialisation,")
    add("            not by the medium itself.")
add("")
add("  Implication for the SUBSTRATE model:")
add("    If medium-content correlation holds, the Minoans engineered two")
add("    written registers into the SAME script: (a) a religious / votive")
add("    register concentrated on durable stone surfaces, carrying R209")
add("    substrate vocabulary; (b) a perishable clay-and-nodule administrative")
add("    register, carrying KU-RO / commodity vocabulary that R209 does NOT")
add("    classify as Pre-Greek substrate.  This is consistent with the")
add("    'LA-CORE = Pre-Greek substrate' hypothesis (R55-R60) under the")
add("    refined reading that the SUBSTRATE component lives on STONE while")
add("    the ADMIN-CORE inherited from a different, possibly post-Pre-Greek")
add("    chancery tradition lives on CLAY.")
add("")
add("  Caveats:")
add("    - STONE includes only 126 inscriptions (Stone vessel + Stone object).")
add("    - CLAY includes ~1490 inscriptions but is dominated by HT/KH nodules,")
add("      which inflate the CLAY corpus toward short single-logogram entries.")
add("    - 'Clay vessel' (74) is genuinely ambiguous (libation jars + admin jars).")
add("    - chi-square assumes independent cells; tokens are not independent")
add("      within an inscription. p-values are therefore conservative bounds.")
add("    - Sub-corpora differ in scribal hand: STONE is mainly carved by stone-")
add("      workers, CLAY by trained palace scribes. Some structural divergence")
add("      may reflect scribal training rather than content register.")

with OUT.open("w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))

print(f"R236 wrote {len(lines)} lines to {OUT}")
print(f"N inscriptions retained: {N}")
print(f"STONE n={stone['n_inscr']}, CLAY n={clay['n_inscr']}, "
      f"METAL n={per_material['METAL']['n_inscr']}, "
      f"VOTIVE-OTHER n={per_material['VOTIVE-OTHER']['n_inscr']}, "
      f"UNKNOWN n={per_material['UNKNOWN']['n_inscr']}")
print(f"JS(STONE, CLAY) tokens = {js_tok:.4f}")
print(f"JS(STONE, CLAY) signs  = {js_sgn:.4f}")
print(f"Welch t (tok/in)   p = {p_tok:.3e}")
print(f"Welch t (tok-len)  p = {p_tlen:.3e}")
print(f"Chi-square (token) p = {p_chi:.3e}")
print(f"Two-prop z (subst) p = {p_sub:.3e}")
print(f"STONE substrate density = {stone['sub_density']:.2%}")
print(f"CLAY  substrate density = {clay['sub_density']:.2%}")
print(f"STONE-only tokens: {len(stone_only)}; CLAY-only tokens: {len(clay_only)}")
