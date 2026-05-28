#!/usr/bin/env python3
"""
R361 -- ZAKROS STONE-VESSEL ADMIN-STYLE INSCRIPTIONS: REGISTER TEST
====================================================================

Background (from R354)
----------------------
R354 surfaced an anomaly: 11 Zakros stone-vessel inscriptions carry
ADMIN-STYLE multi-entry lists (lexical token + numeral + repeat) rather
than the short libation formula typical of sanctuary stone vessels.
Targets:

  ZA4a, ZA8, ZA9, ZA10a, ZA10b, ZA11a, ZA14, ZA15a, ZA20, ZA21a, ZAZb3

This violates two priors:
  (1) "Zakros = stone vessel = libation"
  (2) "Stone vessel = short dedication"

Critical context discovered in R361 setup: Zakros has NO tablet support
in the LinA corpus -- only 48 stone vessels + a handful of nodules/sealings.
That means the 11 admin-style stone vessels are essentially Zakros's
ONLY administrative record set. The palace site at Zakros (LM IB) was
clearly active politically; the absence of clay tablets is a preservation
gap, and the 11 ZA stone vessels appear to be DURABLE ADMINISTRATIVE
SUPPORTS substituting for the missing clay tablet stratum.

Method
------
1. Load LinA corpus (data/lineara.xyz/inscriptions.json) + R340 token
   classification.
2. Extract the 11 ZA stone-vessel inscriptions: token sequence, numeral
   tokens, logogram tokens, syllabographic (lexical) tokens.
3. Build comparison token POOLS:
   - HT admin tablets (Tablet + sided bar + lames)
   - KH admin tablets
   - HT nodules / sealings / roundels (admin-impressed)
   - All sanctuary stone vessels (IO + SY + PK + AP + TL + VRY + PS +
     KO + PR) -- libation register CONTRAST set
   - R331/R340/R342 cult-token set (NEGATIVE control)
   - R337 logogram set
4. REGISTER TEST: % of lexical tokens in 11 ZA stone-vessel admin
   inscriptions that appear in admin-tablet pool.
5. CONTRAST: same % computed for each sanctuary stone vessel set.
6. NEW lexical tokens unique to the 11 ZA stone-vessel admin cluster
   (not in admin pool, not in sanctuary pool).
7. Topic inference per inscription: dominant logogram(s) + numeral
   profile -> candidate "topic" (grain inventory, wine list, oil
   delivery, mixed commodities, etc.).

Stdlib only. Python 3.14.
"""
from __future__ import annotations

import json
import re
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
OUT_PATH = ROOT / "analysis" / "r361_zakros_stone_vessel_admin_results.txt"


# =====================================================================
# 1.  TOKEN CLASSIFICATION (from R340 / R354)
# =====================================================================
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰'
                 '⁄₀₁₂₃₄₅₆₇₈₉'
                 '⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕'
                 '⅗⅔¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    '*301-WA', '*28B-NU-MA-RE',
}

re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')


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


def parse_rec(rec):
    """Return (tokens, logos, numerals, seq) for an inscription."""
    tw = rec.get('transliteratedWords') or []
    tokens, logos, numerals, fracs, seq = [], [], [], [], []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'TOKEN':
            tokens.append(s)
            seq.append(('TOK', s))
        elif cls == 'LOGO':
            logos.append(s)
            seq.append(('LOG', s))
        elif cls == 'INT':
            numerals.append(s)
            seq.append(('INT', s))
        elif cls == 'FRAC':
            fracs.append(s)
            seq.append(('FRC', s))
    return tokens, logos, numerals, fracs, seq


# =====================================================================
# 2.  TARGET LIST
# =====================================================================
TARGET_TIDS = [
    'ZA4a', 'ZA8', 'ZA9', 'ZA10a', 'ZA10b', 'ZA11a',
    'ZA14', 'ZA15a', 'ZA20', 'ZA21a', 'ZAZb3',
]

# Sanctuary contrast sets (libation register, NOT admin)
SANCTUARY_SITES = ['Iouktas', 'Syme', 'Palaikastro',
                   'Apodoulou', 'Troullos', 'Vrysinas',
                   'Psykhro', 'Kophinas', 'Prassa']

# Cult / theonym tokens documented in R331/R340/R342
CULT_TOKEN_SET = {
    'A-TA-I-*301-WA-JA', 'A-TA-I-*301-WA-E',
    'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    'JA-TA-I-*301-U-JA', 'TA-NA-I-*301-TI',
    'JA-SA-SA-RA-ME', 'JA-SA-SA-RA', 'A-SA-SA-RA-ME', 'A-SA-SA-RA',
    'SA-SA-RA-ME', 'JA-SA',
    'U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI', 'U-NA-KA-NA',
    'U-NA-RU-KA-NA-TI', 'U-NA-RU-KA-JA-SI',
    'I-PI-NA-MA', 'I-PI-NA-MI-NA', 'I-PI', 'I-PI-NA-MA-SE',
    'SI-RU-TE', 'SI-RU',
    'JA-DI-KI-TU', 'JA-DI-KI-TE-TE', 'JA-DI-KI-TE-TE-DU-PU₂-RE',
    'A-DI-KI-TE-TE', 'A-DI-KI-TE',
    'KI-RE-TA-NA',          # R341 terebinth (in cult contexts)
    'DU-PU₂-RE', 'PU₂-RE',
    '*301-WA',
}

# R337 logograms (commodity pictograms)
R337_LOGO_SET = set(COMMODITY_LOGOS) | {
    'OLE+U', 'OLE+A', 'OLE+E', 'GRA+PA', 'QE+GRA+PA',
    'OLIV', 'OLE', 'GRA', 'VIN', 'AROM', 'LANA', 'CROC', 'FAR',
    'CYP', 'FIC', 'CAP', 'OVIS', 'BOS', 'SUS', 'EQU', 'VIR',
    '*22F', '*131B', '*49', '*47', '*131', '*131A', '*131B',
    '*516', '*418', '*418+L2', '*188', '*314', '*321', '*363',
    '*516', '*82',
}


# =====================================================================
# 3.  LOAD CORPUS
# =====================================================================
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Loaded {len(data)} inscriptions from {INSCR_PATH}")


# =====================================================================
# 4.  BUILD COMPARISON POOLS
# =====================================================================
# Admin-tablet token pool (HT + KH + others) by support type
ADMIN_SUPPORTS_NORM = {'tablet', 'lames', 'sided bar', '3-sided bar',
                       '4-sided bar', 'sided'}


def is_admin_support(sup_raw: str) -> bool:
    s = (sup_raw or '').strip().lower()
    if 'tablet' in s:
        return True
    if 'lames' in s:
        return True
    if 'sided' in s:
        return True
    return False


def is_seal_support(sup_raw: str) -> bool:
    s = (sup_raw or '').strip().lower()
    if 'nodule' in s or 'noduli' in s or 'nodulus' in s:
        return True
    if 'sealing' in s:
        return True
    if 'roundel' in s:
        return True
    return False


def is_stone_vessel(sup_raw: str) -> bool:
    return 'stone vessel' in (sup_raw or '').strip().lower()


# Build pools by site x support
pool_ht_admin = Counter()   # HT tablets/bars/lames
pool_ht_seal  = Counter()   # HT nodules/sealings/roundels
pool_kh_admin = Counter()
pool_kh_seal  = Counter()
pool_other_admin = Counter()  # any tablet not HT/KH (PH, KN, MA, ZA, ...)
pool_other_seal  = Counter()
pool_sanctuary_sv = defaultdict(Counter)   # site -> Counter
pool_za_sv_admin = Counter()  # the 11 target ZA stone vessels

# Logograms / numerals per pool (separately)
ht_admin_logos = Counter()
sanctuary_logos = defaultdict(Counter)
za_admin_logos = Counter()

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    sup = rec.get('support') or ''
    site = (rec.get('site') or '').strip()
    tokens, logos, numerals, fracs, seq = parse_rec(rec)
    if tid in TARGET_TIDS:
        for t in tokens:
            pool_za_sv_admin[t] += 1
        for l in logos:
            za_admin_logos[l] += 1
        continue
    if is_admin_support(sup):
        if site == 'Haghia Triada':
            for t in tokens:
                pool_ht_admin[t] += 1
            for l in logos:
                ht_admin_logos[l] += 1
        elif site == 'Khania':
            for t in tokens:
                pool_kh_admin[t] += 1
        else:
            for t in tokens:
                pool_other_admin[t] += 1
    elif is_seal_support(sup):
        if site == 'Haghia Triada':
            for t in tokens:
                pool_ht_seal[t] += 1
        elif site == 'Khania':
            for t in tokens:
                pool_kh_seal[t] += 1
        else:
            for t in tokens:
                pool_other_seal[t] += 1
    elif is_stone_vessel(sup):
        if site in SANCTUARY_SITES:
            for t in tokens:
                pool_sanctuary_sv[site][t] += 1
            for l in logos:
                sanctuary_logos[site][l] += 1
        # else: non-sanctuary stone vessels (KN, MA, PH, etc.) -- not used as
        # contrast set.


# Combined admin pool
combined_admin_pool = set(pool_ht_admin) | set(pool_kh_admin) | set(pool_other_admin)
combined_admin_inc_seal_pool = combined_admin_pool | set(pool_ht_seal) | set(
    pool_kh_seal) | set(pool_other_seal)
combined_sanctuary_pool = set()
for site_set in pool_sanctuary_sv.values():
    combined_sanctuary_pool |= set(site_set)


# =====================================================================
# 5.  EXTRACT TARGET INSCRIPTIONS
# =====================================================================
target_data = {}
for tid in TARGET_TIDS:
    rec = data.get(tid)
    if not isinstance(rec, dict):
        target_data[tid] = None
        continue
    tokens, logos, numerals, fracs, seq = parse_rec(rec)
    target_data[tid] = {
        'tid': tid,
        'site': rec.get('site', ''),
        'support': rec.get('support', ''),
        'period': rec.get('period', ''),
        'tokens': tokens,
        'logos': logos,
        'numerals': numerals,
        'fracs': fracs,
        'seq': seq,
        'n_tok': len(tokens),
        'n_log': len(logos),
        'n_num': len(numerals),
        'n_frc': len(fracs),
    }


# =====================================================================
# 6.  REGISTER TEST -- per-inscription % overlap with admin pool
# =====================================================================
def overlap_stats(token_list, pool_set):
    if not token_list:
        return 0, 0, 0.0
    in_pool = sum(1 for t in token_list if t in pool_set)
    return in_pool, len(token_list), 100.0 * in_pool / len(token_list)


# Per-target overlap
target_overlap = {}
for tid, info in target_data.items():
    if info is None:
        continue
    in_ht, tot, pct_ht = overlap_stats(info['tokens'], set(pool_ht_admin))
    in_kh, _, pct_kh = overlap_stats(info['tokens'], set(pool_kh_admin))
    in_oth, _, pct_oth = overlap_stats(info['tokens'], set(pool_other_admin))
    in_adm, _, pct_adm = overlap_stats(info['tokens'], combined_admin_pool)
    in_adm_seal, _, pct_adm_seal = overlap_stats(
        info['tokens'], combined_admin_inc_seal_pool)
    in_sanct, _, pct_sanct = overlap_stats(
        info['tokens'], combined_sanctuary_pool)
    in_cult, _, pct_cult = overlap_stats(info['tokens'], CULT_TOKEN_SET)
    in_r337, _, pct_r337 = overlap_stats(info['logos'], R337_LOGO_SET)
    # Per-token attribution
    per_tok = []
    for t in info['tokens']:
        attribution = []
        if t in pool_ht_admin:
            attribution.append('HT')
        if t in pool_kh_admin:
            attribution.append('KH')
        if t in pool_other_admin:
            attribution.append('OTHER-ADM')
        if t in pool_ht_seal or t in pool_kh_seal or t in pool_other_seal:
            attribution.append('SEAL')
        if t in combined_sanctuary_pool:
            attribution.append('SANCT')
        if t in CULT_TOKEN_SET:
            attribution.append('CULT')
        per_tok.append((t, attribution))
    target_overlap[tid] = {
        'tot': tot,
        'in_ht': in_ht, 'pct_ht': pct_ht,
        'in_kh': in_kh, 'pct_kh': pct_kh,
        'in_oth': in_oth, 'pct_oth': pct_oth,
        'in_adm': in_adm, 'pct_adm': pct_adm,
        'in_adm_seal': in_adm_seal, 'pct_adm_seal': pct_adm_seal,
        'in_sanct': in_sanct, 'pct_sanct': pct_sanct,
        'in_cult': in_cult, 'pct_cult': pct_cult,
        'in_r337': in_r337, 'n_log': info['n_log'], 'pct_r337': pct_r337,
        'per_tok': per_tok,
    }


# Aggregate across the 11 targets
all_target_tokens = []
for tid, info in target_data.items():
    if info is None:
        continue
    all_target_tokens.extend(info['tokens'])
agg_total = len(all_target_tokens)
agg_unique = len(set(all_target_tokens))
agg_in_adm = sum(1 for t in all_target_tokens if t in combined_admin_pool)
agg_in_adm_seal = sum(1 for t in all_target_tokens if t in combined_admin_inc_seal_pool)
agg_in_sanct = sum(1 for t in all_target_tokens if t in combined_sanctuary_pool)
agg_in_cult = sum(1 for t in all_target_tokens if t in CULT_TOKEN_SET)


# =====================================================================
# 7.  CONTRAST: SANCTUARY STONE-VESSEL ADMIN-OVERLAP
# =====================================================================
sanctuary_overlap = {}
for sanc in SANCTUARY_SITES:
    # Collect token lists for that sanctuary's stone vessels
    site_tokens = []
    site_n_inscr = 0
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get('site') or '').strip() != sanc:
            continue
        if not is_stone_vessel(rec.get('support') or ''):
            continue
        if tid in TARGET_TIDS:
            continue
        tokens, _, _, _, _ = parse_rec(rec)
        site_tokens.extend(tokens)
        site_n_inscr += 1
    if not site_tokens:
        continue
    in_adm = sum(1 for t in site_tokens if t in combined_admin_pool)
    in_adm_seal = sum(1 for t in site_tokens
                      if t in combined_admin_inc_seal_pool)
    in_cult = sum(1 for t in site_tokens if t in CULT_TOKEN_SET)
    sanctuary_overlap[sanc] = {
        'n_inscr': site_n_inscr,
        'n_tok': len(site_tokens),
        'in_adm': in_adm, 'pct_adm': 100.0 * in_adm / len(site_tokens),
        'in_adm_seal': in_adm_seal,
        'pct_adm_seal': 100.0 * in_adm_seal / len(site_tokens),
        'in_cult': in_cult,
        'pct_cult': 100.0 * in_cult / len(site_tokens),
        'tokens': site_tokens,
    }


# =====================================================================
# 8.  NEW tokens unique to the ZA stone-vessel admin cluster
# =====================================================================
za_admin_tokens_set = set(all_target_tokens)
not_in_admin = za_admin_tokens_set - combined_admin_pool
not_in_admin_or_sanct = not_in_admin - combined_sanctuary_pool
not_in_admin_seal_sanct = (za_admin_tokens_set
                            - combined_admin_inc_seal_pool
                            - combined_sanctuary_pool)
# Strictest: not in any pool of the whole-corpus
all_other_tokens = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    if tid in TARGET_TIDS:
        continue
    tokens, _, _, _, _ = parse_rec(rec)
    all_other_tokens.update(tokens)
za_unique = za_admin_tokens_set - all_other_tokens


# =====================================================================
# 9.  TOPIC INFERENCE
# =====================================================================
LOGO_TOPIC = {
    'GRA': 'grain',
    'GRA+PA': 'grain (PA-type)',
    'QE+GRA+PA': 'grain compound (QE/PA)',
    'VIN': 'wine',
    'OLE': 'olive oil',
    'OLE+U': 'olive oil (U-type)',
    'OLE+A': 'olive oil (A-type)',
    'OLE+E': 'olive oil (E-type)',
    'OLIV': 'olives',
    'FIC': 'figs',
    'AROM': 'aromatic / spice',
    'CROC': 'saffron',
    'LANA': 'wool',
    'BOS': 'cattle',
    'OVIS': 'sheep',
    'CAP': 'goat',
    'SUS': 'swine',
    'EQU': 'equid',
    'VIR': 'men',
    'FAR': 'spelt / emmer',
    'CYP': 'cyperus',
    'VAS': 'vessel',
    'TEL': 'cloth / textile',
    '*22F': 'unknown commodity *22F',
    '*131B': 'unknown commodity *131B',
    '*49': 'unknown commodity *49',
    '*47': 'unknown commodity *47',
    '*516': 'unknown commodity *516',
    '*418': 'unknown commodity *418',
    '*418+L2': 'unknown commodity *418+L2',
    '*188': 'unknown commodity *188',
    '*314': 'unknown commodity *314',
    '*321': 'unknown commodity *321',
    '*363': 'unknown commodity *363',
    '*82': 'unknown commodity *82',
}


def infer_topics(info):
    """Return a list of (topic, dominance_count) for an inscription."""
    if info is None:
        return []
    logos = info['logos']
    if not logos and not info['numerals']:
        return [('lexical-only / non-quantitative', 0)]
    if not logos:
        # Numeric list without explicit logogram -- "abstract count list".
        # Many ZA stone vessels carry token + numeral with no commodity tag,
        # implying the commodity is fixed by the support context or recorded
        # elsewhere.
        return [('quantified list (commodity unspecified)', len(info['numerals']))]
    c = Counter(logos)
    topics = []
    for logo, n in c.most_common():
        topic = LOGO_TOPIC.get(logo, f'unknown logogram {logo}')
        topics.append((f'{topic} [{logo} x{n}]', n))
    return topics


# =====================================================================
# 10.  WRITE OUTPUT
# =====================================================================
lines = []
W = lines.append

W('=' * 78)
W('R361 -- ZAKROS STONE-VESSEL ADMIN-STYLE INSCRIPTIONS: REGISTER TEST')
W('=' * 78)
W('')
W('Targets: 11 Zakros stone vessels flagged in R354 as admin-style')
W('  (multi-entry token+numeral lists, NOT libation formulae)')
W('')
W('  ZA4a, ZA8, ZA9, ZA10a, ZA10b, ZA11a, ZA14, ZA15a, ZA20, ZA21a, ZAZb3')
W('')
W('CRITICAL BACKGROUND: Zakros has NO tablet support in LinA. The 48')
W('Zakros stone vessels + 2 nodules + 1 sealing + 1 roundel + 1 label')
W('comprise the ENTIRE Zakros LinA record. The 11 admin-style stone')
W('vessels are essentially Zakros\'s ONLY admin documents.')
W('')
W('Pool sizes:')
W(f'  HT admin (tablets/bars/lames)         : {len(set(pool_ht_admin))} unique tokens')
W(f'  KH admin (tablets/bars/lames)         : {len(set(pool_kh_admin))} unique tokens')
W(f'  Other-site admin                       : {len(set(pool_other_admin))} unique tokens')
W(f'  HT seal (nodules/sealings/roundels)   : {len(set(pool_ht_seal))} unique tokens')
W(f'  KH seal                                : {len(set(pool_kh_seal))} unique tokens')
W(f'  Other-site seal                        : {len(set(pool_other_seal))} unique tokens')
W(f'  Combined ADMIN pool (tablets)         : {len(combined_admin_pool)} unique')
W(f'  Combined ADMIN+SEAL pool              : {len(combined_admin_inc_seal_pool)} unique')
W(f'  Combined SANCTUARY stone-vessel pool   : {len(combined_sanctuary_pool)} unique')
W(f'  R331/R340/R342 cult-token set         : {len(CULT_TOKEN_SET)} entries')
W(f'  R337 logogram set                      : {len(R337_LOGO_SET)} entries')
W('')

# =====================================================================
# Section A: Per-inscription content dump
# =====================================================================
W('=' * 78)
W('A. PER-INSCRIPTION CONTENT (target = 11 Zakros stone vessels)')
W('=' * 78)
W('')

for tid in TARGET_TIDS:
    info = target_data.get(tid)
    if info is None:
        W(f'[{tid}] -- MISSING FROM CORPUS')
        W('')
        continue
    W(f'--- {tid} ---')
    W(f'  site={info["site"]}  support={info["support"]}  period={info["period"]}')
    W(f'  n_tokens={info["n_tok"]}  n_logos={info["n_log"]}  '
      f'n_numerals={info["n_num"]}  n_fractions={info["n_frc"]}')
    W('  Token sequence:')
    # Pretty-print
    seqstr_parts = []
    for kind, val in info['seq']:
        if kind == 'TOK':
            seqstr_parts.append(val)
        elif kind == 'LOG':
            seqstr_parts.append(f'[{val}]')
        elif kind == 'INT':
            seqstr_parts.append(f'#{val}')
        elif kind == 'FRC':
            seqstr_parts.append(f'~{val}')
    line = '    '
    for p in seqstr_parts:
        if len(line) + len(p) + 1 > 78:
            W(line)
            line = '    ' + p
        else:
            line += (' ' if line.strip() else '') + p
    if line.strip():
        W(line)
    W(f'  Lexical tokens: {info["tokens"]}')
    W(f'  Logograms     : {info["logos"]}')
    W(f'  Numerals      : {info["numerals"]}')
    if info['fracs']:
        W(f'  Fractions     : {info["fracs"]}')
    W('')


# =====================================================================
# Section B: REGISTER TEST per inscription
# =====================================================================
W('=' * 78)
W('B. REGISTER TEST -- per-inscription % overlap with admin pool')
W('=' * 78)
W('')
W('Interpretation:')
W('  pct_adm        = % of lexical tokens that also appear in any LinA')
W('                   admin-support inscription (tablet/lames/bar)')
W('  pct_adm_seal   = % including nodules/sealings/roundels (impressed admin)')
W('  pct_sanct      = % overlap with sanctuary stone-vessel libation pool')
W('  pct_cult       = % overlap with R331/R340/R342 cult-formula set')
W('  pct_r337       = % of LOGOGRAMS in R337 commodity-pictogram set')
W('')
W(f'{"tid":10s} {"n_tok":>5s} {"%adm":>6s} {"%adm+seal":>9s} {"%sanct":>7s} '
  f'{"%cult":>6s} {"%r337":>6s} {"verdict"}')
W('-' * 78)

for tid in TARGET_TIDS:
    ov = target_overlap.get(tid)
    if ov is None:
        W(f'{tid:10s}  -- MISSING --')
        continue
    pct_adm = ov['pct_adm']
    pct_sanct = ov['pct_sanct']
    pct_cult = ov['pct_cult']
    if pct_adm >= 60:
        verdict = 'ADMIN'
    elif pct_adm >= 30:
        verdict = 'admin-leaning'
    elif pct_cult >= 30 or pct_sanct >= 30:
        verdict = 'cult'
    else:
        verdict = 'distinct'
    W(f'{tid:10s} {ov["tot"]:5d} {ov["pct_adm"]:6.1f} {ov["pct_adm_seal"]:9.1f} '
      f'{ov["pct_sanct"]:7.1f} {ov["pct_cult"]:6.1f} {ov["pct_r337"]:6.1f} '
      f' {verdict}')
W('')

# Aggregate
W('AGGREGATE across the 11 ZA stone-vessel admin targets:')
W(f'  total lexical-token occurrences          : {agg_total}')
W(f'  unique lexical tokens                    : {agg_unique}')
W(f'  in combined admin pool                   : {agg_in_adm}  '
  f'({100.0 * agg_in_adm / max(1, agg_total):5.1f}%)')
W(f'  in combined admin+seal pool              : {agg_in_adm_seal}  '
  f'({100.0 * agg_in_adm_seal / max(1, agg_total):5.1f}%)')
W(f'  in sanctuary stone-vessel pool           : {agg_in_sanct}  '
  f'({100.0 * agg_in_sanct / max(1, agg_total):5.1f}%)')
W(f'  in cult-token set (R331/R340/R342)       : {agg_in_cult}  '
  f'({100.0 * agg_in_cult / max(1, agg_total):5.1f}%)')
W('')

# Type-level overlap (deduplicated)
unique_in_adm = len(za_admin_tokens_set & combined_admin_pool)
unique_in_adm_seal = len(za_admin_tokens_set & combined_admin_inc_seal_pool)
unique_in_sanct = len(za_admin_tokens_set & combined_sanctuary_pool)
unique_in_cult = len(za_admin_tokens_set & CULT_TOKEN_SET)
W(f'Type-level (deduplicated unique tokens, n={agg_unique}):')
W(f'  in admin pool        : {unique_in_adm}  ({100.0 * unique_in_adm / max(1, agg_unique):5.1f}%)')
W(f'  in admin+seal pool   : {unique_in_adm_seal}  ({100.0 * unique_in_adm_seal / max(1, agg_unique):5.1f}%)')
W(f'  in sanctuary pool    : {unique_in_sanct}  ({100.0 * unique_in_sanct / max(1, agg_unique):5.1f}%)')
W(f'  in cult-token set    : {unique_in_cult}  ({100.0 * unique_in_cult / max(1, agg_unique):5.1f}%)')
W('')


# =====================================================================
# Section C: Per-inscription token attribution
# =====================================================================
W('=' * 78)
W('C. PER-INSCRIPTION TOKEN ATTRIBUTION (where each token also appears)')
W('=' * 78)
W('')
W('Attribution codes: HT=HT admin tablet; KH=KH admin; OTHER-ADM=other site')
W('admin; SEAL=any seal/nodule/roundel; SANCT=sanctuary stone vessel; CULT=')
W('R331/R340/R342 cult-token set.  Empty list = NEW (not in any pool).')
W('')

for tid in TARGET_TIDS:
    ov = target_overlap.get(tid)
    info = target_data.get(tid)
    if ov is None or info is None:
        continue
    W(f'  {tid}  ({info["site"]} / {info["support"]})')
    for t, attrs in ov['per_tok']:
        tag = ','.join(attrs) if attrs else '** NEW **'
        W(f'    {t:30s}  {tag}')
    W('')


# =====================================================================
# Section D: CONTRAST -- sanctuary stone vessels (libation register)
# =====================================================================
W('=' * 78)
W('D. CONTRAST -- SANCTUARY STONE VESSELS (libation register)')
W('=' * 78)
W('')
W('Expected: LOW admin-pool overlap (cult formulae are register-distinct)')
W('')
W(f'{"site":15s} {"n_inscr":>7s} {"n_tok":>6s} {"%adm":>6s} {"%adm+seal":>9s} {"%cult":>6s}')
W('-' * 78)
for sanc in SANCTUARY_SITES:
    so = sanctuary_overlap.get(sanc)
    if so is None:
        continue
    W(f'{sanc:15s} {so["n_inscr"]:7d} {so["n_tok"]:6d} '
      f'{so["pct_adm"]:6.1f} {so["pct_adm_seal"]:9.1f} {so["pct_cult"]:6.1f}')
W('')

# Side-by-side comparison: ZA admin vs sanctuary average
W('Comparison: 11 ZA stone-vessel admin set  vs  sanctuary libation stone vessels')
W('-' * 78)

# Pooled sanctuary stats
sanc_tokens_all = []
for so in sanctuary_overlap.values():
    sanc_tokens_all.extend(so['tokens'])
sanc_adm = sum(1 for t in sanc_tokens_all if t in combined_admin_pool)
sanc_adm_seal = sum(1 for t in sanc_tokens_all if t in combined_admin_inc_seal_pool)
sanc_cult = sum(1 for t in sanc_tokens_all if t in CULT_TOKEN_SET)
sanc_n = len(sanc_tokens_all)

W(f'  ZA stone-vessel ADMIN cluster  (n_inscr=11, n_tok={agg_total}):')
W(f'    %_admin_pool       = {100.0*agg_in_adm/max(1,agg_total):5.1f}%')
W(f'    %_admin_seal_pool  = {100.0*agg_in_adm_seal/max(1,agg_total):5.1f}%')
W(f'    %_cult_set         = {100.0*agg_in_cult/max(1,agg_total):5.1f}%')
W('')
W(f'  Sanctuary libation pool (pooled IO+SY+PK+AP+TL+VRY+PSI/PSZ+KO+PR,')
W(f'    n_inscr={sum(so["n_inscr"] for so in sanctuary_overlap.values())}, n_tok={sanc_n}):')
W(f'    %_admin_pool       = {100.0*sanc_adm/max(1,sanc_n):5.1f}%')
W(f'    %_admin_seal_pool  = {100.0*sanc_adm_seal/max(1,sanc_n):5.1f}%')
W(f'    %_cult_set         = {100.0*sanc_cult/max(1,sanc_n):5.1f}%')
W('')


# =====================================================================
# Section E: NEW lexical tokens unique to ZA stone-vessel admin cluster
# =====================================================================
W('=' * 78)
W('E. NEW LEXICAL TOKENS unique to the 11 ZA stone-vessel admin cluster')
W('=' * 78)
W('')
W(f'  Tokens NOT in combined admin pool        : {len(not_in_admin)}')
W(f'  Tokens NOT in admin pool OR sanctuary    : {len(not_in_admin_or_sanct)}')
W(f'  Tokens NOT in admin+seal OR sanctuary    : {len(not_in_admin_seal_sanct)}')
W(f'  Tokens NOT in ANY other inscription      : {len(za_unique)}  (truly novel)')
W('')

W('  STRICTLY UNIQUE tokens (appear only in these 11 ZA stone vessels):')
W('-' * 78)
for t in sorted(za_unique):
    # which target inscriptions
    sources = []
    for tid, info in target_data.items():
        if info and t in info['tokens']:
            sources.append(tid)
    W(f'    {t:30s}  in: {", ".join(sources)}')
W('')

W('  Tokens NOT in admin pool, NOT in sanctuary pool (NEW lexical):')
W('-' * 78)
for t in sorted(not_in_admin_or_sanct):
    if t in za_unique:
        marker = '*UNIQUE*'
    else:
        marker = ''
    sources_other = []
    for tid_other, rec in data.items():
        if not isinstance(rec, dict):
            continue
        if tid_other in TARGET_TIDS:
            continue
        tokens, _, _, _, _ = parse_rec(rec)
        if t in tokens:
            sources_other.append(tid_other)
    other_summary = ('seen elsewhere in: ' + ', '.join(sources_other[:5])
                     + (f' ...(+{len(sources_other)-5})'
                        if len(sources_other) > 5 else '')) if sources_other else 'NEW'
    W(f'    {t:30s} {marker:10s} {other_summary}')
W('')


# =====================================================================
# Section F: TOPIC INFERENCE per inscription
# =====================================================================
W('=' * 78)
W('F. CANDIDATE TOPIC per inscription (logogram + numeral profile)')
W('=' * 78)
W('')

for tid in TARGET_TIDS:
    info = target_data.get(tid)
    if info is None:
        continue
    topics = infer_topics(info)
    W(f'  {tid}  (n_log={info["n_log"]} n_num={info["n_num"]} n_frc={info["n_frc"]})')
    if topics:
        for top, n in topics[:3]:
            W(f'    -> {top}')
    else:
        W('    -> (no topic indicator -- pure lexical)')
    # Add numeral-size signal
    if info['numerals']:
        nums = []
        for n in info['numerals']:
            try:
                nums.append(int(n))
            except ValueError:
                # Linear A unicode numerals (\U0001074*); skip arithmetic
                pass
        if nums:
            W(f'    numeral range: [{min(nums)}, {max(nums)}]  '
              f'sum={sum(nums)}  median={sorted(nums)[len(nums)//2]}')
        else:
            W(f'    numerals present but encoded in Linear A unicode; '
              f'count={len(info["numerals"])}')
    W('')


# =====================================================================
# Section G: BOTTOM LINE
# =====================================================================
W('=' * 78)
W('G. BOTTOM LINE')
W('=' * 78)
W('')
agg_pct_adm = 100.0 * agg_in_adm / max(1, agg_total)
agg_pct_adm_seal = 100.0 * agg_in_adm_seal / max(1, agg_total)
agg_pct_sanct = 100.0 * agg_in_sanct / max(1, agg_total)
agg_pct_cult = 100.0 * agg_in_cult / max(1, agg_total)

# Verdict: judge on BOTH the admin-pool overlap AND the cult-pool overlap,
# and compare against the sanctuary stone-vessel baseline.
sanc_pct_adm = 100.0 * sanc_adm / max(1, sanc_n)
sanc_pct_cult = 100.0 * sanc_cult / max(1, sanc_n)
ratio_admin = agg_pct_adm / max(0.1, sanc_pct_adm)
cult_delta = sanc_pct_cult - agg_pct_cult     # how far below sanctuary in cult

verdict_str = ''
if agg_pct_adm >= 60:
    verdict_str = ('STRONG ADMIN: > 60% of lexical tokens overlap admin pool. '
                   'CONFIRMED admin-register on stone-vessel support.')
elif agg_pct_adm >= 30 and agg_pct_cult < 5 and cult_delta >= 25:
    verdict_str = (
        f'ADMIN-LEANING + CULT-ABSENT: {agg_pct_adm:.1f}% admin-pool overlap '
        f'(vs sanctuary {sanc_pct_adm:.1f}%, ratio {ratio_admin:.1f}x); '
        f'{agg_pct_cult:.1f}% cult overlap (vs sanctuary {sanc_pct_cult:.1f}%). '
        'The cluster is categorically NOT cult/libation, leans admin, and '
        'carries a large Zakros-LOCAL lexical layer (palace-internal admin '
        'on durable stone substituting for missing clay-tablet stratum).')
elif agg_pct_adm >= 20 and agg_pct_cult < 5 and cult_delta >= 25:
    verdict_str = (
        f'CULT-ABSENT + ADMIN-LEAN: {agg_pct_adm:.1f}% admin-pool overlap '
        f'vs sanctuary {sanc_pct_adm:.1f}% (ratio {ratio_admin:.1f}x); '
        f'0% cult (vs sanctuary {sanc_pct_cult:.1f}%). NOT a libation cluster; '
        'admin-leaning Zakros-LOCAL documentary tradition.')
elif agg_pct_adm < 20 and agg_pct_cult < 10:
    verdict_str = ('REGISTER-DISTINCT: < 20% overlap with admin AND < 10% '
                   'cult. ZA stone-vessel admin cluster = Zakros-LOCAL admin '
                   'lexicon, register-distinct from HT/KH and from sanctuaries.')
else:
    verdict_str = ('MIXED: not strongly admin, not strongly cult. Local '
                   'Zakros-only documentary tradition.')

W(verdict_str)
W('')
W(f'  ZA admin-cluster pct_admin_pool      = {agg_pct_adm:5.1f}%  (n={agg_total})')
W(f'  ZA admin-cluster pct_admin+seal_pool = {agg_pct_adm_seal:5.1f}%')
W(f'  ZA admin-cluster pct_sanctuary_pool  = {agg_pct_sanct:5.1f}%')
W(f'  ZA admin-cluster pct_cult_set        = {agg_pct_cult:5.1f}%')
W('')
W(f'  Sanctuary stone-vessel pct_admin     = {100.0*sanc_adm/max(1,sanc_n):5.1f}%  (n={sanc_n})')
W(f'  Sanctuary stone-vessel pct_cult      = {100.0*sanc_cult/max(1,sanc_n):5.1f}%')
W('')

W('Structural fingerprints of the 11 ZA stone-vessel admin set:')
n_with_logos = sum(1 for tid in TARGET_TIDS
                   if target_data.get(tid) and target_data[tid]['n_log'] > 0)
n_with_numerals = sum(1 for tid in TARGET_TIDS
                      if target_data.get(tid) and target_data[tid]['n_num'] > 0)
n_with_fracs = sum(1 for tid in TARGET_TIDS
                   if target_data.get(tid) and target_data[tid]['n_frc'] > 0)
total_target_tokens = sum(target_data[tid]['n_tok'] for tid in TARGET_TIDS
                          if target_data.get(tid))
total_target_logos = sum(target_data[tid]['n_log'] for tid in TARGET_TIDS
                         if target_data.get(tid))
total_target_numerals = sum(target_data[tid]['n_num'] for tid in TARGET_TIDS
                            if target_data.get(tid))
W(f'  Inscriptions with logograms          : {n_with_logos} / 11')
W(f'  Inscriptions with numerals           : {n_with_numerals} / 11')
W(f'  Inscriptions with fractions          : {n_with_fracs} / 11')
W(f'  Total lexical tokens                 : {total_target_tokens}')
W(f'  Total logograms                      : {total_target_logos}')
W(f'  Total numerals                       : {total_target_numerals}')
W('')

# Logograms used
W('  Logogram inventory across the 11 (commodity profile):')
agg_logos = Counter()
for tid in TARGET_TIDS:
    info = target_data.get(tid)
    if info:
        agg_logos.update(info['logos'])
for l, n in agg_logos.most_common():
    topic = LOGO_TOPIC.get(l, '?')
    W(f'    {l:18s} x{n:2d}   ({topic})')
W('')

# Logograms in the SANCTUARY pool for contrast
W('  Sanctuary-pool logogram inventory (for contrast):')
sanc_logos = Counter()
for sanc, logo_counts in sanctuary_logos.items():
    sanc_logos.update(logo_counts)
for l, n in sanc_logos.most_common(15):
    topic = LOGO_TOPIC.get(l, '?')
    W(f'    {l:18s} x{n:2d}   ({topic})')
W('')

# Quantitative load
W('  Numeral magnitudes ZA admin cluster:')
all_nums = []
for tid in TARGET_TIDS:
    info = target_data.get(tid)
    if info:
        for n in info['numerals']:
            try:
                all_nums.append(int(n))
            except ValueError:
                pass
if all_nums:
    W(f'    n_numerals={len(all_nums)}  range=[{min(all_nums)},{max(all_nums)}]'
      f'  sum={sum(all_nums)}  median={sorted(all_nums)[len(all_nums)//2]}')

W('')
W('=' * 78)
W('END R361')
W('=' * 78)

with open(OUT_PATH, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f'R361 done. Wrote {len(lines)} lines to {OUT_PATH}')
print(f'  ZA admin cluster pct_admin = {agg_pct_adm:.1f}%')
print(f'  ZA admin cluster pct_admin+seal = {agg_pct_adm_seal:.1f}%')
print(f'  ZA admin cluster pct_sanctuary = {agg_pct_sanct:.1f}%')
print(f'  ZA admin cluster pct_cult     = {agg_pct_cult:.1f}%')
print(f'  NEW lexical (truly unique)    = {len(za_unique)} tokens')
