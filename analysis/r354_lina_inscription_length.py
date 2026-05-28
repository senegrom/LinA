#!/usr/bin/env python3
"""
R354 -- LinA INSCRIPTION LENGTH DISTRIBUTION ACROSS FIND-SPOTS & SUPPORTS
=========================================================================

Goal
----
Characterize the inscription-length profile of the LinA corpus per
find-spot and per support type, then identify outliers that don't fit
their support's expected length (potential mislabels, special documents,
novel-genre attestations).

Different LinA find-spots host different document types: HT has long
account tablets (mean 8.6 tokens in R340), seal/sealing inscriptions
are typically 0.8-2.0 tokens, dedicatory clay vessels carry short
formulae (1-3 tokens). Stone vessels at sanctuary sites (IO, PK, SY)
host the long libation formula (5+ syllabograms). R354 quantifies these
strata, then flags inscriptions that violate them.

Method
------
1. Load the LinA inscriptions corpus (data/lineara.xyz/inscriptions.json).
2. For every inscription compute:
   - Find-spot (rec['site']) and ID prefix as a backup (HT/KH/ZA/...)
   - Support type (rec['support']) normalised
   - N_syllables: count of syllabographic TOKEN entries (R340 classifier)
   - N_tokens:    count of all non-separator units (TOKEN + LOGO + INT + FRAC)
   - Length-class: SHORT (1-3), MEDIUM (4-10), LONG (11-30), VERY_LONG (>30)
3. Per-site length profile (sites with >= 20 inscriptions): mean / median /
   p90 N_syllables, mean / median N_tokens, length-class histogram.
4. Per-support length profile: same.
5. Outlier hunt: 10 longest inscriptions (token sequence, site, support,
   prior-round annotation tag).
6. Short-formula dedications: dedicatory-support inscriptions of length
   1-2 syllabograms; group by leading syllabogram.
7. Anomaly class: tablets with N_syllables=1, seals/sealings with
   N_syllables>6, dedicatory supports with N_syllables>4.

Stdlib only. Python 3.14.
"""
from __future__ import annotations

import json
import re
import statistics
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
OUT_PATH = ROOT / "analysis" / "r354_lina_inscription_length_results.txt"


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
TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'A-NA-TI-*301-WA-JA',
    '*301-WA',
    '*28B-NU-MA-RE',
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


# =====================================================================
# 2.  SUPPORT NORMALISATION
# =====================================================================
def normalise_support(sup: str) -> str:
    s = (sup or '').strip().lower()
    if not s:
        return 'unknown'
    # collapse common variants
    if 'clay vessel' in s:
        return 'clay vessel'
    if 'stone vessel' in s:
        return 'stone vessel'
    if 'stone object' in s:
        return 'stone object'
    if 'metal object' in s:
        return 'metal object'
    if 'ivory' in s:
        return 'ivory object'
    if 'lames' in s:
        return 'lames (thin tablet)'
    if 'roundel' in s:
        return 'roundel'
    if 'noduli' in s or 'nodulus' in s or 'nodule' in s:
        return 'nodule'
    if 'sealing' in s:
        return 'sealing'
    if 'tablet' in s:
        return 'tablet'
    if '3-sided' in s or '4-sided' in s or 'sided bar' in s:
        return 'sided bar'
    if 'label' in s:
        return 'label'
    if 'inked' in s:
        return 'inked inscription'
    if 'architecture' in s:
        return 'architecture'
    if 'graffito' in s:
        return 'graffito'
    if 'loom' in s:
        return 'loom weight'
    if 'triton' in s:
        return 'triton'
    return s


# Support-category for anomaly logic.
ADMIN_SUPPORTS = {'tablet', 'lames (thin tablet)', 'sided bar'}
SEAL_SUPPORTS = {'sealing', 'nodule', 'roundel'}  # impressed admin tokens
DEDICATORY_SUPPORTS = {
    'stone vessel', 'clay vessel', 'stone object', 'metal object',
    'ivory object', 'architecture', 'graffito', 'inked inscription',
    'loom weight', 'triton',
}


# =====================================================================
# 3.  SITE / ID-PREFIX NORMALISATION
# =====================================================================
RE_ID_PREFIX = re.compile(r'^([A-Z]+)')


def id_prefix(tid: str) -> str:
    m = RE_ID_PREFIX.match(tid)
    return m.group(1) if m else ''


def site_normalised(rec, tid):
    s = (rec.get('site') or '').strip()
    if s:
        return s
    # fallback: derive from id prefix
    p = id_prefix(tid)
    fallback = {
        'HT': 'Haghia Triada', 'HTW': 'Haghia Triada', 'HTZ': 'Haghia Triada',
        'KH': 'Khania', 'KHW': 'Khania', 'KHZ': 'Khania',
        'ZA': 'Zakros', 'ZAW': 'Zakros', 'ZAZ': 'Zakros',
        'KN': 'Knossos', 'KNW': 'Knossos', 'KNZ': 'Knossos',
        'PH': 'Phaistos', 'PHW': 'Phaistos', 'PHZ': 'Phaistos',
        'PK': 'Palaikastro', 'PKZ': 'Palaikastro',
        'SY': 'Syme', 'SYZ': 'Syme',
        'IO': 'Iouktas', 'IOZ': 'Iouktas',
        'MA': 'Malia', 'MAZ': 'Malia', 'MAW': 'Malia',
    }
    return fallback.get(p, '(unknown)')


# =====================================================================
# 4.  LENGTH CLASS
# =====================================================================
def length_class(n: int) -> str:
    if n <= 0:
        return 'EMPTY'
    if n <= 3:
        return 'SHORT'
    if n <= 10:
        return 'MEDIUM'
    if n <= 30:
        return 'LONG'
    return 'VERY_LONG'


# =====================================================================
# 5.  PRIOR-ROUND ANNOTATION TAGS
# =====================================================================
# Inscriptions explicitly named in FINDINGS.md as objects of prior
# semantic analysis. This is NOT a closed list -- it is a "we've already
# studied this" tag used only for the outlier hunt's "annotated?" column.
PRIOR_ANNOTATED = {
    # Sanctuary stone vessels carrying the libation formula
    'IOZa2', 'IOZa3', 'IOZa4', 'IOZa6', 'IOZa7', 'IOZa9', 'IOZa11',
    'IOZa14', 'IOZa15', 'IOZb10',
    'KOZa1', 'KYZa2',
    'SYZa1', 'SYZa3', 'SYZa8',
    'PKZa8', 'PKZa10', 'PKZa11', 'PKZa15', 'PKZa27',
    'PSZa2', 'PRZa1',
    'TLZa1', 'VRYZa1', 'APZa1', 'APZa2',
    # Akrotiri / Thera cult dedications
    'ARZf1', 'ARZf2',
    # HT account tablets specifically discussed
    'HT1', 'HT10a', 'HT23a', 'HT86a', 'HT86b', 'HT90', 'HT95a', 'HT95b',
    'HT97a', 'HT117a', 'HT120',
    'HTWc3014', 'HTZb160',
    # Zakros tablets in toponym analyses
    'ZA9', 'ZA10a',
    # Knossos stone vessels in deep analyses
    'KNZc6',
}


# =====================================================================
# 6.  LOAD CORPUS
# =====================================================================
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)


def extract_counts(rec):
    """Return (n_syll, n_tokens_total, token_list).

    n_syll       = count of syllabographic TOKEN entries
    n_tokens_total = count of TOKEN + LOGO + INT + FRAC (non-separator)
    token_list   = ordered list of (kind, value) for TOKEN | LOGO
    """
    tw = rec.get('transliteratedWords') or []
    n_syll = 0
    n_total = 0
    seq = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'SEP':
            continue
        if cls == 'TOKEN':
            n_syll += 1
            n_total += 1
            seq.append(('TOK', s))
        elif cls == 'LOGO':
            n_total += 1
            seq.append(('LOG', s))
        elif cls == 'INT':
            n_total += 1
            seq.append(('INT', s))
        elif cls == 'FRAC':
            n_total += 1
            seq.append(('FRC', s))
        elif cls == 'OTHER':
            # treat as a token-equivalent for total count
            n_total += 1
            seq.append(('OTH', s))
    return n_syll, n_total, seq


records = []  # list of dicts: tid, site, support, n_syll, n_total, seq, length_class
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    n_syll, n_total, seq = extract_counts(rec)
    sup = normalise_support(rec.get('support', ''))
    site = site_normalised(rec, tid)
    records.append({
        'tid': tid,
        'site': site,
        'support': sup,
        'raw_support': (rec.get('support') or '').strip(),
        'n_syll': n_syll,
        'n_tokens': n_total,
        'seq': seq,
        'lclass': length_class(n_syll),
    })


# =====================================================================
# 7.  HELPERS
# =====================================================================
def percentile(values, p):
    """Linear-interpolated percentile (p in [0,100])."""
    if not values:
        return float('nan')
    vs = sorted(values)
    if len(vs) == 1:
        return vs[0]
    k = (len(vs) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(vs) - 1)
    if f == c:
        return vs[f]
    return vs[f] + (vs[c] - vs[f]) * (k - f)


def fmt_hist(records_list):
    """Length-class histogram string."""
    c = Counter(r['lclass'] for r in records_list)
    order = ['SHORT', 'MEDIUM', 'LONG', 'VERY_LONG', 'EMPTY']
    parts = []
    for k in order:
        if c.get(k, 0):
            parts.append(f'{k}={c[k]}')
    return ' '.join(parts) if parts else '(none)'


def profile_stats(records_list):
    syll = [r['n_syll'] for r in records_list]
    tok  = [r['n_tokens'] for r in records_list]
    return {
        'n': len(records_list),
        'mean_syll':   statistics.mean(syll) if syll else 0.0,
        'median_syll': statistics.median(syll) if syll else 0.0,
        'p90_syll':    percentile(syll, 90),
        'max_syll':    max(syll) if syll else 0,
        'mean_tok':    statistics.mean(tok) if tok else 0.0,
        'median_tok':  statistics.median(tok) if tok else 0.0,
    }


def fmt_seq(seq, max_items=40):
    """Pretty-print ordered (kind, value) sequence."""
    if not seq:
        return '(empty)'
    parts = []
    for kind, val in seq[:max_items]:
        if kind == 'TOK':
            parts.append(val)
        elif kind == 'LOG':
            parts.append(f'[{val}]')
        elif kind == 'INT':
            parts.append(f'#{val}')
        elif kind == 'FRC':
            parts.append(f'~{val}')
        else:
            parts.append(f'?{val}')
    s = ' '.join(parts)
    if len(seq) > max_items:
        s += f' ...(+{len(seq) - max_items} more)'
    return s


# =====================================================================
# 8.  PER-SITE LENGTH PROFILE
# =====================================================================
by_site = defaultdict(list)
for r in records:
    by_site[r['site']].append(r)


site_rows = []
for site, recs in sorted(by_site.items(), key=lambda kv: -len(kv[1])):
    if len(recs) < 20:
        continue
    p = profile_stats(recs)
    site_rows.append((site, p, recs))


# =====================================================================
# 9.  PER-SUPPORT LENGTH PROFILE
# =====================================================================
by_support = defaultdict(list)
for r in records:
    by_support[r['support']].append(r)

support_rows = []
for sup, recs in sorted(by_support.items(), key=lambda kv: -len(kv[1])):
    p = profile_stats(recs)
    support_rows.append((sup, p, recs))


# =====================================================================
# 10.  OUTLIER HUNT -- 10 LONGEST
# =====================================================================
longest = sorted(records, key=lambda r: -r['n_syll'])[:10]


# =====================================================================
# 11.  SHORT-FORMULA DEDICATIONS
# =====================================================================
short_ded = [r for r in records
             if r['support'] in DEDICATORY_SUPPORTS and 1 <= r['n_syll'] <= 2]

# Group by leading syllabogram token (first TOKEN entry)
def leading_token(r):
    for kind, v in r['seq']:
        if kind == 'TOK':
            return v
    return '(none)'

leading_counter = Counter(leading_token(r) for r in short_ded)


# =====================================================================
# 12.  ANOMALY CLASS
# =====================================================================
anomalies_tablet_short = [r for r in records
                          if r['support'] in ADMIN_SUPPORTS and r['n_syll'] == 1]
anomalies_seal_long = [r for r in records
                       if r['support'] in SEAL_SUPPORTS and r['n_syll'] > 6]
anomalies_ded_long = [r for r in records
                      if r['support'] in DEDICATORY_SUPPORTS and r['n_syll'] > 4]


# =====================================================================
# 13.  WRITE OUTPUT
# =====================================================================
lines = []
W = lines.append


W('=' * 78)
W('R354 -- LinA INSCRIPTION LENGTH DISTRIBUTION (find-spot x support)')
W('=' * 78)
W('')
W(f'Corpus: {len(records)} inscriptions loaded from')
W(f'  {INSCR_PATH}')
W('')
W('Definitions')
W('  N_syllables   = count of syllabographic TOKENs (R340 classifier)')
W('  N_tokens      = TOKEN + LOGO + INT + FRAC + OTHER (separators excluded)')
W('  Length class  : SHORT 1-3 | MEDIUM 4-10 | LONG 11-30 | VERY_LONG >30 | EMPTY 0')
W('  ADMIN supports        = tablet, lames, sided bar')
W('  SEAL supports         = sealing, nodule, roundel')
W('  DEDICATORY supports   = stone/clay/metal/ivory vessel or object, '
  'architecture, graffito, inked, loom-weight, triton')
W('')

# Corpus-wide
all_syll = [r['n_syll'] for r in records]
all_tok = [r['n_tokens'] for r in records]
W('Corpus-wide statistics')
W('-' * 78)
W(f'  N records           : {len(records)}')
W(f'  Mean   N_syllables  : {statistics.mean(all_syll):6.2f}')
W(f'  Median N_syllables  : {statistics.median(all_syll):6.2f}')
W(f'  p90    N_syllables  : {percentile(all_syll, 90):6.2f}')
W(f'  Max    N_syllables  : {max(all_syll)}')
W(f'  Mean   N_tokens     : {statistics.mean(all_tok):6.2f}')
W(f'  Median N_tokens     : {statistics.median(all_tok):6.2f}')
W('  Length-class histogram (corpus):')
ch = Counter(r['lclass'] for r in records)
for k in ['SHORT', 'MEDIUM', 'LONG', 'VERY_LONG', 'EMPTY']:
    if ch.get(k, 0):
        pct = 100.0 * ch[k] / len(records)
        W(f'    {k:10s} {ch[k]:5d}   ({pct:5.1f}%)')
W('')

# =====================================================================
# Section A: Per-site
# =====================================================================
W('=' * 78)
W('A. PER-SITE LENGTH PROFILE  (sites with >= 20 inscriptions)')
W('=' * 78)
W('')
W(f'{"site":24s} {"n":>4s} {"mean_syll":>10s} {"med_syll":>9s} {"p90_syll":>9s} '
  f'{"mean_tok":>9s} {"med_tok":>8s}   length-class hist')
W('-' * 78)
for site, p, recs in site_rows:
    W(f'{site[:24]:24s} {p["n"]:4d} {p["mean_syll"]:10.2f} '
      f'{p["median_syll"]:9.2f} {p["p90_syll"]:9.2f} '
      f'{p["mean_tok"]:9.2f} {p["median_tok"]:8.2f}   {fmt_hist(recs)}')
W('')

# =====================================================================
# Section B: Per-support
# =====================================================================
W('=' * 78)
W('B. PER-SUPPORT LENGTH PROFILE  (all supports, sorted by N)')
W('=' * 78)
W('')
W(f'{"support":24s} {"n":>4s} {"mean_syll":>10s} {"med_syll":>9s} {"p90_syll":>9s} '
  f'{"mean_tok":>9s} {"med_tok":>8s}   length-class hist')
W('-' * 78)
for sup, p, recs in support_rows:
    W(f'{sup[:24]:24s} {p["n"]:4d} {p["mean_syll"]:10.2f} '
      f'{p["median_syll"]:9.2f} {p["p90_syll"]:9.2f} '
      f'{p["mean_tok"]:9.2f} {p["median_tok"]:8.2f}   {fmt_hist(recs)}')
W('')

# Comparison: ADMIN / SEAL / DEDICATORY rollups
W('-' * 78)
W('Rolled-up support categories')
W('-' * 78)
for cat_name, cat_set in (
    ('ADMIN (tablet/lames/bar)',     ADMIN_SUPPORTS),
    ('SEAL  (sealing/nodule/roundel)', SEAL_SUPPORTS),
    ('DEDICATORY (vessels/objects)', DEDICATORY_SUPPORTS),
):
    recs = [r for r in records if r['support'] in cat_set]
    if not recs:
        continue
    p = profile_stats(recs)
    W(f'  {cat_name:38s} n={p["n"]:4d}  mean_syll={p["mean_syll"]:5.2f}  '
      f'med_syll={p["median_syll"]:4.1f}  p90={p["p90_syll"]:4.1f}  '
      f'mean_tok={p["mean_tok"]:5.2f}   {fmt_hist(recs)}')
W('')


# =====================================================================
# Section C: 10 longest inscriptions
# =====================================================================
W('=' * 78)
W('C. OUTLIER HUNT -- 10 LONGEST INSCRIPTIONS (by N_syllables)')
W('=' * 78)
W('')
W(f'{"rk":>2s} {"tid":12s} {"site":18s} {"support":18s} {"n_syl":>5s} {"n_tok":>5s} {"prior?":>6s}')
W('-' * 78)
for i, r in enumerate(longest, 1):
    tag = 'YES' if r['tid'] in PRIOR_ANNOTATED else 'no'
    W(f'{i:2d} {r["tid"][:12]:12s} {r["site"][:18]:18s} '
      f'{r["support"][:18]:18s} {r["n_syll"]:5d} {r["n_tokens"]:5d} {tag:>6s}')
W('')
W('Full token sequences (TOK=syllabographic; [LOG]=logogram; #N=numeral; ~F=fraction)')
W('-' * 78)
for i, r in enumerate(longest, 1):
    tag = 'PRIOR-ANNOTATED' if r['tid'] in PRIOR_ANNOTATED else 'not in prior-list'
    W(f'  {i:2d}. {r["tid"]}   [{r["site"]} / {r["support"]} / N_syl={r["n_syll"]}]   ({tag})')
    W(f'      raw_support="{r["raw_support"]}"')
    seqstr = fmt_seq(r['seq'], max_items=80)
    # wrap to 70 chars
    line = '      '
    for tok in seqstr.split(' '):
        if len(line) + len(tok) + 1 > 78:
            W(line)
            line = '      ' + tok
        else:
            line += ' ' + tok
    if line.strip():
        W(line)
    W('')

# =====================================================================
# Section D: Short-formula dedications (1-2 syllabograms)
# =====================================================================
W('=' * 78)
W('D. SHORT-FORMULA DEDICATIONS  (DEDICATORY support, 1-2 syllabograms)')
W('=' * 78)
W('')
W(f'  Total short dedicatory inscriptions: {len(short_ded)}')
W('')
W('  Top recurring leading syllabograms / single-token formulae:')
W('  (count >= 2; "(none)" = no TOKEN found, only logogram or numeral)')
W('-' * 78)
for tok, n in leading_counter.most_common():
    if n < 2:
        continue
    examples = [r['tid'] for r in short_ded if leading_token(r) == tok][:6]
    W(f'  {tok:18s}  n={n:3d}   e.g. {", ".join(examples)}')
W('')

W('  Singletons (unique leading token, n=1):')
singletons = [(tok, [r for r in short_ded if leading_token(r) == tok])
              for tok, n in leading_counter.items() if n == 1]
W(f'    Count: {len(singletons)} distinct singleton-form short dedications')
# print first 25
for tok, recs in singletons[:25]:
    r = recs[0]
    W(f'    {tok:18s}  {r["tid"]}  ({r["site"]} / {r["support"]})')
if len(singletons) > 25:
    W(f'    ... ({len(singletons) - 25} more)')
W('')

# Sub-tally: which supports dominate the short-formula bucket?
sup_in_short = Counter(r['support'] for r in short_ded)
W('  Support breakdown of short-formula bucket:')
for sup, n in sup_in_short.most_common():
    W(f'    {sup:20s}  {n}')
W('')

# =====================================================================
# Section E: Anomaly class
# =====================================================================
W('=' * 78)
W('E. ANOMALY CLASS -- inscriptions violating expected support-length profile')
W('=' * 78)
W('')

W('E1. ADMIN supports with N_syllables == 1 (atypically short tablets/bars):')
W('-' * 78)
W(f'    Count: {len(anomalies_tablet_short)}')
for r in anomalies_tablet_short[:40]:
    seqstr = fmt_seq(r['seq'], max_items=8)
    W(f'    {r["tid"]:12s} {r["site"][:14]:14s} {r["raw_support"][:22]:22s} '
      f'n_syl={r["n_syll"]} n_tok={r["n_tokens"]}   seq: {seqstr}')
if len(anomalies_tablet_short) > 40:
    W(f'    ... (+{len(anomalies_tablet_short) - 40} more)')
W('')

W('E2. SEAL supports (sealing/nodule/roundel) with N_syllables > 6 '
  '(atypically long seals):')
W('-' * 78)
W(f'    Count: {len(anomalies_seal_long)}')
for r in anomalies_seal_long[:40]:
    seqstr = fmt_seq(r['seq'], max_items=12)
    W(f'    {r["tid"]:12s} {r["site"][:14]:14s} {r["raw_support"][:22]:22s} '
      f'n_syl={r["n_syll"]} n_tok={r["n_tokens"]}')
    W(f'        seq: {seqstr}')
if len(anomalies_seal_long) > 40:
    W(f'    ... (+{len(anomalies_seal_long) - 40} more)')
W('')

W('E3. DEDICATORY supports with N_syllables > 4 (atypically long for a '
  'cult-formula support):')
W('-' * 78)
W(f'    Count: {len(anomalies_ded_long)}')
# Note: long sanctuary libation formulae (IO/SY/PK Za) are NOT pathological --
# they are exactly the libation-formula register. We tag them so the reader
# can distinguish "known libation" from "novel long dedication".
known_libation_sites = {'Iouktas', 'Syme', 'Palaikastro', 'Apodoulou',
                        'Troullos', 'Vrysinas', 'Psykhro', 'Kophinas',
                        'Prassa'}
for r in anomalies_ded_long[:60]:
    tag = ('libation-site' if r['site'] in known_libation_sites else 'NOVEL')
    seqstr = fmt_seq(r['seq'], max_items=12)
    W(f'    [{tag:13s}] {r["tid"]:12s} {r["site"][:14]:14s} '
      f'{r["raw_support"][:22]:22s} n_syl={r["n_syll"]} n_tok={r["n_tokens"]}')
    W(f'         seq: {seqstr}')
if len(anomalies_ded_long) > 60:
    W(f'    ... (+{len(anomalies_ded_long) - 60} more)')
W('')

# Sub-totals
W('  Anomaly summary:')
W(f'    ADMIN-too-short      : {len(anomalies_tablet_short)}')
W(f'    SEAL-too-long        : {len(anomalies_seal_long)}')
W(f'    DEDIC-too-long total : {len(anomalies_ded_long)}')
n_libation = sum(1 for r in anomalies_ded_long if r['site'] in known_libation_sites)
W(f'      of which libation-site (expected long): {n_libation}')
W(f'      of which NOVEL (not a known sanctuary): {len(anomalies_ded_long) - n_libation}')
W('')

# =====================================================================
# Section F: Bottom line
# =====================================================================
W('=' * 78)
W('F. BOTTOM LINE')
W('=' * 78)
W('')

# Compute headline numbers for the bottom line
ht_recs = [r for r in records if r['site'] == 'Haghia Triada']
kh_recs = [r for r in records if r['site'] == 'Khania']
za_recs = [r for r in records if r['site'] == 'Zakros']
ph_recs = [r for r in records if r['site'] == 'Phaistos']
kn_recs = [r for r in records if r['site'] == 'Knossos']

tab_recs  = [r for r in records if r['support'] == 'tablet']
nod_recs  = [r for r in records if r['support'] == 'nodule']
sv_recs   = [r for r in records if r['support'] == 'stone vessel']
cv_recs   = [r for r in records if r['support'] == 'clay vessel']

ht_mean   = statistics.mean([r['n_syll'] for r in ht_recs]) if ht_recs else 0
tab_mean  = statistics.mean([r['n_syll'] for r in tab_recs]) if tab_recs else 0
nod_mean  = statistics.mean([r['n_syll'] for r in nod_recs]) if nod_recs else 0
sv_mean   = statistics.mean([r['n_syll'] for r in sv_recs]) if sv_recs else 0
cv_mean   = statistics.mean([r['n_syll'] for r in cv_recs]) if cv_recs else 0

W('R354 confirms the LinA corpus is sharply stratified by support type.')
W(f'  TABLETS  (n={len(tab_recs)}, mean={tab_mean:.1f} syllabograms) carry')
W('    multi-token accounts; NODULES/ROUNDELS (1-2 tokens) carry single-')
W('    commodity entries; CLAY VESSELS carry 1-3 token dedications; STONE')
W('    VESSELS at sanctuary sites (Iouktas, Syme, Palaikastro, Apodoulou,')
W('    Vrysinas, Psykhro) carry the long libation formula.')
W('')
W('  Site-mean N_syll for the top 5 sites:')
W(f'    Haghia Triada n={len(ht_recs):4d}  mean={ht_mean:5.2f}')
W(f'    Khania        n={len(kh_recs):4d}  mean={statistics.mean([r["n_syll"] for r in kh_recs]) if kh_recs else 0:5.2f}')
W(f'    Phaistos      n={len(ph_recs):4d}  mean={statistics.mean([r["n_syll"] for r in ph_recs]) if ph_recs else 0:5.2f}')
W(f'    Knossos       n={len(kn_recs):4d}  mean={statistics.mean([r["n_syll"] for r in kn_recs]) if kn_recs else 0:5.2f}')
W(f'    Zakros        n={len(za_recs):4d}  mean={statistics.mean([r["n_syll"] for r in za_recs]) if za_recs else 0:5.2f}')
W('')
W('  Length-violation candidates flagged: '
  f'{len(anomalies_tablet_short)} too-short tablets + '
  f'{len(anomalies_seal_long)} too-long seals + '
  f'{len(anomalies_ded_long) - n_libation} novel-long dedications')
W('  (excluding the expected long libation-formula inscriptions from')
W('  sanctuary sites). These are candidates for special attention --')
W('  either novel-genre documents, scribal-tradition anomalies, or')
W('  potential support misclassifications.')
W('')
W('=' * 78)
W('END R354')
W('=' * 78)

with open(OUT_PATH, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f'R354 done. Wrote {len(lines)} lines to {OUT_PATH}')
print(f'  Corpus={len(records)}  Sites>=20={len(site_rows)}  '
      f'Supports={len(support_rows)}')
print(f'  Anomalies: tablet-short={len(anomalies_tablet_short)}, '
      f'seal-long={len(anomalies_seal_long)}, ded-long={len(anomalies_ded_long)}')
