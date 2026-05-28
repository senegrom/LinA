"""
R352 -- LinA Numeral / Fraction Distribution by Find-Spot

Test whether different LinA centers used different counting / record-keeping
conventions. Compares per-site numeral usage profiles (numeral-bearing %,
mean count, fraction-use rate, top fractions, magnitude distribution) and
runs chi-square comparisons between admin-center sites and between
admin / cultic sites.

CORPUS NOTES (after probing inscriptions.json):
  * Whole numbers are stored as ASCII decimal strings ('1','10','197', ...)
  * Sub-unit fractions / Schoep-Younger metrograms appear as:
      - Unicode fraction strings ('¹⁄₂', '¹⁄₄', '³⁄₄', '¹⁄₃', '¹⁄₅', '¹⁄₈',
        '¹⁄₁₆', '³⁄₈', '≈ ¹⁄₆', '≈')
      - Linear A 'integer-block' sub-unit signs (U+10740..U+1074F) named
        'LINEAR A SIGN A701 A', 'A702 B', 'A703 D', 'A704 E', 'A705 F',
        'A706 H', 'A707 J', 'A708 K', 'A709 L', 'A710 W', etc. -- these
        are the canonical fraction / measure signs (Schoep 2002, Younger).
      - Linear A 'fraction-block' double-signs (U+10750..U+1077F),
        EXCLUDING U+1076B which the corpus uses as a divider (per R340).
  * 'site' field on each inscription gives find-spot label.

Stdlib only. Python 3.12+.

Input : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output: E:/OneDrive/Coding/LinA/analysis/r352_lina_numeral_by_site_results.txt
"""

import json
import re
import io
import sys
import math
import collections
import unicodedata

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

INSCR_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT_PATH   = 'E:/OneDrive/Coding/LinA/analysis/r352_lina_numeral_by_site_results.txt'

# ----------------------------------------------------------------------------
# Numeral / fraction classification
# ----------------------------------------------------------------------------

# Linear A divider/punctuation in the fraction block (per R340 SEP_CHARS)
LINA_DIVIDER_CPS = {0x1076b}

# ASCII integer
re_int = re.compile(r'^\d+$')

# Unicode fractions in transliteratedWords -- e.g. '¹⁄₂'
FRAC_DIGITS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
re_unicode_frac = re.compile(r'^[' + re.escape(''.join(FRAC_DIGITS)) + r'\s≈]+$')


def linA_metro_name(cp):
    """Return the metrogram label letter (e.g. 'J', 'E', 'K') for a LinA
    fraction/measure codepoint, or '' if not a metrogram sign."""
    if cp in LINA_DIVIDER_CPS:
        return ''
    if 0x10740 <= cp <= 0x1077F:
        try:
            nm = unicodedata.name(chr(cp), '')
        except ValueError:
            nm = ''
        if not nm:
            return ''
        # Names like 'LINEAR A SIGN A701 A', 'LINEAR A SIGN A707 J',
        # 'LINEAR A SIGN A709-2 L2', 'LINEAR A SIGN A732 JE', 'A805', etc.
        # Pull the LAST token of the name (after final space) as label.
        tail = nm.split()[-1]
        # tail like 'A', 'J', 'L2', 'JE', 'A805' -- drop pure A-prefix codes
        if re.fullmatch(r'A\d{3}', tail):
            return ''
        return tail
    return ''


def classify_token(s):
    """Return ('INT', value_int) | ('FRAC', label_str) | ('METRO', label_str)
    | (None, None).

    INT   -- ASCII integer or Linear A integer codepoint (whole-number count)
    FRAC  -- Unicode fraction string like '¹⁄₂'
    METRO -- Linear A fraction/measure sign (A701 A, A707 J, etc.) -- these
             ARE the sub-unit metrograms; counted in same bucket as FRAC.
    """
    if not s:
        return None, None
    s = s.strip()
    if not s:
        return None, None
    # ASCII whole number
    m = re_int.fullmatch(s)
    if m:
        return 'INT', int(s)
    # Unicode fraction expression (e.g. '¹⁄₂', '³⁄₄', '¹⁄₅', '≈ ¹⁄₆', '≈')
    if re_unicode_frac.fullmatch(s):
        return 'FRAC', s
    # Single Linear A character
    if len(s) == 1:
        cp = ord(s)
        if cp in LINA_DIVIDER_CPS:
            return None, None
        # Linear A integer (whole-number) marker -- there isn't a distinct
        # block for the powers of 10 except the syllabic block. The signs
        # in U+10740..U+1077F are sub-unit fraction/measure signs.
        nm = linA_metro_name(cp)
        if nm:
            return 'METRO', nm
    # Mixed string starting with a Linear A metrogram codepoint
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        # Pick first metro sign letter we find
        for c in s:
            cp = ord(c)
            if cp in LINA_DIVIDER_CPS:
                continue
            lbl = linA_metro_name(cp)
            if lbl:
                return 'METRO', lbl
        return None, None
    return None, None


# ----------------------------------------------------------------------------
# Support / context classification
# ----------------------------------------------------------------------------

ADMIN_SUPPORTS = {
    'Tablet', 'Roundel', 'Nodule', 'Nodulus',
    'Sealing', 'Lames (short thin tablet)', '3-sided bar', '4-sided bar',
    'Label', 'Inked inscription',
}
LIBATION_SUPPORTS = {
    'Stone vessel', 'Clay vessel', 'Stone object',
    'Architecture', 'Loom weight', 'Triton', 'ivory object',
    'Metal object', 'Graffito',
}


def support_class(rec):
    sup = (rec.get('support') or '').strip()
    if sup in ADMIN_SUPPORTS:
        return 'ADMIN'
    if sup in LIBATION_SUPPORTS:
        return 'LIBATION'
    return 'OTHER'


# ----------------------------------------------------------------------------
# Per-inscription numeral extraction
# ----------------------------------------------------------------------------

def extract_numerals(rec):
    """Return a dict:
      {
        'has_numeral': bool,
        'whole_numbers': [int, ...],   # ASCII decimals
        'fractions':     [str, ...],   # Unicode fraction strings + LinA metros
        'fraction_labels': [str, ...], # canonical fraction labels (e.g. '1/2', 'J')
        'num_tokens': int,             # total numerical tokens (whole+frac)
      }"""
    tw = rec.get('transliteratedWords') or []
    whole = []
    fracs = []
    labels = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls, val = classify_token(s)
        if cls == 'INT':
            whole.append(val)
        elif cls == 'FRAC':
            fracs.append(val)
            labels.append(val)
        elif cls == 'METRO':
            fracs.append(val)
            labels.append(val)
    return {
        'has_numeral': bool(whole or fracs),
        'whole_numbers': whole,
        'fractions': fracs,
        'fraction_labels': labels,
        'num_tokens': len(whole) + len(fracs),
    }


# ----------------------------------------------------------------------------
# Statistical helpers (stdlib only)
# ----------------------------------------------------------------------------

def median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    if n % 2:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


def percentile(xs, p):
    if not xs:
        return None
    s = sorted(xs)
    k = (len(s) - 1) * p
    f = int(k)
    c = min(f + 1, len(s) - 1)
    if f == c:
        return s[f]
    return s[f] + (s[c] - s[f]) * (k - f)


def mean(xs):
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def chi_square(observed_a, observed_b):
    """Two-way chi-square contingency test on two count-dicts.

    observed_a, observed_b -- dict[label -> count] for the two groups.
    Returns (chi2, dof, p_approx).
    p_approx uses the Wilson-Hilferty cube-root normal approximation to
    the chi-square CDF, then 1 - Phi(z) for upper-tail.
    """
    cats = sorted(set(observed_a) | set(observed_b))
    a = [observed_a.get(c, 0) for c in cats]
    b = [observed_b.get(c, 0) for c in cats]
    Ra = sum(a)
    Rb = sum(b)
    if Ra == 0 or Rb == 0:
        return float('nan'), 0, float('nan')
    N = Ra + Rb
    chi2 = 0.0
    df_used = 0
    for cat, oa, ob in zip(cats, a, b):
        col = oa + ob
        if col == 0:
            continue
        df_used += 1
        ea = Ra * col / N
        eb = Rb * col / N
        if ea > 0:
            chi2 += (oa - ea) ** 2 / ea
        if eb > 0:
            chi2 += (ob - eb) ** 2 / eb
    dof = max(df_used - 1, 1)  # (rows-1)*(cols-1), rows=2
    # Wilson-Hilferty cube root: ((chi2/df)^(1/3) - (1 - 2/(9*df))) /
    #                              sqrt(2/(9*df))  ~ N(0,1)
    if dof <= 0:
        return chi2, dof, float('nan')
    h = 2.0 / (9.0 * dof)
    z = ((chi2 / dof) ** (1.0 / 3.0) - (1.0 - h)) / math.sqrt(h)
    # p = 1 - Phi(z)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, dof, p


# ----------------------------------------------------------------------------
# Site grouping
# ----------------------------------------------------------------------------

# Display order and grouping. Cultic = stone-vessel-dominant cult / sanctuary
# sites + Akrotiri.
ADMIN_CENTERS = ('Haghia Triada', 'Khania', 'Phaistos', 'Knossos', 'Malia',
                 'Petras', 'Arkhalkhori')
CULTIC_SITES  = ('Zakros', 'Iouktas', 'Syme', 'Palaikastro', 'Kophinas',
                 'Vrysinas', 'Psykhro', 'Apodoulou')
SPECIAL       = ('Thera',)  # Akrotiri -- volcanic-deposited Aegean outpost

ALL_DISPLAY = ADMIN_CENTERS + CULTIC_SITES + SPECIAL


# ----------------------------------------------------------------------------
# Main: load + aggregate
# ----------------------------------------------------------------------------

def main():
    with open(INSCR_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Per-site accumulator
    sites = collections.defaultdict(lambda: {
        'n':          0,
        'n_admin':    0,
        'n_lib':      0,
        'n_other':    0,
        'with_num':   0,
        'whole_nums': [],
        'frac_count': collections.Counter(),
        'num_per_insc': [],
        'frac_per_numeric': [],
        'numeric_inscs': 0,
        'inscs_with_frac': 0,
        'supports':   collections.Counter(),
    })

    # Also: cultic-vs-admin global pools
    pool_admin_centers = {
        'n': 0, 'with_num': 0, 'whole_nums': [], 'frac_count': collections.Counter(),
        'num_per_insc': [], 'numeric_inscs': 0, 'inscs_with_frac': 0,
    }
    pool_cultic = dict(pool_admin_centers)
    pool_cultic = {
        'n': 0, 'with_num': 0, 'whole_nums': [], 'frac_count': collections.Counter(),
        'num_per_insc': [], 'numeric_inscs': 0, 'inscs_with_frac': 0,
    }

    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        site = (rec.get('site') or '').strip() or '(unknown)'
        sup_cls = support_class(rec)
        nums = extract_numerals(rec)

        S = sites[site]
        S['n'] += 1
        S['supports'][rec.get('support', '')] += 1
        if sup_cls == 'ADMIN':
            S['n_admin'] += 1
        elif sup_cls == 'LIBATION':
            S['n_lib'] += 1
        else:
            S['n_other'] += 1

        S['num_per_insc'].append(nums['num_tokens'])
        if nums['has_numeral']:
            S['with_num'] += 1
            S['numeric_inscs'] += 1
            if nums['fractions']:
                S['inscs_with_frac'] += 1
                S['frac_per_numeric'].append(len(nums['fractions']))
        S['whole_nums'].extend(nums['whole_numbers'])
        for fl in nums['fraction_labels']:
            S['frac_count'][fl] += 1

        # Pools
        if site in ADMIN_CENTERS:
            pool = pool_admin_centers
        elif site in CULTIC_SITES + SPECIAL:
            pool = pool_cultic
        else:
            pool = None
        if pool is not None:
            pool['n'] += 1
            pool['num_per_insc'].append(nums['num_tokens'])
            if nums['has_numeral']:
                pool['with_num'] += 1
                pool['numeric_inscs'] += 1
                if nums['fractions']:
                    pool['inscs_with_frac'] += 1
            pool['whole_nums'].extend(nums['whole_numbers'])
            for fl in nums['fraction_labels']:
                pool['frac_count'][fl] += 1

    # ----------------------- Output -----------------------
    out = io.StringIO()
    pr = lambda *a, **kw: print(*a, file=out, **kw)

    pr("=" * 78)
    pr("R352 -- LinA Numeral / Fraction Distribution by Find-Spot")
    pr("=" * 78)
    pr()
    pr(f"Corpus: {INSCR_PATH}")
    pr(f"Inscriptions loaded: {len(data)}")
    pr(f"Distinct sites: {len(sites)}")
    pr()

    # --- per-site totals (n >= 5 only) ---
    pr("---- PER-SITE INSCRIPTION COUNTS (n>=5) ----")
    by_n = sorted(sites.items(), key=lambda kv: -kv[1]['n'])
    pr(f"  {'site':<25} {'N':>6} {'admin':>6} {'lib':>6} {'other':>5}")
    for site, S in by_n:
        if S['n'] < 5:
            continue
        pr(f"  {site:<25} {S['n']:>6} {S['n_admin']:>6} {S['n_lib']:>6} {S['n_other']:>5}")
    pr()

    # --- per-site profiles (n>=20) ---
    pr("=" * 78)
    pr("PER-SITE NUMERAL PROFILES  (sites with N>=20 inscriptions)")
    pr("=" * 78)
    pr()
    header = (f"  {'site':<22} {'N':>4}  {'%num':>5}  {'mean#/i':>7}  "
              f"{'frac%':>5}  {'med-wh':>7}  {'p90-wh':>7}")
    pr(header)
    pr("  " + "-" * (len(header) - 2))

    profile_rows = []
    for site, S in by_n:
        if S['n'] < 20:
            continue
        pct_num = 100.0 * S['with_num'] / S['n']
        mean_per = mean(S['num_per_insc'])
        frac_pct = (100.0 * S['inscs_with_frac'] / S['numeric_inscs']
                    if S['numeric_inscs'] else 0.0)
        med_w = median(S['whole_nums'])
        p90_w = percentile(S['whole_nums'], 0.90)
        pr(f"  {site:<22} {S['n']:>4}  {pct_num:>5.1f}  {mean_per:>7.2f}  "
           f"{frac_pct:>5.1f}  "
           f"{('-' if med_w is None else f'{med_w:>7.1f}')}  "
           f"{('-' if p90_w is None else f'{p90_w:>7.1f}')}")
        profile_rows.append((site, S, pct_num, mean_per, frac_pct, med_w, p90_w))
    pr()

    # Top-5 fractions per site
    pr("---- TOP 5 FRACTION LABELS PER SITE (n>=20) ----")
    for site, S, *_ in profile_rows:
        top = S['frac_count'].most_common(5)
        if top:
            pr(f"  {site:<22} : " +
               ', '.join(f"{lbl}({n})" for lbl, n in top))
        else:
            pr(f"  {site:<22} : (no fractions)")
    pr()

    # Whole-number magnitude distribution detail
    pr("---- WHOLE-NUMBER MAGNITUDE DISTRIBUTION (n>=20) ----")
    pr(f"  {'site':<22} {'N(wh)':>5} {'min':>5} {'q25':>6} "
       f"{'med':>6} {'q75':>6} {'p90':>7} {'p99':>7} {'max':>7}")
    for site, S, *_ in profile_rows:
        w = S['whole_nums']
        if not w:
            pr(f"  {site:<22} {'0':>5}  (no whole numbers)")
            continue
        pr(f"  {site:<22} {len(w):>5} {min(w):>5} {percentile(w,0.25):>6.1f} "
           f"{median(w):>6.1f} {percentile(w,0.75):>6.1f} "
           f"{percentile(w,0.90):>7.1f} {percentile(w,0.99):>7.1f} {max(w):>7}")
    pr()

    # ---- Chi-square tests (fraction profile) ----
    pr("=" * 78)
    pr("CHI-SQUARE TESTS -- fraction-profile (label counts) differences")
    pr("=" * 78)
    pr()
    def chi(siteA, siteB):
        A = sites.get(siteA, {}).get('frac_count', collections.Counter())
        B = sites.get(siteB, {}).get('frac_count', collections.Counter())
        chi2, dof, p = chi_square(A, B)
        pr(f"  {siteA} vs {siteB}:")
        pr(f"     fraction-label categories: A={len(A)}, B={len(B)}, "
           f"union={len(set(A) | set(B))}")
        pr(f"     totals: A={sum(A.values())}, B={sum(B.values())}")
        pr(f"     chi^2 = {chi2:.3f}   dof = {dof}   "
           f"p (Wilson-Hilferty) ~ {p:.4g}")
        # Tag significance
        if not math.isnan(p):
            if   p < 0.001: tag = '***'
            elif p < 0.01:  tag = '**'
            elif p < 0.05:  tag = '*'
            elif p < 0.10:  tag = '.'
            else:           tag = 'n.s.'
            pr(f"     verdict: {tag}")
        pr()
    chi('Haghia Triada', 'Khania')
    chi('Haghia Triada', 'Zakros')
    chi('Haghia Triada', 'Phaistos')
    chi('Khania', 'Zakros')
    chi('Haghia Triada', 'Knossos')
    chi('Khania', 'Phaistos')

    # ---- Numeral PRESENCE chi-square (binary has/lacks numeral) ----
    pr("---- ALSO: NUMERAL-PRESENCE chi-square (has-num vs no-num) ----")
    def chi_pres(siteA, siteB):
        A = sites.get(siteA, {})
        B = sites.get(siteB, {})
        if not A or not B:
            return
        oa = {'yes': A['with_num'], 'no': A['n'] - A['with_num']}
        ob = {'yes': B['with_num'], 'no': B['n'] - B['with_num']}
        chi2, dof, p = chi_square(oa, ob)
        pr(f"  {siteA} ({A['with_num']}/{A['n']} = "
           f"{100.0*A['with_num']/A['n']:.1f}%) vs "
           f"{siteB} ({B['with_num']}/{B['n']} = "
           f"{100.0*B['with_num']/B['n']:.1f}%): "
           f"chi^2={chi2:.3f} dof={dof} p~{p:.4g}")
    chi_pres('Haghia Triada', 'Khania')
    chi_pres('Haghia Triada', 'Zakros')
    chi_pres('Haghia Triada', 'Phaistos')
    chi_pres('Khania', 'Zakros')
    chi_pres('Haghia Triada', 'Iouktas')
    chi_pres('Haghia Triada', 'Thera')
    pr()

    # ---- CULTIC vs ADMIN pool comparison ----
    pr("=" * 78)
    pr("CULTIC vs ADMIN -- pooled comparison")
    pr("=" * 78)
    pr()
    pr(f"  ADMIN  centers pooled: {', '.join(ADMIN_CENTERS)}")
    pr(f"  CULTIC sites pooled:   {', '.join(CULTIC_SITES + SPECIAL)}")
    pr()
    A = pool_admin_centers
    C = pool_cultic
    for name, P in (('ADMIN pool', A), ('CULTIC pool', C)):
        if P['n'] == 0:
            pr(f"  {name}: 0 inscriptions")
            continue
        pct_num = 100.0 * P['with_num'] / P['n']
        mean_per = mean(P['num_per_insc'])
        frac_pct = (100.0 * P['inscs_with_frac'] / P['numeric_inscs']
                    if P['numeric_inscs'] else 0.0)
        med_w = median(P['whole_nums'])
        p90_w = percentile(P['whole_nums'], 0.90)
        pr(f"  {name:<14}: N={P['n']:5d}  %num={pct_num:5.1f}  "
           f"mean#/i={mean_per:5.2f}  frac%={frac_pct:5.1f}  "
           f"med-wh={('-' if med_w is None else f'{med_w:.1f}'):>8}  "
           f"p90-wh={('-' if p90_w is None else f'{p90_w:.1f}'):>8}")
    pr()
    # Numeral-presence test admin vs cultic
    oa = {'yes': A['with_num'], 'no': A['n'] - A['with_num']}
    ob = {'yes': C['with_num'], 'no': C['n'] - C['with_num']}
    chi2, dof, p = chi_square(oa, ob)
    pr(f"  CHI^2 (numeral presence)  admin-vs-cultic: chi^2={chi2:.3f} "
       f"dof={dof} p~{p:.4g}")
    # Fraction-label profile chi-square admin vs cultic
    chi2f, doff, pf = chi_square(A['frac_count'], C['frac_count'])
    pr(f"  CHI^2 (fraction profile)  admin-vs-cultic: chi^2={chi2f:.3f} "
       f"dof={doff} p~{pf:.4g}")
    pr()
    pr("  CULTIC top fraction labels:")
    for lbl, n in C['frac_count'].most_common(10):
        pr(f"     {n:4d}  {lbl!r}")
    pr("  ADMIN  top fraction labels:")
    for lbl, n in A['frac_count'].most_common(10):
        pr(f"     {n:4d}  {lbl!r}")
    pr()

    # ---- Per-cultic-site detail (sites with N>=10) ----
    pr("---- CULTIC SITES DETAIL (each with N>=10 inscriptions) ----")
    pr(f"  {'site':<22} {'N':>4}  {'%num':>5}  "
       f"{'mean#/i':>7}  {'frac%':>5}  examples")
    for site in CULTIC_SITES + SPECIAL:
        S = sites.get(site)
        if S is None or S['n'] < 10:
            continue
        pct_num = 100.0 * S['with_num'] / S['n']
        mean_per = mean(S['num_per_insc'])
        frac_pct = (100.0 * S['inscs_with_frac'] / S['numeric_inscs']
                    if S['numeric_inscs'] else 0.0)
        top = ', '.join(f"{l}({n})" for l, n in S['frac_count'].most_common(3))
        pr(f"  {site:<22} {S['n']:>4}  {pct_num:>5.1f}  {mean_per:>7.2f}  "
           f"{frac_pct:>5.1f}  {top or '(no fractions)'}")
    pr()

    # ---- Scribal-tradition signatures (notable Top-1 fractions per site) ----
    pr("---- SCRIBAL-TRADITION FRACTION SIGNATURES (top-1 label per site) ----")
    for site, S in by_n:
        if S['n'] < 20:
            continue
        top = S['frac_count'].most_common(1)
        if not top:
            pr(f"  {site:<22} : (no fractions)")
            continue
        lbl, n = top[0]
        share = 100.0 * n / sum(S['frac_count'].values())
        pr(f"  {site:<22} : top label = {lbl!r}  "
           f"({n}/{sum(S['frac_count'].values())} = {share:.1f}%)")
    pr()

    # ---- Final output ----
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write(out.getvalue())
    sys.stdout.write(out.getvalue())


if __name__ == '__main__':
    main()
