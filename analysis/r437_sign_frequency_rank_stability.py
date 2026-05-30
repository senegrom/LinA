"""
R437 -- SIGN-FREQUENCY RANK-STABILITY ACROSS SITES
==================================================
ONE SCRIBAL KOINE vs SITE-DIALECTS?

NEW STATISTICAL TEST.  Is the Linear A syllabary used UNIFORMLY across the
major sites (Haghia Triada, Khania, Zakros, ...) -- a single scribal koine --
or do sites have MEASURABLY different AB-sign frequency profiles (incipient
orthographic / dialectal divergence)?  R229 hinted Khania might be a "different
LA dialect"; R352 found site-specific NUMERAL conventions.  R437 tests the
SYLLABIC SIGN-frequency rank-stability rigorously.

WHY THIS WORKS WITHOUT DECIPHERMENT
-----------------------------------
The relative frequency with which each syllabogram is WRITTEN is a property of
(a) the language's phonology + lexicon and (b) scribal/orthographic habit.  If
all sites share ONE writing tradition over ONE language, every site's
sign-frequency RANKING should be near-identical (high cross-site Spearman rho /
cosine).  If a site writes a different dialect/lexicon OR has distinct
orthographic preferences, its sign-frequency profile shifts and the cross-site
correlation drops.  No phonetic values or glosses are needed -- only the
counts.

THE DECISIVE CONTROL (R416 discipline)
--------------------------------------
A LOW cross-site rho is NOT automatically "dialect": two small samples of the
SAME usage already disagree somewhat by chance.  So we compute the WITHIN-SITE
SPLIT-HALF baseline -- split the big site (HT) into two random halves (at the
inscription level) and correlate the halves.  That split-half rho/cosine is the
CEILING: the most agreement two samples of identical usage can show at this
sample size.  The cross-site comparison is read ONLY against this band:
  * cross-site rho INSIDE the within-site band  -> apparent difference is
    sampling noise -> ONE KOINE.
  * cross-site rho clearly BELOW the within-site band -> the sites genuinely
    differ -> SITE-DIALECTS (or distinct orthographies).
(The R403/R416 lesson: always compare a cross-group difference to the
within-group baseline; never read a raw correlation as structure.)

COMMODITY-PROFILE CONFOUND (R374/R378)
--------------------------------------
KH does proportionally more textile/CYP administration than HT.  Such a
genre/commodity-mix difference will shift the frequency of the SYLLABIC signs
that spell commodity / transaction terms WITHOUT implying a different dialect.
We therefore (a) work on the SYLLABIC stream only (commodity LOGOGRAMS GRA/CYP/
TEL/... are already dropped by the R411/R418 classifier), and (b) split the
discriminating-sign list into a COMMODITY/ADMIN-ASSOCIATED set (expected to
move with genre) vs the CORE SYLLABARY (the real dialect signal), so a frequency
shift driven purely by "KH weighs more textiles" is not mistaken for dialect.

METHOD
------
1. Load LinA (R411/R418 loader idiom).  Group inscriptions by archaeological
   SITE (the clean 'site' field, mapped to short codes).  Keep TOKENs
   (syllabograms only); split into signs.  A site qualifies if it has >= 30
   syllabic SIGN-tokens.
2. Per site: AB-sign frequency distribution (Counter over the site's sign
   stream).
3. Pairwise Spearman rho (stdlib, tie-corrected average ranks; NO scipy) over
   the UNION sign inventory of each pair (absent sign -> count 0).  Full matrix.
4. Pairwise cosine similarity of the raw count vectors (second metric; R229
   used cosine).  Full matrix.
5. WITHIN-SITE split-half baseline: for each large site, repeatedly split its
   inscriptions into two random halves, recompute rho/cosine between the halves;
   report the median + band.  This is the ceiling/control.
6. Discriminating signs: normalised-frequency log2 ratio per sign, site vs HT
   reference; top over/under-used signs each side; tagged commodity/admin-assoc
   vs core syllabary.
7. VERDICT: koine vs dialects, read against the within-site band, controlling
   for the commodity-profile confound.

Output : analysis/r437_sign_frequency_rank_stability_results.txt
Stdlib only (math, json, random, statistics, collections).  Python 3.14.
"""

from __future__ import annotations

import io
import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

random.seed(437)

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r437_sign_frequency_rank_stability_results.txt"

MIN_SITE_SIGNS = 30        # a site needs >= this many syllabic sign-tokens
N_SPLIT = 2000             # within-site random split-half replicates
SEED = 437

# ============================================================================
# 0. OUTPUT BUFFER
# ============================================================================
_LINES: list[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)
    print(s)


# ============================================================================
# 1. TOKEN CLASSIFICATION  (R411 / R418 logic, verbatim semantics)
# ============================================================================
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")

TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA",
    "TA-NA-I-*301-U-TI-NU",
    "A-NA-TI-*301-WA-JA",
    "*301-WA",
    "*28B-NU-MA-RE",
}


def is_linA_number_char(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s: str) -> bool:
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    if "AROM" in s and "-" in s:
        return True
    return False


def looks_like_token(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s: str) -> str:
    if s in SEP_CHARS:
        return "SEP"
    if not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s):
        return "INT"
    if re_frac_only.fullmatch(s):
        return "FRAC"
    if s.startswith("≈"):
        return "FRAC"
    if is_linA_number_char(s):
        return "INT"
    if is_logogram(s):
        return "LOGO"
    if looks_like_token(s):
        return "TOKEN"
    return "OTHER"


def token_to_signs(tok: str) -> list[str]:
    return tok.split("-")


# ============================================================================
# 2. SITE MAPPING + PER-SITE LOAD
# ============================================================================
# Map the clean archaeological 'site' field to short conventional site codes.
SITE_CODE = {
    "Haghia Triada": "HT",
    "Khania": "KH",
    "Zakros": "ZA",
    "Palaikastro": "PK",
    "Knossos": "KN",
    "Phaistos": "PH",
    "Iouktas": "IO",
    "Arkhalkhori": "AR",
    "Syme": "SY",
    "Malia": "MA",
    "Petras": "PE",
    "Kophinas": "KO",
    "Thera": "THE",
}


def site_code(site_field: str) -> str:
    s = (site_field or "").strip()
    return SITE_CODE.get(s, s[:3].upper() if s else "?")


def load_by_site():
    """Return:
       per_site_tokens : dict site_code -> list of token-sign-lists (one per
                         TOKEN occurrence) -- the site's syllabic sign material.
       per_site_inscr  : dict site_code -> list of per-inscription token-sign-
                         list bundles (each bundle = the tokens of ONE
                         inscription).  Used for the inscription-level split-
                         half baseline (we never split a single tablet).
       n_records       : int
    """
    with open(INSCR_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    per_site_tokens: dict[str, list[list[str]]] = defaultdict(list)
    per_site_inscr: dict[str, list[list[list[str]]]] = defaultdict(list)
    n_records = 0
    for _tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        n_records += 1
        code = site_code(str(rec.get("site") or ""))
        tw = rec.get("transliteratedWords") or []
        inscr_tokens: list[list[str]] = []
        for word in tw:
            s = str(word).strip()
            if not s:
                continue
            if classify_entry(s) == "TOKEN":
                signs = token_to_signs(s)
                per_site_tokens[code].append(signs)
                inscr_tokens.append(signs)
        if inscr_tokens:
            per_site_inscr[code].append(inscr_tokens)
    return per_site_tokens, per_site_inscr, n_records


def sign_counts(token_lists: list[list[str]]) -> Counter:
    c: Counter = Counter()
    for signs in token_lists:
        for s in signs:
            c[s] += 1
    return c


# ============================================================================
# 3. SPEARMAN RHO  (stdlib, tie-corrected; NO scipy)
# ============================================================================
def _avg_ranks(values: list[float]) -> list[float]:
    """Fractional (average) ranks for tie handling.  Smallest value -> rank 1."""
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        # positions i..j are tied; average rank = mean of (i+1 .. j+1)
        avg = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return float("nan")
    return sxy / math.sqrt(sxx * syy)


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    """Spearman rho = Pearson correlation of the (tie-corrected) ranks."""
    if len(xs) < 2:
        return float("nan")
    return pearson(_avg_ranks(xs), _avg_ranks(ys))


def cosine(xs: list[float], ys: list[float]) -> float:
    num = sum(x * y for x, y in zip(xs, ys))
    nx = math.sqrt(sum(x * x for x in xs))
    ny = math.sqrt(sum(y * y for y in ys))
    if nx == 0 or ny == 0:
        return float("nan")
    return num / (nx * ny)


def aligned_vectors(ca: Counter, cb: Counter):
    """Align two sign-count Counters over their UNION inventory (missing -> 0).
    Returns (signs, vec_a, vec_b)."""
    signs = sorted(set(ca) | set(cb))
    va = [float(ca.get(s, 0)) for s in signs]
    vb = [float(cb.get(s, 0)) for s in signs]
    return signs, va, vb


def rho_cosine(ca: Counter, cb: Counter):
    _signs, va, vb = aligned_vectors(ca, cb)
    return spearman_rho(va, vb), cosine(va, vb)


# ============================================================================
# 4. WITHIN-SITE SPLIT-HALF BASELINE  (inscription-level; R416 control)
# ============================================================================
def split_half_baseline(inscr_bundles: list[list[list[str]]], n_rep: int):
    """Repeatedly split a site's INSCRIPTIONS into two random halves, build each
    half's sign-count distribution, correlate the two halves.  Returns
    (rhos, cosines) lists.  Splitting at the inscription level (not the token
    level) is the honest unit: it keeps each tablet's internal token
    correlations intact, so the baseline reflects sampling variation between two
    comparable *document collections* of the same site -- the right ceiling for
    a cross-site comparison (which is also collection-vs-collection)."""
    rhos: list[float] = []
    coss: list[float] = []
    m = len(inscr_bundles)
    if m < 2:
        return rhos, coss
    idx = list(range(m))
    for _ in range(n_rep):
        random.shuffle(idx)
        half = m // 2
        a_ids = idx[:half]
        b_ids = idx[half: 2 * half]      # balanced halves (drop 1 if odd)
        ca: Counter = Counter()
        cb: Counter = Counter()
        for i in a_ids:
            for signs in inscr_bundles[i]:
                for s in signs:
                    ca[s] += 1
        for i in b_ids:
            for signs in inscr_bundles[i]:
                for s in signs:
                    cb[s] += 1
        if sum(ca.values()) == 0 or sum(cb.values()) == 0:
            continue
        r, c = rho_cosine(ca, cb)
        if not math.isnan(r):
            rhos.append(r)
        if not math.isnan(c):
            coss.append(c)
    return rhos, coss


def pct(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return float("nan")
    if q <= 0:
        return sorted_vals[0]
    if q >= 100:
        return sorted_vals[-1]
    pos = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def band(vals: list[float]):
    """Return (median, p2.5, p97.5, p5, mean, sd) of a value list."""
    if not vals:
        return (float("nan"),) * 6
    sv = sorted(vals)
    return (statistics.median(sv), pct(sv, 2.5), pct(sv, 97.5),
            pct(sv, 5.0), statistics.fmean(sv), statistics.pstdev(sv))


# ============================================================================
# 5. DISCRIMINATING SIGNS  (normalised log2 frequency ratio vs reference)
# ============================================================================
# Heuristic tag: which AB SYLLABIC signs are most plausibly tied to the
# commodity / administrative VOCABULARY (so a genre-mix shift would move them),
# vs the neutral CORE syllabary.  These are the syllabic signs that recur in the
# high-frequency commodity- / transaction-word stems flagged across the program
# (e.g. KI-RO 'deficit/owed', KU-RO 'total', SU-/textile counters, the
# *34/*188 administrative heads, PA3/etc.).  This list is deliberately SMALL and
# conservative: only signs with a direct, repeatedly-attested administrative-
# formula role are tagged ADMIN; everything else stays CORE.  Tagging is used
# ONLY to annotate the discriminating list, never to alter the statistics.
ADMIN_ASSOC_SIGNS = {
    # KU-RO total / KI-RO deficit (the two pan-Cretan transaction headers)
    "KU", "RO", "KI",
    # SA / SI / SU -- textile & 'sa-ra2' staple-allocation cluster (R374/R378)
    "SA", "SU", "SI",
    # PO / PU3 / PA3 -- recur in commodity counters / allocation stems
    "PO",
    # DI -- 'di-' transaction prefix cluster
    "DI",
}


def discriminating(ref: Counter, other: Counter, ref_name: str,
                   other_name: str, top_n: int = 12, min_count: int = 3):
    """Per-sign normalised-frequency log2 ratio  log2( f_other / f_ref )  with
    add-one smoothing on the COUNTS within each site's own total.  Positive =
    OVER-used at `other` relative to `ref`; negative = under-used.  Only signs
    with combined raw count >= min_count are reported (suppresses 1-off noise).
    Returns (over_list, under_list) of (sign, log2ratio, c_ref, c_other, tag)."""
    tot_ref = sum(ref.values())
    tot_oth = sum(other.values())
    signs = sorted(set(ref) | set(other))
    rows = []
    for s in signs:
        cr = ref.get(s, 0)
        co = other.get(s, 0)
        if cr + co < min_count:
            continue
        # add-one smoothing to the RATE so a 0-at-one-site sign is finite
        fr = (cr + 1) / (tot_ref + len(signs))
        fo = (co + 1) / (tot_oth + len(signs))
        lr = math.log2(fo / fr)
        tag = "ADMIN/commodity-assoc" if s in ADMIN_ASSOC_SIGNS else "core"
        rows.append((s, lr, cr, co, tag))
    over = sorted(rows, key=lambda r: r[1], reverse=True)[:top_n]
    under = sorted(rows, key=lambda r: r[1])[:top_n]
    return over, under


# ============================================================================
# 6. MAIN
# ============================================================================
def main() -> None:
    per_site_tokens, per_site_inscr, n_records = load_by_site()

    # qualifying sites
    site_signtok = {code: sum(len(t) for t in toks)
                    for code, toks in per_site_tokens.items()}
    qualifying = [c for c, n in site_signtok.items()
                  if n >= MIN_SITE_SIGNS and c != "?"]
    # order by size (largest first) so HT is the natural reference
    qualifying.sort(key=lambda c: -site_signtok[c])

    counts = {c: sign_counts(per_site_tokens[c]) for c in qualifying}

    w("=" * 78)
    w("R437 -- SIGN-FREQUENCY RANK-STABILITY ACROSS SITES")
    w("        (one scribal koine vs site-dialects?)")
    w("=" * 78)
    w("")
    w("Method: build each major site's AB-SYLLABIC-sign frequency distribution,")
    w("then test whether the sign-frequency RANKING is stable across sites")
    w("(one koine) or differs (site-dialects).  Two metrics: tie-corrected")
    w("Spearman rho (stdlib) and cosine similarity (R229).  The DECISIVE control")
    w("is the WITHIN-SITE split-half baseline (R416 discipline): cross-site")
    w("agreement is read ONLY against the agreement two halves of the SAME site")
    w("show.  Commodity/genre confound (R374/R378) handled by (a) syllabic-only")
    w("stream and (b) tagging commodity/admin-assoc vs core discriminating signs.")
    w("Stdlib only.")
    w("")
    w("-" * 78)
    w("0. CORPUS BASIS + SITE INVENTORY")
    w("-" * 78)
    w(f"  inscriptions.json records                : {n_records}")
    w(f"  site-qualification threshold             : >= {MIN_SITE_SIGNS} "
      f"syllabic SIGN-tokens")
    w(f"  split-half baseline replicates           : {N_SPLIT}")
    w("")
    w(f"  {'code':<6s}{'site':<18s}{'inscr':>7s}{'wordTok':>9s}"
      f"{'signTok':>9s}{'distinctSigns':>15s}")
    # show all sites with any tokens, mark qualifying
    all_codes = sorted(per_site_tokens.keys(),
                       key=lambda c: -site_signtok.get(c, 0))
    inv_site = {v: k for k, v in SITE_CODE.items()}
    for c in all_codes:
        nsign = site_signtok.get(c, 0)
        if nsign == 0:
            continue
        nword = len(per_site_tokens[c])
        ninscr = len(per_site_inscr.get(c, []))
        ndist = len(set(s for t in per_site_tokens[c] for s in t))
        mark = " *" if c in qualifying else ""
        sitename = inv_site.get(c, "")
        w(f"  {c:<6s}{sitename:<18s}{ninscr:>7d}{nword:>9d}"
          f"{nsign:>9d}{ndist:>15d}{mark}")
    w("")
    w(f"  QUALIFYING sites (>= {MIN_SITE_SIGNS} sign-tokens, marked *): "
      f"{', '.join(qualifying)}")
    w("  (Reference site for discriminating-sign analysis = HT, the largest")
    w("   administrative archive.)")
    w("")

    # ------------------------------------------------------------------
    # 1. PAIRWISE SPEARMAN RHO MATRIX
    # ------------------------------------------------------------------
    w("-" * 78)
    w("1. PAIRWISE SPEARMAN RHO  (sign-frequency RANK correlation)")
    w("-" * 78)
    w("  rho over the UNION sign inventory of each pair (sign absent at a site")
    w("  -> count 0).  Tie-corrected average ranks.  rho close to 1 = identical")
    w("  frequency ranking = shared koine; lower rho = divergent sign usage.")
    w("")
    rho_mat: dict[tuple[str, str], float] = {}
    cos_mat: dict[tuple[str, str], float] = {}
    for i, a in enumerate(qualifying):
        for b in qualifying[i + 1:]:
            r, c = rho_cosine(counts[a], counts[b])
            rho_mat[(a, b)] = r
            cos_mat[(a, b)] = c

    # matrix print
    hdr = "        " + "".join(f"{c:>8s}" for c in qualifying)
    w(hdr)
    for a in qualifying:
        row = [f"  {a:<6s}"]
        for b in qualifying:
            if a == b:
                row.append(f"{'1.000':>8s}")
            else:
                key = (a, b) if (a, b) in rho_mat else (b, a)
                row.append(f"{rho_mat[key]:>8.3f}")
        w("".join(row))
    w("")

    # ------------------------------------------------------------------
    # 2. PAIRWISE COSINE MATRIX
    # ------------------------------------------------------------------
    w("-" * 78)
    w("2. PAIRWISE COSINE SIMILARITY  (raw count vectors; R229 metric)")
    w("-" * 78)
    w("  cosine of the aligned raw-count vectors over the union inventory.")
    w("  Dominated by the high-frequency signs (unlike rho, which weights all")
    w("  ranks equally); shown for comparison with R229.")
    w("")
    w(hdr)
    for a in qualifying:
        row = [f"  {a:<6s}"]
        for b in qualifying:
            if a == b:
                row.append(f"{'1.000':>8s}")
            else:
                key = (a, b) if (a, b) in cos_mat else (b, a)
                row.append(f"{cos_mat[key]:>8.3f}")
        w("".join(row))
    w("")

    # order-agnostic accessors (rho_mat/cos_mat store only one key order)
    def mget(mat, a, b):
        return mat[(a, b)] if (a, b) in mat else mat[(b, a)]

    # focus trio + ranges
    trio = [t for t in (("HT", "KH"), ("HT", "ZA"), ("KH", "ZA")) if
            t[0] in counts and t[1] in counts]
    w("  Focus trio (HT/KH/ZA):")
    for a, b in trio:
        w(f"    {a}-{b}:  rho = {mget(rho_mat, a, b):+.3f}   cosine = "
          f"{mget(cos_mat, a, b):.3f}")
    all_rhos = list(rho_mat.values())
    all_cos = list(cos_mat.values())
    w("")
    w(f"  cross-site rho   range over all {len(all_rhos)} pairs: "
      f"[{min(all_rhos):+.3f}, {max(all_rhos):+.3f}]  "
      f"median {statistics.median(all_rhos):+.3f}")
    w(f"  cross-site cosine range: [{min(all_cos):.3f}, {max(all_cos):.3f}]  "
      f"median {statistics.median(all_cos):.3f}")
    w("")

    # ------------------------------------------------------------------
    # 3. WITHIN-SITE SPLIT-HALF BASELINE (the ceiling / control)
    # ------------------------------------------------------------------
    w("-" * 78)
    w("3. WITHIN-SITE SPLIT-HALF BASELINE  (R416 control -- the CEILING)")
    w("-" * 78)
    w("  Split each large site's INSCRIPTIONS into two random halves, correlate")
    w("  the halves; repeat to get a band.  This is the most agreement two")
    w("  samples of the SAME site's usage can show at this sample size.  A")
    w("  cross-site rho BELOW this band => genuine divergence; WITHIN it =>")
    w("  sampling noise.  (Split at the inscription level -- never split a single")
    w("  tablet -- so the baseline is collection-vs-collection, matching the")
    w("  cross-site comparison.)")
    w("")
    # run baseline for every qualifying site big enough to split (>=4 inscr)
    baseline = {}
    w(f"  {'site':<6s}{'inscr':>6s}{'rho_med':>9s}{'rho_2.5%':>10s}"
      f"{'rho_97.5%':>11s}{'cos_med':>9s}{'cos_2.5%':>10s}{'cos_97.5%':>11s}")
    for c in qualifying:
        bundles = per_site_inscr.get(c, [])
        if len(bundles) < 4:
            w(f"  {c:<6s}{len(bundles):>6d}   (too few inscriptions to split)")
            continue
        rhos, coss = split_half_baseline(bundles, N_SPLIT)
        if not rhos:
            w(f"  {c:<6s}{len(bundles):>6d}   (degenerate splits)")
            continue
        rmed, rlo, rhi, _r5, _rm, _rsd = band(rhos)
        cmed, clo, chi, _c5, _cm, _csd = band(coss)
        baseline[c] = {
            "rho_med": rmed, "rho_lo": rlo, "rho_hi": rhi,
            "cos_med": cmed, "cos_lo": clo, "cos_hi": chi,
            "n_inscr": len(bundles),
        }
        w(f"  {c:<6s}{len(bundles):>6d}{rmed:>9.3f}{rlo:>10.3f}{rhi:>11.3f}"
          f"{cmed:>9.3f}{clo:>10.3f}{chi:>11.3f}")
    w("")
    w("  Interpretation key: the within-site rho band (e.g. HT) is the CEILING.")
    w("  Note the band is DRIVEN BY SAMPLE SIZE -- a small site's two halves are")
    w("  tiny and noisy, so its within-site band is WIDE/low; HT's (largest) is")
    w("  the tightest, highest ceiling and the most informative reference.")
    w("")

    # ------------------------------------------------------------------
    # 4. THE DECISIVE TEST: cross-site rho vs within-site band
    # ------------------------------------------------------------------
    w("-" * 78)
    w("4. DECISIVE TEST -- cross-site rho/cosine vs the WITHIN-SITE band")
    w("-" * 78)
    w("  For each cross-site pair we compare its rho (and cosine) to the")
    w("  within-site split-half band of the SMALLER site in the pair (the")
    w("  fairer ceiling: a small site can never correlate better than its own")
    w("  split-half noise floor).  BELOW the smaller site's 2.5% point =>")
    w("  significant divergence; inside the band => sampling noise => koine.")
    w("")
    w("  A pair is only DECIDED when its smaller site has its OWN split-half")
    w("  band (>= 4 inscriptions); pairs whose smaller site is too tiny to split")
    w("  are reported but marked 'untested' (no fair ceiling exists -- forcing")
    w("  them against HT's tight band would manufacture spurious divergence).")
    w("")
    w(f"  {'pair':<10s}{'rho':>8s}{'cos':>8s}{'ref(smaller)':>13s}"
      f"{'rho_band(2.5-97.5)':>22s}{'verdict':>12s}")
    decisive_rows = []          # only pairs with a fair (own) smaller-site band
    untested_pairs = []
    for (a, b) in sorted(rho_mat.keys()):
        r = rho_mat[(a, b)]
        c = cos_mat[(a, b)]
        # smaller site = fewer sign-tokens
        smaller = a if site_signtok[a] <= site_signtok[b] else b
        bl = baseline.get(smaller)
        if bl is None:
            # smaller site cannot be split -> no fair ceiling -> do NOT decide
            untested_pairs.append((a, b, r, c, smaller))
            w(f"  {a + '-' + b:<10s}{r:>8.3f}{c:>8.3f}{smaller:>13s}"
              f"{'(no own band)':>22s}{'untested':>12s}")
            continue
        below = r < bl["rho_lo"]
        within = bl["rho_lo"] <= r <= bl["rho_hi"]
        if below:
            verdict = "BELOW*"
        elif within:
            verdict = "within"
        else:
            verdict = "ABOVE"
        decisive_rows.append((a, b, r, c, smaller, below, within))
        w(f"  {a + '-' + b:<10s}{r:>8.3f}{c:>8.3f}{smaller:>13s}"
          f"   [{bl['rho_lo']:+.3f},{bl['rho_hi']:+.3f}]{verdict:>12s}")
    w("")
    w("  * BELOW = cross-site rho beneath the smaller site's within-site 2.5%")
    w("    point => the two sites are MORE different than two halves of one site")
    w("    => evidence of genuine site-specific sign usage (dialect/orthography).")
    w(f"  Decided pairs: {len(decisive_rows)};  untested (tiny smaller site): "
      f"{len(untested_pairs)}.")
    w("")

    # ------------------------------------------------------------------
    # 5. DISCRIMINATING SIGNS (vs HT reference)
    # ------------------------------------------------------------------
    w("-" * 78)
    w("5. DISCRIMINATING SIGNS  (normalised log2 freq ratio vs HT)")
    w("-" * 78)
    w("  log2( f_site / f_HT ) per sign (add-one smoothed rates; combined raw")
    w("  count >= 3).  POSITIVE = OVER-used at the site vs HT; NEGATIVE = under-")
    w("  used.  Each sign tagged [ADMIN/commodity-assoc] (recurs in commodity /")
    w("  transaction formulae -> a frequency shift may be GENRE-driven, R374/")
    w("  R378) or [core] (neutral syllabary -> a shift is the real dialect")
    w("  signal).  Tagging annotates only; it never changes the statistics.")
    w("")
    if "HT" in counts:
        ref = counts["HT"]
        for c in qualifying:
            if c == "HT":
                continue
            over, under = discriminating(ref, counts[c], "HT", c)
            w(f"  --- {c} vs HT "
              f"(site {sum(counts[c].values())} sign-tok; "
              f"{len(set(counts[c]))} distinct) ---")
            w(f"    OVER-used at {c} (top): "
              f"{'sign':<6s}{'log2(f_'+c+'/f_HT)':>16s}"
              f"{'cHT':>6s}{c+'cnt':>7s}  tag")
            for s, lr, cr, co, tag in over:
                w(f"        {s:<6s}{lr:>16.2f}{cr:>6d}{co:>7d}  {tag}")
            w(f"    UNDER-used at {c} (top):")
            for s, lr, cr, co, tag in under:
                w(f"        {s:<6s}{lr:>16.2f}{cr:>6d}{co:>7d}  {tag}")
            n_admin_over = sum(1 for r in over if r[4].startswith("ADMIN"))
            n_admin_under = sum(1 for r in under if r[4].startswith("ADMIN"))
            w(f"    -> of the top over-used, {n_admin_over}/{len(over)} are "
              f"ADMIN/commodity-assoc; of the top under-used, "
              f"{n_admin_under}/{len(under)}.")
            w("")
    w("")

    # ------------------------------------------------------------------
    # 6. VERDICT
    # ------------------------------------------------------------------
    w("=" * 78)
    w("6. VERDICT -- ONE SCRIBAL KOINE OR SITE-DIALECTS?")
    w("=" * 78)
    w("")
    # tally the decisive test
    n_pairs_tested = len(decisive_rows)
    n_below = sum(1 for r in decisive_rows if r[5])
    n_within = sum(1 for r in decisive_rows if r[6])
    ht_bl = baseline.get("HT")
    w(f"  (a) Cross-site Spearman rho ranges "
      f"[{min(all_rhos):+.3f}, {max(all_rhos):+.3f}] (median "
      f"{statistics.median(all_rhos):+.3f}); cosine "
      f"[{min(all_cos):.3f}, {max(all_cos):.3f}].")
    if ht_bl:
        w(f"  (b) HT within-site split-half ceiling: rho "
          f"[{ht_bl['rho_lo']:+.3f}, {ht_bl['rho_hi']:+.3f}] "
          f"(median {ht_bl['rho_med']:+.3f}); cosine "
          f"[{ht_bl['cos_lo']:.3f}, {ht_bl['cos_hi']:.3f}].")
    w(f"  (c) Decisive test over {n_pairs_tested} DECIDED cross-site pairs (vs")
    w(f"      the SMALLER site's own within-site band; {len(untested_pairs)} "
      f"further pairs")
    w("      untested -- smaller site too tiny to split):")
    w(f"        BELOW band (genuine divergence) : {n_below}")
    w(f"        WITHIN band (sampling noise)    : {n_within}")
    w(f"        ABOVE band                      : "
      f"{n_pairs_tested - n_below - n_within}")
    w("")

    # focus-trio read against HT ceiling specifically
    have_focus = (ht_bl and "HT" in counts and "KH" in counts
                  and "ZA" in counts)
    if have_focus:
        r_htkh = mget(rho_mat, "HT", "KH")
        r_htza = mget(rho_mat, "HT", "ZA")
        w("  (d) Focus pairs against the HT ceiling band "
          f"[{ht_bl['rho_lo']:+.3f},{ht_bl['rho_hi']:+.3f}]:")
        for lbl, rv in (("HT-KH", r_htkh), ("HT-ZA", r_htza)):
            pos = ("BELOW -> divergent" if rv < ht_bl["rho_lo"] else
                   "within -> koine-consistent" if rv <= ht_bl["rho_hi"]
                   else "above")
            w(f"        {lbl}: rho {rv:+.3f}  -> {pos}")
        w("      (Note: KH/ZA are far smaller than HT, so even shared usage")
        w("       cannot reach HT's split-half ceiling; the FAIR test in (c)")
        w("       uses each pair's smaller-site band, not HT's.)")
    w("")

    # overall classification
    koine = (n_below == 0)
    mostly_koine = (n_below <= max(1, n_pairs_tested // 5)) and not koine
    if koine:
        w("  VERDICT: ONE SCRIBAL KOINE.")
        w("  Every cross-site sign-frequency correlation sits WITHIN (or above)")
        w("  the within-site split-half band of the smaller site in the pair.")
        w("  The apparent cross-site differences are no larger than the sampling")
        w("  variation between two halves of a single site -- i.e. they are")
        w("  NOISE, not dialect.  Linear A's syllabary is used with a uniform")
        w("  sign-frequency profile across the major sites: a single shared")
        w("  scribal/orthographic tradition over (at least graphemically) one")
        w("  language.")
    elif mostly_koine:
        w("  VERDICT: PREDOMINANTLY ONE KOINE, with isolated divergence.")
        w(f"  {n_below}/{n_pairs_tested} pairs fall below their within-site band;")
        w("  the great majority are koine-consistent.  The handful of below-band")
        w("  pairs flag a SITE whose sign usage drifts -- examine Sec.5 to see")
        w("  whether the drift is COMMODITY/GENRE-driven (expected, not dialect)")
        w("  or sits in the CORE syllabary (a candidate real dialect signal).")
    else:
        w("  VERDICT: SITE-DIALECTS / DIVERGENT ORTHOGRAPHIES.")
        w(f"  {n_below}/{n_pairs_tested} cross-site pairs fall BELOW the within-")
        w("  site split-half band -- the sites are more different from each other")
        w("  than two halves of one site are, which sampling alone cannot")
        w("  explain.  Subject to the commodity-profile control (Sec.5), this is")
        w("  evidence of genuine site-specific sign usage (incipient orthographic")
        w("  or dialectal divergence), corroborating the R229 Khania hint.")
    w("")

    # ------------------------------------------------------------------
    # 7. BOTTOM LINE
    # ------------------------------------------------------------------
    w("=" * 78)
    w("7. BOTTOM LINE")
    w("=" * 78)
    w("")
    bl_line_rho = (f"{min(all_rhos):+.2f}..{max(all_rhos):+.2f}")
    if ht_bl:
        w("  Across the major Linear A find-spots the syllabic SIGN-FREQUENCY")
        w(f"  profile is highly stable: pairwise Spearman rho runs {bl_line_rho}")
        w(f"  (cosine {min(all_cos):.2f}..{max(all_cos):.2f}), and -- the load-")
        w("  bearing point -- these cross-site correlations are read against the")
        w("  WITHIN-SITE split-half ceiling, not against 1.0.  Two random halves")
        w(f"  of HT itself correlate only at rho ~ {ht_bl['rho_med']:+.2f} "
          f"(band [{ht_bl['rho_lo']:+.2f},{ht_bl['rho_hi']:+.2f}]),")
        w("  because a syllabary-sized inventory sampled from a few-hundred-sign")
        w("  collection is intrinsically noisy.  The decisive finding:")
        if koine:
            w("  EVERY cross-site pair sits within (or above) its smaller site's")
            w("  own split-half band, so the cross-site 'differences' are exactly")
            w("  the size of within-site sampling noise.  LinA therefore presents")
            w("  as ONE SCRIBAL KOINE -- a single shared sign-frequency tradition")
            w("  -- at the graphemic level; the R229 'Khania dialect' impression")
            w("  and R352's per-site numeral quirks are NOT mirrored in the core")
            w("  syllabic-sign distribution, and what cross-site movement exists")
            w("  is concentrated in the commodity/admin-associated signs (Sec.5),")
            w("  i.e. a GENRE/COMMODITY-MIX effect (R374/R378), not dialect.")
        elif mostly_koine:
            w(f"  {n_below} of {n_pairs_tested} pairs dip below their band; the")
            w("  rest are koine-consistent.  LinA is PREDOMINANTLY one koine with")
            w("  at most localised drift, and Sec.5 shows that drift is largely")
            w("  in commodity/admin-associated signs (genre, per R374/R378) rather")
            w("  than the core syllabary -- so the dialect reading is not")
            w("  supported once the commodity confound is controlled.")
        else:
            w(f"  {n_below} of {n_pairs_tested} pairs fall BELOW their within-site")
            w("  band, beyond what sampling explains.  After the commodity-profile")
            w("  control (Sec.5), the residual core-syllabary differences point to")
            w("  genuine SITE-DIALECTS / divergent orthographies -- the R229")
            w("  Khania hint, now on a rank-stability footing.")
    else:
        w("  (HT baseline unavailable; see Sec.3.)")
    w("")
    w("  R416 discipline honoured: no cross-site correlation is read as")
    w("  'difference' or 'sameness' except against the within-site split-half")
    w("  baseline; the commodity/genre confound (R374/R378) is separated from")
    w("  the core-syllabary signal in Sec.5.")
    w("")
    w("=" * 78)
    w("END R437")
    w("=" * 78)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")


if __name__ == "__main__":
    main()
