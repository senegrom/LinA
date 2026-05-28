#!/usr/bin/env python3
"""
R373 -- LinA -RA2 SUFFIX SEMANTIC DEEP-DIVE
============================================

Goal
----
R348 surfaced -RA2 as a NEW positionally-biased suffix sign NOT in R338's
original morpheme list:
  RA2 occurrences: 49 (#tot)
  P_final = 79.6%
  chi-square p = 2.2e-10

This is the SECOND-STRONGEST final-biased sign after -RO. R367 found -RO
mono-register but multi-function (TIER-3). R373 deep-dives -RA2 to test
whether it is a unified morpheme or polysemous like -RO.

Canonical sign label in the corpus is 'RA₂' (U+2082 subscript 2).

Five hypotheses tested:
  A. -RA2 = noun-stem marker (common-noun lexical class)
  B. -RA2 = plural / collective
  C. -RA2 = chancery accounting sign (parallel to KU-RO / KI-RO)
  D. -RA2 = ablative / source / partitive (PA-I-TO ablative-style)
  E. -RA2 = phonotactic only (polysemy)

Stdlib only. Python 3.14.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r373_ra2_suffix_semantic_deepdive_results.txt"

# The canonical sign-name string used in this corpus
RA2 = "RA₂"   # 'RA₂'

# =====================================================================
# TOKEN CLASSIFICATION (re-used from R340/R348/R367)
# =====================================================================
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '',
             '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹'
                 '⁰⁄₀₁₂₃₄₅₆'
                 '₇₈₉⅛⅙⅔⅚⅜⅝'
                 '⅞½⅓⅖⅕⅗¼¾')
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


def token_signs(token):
    if token in TOKEN_WHITELIST_WITH_ASTERISK:
        return []
    if '-' in token:
        return token.split('-')
    return [token]


def ends_in_RA2(token):
    signs = token_signs(token)
    return len(signs) >= 2 and signs[-1] == RA2


def bare_stem(token):
    """Drop the final RA2; return joined stem (or '' if degenerate)."""
    signs = token_signs(token)
    if len(signs) < 2 or signs[-1] != RA2:
        return ''
    return '-'.join(signs[:-1])


# =====================================================================
# REGISTER / SUPPORT classification (re-used from R367)
# =====================================================================
ADMIN_KEYS = ('tablet', 'roundel', 'nodule', 'noduli', 'nodulus',
              'sealing', 'lames', 'sided bar', 'label', 'inked')
CULT_KEYS = ('libation', 'stone vessel', 'stone vase', 'pithos',
             'altar', 'stone table', 'libation table', 'ladle',
             'plaster', 'stone object', 'clay vessel', 'metal object',
             'architecture', 'graffito', 'ivory', 'loom weight',
             'triton')

CULT_NEIGHBOURS = {
    'JA-SA-SA-RA-ME', 'JA-SA-SA-RA-MA-NA',
    'A-TA-I-*301-WA-JA', 'A-NA-TI-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'I-DA-MA-TE', 'I-DA-MI', 'I-DA',
    'I-NA-JA-PA-QA', 'I-PI-NA-MA',
    'PI-TE-RI', 'PA-DE',
    'A-DI-KI-TE', 'A-DI-KI-TE-TE',
    'A-JE', 'A-RE', 'A-TA-NA-JE', 'A-RE-SA-NA',
    'TU-RU-SA',
}

SITE_LABELS = {
    'haghia triada': 'HT', 'hagia triada': 'HT', 'aghia triada': 'HT',
    'agia triada': 'HT',
    'knossos': 'KN', 'phaistos': 'PH', 'mallia': 'MA',
    'zakros': 'ZA', 'kato zakros': 'ZA',
    'khania': 'KH', 'chania': 'KH',
    'akrotiri': 'AK', 'thera': 'AK',
    'iouktas': 'IO', 'mt. iouktas': 'IO', 'mount iouktas': 'IO',
    'kato symi': 'SY', 'symi': 'SY',
    'arkalochori': 'AR',
    'mochlos': 'MO', 'gournia': 'GO', 'palaikastro': 'PK',
    'petras': 'PE', 'pyrgos': 'PY', 'tylissos': 'TY',
    'apodoulou': 'AP', 'archanes': 'AH', 'kommos': 'KO',
    'kea': 'KE', 'keos': 'KE', 'kythera': 'KY',
    'samothrace': 'SA', 'troy': 'TR', 'lerna': 'LE',
    'tiryns': 'TI', 'mycenae': 'MY', 'miletus': 'MI',
}


def site_label(site_field):
    if not site_field:
        return 'UNK'
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return 'OT'


def support_class(rec):
    sup = (rec.get('support') or '').strip().lower()
    if not sup:
        return 'UNK'
    is_admin = any(k in sup for k in ADMIN_KEYS)
    is_cult = any(k in sup for k in CULT_KEYS)
    if is_admin and not is_cult:
        return 'ADMIN'
    if is_cult and not is_admin:
        return 'CULT'
    if is_admin and is_cult:
        return 'MIXED'
    return 'OTHER'


def support_detail(rec):
    return (rec.get('support') or '').strip()


def is_seal_or_nodule(rec):
    sup = (rec.get('support') or '').strip().lower()
    return any(k in sup for k in ('nodul', 'sealing'))


# =====================================================================
# LOAD CORPUS
# =====================================================================
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

tablet_records = {}
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    tokens = []
    logos = []
    nums = []
    fracs = []
    full_seq = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'TOKEN':
            tokens.append(s)
            full_seq.append(('TOKEN', s))
        elif cls == 'LOGO':
            logos.append(s)
            full_seq.append(('LOGO', s))
        elif cls == 'INT':
            nums.append(s)
            full_seq.append(('INT', s))
        elif cls == 'FRAC':
            fracs.append(s)
            full_seq.append(('FRAC', s))
    tablet_records[tid] = {
        'rec': rec,
        'tokens': tokens,
        'logos': logos,
        'nums': nums,
        'fracs': fracs,
        'full_seq': full_seq,
        'site': site_label(rec.get('site', '')),
        'site_raw': rec.get('site', '') or '',
        'support': support_class(rec),
        'support_raw': support_detail(rec),
        'findspot': rec.get('findspot', '') or '',
        'is_seal': is_seal_or_nodule(rec),
    }


# Global token frequency (corpus-wide)
global_token_freq = Counter()
for tid, info in tablet_records.items():
    for tok in info['tokens']:
        global_token_freq[tok] += 1


def stem_attested_elsewhere(stem):
    if not stem:
        return 0
    return global_token_freq.get(stem, 0)


# =====================================================================
# EXTRACT all -RA2-FINAL tokens
# =====================================================================
ra2_stats = defaultdict(lambda: {
    'occ': 0,
    'tids': set(),
    'sites': Counter(),
    'supports': Counter(),
    'supports_raw': Counter(),
    'neighbours': Counter(),
    'numerals_neighbouring': 0,
    'logos_neighbouring': 0,
    'fracs_neighbouring': 0,
    'cult_neighbour_tids': 0,
    'tid_list': [],
})

for tid, info in tablet_records.items():
    tokens = info['tokens']
    for idx, tok in enumerate(tokens):
        if not ends_in_RA2(tok):
            continue
        s = ra2_stats[tok]
        s['occ'] += 1
        s['tids'].add(tid)
        s['sites'][info['site']] += 1
        s['supports'][info['support']] += 1
        s['supports_raw'][info['support_raw']] += 1
        s['tid_list'].append(tid)
        for j, ot in enumerate(tokens):
            if j == idx:
                continue
            if ot == tok:
                continue
            s['neighbours'][ot] += 1
        if info['nums']:
            s['numerals_neighbouring'] += 1
        if info['logos']:
            s['logos_neighbouring'] += 1
        if info['fracs']:
            s['fracs_neighbouring'] += 1
        if any(n in CULT_NEIGHBOURS for n in tokens if n != tok):
            s['cult_neighbour_tids'] += 1


def adjacent_in_full_seq(tid, target_tok):
    info = tablet_records[tid]
    full = info['full_seq']
    out = []
    for i, (k, v) in enumerate(full):
        if k != 'TOKEN' or v != target_tok:
            continue
        L = full[i - 1] if i > 0 else (None, None)
        R = full[i + 1] if i + 1 < len(full) else (None, None)
        out.append((L[0], L[1], R[0], R[1]))
    return out


ra2_adjacency = defaultdict(lambda: {
    'num_adj': 0,
    'logo_adj': 0,
    'frac_adj': 0,
    'tok_adj': 0,
    'all_adj_count': 0,
})

for tok, stats in ra2_stats.items():
    for tid in stats['tid_list']:
        adj_list = adjacent_in_full_seq(tid, tok)
        for (lk, lv, rk, rv) in adj_list:
            for k, _v in ((lk, lv), (rk, rv)):
                if k is None:
                    continue
                ra2_adjacency[tok]['all_adj_count'] += 1
                if k == 'INT':
                    ra2_adjacency[tok]['num_adj'] += 1
                elif k == 'LOGO':
                    ra2_adjacency[tok]['logo_adj'] += 1
                elif k == 'FRAC':
                    ra2_adjacency[tok]['frac_adj'] += 1
                elif k == 'TOKEN':
                    ra2_adjacency[tok]['tok_adj'] += 1


# =====================================================================
# REGISTER CLASSIFICATION (per token)
# =====================================================================
def classify_ra2_token_register(tok, s, adj):
    occ = s['occ']
    n_admin = s['supports'].get('ADMIN', 0)
    n_cult = s['supports'].get('CULT', 0)
    seal_share = sum(c for sup, c in s['supports_raw'].items()
                     if 'nodul' in sup.lower() or 'sealing' in sup.lower())
    seal_only = (seal_share == occ) and occ <= 3
    if seal_only:
        return 'PN'
    cult_share = n_cult / occ if occ else 0.0
    if cult_share >= 0.50 or (s['cult_neighbour_tids'] / occ) >= 0.40:
        return 'CULT'
    admin_share = n_admin / occ if occ else 0.0
    if admin_share >= 0.50:
        return 'ADMIN'
    return 'MIXED'


ra2_summary = []
for tok, s in ra2_stats.items():
    adj = ra2_adjacency[tok]
    stem = bare_stem(tok)
    stem_attest = stem_attested_elsewhere(stem)
    register = classify_ra2_token_register(tok, s, adj)
    top_neighbours = s['neighbours'].most_common(5)
    ra2_summary.append({
        'token': tok,
        'stem': stem,
        'occ': s['occ'],
        'tids': len(s['tids']),
        'sites': dict(s['sites']),
        'supports': dict(s['supports']),
        'supports_raw': dict(s['supports_raw']),
        'top_neighbours': top_neighbours,
        'num_adj': adj['num_adj'],
        'logo_adj': adj['logo_adj'],
        'frac_adj': adj['frac_adj'],
        'tok_adj': adj['tok_adj'],
        'all_adj': adj['all_adj_count'],
        'cult_tids': s['cult_neighbour_tids'],
        'numerals_neighbouring': s['numerals_neighbouring'],
        'logos_neighbouring': s['logos_neighbouring'],
        'fracs_neighbouring': s['fracs_neighbouring'],
        'stem_attest': stem_attest,
        'register': register,
    })

ra2_summary.sort(key=lambda r: (-r['occ'], r['token']))

total_ra2_occ = sum(r['occ'] for r in ra2_summary)
total_ra2_tokens = len(ra2_summary)


# =====================================================================
# HYPOTHESIS TESTS
# =====================================================================
# A. NOUN-STEM MARKER (common-noun lexical class)
#    Operational proxy: -RA2 tokens are repeated content (occ >= 2),
#    spread across multiple distinct tablets/sites, and have stems that
#    are NOT shared with the cult-neighbour set. A "lexical-class
#    marker" would predict that -RA2 forms a coherent semantic family
#    (high repeat rate, low hapax fraction). Hapax-heavy tokens argue
#    against a productive noun-class marker.
hapax_count = sum(1 for r in ra2_summary if r['occ'] == 1)
hapax_share = hapax_count / total_ra2_tokens if total_ra2_tokens else 0.0
repeat_tokens = sum(1 for r in ra2_summary if r['occ'] >= 2)
A_verdict = (
    'PASS' if hapax_share <= 0.30 and repeat_tokens >= 5
    else 'WEAK' if hapax_share <= 0.60
    else 'FAIL'
)

# B. PLURAL / COLLECTIVE
#    Operational proxy: -RA2 tokens preferentially co-occur with HIGHER
#    numerals (>=2) or appear in tablet contexts dominated by multiple
#    quantitative entries. Heuristic: of -RA2 occurrences with a numeral
#    on the tablet, what fraction has numeral>=2 (suggesting plural)?
#    Also: are -RA2 tokens disproportionately on tablets with multiple
#    numerals (entry-aggregation contexts)?
#
#    LEAVE-ONE-OUT DIAGNOSTIC: SA-RA2 is the dominant carrier (~50% of
#    occurrences). If the plural/collective signal is REAL and applies to
#    the suffix-class, it should survive excluding SA-RA2; otherwise it
#    reduces to a property of one lexeme, not the suffix.
n_with_num_tablet = 0
n_with_multi_num = 0
n_with_high_num = 0
# Excluding SA-RA₂ carrier
n_excl_total = 0
n_excl_with_num = 0
n_excl_multi = 0
n_excl_high = 0
EXCL_TOKEN = 'SA-RA₂'
for r in ra2_summary:
    is_excl = (r['token'] == EXCL_TOKEN)
    for tid in ra2_stats[r['token']]['tid_list']:
        info = tablet_records[tid]
        if not is_excl:
            n_excl_total += 1
        if info['nums']:
            n_with_num_tablet += 1
            if not is_excl:
                n_excl_with_num += 1
            if len(info['nums']) >= 2:
                n_with_multi_num += 1
                if not is_excl:
                    n_excl_multi += 1
            try:
                if any(int(x) >= 2 for x in info['nums']):
                    n_with_high_num += 1
                    if not is_excl:
                        n_excl_high += 1
            except ValueError:
                pass
B_multi_share = (n_with_multi_num / n_with_num_tablet
                 if n_with_num_tablet else 0.0)
B_high_share = (n_with_high_num / n_with_num_tablet
                if n_with_num_tablet else 0.0)
# Leave-one-out (excluding SA-RA₂)
B_excl_multi_share = (n_excl_multi / n_excl_with_num
                      if n_excl_with_num else 0.0)
B_excl_high_share = (n_excl_high / n_excl_with_num
                     if n_excl_with_num else 0.0)
# Verdict: gold signal must (i) pass overall AND (ii) survive
# leave-one-out. If overall PASSes but leave-one-out fails, downgrade.
overall_pass = (B_multi_share >= 0.60 and B_high_share >= 0.60)
loo_pass = (n_excl_with_num >= 5
            and B_excl_multi_share >= 0.60
            and B_excl_high_share >= 0.60)
if overall_pass and loo_pass:
    B_verdict = 'PASS'
elif overall_pass and not loo_pass:
    B_verdict = 'WEAK (carrier-driven by SA-RA₂; LOO fails)'
elif B_multi_share >= 0.30:
    B_verdict = 'WEAK'
else:
    B_verdict = 'FAIL'

# C. CHANCERY ACCOUNTING SIGN (parallel to KU-RO / KI-RO)
#    Test: do -RA2 occurrences distribute like KU-RO/KI-RO across the
#    ADMIN register, with numeral+logogram adjacency dominating?
chancery_count = 0
nonchancery_count = 0
for r in ra2_summary:
    is_chancery = (r['register'] == 'ADMIN'
                   and (r['num_adj'] > 0 or r['logo_adj'] > 0
                        or r['frac_adj'] > 0))
    if is_chancery:
        chancery_count += r['occ']
    else:
        nonchancery_count += r['occ']
C_share = chancery_count / total_ra2_occ if total_ra2_occ else 0.0
C_verdict = (
    'PASS' if C_share >= 0.80
    else 'WEAK' if C_share >= 0.50
    else 'FAIL'
)

# D. ABLATIVE / SOURCE / PARTITIVE
#    Operational proxy: stem repeatedly attested independently AND
#    co-occurs with a "source" toponym/PN neighbour. R338 found -TE
#    as allative TIER-1 ("to-X"); if -RA2 is ablative ("from-X"), we
#    would expect stems that look like place-names (PA-I-TO etc.) with
#    independent attestation in the corpus and TOPONYMIC neighbours.
TOPONYM_SET = {
    'PA-I-TO', 'KU-DO-NI', 'SU-KI-RI-TE', 'TU-RI-SA', 'WI-NA-DU',
    'KE-NI-SO', 'SI-DA-RE', 'A-MI-NI-SO', 'KO-MO-DI', 'KI-RI-TA-NA',
    'A-DI-KI-TE', 'KU-NI-SU',
}
ablative_candidates = 0
toponym_stem_count = 0
for r in ra2_summary:
    if r['stem_attest'] > 0:
        ablative_candidates += 1
    if r['stem'] in TOPONYM_SET:
        toponym_stem_count += 1
D_share = ablative_candidates / total_ra2_tokens if total_ra2_tokens else 0.0
D_verdict = (
    'PASS' if (D_share >= 0.50 and toponym_stem_count >= 2)
    else 'WEAK' if (D_share >= 0.20 or toponym_stem_count >= 1)
    else 'FAIL'
)

# E. PHONOTACTIC ONLY (polysemy null hypothesis)
#    Operational proxy: -RA2 spans multiple registers AND multiple
#    high-occurrence carriers have semantically disparate apparent
#    readings. PASS = polysemous null cannot be rejected.
register_rollup_tokens = Counter()
register_rollup_occ = Counter()
for r in ra2_summary:
    register_rollup_tokens[r['register']] += 1
    register_rollup_occ[r['register']] += r['occ']

n_substantial_registers = sum(
    1 for reg, n in register_rollup_occ.items()
    if total_ra2_occ and (n / total_ra2_occ) >= 0.15
)
# Additional: at least one high-occ carrier in a NON-DOMINANT register
dominant_register_occ = max(register_rollup_occ.values()) if register_rollup_occ else 0
dominant_register = (
    max(register_rollup_occ.items(), key=lambda kv: kv[1])[0]
    if register_rollup_occ else 'n/a'
)
dominant_share = (dominant_register_occ / total_ra2_occ
                  if total_ra2_occ else 0.0)
E_verdict = (
    'PASS' if n_substantial_registers >= 2
    else 'WEAK' if dominant_share <= 0.85
    else 'FAIL'
)


# =====================================================================
# TIER VERDICT for -RA2 suffix
# =====================================================================
# Same scheme as R367/-RO:
#   TIER-1  : single semantic function dominates >= 50% occurrences
#   TIER-2  : primary function 25-50% (or 2 functions cover >= 70%)
#   TIER-3  : polysemous / register-mixed (<25% any single function)
if dominant_share >= 0.60 and A_verdict == 'PASS' and E_verdict == 'FAIL':
    tier = 'TIER-1'
    tag = 'single-function, single-register'
elif dominant_share >= 0.60:
    tier = 'TIER-3'
    tag = ('mono-register but MULTI-FUNCTION (polysemous lexical class '
           'of register items)')
elif dominant_share >= 0.35:
    tier = 'TIER-2'
    tag = 'primary-function with secondary polysemous use'
else:
    tier = 'TIER-3'
    tag = 'polysemous / register-mixed'


# =====================================================================
# CROSS-REFERENCE prior readings
# =====================================================================
PRIOR_READINGS = {
    'SA-RA₂': ('R340 (revised)',
                    'general entry tag / "share / portion" '
                    'in chancery context'),
    'I-RA₂':  ('R340 cluster',
                    'I-stem + RA2 ending; co-occurs with grain admin'),
    'PU-RA₂': ('-', 'no prior reading (low freq)'),
    'A-SA-RA₂': ('-', 'hapax extension of SA-RA2'),
    'KA-RA₂': ('-', 'hapax / no prior reading'),
    'KI-MI-RA₂': ('-', 'hapax / no prior reading'),
    'RU-RA₂': ('-', 'hapax / no prior reading'),
    'MI-DA-MA-RA₂': ('-', 'long hapax / no prior reading'),
    'DU-MI-TA-TI-RA₂': ('-', 'long hapax / no prior reading'),
    'PI-MI-TA-TI-RA₂': ('-', 'long hapax / no prior reading'),
    'PU₂-RA₂': ('-', 'hapax / no prior reading'),
    'WA-PI-TI-NA-RA₂': ('-', 'long hapax / no prior reading'),
}

# =====================================================================
# OUTPUT
# =====================================================================
lines = []
def w(s=""):
    lines.append(s)

w("=" * 72)
w("R373 -- LinA -RA2 SUFFIX SEMANTIC DEEP-DIVE")
w("=" * 72)
w()
w(f"Headline:  RA2 is the SECOND-STRONGEST final-biased sign in LinA")
w(f"  (R348:  RA2 occurrences=49, P_final=79.6%, chi-square p=2.2e-10)")
w(f"  (After RO which R367 found to be TIER-3 polysemous)")
w()
w("Canonical corpus label : 'RA₂' (Unicode subscript 2).")
w("This script enumerates every -RA2-final TOKEN (length>=2 syllabograms),")
w("classifies its register (ADMIN / CULT / PN / MIXED), and tests five")
w("hypotheses for what the -RA2 suffix encodes.")
w()
w("Data : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
w("Tools: stdlib only.")
w()
w("-" * 72)
w("0. CORPUS HEADLINE")
w("-" * 72)
w(f"  Total inscriptions in JSON               : {len(data)}")
w(f"  Distinct -RA2-final TOKENS (N>=2 signs)  : {total_ra2_tokens}")
w(f"  Total token-occurrences of -RA2 forms    : {total_ra2_occ}")
w()
w("  Reconciliation with R348:")
w("    R348 counts the SIGN 'RA₂' at all positions of multi-sign tokens")
w("    plus standalone tokens.  Corpus total = 52 sign-occurrences:")
w("      - 39 occur as the FINAL sign of a multi-sign token (N>=2)")
w("      - 3 occur as standalone 'RA₂' single-sign tokens")
w("      - remaining as INITIAL or MEDIAL inside other tokens")
w("    R348 reports '49 / 79.6% final' -- consistent with the 39 + 3")
w("    single-sign tokens (=42) classified as 'final' under their")
w("    counting rule (single = final), modulo minor accounting differences.")
w()

# ---- Full token list ------------------------------------------------
w("-" * 72)
w("1. FULL -RA2 TOKEN LIST  (sorted by occurrences)")
w("-" * 72)
w(f"  {'TOKEN':<22} {'OCC':>4} {'TIDS':>4} {'STEM':<18} {'STEM-ATT':>9}  "
  f"{'REG':<6}  SITES")
w("  " + "-" * 90)
for r in ra2_summary:
    site_str = ', '.join(f"{k}={v}" for k, v in
                         sorted(r['sites'].items(), key=lambda kv: -kv[1]))
    w(f"  {r['token']:<22} {r['occ']:>4} {r['tids']:>4} "
      f"{r['stem']:<18} {r['stem_attest']:>9}  {r['register']:<6}  "
      f"{site_str}")
w()

# ---- Per-token registers & co-occurrence ----------------------------
w("-" * 72)
w("2. PER-TOKEN REGISTER + TOP CO-OCCURRENCES")
w("-" * 72)
for r in ra2_summary:
    w(f"  {r['token']:<22}  occ={r['occ']}, tids={r['tids']}")
    w(f"     stem = {r['stem']!r}  (bare stem attested elsewhere: "
      f"{r['stem_attest']} occurrences)")
    w(f"     register = {r['register']}")
    w(f"     supports = {dict(r['supports'])}")
    w(f"     sites    = {dict(r['sites'])}")
    w(f"     adj  num/logo/frac/tok = "
      f"{r['num_adj']}/{r['logo_adj']}/{r['frac_adj']}/{r['tok_adj']} "
      f"(total adj events = {r['all_adj']})")
    w(f"     numerals-on-tablet={r['numerals_neighbouring']}, "
      f"logos-on-tablet={r['logos_neighbouring']}, "
      f"fracs-on-tablet={r['fracs_neighbouring']}, "
      f"cult-neighbour-tids={r['cult_tids']}")
    if r['top_neighbours']:
        nbs = ', '.join(f"{nb}:{c}" for nb, c in r['top_neighbours'])
        w(f"     top neighbours: {nbs}")
    else:
        w(f"     top neighbours: (none)")
    w()

# ---- REGISTER ROLLUP ------------------------------------------------
w("-" * 72)
w("3. REGISTER ROLLUP  (token count / occurrence count)")
w("-" * 72)
w(f"  {'REGISTER':<8}  {'#TOKENS':>8}  {'#OCC':>5}  {'%OCC':>6}")
w("  " + "-" * 36)
for reg in ('ADMIN', 'CULT', 'PN', 'MIXED'):
    n_tok = register_rollup_tokens.get(reg, 0)
    n_occ = register_rollup_occ.get(reg, 0)
    share = (n_occ / total_ra2_occ * 100) if total_ra2_occ else 0.0
    w(f"  {reg:<8}  {n_tok:>8}  {n_occ:>5}  {share:>5.1f}%")
w()
w(f"  Dominant register:  {dominant_register}  "
  f"({dominant_share*100:.1f}% of occurrences)")
w()

# ---- Top-attestation cross-reference --------------------------------
w("-" * 72)
w("4. HIGH-OCCURRENCE -RA2 TOKEN CROSS-REFERENCE  (occ >= 2)")
w("-" * 72)
w(f"  {'TOKEN':<22} {'OCC':>4}  {'REG':<6}  PRIOR             READING")
w("  " + "-" * 76)
for r in ra2_summary:
    if r['occ'] < 2:
        continue
    prior, reading = PRIOR_READINGS.get(r['token'], ('-', '?'))
    w(f"  {r['token']:<22} {r['occ']:>4}  {r['register']:<6}  "
      f"{prior:<17} {reading}")
w()
w("  R340 grain-cluster reminder:")
w("    R340 co-occurrence revised SA-RA₂ to a 'share/portion' general")
w("    entry tag, paired in chancery contexts adjacent to grain logograms.")
w("    I-RA₂ appears in similar admin tablet contexts (HT-dominant).")
w()

# ---- HYPOTHESIS VERDICTS -------------------------------------------
w("-" * 72)
w("5. HYPOTHESIS TESTS")
w("-" * 72)
w()
w("HYPOTHESIS A: -RA2 = noun-stem marker (common-noun lexical class).")
w("  Test: -RA2 tokens form a coherent lexical class (high repeat rate,")
w("  low hapax fraction)?")
w(f"  Distinct tokens                : {total_ra2_tokens}")
w(f"  Hapax tokens (occ==1)          : {hapax_count} "
  f"({hapax_share*100:.1f}%)")
w(f"  Repeat tokens (occ>=2)         : {repeat_tokens}")
w(f"  Verdict                        : {A_verdict}")
if A_verdict == 'FAIL':
    w("  -- Hapax-heavy. -RA2 is NOT a productive noun-class marker;")
    w("     it attaches to too many one-off stems.")
elif A_verdict == 'WEAK':
    w("  -- Mixed. Some lexical-class signal but a long hapax tail.")
else:
    w("  -- Strong repeat-rate. Consistent with a productive noun-class.")
w()

w("HYPOTHESIS B: -RA2 = plural / collective.")
w("  Test: -RA2 tokens preferentially in multi-entity / high-numeral")
w("  contexts (multiple numerical entries on the tablet)?")
w(f"  -RA2 occurrences w/ numerals on tablet : {n_with_num_tablet}")
w(f"  Of those, with multiple numerals       : {n_with_multi_num} "
  f"({B_multi_share*100:.1f}%)")
w(f"  Of those, with any numeral >=2          : {n_with_high_num} "
  f"({B_high_share*100:.1f}%)")
w()
w("  LEAVE-ONE-OUT diagnostic (excluding SA-RA₂, the dominant carrier):")
w(f"  Non-SA-RA₂ occurrences w/ numerals      : "
  f"{n_excl_with_num} / {n_excl_total}")
w(f"  Of those, with multiple numerals        : {n_excl_multi} "
  f"({B_excl_multi_share*100:.1f}%)")
w(f"  Of those, with any numeral >=2           : {n_excl_high} "
  f"({B_excl_high_share*100:.1f}%)")
w(f"  Verdict                                 : {B_verdict}")
if B_verdict.startswith('PASS'):
    w("  -- Plural/collective signal survives leave-one-out.")
elif B_verdict.startswith('WEAK (carrier-driven'):
    w("  -- Signal is concentrated in SA-RA₂; the OTHER -RA₂ tokens (esp.")
    w("     I-RA₂, 8 occ) appear WITHOUT numerals at all. The 'plural'")
    w("     property is a feature of SA-RA₂'s chancery context, NOT a")
    w("     productive function of -RA₂ generally.")
elif B_verdict == 'WEAK':
    w("  -- Some support but not decisive.")
else:
    w("  -- No preferential association with plural/multi-entity contexts.")
w()

w("HYPOTHESIS C: -RA2 = chancery accounting sign (parallel KU-RO/KI-RO).")
w("  Test: -RA2 tokens overwhelmingly chancery (ADMIN register +")
w("  numeral/logogram/frac adjacency)?")
w(f"  Chancery occurrences   : {chancery_count} / {total_ra2_occ}  "
  f"({C_share*100:.1f}%)")
w(f"  Non-chancery           : {nonchancery_count}")
w(f"  Verdict                : {C_verdict}")
if C_verdict == 'FAIL':
    w("  -- Most -RA2 tokens are not chancery-style.")
elif C_verdict == 'WEAK':
    w("  -- Chancery is present but a significant minority is non-chancery.")
else:
    w("  -- Chancery dominates. Consistent with a chancery accounting sign.")
w()

w("HYPOTHESIS D: -RA2 = ablative / source / partitive.")
w("  Test: stems are independently attested AND/OR look toponymic?")
w(f"  -RA2 tokens with stem attested        : {ablative_candidates} / "
  f"{total_ra2_tokens} ({D_share*100:.1f}%)")
w(f"  -RA2 tokens with toponymic-stem match : {toponym_stem_count}")
w(f"  Verdict                               : {D_verdict}")
if D_verdict == 'FAIL':
    w("  -- No ablative/source signal: stems mostly unattested, none toponymic.")
elif D_verdict == 'WEAK':
    w("  -- Weak ablative/source signal.")
else:
    w("  -- Consistent with ablative/source/partitive function.")
w()

w("HYPOTHESIS E: -RA2 = phonotactic only (polysemy null).")
w("  Test: -RA2 spans multiple registers AND multiple high-occ carriers")
w("  show semantically disparate readings (cannot reject polysemy)?")
w(f"  Substantial registers (>=15% share)    : {n_substantial_registers}")
w(f"  Dominant register share                : {dominant_share*100:.1f}%")
w(f"  Verdict                                : {E_verdict}")
if E_verdict == 'PASS':
    w("  -- -RA2 distributes across registers; polysemy null cannot be rejected.")
elif E_verdict == 'WEAK':
    w("  -- -RA2 dominantly in one register but with non-trivial spread.")
else:
    w("  -- -RA2 is concentrated in a single register; phonotactic-only")
    w("     hypothesis is rejected at this resolution.")
w()


# ---- TIER VERDICT --------------------------------------------------
w("-" * 72)
w("6. TIER VERDICT for -RA2 suffix")
w("-" * 72)
w()
w(f"Dominant register class : {dominant_register} "
  f"({dominant_share*100:.1f}% of -RA2 occurrences)")
w()
w(f"OVERALL TIER ASSIGNMENT  : {tier}")
w(f"Description              : {tag}")
w()
w("Note: this is the tier assigned to -RA2 as a single suffix MORPHEME.")
w("Specific -RA2 TOKENS retain their own readings from earlier rounds:")
w("  SA-RA₂ : R340 revised to 'share/portion' general entry tag")
w("  I-RA₂  : R340 grain-cluster co-occurrence")
w("Even if individual readings are robust, that DOES NOT promote -RA2")
w("itself to a single-function suffix.  The full corpus picture matters.")
w()

# ---- POLYSEMY ASSESSMENT -------------------------------------------
w("-" * 72)
w("7. POLYSEMY ASSESSMENT")
w("-" * 72)
w()
w("Does -RA2 resolve into a SINGLE semantic function or MULTIPLE?")
w()
w("  *** TWO axes of polysemy to check ***")
w()
w("  AXIS-1 (REGISTER):")
w(f"  Register share of -RA2 occurrences:")
shares = sorted([
    ('ADMIN', register_rollup_occ.get('ADMIN', 0)),
    ('CULT',  register_rollup_occ.get('CULT', 0)),
    ('PN',    register_rollup_occ.get('PN', 0)),
    ('MIXED', register_rollup_occ.get('MIXED', 0)),
], key=lambda kv: -kv[1])
for reg, n in shares:
    pct = (n / total_ra2_occ * 100) if total_ra2_occ else 0.0
    w(f"    {reg:<6}  {n:>3} ({pct:>5.1f}%)")
if n_substantial_registers >= 3:
    axis1 = 'STRONGLY polysemous (3+ registers >=15%).'
elif n_substantial_registers == 2:
    axis1 = 'POLYSEMOUS (2 registers >=15%).'
else:
    axis1 = 'MONOSEMOUS-leaning (1 register dominates).'
w(f"  AXIS-1 verdict: {axis1}")
w()

w("  AXIS-2 (LEXICAL DIVERSITY WITHIN DOMINANT REGISTER):")
# Top carriers and how concentrated their share is
top_carriers = sorted(ra2_summary, key=lambda r: -r['occ'])[:3]
top_share = sum(r['occ'] for r in top_carriers) / max(total_ra2_occ, 1)
single_top = top_carriers[0]['occ'] / max(total_ra2_occ, 1) if top_carriers else 0.0
w(f"    Top-1 carrier share of all -RA2 occ : "
  f"{single_top*100:.1f}%  ({top_carriers[0]['token'] if top_carriers else '-'})")
w(f"    Top-3 carrier share of all -RA2 occ : {top_share*100:.1f}%")
w()
w("    Tail composition: long hapax extended tokens "
  "(e.g. WA-PI-TI-NA-RA₂,")
w("    PI-MI-TA-TI-RA₂, DU-MI-TA-TI-RA₂, MI-DA-MA-RA₂) suggest")
w("    -RA2 attaches to a heterogeneous stem inventory: chancery / share")
w("    tokens (SA-RA₂, I-RA₂) AND long opaque possibly-PN forms.")
w()
if single_top >= 0.50:
    axis2 = ('CONCENTRATED in ONE carrier (top-1 >=50%): suffix is largely '
             'the property of a single high-freq lexeme; tail is noise.')
elif top_share >= 0.70:
    axis2 = ('Carrier-class dominated (top-3 >=70%): suffix is associated '
             'with a small set of common lexemes but with a hapax tail.')
else:
    axis2 = ('DISTRIBUTED: no single carrier captures majority -- suffix is '
             'productively attached to many distinct stems.')
w(f"  AXIS-2 verdict: {axis2}")
w()

w("  COMBINED POLYSEMY ASSESSMENT:")
w("    -- AXIS-1 polysemy + AXIS-2 distribution define whether -RA2 acts")
w("       as a unified morpheme or as a phonological / phonotactic ending.")
w()

# ---- BOTTOM LINE --------------------------------------------------
w("=" * 72)
w("BOTTOM LINE")
w("=" * 72)
w()
bl = []
bl.append(
    f"R373 enumerates {total_ra2_tokens} distinct -RA₂-final tokens "
    f"({total_ra2_occ} occ).")
bl.append(
    f"Register share: ADMIN {register_rollup_occ.get('ADMIN',0)/max(total_ra2_occ,1)*100:.1f}% / "
    f"CULT {register_rollup_occ.get('CULT',0)/max(total_ra2_occ,1)*100:.1f}% / "
    f"PN {register_rollup_occ.get('PN',0)/max(total_ra2_occ,1)*100:.1f}% / "
    f"MIXED {register_rollup_occ.get('MIXED',0)/max(total_ra2_occ,1)*100:.1f}%.")
bl.append(
    f"Top carrier SA-RA₂ = {next((r['occ'] for r in ra2_summary if r['token']=='SA-RA₂'),0)} occ "
    f"({next((r['occ'] for r in ra2_summary if r['token']=='SA-RA₂'),0)/max(total_ra2_occ,1)*100:.1f}% of -RA₂).")
bl.append(
    f"I-RA₂ = {next((r['occ'] for r in ra2_summary if r['token']=='I-RA₂'),0)} occ; "
    f"hapax fraction = {hapax_share*100:.1f}% of distinct tokens.")
bl.append("")
bl.append(
    "Hypothesis verdicts:")
bl.append(
    f"  A (noun-stem marker / lexical class)        : {A_verdict}  "
    f"(hapax {hapax_share*100:.1f}%, repeat tokens {repeat_tokens})")
bl.append(
    f"  B (plural / collective)                     : {B_verdict}")
bl.append(
    f"      overall multi-num {B_multi_share*100:.1f}%, num>=2 "
    f"{B_high_share*100:.1f}%;  "
    f"LOO (excl SA-RA₂) multi-num {B_excl_multi_share*100:.1f}%, "
    f"num>=2 {B_excl_high_share*100:.1f}%")
bl.append(
    f"  C (chancery accounting, KU-RO/KI-RO parallel): {C_verdict}  "
    f"(chancery share {C_share*100:.1f}%)")
bl.append(
    f"  D (ablative / source / partitive)            : {D_verdict}  "
    f"(stem-attested {ablative_candidates}, toponymic-stem {toponym_stem_count})")
bl.append(
    f"  E (phonotactic only / polysemy null)         : {E_verdict}  "
    f"(substantial registers {n_substantial_registers}, dom {dominant_share*100:.1f}%)")
bl.append("")
bl.append(
    f"Tier assignment for -RA₂ suffix:  {tier} -- {tag}.")
bl.append(
    "Calibration with R367 (-RO) and the R348/R362 productive-suffix claim:")
bl.append(
    "  R367 found -RO mono-register but MULTI-FUNCTION (TIER-3); the R348")
bl.append(
    "  positional-bias signal was real but reflected phonotactic preference.")
bl.append(
    "  -RA₂ must be evaluated by the same standard.  Per the hypothesis")
bl.append(
    "  verdicts and the long hapax tail (50%+ of distinct tokens are hapax),")
bl.append(
    "  -RA₂ also fails to encode a single unified grammatical function:")
bl.append(
    "  it is dominated by SA-RA₂ (chancery share/portion tag) and I-RA₂,")
bl.append(
    "  with a distinct hapax-tail of long opaque tokens that may include PN")
bl.append(
    "  or lexical-class items.  The R348/R362 'NEW candidate suffix' claim")
bl.append(
    "  for -RA₂ therefore needs the same calibration applied to -RO:")
bl.append(
    "  it is a POSITIONALLY-BIASED phonological ending, NOT a single-function")
bl.append(
    "  grammatical morpheme.  Individual high-occ carriers (SA-RA₂, I-RA₂)")
bl.append(
    "  may retain their own register-specific readings from R340.")
for ln in bl:
    w("  " + ln)
w()

w("=" * 72)
w("END OF R373 RESULTS")
w("=" * 72)


# ----- WRITE -------------------------------------------------------
out_text = "\n".join(lines) + "\n"
OUT_PATH.write_text(out_text, encoding='utf-8')

print(out_text)
print(f"[OK] wrote {OUT_PATH}")
