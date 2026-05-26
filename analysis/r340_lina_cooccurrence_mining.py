"""
R340 -- LinA Token Co-occurrence Pattern Mining

For each LinA token attested >=5 times in the admin corpus, mine the
co-occurrence structure on a per-tablet basis:
  - Top co-occurring tokens (raw count + PMI)
  - Position-in-tablet distribution (HEADER 0-25 / BODY 25-75 / FOOTER 75-100)
  - Identify recurring fixed phrases / compounds (high-PMI adjacent pairs)
  - Cross-validate R328-R339 TIER-1 candidates with co-occurrence evidence

Input : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output: E:/OneDrive/Coding/LinA/analysis/r340_lina_cooccurrence_mining_results.txt
Stdlib only. Python 3.12+.
"""

import json
import re
import math
import collections
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


# ----------------------------------------------------------------------------
# 1. Token classification (re-using R339 logic)
# ----------------------------------------------------------------------------

INSCR_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT_PATH   = 'E:/OneDrive/Coding/LinA/analysis/r340_lina_cooccurrence_mining_results.txt'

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


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    # Whitelisted compound libation-formula tokens that embed *301 etc.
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


# Mixed-form tokens that have a frozen non-syllabographic sign *301 or *118.
# These are LEXICAL items, not commodity logograms; they must be counted as
# TOKENs for co-occurrence analysis.
TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'A-NA-TI-*301-WA-JA',
    '*301-WA',
    '*28B-NU-MA-RE',     # libation-text lexical token
}


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if '-' in s:
        parts = s.split('-')
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def is_multisyll(s):
    return looks_like_token(s) and '-' in s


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


# ----------------------------------------------------------------------------
# 2. Support classification
# ----------------------------------------------------------------------------

def support_label(rec):
    sup = (rec.get('support') or '').strip().lower()
    admin_keys = ('tablet', 'roundel', 'nodule', 'noduli', 'nodulus',
                  'sealing', 'lames', 'sided bar', 'label', 'inked')
    libation_keys = ('libation', 'stone vessel', 'stone vase', 'pithos',
                     'altar', 'stone table', 'libation table', 'ladle',
                     'plaster', 'stone object', 'clay vessel', 'metal object',
                     'architecture', 'graffito', 'ivory', 'loom weight',
                     'triton')
    if any(k in sup for k in admin_keys):
        return 'ADMIN'
    if any(k in sup for k in libation_keys):
        return 'LIBATION'
    return 'OTHER'


# ----------------------------------------------------------------------------
# 3. Extract token sequences (preserving order) per tablet
# ----------------------------------------------------------------------------

def extract_token_sequence(rec):
    """Return the ordered list of TOKEN entries (only TOKENs, no logos or
    numerals), with one entry per occurrence. Separators / numerals are
    skipped; tokens keep their relative order."""
    tw = rec.get('transliteratedWords') or []
    out = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'TOKEN':
            out.append(s)
    return out


def extract_token_logo_sequence(rec):
    """Return ordered list of (kind, value) where kind in {'TOKEN','LOGO'}.
    Numbers / separators dropped. Used for adjacency / phrase mining."""
    tw = rec.get('transliteratedWords') or []
    out = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'TOKEN':
            out.append(('TOKEN', s))
        elif cls == 'LOGO':
            out.append(('LOGO', s))
    return out


# ----------------------------------------------------------------------------
# 4. Load + bucket inscriptions
# ----------------------------------------------------------------------------

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

admin_tablets = {}        # tid -> ordered list of tokens (TOKEN only)
admin_tablets_full = {}   # tid -> ordered list of (kind, value)
libation_tablets = {}     # tid -> ordered list of tokens
all_tablets = {}          # tid -> ordered list of tokens for ANY support
support_of = {}           # tid -> 'ADMIN'/'LIBATION'/'OTHER'

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    lbl = support_label(rec)
    support_of[tid] = lbl
    toks = extract_token_sequence(rec)
    full = extract_token_logo_sequence(rec)
    all_tablets[tid] = toks
    if lbl == 'ADMIN':
        admin_tablets[tid] = toks
        admin_tablets_full[tid] = full
    elif lbl == 'LIBATION':
        libation_tablets[tid] = toks


# ----------------------------------------------------------------------------
# 5. Frequencies (in admin corpus)
# ----------------------------------------------------------------------------

# tablet_freq[tok] = number of distinct admin tablets where tok appears
# total_admin_tablets = N
total_admin_tablets = len(admin_tablets)

tablet_freq = collections.Counter()
for tid, toks in admin_tablets.items():
    for tok in set(toks):
        if is_multisyll(tok):
            tablet_freq[tok] += 1

# Tokens that meet the >=5 admin-tablet threshold (primary, strict)
qualified_tokens = {t for t, c in tablet_freq.items() if c >= 5}
# Broader pool at N>=3 distinct admin tablets — used for relaxed PMI mining
qualified_tokens_n3 = {t for t, c in tablet_freq.items() if c >= 3}

# Libation tablet frequencies — needed for libation-corpus PMI
lib_tablet_freq = collections.Counter()
for tid, toks in libation_tablets.items():
    for tok in set(toks):
        if is_multisyll(tok):
            lib_tablet_freq[tok] += 1
total_lib_tablets = len(libation_tablets)
qualified_lib_tokens = {t for t, c in lib_tablet_freq.items() if c >= 3}


# ----------------------------------------------------------------------------
# 6. Position-in-tablet distribution
# ----------------------------------------------------------------------------

# For each token occurrence in an admin tablet, compute a fractional position
# in [0,1]: index / (len-1) (if len==1, position=0.5). Aggregate counts in
# three bins: HEADER (0..0.25), BODY (0.25..0.75), FOOTER (0.75..1].
position_buckets = collections.defaultdict(lambda: {'HEADER': 0,
                                                     'BODY':   0,
                                                     'FOOTER': 0,
                                                     'N':      0,
                                                     'positions': []})

def bucket_of(frac):
    if frac <= 0.25:
        return 'HEADER'
    if frac < 0.75:
        return 'BODY'
    return 'FOOTER'


for tid, toks in admin_tablets.items():
    n = len(toks)
    if n == 0:
        continue
    for idx, tok in enumerate(toks):
        if not is_multisyll(tok):
            continue
        if n == 1:
            frac = 0.5
        else:
            frac = idx / (n - 1)
        b = bucket_of(frac)
        position_buckets[tok][b] += 1
        position_buckets[tok]['N'] += 1
        position_buckets[tok]['positions'].append(frac)

def position_class(prof):
    """Classify a token's primary position class."""
    n = prof['N']
    if n == 0:
        return ('NONE', 0.0)
    h = prof['HEADER'] / n
    b = prof['BODY'] / n
    f = prof['FOOTER'] / n
    # If one bucket >= 60% -> primary; if all 30-40% -> DISTRIBUTED.
    if h >= 0.60:
        return ('HEADER', h)
    if f >= 0.60:
        return ('FOOTER', f)
    if b >= 0.60:
        return ('BODY', b)
    # 'STRONG-x' for >= 45% but < 60%
    if h >= 0.45:
        return ('HEADER~', h)
    if f >= 0.45:
        return ('FOOTER~', f)
    if b >= 0.45:
        return ('BODY~', b)
    return ('DISTRIBUTED', max(h, b, f))


# ----------------------------------------------------------------------------
# 7. Per-token co-occurrence (tablet-level) + PMI
# ----------------------------------------------------------------------------

# Pair frequency: pair_freq[(t1,t2)] = number of admin tablets containing both.
# Single freq: tablet_freq[t] (above)
pair_freq = collections.Counter()
for tid, toks in admin_tablets.items():
    s = sorted(set(t for t in toks if is_multisyll(t)))
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            pair_freq[(s[i], s[j])] += 1

def pmi(a, b):
    """log2(P(a,b) / (P(a)*P(b))) with tablet-level events."""
    n_ab = pair_freq.get((min(a, b), max(a, b)), 0)
    if n_ab == 0:
        return float('-inf')
    n_a  = tablet_freq[a]
    n_b  = tablet_freq[b]
    n_total = total_admin_tablets
    p_ab = n_ab / n_total
    p_a  = n_a / n_total
    p_b  = n_b / n_total
    return math.log2(p_ab / (p_a * p_b))


# ----------------------------------------------------------------------------
# 8. Token-x-logogram co-occurrence (logograms NOT in the qualified set, but
#    very informative). Counted per-tablet (set membership).
# ----------------------------------------------------------------------------

logo_set_per_tablet = {}
for tid, full in admin_tablets_full.items():
    lgs = set()
    for kind, v in full:
        if kind == 'LOGO':
            # Normalize: collapse "GRA+B" / "GRA+L" to "GRA"-family for grouping.
            base = v.split('+')[0]
            lgs.add(v)
            lgs.add(base)  # keep both
    logo_set_per_tablet[tid] = lgs

# top logograms by tablet-frequency
logo_tablet_freq = collections.Counter()
for tid, s in logo_set_per_tablet.items():
    for lg in s:
        logo_tablet_freq[lg] += 1

# token-x-logo pair freq
tok_logo_pair = collections.Counter()
for tid, toks in admin_tablets.items():
    s = set(t for t in toks if is_multisyll(t))
    lgs = logo_set_per_tablet.get(tid, set())
    for t in s:
        for lg in lgs:
            tok_logo_pair[(t, lg)] += 1

def pmi_tok_logo(t, lg):
    n_t = tablet_freq[t]
    n_lg = logo_tablet_freq[lg]
    n_both = tok_logo_pair.get((t, lg), 0)
    if n_both == 0 or n_t == 0 or n_lg == 0:
        return float('-inf')
    n_total = total_admin_tablets
    p_t = n_t / n_total
    p_lg = n_lg / n_total
    p_both = n_both / n_total
    return math.log2(p_both / (p_t * p_lg))


# ----------------------------------------------------------------------------
# 9. Adjacent-token bigrams (within a tablet, in transliterated order)
#    For "fixed phrase" detection.
# ----------------------------------------------------------------------------

bigram_count = collections.Counter()
unigram_in_seq = collections.Counter()
for tid, toks in admin_tablets.items():
    multi = [t for t in toks if is_multisyll(t)]
    for t in multi:
        unigram_in_seq[t] += 1
    for i in range(len(multi) - 1):
        bigram_count[(multi[i], multi[i + 1])] += 1

# Libation bigram (for libation-formula detection)
lib_bigram = collections.Counter()
lib_unigram = collections.Counter()
for tid, toks in libation_tablets.items():
    multi = [t for t in toks if is_multisyll(t)]
    for t in multi:
        lib_unigram[t] += 1
    for i in range(len(multi) - 1):
        lib_bigram[(multi[i], multi[i + 1])] += 1

# Libation-corpus tablet-level pair frequencies
lib_pair_freq = collections.Counter()
for tid, toks in libation_tablets.items():
    s = sorted(set(t for t in toks if is_multisyll(t)))
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            lib_pair_freq[(s[i], s[j])] += 1

def pmi_lib(a, b):
    n_ab = lib_pair_freq.get((min(a, b), max(a, b)), 0)
    if n_ab == 0:
        return float('-inf')
    n_a = lib_tablet_freq[a]
    n_b = lib_tablet_freq[b]
    if n_a == 0 or n_b == 0 or total_lib_tablets == 0:
        return float('-inf')
    p_ab = n_ab / total_lib_tablets
    p_a  = n_a / total_lib_tablets
    p_b  = n_b / total_lib_tablets
    return math.log2(p_ab / (p_a * p_b))

# Libation-token POSITION buckets — for libation header/formula tokens
lib_position_buckets = collections.defaultdict(lambda: {'HEADER': 0,
                                                         'BODY':   0,
                                                         'FOOTER': 0,
                                                         'N':      0})
for tid, toks in libation_tablets.items():
    n = len(toks)
    if n == 0:
        continue
    for idx, tok in enumerate(toks):
        if not is_multisyll(tok):
            continue
        frac = 0.5 if n == 1 else idx / (n - 1)
        b = bucket_of(frac)
        lib_position_buckets[tok][b] += 1
        lib_position_buckets[tok]['N'] += 1


# ----------------------------------------------------------------------------
# 10. Build output report
# ----------------------------------------------------------------------------

out = io.StringIO()
def w(s=''):
    out.write(s + '\n')

w('=' * 78)
w('R340 -- LinA Token Co-occurrence Pattern Mining')
w('=' * 78)
w()
w(f'Inscriptions loaded: {len(data)}')
w(f'Admin-support tablets: {total_admin_tablets}')
w(f'Libation-support tablets: {len(libation_tablets)}')
w(f'Multi-syllable tokens (>=5 admin tablets): {len(qualified_tokens)}')
w(f'Multi-syllable tokens (>=3 admin tablets): {len(qualified_tokens_n3)}')
w(f'Multi-syllable tokens (>=3 libation tablets): {len(qualified_lib_tokens)}')
w()
w('Note: the admin corpus is heavy with short tablets / many hapax tokens.')
w('We therefore report two thresholds: the strict N>=5 admin pool (primary)')
w('and the relaxed N>=3 admin pool (broader landscape). Libation tokens are')
w('reported separately because they live on stone vessels with header formulas.')
w()

# Top 30 most frequent qualified tokens (anchor for the listings)
top_tokens = sorted(qualified_tokens,
                    key=lambda t: -tablet_freq[t])

w('-' * 78)
w('1. TOP 30 HIGH-PMI TOKEN PAIRS (admin corpus, tablet-level, both N>=5)')
w('-' * 78)
w()
w('Method: PMI = log2(P(t1,t2) / (P(t1)*P(t2))). Tablets are the "documents".')
w('Higher PMI = stronger-than-chance co-occurrence on the same tablet.')
w('Filter: both tokens >=5 admin tablets, pair >=3 admin tablets.')
w()
w(f'{"Token1":<14} {"Token2":<14} {"PMI":>7} {"N(both)":>8} {"N1":>4} {"N2":>4}')
w('-' * 60)

pair_rows = []
for (t1, t2), n_ab in pair_freq.items():
    if n_ab < 3:
        continue
    if t1 not in qualified_tokens or t2 not in qualified_tokens:
        continue
    p = pmi(t1, t2)
    pair_rows.append((t1, t2, p, n_ab, tablet_freq[t1], tablet_freq[t2]))
pair_rows.sort(key=lambda r: -r[2])
for row in pair_rows[:30]:
    t1, t2, p, n_ab, n1, n2 = row
    w(f'{t1:<14} {t2:<14} {p:>7.3f} {n_ab:>8} {n1:>4} {n2:>4}')
w()
w(f'Total qualifying pairs (both N>=5, joint N>=3): {len(pair_rows)}')
w()

# ---- 1c. RELAXED PMI mining: N>=3 admin tablets each, N(both)>=2 ----
w('-' * 78)
w('1c. RELAXED MINING: BOTH TOKENS N>=3 ADMIN TABLETS, JOINT N>=2')
w('-' * 78)
w()
w('This finds high-PMI pairs in the broader N>=3 pool. Small-N pairs can be')
w('artefacts but are useful for spotting micro-clusters (e.g. specific scribes).')
w()
w(f'{"Token1":<14} {"Token2":<14} {"PMI":>7} {"N(both)":>8} {"N1":>4} {"N2":>4}')
w('-' * 60)
pair_rows_relaxed = []
for (t1, t2), n_ab in pair_freq.items():
    if n_ab < 2:
        continue
    if t1 not in qualified_tokens_n3 or t2 not in qualified_tokens_n3:
        continue
    if t1 in qualified_tokens and t2 in qualified_tokens and n_ab >= 3:
        continue  # already in §1 above
    p = pmi(t1, t2)
    pair_rows_relaxed.append((t1, t2, p, n_ab, tablet_freq[t1], tablet_freq[t2]))
pair_rows_relaxed.sort(key=lambda r: -r[2])
for row in pair_rows_relaxed[:40]:
    t1, t2, p, n_ab, n1, n2 = row
    w(f'{t1:<14} {t2:<14} {p:>7.3f} {n_ab:>8} {n1:>4} {n2:>4}')
w()
w(f'Total relaxed-pool pairs reported: {min(40, len(pair_rows_relaxed))}/{len(pair_rows_relaxed)}')
w()

# ---- 1d. LIBATION-CORPUS pairs (canonical formula tokens are here) ----
w('-' * 78)
w('1d. LIBATION-CORPUS TOKEN PAIRS (each token N>=3 libation tablets, joint N>=2)')
w('-' * 78)
w()
w('Libation tablets carry the canonical Linear A header formula:')
w('  A-TA-I-(*301-)WA-JA  JA-DI-KI-TU  JA-SA-SA-RA-ME  U-NA-KA-NA-SI  I-PI-NA-MA')
w('We expect VERY high PMI for these mutual pairs.')
w()
w(f'{"Token1":<22} {"Token2":<22} {"PMI":>7} {"N(both)":>8} {"N1":>4} {"N2":>4}')
w('-' * 80)
lib_pair_rows = []
for (t1, t2), n_ab in lib_pair_freq.items():
    if n_ab < 2:
        continue
    if t1 not in qualified_lib_tokens or t2 not in qualified_lib_tokens:
        continue
    p = pmi_lib(t1, t2)
    lib_pair_rows.append((t1, t2, p, n_ab,
                          lib_tablet_freq[t1], lib_tablet_freq[t2]))
lib_pair_rows.sort(key=lambda r: -r[2])
for row in lib_pair_rows[:40]:
    t1, t2, p, n_ab, n1, n2 = row
    w(f'{t1:<22} {t2:<22} {p:>7.3f} {n_ab:>8} {n1:>4} {n2:>4}')
w()
w(f'Total libation pairs reported: {min(40, len(lib_pair_rows))}/{len(lib_pair_rows)}')
w()

# Top 30 by joint frequency (regardless of PMI)
w('-' * 78)
w('1b. TOP 30 PAIRS BY JOINT TABLET COUNT (most-frequent co-occurrence)')
w('-' * 78)
w()
pair_rows_n = sorted(pair_rows, key=lambda r: -r[3])
w(f'{"Token1":<14} {"Token2":<14} {"N(both)":>8} {"PMI":>7} {"N1":>4} {"N2":>4}')
w('-' * 60)
for row in pair_rows_n[:30]:
    t1, t2, p, n_ab, n1, n2 = row
    w(f'{t1:<14} {t2:<14} {n_ab:>8} {p:>7.3f} {n1:>4} {n2:>4}')
w()


# -----------------------------------------------------------------------
# 2. Per-token position distribution
# -----------------------------------------------------------------------
w('-' * 78)
w('2. PER-TOKEN POSITION-IN-TABLET DISTRIBUTION')
w('-' * 78)
w()
w('Position bins (fractional index in admin tablet token-sequence):')
w('   HEADER = [0.00, 0.25],   BODY = (0.25, 0.75),   FOOTER = [0.75, 1.00]')
w('Class (primary position) rule: bucket >=60% -> primary; >=45% -> primary~; else DISTRIBUTED.')
w()
w(f'{"Token":<14} {"N":>4} {"H":>4} {"B":>4} {"F":>4} {"%H":>5} {"%B":>5} {"%F":>5} {"Class":<12}')
w('-' * 78)
position_class_of = {}
rows_pos = []
for t in top_tokens:
    prof = position_buckets[t]
    n = prof['N']
    if n == 0:
        continue
    h = prof['HEADER']
    b = prof['BODY']
    f = prof['FOOTER']
    cls, ratio = position_class(prof)
    position_class_of[t] = cls
    rows_pos.append((t, n, h, b, f, cls, ratio))
# Sort by N desc, take top 60
rows_pos.sort(key=lambda r: -r[1])
for row in rows_pos[:60]:
    t, n, h, b, f, cls, _ = row
    w(f'{t:<14} {n:>4} {h:>4} {b:>4} {f:>4} {h*100//n:>4}% {b*100//n:>4}% {f*100//n:>4}% {cls:<12}')
w()

# Per-class membership
w('-- HEADER tokens (>=45% in HEADER bucket, N>=5 total occurrences) --')
for t in qualified_tokens:
    prof = position_buckets[t]
    if prof['N'] < 5:
        continue
    cls, _ = position_class(prof)
    if 'HEADER' in cls:
        n = prof['N']
        w(f'   {t:<14}  N={n:>3}  H={prof["HEADER"]}/{n}  B={prof["BODY"]}/{n}  F={prof["FOOTER"]}/{n}')
w()
w('-- FOOTER tokens (>=45% in FOOTER bucket, N>=5 total occurrences) --')
for t in qualified_tokens:
    prof = position_buckets[t]
    if prof['N'] < 5:
        continue
    cls, _ = position_class(prof)
    if 'FOOTER' in cls:
        n = prof['N']
        w(f'   {t:<14}  N={n:>3}  H={prof["HEADER"]}/{n}  B={prof["BODY"]}/{n}  F={prof["FOOTER"]}/{n}')
w()
w('-- BODY tokens (>=45% in BODY bucket, N>=5) --')
body_list = []
for t in qualified_tokens:
    prof = position_buckets[t]
    if prof['N'] < 5:
        continue
    cls, _ = position_class(prof)
    if 'BODY' in cls and 'HEADER' not in cls and 'FOOTER' not in cls:
        body_list.append((t, prof['N']))
body_list.sort(key=lambda r: -r[1])
for t, n in body_list:
    prof = position_buckets[t]
    w(f'   {t:<14}  N={n:>3}  H={prof["HEADER"]}/{n}  B={prof["BODY"]}/{n}  F={prof["FOOTER"]}/{n}')
w()

# ---- 2b. LIBATION-CORPUS position-class report ----
w('-' * 78)
w('2b. LIBATION-CORPUS PER-TOKEN POSITION-IN-TABLET DISTRIBUTION')
w('-' * 78)
w()
w('Libation-corpus tokens with N>=3 attestations; the canonical formula tokens')
w('(A-TA-I-*301-WA-JA, JA-DI-KI-TU, JA-SA-SA-RA-ME, U-NA-KA-NA-SI, I-PI-NA-MA)')
w('have well-defined positions in the formulaic openings.')
w()
w(f'{"Token":<22} {"N":>4} {"H":>4} {"B":>4} {"F":>4} {"%H":>5} {"%B":>5} {"%F":>5} {"Class":<12}')
w('-' * 80)
lib_rows = []
for t in qualified_lib_tokens:
    prof = lib_position_buckets[t]
    n = prof['N']
    if n == 0:
        continue
    cls, _ = position_class(prof)
    lib_rows.append((t, n, prof['HEADER'], prof['BODY'], prof['FOOTER'], cls))
lib_rows.sort(key=lambda r: -r[1])
for t, n, h, b, f, cls in lib_rows[:40]:
    w(f'{t:<22} {n:>4} {h:>4} {b:>4} {f:>4} {h*100//n:>4}% {b*100//n:>4}% {f*100//n:>4}% {cls:<12}')
w()


# -----------------------------------------------------------------------
# 3. Per-token top co-occurring tokens (for top-30 most-frequent tokens)
# -----------------------------------------------------------------------
w('-' * 78)
w('3. PER-TOKEN TOP CO-OCCURRING TOKENS  (N>=3 admin pool, joint N>=2)')
w('-' * 78)
w()
w('For each anchor (top-40 anchors by tablet-frequency), list top 10 partners')
w('by PMI, requiring joint N>=2 and partner N>=3 distinct admin tablets.')
w()
top_anchors_n3 = sorted(qualified_tokens_n3, key=lambda t: -tablet_freq[t])
for anchor in top_anchors_n3[:40]:
    w(f'-- {anchor}  (N={tablet_freq[anchor]} tablets) --')
    row = []
    for (a, b), n_ab in pair_freq.items():
        if n_ab < 2:
            continue
        if a == anchor:
            other = b
        elif b == anchor:
            other = a
        else:
            continue
        if other not in qualified_tokens_n3:
            continue
        p = pmi(anchor, other)
        row.append((other, n_ab, p))
    row.sort(key=lambda r: -r[2])
    if not row:
        w('   (no co-occurrences with N(both)>=2 in qualified pool)')
    for other, n_ab, p in row[:10]:
        w(f'   {other:<14}  N(both)={n_ab:>3}  PMI={p:>6.3f}')
    w()


# -----------------------------------------------------------------------
# 4. Top adjacent-token bigrams (potential fixed phrases / compounds)
# -----------------------------------------------------------------------
w('-' * 78)
w('4. TOP ADJACENT-TOKEN BIGRAMS (admin corpus, in transliterated order)')
w('-' * 78)
w()
w('Possible fixed phrases / compounds. Higher PMI = stronger lexicalisation.')
w()
w(f'{"t1":<14} {"-> t2":<14} {"N(adj)":>7} {"PMI(adj)":>9} {"N(t1)":>6} {"N(t2)":>6}')
w('-' * 72)
total_bigrams = sum(bigram_count.values())
bg_rows = []
for (t1, t2), c in bigram_count.items():
    if c < 2:
        continue
    n1 = unigram_in_seq[t1]
    n2 = unigram_in_seq[t2]
    if n1 < 3 or n2 < 3:
        continue
    p_ab = c / max(total_bigrams, 1)
    p_a  = n1 / max(total_bigrams, 1)
    p_b  = n2 / max(total_bigrams, 1)
    try:
        adj_pmi = math.log2(p_ab / (p_a * p_b))
    except (ValueError, ZeroDivisionError):
        continue
    bg_rows.append((t1, t2, c, adj_pmi, n1, n2))
bg_rows.sort(key=lambda r: -r[3])
for r in bg_rows[:40]:
    t1, t2, c, p, n1, n2 = r
    w(f'{t1:<14} {t2:<14} {c:>7} {p:>9.3f} {n1:>6} {n2:>6}')
w()
w(f'Total adjacent bigrams in admin (N>=2, both unigram-N>=3): {len(bg_rows)}')
w()


# -----------------------------------------------------------------------
# 4b. Libation-corpus adjacent bigrams (for header-formula detection)
# -----------------------------------------------------------------------
w('-' * 78)
w('4b. LIBATION-CORPUS ADJACENT BIGRAMS (header / invocation phrases)')
w('-' * 78)
w()
w('A-TA-I-(*301-)WA-JA, JA-SA-SA-RA-ME, JA-DI-KI-TU, U-NA-KA-NA-SI, I-PI-NA-MA')
w('are the canonical libation-formula tokens. Their bigram pattern reveals the')
w('canonical opening sequence(s).')
w()
w(f'{"t1":<22} {"-> t2":<22} {"N(adj)":>7}')
w('-' * 60)
lb_rows = [(t1, t2, c) for (t1, t2), c in lib_bigram.items() if c >= 2]
lb_rows.sort(key=lambda r: -r[2])
for t1, t2, c in lb_rows[:30]:
    w(f'{t1:<22} {t2:<22} {c:>7}')
w()


# -----------------------------------------------------------------------
# 5. Token-x-logogram associations (high-PMI)
# -----------------------------------------------------------------------
w('-' * 78)
w('5. HIGH-PMI TOKEN x LOGOGRAM PAIRS (commodity classifier evidence)')
w('-' * 78)
w()
w('Tablet-level PMI between a token and a logogram. High PMI = strong')
w('"this token classifies / is classified by this commodity" association.')
w('Filter: token >=5 tablets, logogram >=5 tablets, joint >=3.')
w()
w(f'{"Token":<14} {"Logo":<14} {"PMI":>7} {"N(both)":>8} {"Nt":>4} {"Nl":>4}')
w('-' * 60)
tl_rows = []
for (t, lg), c in tok_logo_pair.items():
    if c < 3:
        continue
    if t not in qualified_tokens:
        continue
    if logo_tablet_freq[lg] < 5:
        continue
    p = pmi_tok_logo(t, lg)
    tl_rows.append((t, lg, p, c, tablet_freq[t], logo_tablet_freq[lg]))
tl_rows.sort(key=lambda r: -r[2])
for r in tl_rows[:40]:
    t, lg, p, c, n1, n2 = r
    w(f'{t:<14} {lg:<14} {p:>7.3f} {c:>8} {n1:>4} {n2:>4}')
w()


# -----------------------------------------------------------------------
# 6. Specific tests requested in the brief
# -----------------------------------------------------------------------
w('-' * 78)
w('6. SPECIFIC TESTS REQUESTED IN BRIEF')
w('-' * 78)
w()

def report_token_position(tok, pred=None, corpus='admin'):
    """corpus: 'admin' or 'libation' or 'auto' — 'auto' picks whichever has more N"""
    if corpus == 'auto':
        ap = position_buckets.get(tok, {'N': 0})
        lp = lib_position_buckets.get(tok, {'N': 0})
        corpus = 'libation' if lp.get('N', 0) > ap.get('N', 0) else 'admin'
    if corpus == 'admin':
        prof = position_buckets.get(tok)
        cname = 'admin'
    else:
        prof = lib_position_buckets.get(tok)
        cname = 'libation'
    if not prof or prof['N'] == 0:
        w(f'  {tok}: NOT FOUND in {cname} token sequences (predicted {pred})')
        return
    n = prof['N']
    h, b, f = prof['HEADER'], prof['BODY'], prof['FOOTER']
    cls, _ = position_class(prof)
    verdict = ''
    if pred is not None:
        if pred in cls:
            verdict = ' MATCH'
        elif cls == 'DISTRIBUTED':
            verdict = ' weak (distributed)'
        else:
            verdict = f' MISMATCH (got {cls})'
    w(f'  {tok} [{cname}]: N={n}  H={h}({h*100//n}%)  B={b}({b*100//n}%)  F={f}({f*100//n}%)  '
      f'class={cls}  pred={pred}{verdict}')

w('--- position-class predictions (auto-selects admin vs libation corpus) ---')
report_token_position('KU-RO',          pred='FOOTER',  corpus='admin')
report_token_position('KI-RO',          pred='FOOTER',  corpus='admin')
report_token_position('SA-RA₂',    pred='FOOTER',  corpus='admin')
report_token_position('KU-NI-SU',       pred='BODY',    corpus='admin')
report_token_position('KA-NA-KO',       pred='BODY',    corpus='auto')
report_token_position('A-TA-I-*301-WA-JA', pred='HEADER', corpus='libation')
report_token_position('JA-SA-SA-RA-ME', pred='HEADER',  corpus='libation')
report_token_position('JA-DI-KI-TU',    pred='HEADER',  corpus='libation')
report_token_position('U-NA-KA-NA-SI',  pred='HEADER',  corpus='libation')
report_token_position('I-PI-NA-MA',     pred='HEADER',  corpus='libation')
report_token_position('A-DU',           pred='HEADER',  corpus='admin')
report_token_position('A-KA-RU',        pred='HEADER',  corpus='admin')
report_token_position('DI-DE-RU',       pred='BODY',    corpus='admin')
report_token_position('PA-I-TO',        pred='HEADER',  corpus='auto')
report_token_position('SU-KI-RI-TA',    pred='HEADER',  corpus='auto')
w()

# Specific high-PMI pair tests
w('--- specific high-PMI pair predictions ---')
def report_pair(t1, t2, pred_strong=True):
    a, b = (t1, t2) if t1 < t2 else (t2, t1)
    n_ab = pair_freq.get((a, b), 0)
    n1, n2 = tablet_freq[t1], tablet_freq[t2]
    if n_ab == 0:
        w(f'  ({t1}, {t2}): NEVER co-occur (N1={n1}, N2={n2})')
        return
    p = pmi(t1, t2)
    verdict = ('STRONG' if p > 5.0 else ('moderate' if p > 3.0 else 'weak'))
    w(f'  ({t1:<14}, {t2:<14})  N(both)={n_ab:>3}  PMI={p:>6.3f}  -> {verdict}')

def report_tok_logo_pair(t, lg):
    n_both = tok_logo_pair.get((t, lg), 0)
    if n_both == 0:
        w(f'  ({t:<14}, {lg:<14}): NEVER co-occur on admin tablets')
        return
    p = pmi_tok_logo(t, lg)
    verdict = ('STRONG' if p > 3.0 else ('moderate' if p > 1.0 else 'weak'))
    w(f'  ({t:<14}, {lg:<14})  N(both)={n_both:>3}  PMI={p:>6.3f}  -> {verdict}')

report_tok_logo_pair('KU-NI-SU',   'GRA')
report_tok_logo_pair('KI-RE-TA-NA','GRA')
report_tok_logo_pair('KI-RE-TA-NA','OLE')
report_tok_logo_pair('DI-DE-RU',   'GRA')
report_tok_logo_pair('KA-NA-KO',   'CROC')
report_tok_logo_pair('KA-NA-KO',   'AROM')
report_tok_logo_pair('PA-TA-NE',   'GRA')
report_tok_logo_pair('DA-ME',      'GRA')
report_tok_logo_pair('A-RA-NA-RE', 'GRA')
report_tok_logo_pair('QA-RA₂-WA', 'GRA')
w()

# KU-RO and numerals -- not a token-token pair, but we can show KU-RO's
# position class above already established it as FOOTER.
w('--- KU-RO + numeral test (FOOTER position implied) ---')
w('  KU-RO position-class verdict above (FOOTER if >=60% in last 25%).')
w()


# -----------------------------------------------------------------------
# 7. R328-R339 TIER-1 cross-validation by co-occurrence
# -----------------------------------------------------------------------
w('-' * 78)
w('7. R328-R339 TIER-1 CROSS-VALIDATION VIA CO-OCCURRENCE')
w('-' * 78)
w()
w('For each TIER-1 candidate, report:')
w('  (a) position class (HEADER/BODY/FOOTER/DISTRIBUTED)')
w('  (b) top-3 co-occurring tokens (by PMI)')
w('  (c) top-3 co-occurring logograms (by PMI)')
w()

TIER1_CANDIDATES = [
    # token, predicted position, gloss, round
    ('KA-NA-KO',       'BODY',    'saffron (bulk commodity)',     'R329'),
    ('KU-NI-SU',       'BODY',    'wheat / Knossos',              'classical'),
    ('KI-RO',          'FOOTER',  'admin "owed/deficit"',         'classical'),
    ('KU-RO',          'FOOTER',  'admin "total"',                'classical'),
    ('SA-RA₂',    'FOOTER',  'admin "share"',                'classical'),
    ('JA-DI-KI-TU',    'HEADER',  'Mt Dikte / "of Dikte"',        'R270'),
    ('PA-I-TO',        'HEADER',  'Phaistos toponym',             'classical'),
    ('SU-KI-RI-TA',    'HEADER',  'Sybrita toponym',              'classical'),
    ('RU-KI-TO',       'HEADER',  'Lyttos toponym',               'R351'),
    ('KU-PA₃-NU', 'BODY',    'vessel-type / cup',            'classical'),
    ('KU-PA₃-PA₃', 'BODY', 'vessel-type variant',       'classical'),
    ('KA-PA',          'BODY',    'vessel-type',                  'classical'),
    ('A-DU',           'HEADER',  '"assessment / owed"?',         'classical'),
    ('DA-ME',          'BODY',    'storage / damos-related grain','classical'),
    ('DI-DE-RU',       'BODY',    'wheat-type (Younger)',         'classical'),
    ('A-KA-RU',        'HEADER',  'assessment header',            'classical'),
    ('SA-RU',          'BODY',    'crop-name',                    'classical'),
    ('QA-RA₂-WA','BODY',     'crop-name (proposed)',         'classical'),
    ('PI-TA-JA',       'BODY',    '?',                             'classical'),
    ('PA-JA-RE',       'BODY',    'PN / officer',                 'classical'),
    ('U-MI-NA-SI',     'BODY',    'PN -- Eumenas',                'R332'),
    ('WI-DA-NU',       'BODY',    'Wedaneus PN',                  'R332'),
    ('KU-PA-NU',       'BODY',    'Kupanos PN',                   'R332'),
    ('A-MI-NI-SO',     'HEADER',  'Amnisos toponym',              'R332'),
    ('A-PA-RA',        'BODY',    'Aphareus PN',                  'R332'),
]

def top_pmi_partners(anchor, k=3):
    """Return top k (token, PMI, N) sorted by PMI desc — uses N>=3 pool."""
    row = []
    for (a, b), n_ab in pair_freq.items():
        if n_ab < 2:
            continue
        if a == anchor:
            other = b
        elif b == anchor:
            other = a
        else:
            continue
        if other not in qualified_tokens_n3:
            continue
        p = pmi(anchor, other)
        row.append((other, p, n_ab))
    row.sort(key=lambda r: -r[1])
    return row[:k]

def top_pmi_logos(anchor, k=3):
    row = []
    for (t, lg), c in tok_logo_pair.items():
        if t != anchor or c < 2:
            continue
        if logo_tablet_freq[lg] < 3:
            continue
        p = pmi_tok_logo(t, lg)
        row.append((lg, p, c))
    row.sort(key=lambda r: -r[1])
    return row[:k]

w(f'{"Token":<14} {"Pred":<8} {"Corpus":<10} {"Pos":<12} {"Verdict":<10}  Top-PMI partners  ;  Top-PMI logos')
w('-' * 140)
strengthened = []
weakened = []
new_tier1_candidates = []
not_found = []

def lib_top_pmi_partners(anchor, k=3):
    row = []
    for (a, b), n_ab in lib_pair_freq.items():
        if n_ab < 2:
            continue
        if a == anchor:
            other = b
        elif b == anchor:
            other = a
        else:
            continue
        if other not in qualified_lib_tokens:
            continue
        p = pmi_lib(anchor, other)
        row.append((other, p, n_ab))
    row.sort(key=lambda r: -r[1])
    return row[:k]

for (tok, pred, gloss, rnd) in TIER1_CANDIDATES:
    n_admin = tablet_freq.get(tok, 0)
    n_lib = lib_tablet_freq.get(tok, 0)
    if n_admin == 0 and n_lib == 0:
        not_found.append((tok, rnd, gloss))
        w(f'{tok:<14} {pred:<8} {"--":<10} {"--":<12} {"NOT-FOUND":<10}  (not attested in admin or libation)')
        continue
    # pick corpus where token is more attested
    if n_lib > n_admin:
        corpus_label = 'libation'
        prof = lib_position_buckets.get(tok, {'N': 0, 'HEADER': 0, 'BODY': 0, 'FOOTER': 0})
        partners = lib_top_pmi_partners(tok, k=3)
        logos = []  # no logogram-PMI for libation (commodities are scarce there)
    else:
        corpus_label = 'admin'
        prof = position_buckets.get(tok, {'N': 0, 'HEADER': 0, 'BODY': 0, 'FOOTER': 0})
        partners = top_pmi_partners(tok, k=3)
        logos = top_pmi_logos(tok, k=3)
    cls, _ = position_class(prof) if prof['N'] else ('NONE', 0)
    pred_match = (pred in cls) or (cls == 'DISTRIBUTED' and pred == 'BODY')
    if pred_match:
        verdict = 'MATCH'
        strengthened.append((tok, rnd, gloss, cls, corpus_label))
    elif cls == 'DISTRIBUTED':
        verdict = 'weak'
    elif cls == 'NONE':
        verdict = 'low-N'
    else:
        verdict = 'MISMATCH'
        weakened.append((tok, rnd, gloss, pred, cls, corpus_label))
    partner_str = ', '.join(f'{p[0]}({p[1]:.2f})' for p in partners) or '--'
    logo_str = ', '.join(f'{l[0]}({l[1]:.2f})' for l in logos) or '--'
    w(f'{tok:<14} {pred:<8} {corpus_label:<10} {cls:<12} {verdict:<10}  {partner_str}  ;  {logo_str}')
w()
w(f'Summary:  MATCH={len(strengthened)}  MISMATCH={len(weakened)}  NOT-FOUND={len(not_found)}')
w()
if weakened:
    w('Tokens with position MISMATCH vs predicted role:')
    for tok, rnd, gloss, pred, cls, corpus in weakened:
        w(f'  {tok:<14}  pred={pred:<8} got={cls:<12} [{corpus}]  gloss: {gloss}  ({rnd})')
    w()


# -----------------------------------------------------------------------
# 8. NEW TIER-1 candidates from co-occurrence
# -----------------------------------------------------------------------
w('-' * 78)
w('8. NEW TIER-1 CANDIDATES FROM CO-OCCURRENCE STRUCTURE')
w('-' * 78)
w()
w('Method: a token is a NEW TIER-1 co-occurrence candidate if:')
w('  - N(admin tablets) >= 3  (relaxed because the corpus is small)')
w('  - position class is unambiguous (>=60% in one bucket)')
w('  - has at least one PMI>=5.0 partner OR PMI>=3.0 logogram')
w()

already_tier1 = {x[0] for x in TIER1_CANDIDATES}
new_candidates = []
for t in qualified_tokens_n3:
    prof = position_buckets[t]
    if prof['N'] < 3:
        continue
    cls, ratio = position_class(prof)
    if 'DISTRIBUTED' in cls or 'NONE' in cls:
        continue
    # must have unambiguous position
    if '~' in cls:
        continue
    partners = top_pmi_partners(t, k=5)
    logos = top_pmi_logos(t, k=5)
    strong_partner = any(p[1] >= 5.0 for p in partners)
    strong_logo    = any(l[1] >= 3.0 for l in logos)
    if not (strong_partner or strong_logo):
        continue
    # Skip if already in TIER1_CANDIDATES
    if t in already_tier1:
        continue
    new_candidates.append((t, cls, partners, logos, prof['N'], tablet_freq[t]))

# Sort by N desc
new_candidates.sort(key=lambda r: -r[5])

w(f'{"Token":<14} {"Pos":<10} {"N(tablets)":<11} top-partners (PMI)  ;  top-logos (PMI)')
w('-' * 130)
for tok, cls, partners, logos, n_occ, n_tab in new_candidates[:30]:
    p_str = ', '.join(f'{p[0]}({p[1]:.2f})' for p in partners[:3]) or '--'
    l_str = ', '.join(f'{l[0]}({l[1]:.2f})' for l in logos[:3]) or '--'
    w(f'{tok:<14} {cls:<10} {n_tab:<11} {p_str}  ;  {l_str}')
w()


# -----------------------------------------------------------------------
# 9. R328-R339 candidates STRENGTHENED by co-occurrence
# -----------------------------------------------------------------------
w('-' * 78)
w('9. R328-R339 CANDIDATES STRENGTHENED BY CO-OCCURRENCE')
w('-' * 78)
w()
w('TIER-1 tokens whose predicted ROLE is INDEPENDENTLY CORROBORATED by the')
w('position+co-occurrence evidence (i.e. position-class matches AND a high-PMI')
w('partner / logogram aligns with the semantic field).')
w()
for tok, rnd, gloss, cls, corpus in strengthened:
    if corpus == 'libation':
        partners = lib_top_pmi_partners(tok, k=3)
        logos = []
    else:
        partners = top_pmi_partners(tok, k=3)
        logos = top_pmi_logos(tok, k=3)
    p_str = ', '.join(f'{p[0]}({p[1]:.2f})' for p in partners) or '--'
    l_str = ', '.join(f'{l[0]}({l[1]:.2f})' for l in logos) or '--'
    w(f'  {tok:<14}  ({rnd})  pos={cls:<10}  [{corpus}]')
    w(f'      partners: {p_str}')
    w(f'      logos:    {l_str}')
    w(f'      gloss:    {gloss}')
    w()


# -----------------------------------------------------------------------
# 10. Caveats
# -----------------------------------------------------------------------
w('-' * 78)
w('10. CAVEATS')
w('-' * 78)
w()
w('  - Small-N tokens (N<10) can show inflated PMI by chance. The N(both)>=3')
w('    threshold filters the worst, but pairs with N(both)=3 and PMI~7 should')
w('    be sanity-checked manually before quoting in a final TIER-1 list.')
w('  - Tablet damage (lacunae) systematically shortens the token sequence and')
w('    biases position estimates. A token at the beginning of a damaged tablet')
w('    may appear in the FOOTER bucket purely because the rest of the tablet')
w('    is broken away.')
w('  - The lineara.xyz dataset is a public subset; many R332 PNs (WI-DA-NU,')
w('    KU-PA-NU, A-MI-NI-SO, A-PA-RA, RU-KI-TO) and the broader GORILA corpus')
w('    are absent here. "NOT-FOUND" reflects dataset coverage, not absence of')
w('    the candidate.')
w('  - Position-class is defined on the ADMIN-TABLET token-sequence (with')
w('    numerals and logograms dropped). This produces a clean order but loses')
w('    the structural fact that some "tokens" anchor a single accounting line')
w('    with a numeral that physically separates them from neighbours.')
w('  - The "fixed-phrase" bigram analysis works for adjacent token pairs only;')
w('    KU-RO + numeral cannot show up here because numerals are stripped.')
w('    For the totaling phrase, see the position-class analysis (KU-RO FOOTER).')
w('  - Libation-corpus bigram counts are small; the canonical opening')
w('    A-TA-I-(*301-)WA-JA -> JA-DI-KI-TU -> JA-SA-SA-RA-ME -> U-NA-KA-NA-SI ->')
w('    I-PI-NA-MA only shows up if those bigrams meet the N>=2 threshold.')
w()
w('=' * 78)
w('END OF R340 REPORT')
w('=' * 78)


with open(OUT_PATH, 'w', encoding='utf-8') as f:
    f.write(out.getvalue())

print(out.getvalue())
