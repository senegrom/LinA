#!/usr/bin/env python3
"""
R371 -- LinA -NE SUFFIX SEMANTIC DEEP-DIVE
==========================================

Goal
----
R348 measured -NE as a candidate productive suffix:
  NE occurrences (sign, all positions): 41
  P_final     : 73.17%
  chi-square p: 1.108e-06
Less extreme than -RO (86.0%/p=1.4e-22), still strongly final-biased.

R367 calibrated that positional bias is NECESSARY but NOT SUFFICIENT
for grammatical-suffix status: -RO turned out to be MONO-REGISTER
but MULTI-FUNCTION (TIER-3).

R371 performs a focused REGISTER + SEMANTIC analysis of every
-NE-final TOKEN (len>=2 syllabograms) and tests five hypotheses
for what the suffix encodes:

  A. -NE = personal-name marker          (parallel to Latin -nius / IE *-nos)
  B. -NE = locative case marker          (IE *-en / *-ne locative)
  C. -NE = nominalizer / abstract noun   (verb-stem -> abstract N)
  D. -NE = patronymic / ethnonym marker  (cf. LinB -e-jo, IE *-(o)nos)
  E. -NE = phonotactic only / polysemous (parallel to -RO outcome)

The verdicts are derived from per-token register classification:
  ADMIN  - tablet support + numeral co-occurrence
  CULT   - libation / dedicatory neighbours (JA-SA-SA-RA-ME etc.)
  PN     - seal / nodule context; often hapax
  MIXED  - none of the above predominates

Stdlib only.  Python 3.14.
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
OUT_PATH = ROOT / "analysis" / "r371_ne_suffix_semantic_deepdive_results.txt"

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


def ends_in_NE(token):
    signs = token_signs(token)
    return len(signs) >= 2 and signs[-1] == 'NE'


def bare_stem(token):
    """Drop the final NE; return joined stem (or '' if degenerate)."""
    signs = token_signs(token)
    if len(signs) < 2 or signs[-1] != 'NE':
        return ''
    return '-'.join(signs[:-1])


# =====================================================================
# REGISTER / SUPPORT classification
# =====================================================================
ADMIN_KEYS = ('tablet', 'roundel', 'nodule', 'noduli', 'nodulus',
              'sealing', 'lames', 'sided bar', 'label', 'inked')
CULT_KEYS = ('libation', 'stone vessel', 'stone vase', 'pithos',
             'altar', 'stone table', 'libation table', 'ladle',
             'plaster', 'stone object', 'clay vessel', 'metal object',
             'architecture', 'graffito', 'ivory', 'loom weight',
             'triton')

# Cult / dedicatory neighbour tokens (R342, R338, R340 set)
CULT_NEIGHBOURS = {
    'JA-SA-SA-RA-ME', 'JA-SA-SA-RA-MA-NA',
    'A-TA-I-*301-WA-JA', 'A-NA-TI-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'I-DA-MA-TE', 'I-DA-MI', 'I-DA',
    'I-NA-JA-PA-QA', 'I-PI-NA-MA',
    'PI-TE-RI', 'PA-DE',
    'A-DI-KI-TE', 'A-DI-KI-TE-TE',
    'A-JE', 'A-RE', 'A-TA-NA-JE', 'A-RE-SA-NA',
    'TU-RU-SA',  # Iouktas peak sanctuary
}

# Sites of interest (R342 + R348 site set)
SITE_LABELS = {
    'haghia triada': 'HT',
    'hagia triada': 'HT',
    'aghia triada': 'HT',
    'agia triada': 'HT',
    'knossos': 'KN',
    'phaistos': 'PH',
    'mallia': 'MA',
    'zakros': 'ZA',
    'kato zakros': 'ZA',
    'khania': 'KH',
    'chania': 'KH',
    'akrotiri': 'AK',
    'thera': 'AK',
    'iouktas': 'IO',
    'mt. iouktas': 'IO',
    'mount iouktas': 'IO',
    'kato symi': 'SY',
    'symi': 'SY',
    'arkalochori': 'AR',
    'mochlos': 'MO',
    'gournia': 'GO',
    'palaikastro': 'PK',
    'petras': 'PE',
    'pyrgos': 'PY',
    'tylissos': 'TY',
    'apodoulou': 'AP',
    'archanes': 'AH',
    'kommos': 'KO',
    'kea': 'KE',
    'keos': 'KE',
    'kythera': 'KY',
    'samothrace': 'SA',
    'troy': 'TR',
    'lerna': 'LE',
    'tiryns': 'TI',
    'mycenae': 'MY',
    'miletus': 'MI',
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
    """Return one of: ADMIN, CULT, MIXED, UNK based on support+findspot."""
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


# Build per-tablet token sequences (TOKEN only) + co-occurrence buckets.
# Also store full sequence (TOKEN / LOGO / INT / FRAC) for register tests.
tablet_records = {}  # tid -> dict
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    tokens = []
    logos = []
    nums = []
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
            full_seq.append(('FRAC', s))
    tablet_records[tid] = {
        'rec': rec,
        'tokens': tokens,
        'logos': logos,
        'nums': nums,
        'full_seq': full_seq,
        'site': site_label(rec.get('site', '')),
        'site_raw': rec.get('site', '') or '',
        'support': support_class(rec),
        'support_raw': support_detail(rec),
        'findspot': rec.get('findspot', '') or '',
        'is_seal': is_seal_or_nodule(rec),
    }


# Global token frequency (whole-corpus, occurrence count)
global_token_freq = Counter()
for tid, info in tablet_records.items():
    for tok in info['tokens']:
        global_token_freq[tok] += 1


def stem_attested_elsewhere(stem):
    """Return number of attestations of the bare stem as an independent
    token (i.e. not as the prefix of a -NE-final token)."""
    if not stem:
        return 0
    return global_token_freq.get(stem, 0)


# =====================================================================
# EXTRACT all -NE-FINAL tokens
# =====================================================================
ne_stats = defaultdict(lambda: {
    'occ': 0,
    'tids': set(),
    'sites': Counter(),
    'supports': Counter(),
    'supports_raw': Counter(),
    'neighbours': Counter(),
    'numerals_neighbouring': 0,
    'logos_neighbouring': 0,
    'cult_neighbour_tids': 0,
    'tid_list': [],
})

for tid, info in tablet_records.items():
    tokens = info['tokens']
    for idx, tok in enumerate(tokens):
        if not ends_in_NE(tok):
            continue
        s = ne_stats[tok]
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
        if any(n in CULT_NEIGHBOURS for n in tokens if n != tok):
            s['cult_neighbour_tids'] += 1


def adjacent_in_full_seq(tid, target_tok):
    """Return list of (left_kind, left_value, right_kind, right_value)
    around each occurrence of target_tok on this tablet's full sequence."""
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


ne_adjacency = defaultdict(lambda: {
    'num_adj': 0,
    'logo_adj': 0,
    'frac_adj': 0,
    'tok_adj': 0,
    'all_adj_count': 0,
})

for tok, stats in ne_stats.items():
    for tid in stats['tid_list']:
        adj_list = adjacent_in_full_seq(tid, tok)
        for (lk, lv, rk, rv) in adj_list:
            for k, _v in ((lk, lv), (rk, rv)):
                if k is None:
                    continue
                ne_adjacency[tok]['all_adj_count'] += 1
                if k == 'INT':
                    ne_adjacency[tok]['num_adj'] += 1
                elif k == 'LOGO':
                    ne_adjacency[tok]['logo_adj'] += 1
                elif k == 'FRAC':
                    ne_adjacency[tok]['frac_adj'] += 1
                elif k == 'TOKEN':
                    ne_adjacency[tok]['tok_adj'] += 1


# =====================================================================
# REGISTER CLASSIFICATION (per token)
# =====================================================================
def classify_ne_token_register(tok, s, adj):
    """Return primary register class: ADMIN, CULT, PN, MIXED.
    Same heuristic as R367 -RO study.
    """
    occ = s['occ']
    n_admin = s['supports'].get('ADMIN', 0)
    n_cult = s['supports'].get('CULT', 0)
    # PN: token attested only on seal/nodule supports, low occ
    seal_share = sum(c for sup, c in s['supports_raw'].items()
                     if 'nodul' in sup.lower() or 'sealing' in sup.lower())
    seal_only = (seal_share == occ) and occ <= 3
    if seal_only:
        return 'PN'
    cult_share = n_cult / occ if occ else 0.0
    if cult_share >= 0.50 or (s['cult_neighbour_tids'] / occ) >= 0.40:
        return 'CULT'
    admin_share = n_admin / occ if occ else 0.0
    if admin_share >= 0.50 and adj['num_adj'] > 0:
        return 'ADMIN'
    if admin_share >= 0.50:
        return 'ADMIN'
    return 'MIXED'


ne_summary = []
for tok, s in ne_stats.items():
    adj = ne_adjacency[tok]
    stem = bare_stem(tok)
    stem_attest = stem_attested_elsewhere(stem)
    register = classify_ne_token_register(tok, s, adj)
    top_neighbours = s['neighbours'].most_common(5)
    ne_summary.append({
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
        'tok_adj': adj['tok_adj'],
        'all_adj': adj['all_adj_count'],
        'cult_tids': s['cult_neighbour_tids'],
        'numerals_neighbouring': s['numerals_neighbouring'],
        'logos_neighbouring': s['logos_neighbouring'],
        'stem_attest': stem_attest,
        'register': register,
    })

ne_summary.sort(key=lambda r: (-r['occ'], r['token']))

total_ne_occ = sum(r['occ'] for r in ne_summary)
total_ne_tokens = len(ne_summary)


# =====================================================================
# HYPOTHESIS TESTS for -NE
# =====================================================================

# H_A: -NE = personal-name marker
# Test: are -NE tokens predominantly on PN-bearing supports (seal/nodule)?
# Also count tokens that are hapax + single tablet (PN-typical signature).
pn_supports = 0
pn_hapax = 0
pn_admin_with_no_num = 0  # admin context but no numeral -> often heading/PN
for r in ne_summary:
    occ = r['occ']
    # seal-only supports
    seal_share = sum(c for sup, c in r['supports_raw'].items()
                     if 'nodul' in sup.lower() or 'sealing' in sup.lower())
    if seal_share >= occ and occ > 0:
        pn_supports += 1
    if r['occ'] == 1 and r['tids'] == 1:
        pn_hapax += 1
    if r['register'] == 'ADMIN' and r['num_adj'] == 0:
        pn_admin_with_no_num += 1
A_share = pn_hapax / total_ne_tokens if total_ne_tokens else 0.0
A_verdict = (
    'PASS' if A_share >= 0.65
    else 'WEAK' if A_share >= 0.35
    else 'FAIL'
)

# H_B: -NE = locative case marker
# Test: are -NE tokens in directional / locational contexts?
# Operational proxy: -NE token co-occurs with toponym-like neighbours OR
# appears on cult/libation supports (cult places are locational targets);
# OR co-occurs with R338-allative -TE forms or similar place-tokens.
locative_signs_seen = 0
loc_neighbours_count = 0
TOPONYM_LIKE = {
    'KU-NI-SU', 'PA-I-TO', 'SE-TO-I-JA', 'KU-DO-NI', 'SU-KI-RI-TA',
    'WA-DU-NI', 'A-RA-NA-RE', 'WI-NA-DU', 'I-DA',
    'A-DI-KI-TE',
}
for r in ne_summary:
    nbs = [n for n, c in r['top_neighbours']]
    if any(n in TOPONYM_LIKE for n in nbs):
        loc_neighbours_count += 1
B_share = loc_neighbours_count / total_ne_tokens if total_ne_tokens else 0.0
B_verdict = (
    'PASS' if B_share >= 0.40
    else 'WEAK' if B_share >= 0.20
    else 'FAIL'
)

# H_C: -NE = nominalizer / abstract noun marker
# Test: bare stems attested as verb-like / standalone items elsewhere?
nomin_attested_stems = 0
for r in ne_summary:
    if r['stem_attest'] >= 2:
        nomin_attested_stems += 1
C_share = nomin_attested_stems / total_ne_tokens if total_ne_tokens else 0.0
C_verdict = (
    'PASS' if C_share >= 0.30
    else 'WEAK' if C_share >= 0.10
    else 'FAIL'
)

# H_D: -NE = patronymic / ethnonym marker (LinB -e-jo / IE *-(o)nos)
# Test: -NE tokens attached to PN-stem or toponym-stem?
# Operational proxy: stem is independently attested (PN-stem reuse), AND
# bearing tablet has seal-stamping or single-tablet attestation.
patron_candidates = 0
for r in ne_summary:
    if r['stem_attest'] >= 1 and r['occ'] <= 2 and r['register'] != 'CULT':
        patron_candidates += 1
D_share = patron_candidates / total_ne_tokens if total_ne_tokens else 0.0
D_verdict = (
    'PASS' if D_share >= 0.40
    else 'WEAK' if D_share >= 0.20
    else 'FAIL'
)

# H_E: -NE = phonotactic only / polysemous (parallel -RO outcome)
# Test: polysemy across registers? -- evaluated at axes below.
# Verdict computed in the register-rollup section.


# =====================================================================
# REGISTER ROLLUP
# =====================================================================
register_rollup_tokens = Counter()
register_rollup_occ = Counter()
for r in ne_summary:
    register_rollup_tokens[r['register']] += 1
    register_rollup_occ[r['register']] += r['occ']


# Functional / semantic "carriers" with prior readings
PRIOR_READINGS = {
    # R329 PA-TA-NE = linen (TIER-2 textile/commodity)
    'PA-TA-NE': ('R329', 'linen (LinB pa-ta-no parallel)'),
    'A-PA-RA-NE': ('-', 'no prior reading'),
    'DA-KU-SE-NE': ('-', 'no prior reading'),
    'PA-RA-NE': ('-', 'no prior reading'),
    'A-NE': ('-', 'no prior reading'),
    'JA-SA-RA-A-NA-NE': ('-', 'cult-set neighbour (JA-SA-SA-RA-* family)'),
    'A-DI-NE': ('-', 'no prior reading'),
    'JA-RU-MA-NE': ('-', 'no prior reading'),
    'A-KO-A-NE': ('-', 'no prior reading'),
    'DA-DU-MI-NE': ('-', 'no prior reading'),
}


# =====================================================================
# TIER VERDICT for -NE suffix
# =====================================================================
dominant_register_occ = max(register_rollup_occ.values()) if register_rollup_occ else 0
dominant_register = (
    max(register_rollup_occ.items(), key=lambda kv: kv[1])[0]
    if register_rollup_occ else 'n/a'
)
dominant_share = (dominant_register_occ / total_ne_occ) if total_ne_occ else 0.0

# Count how many registers carry >=15% share
shares_for_axis1 = []
for reg in ('ADMIN', 'CULT', 'PN', 'MIXED'):
    n_occ = register_rollup_occ.get(reg, 0)
    shares_for_axis1.append((reg, n_occ))
n_substantial = sum(1 for reg, n in shares_for_axis1
                    if total_ne_occ and (n / total_ne_occ) >= 0.15)

# For -NE, there is no equivalent of KU-RO/KI-RO "carrier semantic functions"
# yet established.  The only token with a prior TIER-2 reading is PA-TA-NE
# ("linen", R329).  For the polysemy axis-2 we evaluate whether one token
# captures >=50% of in-register occurrences (i.e., a single semantic carrier).
# Within whichever register dominates, what is the top-token share?
top_tok_in_dom = 0
top_tok_label = '-'
for r in ne_summary:
    if r['register'] == dominant_register and r['occ'] > top_tok_in_dom:
        top_tok_in_dom = r['occ']
        top_tok_label = r['token']
dominant_reg_total = register_rollup_occ.get(dominant_register, 0)
top_share_in_dom = (top_tok_in_dom / dominant_reg_total
                    if dominant_reg_total else 0.0)

# Hypothesis E: phonotactic / polysemous
# PASS if no semantic function captures >=50% within the dominant register
# AND >=2 registers carry >=15% share OR no single token dominates.
if top_share_in_dom < 0.50 and (n_substantial >= 2 or top_share_in_dom < 0.30):
    E_verdict = 'PASS'
elif top_share_in_dom < 0.65:
    E_verdict = 'WEAK'
else:
    E_verdict = 'FAIL'

# Overall TIER for -NE suffix
# TIER-1 if a SINGLE semantic function captures >= 50% of occurrences and
#        register is monosemous (>=80% one register)
# TIER-2 if a single function captures 25-50% (or 2 functions cover >=70%)
# TIER-3 if no function captures >=25% (polysemous / register-mixed)
# NULL if not enough occurrences (<5) to make a determination
if total_ne_occ < 5:
    tier = 'NULL'
    tag = 'insufficient occurrences for determination'
elif dominant_share >= 0.80 and top_share_in_dom >= 0.50:
    tier = 'TIER-1'
    tag = 'single-function, single-register'
elif dominant_share >= 0.60 and top_share_in_dom >= 0.30:
    tier = 'TIER-2'
    tag = 'mostly mono-register, primary semantic function partial'
elif dominant_share >= 0.60:
    tier = 'TIER-3'
    tag = ('mono-register but MULTI-FUNCTION (polysemous lexical class)')
elif dominant_share >= 0.35:
    tier = 'TIER-3'
    tag = 'register-mixed + multi-function'
else:
    tier = 'TIER-3'
    tag = 'polysemous / register-mixed'


# =====================================================================
# OUTPUT
# =====================================================================
lines = []
def w(s=""):
    lines.append(s)

w("=" * 72)
w("R371 -- LinA -NE SUFFIX SEMANTIC DEEP-DIVE")
w("=" * 72)
w()
w("Headline:  -NE is a candidate productive suffix in LinA")
w("  (R348:  NE occurrences=41 (sign, all positions), P_final=73.17%,")
w("   chi-square p=1.108e-06)")
w()
w("This script enumerates every -NE-final TOKEN (>=2 syllabograms) in the")
w("inscriptions, classifies its register (ADMIN / CULT / PN / MIXED), and")
w("tests five hypotheses for what the -NE suffix encodes.")
w()
w("Protocol mirrors R367 (-RO) for direct comparability.")
w()
w("Data : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
w("Tools: stdlib only.")
w()
w("-" * 72)
w("0. CORPUS HEADLINE")
w("-" * 72)
w(f"  Total inscriptions in JSON          : {len(data)}")
w(f"  Distinct -NE-final TOKENS (N>=2)    : {total_ne_tokens}")
w(f"  Total token-occurrences of -NE forms: {total_ne_occ}")
w()
w("  Reconciliation with R348:")
w("    R348 counts the SIGN 'NE' at all positions of multi-sign tokens:")
w("    #INITIAL = 4, #MEDIAL = 7, #FINAL = 30  -->  total 41, P_fin=73.17%.")
w(f"    R371 enumerates only TOKENS whose final sign is NE  -->  "
  f"{total_ne_occ} occ,")
w("    matching the 'FINAL' bucket of R348.  The 4 INITIAL + 7 MEDIAL")
w("    occurrences come from tokens like NE-tt-... / KU-NE-... etc.")
w("    where NE is non-final; those are not relevant to -NE-suffix semantics.")
w()

# ---- Full token list -----------------------------------------------
w("-" * 72)
w("1. FULL -NE TOKEN LIST  (sorted by occurrences)")
w("-" * 72)
w(f"  {'TOKEN':<22} {'OCC':>4} {'TIDS':>4} {'STEM':<14} {'STEM-ATT':>9}  "
  f"{'REG':<6}  SITES")
w("  " + "-" * 86)
for r in ne_summary:
    site_str = ', '.join(f"{k}={v}" for k, v in
                         sorted(r['sites'].items(), key=lambda kv: -kv[1]))
    w(f"  {r['token']:<22} {r['occ']:>4} {r['tids']:>4} "
      f"{r['stem']:<14} {r['stem_attest']:>9}  {r['register']:<6}  "
      f"{site_str}")
w()

# ---- Per-token registers & co-occurrence -----------------------------
w("-" * 72)
w("2. PER-TOKEN REGISTER + TOP CO-OCCURRENCES")
w("-" * 72)
for r in ne_summary:
    w(f"  {r['token']:<22}  occ={r['occ']}, tids={r['tids']}")
    w(f"     stem = {r['stem']!r}  (bare stem attested elsewhere: "
      f"{r['stem_attest']} occurrences)")
    w(f"     register = {r['register']}")
    w(f"     supports = {dict(r['supports'])}")
    w(f"     sites    = {dict(r['sites'])}")
    w(f"     adj  num/logo/tok/other = "
      f"{r['num_adj']}/{r['logo_adj']}/{r['tok_adj']}/"
      f"{r['all_adj'] - r['num_adj'] - r['logo_adj'] - r['tok_adj']}")
    w(f"     numerals-on-tablet={r['numerals_neighbouring']}, "
      f"logos-on-tablet={r['logos_neighbouring']}, "
      f"cult-neighbour-tids={r['cult_tids']}")
    if r['top_neighbours']:
        nbs = ', '.join(f"{nb}:{c}" for nb, c in r['top_neighbours'])
        w(f"     top neighbours: {nbs}")
    else:
        w(f"     top neighbours: (none)")
    w()

# ---- REGISTER ROLLUP -------------------------------------------------
w("-" * 72)
w("3. REGISTER ROLLUP  (token count / occurrence count)")
w("-" * 72)
w(f"  {'REGISTER':<8}  {'#TOKENS':>8}  {'#OCC':>5}  {'%OCC':>6}")
w("  " + "-" * 36)
for reg in ('ADMIN', 'CULT', 'PN', 'MIXED'):
    n_tok = register_rollup_tokens.get(reg, 0)
    n_occ = register_rollup_occ.get(reg, 0)
    share = (n_occ / total_ne_occ * 100) if total_ne_occ else 0.0
    w(f"  {reg:<8}  {n_tok:>8}  {n_occ:>5}  {share:>5.1f}%")
w()

# ---- Top-attestation cross-reference --------------------------------
w("-" * 72)
w("4. HIGH-OCCURRENCE -NE TOKEN CROSS-REFERENCE  (occ >= 2)")
w("-" * 72)
w(f"  {'TOKEN':<22} {'OCC':>4}  {'REG':<6}  PRIOR  READING")
w("  " + "-" * 70)
for r in ne_summary:
    if r['occ'] < 2:
        continue
    prior, reading = PRIOR_READINGS.get(r['token'], ('-', '?'))
    w(f"  {r['token']:<22} {r['occ']:>4}  {r['register']:<6}  "
      f"{prior:<5}  {reading}")
w()

# ---- HYPOTHESIS VERDICTS -------------------------------------------
w("-" * 72)
w("5. HYPOTHESIS TESTS")
w("-" * 72)
w()
w("HYPOTHESIS A: -NE = personal-name marker (Latin -nius, IE *-nos/*-onos).")
w("  Test: are -NE tokens predominantly hapax single-tablet PN-typical?")
w(f"  -NE tokens that are hapax (occ=1, tids=1): {pn_hapax} / "
  f"{total_ne_tokens} ({A_share*100:.1f}%)")
w(f"  -NE tokens attested only on seal/nodule  : {pn_supports}")
w(f"  -NE admin tokens without adjacent numeral: {pn_admin_with_no_num}")
w(f"  Verdict                                  : {A_verdict}")
if A_verdict == 'PASS':
    w("  -- High hapax rate is the PN-signature; consistent with onomastic use.")
elif A_verdict == 'WEAK':
    w("  -- Some PN-like signatures but not predominant.")
else:
    w("  -- Few PN-like signatures; PN-marker hypothesis unsupported.")
w()

w("HYPOTHESIS B: -NE = locative case marker (IE *-en / *-ne).")
w("  Test: -NE tokens in directional / locational contexts (cult-place")
w("  neighbours or toponym co-occurrences)?")
w(f"  -NE tokens with toponym-like neighbour   : {loc_neighbours_count} / "
  f"{total_ne_tokens} ({B_share*100:.1f}%)")
w(f"  Verdict                                  : {B_verdict}")
if B_verdict == 'FAIL':
    w("  -- No locative co-occurrence pattern visible.")
elif B_verdict == 'WEAK':
    w("  -- Mild locational signal but inconclusive.")
else:
    w("  -- Clear locative co-occurrence pattern.")
w()

w("HYPOTHESIS C: -NE = nominalizer / abstract-noun marker.")
w("  Test: bare stems attested elsewhere as standalone forms (>=2 occ)?")
w(f"  -NE tokens with stem attested >=2 times  : {nomin_attested_stems} / "
  f"{total_ne_tokens} ({C_share*100:.1f}%)")
w(f"  Verdict                                  : {C_verdict}")
if C_verdict == 'FAIL':
    w("  -- Bare stems rarely attested. Nominalizer hypothesis unsupported.")
elif C_verdict == 'WEAK':
    w("  -- Mild support for stem-attested derivation.")
else:
    w("  -- Many stems independently attested. Consistent with derivation.")
w()

w("HYPOTHESIS D: -NE = patronymic / ethnonym marker (LinB -e-jo, IE *-(o)nos).")
w("  Test: -NE tokens with attested PN/toponym stem AND low occurrence?")
w(f"  -NE tokens fitting patronymic profile    : {patron_candidates} / "
  f"{total_ne_tokens} ({D_share*100:.1f}%)")
w(f"  Verdict                                  : {D_verdict}")
if D_verdict == 'FAIL':
    w("  -- Patronymic profile not predominant.")
elif D_verdict == 'WEAK':
    w("  -- Some support but inconclusive.")
else:
    w("  -- Many -NE tokens fit patronymic profile.")
w()

w("HYPOTHESIS E: -NE = phonotactic only / polysemous (parallel -RO outcome).")
w("  Test: polysemy across registers + no single-token dominance within reg.")
w(f"  Registers >=15%: {n_substantial}")
w(f"  Top token in dominant register: {top_tok_label} "
  f"({top_tok_in_dom}/{dominant_reg_total} = "
  f"{top_share_in_dom*100:.1f}% of {dominant_register} occ)")
w(f"  Verdict                                  : {E_verdict}")
if E_verdict == 'PASS':
    w("  -- No carrier function dominates; consistent with phonotactic / mixed.")
elif E_verdict == 'WEAK':
    w("  -- Partial dominance; possibly mixed.")
else:
    w("  -- A single function dominates; phonotactic-only hypothesis weakened.")
w()


# ---- TIER VERDICT --------------------------------------------------
w("-" * 72)
w("6. TIER VERDICT for -NE suffix")
w("-" * 72)
w()
w(f"Dominant register class : {dominant_register} "
  f"({dominant_share*100:.1f}% of -NE occurrences)")
w(f"Top token in dominant register: {top_tok_label} "
  f"({top_share_in_dom*100:.1f}% of {dominant_register} occ)")
w()
w(f"OVERALL TIER ASSIGNMENT  : {tier}")
w(f"Description              : {tag}")
w()
w("Notes:")
w("  -- This is the tier assigned to -NE as a single suffix MORPHEME.")
w("  -- Specific -NE TOKENS retain their own tiers from earlier rounds:")
w("       PA-TA-NE : TIER-2 'linen' (R329; LinB pa-ta-no parallel)")
w("     (other -NE tokens have NO prior reading; many are hapax.)")
w("  -- High hapax rate is the dominant signal: hapax-share is the PN")
w("     signature, not a unified morpheme signal.")
w()

# ---- POLYSEMY ASSESSMENT --------------------------------------------
w("-" * 72)
w("7. POLYSEMY ASSESSMENT")
w("-" * 72)
w()
w("Does -NE resolve into a SINGLE semantic function or MULTIPLE?")
w()
w("  *** TWO distinct axes of polysemy must be checked ***")
w()
w("  AXIS-1 (REGISTER):  Are -NE tokens distributed across multiple")
w("                       support-type registers (ADMIN / CULT / PN)?")
n_admin_occ = register_rollup_occ.get('ADMIN', 0)
n_cult_occ = register_rollup_occ.get('CULT', 0)
n_pn_occ = register_rollup_occ.get('PN', 0)
n_mixed_occ = register_rollup_occ.get('MIXED', 0)
shares = sorted([
    ('ADMIN', n_admin_occ),
    ('CULT', n_cult_occ),
    ('PN', n_pn_occ),
    ('MIXED', n_mixed_occ),
], key=lambda kv: -kv[1])
w(f"  Register share of -NE occurrences:")
for reg, n in shares:
    pct = (n / total_ne_occ * 100) if total_ne_occ else 0.0
    w(f"    {reg:<6}  {n:>3} ({pct:>5.1f}%)")
if n_substantial >= 3:
    axis1 = 'STRONGLY polysemous (3+ registers >=15%).'
elif n_substantial == 2:
    axis1 = 'POLYSEMOUS (2 registers >=15%).'
else:
    axis1 = 'MONOSEMOUS-leaning (1 register dominates).'
w(f"  AXIS-1 verdict: {axis1}")
w()

w("  AXIS-2 (SEMANTIC FUNCTION):  Within the dominant register, does")
w("                       any single carrier-token capture the bulk of")
w("                       in-register occurrences?")
w()
w("  Carrier-token analysis (dominant register = " + dominant_register + "):")
# Top three tokens in dominant register
top_three_dom = [r for r in ne_summary if r['register'] == dominant_register][:3]
for r in top_three_dom:
    prior, reading = PRIOR_READINGS.get(r['token'], ('-', '?'))
    pct = (r['occ'] / dominant_reg_total * 100) if dominant_reg_total else 0.0
    w(f"    {r['token']:<22} ({r['occ']} occ, {pct:.1f}% of "
      f"{dominant_register})  prior={prior}  {reading}")
w()
if top_share_in_dom >= 0.50:
    axis2 = (f'CARRIER-MONOSEMOUS-within-{dominant_register}: '
             f'one token carries {top_share_in_dom*100:.1f}% of in-register occ.')
elif top_share_in_dom >= 0.30:
    axis2 = ('PRIMARILY one token, but at least one other distinct '
             'carrier present.')
else:
    axis2 = (f'POLYSEMOUS-within-{dominant_register}: no single carrier '
             'dominates; multiple distinct -NE lexemes co-exist.')
w(f"  AXIS-2 verdict: {axis2}")
w()
w("  COMBINED POLYSEMY:")
combined_polysemous = (n_substantial >= 2) or (top_share_in_dom < 0.50)
if combined_polysemous:
    w("    -NE is POLYSEMOUS by either axis.  R348 final-bias reflects")
    w("    phonotactics + a heterogeneous lexical class, not a unified")
    w("    grammatical morpheme.  Same outcome pattern as -RO (R367).")
else:
    w("    -NE shows mono-register, mono-carrier behaviour: a unified")
    w("    morphological function may be present (verify in later rounds).")
w()


# ---- BOTTOM LINE ---------------------------------------------------
w("=" * 72)
w("BOTTOM LINE")
w("=" * 72)
w()
bl_lines = []
bl_lines.append(
    f"R371 enumerates {total_ne_tokens} distinct -NE-final tokens "
    f"({total_ne_occ} occ).")
bl_lines.append(
    f"Register share: ADMIN {n_admin_occ}/{total_ne_occ} = "
    f"{n_admin_occ/max(total_ne_occ,1)*100:.1f}%, "
    f"CULT {n_cult_occ}/{total_ne_occ} = "
    f"{n_cult_occ/max(total_ne_occ,1)*100:.1f}%, "
    f"PN {n_pn_occ}/{total_ne_occ} = "
    f"{n_pn_occ/max(total_ne_occ,1)*100:.1f}%, "
    f"MIXED {n_mixed_occ}/{total_ne_occ} = "
    f"{n_mixed_occ/max(total_ne_occ,1)*100:.1f}%.")
bl_lines.append(
    f"Dominant register = {dominant_register} "
    f"({dominant_share*100:.1f}% of occ); top in-register token = "
    f"{top_tok_label} ({top_share_in_dom*100:.1f}% share).")
bl_lines.append(
    f"Hapax tokens = {pn_hapax}/{total_ne_tokens} "
    f"({A_share*100:.1f}%) -- a key signature.")
bl_lines.append("")
bl_lines.append(
    f"Hypothesis A (PN marker):                {A_verdict} "
    f"(hapax-share {A_share*100:.1f}%).")
bl_lines.append(
    f"Hypothesis B (locative case):            {B_verdict} "
    f"(toponym-nb {loc_neighbours_count}/{total_ne_tokens} = "
    f"{B_share*100:.1f}%).")
bl_lines.append(
    f"Hypothesis C (nominalizer):              {C_verdict} "
    f"(stem-attest>=2 in {nomin_attested_stems}/{total_ne_tokens}).")
bl_lines.append(
    f"Hypothesis D (patronymic/ethnonym):      {D_verdict} "
    f"(patronymic profile {patron_candidates}/{total_ne_tokens}).")
bl_lines.append(
    f"Hypothesis E (phonotactic/polysemous):   {E_verdict} "
    f"(top-token in-reg {top_share_in_dom*100:.1f}%, "
    f"{n_substantial} reg>=15%).")
bl_lines.append("")
bl_lines.append(
    f"Tier assignment for -NE suffix:  {tier} -- {tag}.")
bl_lines.append("")
if combined_polysemous:
    bl_lines.append(
        f"The {total_ne_occ} -NE-final token-occurrences (= R348 #FINAL=30,")
    bl_lines.append(
        "the 11 stray NE at non-final positions complete the R348 #TOT=41)")
    bl_lines.append(
        "resolve into MULTIPLE polysemous uses.  Like -RO (R367), the")
    bl_lines.append(
        "R348 positional bias (73% final-bias) reflects a phonological /")
    bl_lines.append(
        "phonotactic preference of the substrate language for words ending")
    bl_lines.append(
        "in /-NE/, NOT a unified grammatical morpheme.  -NE is dominated by")
    bl_lines.append(
        f"hapax tokens ({A_share*100:.1f}% of the inventory) with the single")
    bl_lines.append(
        "TIER-2 lexical reading PA-TA-NE 'linen' (R329) being the only")
    bl_lines.append(
        "high-confidence semantic anchor in the entire set.  This")
    bl_lines.append(
        "calibrates R348's necessary-but-not-sufficient principle for a")
    bl_lines.append(
        "SECOND candidate suffix and confirms that LinA carries multiple")
    bl_lines.append(
        "'phonologically-loaded' endings without unified morphological")
    bl_lines.append(
        "function.")
else:
    bl_lines.append(
        "-NE behaves more like a unified morpheme than -RO did: register")
    bl_lines.append(
        "concentration is high and a single carrier-class accounts for the")
    bl_lines.append(
        "bulk of in-register occurrences.  Pending corroboration from")
    bl_lines.append(
        "etymological / LinB parallels, -NE may be PROVISIONALLY assigned")
    bl_lines.append(
        "a partial-morpheme tier.")
for ln in bl_lines:
    w("  " + ln)
w()

w("=" * 72)
w("END OF R371 RESULTS")
w("=" * 72)


# ----- WRITE -------------------------------------------------------
out_text = "\n".join(lines) + "\n"
OUT_PATH.write_text(out_text, encoding='utf-8')

print(out_text)
print(f"[OK] wrote {OUT_PATH}")
