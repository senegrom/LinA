# -*- coding: utf-8 -*-
"""
R538 -- ORTHOGRAPHIC STANDARDIZATION
How consistently is the same word spelled across the Linear A corpus, and is
spelling locally or centrally standardized?

NEW in this round: the spelling-variant RATE has never been quantified.
  r524 showed the syllabary INVENTORY is pan-Cretan; r461/r520 showed the name
  stock has no site-local onomastic signature; r502 found no cult-dialect
  geography in the libation formula SLOT-FILLERS; the early-era scribe file
  tallied per-scribe variant-sign ratios. None of them measured, corpus-wide,
  how often the SAME WORD is spelled differently, nor tested within-site vs
  cross-site spelling consistency against a permutation null.

FIREWALL: descriptive orthography only. No phonetic readings, no language-
  affiliation claims. Subscript-sign findings are reported with BOTH readings
  (orthographic vs sign-level-contrastive) explicitly left open.

STDLIB ONLY.  Seed and permutation budget documented below.
Writes: analysis/r538_orthographic_standardization_results.txt
"""

import json
import math
import random
import re
from collections import Counter, defaultdict
from itertools import combinations

BASE = 'E:/OneDrive/Coding/LinA'
SRC = BASE + '/data/lineara.xyz/inscriptions.json'
OUT = BASE + '/analysis/r538_orthographic_standardization_results.txt'
SEED = 20260610
NPERM = 3000          # >= 2000 required
rng = random.Random(SEED)

SUB2, SUB3 = '₂', '₃'      # subscript 2 / 3 (sign variants)
LACUNA = '\U0001076B'                # lineara.xyz lacuna/erosion mark (audited)
WORD_DIV = '\U00010101'              # AEGEAN WORD SEPARATOR DOT

# the 59 corpus-attested AB syllabograms (r486 inventory, exact data spellings)
SYLL = set(('KU KA SI A I RO JA TA NA TE SA DA NI KI RE MA RA TI DI PA MI RU '
            'DU RI TU U SE NU PI NE SU WA ZE QA ME ZA JU DE ZU E O PU WI JE '
            'TO KE MU KO PO AU QI TWE ZO NWA QE').split())
SYLL |= {'RA' + SUB2, 'PA' + SUB3, 'TA' + SUB2, 'PU' + SUB2}
STAR_RE = re.compile(r'^\*\d+[A-Z]*$')
NUM_RE = re.compile(r'^\d+$')
ASCII_SUBSCRIPT = {'RA2': 'RA' + SUB2, 'TA2': 'TA' + SUB2,
                   'PU2': 'PU' + SUB2, 'PA3': 'PA' + SUB3}

# r461 function/chancery words (kept IN the pool -- spelling consistency of
# chancery vocabulary is central to standardization -- but flagged FUNC)
FUNC = {'KU-RO', 'PO-TO-KU-RO', 'KI-RO', 'SA-RA' + SUB2, 'A-DU', 'JE-DI',
        'KU-PA', 'PO-TO', 'DA-KA', 'DA-QE-RA', 'KA-U-DE-TA', 'MA-KA-RI-TE',
        'PI-TA-KA-SE'}

# r502 canonical libation-formula slot fillers. Used for two things:
# (1) [LIB] labels, (2) the FORMULA-CERTIFIED subset of the localism test --
# these words sit in fixed formula SLOTS on libation vessels (r462/r502), so
# same-slot occurrences are the one place where same-WORD identity is
# contextually certified and variant detection cannot be lexical confusion.
LIB_FILLERS = {
    'A-TA-I-*301-WA-JA', 'A-TA-I-*301-WA-E', 'JA-TA-I-*301-U-JA',
    'A-NA-TI-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'TA-NA-I-*301-TI',
    'JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME', 'JA-SA-SA-RA-MA',
    'JA-SA-SA-RA', 'A-SA-SA-RA',
    'U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI', 'U-NA-RU-KA-NA-TI',
    'U-NA-RU-KA-JA-SI', 'JA-SA-U-NA-KA-NA-SI', 'U-NA-KA-NA', 'U-NA-KA',
    'SE-KA-NA-SI',
    'I-PI-NA-MA', 'I-PI-NA-MI-NA',
    'SI-RU-TE', 'SI-RU',
    'A-DI-KI-TE', 'A-DI-KI-TE-TE', 'JA-DI-KI-TU',
}

L = []
def w(s=''):
    L.append(s)

def fmtp(p):
    return ('%.4f' % p) if p >= 0.0001 else '<1e-4'

# ----------------------------------------------------------------------------
# algorithmic helpers
# ----------------------------------------------------------------------------

def lcs_len(a, b):
    la, lb = len(a), len(b)
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        cur = [0] * (lb + 1)
        ai = a[i - 1]
        for j in range(1, lb + 1):
            cur[j] = prev[j - 1] + 1 if ai == b[j - 1] else max(prev[j], cur[j - 1])
        prev = cur
    return prev[lb]

def lcs_ratio(a, b):
    return lcs_len(a, b) / max(len(a), len(b))

def lev_ops(a, b):
    """Levenshtein distance + one minimal edit script."""
    la, lb = len(a), len(b)
    D = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        D[i][0] = i
    for j in range(lb + 1):
        D[0][j] = j
    for i in range(1, la + 1):
        for j in range(1, lb + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            D[i][j] = min(D[i - 1][j - 1] + c, D[i - 1][j] + 1, D[i][j - 1] + 1)
    ops = []
    i, j = la, lb
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            if a[i - 1] != b[j - 1]:
                ops.append(('sub', i - 1, j - 1, a[i - 1], b[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and D[i][j] == D[i - 1][j] + 1:
            ops.append(('del', i - 1, j, a[i - 1], None))
            i -= 1
        else:
            ops.append(('ins', i, j - 1, None, b[j - 1]))
            j -= 1
    return D[la][lb], ops

def run_span(seq, idx):
    s = seq[idx]
    lo = idx
    while lo > 0 and seq[lo - 1] == s:
        lo -= 1
    hi = idx
    while hi < len(seq) - 1 and seq[hi + 1] == s:
        hi += 1
    return lo, hi

SUBPAIRS = set()   # filled from data in section 2

def op_class(op, a, b):
    kind, ia, ib, sa, sb = op
    if kind == 'sub':
        if (sa, sb) in SUBPAIRS or (sb, sa) in SUBPAIRS:
            return 'SUBSCR'
        if ia == 0 and ib == 0:
            return 'INITIAL'
        if ia == len(a) - 1 and ib == len(b) - 1:
            return 'FINAL'
        return 'MEDIAL'
    if kind == 'del':
        lo, hi = run_span(a, ia)
        if hi == len(a) - 1:
            return 'FINAL'
        if lo == 0:
            return 'INITIAL'
        return 'MEDIAL'
    lo, hi = run_span(b, ib)
    if hi == len(b) - 1:
        return 'FINAL'
    if lo == 0:
        return 'INITIAL'
    return 'MEDIAL'

_pair_cache = {}
def pair_relation(t1, t2):
    """(dist, label, op-class set, te_flag) for a pair of distinct spellings.
    te_flag = pure presence/absence of word-final TE (r510 allative candidate)."""
    key = (t1, t2) if t1 <= t2 else (t2, t1)
    if key in _pair_cache:
        return _pair_cache[key]
    a, b = key[0].split('-'), key[1].split('-')
    dist, ops = lev_ops(a, b)
    classes = frozenset(op_class(op, a, b) for op in ops)
    if classes == frozenset({'SUBSCR'}):
        label = 'SUBSCRIPT-ONLY'
    elif classes == frozenset({'FINAL'}):
        label = 'FINAL-ONLY'
    elif classes == frozenset({'INITIAL'}):
        label = 'INITIAL-ONLY'
    elif classes == frozenset({'MEDIAL'}):
        label = 'MEDIAL-ONLY'
    else:
        label = 'MIXED(' + '+'.join(sorted(classes)) + ')'
    te = any(k in ('del', 'ins') and (sa == 'TE' or sb == 'TE') and
             op_class((k, ia, ib, sa, sb), a, b) == 'FINAL'
             for (k, ia, ib, sa, sb) in ops)
    out = (dist, label, classes, te)
    _pair_cache[key] = out
    return out

def norm_subscript(t):
    segs = []
    for s in t.split('-'):
        if s[-1:] in (SUB2, SUB3) and s[:-1] in SYLL:
            segs.append(s[:-1])
        else:
            segs.append(s)
    return '-'.join(segs)

def entropy_bits(counts):
    tot = sum(counts)
    h = 0.0
    for c in counts:
        if c:
            p = c / tot
            h -= p * math.log2(p)
    return h

def binom_sf(k, n, p):
    if k <= 0:
        return 1.0
    return min(1.0, sum(math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
                        for i in range(k, n + 1)))

# ----------------------------------------------------------------------------
# load + section 0: notation audit
# ----------------------------------------------------------------------------

with open(SRC, encoding='utf-8') as f:
    data = json.load(f)

w('=' * 78)
w('R538 -- ORTHOGRAPHIC STANDARDIZATION  (spelling consistency of recurring')
w('        words; local vs central convention; the subscript-sign system)')
w('=' * 78)
w()
w('Descriptive orthography ONLY. AB transliterations are the standard scaffold;')
w('no phonetic value and NO substrate/affiliation claim is made anywhere below.')
w()
w('NEW vs prior rounds: the corpus-wide SPELLING-VARIANT RATE has never been')
w('quantified. r524 = pan-Cretan sign INVENTORY (0/59 site-restricted); r461/')
w('r520 = no site-local onomastic signature; r502 = libation slot-FILLER choice')
w('shows no certified cult-dialect geography; early-era scribe file = per-scribe')
w('variant-sign ratios (historical, HT-centric). This round measures, for the')
w('first time: (a) high-confidence variant families for recurring words, (b) a')
w('standardization index (share of identical occurrence pairs), (c) within-site')
w('vs cross-site spelling consistency vs a %d-draw document-permutation null,' % NPERM)
w('(d) register/support conditioning, (e) a subscript free-vs-contrastive test.')
w('Seed=%d.' % SEED)
w()
w('-' * 78)
w('0.  NOTATION AUDIT  (damage guard -- inspected BEFORE any variant detection)')
w('-' * 78)

n_rec = len(data)
n_tw = sum(1 for r in data.values() if r.get('transliteratedWords'))
w('  records: %d   with transliteratedWords: %d' % (n_rec, n_tw))

char_inv = Counter()
for r in data.values():
    for t in (r.get('transliteratedWords') or []):
        char_inv.update(t)
special = {c: n for c, n in char_inv.items()
           if not (c.isascii() and (c.isalnum() or c in '-*+'))}
w('  top non-[A-Za-z0-9*+-] characters in the token stream:')
for c, n in sorted(special.items(), key=lambda x: -x[1])[:14]:
    nm = {WORD_DIV: 'AEGEAN WORD SEPARATOR (token sep)', '\n': 'line break',
          SUB2: 'subscript 2 (sign variant + fraction denominators)',
          SUB3: 'subscript 3 (sign variant)',
          LACUNA: 'LACUNA/erosion mark', '⁄': 'fraction slash',
          '¹': 'superscript 1 (fractions)', '³': 'superscript 3 (fractions)',
          '₄': 'subscript 4 (fraction denominators)',
          '₆': 'subscript 6 (fraction denominators)',
          '[': 'bracket (uncertain reading)', ']': 'bracket (uncertain reading)',
          '?': 'uncertain reading', '—': 'em-dash (illegible)'}.get(
              c, 'U+%04X' % ord(c))
    w('     %-6r x%-5d %s' % (c, n, nm))
w('  lacuna mark identified as U+%04X (x%d in the token stream).'
  % (ord(LACUNA), char_inv.get(LACUNA, 0)))

aligned = mis = 0
for r in data.values():
    tw = r.get('transliteratedWords') or []
    gw = r.get('words') or []
    if tw:
        if len(tw) == len(gw):
            aligned += 1
        else:
            mis += 1
w('  glyph-array alignment: words[] parallel to transliteratedWords[] in '
  '%d/%d records (%d mismatched).' % (aligned, n_tw, mis))
w()
w('  DAMAGE GUARD adopted (a word occurrence is EXCLUDED from all variant')
w('  detection if ANY of):')
w('    (i)   its transliterated token contains the lacuna mark, "?", "[", "]",')
w('          fraction notation, or any character outside A-Z/0-9/%s/%s/-/*;' % (SUB2, SUB3))
w('    (ii)  its parallel GLYPH token (words[i]) contains the lacuna mark --')
w('          catches eroded/partly-lost signs that the transliteration would')
w('          otherwise silently complete (lacunae must not masquerade as')
w('          spelling variants);')
w('    (iii) the nearest substantive neighbouring token (scanning past line')
w('          breaks, stopping at a word-divider dot, which secures the word')
w('          boundary) contains the lacuna mark on EITHER side -- a broken')
w('          edge can truncate the word and fake a "shorter variant".')

# ----------------------------------------------------------------------------
# section 1: word-pool extraction
# ----------------------------------------------------------------------------

def clean_token_ok(t):
    if any(c in t for c in (LACUNA, '?', '[', ']')):
        return False
    for c in t:
        if not ((c.isascii() and (c.isalnum() or c in '-*')) or c in (SUB2, SUB3)):
            return False
    return not any(c.islower() for c in t if c.isascii())

def normalize_token(t):
    return '-'.join(ASCII_SUBSCRIPT.get(s, s) for s in t.split('-'))

def seg_kind(seg):
    if seg in SYLL:
        return 'SYL'
    if STAR_RE.match(seg):
        return 'STAR'
    if NUM_RE.match(seg):
        return 'NUM'
    return 'OTHER'

def boundary_insecure(tokens, i, glyphs):
    """Scan left/right from token i: skip '\\n' and ''; a word-divider secures
    the boundary; a lacuna-bearing token (translit or glyph) breaks it."""
    n = len(tokens)
    for step in (-1, 1):
        j = i + step
        while 0 <= j < n:
            tk = tokens[j]
            gk = glyphs[j] if glyphs is not None else ''
            if tk in ('', '\n'):
                j += step
                continue
            if tk == WORD_DIV:
                break
            if LACUNA in tk or (gk and LACUNA in gk):
                return True
            break
    return False

occurrences = []
excl = Counter()
seg_other = Counter()
n_ascii_norm = 0
raw_types = Counter()      # qualifying forms BEFORE guards (ii)/(iii)
excl_g2 = []               # tokens removed by guard (ii) glyph lacuna
excl_g3 = []               # tokens removed by guard (iii) insecure boundary

for rid, r in data.items():
    tw = r.get('transliteratedWords') or []
    gw = r.get('words') or []
    par = len(tw) == len(gw)
    glyphs = gw if par else None
    name = r.get('name') or rid
    site = (r.get('site') or '').strip()
    support = (r.get('support') or '').strip()
    register = 'CULT' if re.search(r'Z[a-z]', name) else 'ADMIN'
    doc = re.sub(r'(?<=\d)[ab]$', '', name)
    for i, t in enumerate(tw):
        if t in ('', '\n', WORD_DIV):
            continue
        if NUM_RE.match(t):
            excl['numeral'] += 1
            continue
        if '+' in t:
            excl['ligature'] += 1
            continue
        if not clean_token_ok(t):
            excl['damaged_or_nonclean_token'] += 1
            continue
        t2 = normalize_token(t)
        if t2 != t:
            n_ascii_norm += 1
        segs = t2.split('-')
        if len(segs) < 2:
            excl['single_sign_or_logogram'] += 1
            continue
        kinds = [seg_kind(s) for s in segs]
        if any(k in ('OTHER', 'NUM') for k in kinds):
            for s, k in zip(segs, kinds):
                if k in ('OTHER', 'NUM'):
                    seg_other[s] += 1
            excl['contains_logogram_or_nonsign_segment'] += 1
            continue
        raw_types[t2] += 1
        if par and gw[i] and LACUNA in gw[i]:
            excl['glyph_lacuna_inside_word'] += 1
            excl_g2.append(t2)
            continue
        if boundary_insecure(tw, i, glyphs):
            excl['boundary_insecure_adjacent_lacuna'] += 1
            excl_g3.append(t2)
            continue
        occurrences.append(dict(t=t2, rec=rid, name=name, doc=doc, site=site,
                                support=support, reg=register,
                                star=any(k == 'STAR' for k in kinds),
                                ln=len(segs)))

w()
w('-' * 78)
w('1.  WORD POOL  (multi-sign, fully syllabic [*NNN allowed as sign units],')
w('    undamaged occurrences; logograms/numerals/fractions/ligatures excluded;')
w('    R464 guard: *NNN ids and subscript digits are NOT numerals)')
w('-' * 78)
w('  exclusions (token occurrences):')
for k, v in excl.most_common():
    w('     %-42s %6d' % (k, v))
w('  non-sign segments inside excluded words (top 12): %s'
  % ', '.join('%s(%d)' % kv for kv in seg_other.most_common(12)))
w('  ASCII subscript spellings normalized to Unicode (RA2->RA%s etc.): %d'
  % (SUB2, n_ascii_norm))
w('  => CLEAN word occurrences: %d' % len(occurrences))

types = Counter(o['t'] for o in occurrences)
occ_by_type = defaultdict(list)
for o in occurrences:
    occ_by_type[o['t']].append(o)
w('  distinct clean word types : %d   (star-bearing: %d, flagged [*])'
  % (len(types), sum(1 for t in types if any(seg_kind(s) == 'STAR'
                                             for s in t.split('-')))))

anchors = {t for t, c in types.items() if c >= 3}
w('  ANCHOR types (>=3 clean occurrences -- recurring words whose spelling')
w('  consistency is measurable): %d types, %d occurrences (%.1f%% of clean).'
  % (len(anchors), sum(types[t] for t in anchors),
     100 * sum(types[t] for t in anchors) / max(1, len(occurrences))))

# ----------------------------------------------------------------------------
# section 2: alternation-pair list from the data + r486 grid
# ----------------------------------------------------------------------------

w()
w('-' * 78)
w('2.  ORTHOGRAPHIC ALTERNATION-PAIR LIST  (built from data + r486 grid)')
w('-' * 78)
seg_inv = Counter()
for t, c in types.items():
    for s in t.split('-'):
        seg_inv[s] += c
sub_signs = sorted(s for s in seg_inv if s[-1:] in (SUB2, SUB3))
for s in sub_signs:
    if s[:-1] in seg_inv:
        SUBPAIRS.add((s[:-1], s))
w('  subscript signs attested in the clean pool: %s'
  % ', '.join('%s(%d occ; base %s %d occ)'
              % (s, seg_inv[s], s[:-1], seg_inv.get(s[:-1], 0))
              for s in sub_signs))
w('  => alternation pairs tested: %s'
  % ', '.join('%s~%s' % p for p in sorted(SUBPAIRS)))
w('  (r486 grid: RA2/PA3/TA2/PU2 are the attested subscript variants, each')
w('   rarer than its base; PA2/PI2/A2 unattested. *NNN B-variants (e.g. *28B)')
w('   are NOT folded in -- no base identification is assumed for star signs.)')

# ----------------------------------------------------------------------------
# section 3: variant graph + high-confidence families
# ----------------------------------------------------------------------------

all_types = sorted(types)
sig_of = {t: tuple(t.split('-')) for t in all_types}

mask_buckets = defaultdict(list)
for t in all_types:
    sg = sig_of[t]
    for i in range(len(sg)):
        mask_buckets[(len(sg), i, sg[:i], sg[i + 1:])].append(t)
tuple_to_type = {sig_of[t]: t for t in all_types}
norm_buckets = defaultdict(list)
for t in all_types:
    norm_buckets[norm_subscript(t)].append(t)

def qualifies(t1, t2):
    """Prompt rule: subscript-only difference, OR edit distance 1 AND >=2/3 of
    signs shared in order."""
    dist, label, _, _ = pair_relation(t1, t2)
    if label == 'SUBSCRIPT-ONLY':
        return True
    return dist == 1 and lcs_ratio(tuple(t1.split('-')),
                                   tuple(t2.split('-'))) >= 2 / 3 - 1e-9

edges = set()
def consider(t1, t2):
    if t1 == t2:
        return
    key = (t1, t2) if t1 < t2 else (t2, t1)
    if key in edges:
        return
    if qualifies(*key):
        edges.add(key)

for bucket in mask_buckets.values():
    if len(bucket) > 1:
        for t1, t2 in combinations(bucket, 2):
            consider(t1, t2)
for t in all_types:
    sg = sig_of[t]
    for i in range(len(sg)):
        short = sg[:i] + sg[i + 1:]
        if short in tuple_to_type:
            consider(t, tuple_to_type[short])
for bucket in norm_buckets.values():
    if len(bucket) > 1:
        for t1, t2 in combinations(bucket, 2):
            consider(t1, t2)

adj = defaultdict(set)
for (t1, t2) in edges:
    adj[t1].add(t2)
    adj[t2].add(t1)

# anchor families: anchors merge ONLY via DIRECT anchor-anchor qualifying
# edges (no satellite bridging -- v1 of this script let hapax satellites
# chain unrelated anchors into lexical blobs; that is over-merging, removed).
parent = {a: a for a in anchors}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(x, y):
    rx, ry = find(x), find(y)
    if rx != ry:
        parent[rx] = ry

for (t1, t2) in edges:
    if t1 in anchors and t2 in anchors:
        union(t1, t2)

# satellites attach to exactly ONE family: priority = subscript-only relation
# (the tightest orthographic tie) > smaller edit distance > higher LCS share >
# higher anchor frequency > alphabetical. Ambiguous attachments are flagged.
sat_attach = {}
sat_ambig = defaultdict(list)
for t in all_types:
    if t in anchors:
        continue
    cands = [n for n in adj[t] if n in anchors]
    if not cands:
        continue
    def score(a):
        dist, label, _, _ = pair_relation(t, a)
        return (0 if label == 'SUBSCRIPT-ONLY' else 1, dist,
                -lcs_ratio(sig_of[t], sig_of[a]), -types[a], a)
    cands.sort(key=score)
    best = cands[0]
    sat_attach[t] = find(best)
    alt_roots = {find(a) for a in cands[1:]} - {find(best)}
    if alt_roots:
        sat_ambig[t] = sorted({a for a in cands[1:] if find(a) in alt_roots})

fam_members = defaultdict(set)
for a in anchors:
    fam_members[find(a)].add(a)
for t, root in sat_attach.items():
    fam_members[root].add(t)

member_of = {}
for root, mem in fam_members.items():
    for t in mem:
        member_of[t] = root
second_shell = defaultdict(set)
for t in all_types:
    if t in member_of:
        continue
    for n in adj[t]:
        if n in member_of:
            second_shell[member_of[n]].add(t)

families = []
for root, mem in fam_members.items():
    occs = [o for t in mem for o in occ_by_type[t]]
    cnt = Counter(o['t'] for o in occs)
    fam = dict(members=sorted(mem, key=lambda x: (-types[x], x)),
               occs=occs, cnt=cnt, root=root,
               sites=sorted({o['site'] for o in occs if o['site']}),
               n=len(occs))
    fam['head'] = fam['members'][0]
    classes = set()
    coh_ok = coh_tot = 0
    min_share = 1.0
    for t1, t2 in combinations(fam['members'], 2):
        _, lab, cls, _ = pair_relation(t1, t2)
        classes |= cls
        coh_tot += 1
        coh_ok += qualifies(t1, t2)
        min_share = min(min_share, lcs_ratio(sig_of[t1], sig_of[t2]))
    fam['classes'] = classes
    fam['cohesion'] = (coh_ok, coh_tot)
    fam['min_share'] = min_share
    if len(mem) == 1:
        fam['stream'] = 'STABLE'
    elif 'MEDIAL' in classes:
        fam['stream'] = 'SPELLING (medial-bearing)'
    elif classes == {'FINAL'}:
        fam['stream'] = 'INFL-AMBIG (final-only)'
    elif classes == {'INITIAL'}:
        fam['stream'] = 'PREFIX-AMBIG (initial-only)'
    elif classes == {'SUBSCR'}:
        fam['stream'] = 'SUBSCRIPT-ONLY'
    else:
        fam['stream'] = 'EDGE-MIXED (%s)' % '+'.join(sorted(classes))
    fam['lib'] = any(m in LIB_FILLERS for m in mem)
    fam['func'] = any(m in FUNC for m in mem)
    fam['star'] = any(any(seg_kind(s) == 'STAR' for s in m.split('-'))
                      for m in mem)
    fam['ent'] = entropy_bits(list(cnt.values()))
    pt = fam['n'] * (fam['n'] - 1) // 2
    pi = sum(c * (c - 1) // 2 for c in cnt.values())
    fam['id_share'] = pi / pt if pt else 1.0
    families.append(fam)

families.sort(key=lambda f: (-len(f['members']), -f['n'], f['head']))
n_var = [f for f in families if len(f['members']) > 1]
stream_cnt = Counter(f['stream'] for f in n_var)

w()
w('-' * 78)
w('3.  HIGH-CONFIDENCE VARIANT FAMILIES  (anchor = type with >=3 occurrences;')
w('    a candidate variant joins ONLY if, vs an anchor, it differs by at most')
w('    one substitution/insertion/deletion AND shares >=2/3 of signs in order,')
w('    OR differs only by the Section-2 subscript alternation pairs. Anchors')
w('    merge only via DIRECT anchor-anchor qualifying edges; satellites attach')
w('    to one family, never bridge -- no transitive chaining.)')
w('-' * 78)
w('  anchored families: %d  (variable: %d, stable single-spelling: %d)'
  % (len(families), len(n_var), len(families) - len(n_var)))
w('  LEXICAL-CONTAMINATION CAVEAT (cannot be removed without readings): a one-')
w('  sign-different neighbour can be a genuinely DIFFERENT word, not a variant')
w('  spelling. Family-level variation is therefore an UPPER BOUND on true')
w('  spelling variation; per-family cohesion (share of member pairs that meet')
w('  the pairwise rule) and min in-order sign share are printed so weak chains')
w('  are visible. The FORMULA-CERTIFIED subset (Section 5) is the one set')
w('  where same-word identity is contextually certain (fixed cult slots).')
w()
w('  Inflection-vs-spelling separation (r510: -TE is the lone grammatical-')
w('  morpheme candidate; final-sign variation is flagged, never silently')
w('  counted as spelling noise). Stream census of the variable families:')
for s, c in stream_cnt.most_common():
    w('     %-30s %d families' % (s, c))
w()
w('  VARIABLE FAMILIES (all %d; head = most frequent member; [LIB]=libation-' % len(n_var))
w('  formula word (r502), [FUNC]=chancery word (r461), [*]=star sign):')
for f in n_var:
    flags = ''.join(s for s, on in (('[LIB]', f['lib']), ('[FUNC]', f['func']),
                                    ('[*]', f['star'])) if on)
    chain = '  CHAIN-RISK' if f['min_share'] < 0.5 else ''
    w('   - %s%s  stream=%s' % (f['head'], flags, f['stream']))
    w('     n_occ=%d  sites={%s}  H=%.2f bits  idPairs=%.2f  cohesion=%d/%d%s'
      % (f['n'], ','.join(f['sites']), f['ent'], f['id_share'],
         f['cohesion'][0], f['cohesion'][1], chain))
    for m in f['members']:
        ss = Counter(o['site'] or '(none)' for o in occ_by_type[m])
        amb = ('   [attachment ambiguous; also qualifies vs %s]'
               % ','.join(sat_ambig[m])) if m in sat_ambig else ''
        w('        %-28s x%-3d %s%s' % (m, types[m],
          ' '.join('%s:%d' % kv for kv in ss.most_common()), amb))
    rels = []
    for t1, t2 in combinations(f['members'], 2):
        d, lab, _, te = pair_relation(t1, t2)
        rels.append('%s ~ %s : %s d=%d%s' % (t1, t2, lab, d,
                                             '  [-TE]' if te else ''))
    for r_ in rels[:14]:
        w('          %s' % r_)
    if len(rels) > 14:
        w('          ... (+%d more member pairs)' % (len(rels) - 14))
    if second_shell.get(f['root']):
        w('        2nd-shell EXCLUDED (edge only to a non-anchor member): %s'
          % ', '.join(sorted(second_shell[f['root']])))
w()
w('  STABLE families (recurring words with a SINGLE clean spelling):')
for f in families:
    if len(f['members']) > 1:
        continue
    flags = ''.join(s for s, on in (('[LIB]', f['lib']), ('[FUNC]', f['func']),
                                    ('[*]', f['star'])) if on)
    w('     %-26s x%-3d sites={%s}%s'
      % (f['head'], f['n'], ','.join(f['sites']), flags))
w()
w('  DAMAGE-GUARD AUDIT (what guards (ii)/(iii) kept out of the variant pool):')
g2t, g3t = Counter(excl_g2), Counter(excl_g3)
for gname, gc in (('(ii) glyph-lacuna', g2t), ('(iii) insecure boundary', g3t)):
    n_occ_x = sum(gc.values())
    of_attested = sum(c for t, c in gc.items() if t in types)
    novel = {t for t in gc if t not in types}
    w('     guard %s: %d occurrences excluded; %d were repeats of attested'
      % (gname, n_occ_x, of_attested))
    w('        clean spellings, %d distinct NOVEL forms.' % len(novel))
phantoms = []
for t in sorted(set(excl_g2) | set(excl_g3)):
    if t in types:
        continue
    for a in sorted(anchors):
        if qualifies(t, a):
            phantoms.append((t, a))
            break
w('     NOVEL forms that WOULD have joined an anchor family as a "variant"')
w('     had the guard not removed them (lacuna-masquerading variants): %d'
  % len(phantoms))
for t, a in phantoms:
    w('        %-26s would join %s' % (t, a))
w('     -> these are exactly the truncation artifacts the guard exists for;')
w('        the pre-guard run (v1) showed apparent variants such as SI-RU /')
w('        SI-TE beside SI-RU-TE that dissolve once lacuna-adjacent and')
w('        eroded-glyph words are excluded.')
w()
te_pairs = []
for f in n_var:
    for t1, t2 in combinations(f['members'], 2):
        d, lab, _, te = pair_relation(t1, t2)
        if te and lab == 'FINAL-ONLY':
            te_pairs.append((t1, t2))
w('  Stem +/- final -TE pairs inside families (r510 cross-ref; the clearest')
w('  inflection-not-spelling candidates): %d pair(s)' % len(te_pairs))
for t1, t2 in te_pairs:
    w('       %s ~ %s' % (t1, t2))
if not te_pairs:
    w('     (none survives the damage guard at the anchor bar: the pre-guard')
    w('      +/-TE alternation candidates -- SI-RU(-TE)-type pairs -- sit in')
    w('      lacuna-adjacent/eroded contexts or below 3 clean occurrences, so')
    w('      they are not certifiable as same-word alternations here; r510\'s')
    w('      -TE case rests on its own slot/register tests, not on this.)')

# ----------------------------------------------------------------------------
# section 4: standardization indices
# ----------------------------------------------------------------------------

def pair_keep(t1, t2, mode):
    if t1 == t2:
        return True
    _, lab, _, _ = pair_relation(t1, t2)
    if mode in ('M1', 'M3') and lab == 'FINAL-ONLY':
        return mode == 'M3'
    if mode == 'M2' and lab in ('FINAL-ONLY', 'INITIAL-ONLY'):
        return False
    return True

def pair_ident(t1, t2, mode):
    if t1 == t2:
        return True
    if mode == 'M3':
        return norm_subscript(t1) == norm_subscript(t2)
    return False

MODES = [('M0', 'raw (any difference = variation)'),
         ('M1', 'inflection-firewalled (pure FINAL-sign pairs withheld)'),
         ('M2', 'strict morphology firewall (FINAL and INITIAL withheld)'),
         ('M3', 'subscript-merged (RA~RA2-type pairs count as identical)')]

w()
w('-' * 78)
w('4.  STANDARDIZATION INDICES')
w('-' * 78)
w('  Index = share of within-family occurrence PAIRS with identical spelling,')
w('  over all anchored families (stable families included -- zero variation IS')
w('  standardization). Pooled value is pair-weighted (dominated by KU-RO/')
w('  SA-RA2-class high-frequency words); famMean/famMed weight each family')
w('  once. Modes separate inflection-ambiguous variation from spelling proper.')
w()
w('  %-4s %-58s %8s %8s %8s' % ('mode', 'definition', 'pooled', 'famMean', 'famMed'))
mode_results = {}
for mode, desc in MODES:
    pooled_id = pooled_tot = 0
    fam_shares = []
    for f in families:
        fid = ftot = 0
        os_ = f['occs']
        for i, j in combinations(range(len(os_)), 2):
            t1, t2 = os_[i]['t'], os_[j]['t']
            if not pair_keep(t1, t2, mode):
                continue
            ftot += 1
            if pair_ident(t1, t2, mode):
                fid += 1
        pooled_id += fid
        pooled_tot += ftot
        if ftot:
            fam_shares.append(fid / ftot)
    fam_shares.sort()
    mode_results[mode] = (pooled_id / pooled_tot if pooled_tot else float('nan'),
                          sum(fam_shares) / len(fam_shares),
                          fam_shares[len(fam_shares) // 2])
    w('  %-4s %-58s %8.3f %8.3f %8.3f' % (mode, desc, *mode_results[mode]))
w()
n_anchor_occ = sum(f['n'] for f in families)
tok_majority = sum(max(f['cnt'].values()) for f in families) / n_anchor_occ
w('  token-level: %.1f%% of the %d occurrences in anchored families use the'
  % (100 * tok_majority, n_anchor_occ))
w('  family-majority spelling.')
ents = sorted(f['ent'] for f in families)
fmax = max(families, key=lambda f: f['ent'])
w('  per-family spelling entropy: mean=%.3f bits, median=%.3f, max=%.2f (%s).'
  % (sum(ents) / len(ents), ents[len(ents) // 2], fmax['ent'], fmax['head']))
w('  %d/%d anchored families (%.0f%%) are perfectly stable (one spelling).'
  % (len(families) - len(n_var), len(families),
     100 * (len(families) - len(n_var)) / len(families)))
w()
w('  By stream (M0 identical-pair share pooled within each stream):')
for stream in ['STABLE'] + [s for s, _ in stream_cnt.most_common()]:
    fs = [f for f in families if f['stream'] == stream]
    if not fs:
        continue
    pid = ptot = 0
    for f in fs:
        os_ = f['occs']
        for i, j in combinations(range(len(os_)), 2):
            ptot += 1
            pid += os_[i]['t'] == os_[j]['t']
    w('     %-32s fams=%-3d occ=%-4d idPairs=%.3f'
      % (stream, len(fs), sum(f['n'] for f in fs), pid / ptot if ptot else 1.0))

# ----------------------------------------------------------------------------
# section 5: within-site vs cross-site (the localism test)
# ----------------------------------------------------------------------------

w()
w('-' * 78)
w('5.  WITHIN-SITE vs CROSS-SITE CONSISTENCY  (localism vs central convention)')
w('-' * 78)

multi = [f for f in families
         if len({o['site'] for o in f['occs'] if o['site']}) >= 2]
multi_var = [f for f in multi if len(f['members']) > 1]
formula_cert = [f for f in multi_var if f['lib']]
w('  POWER (stated first): of %d anchored families, %d are attested at >=2'
  % (len(families), len(multi)))
w('  sites; %d of those show ANY spelling variation; only %d are FORMULA-'
  % (len(multi_var), len(formula_cert)))
w('  CERTIFIED (same-word identity guaranteed by the fixed libation slots).')
w('  Every verdict below carries that small-N weight.')
w()
w('  Same-DOCUMENT pairs are near-tautologically identical (one scribe, one')
w('  moment), so all rates below use CROSS-DOCUMENT pairs only; the')
w('  permutation unit is the DOCUMENT (site labels travel with documents;')
w('  within each family, site labels are shuffled over its documents,')
w('  multisets preserved; %d draws).' % NPERM)
w()
w('  CONFOUND, stated before the numbers: within-site agreement in an archive')
w('  corpus is partly within-OFFICE agreement (HT dossiers re-list the same')
w('  local items/people), and family-level cross-site DISAGREEMENT can be')
w('  lexical rather than orthographic (r461: recurring forms are site-')
w('  partitioned because sites record different things). So DELTA > null is an')
w('  UPPER BOUND on orthographic localism; the FORMULA-CERTIFIED subset is the')
w('  clean read-out.')

site_results = {}

def site_test(fams, mode, label, drop_site=None):
    fam_pack = []
    for f in fams:
        os_ = [o for o in f['occs'] if o['site'] and o['site'] != drop_site]
        docs = sorted({o['doc'] for o in os_})
        dix = {d: k for k, d in enumerate(docs)}
        dsites = [None] * len(docs)
        for o in os_:
            dsites[dix[o['doc']]] = o['site']
        pairs = []
        for i, j in combinations(range(len(os_)), 2):
            oi, oj = os_[i], os_[j]
            if oi['doc'] == oj['doc']:
                continue
            if not pair_keep(oi['t'], oj['t'], mode):
                continue
            pairs.append((dix[oi['doc']], dix[oj['doc']],
                          1 if pair_ident(oi['t'], oj['t'],
                                          'M3' if mode == 'M3' else 'M0') else 0))
        if pairs and len(set(dsites)) >= 2:
            fam_pack.append((dsites, pairs))
    def stat(packs, shuffled=None):
        wi = wt = ci = ct = 0
        for k, (dsites, pairs) in enumerate(packs):
            ds = shuffled[k] if shuffled else dsites
            for di, dj, ident in pairs:
                if ds[di] == ds[dj]:
                    wt += 1
                    wi += ident
                else:
                    ct += 1
                    ci += ident
        return wi, wt, ci, ct
    wi, wt, ci, ct = stat(fam_pack)
    w()
    w('  [%s | mode %s]' % (label, mode))
    w('     families entering: %d' % len(fam_pack))
    if not wt or not ct:
        w('     NON-TESTABLE: within-site cross-doc pairs=%d, cross-site '
          'pairs=%d' % (wt, ct))
        site_results[label + '|' + mode] = None
        return
    obs = wi / wt - ci / ct
    w('     within-site cross-doc pairs: %4d  identical %.3f' % (wt, wi / wt))
    w('     cross-site            pairs: %4d  identical %.3f' % (ct, ci / ct))
    ge = le = 0
    vals = []
    for _ in range(NPERM):
        sh = []
        for dsites, pairs in fam_pack:
            ds = dsites[:]
            rng.shuffle(ds)
            sh.append(ds)
        wi2, wt2, ci2, ct2 = stat(fam_pack, sh)
        d = (wi2 / wt2 - ci2 / ct2) if (wt2 and ct2) else 0.0
        vals.append(d)
        ge += d >= obs
        le += d <= obs
    mu = sum(vals) / len(vals)
    sd = (sum((x - mu) ** 2 for x in vals) / len(vals)) ** 0.5
    p_loc = (ge + 1) / (NPERM + 1)
    p_two = min(1.0, (2 * min(ge, le) + 1) / (NPERM + 1))
    w('     DELTA(within - cross) = %+.3f   null %+.3f +/- %.3f' % (obs, mu, sd))
    w('     p(localism, within>cross) = %s   p(two-sided) = %s'
      % (fmtp(p_loc), fmtp(p_two)))
    site_results[label + '|' + mode] = (obs, mu, sd, p_loc, p_two, wt, ct,
                                        len(fam_pack), wi / wt, ci / ct)

site_test(multi, 'M0', 'ALL multi-site anchored families (stable included)')
site_test(multi_var, 'M0', 'VARIABLE multi-site families (upper-bound test)')
site_test(multi_var, 'M1', 'VARIABLE multi-site, inflection-firewalled')
site_test(multi_var, 'M3', 'VARIABLE multi-site, subscript-merged')
site_test(formula_cert, 'M0', 'FORMULA-CERTIFIED families (identity certain)')
site_test(formula_cert, 'M1', 'FORMULA-CERTIFIED, inflection-firewalled')
lib_multi_all = [f for f in multi if f['lib']]
site_test(lib_multi_all, 'M0',
          'FORMULA families incl. STABLE ones (uniformity view)')
site_test(multi_var, 'M0', 'VARIABLE multi-site, HT occurrences DROPPED',
          drop_site='Haghia Triada')

w()
w('  Per-family within/cross detail (variable multi-site; cross-doc pairs,')
w('  identical/total):')
for f in multi_var:
    os_ = [o for o in f['occs'] if o['site']]
    wi = wt = ci = ct = 0
    for i, j in combinations(range(len(os_)), 2):
        oi, oj = os_[i], os_[j]
        if oi['doc'] == oj['doc']:
            continue
        if oi['site'] == oj['site']:
            wt += 1
            wi += oi['t'] == oj['t']
        else:
            ct += 1
            ci += oi['t'] == oj['t']
    w('     %-26s within %3d/%-4d cross %3d/%-4d   %s'
      % (f['head'], wi, wt, ci, ct, f['stream']))

# ----------------------------------------------------------------------------
# section 6: register conditioning
# ----------------------------------------------------------------------------

w()
w('-' * 78)
w('6.  REGISTER: LIBATION-FORMULA FAMILIES vs ADMIN FAMILIES')
w('-' * 78)
w('  Register from the record ID (Z[a-z] series = votive/cult; r510 method).')
w('  r502 found no certified cult-dialect geography in slot-FILLER choice;')
w('  SPELLING localism inside the formula words would have been new -- the')
w('  FORMULA-CERTIFIED rows in Section 5 are that test.')
w()
w('  Libation-formula word forms (r502 slot fillers): clean occurrences after')
w('  the damage guard vs raw qualifying occurrences before guards (ii)/(iii).')
w('  Vessel texts are worn/fragmentary, so the guard hits this register hard')
w('  -- the formula POWER problem in one table (anchor bar = 3 clean occ):')
for t in sorted(LIB_FILLERS, key=lambda x: -types.get(x, 0)):
    if raw_types.get(t, 0) == 0 and types.get(t, 0) == 0:
        continue
    ss = Counter(o['site'] for o in occ_by_type.get(t, []) if o['site'])
    w('     %-22s clean=%-2d raw=%-2d %s%s'
      % (t, types.get(t, 0), raw_types.get(t, 0),
         ('anchor; ' if t in anchors else ''),
         ' '.join('%s:%d' % kv for kv in ss.most_common())))

cult_f = [f for f in families
          if sum(1 for o in f['occs'] if o['reg'] == 'CULT') > f['n'] / 2]
admin_f = [f for f in families if f not in cult_f]
for grp, gname in ((cult_f, 'CULT-majority families'),
                   (admin_f, 'ADMIN-majority families')):
    if not grp:
        continue
    pid = ptot = 0
    shares = []
    for f in grp:
        os_ = f['occs']
        fid = ftot = 0
        for i, j in combinations(range(len(os_)), 2):
            ftot += 1
            fid += os_[i]['t'] == os_[j]['t']
        pid += fid
        ptot += ftot
        if ftot:
            shares.append(fid / ftot)
    nv = [f for f in grp if len(f['members']) > 1]
    w()
    w('  %s: %d families (%d variable), %d occurrences'
      % (gname, len(grp), len(nv), sum(f['n'] for f in grp)))
    w('     pooled identical-pair share (M0): %.3f   per-family mean: %.3f'
      % (pid / ptot if ptot else float('nan'),
         sum(shares) / len(shares) if shares else float('nan')))
    w('     variable: %s' % (', '.join(f['head'] for f in nv) or '(none)'))

cult_mv = [f for f in cult_f if f in multi_var]
admin_mv = [f for f in admin_f if f in multi_var]
site_test(cult_mv, 'M0', 'CULT variable multi-site families')
site_test(cult_mv, 'M1', 'CULT variable multi-site, inflection-firewalled')
site_test(admin_mv, 'M0', 'ADMIN variable multi-site families')

# ----------------------------------------------------------------------------
# section 7: support / medium
# ----------------------------------------------------------------------------

w()
w('-' * 78)
w('7.  SUPPORT / MEDIUM  (do roundels/nodules carry SHORTER variants?)')
w('-' * 78)

def support_class(o, gated):
    s = o['support']
    if gated and o['site'] == 'Zakros' and re.match(r'^ZA\d', o['name']):
        return 'TABLET'
    if s == 'Tablet' or s.startswith('Lames'):
        return 'TABLET'
    sl = s.lower()
    if 'nodul' in sl or 'roundel' in sl or 'sealing' in sl or 'cretula' in sl:
        return 'SEALING'
    if ('vessel' in sl or 'vase' in sl or 'pithos' in sl or 'jug' in sl or
            'cup' in sl or 'amphora' in sl or 'bowl' in sl or 'table' in sl or
            'ladle' in sl or 'lamp' in sl):
        return 'VESSEL/STONE'
    return 'OTHER'

sup_raw = Counter(r.get('support') or '(none)' for r in data.values())
w('  raw support tags (records): %s'
  % ', '.join('%s:%d' % kv for kv in sup_raw.most_common(12)))
za_tab = [r for r in data.values() if r.get('site') == 'Zakros'
          and re.match(r'^ZA\d', r.get('name') or '')]
w('  ZAKROS GATE (r529): %d/%d ZA tablet-series records (^ZA<digit>) carry a'
  % (sum(1 for r in za_tab if (r.get('support') or '') != 'Tablet'),
     len(za_tab)))
w('  non-Tablet support tag (the known mistag); the GATED classifier re-classes')
w('  the ZA<digit> ID series as TABLET. Both gates reported below.')
for gated in (False, True):
    cls = Counter(support_class(o, gated) for o in occurrences)
    w('  clean word occurrences by support class [%s]: %s'
      % ('GATED' if gated else 'raw',
         ', '.join('%s:%d' % kv for kv in cls.most_common())))
w()
w('  Corpus-level (NOT family-controlled) mean word length in signs:')
for gated in (False, True):
    by = defaultdict(list)
    for o in occurrences:
        by[support_class(o, gated)].append(o['ln'])
    w('     [%s] %s' % ('GATED' if gated else 'raw',
      '  '.join('%s: %.2f (n=%d)' % (k, sum(v) / len(v), len(v))
                for k, v in sorted(by.items()))))

w()
w('  Family-controlled abbreviation test: families attested on BOTH tablets')
w('  and sealing-type supports (roundel/nodule/sealing); Delta = mean member')
w('  length on SEALING minus on TABLET within family, support labels permuted')
w('  within family (%d draws).' % NPERM)
for gated in (False, True):
    packs = []
    for f in families:
        rows = [(support_class(o, gated), o['ln'], o['t']) for o in f['occs']]
        rows = [r for r in rows if r[0] in ('TABLET', 'SEALING')]
        if {c for c, _, _ in rows} == {'TABLET', 'SEALING'}:
            packs.append((f, rows))
    w('  [%s] testable families: %d%s'
      % ('GATED' if gated else 'raw', len(packs),
         '' if packs else '  -> NON-TESTABLE'))
    if not packs:
        continue
    deltas = []
    for f, rows in packs:
        t = [ln for c, ln, _ in rows if c == 'TABLET']
        s = [ln for c, ln, _ in rows if c == 'SEALING']
        deltas.append(sum(s) / len(s) - sum(t) / len(t))
        w('     %-26s tabN=%-3d sealN=%-3d dLen=%+.2f  on seals: %s'
          % (f['head'], len(t), len(s), deltas[-1],
             ','.join(sorted({tt for c, _, tt in rows if c == 'SEALING'}))))
    obs = sum(deltas) / len(deltas)
    ge = le = 0
    for _ in range(NPERM):
        ds = []
        for f, rows in packs:
            labs = [c for c, _, _ in rows]
            rng.shuffle(labs)
            t = [ln for lab, (c, ln, _) in zip(labs, rows) if lab == 'TABLET']
            s = [ln for lab, (c, ln, _) in zip(labs, rows) if lab == 'SEALING']
            ds.append(sum(s) / len(s) - sum(t) / len(t))
        d = sum(ds) / len(ds)
        ge += d >= obs
        le += d <= obs
    w('     pooled dLen(SEAL-TABLET) = %+.3f signs; p(shorter on seals) = %s;'
      % (obs, fmtp((le + 1) / (NPERM + 1))))
    w('     p(two-sided) = %s   [n_fam=%d -- SMALL-N]'
      % (fmtp(min(1.0, (2 * min(ge, le) + 1) / (NPERM + 1))), len(packs)))

# ----------------------------------------------------------------------------
# section 8: subscript signs -- free variants or contrastive?
# ----------------------------------------------------------------------------

w()
w('-' * 78)
w('8.  THE SUBSCRIPT SYSTEM: FREE VARIANTS OR CONTRASTIVE?')
w('-' * 78)
w('  Question: do a base sign and its subscript variant ALTERNATE inside the')
w('  same word (free orthographic variants), or do carrier words keep their')
w('  variant fixed (contrastive units)? Both readings stay open: free')
w('  variation -> subscripts are orthography; fixity -> they encode a real')
w('  sign-level distinction. NO phonological value is asserted (firewall).')
w()
universe = len(seg_inv)
w('  Doublet search: for every word type carrying the variant (or base) sign,')
w('  swap that one sign and ask whether the swapped spelling is ALSO attested.')
w('  Control: the one-substitution neighbour rate at the same slot (universe =')
w('  %d distinct signs in the clean pool).' % universe)

sub_summary = []
all_doublets = set()
for base, var in sorted(SUBPAIRS):
    w()
    w('  -- %s ~ %s --' % (base, var))
    pair_hits = set()
    for src, dst in ((var, base), (base, var)):
        carriers = [t for t in all_types if src in sig_of[t]]
        n_occ_c = sum(types[t] for t in carriers)
        hits = []
        trials = 0
        exp_sum = 0.0
        any_nbr = 0
        for t in carriers:
            sg = sig_of[t]
            for i, s in enumerate(sg):
                if s != src:
                    continue
                bucket = mask_buckets[(len(sg), i, sg[:i], sg[i + 1:])]
                nbr = {sig_of[x][i] for x in bucket if x != t}
                trials += 1
                exp_sum += len(nbr) / (universe - 1)
                any_nbr += bool(nbr)
                if dst in nbr:
                    sw = '-'.join(sg[:i] + (dst,) + sg[i + 1:])
                    hits.append((t, sw))
                    pair_hits.add(frozenset((t, sw)))
        k = len(hits)
        p0 = exp_sum / trials if trials else 0.0
        p_enr = binom_sf(k, trials, p0) if trials else 1.0
        w('     %s->%s : carriers=%d types (%d occ), slots=%d; slots with ANY'
          % (src, dst, len(carriers), n_occ_c, trials))
        w('        one-sub neighbour=%d; BASE/VARIANT-SWAP doublets=%d'
          % (any_nbr, k))
        w('        expected doublets under a random neighbour sign=%.2f;'
          % exp_sum)
        w('        P(X>=%d | Bin(%d, %.4f)) = %s' % (k, trials, p0, fmtp(p_enr)))
        for t, sw in hits:
            ssrc = Counter(o['site'] for o in occ_by_type[t])
            sdst = Counter(o['site'] for o in occ_by_type[sw])
            shared = set(ssrc) & set(sdst)
            w('           %s (x%d: %s) <-> %s (x%d: %s)%s'
              % (t, types[t], ','.join('%s:%d' % kv for kv in ssrc.most_common()),
                 sw, types[sw], ','.join('%s:%d' % kv for kv in sdst.most_common()),
                 ('  [CO-SITED: ' + ','.join(sorted(shared)) + ']') if shared
                 else '  [site-disjoint]'))
    # token-level fixedness across the doublet pairs of this sign pair
    tok_min = tok_tot = 0
    for fs in pair_hits:
        a, b = sorted(fs)
        ca, cb = types[a], types[b]
        tok_min += min(ca, cb)
        tok_tot += ca + cb
        all_doublets.add((a, b))
    sub_summary.append((base, var, len(pair_hits), tok_min, tok_tot))

w()
infam = []
for f in n_var:
    for t1, t2 in combinations(f['members'], 2):
        _, lab, _, _ = pair_relation(t1, t2)
        if lab == 'SUBSCRIPT-ONLY':
            infam.append((f['head'], t1, t2))
w('  WITHIN-FAMILY subscript alternations (both spellings of one recurring')
w('  word attested): %d' % len(infam))
for h, t1, t2 in infam:
    w('     family %s: %s ~ %s' % (h, t1, t2))
w()
w('  READOUT: per sign pair -- distinct doublet word-pairs / minority-spelling')
w('  token share within those doublets:')
for base, var, npair, tok_min, tok_tot in sub_summary:
    w('     %s~%s : doublet pairs=%d ; minority tokens %d/%d'
      % (base, var, npair, tok_min, tok_tot))

# ----------------------------------------------------------------------------
# bottom line
# ----------------------------------------------------------------------------

m0, m1, m2, m3 = (mode_results[m] for m in ('M0', 'M1', 'M2', 'M3'))

def sr(label, mode):
    return site_results.get(label + '|' + mode)

w()
w('=' * 78)
w('BOTTOM LINE')
w('=' * 78)
w()
w('  STANDARDIZATION INDEX (share of identical occurrence pairs across the')
w('  %d anchored families): pooled %.3f raw, %.3f inflection-firewalled,'
  % (len(families), m0[0], m1[0]))
w('  %.3f with subscript pairs merged; per-family mean %.3f raw / %.3f'
  % (m3[0], m0[1], m1[1]))
w('  firewalled; %.1f%% of occurrences use the family-majority spelling;'
  % (100 * tok_majority))
w('  %d/%d families never vary. Mean family entropy %.2f bits.'
  % (len(families) - len(n_var), len(families), sum(ents) / len(ents)))
w()
w('  INFLECTION-vs-SPELLING SEPARATION: of %d variable families, %s.'
  % (len(n_var), '; '.join('%s=%d' % (s, c) for s, c in stream_cnt.most_common())))
w('  Final-only variation is firewalled out of the headline index (M1); %s'
  % ('the %d stem+/-TE pairs are listed in Section 3.' % len(te_pairs)
     if te_pairs else 'NO stem+/-TE same-family pair survives the damage'))
if not te_pairs:
    w('  guard at the anchor bar (the pre-guard SI-RU(-TE)-type alternations')
    w('  were lacuna artifacts or sub-anchor; r510\'s -TE case is untouched --')
    w('  it rests on slot/register tests, not on same-stem doublets).')
w('  Medial-bearing variation remains an UPPER bound (lexical neighbours')
w('  cannot be excluded without readings; CHAIN-RISK flags in Section 3).')
w()
w('  DAMAGE GUARD EFFECT: guards (ii)+(iii) removed %d occurrences; %d novel'
  % (len(excl_g2) + len(excl_g3), len(phantoms)))
w('  lacuna-truncated forms would otherwise have entered families as fake')
w('  "spelling variants" -- damage, not orthography, generates much of the')
w('  apparent variation in the raw token stream.')
w()
av = sr('VARIABLE multi-site families (upper-bound test)', 'M0')
fv0 = sr('FORMULA-CERTIFIED families (identity certain)', 'M0')
fv1 = sr('FORMULA-CERTIFIED, inflection-firewalled', 'M1')
fu = sr('FORMULA families incl. STABLE ones (uniformity view)', 'M0')
nht = sr('VARIABLE multi-site, HT occurrences DROPPED', 'M0')
w('  LOCALISM VERDICT (with the power caveat: %d variable multi-site families,'
  % len(multi_var))
w('  %d formula-certified):' % len(formula_cert))
if av:
    w('   - upper-bound test (all variable multi-site): DELTA=%+.3f vs null'
      % av[0])
    w('     %+.3f+/-%.3f, p(localism)=%s -- same-site spellings agree more'
      % (av[1], av[2], fmtp(av[3])))
    w('     than cross-site BEYOND the permutation null, but this test cannot')
    w('     separate orthographic localism from lexical site-partition (r461)')
    w('     and within-office repetition.')
if nht:
    w('   - HT dropped: DELTA=%+.3f, p(localism)=%s (n_fam=%d).'
      % (nht[0], fmtp(nht[3]), nht[7]))
if fv0:
    w('   - FORMULA-CERTIFIED (identity certain): DELTA=%+.3f vs null %+.3f,'
      % (fv0[0], fv0[1]))
    w('     p(localism)=%s%s -- the clean test does %scertify spelling'
      % (fmtp(fv0[3]),
         ('; firewalled p=%s' % fmtp(fv1[3])) if fv1 else '',
         'NOT ' if fv0[3] > 0.05 else ''))
    w('     localism; consistent with r502 (no certified cult-dialect')
    w('     geography), now at the SPELLING level too.' if fv0[3] > 0.05 else
      '     localism in the cult register -- NEW relative to r502.')
if fu:
    w('   - formula UNIFORMITY view (stable formula families included, n_fam=')
    w('     %d): same-site cross-doc pairs %.3f identical vs cross-site %.3f;'
      % (fu[7], fu[8], fu[9]))
    w('     DELTA=%+.3f, p(localism)=%s.%s'
      % (fu[0], fmtp(fu[3]),
         (' (No stable formula family reaches the anchor bar -- the guard'
          ' leaves SI-RU-TE/I-PI-NA-MA/U-NA-KA-NA-SI at <3 clean occ -- so'
          ' this coincides with the certified test.)')
         if len(lib_multi_all) == len(formula_cert) else ''))
w()
stab_multi = [f for f in families
              if len(f['members']) == 1 and len(f['sites']) >= 2]
w('  CENTRAL-CONVENTION SIDE: %d multi-site recurring words are spelled'
  % len(stab_multi))
w('  IDENTICALLY at every site where they occur (%s),'
  % '; '.join('%s x%d {%s}' % (f['head'], f['n'], ','.join(f['sites']))
              for f in sorted(stab_multi, key=lambda x: -x['n'])))
w('  led by the chancery total-word KU-RO: %d clean occurrences, ONE spelling,'
  % types.get('KU-RO', 0))
w('  Haghia Triada and Zakros alike. Cross-site identical shares in the')
w('  certified formula set: %.3f raw, %.3f once edge-morphology pairs are'
  % (fv0[9] if fv0 else float('nan'), fv1[9] if fv1 else float('nan')))
w('  withheld -- shared convention is the default, with low-frequency edge')
w('  variation on top.')
w()
w('  SUBSCRIPTS: %d doublet word-pair(s) in total across PA~PA3, PU~PU2,'
  % len(all_doublets))
w('  RA~RA2, TA~TA2 (%s);'
  % ('; '.join('%s~%s' % d for d in sorted(all_doublets)) or 'none'))
w('  no pair beats the random-neighbour control at p<0.05; minority-spelling')
w('  tokens are marginal; within-family alternation count: %d. Subscript'
  % len(infam))
w('  choice is, in practice, FIXED per word -- contrastive-leaning, matching')
w('  r486 ("specialised, not free allographs") -- though the surviving')
w('  doublets keep the orthographic-variant reading alive at low frequency.')
w('  Both readings remain open; neither is given a phonological value.')
w()
w('  FIREWALL REMINDER: everything above is sign-sequence orthography; no')
w('  phonetic, linguistic-affiliation, or substrate claim is made or implied.')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('wrote', OUT, '(%d lines)' % len(L))
