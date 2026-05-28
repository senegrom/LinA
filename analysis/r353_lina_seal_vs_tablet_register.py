#!/usr/bin/env python3
"""
R353 -- LinA SUPPORT-TYPE REGISTER PARTITION: SEAL vs TABLET vs DEDICATORY
============================================================================

Goal
----
Test whether LinA syllabographic tokens partition by SUPPORT TYPE into
distinct lexical registers:

  TABLET-EXCLUSIVE     -> economic / admin / accounting lexicon
  SEAL-EXCLUSIVE       -> PN / title / formulaic dedications
  DEDICATORY-EXCLUSIVE -> cult / votive / theonym / formulaic
  CROSS-REGISTER       -> common nouns, common syllabographic readings

Categorization (LinA corpus has no "Seal/Signet" label; what we call
"SEAL" maps to clay impression artifacts produced by seal stamps:
Nodule + Sealing. See R331/R342 cult cross-reference at the bottom).

  TABLET     : Tablet, Lames (short thin tablet), 3-sided bar, 4-sided bar
  SEAL       : Nodule, Sealing
  DEDICATORY : Stone vessel, Stone object, Clay vessel, clay vessel,
               Architecture, Triton, Loom weight, ivory object,
               Metal object, Inked inscription, Graffito, Label
  NODULE     : Roundel    (admin counting tags -- accounting class)
  OTHER      : (anything else / missing)

Method
------
1. Load the LinA corpus from data/lineara.xyz/inscriptions.json
2. For every syllabographic token (>= 2 attestations), classify each
   inscription it occurs on by the support map above.
3. Compute exclusivity per token.
4. Report seal-exclusive, dedicatory-exclusive, tablet-exclusive,
   cross-register sets.
5. Cross-reference with R331 (Dikte), R340 (libation closing),
   R342 (Akrotiri -(J)E).
6. Chi-square test for register-bias against background.

Stdlib only.  Python 3.14.

Sources cited
-------------
R331  = LinA theonym translation candidate deep-dive
R337  = LinA logogram pictographic candidates
R340  = LinA token co-occurrence pattern mining
R342  = Akrotiri (Theran) specific LinA token differential
R344  = systematic compound morpheme parsing of all multi-stem LinA tokens
"""

from __future__ import annotations

import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r353_lina_seal_vs_tablet_register_results.txt"

# =====================================================================
# 1.  TOKEN CLASSIFICATION  (mirrors R340)
# =====================================================================
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾')
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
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


# =====================================================================
# 2.  SUPPORT-CATEGORY MAP
# =====================================================================
TABLET_SUPPORTS = {
    'Tablet', 'Lames (short thin tablet)', '3-sided bar', '4-sided bar',
}
SEAL_SUPPORTS = {'Nodule', 'Sealing'}
DEDICATORY_SUPPORTS = {
    'Stone vessel', 'Stone object', 'Clay vessel', 'clay vessel',
    'Architecture', 'Triton', 'Loom weight', 'ivory object',
    'Metal object', 'Inked inscription', 'Graffito', 'Label',
}
NODULE_SUPPORTS = {'Roundel'}    # accounting tags


def support_category(rec):
    """Return one of TABLET / SEAL / DEDICATORY / NODULE / OTHER."""
    sup = (rec.get('support') or '').strip()
    if sup in TABLET_SUPPORTS:
        return 'TABLET'
    if sup in SEAL_SUPPORTS:
        return 'SEAL'
    if sup in DEDICATORY_SUPPORTS:
        return 'DEDICATORY'
    if sup in NODULE_SUPPORTS:
        return 'NODULE'
    return 'OTHER'


# =====================================================================
# 3.  LOAD CORPUS, BUILD PER-TOKEN PER-CATEGORY COUNTS
# =====================================================================
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# token -> Counter({category: occurrences})
tok_cat = defaultdict(Counter)
# total inscriptions per category (for background distribution)
inscr_cat = Counter()
# total token-attestations per category (for chi-square background)
tok_attest_per_cat = Counter()
# total inscriptions
n_inscr = 0
# inscription -> category
tid_cat = {}

# Also: per-token list of (tid, support) examples (for sample printing)
tok_examples = defaultdict(list)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    n_inscr += 1
    cat = support_category(rec)
    tid_cat[tid] = cat
    inscr_cat[cat] += 1
    tw = rec.get('transliteratedWords') or []
    sup_label = (rec.get('support') or '?').strip()
    seen_in_this_inscr = set()
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        if classify_entry(s) != 'TOKEN':
            continue
        tok_cat[s][cat] += 1
        tok_attest_per_cat[cat] += 1
        # Only sample once per inscription
        if s not in seen_in_this_inscr:
            seen_in_this_inscr.add(s)
            if len(tok_examples[s]) < 3:
                tok_examples[s].append((tid, sup_label))

# Total counts
n_total_attestations = sum(tok_attest_per_cat.values())

# =====================================================================
# 4.  CROSS-REFERENCE SETS  (from R331/R340/R342)
# =====================================================================
# R331 -- libation register: THEONYM + HEADER + CULT_VERB
R331_LIBATION_REGISTER = {
    'JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME',
    'JA-DI-KI-TE', 'JA-DI-KI-TU', 'A-DI-KI-TE',
    'DA-MA-TE', 'I-DA-MA-TE',
    'TA-NA-I-TI',
    'U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI', 'U-NA-KA-NA-TI', 'U-NA-RU-KA-JA-SI',
    'SI-RU-TE',
    'A-TA-I-*301-WA-JA', 'A-TA-I-DE-KA', 'A-NA-TI-*301-WA-JA',
    'JA-TA-I-U-JA', 'TA-NA-I-*301-U-TI-NU',
    'I-PI-NA-MA', 'I-PI-NA-MI-NA', 'I-NA-JA-RE-TA', 'I-NA-JA-PA-QA',
    'DA-WA', 'DU-WA-TO', 'DI-DI-KA-SE', 'RI-QE-TI',
    'WI-TE-JA-MU', 'U-QE-TI', 'PI-TE-RI', 'A-KO-A-NE', 'JA-PA-QA',
}

# R342 Akrotiri/Thera -(J)E forms + Cycladic-distinctive tokens
R342_AKROTIRI_JE_AND_THERA = {
    'A-JE', 'A-RE', 'A-RE-SA-NA', 'A-TA-NA-JE', 'I-KI-RU-QE',
    'KA-A-SI-TE', 'QI-VIN+TE', 'RE-SA', 'SI-NI', 'TE-ME-DA-I',
}

# R340 libation-closing sequence (typical canonical opening tokens)
R340_LIBATION_CLOSING_OR_FORMULA = {
    'A-TA-I-*301-WA-JA',
    'JA-SA-SA-RA-ME',
    'JA-DI-KI-TU', 'JA-DI-KI-TE',
    'U-NA-KA-NA-SI',
    'I-PI-NA-MA',
}

# R337 logograms / R340 grain-cluster admin
R337_R340_ADMIN_GRAIN = {
    'KU-RO', 'KI-RO',
    'PA-I-TO', 'KU-NI-SU', 'PA-I-TO-NA',
    'KU-PA₃-NU', 'KU-PA-NU',
    'SA-RA₂',
    'SA-RU', 'SI-KA', 'KA-PA', 'DA-RE', 'I-RA₂', 'DA-KA',
}

ALL_R3xx_CULT_SET = (
    R331_LIBATION_REGISTER
    | R342_AKROTIRI_JE_AND_THERA
    | R340_LIBATION_CLOSING_OR_FORMULA
)

# =====================================================================
# 5.  CLASSIFICATION + STATISTICS
# =====================================================================
MIN_OCC_DEDIC = 2
MIN_OCC_SEAL = 2
MIN_OCC_TABLET_ONLY = 5
MIN_OCC_CROSS = 5


def total_of(counter):
    return sum(counter.values())


def categories_used(counter):
    return [c for c, n in counter.items() if n > 0]


# build token attestation totals
tok_total = {t: total_of(c) for t, c in tok_cat.items()}

# filter: tokens with >=2 attestations
elig_tokens = {t for t, n in tok_total.items() if n >= 2}

# ===== SEAL-EXCLUSIVE (>=2, only in SEAL) =====
seal_only = []
for t in elig_tokens:
    cats = categories_used(tok_cat[t])
    if cats == ['SEAL']:
        seal_only.append((t, tok_total[t]))
seal_only.sort(key=lambda x: -x[1])

# ===== DEDICATORY-EXCLUSIVE (>=2, only in DEDICATORY) =====
dedic_only = []
for t in elig_tokens:
    cats = categories_used(tok_cat[t])
    if cats == ['DEDICATORY']:
        dedic_only.append((t, tok_total[t]))
dedic_only.sort(key=lambda x: -x[1])

# ===== TABLET-EXCLUSIVE (>=5, only in TABLET) =====
tablet_only = []
for t, n in tok_total.items():
    if n < MIN_OCC_TABLET_ONLY:
        continue
    cats = categories_used(tok_cat[t])
    if cats == ['TABLET']:
        tablet_only.append((t, n))
tablet_only.sort(key=lambda x: -x[1])

# ===== NODULE-EXCLUSIVE (>=2, only in NODULE = Roundel) =====
nodule_only = []
for t in elig_tokens:
    cats = categories_used(tok_cat[t])
    if cats == ['NODULE']:
        nodule_only.append((t, tok_total[t]))
nodule_only.sort(key=lambda x: -x[1])

# ===== CROSS-REGISTER  (>=5, >=2 categories among TABLET/SEAL/DEDICATORY/NODULE) =====
cross_reg = []
for t, n in tok_total.items():
    if n < MIN_OCC_CROSS:
        continue
    cats = set(categories_used(tok_cat[t])) & {'TABLET', 'SEAL', 'DEDICATORY', 'NODULE'}
    if len(cats) >= 2:
        cross_reg.append((t, n, cats, dict(tok_cat[t])))
cross_reg.sort(key=lambda x: -x[1])

# =====================================================================
# 6.  CHI-SQUARE ENRICHMENT (per-token vs background)
# =====================================================================
# Background = total token attestations per category.
# For a given token T with N total attestations and k attestations in
# category C, the expected count under the null = N * (tok_attest_per_cat[C] / n_total_attestations).
# Compute chi^2 = sum_C (obs-exp)^2 / exp.

def chi2_pvalue(chi2, df=1):
    """One-tailed upper-tail p-value for chi^2 with given df.

    Uses series expansion of regularized upper incomplete gamma function
    Q(df/2, chi^2/2). df=1 -> Q(0.5, x/2) = erfc(sqrt(x/2)).
    """
    if chi2 <= 0:
        return 1.0
    if df == 1:
        return math.erfc(math.sqrt(chi2 / 2.0))
    # General: Q(k, x) via series for integer k = df/2 (works for even df)
    if df % 2 == 0:
        k = df // 2
        # Q(k, x) = e^{-x} sum_{i=0..k-1} x^i / i!  for integer k
        x = chi2 / 2.0
        s = 0.0
        term = 1.0
        for i in range(k):
            if i > 0:
                term *= x / i
            s += term
        return math.exp(-x) * s
    # Odd df > 1: not needed here
    return None


def chi2_one_category(obs_in_cat, n_total_tok, p_cat):
    """2x1 chi^2 test: observed (in-cat / not-in-cat) vs expected (p_cat, 1-p_cat).
       df = 1."""
    if n_total_tok < 1 or p_cat <= 0 or p_cat >= 1:
        return 0.0, 1.0
    exp_in = n_total_tok * p_cat
    exp_out = n_total_tok * (1 - p_cat)
    obs_out = n_total_tok - obs_in_cat
    chi2 = 0.0
    if exp_in > 0:
        chi2 += (obs_in_cat - exp_in) ** 2 / exp_in
    if exp_out > 0:
        chi2 += (obs_out - exp_out) ** 2 / exp_out
    p = chi2_pvalue(chi2, df=1)
    return chi2, p


# Background proportions
p_seal = tok_attest_per_cat['SEAL'] / max(1, n_total_attestations)
p_dedic = tok_attest_per_cat['DEDICATORY'] / max(1, n_total_attestations)
p_tablet = tok_attest_per_cat['TABLET'] / max(1, n_total_attestations)
p_nodule = tok_attest_per_cat['NODULE'] / max(1, n_total_attestations)

# Bonferroni: count seal_only + dedic_only as tests for cult-context
# For seal-exclusive: each token tested against background p_seal
# For dedicatory-exclusive: each token tested against background p_dedic
n_seal_tests = len(seal_only)
n_dedic_tests = len(dedic_only)
n_total_tests = max(1, n_seal_tests + n_dedic_tests)


def seal_only_stats():
    out = []
    for tok, n in seal_only:
        k = tok_cat[tok]['SEAL']
        chi2, p = chi2_one_category(k, n, p_seal)
        p_bonf = min(1.0, p * n_total_tests)
        out.append((tok, n, k, chi2, p, p_bonf))
    return out


def dedic_only_stats():
    out = []
    for tok, n in dedic_only:
        k = tok_cat[tok]['DEDICATORY']
        chi2, p = chi2_one_category(k, n, p_dedic)
        p_bonf = min(1.0, p * n_total_tests)
        out.append((tok, n, k, chi2, p, p_bonf))
    return out


seal_stats = seal_only_stats()
dedic_stats = dedic_only_stats()


# =====================================================================
# 7.  REPORT WRITING
# =====================================================================
lines = []
_a = lines.append


def section(title):
    _a('')
    _a('=' * 78)
    _a(title)
    _a('=' * 78)


_a('R353 -- LinA SEAL vs TABLET REGISTER PARTITION')
_a('=' * 78)
_a('')
_a('Input : data/lineara.xyz/inscriptions.json')
_a(f'Total inscriptions in corpus      : {n_inscr}')
_a(f'Total token attestations          : {n_total_attestations}')
_a('')
_a('Inscriptions per support category :')
for cat in ('TABLET', 'SEAL', 'DEDICATORY', 'NODULE', 'OTHER'):
    n_c = inscr_cat[cat]
    _a(f'  {cat:11s}  inscriptions={n_c:5d}    token_attestations={tok_attest_per_cat[cat]:5d}')

_a('')
_a('SUPPORT MAP USED')
_a('  TABLET      : Tablet | Lames (short thin tablet) | 3-sided bar | 4-sided bar')
_a('  SEAL        : Nodule | Sealing      (clay sealings = seal-stamp impressions)')
_a('  DEDICATORY  : Stone vessel | Stone object | Clay vessel | Architecture |')
_a('                Triton | Loom weight | ivory object | Metal object |')
_a('                Inked inscription | Graffito | Label')
_a('  NODULE      : Roundel  (accounting tag class)')
_a('  OTHER       : (missing/unknown)')

_a('')
_a(f'Background token-attestation proportions:')
_a(f'  p(SEAL)       = {p_seal:.4f}')
_a(f'  p(DEDICATORY) = {p_dedic:.4f}')
_a(f'  p(TABLET)     = {p_tablet:.4f}')
_a(f'  p(NODULE)     = {p_nodule:.4f}')


section('A. SEAL-EXCLUSIVE TOKENS  (>=2 attestations, ALL on Nodule/Sealing)')
_a('These are TIER-1 candidates for PN/title/short-formula vocabulary.')
_a('')
_a(f'Count: {len(seal_only)} seal-exclusive tokens (with >=2 attestations)')
_a('')
_a(f'{"TOKEN":<18s} {"OCC":>4s}  {"chi2":>8s}  {"p_raw":>10s}  {"p_bonf":>10s}  IN-R331/R340/R342?  SAMPLE TIDS')
_a('-' * 110)
for tok, n, k, chi2, p, p_bonf in seal_stats:
    xref = 'YES' if tok in ALL_R3xx_CULT_SET else ''
    sample = ' / '.join(f'{tid}' for tid, _ in tok_examples[tok][:3])
    _a(f'{tok:<18s} {n:>4d}  {chi2:>8.2f}  {p:>10.3e}  {p_bonf:>10.3e}  {xref:<18s}  {sample}')


section('B. DEDICATORY-EXCLUSIVE TOKENS  (>=2 attestations, ALL on dedicatory)')
_a('These are TIER-1 candidates for cult-context (theonym/votive/formula).')
_a('')
_a(f'Count: {len(dedic_only)} dedicatory-exclusive tokens (with >=2 attestations)')
_a('')
_a(f'{"TOKEN":<24s} {"OCC":>4s}  {"chi2":>8s}  {"p_raw":>10s}  {"p_bonf":>10s}  IN-R331/R340/R342?')
_a('-' * 90)
in_R3xx = 0
in_R331 = 0
in_R340 = 0
in_R342 = 0
for tok, n, k, chi2, p, p_bonf in dedic_stats:
    xref_tag = []
    if tok in R331_LIBATION_REGISTER:
        xref_tag.append('R331')
        in_R331 += 1
    if tok in R340_LIBATION_CLOSING_OR_FORMULA:
        xref_tag.append('R340')
        in_R340 += 1
    if tok in R342_AKROTIRI_JE_AND_THERA:
        xref_tag.append('R342')
        in_R342 += 1
    if tok in ALL_R3xx_CULT_SET:
        in_R3xx += 1
    xref = ','.join(xref_tag)
    _a(f'{tok:<24s} {n:>4d}  {chi2:>8.2f}  {p:>10.3e}  {p_bonf:>10.3e}  {xref}')
_a('')
_a(f'Cross-reference summary:')
_a(f'  dedicatory-exclusive tokens that are ALSO in R331: {in_R331}/{len(dedic_only)}')
_a(f'  dedicatory-exclusive tokens that are ALSO in R340: {in_R340}/{len(dedic_only)}')
_a(f'  dedicatory-exclusive tokens that are ALSO in R342: {in_R342}/{len(dedic_only)}')
_a(f'  dedicatory-exclusive tokens that are ALSO in R331/R340/R342 union: {in_R3xx}/{len(dedic_only)}')


section(f'C. TABLET-EXCLUSIVE TOKENS  (>={MIN_OCC_TABLET_ONLY} attestations, ALL on tablets)')
_a('These are TIER-1 candidates for admin/grain/accounting vocabulary.')
_a('')
_a(f'Count: {len(tablet_only)} tablet-exclusive tokens (with >={MIN_OCC_TABLET_ONLY} attestations)')
_a('')
_a(f'{"TOKEN":<24s} {"OCC":>4s}   IN-R337/R340-ADMIN?')
_a('-' * 70)
admin_xref_hits = 0
for tok, n in tablet_only:
    is_admin = 'YES' if tok in R337_R340_ADMIN_GRAIN else ''
    if is_admin:
        admin_xref_hits += 1
    _a(f'{tok:<24s} {n:>4d}   {is_admin}')
_a('')
_a(f'  tablet-exclusive tokens ALSO in R337/R340 admin-grain set: {admin_xref_hits}/{len(tablet_only)}')


section('D. NODULE/ROUNDEL-EXCLUSIVE TOKENS  (>=2 attestations, ALL on Roundels)')
_a('Roundels are accounting tags. These are admin counters/labels.')
_a('')
_a(f'Count: {len(nodule_only)} roundel-exclusive tokens')
_a('')
for tok, n in nodule_only[:50]:
    _a(f'  {tok:<24s} {n:>4d}')
if len(nodule_only) > 50:
    _a(f'  ... and {len(nodule_only) - 50} more')


section(f'E. CROSS-REGISTER TOKENS  (>={MIN_OCC_CROSS}, in 2+ of TABLET/SEAL/DEDIC/NODULE)')
_a('These are CORE LEXICAL items: common nouns or common syllabographic readings.')
_a('')
_a(f'Count: {len(cross_reg)} cross-register tokens')
_a('')
_a(f'{"TOKEN":<24s} {"OCC":>4s}  TABLET  SEAL  DEDIC  NODULE  OTHER  CATS')
_a('-' * 90)
for tok, n, cats, full in cross_reg[:80]:
    t = full.get('TABLET', 0)
    s = full.get('SEAL', 0)
    d = full.get('DEDICATORY', 0)
    nd = full.get('NODULE', 0)
    o = full.get('OTHER', 0)
    cat_str = ','.join(sorted(cats))
    _a(f'{tok:<24s} {n:>4d}  {t:>6d}  {s:>4d}  {d:>5d}  {nd:>6d}  {o:>5d}  {cat_str}')
if len(cross_reg) > 80:
    _a(f'... and {len(cross_reg) - 80} more')


section('F. R331 / R340 / R342 CULT-CONTEXT TOKEN CLUSTERING')
_a('For each cult-context candidate (theonym/header/cult-verb/Akrotiri-(J)E),')
_a('show category breakdown.  Hypothesis: these tokens should cluster')
_a('AWAY from TABLET, towards DEDICATORY (cult artifacts).')
_a('')
_a(f'{"TOKEN":<24s} {"SRC":<14s} {"OCC":>4s}  TAB  SEAL  DED  ROU  OTH   DOMINANT_CAT')
_a('-' * 100)
dedic_hits_R3xx = 0
tablet_hits_R3xx = 0
not_attested = 0
for tok in sorted(ALL_R3xx_CULT_SET):
    if tok not in tok_total:
        _a(f'{tok:<24s} {"":<14s} {"-":>4s}  -    -    -    -    -   NOT-ATTESTED')
        not_attested += 1
        continue
    n = tok_total[tok]
    c = tok_cat[tok]
    src_list = []
    if tok in R331_LIBATION_REGISTER:
        src_list.append('R331')
    if tok in R340_LIBATION_CLOSING_OR_FORMULA:
        src_list.append('R340')
    if tok in R342_AKROTIRI_JE_AND_THERA:
        src_list.append('R342')
    src = '|'.join(src_list)
    t = c.get('TABLET', 0)
    s = c.get('SEAL', 0)
    d = c.get('DEDICATORY', 0)
    nd = c.get('NODULE', 0)
    o = c.get('OTHER', 0)
    counts = {'TABLET': t, 'SEAL': s, 'DEDICATORY': d, 'NODULE': nd, 'OTHER': o}
    dominant = max(counts.items(), key=lambda x: x[1])[0]
    if dominant == 'DEDICATORY':
        dedic_hits_R3xx += 1
    elif dominant == 'TABLET':
        tablet_hits_R3xx += 1
    _a(f'{tok:<24s} {src:<14s} {n:>4d}  {t:>3d}  {s:>4d}  {d:>3d}  {nd:>3d}  {o:>3d}   {dominant}')

_a('')
_a('Cult-context clustering verdict:')
_a(f'  R331/R340/R342 cult tokens attested in corpus     : {len(ALL_R3xx_CULT_SET) - not_attested}/{len(ALL_R3xx_CULT_SET)}')
_a(f'  Of attested cult tokens, DEDICATORY-dominant      : {dedic_hits_R3xx}')
_a(f'  Of attested cult tokens, TABLET-dominant          : {tablet_hits_R3xx}')


section('G. STATISTICAL SUMMARY')
n_sig_seal = sum(1 for *_, p_bonf in seal_stats if p_bonf < 0.05)
n_sig_dedic = sum(1 for *_, p_bonf in dedic_stats if p_bonf < 0.05)
_a(f'Chi-square one-category test, Bonferroni N = {n_total_tests}')
_a('')
_a(f'Seal-exclusive tokens (>=2):              {len(seal_only)}')
_a(f'  Significant at p_bonf < 0.05:           {n_sig_seal}')
_a('')
_a(f'Dedicatory-exclusive tokens (>=2):         {len(dedic_only)}')
_a(f'  Significant at p_bonf < 0.05:           {n_sig_dedic}')
_a('')
_a(f'Tablet-exclusive tokens (>={MIN_OCC_TABLET_ONLY}):                 {len(tablet_only)}')
_a(f'Cross-register tokens (>={MIN_OCC_CROSS}, 2+ cats):     {len(cross_reg)}')


section('H. BOTTOM LINE')
_a('Hypothesis (R353): tokens partition by support type, with seal-')
_a('exclusive vocabulary = PN/title, and dedicatory-exclusive = cult.')
_a('')
_a(f'  -- {len(seal_only)} seal-exclusive (>=2 occ) tokens isolated')
_a(f'  -- {len(dedic_only)} dedicatory-exclusive (>=2 occ) tokens isolated')
_a(f'  -- {len(tablet_only)} tablet-exclusive (>={MIN_OCC_TABLET_ONLY} occ) tokens isolated')
_a(f'  -- {len(cross_reg)} cross-register (>={MIN_OCC_CROSS} occ, 2+ cats) tokens isolated')
_a('')

# Validate hypothesis: dedicatory-exclusive should overlap with R331/R340/R342 set
overlap_pct = (in_R3xx / max(1, len(dedic_only))) * 100
_a(f'  R331/R340/R342 cult overlap with DEDICATORY-EXCLUSIVE: {in_R3xx}/{len(dedic_only)} = {overlap_pct:.1f}%')
_a('')
_a('Caveats:')
_a('  * Single-occurrence tokens excluded (>=2 threshold) to mitigate hapax noise.')
_a('  * "SEAL" category here = clay sealing artifacts (Nodule + Sealing); the')
_a('    LinA corpus has NO "Seal/Signet" support label, so these are')
_a('    seal-IMPRESSED objects, not seals themselves.')
_a('  * Nodule corpus is short (~1 token/inscription average) -- many seal-')
_a('    exclusive tokens are likely PN-fragments rather than full formulae.')
_a('  * Bonferroni correction is conservative; uncorrected p-values are also')
_a('    reported so a parent analysis can re-rank.')
_a('  * Roundels (NODULE category) are counted separately because they are')
_a('    structurally distinct: numerical accounting tags rather than seals.')


# =====================================================================
# 8.  WRITE OUT
# =====================================================================
report = '\n'.join(lines)
with open(OUT_PATH, 'w', encoding='utf-8') as f:
    f.write(report)

# Console summary
print('R353 complete.')
print(f'  seal-exclusive:        {len(seal_only)}')
print(f'  dedicatory-exclusive:  {len(dedic_only)}')
print(f'  tablet-exclusive:      {len(tablet_only)}')
print(f'  cross-register:        {len(cross_reg)}')
print(f'  cult overlap with dedic-excl: {in_R3xx}/{len(dedic_only)}')
print(f'\nReport written to: {OUT_PATH}')
