#!/usr/bin/env python3
"""
R348 -- LinA SIGN-LEVEL POSITIONAL FREQUENCY ANALYSIS
======================================================

Goal
----
For every syllabographic LinA token of length >= 2 signs, compute, per
AB-sign, the frequency of occurrence in INITIAL / MEDIAL / FINAL position.
Identify signs with strong positional bias -- these are candidate prefixes
(initial-biased) or suffixes (final-biased), independent of any prior
morpheme proposals.

This is an EMPIRICAL, sign-level test that COMPLEMENTS R338's
suffix-based morpheme analysis (which works on multi-sign substrings).
R348 reduces resolution to a single AB-sign and asks: corpus-wide,
which signs prefer which position?

If R338's -TE allative is real, we expect TE to be strongly final-biased
at the SIGN level. If R342's A-JE / -JE Theran cult-suffix pattern is
real, we expect JE to be final-biased.

Method
------
1. Load full LinA inscriptions corpus; identify all TOKENs (syllabographic
   multi-sign forms via R340 token classifier).
2. For each token of length N >= 2, mark each constituent AB-sign as
   INITIAL (i=0), FINAL (i=N-1), or MEDIAL (0 < i < N-1).
   Each token-occurrence contributes one count per sign per position.
3. Aggregate per-sign totals corpus-wide; compute P_init, P_medial,
   P_final.
4. Flag signs with #total >= 10 AND any position rate >= 0.70.
5. Chi-square goodness-of-fit (stdlib only) of each sign's position
   distribution against the corpus-wide background distribution
   (3 categories => df=2). Bonferroni-correct over the number of
   tested signs (#total>=10).
6. Cross-check against R338 morpheme set (-TE,-TI,-NE,-ME,-RO,-SE) and
   R342 -(J)E cult morphology (JE).
7. Output a single results .txt with all tables + a one-paragraph
   verdict.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import json
import re
import math
import sys
import io
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r348_lina_positional_frequency_results.txt"

# =====================================================================
# 1.  TOKEN CLASSIFICATION (re-used from R340)
# =====================================================================
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')


TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'A-NA-TI-*301-WA-JA',
    '*301-WA',
    '*28B-NU-MA-RE',
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith('*'):
        return True
    if '+' in s:
        return True
    if re.search(r'\*\d', s):
        return True
    if 'AROM' in s and '-' in s:
        return True
    return False


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if '-' in s:
        parts = s.split('-')
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s):
    if s in SEP_CHARS:
        return 'SEP'
    if not s.strip() or s == 'None':
        return 'SEP'
    if re_int.fullmatch(s):
        return 'INT'
    if re_frac_only.fullmatch(s):
        return 'FRAC'
    if s.startswith('≈'):
        return 'FRAC'
    if is_linA_number_char(s):
        return 'INT'
    if is_logogram(s):
        return 'LOGO'
    if looks_like_token(s):
        return 'TOKEN'
    return 'OTHER'


def token_signs(token: str) -> list[str]:
    """Decompose a TOKEN string (e.g. 'JA-SA-SA-RA-ME') into its constituent
    AB-sign components. Whitelisted mixed-form tokens (containing '*301'
    etc.) are skipped because the asterisked element is not an AB-sign."""
    if token in TOKEN_WHITELIST_WITH_ASTERISK:
        return []
    if '-' in token:
        return token.split('-')
    return [token]


# =====================================================================
# 2.  LOAD CORPUS
# =====================================================================
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Collect every TOKEN occurrence from every inscription.
all_token_occurrences: list[str] = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        if classify_entry(s) == 'TOKEN':
            all_token_occurrences.append(s)

# Filter to tokens of length >= 2 signs.
multi_sign_tokens = [t for t in all_token_occurrences
                     if len(token_signs(t)) >= 2]


# =====================================================================
# 3.  POSITIONAL COUNTS
# =====================================================================
# For each sign s, count occurrences in INITIAL / MEDIAL / FINAL position.
pos_counts: dict[str, dict[str, int]] = defaultdict(
    lambda: {'INITIAL': 0, 'MEDIAL': 0, 'FINAL': 0})

for tok in multi_sign_tokens:
    signs = token_signs(tok)
    n = len(signs)
    if n < 2:
        continue
    for i, s in enumerate(signs):
        if i == 0:
            pos_counts[s]['INITIAL'] += 1
        elif i == n - 1:
            pos_counts[s]['FINAL'] += 1
        else:
            pos_counts[s]['MEDIAL'] += 1


# =====================================================================
# 4.  BACKGROUND DISTRIBUTION (CORPUS-WIDE)
# =====================================================================
bg_init = sum(c['INITIAL'] for c in pos_counts.values())
bg_med = sum(c['MEDIAL'] for c in pos_counts.values())
bg_fin = sum(c['FINAL'] for c in pos_counts.values())
bg_total = bg_init + bg_med + bg_fin

p_bg_init = bg_init / bg_total if bg_total else 0.0
p_bg_med = bg_med / bg_total if bg_total else 0.0
p_bg_fin = bg_fin / bg_total if bg_total else 0.0


def per_sign_rates(sign: str):
    c = pos_counts[sign]
    tot = c['INITIAL'] + c['MEDIAL'] + c['FINAL']
    if tot == 0:
        return (0.0, 0.0, 0.0, 0)
    return (c['INITIAL'] / tot, c['MEDIAL'] / tot, c['FINAL'] / tot, tot)


# =====================================================================
# 5.  STDLIB CHI-SQUARE GOODNESS-OF-FIT P-VALUE
# =====================================================================
# Chi-square with df=2.  Upper-tail p-value via the regularized upper
# incomplete gamma function Q(a, x).  For df=k, the survival function is
#   P(X^2 >= x) = Q(k/2, x/2).
# We implement Q(a,x) via series for x <= a+1 and continued fraction for
# x > a+1, as in Numerical Recipes.  Pure stdlib (uses math.lgamma).
def gammp_q(a: float, x: float, eps: float = 1.0e-12, itmax: int = 1000) -> float:
    """Regularized upper incomplete gamma Q(a, x) = Gamma(a,x) / Gamma(a)."""
    if x < 0 or a <= 0:
        return float('nan')
    if x == 0:
        return 1.0
    if x < a + 1.0:
        # series for P, then return 1-P
        ap = a
        sum_ = 1.0 / a
        term = sum_
        for _ in range(itmax):
            ap += 1.0
            term *= x / ap
            sum_ += term
            if abs(term) < abs(sum_) * eps:
                break
        p = sum_ * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return 1.0 - p
    else:
        # continued fraction for Q
        b = x + 1.0 - a
        c0 = 1.0 / 1e-300
        d = 1.0 / b
        h = d
        for i in range(1, itmax + 1):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < 1e-300:
                d = 1e-300
            c0 = b + an / c0
            if abs(c0) < 1e-300:
                c0 = 1e-300
            d = 1.0 / d
            delta = d * c0
            h *= delta
            if abs(delta - 1.0) < eps:
                break
        return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi_square_pvalue(observed: list[int],
                      expected: list[float]) -> tuple[float, float]:
    """Return (chi2_stat, p_value) for the goodness-of-fit test.
    df = len(observed) - 1."""
    chi2 = 0.0
    for o, e in zip(observed, expected):
        if e > 0:
            chi2 += (o - e) ** 2 / e
    df = len(observed) - 1
    p = gammp_q(df / 2.0, chi2 / 2.0)
    return (chi2, p)


# =====================================================================
# 6.  ANALYSIS
# =====================================================================
# Get all signs with >=10 total positional occurrences (the testable set)
signs_all = list(pos_counts.keys())
signs_n10 = [s for s in signs_all
             if (pos_counts[s]['INITIAL'] + pos_counts[s]['MEDIAL']
                 + pos_counts[s]['FINAL']) >= 10]

# Build per-sign profiles
profiles = []
for s in signs_all:
    p_i, p_m, p_f, tot = per_sign_rates(s)
    if tot == 0:
        continue
    profiles.append({
        'sign': s, 'tot': tot,
        'init': pos_counts[s]['INITIAL'],
        'med':  pos_counts[s]['MEDIAL'],
        'fin':  pos_counts[s]['FINAL'],
        'p_init': p_i, 'p_med': p_m, 'p_fin': p_f,
    })

# Sort by total
profiles_by_total = sorted(profiles, key=lambda r: -r['tot'])

# Strong-X sets (>=70% rate AND >=10 total occurrences)
strong_init  = [r for r in profiles if r['tot'] >= 10 and r['p_init'] >= 0.70]
strong_final = [r for r in profiles if r['tot'] >= 10 and r['p_fin']  >= 0.70]
strong_med   = [r for r in profiles if r['tot'] >= 10 and r['p_med']  >= 0.70]

# Top 20 by strongest INITIAL share (with tot>=10)
top_init = sorted(
    [r for r in profiles if r['tot'] >= 10],
    key=lambda r: (-r['p_init'], -r['tot'])
)[:20]
top_final = sorted(
    [r for r in profiles if r['tot'] >= 10],
    key=lambda r: (-r['p_fin'], -r['tot'])
)[:20]
top_med = sorted(
    [r for r in profiles if r['tot'] >= 10],
    key=lambda r: (-r['p_med'], -r['tot'])
)[:20]

# Chi-square test per sign (vs background)
chi_results = []
for s in signs_n10:
    c = pos_counts[s]
    obs = [c['INITIAL'], c['MEDIAL'], c['FINAL']]
    tot = sum(obs)
    exp = [tot * p_bg_init, tot * p_bg_med, tot * p_bg_fin]
    chi2, p = chi_square_pvalue(obs, exp)
    chi_results.append({'sign': s, 'tot': tot, 'obs': obs,
                        'exp': exp, 'chi2': chi2, 'p': p,
                        'p_init': obs[0]/tot if tot else 0.0,
                        'p_med':  obs[1]/tot if tot else 0.0,
                        'p_fin':  obs[2]/tot if tot else 0.0})

# Bonferroni correction at family-wise alpha = 0.01
m = len(chi_results)
bonf_threshold = 0.01 / max(m, 1)
chi_sig = sorted(
    [r for r in chi_results if r['p'] < bonf_threshold],
    key=lambda r: r['p']
)


# =====================================================================
# 7.  R338 GRAMMATICAL MORPHEME CROSS-REFERENCE
# =====================================================================
# R338 set:  -TE (TIER-1 allative); TIER-2 -TI / -NE / -ME / -RO / -SE
R338_TIER1_FINAL = {'TE'}
R338_TIER2_FINAL = {'TI', 'NE', 'ME', 'RO', 'SE'}

# R342 -(J)E cult morpheme set:  A-JE, A-RE, A-TA-NA-JE, A-RE-SA-NA
# At the single-AB-sign level we test "JE" and "E" if present, plus
# the prior R338 candidates.
R342_THERAN_FINAL = {'JE'}


def lookup_profile(sign: str):
    for r in profiles:
        if r['sign'] == sign:
            return r
    return None


def lookup_chi(sign: str):
    for r in chi_results:
        if r['sign'] == sign:
            return r
    return None


# =====================================================================
# 8.  OUTPUT
# =====================================================================
lines = []
def w(s=""):
    lines.append(s)

w("=" * 72)
w("R348 -- LinA SIGN-LEVEL POSITIONAL FREQUENCY ANALYSIS")
w("=" * 72)
w()
w("Method:")
w("  For each TOKEN of length N >= 2, count constituent AB-signs by")
w("  position (INITIAL = i==0, FINAL = i==N-1, else MEDIAL).  Per-sign")
w("  rates computed corpus-wide.  Chi-square goodness-of-fit against the")
w("  corpus background positional distribution (df=2), with Bonferroni")
w("  correction over all tested signs.")
w()
w("Headline metrics")
w("-" * 72)
w(f"  Total token occurrences (any length)  : {len(all_token_occurrences)}")
w(f"  Token occurrences with N>=2 signs     : {len(multi_sign_tokens)}")
w(f"  Distinct AB-signs observed            : {len(pos_counts)}")
w(f"  Distinct AB-signs with #tot>=10       : {len(signs_n10)}")
w()
w("Corpus background positional distribution:")
w(f"  INITIAL  : {bg_init:6d}   ({p_bg_init*100:5.2f}%)")
w(f"  MEDIAL   : {bg_med:6d}   ({p_bg_med*100:5.2f}%)")
w(f"  FINAL    : {bg_fin:6d}   ({p_bg_fin*100:5.2f}%)")
w(f"  TOTAL    : {bg_total:6d}")
w()
w("Bonferroni threshold for chi-square (family alpha=0.01):")
w(f"  m = {m} tests --> threshold p < {bonf_threshold:.3e}")
w()


def tbl_header():
    w(f"  {'sign':<6} {'#tot':>5} {'#init':>6} {'#med':>5} {'#fin':>5}  "
      f"{'P_init':>7} {'P_med':>7} {'P_fin':>7}")
    w("  " + "-" * 64)


def tbl_row(r):
    w(f"  {r['sign']:<6} {r['tot']:>5} "
      f"{r.get('init', r.get('obs', [0])[0]):>6} "
      f"{r.get('med',  r.get('obs', [0,0])[1]):>5} "
      f"{r.get('fin',  r.get('obs', [0,0,0])[2]):>5}  "
      f"{r['p_init']*100:>6.2f}% {r['p_med']*100:>6.2f}% {r['p_fin']*100:>6.2f}%")


# ---- TOP 20 strongest FINAL --------------------------------------
w("=" * 72)
w("TOP 20 STRONGEST-FINAL SIGNS  (candidate suffix elements)")
w("=" * 72)
w(f"  background P_final = {p_bg_fin*100:.2f}%   (signs with #tot>=10)")
w()
tbl_header()
for r in top_final:
    tbl_row(r)
w()

# ---- TOP 20 strongest INITIAL ------------------------------------
w("=" * 72)
w("TOP 20 STRONGEST-INITIAL SIGNS  (candidate prefix / word-class markers)")
w("=" * 72)
w(f"  background P_initial = {p_bg_init*100:.2f}%   (signs with #tot>=10)")
w()
tbl_header()
for r in top_init:
    tbl_row(r)
w()

# ---- TOP 20 strongest MEDIAL ------------------------------------
w("=" * 72)
w("TOP 20 STRONGEST-MEDIAL SIGNS  (interior-biased; possible stem signs)")
w("=" * 72)
w(f"  background P_medial = {p_bg_med*100:.2f}%   (signs with #tot>=10)")
w()
tbl_header()
for r in top_med:
    tbl_row(r)
w()

# ---- Strong-X enumerations ---------------------------------------
w("=" * 72)
w("STRONG POSITIONAL BIAS (>=70% of occurrences, #tot >= 10)")
w("=" * 72)
w()
w(f"Strong INITIAL ({len(strong_init)} signs):")
for r in sorted(strong_init, key=lambda r: -r['p_init']):
    w(f"  {r['sign']:<6}  P_init={r['p_init']*100:5.2f}%  "
      f"(#init={r['init']}, #med={r['med']}, #fin={r['fin']}, "
      f"#tot={r['tot']})")
if not strong_init:
    w("  (none)")
w()
w(f"Strong FINAL ({len(strong_final)} signs):")
for r in sorted(strong_final, key=lambda r: -r['p_fin']):
    w(f"  {r['sign']:<6}  P_fin ={r['p_fin']*100:5.2f}%  "
      f"(#init={r['init']}, #med={r['med']}, #fin={r['fin']}, "
      f"#tot={r['tot']})")
if not strong_final:
    w("  (none)")
w()
w(f"Strong MEDIAL ({len(strong_med)} signs):")
for r in sorted(strong_med, key=lambda r: -r['p_med']):
    w(f"  {r['sign']:<6}  P_med ={r['p_med']*100:5.2f}%  "
      f"(#init={r['init']}, #med={r['med']}, #fin={r['fin']}, "
      f"#tot={r['tot']})")
if not strong_med:
    w("  (none)")
w()

# ---- Chi-square significant signs --------------------------------
w("=" * 72)
w("CHI-SQUARE SIGNIFICANT SIGNS  (Bonferroni-corrected p < 0.01)")
w("=" * 72)
w(f"  Background dist (INI/MED/FIN) = "
  f"({p_bg_init*100:.2f}%, {p_bg_med*100:.2f}%, {p_bg_fin*100:.2f}%)")
w(f"  Bonferroni threshold p < {bonf_threshold:.3e}  "
  f"(m={m} tested signs)")
w()
w(f"  {'sign':<6} {'#tot':>5} {'P_init':>7} {'P_med':>7} {'P_fin':>7}  "
  f"{'chi2':>8} {'p':>11} {'dominant':>10}")
w("  " + "-" * 72)
for r in chi_sig:
    p_i, p_m, p_f = r['p_init'], r['p_med'], r['p_fin']
    dom = max(('I', p_i), ('M', p_m), ('F', p_f), key=lambda kv: kv[1])
    dom_label = {'I':'INITIAL','M':'MEDIAL','F':'FINAL'}[dom[0]]
    w(f"  {r['sign']:<6} {r['tot']:>5} "
      f"{p_i*100:>6.2f}% {p_m*100:>6.2f}% {p_f*100:>6.2f}%  "
      f"{r['chi2']:>8.2f} {r['p']:>11.3e}  {dom_label:>10}")
w(f"  ({len(chi_sig)} signs significant at Bonferroni-corrected alpha=0.01)")
w()

# ---- R338 GRAMMATICAL MORPHEME CROSS-REFERENCE --------------------
w("=" * 72)
w("R338 GRAMMATICAL MORPHEME CROSS-REFERENCE")
w("=" * 72)
w()
w("R338 proposed grammatical suffix set:")
w(f"  TIER-1:  -TE (allative)")
w(f"  TIER-2:  -TI / -NE / -ME / -RO / -SE")
w()
w("R348 INDEPENDENT TEST: does each sign show final-bias at the AB-sign level?")
w()
w(f"  {'sign':<6} {'tier':<6} {'#tot':>5} {'P_init':>7} {'P_med':>7} "
  f"{'P_fin':>7}  {'bg_fin':>7}  {'p':>11}  {'verdict':<14}")
w("  " + "-" * 76)


def verdict_for(sign: str, bg_p_fin: float) -> tuple[str, str]:
    """Return (tier_label_for_R348, semantic verdict)."""
    prof = lookup_profile(sign)
    chi = lookup_chi(sign)
    if prof is None:
        return ('n/a', 'NOT ATTESTED')
    if prof['tot'] < 10:
        return ('n/a', f"#tot={prof['tot']} <10 (untestable)")
    p_f = prof['p_fin']
    excess = p_f - bg_p_fin
    sig = (chi is not None) and (chi['p'] < bonf_threshold)
    if p_f >= 0.70 and sig:
        return ('TIER1', 'CORROBORATED [final-biased, sig]')
    if p_f >= 0.55 and sig and excess > 0.10:
        return ('TIER2', 'SUPPORTED [final-biased, sig]')
    if p_f >= 0.45 and excess > 0.05:
        return ('TIER3', 'MILD support')
    return ('NONE',  'NOT corroborated')


# TIER-1
for sign in sorted(R338_TIER1_FINAL):
    prof = lookup_profile(sign)
    chi  = lookup_chi(sign)
    tier_lbl, verdict = verdict_for(sign, p_bg_fin)
    if prof is None:
        w(f"  {sign:<6} {'TIER1':<6} {'-':>5} {'-':>7} {'-':>7} {'-':>7}  "
          f"{p_bg_fin*100:6.2f}%  {'-':>11}  NOT ATTESTED")
        continue
    p_str = f"{chi['p']:.3e}" if chi else 'n/a'
    w(f"  {sign:<6} {'TIER1':<6} {prof['tot']:>5} "
      f"{prof['p_init']*100:>6.2f}% {prof['p_med']*100:>6.2f}% "
      f"{prof['p_fin']*100:>6.2f}%  {p_bg_fin*100:>6.2f}%  "
      f"{p_str:>11}  {verdict}")

# TIER-2
for sign in sorted(R338_TIER2_FINAL):
    prof = lookup_profile(sign)
    chi  = lookup_chi(sign)
    tier_lbl, verdict = verdict_for(sign, p_bg_fin)
    if prof is None:
        w(f"  {sign:<6} {'TIER2':<6} {'-':>5} {'-':>7} {'-':>7} {'-':>7}  "
          f"{p_bg_fin*100:6.2f}%  {'-':>11}  NOT ATTESTED")
        continue
    p_str = f"{chi['p']:.3e}" if chi else 'n/a'
    w(f"  {sign:<6} {'TIER2':<6} {prof['tot']:>5} "
      f"{prof['p_init']*100:>6.2f}% {prof['p_med']*100:>6.2f}% "
      f"{prof['p_fin']*100:>6.2f}%  {p_bg_fin*100:>6.2f}%  "
      f"{p_str:>11}  {verdict}")
w()

# ---- R342 -(J)E Theran cult morphology check ----------------------
w("=" * 72)
w("R342 THERAN CULT-MORPHEMES -(J)E CROSS-REFERENCE")
w("=" * 72)
w()
w("R342 proposed Theran cult suffix family: -(J)E in A-JE, A-RE, "
  "A-TA-NA-JE, A-RE-SA-NA.")
w("R348 INDEPENDENT TEST:  is JE final-biased corpus-wide?")
w()
for sign in sorted(R342_THERAN_FINAL):
    prof = lookup_profile(sign)
    chi  = lookup_chi(sign)
    tier_lbl, verdict = verdict_for(sign, p_bg_fin)
    if prof is None:
        w(f"  {sign:<6} NOT ATTESTED")
        continue
    p_str = f"{chi['p']:.3e}" if chi else 'n/a'
    w(f"  {sign:<6}  #tot={prof['tot']}  "
      f"P_init={prof['p_init']*100:5.2f}%  "
      f"P_med={prof['p_med']*100:5.2f}%  "
      f"P_fin={prof['p_fin']*100:5.2f}%  "
      f"(bg_fin={p_bg_fin*100:.2f}%)   "
      f"chi-p={p_str}   verdict={verdict}")
w()

# ---- Final-biased "discovery" set --------------------------------
# Signs with #tot>=10, P_fin >= 0.55, and chi-square significant.
# Cross-reference whether they were already in the R338 or R342 sets.
all_known_final = R338_TIER1_FINAL | R338_TIER2_FINAL | R342_THERAN_FINAL
final_biased_discovery = []
for r in chi_results:
    if r['p_fin'] >= 0.55 and r['p'] < bonf_threshold:
        already_known = r['sign'] in all_known_final
        final_biased_discovery.append((r, already_known))
final_biased_discovery.sort(key=lambda kv: -kv[0]['p_fin'])

w("=" * 72)
w("CORPUS-WIDE FINAL-BIASED CANDIDATES (P_fin>=0.55, Bonferroni-sig)")
w("=" * 72)
w(f"  (signs above background P_fin={p_bg_fin*100:.2f}%, chi-square sig)")
w()
w(f"  {'sign':<6} {'#tot':>5} {'P_fin':>7} {'known?':<8} {'note'}")
w("  " + "-" * 60)
for r, known in final_biased_discovery:
    label = ('R338-T1' if r['sign'] in R338_TIER1_FINAL
             else 'R338-T2' if r['sign'] in R338_TIER2_FINAL
             else 'R342' if r['sign'] in R342_THERAN_FINAL
             else 'NEW')
    note = ''
    if label == 'NEW':
        note = '<-- new candidate suffix sign'
    w(f"  {r['sign']:<6} {r['tot']:>5} {r['p_fin']*100:>6.2f}%  "
      f"{label:<8} {note}")
w()

# ---- Corpus-wide initial-biased discovery ------------------------
initial_biased_discovery = []
for r in chi_results:
    if r['p_init'] >= 0.55 and r['p'] < bonf_threshold:
        initial_biased_discovery.append(r)
initial_biased_discovery.sort(key=lambda r: -r['p_init'])

w("=" * 72)
w("CORPUS-WIDE INITIAL-BIASED CANDIDATES (P_init>=0.55, Bonferroni-sig)")
w("=" * 72)
w(f"  (signs above background P_init={p_bg_init*100:.2f}%, chi-square sig)")
w()
w(f"  {'sign':<6} {'#tot':>5} {'P_init':>7}")
w("  " + "-" * 40)
for r in initial_biased_discovery:
    w(f"  {r['sign']:<6} {r['tot']:>5} {r['p_init']*100:>6.2f}%")
w()


# ---- VERDICT ------------------------------------------------------
w("=" * 72)
w("VERDICT")
w("=" * 72)
w()

# Build the verdict programmatically based on the evidence.
TE_prof = lookup_profile('TE')
JE_prof = lookup_profile('JE')
te_chi = lookup_chi('TE')
je_chi = lookup_chi('JE')

# R338 corroboration tally
r338_corroborated = 0
r338_total = 0
r338_details = []
for sign in (R338_TIER1_FINAL | R338_TIER2_FINAL):
    prof = lookup_profile(sign)
    chi  = lookup_chi(sign)
    if prof is None or prof['tot'] < 10:
        continue
    r338_total += 1
    final_bias = prof['p_fin'] >= 0.55 and chi and chi['p'] < bonf_threshold
    if final_bias:
        r338_corroborated += 1
        r338_details.append(
            f"{sign} (P_fin={prof['p_fin']*100:.1f}%, p={chi['p']:.2e})")

# New (not-yet-claimed) final-biased candidates
new_final = [r for (r, known) in final_biased_discovery if not known]

verdict_lines = []
verdict_lines.append(
    "R348 performs an INDEPENDENT, sign-level statistical test of LinA")
verdict_lines.append(
    "positional bias.  Headline findings:")

if TE_prof and te_chi:
    te_verdict = ("CORROBORATED" if TE_prof['p_fin'] >= 0.55
                                    and te_chi['p'] < bonf_threshold
                  else "NOT corroborated")
    verdict_lines.append(
        f"  - R338 -TE allative (TIER-1):  P_fin={TE_prof['p_fin']*100:.1f}% "
        f"(bg={p_bg_fin*100:.1f}%), chi-p={te_chi['p']:.2e} ; {te_verdict}.")
else:
    verdict_lines.append("  - R338 -TE allative:  insufficient data.")

if JE_prof and je_chi:
    je_verdict = ("CORROBORATED" if JE_prof['p_fin'] >= 0.55
                                    and je_chi['p'] < bonf_threshold
                  else "NOT corroborated")
    verdict_lines.append(
        f"  - R342 -JE cult suffix     :  P_fin={JE_prof['p_fin']*100:.1f}% "
        f"(bg={p_bg_fin*100:.1f}%), chi-p={je_chi['p']:.2e} ; {je_verdict}.")
elif JE_prof:
    verdict_lines.append(
        f"  - R342 -JE cult suffix     :  P_fin={JE_prof['p_fin']*100:.1f}% "
        f"(#tot={JE_prof['tot']}), too few obs for sig test.")
else:
    verdict_lines.append("  - R342 -JE cult suffix     :  not attested.")

verdict_lines.append(
    f"  - R338 set overall: {r338_corroborated}/{r338_total} TIER-1/2 "
    f"morphemes show significant final-bias at sign level.")
if r338_details:
    verdict_lines.append(
        "    Corroborated: " + ', '.join(r338_details))

if new_final:
    verdict_lines.append(
        f"  - {len(new_final)} additional final-biased AB-signs emerge "
        f"that are NOT in R338/R342:")
    for r in new_final[:8]:
        verdict_lines.append(
            f"      {r['sign']}  P_fin={r['p_fin']*100:.1f}%, "
            f"#tot={r['tot']} - TIER-3 candidate suffix")
else:
    verdict_lines.append(
        "  - No additional novel final-biased AB-signs above the threshold.")

verdict_lines.append("")
verdict_lines.append(
    "Tier-tagging:  R348 only confirms POSITIONAL bias, not semantic content.")
verdict_lines.append(
    "Significant final-bias is a NECESSARY but not SUFFICIENT condition for")
verdict_lines.append(
    "grammatical-suffix status.  R338's specific morpheme claims (allative,")
verdict_lines.append(
    "locative, etc.) remain TIER-1/2 based on broader R338 evidence; R348")
verdict_lines.append(
    "adds INDEPENDENT statistical CORROBORATION at the sign level.")

for line in verdict_lines:
    w("  " + line)

w()
w("=" * 72)
w("END OF R348 RESULTS")
w("=" * 72)


# ----- WRITE -------------------------------------------------------
out_text = "\n".join(lines) + "\n"
OUT_PATH.write_text(out_text, encoding='utf-8')

print(out_text)
print(f"[OK] wrote {OUT_PATH}")
