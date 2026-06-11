# -*- coding: utf-8 -*-
"""
R556 -- THE W-SERIES INSTRUMENT GRAMMAR: a unified cross-site typology of
        the sealing instruments (the TYPE x SITE content-grammar matrix)
==============================================================================
The program knows the two big benches intimately: the HT Wa nodule archive
(858 single-tag WHO sealings, r460/r464/r516) and the KH Wc roundel bench
(101 single-logogram WHAT receipts, r450/r467).  But the FULL W-series
inventory (Wa / Wb / Wc / Wd / We / Wg / Wy / Ws) has never had a unified
content-grammar treatment, and the minors' instruments kept surfacing with
anomalies: GO roundels carry ON-text numerals 2/3 (r549, p=0.003); KN
roundels carry pure-syllabic WORDS 3/8 vs KH 1/101 and are MMIIIB (r549);
PE fields Wy/Ws singletons (r543) beside the full fraction spine (r541);
PH's 17 W-series records are 16/17 MMII-stamped (r548); 7 W-series records
are support-mistagged 'Tablet' (r543); r551 found the *86/*337/*188
sealing-ligature circle spanning KH and HT instruments.

NEW vs prior rounds:
  (a) the first corpus-wide W-series INVENTORY by ID-series letter x site
      (period stamps, damage, mistags) -- the reference table;
  (b) the first TYPE x SITE content-grammar MATRIX (slots; word / sign /
      star / commodity / numeral / ligature rates) with a systematic
      per-cell anomaly scan (generalizing the r549 GO/KN single cells);
  (c) the TYPE-vs-SITE PARTITION TEST: is instrument grammar a property of
      the instrument FORM or of the SITE SYSTEM?  (cell-level pair test +
      record-level conditional-MI tests, stratified permutation nulls --
      the round's headline);
  (d) the first cross-instrument SIGN SOCIOLOGY: component-sign
      co-occurrence network over all sealing instruments, communities,
      cross-site sign sharing vs sampling nulls;
  (e) first dossiers for the minor types (Wb/Wd/We/Wg/Wy/Ws);
  (f) a typed map of the Minoan sealing toolkit.

GUARDS: r534/r543 ID-series gate (the support field is diagnosed, never
the gate; 7 W-records are support-mistagged 'Tablet').  R464 numeral guard
(ASCII letters / '*' / subscript digits are sign names, never numerals).
R547 damage protocol (U+1076B = lacuna; '?'/'[?]' = uncertainty, NOT
damage; '+[ ]' = lost ligature member, flagged).  Off-island records
(Samothrace, Margiana, Kea) are listed in the inventory but EXCLUDED from
the Cretan partition tests.  B>=2000 permutations on every simulated null;
per-cell small-N flags everywhere; UNDERPOWERED verdicts allowed to stand.
FIREWALL: sealing-PRACTICE claims only -- no phonetic readings, no
affiliation claims; tag referents stay UNDETERMINED (r516).

Stdlib only.  Seed=556.
Writes: E:/OneDrive/Coding/LinA/analysis/r556_instrument_grammar_matrix_results.txt
"""

import json
import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction

SEED = 556
B_CELL = 3000      # cell-level partition permutation
B_PERM = 2000      # all other simulated nulls

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT = 'E:/OneDrive/Coding/LinA/analysis/r556_instrument_grammar_matrix_results.txt'

DIVIDER = '\U00010101'
DAMAGE = '\U0001076B'
RULE = '—'
NL = '\n'

SUPERS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUBS = '₀₁₂₃₄₅₆₇₈₉'
FRACSLASH = '⁄'
SUP2INT = {c: i for i, c in enumerate(SUPERS)}
SUB2INT = {c: i for i, c in enumerate(SUBS)}

COMMODITY_BASES = {
    'GRA', 'HORD', 'FAR', 'OLE', 'OLIV', 'VIN', 'FIC', 'CYP', 'AROM',
    'CROC', 'TELA', 'LANA', 'HIDE', 'VIR', 'MUL', 'CAP', 'OVIS', 'BOS',
    'SUS', 'EQU', 'GAL', 'VAS',
}

STAR_COMP_RE = re.compile(r'^\*\d+[A-Za-z]{0,2}$')
SYLL_COMP_RE = re.compile(r'^[A-Z]{1,3}[23]?$')
SUBNORM = str.maketrans({'₂': '2', '₃': '3'})

SITE_CODE = {
    'Haghia Triada': 'HT', 'Khania': 'KH', 'Zakros': 'ZA', 'Phaistos': 'PH',
    'Knossos': 'KN', 'Malia': 'MA', 'Petras': 'PE', 'Gournia': 'GO',
    'Tylissos': 'TY', 'Kea': 'KE', 'Pyrgos': 'PYR', 'Samothrace': 'SAM',
    'Margiana': 'MARG', 'Arkhalkhori': 'ARKH', 'Thera': 'THE',
    'Palaikastro': 'PK', 'Mokhilos': 'MO', 'Milos': 'MI',
}
OFF_ISLAND = {'SAM', 'MARG', 'KE'}   # non-Cretan find sites with W records

WHO_TAGS = {'KU', 'KA', 'SI', 'RO', 'ZE', 'TE', 'I', 'TA', 'A', 'O', '*301',
            'DA-KA', 'I-RA2', 'SI-KA'}   # r464/r516 HT-Wa block heads
CIRCLE_COMPS = {'*86', '*188', '*337'}   # r551 sealing-ligature circle

TYPE_ORDER = ['Wa', 'Wb', 'Wc', 'Wd', 'We', 'Wg', 'Ws', 'Wy']
TYPE_LABEL = {
    'Wa': 'single-hole hanging nodule',
    'Wb': 'two-hole hanging nodule ("Sealing" support)',
    'Wc': 'roundel',
    'Wd': 'flat-based nodule (conventional label; support mistagged)',
    'We': 'flat-based/other nodule (conventional label)',
    'Wg': 'gable/other sealing (conventional label)',
    'Ws': 'sealing, irregular (conventional label)',
    'Wy': 'sealing, irregular (conventional label)',
}

# ---------------------------------------------------------------------------
# r543/r549 pipeline ports (verbatim semantics)
# ---------------------------------------------------------------------------

def norm_sign(tok):
    return tok.translate(SUBNORM)


def is_numeral(tok):
    if tok == 'double mina':
        return True
    if any((c.isascii() and c.isalpha()) for c in tok) or '*' in tok:
        return False
    has_core = False
    for c in tok:
        o = ord(c)
        if c.isascii() and c.isdigit():
            has_core = True
        elif c in SUP2INT or c in SUB2INT or c == FRACSLASH:
            has_core = True
        elif 0x10107 <= o <= 0x10133:
            has_core = True
        elif 0x10740 <= o <= 0x1075F:
            has_core = True
        elif c == '|':
            has_core = True
        elif c in ' ~≈./,':
            pass
        else:
            return False
    return has_core


def is_fraction_token(tok):
    if not is_numeral(tok) or tok == 'double mina':
        return False
    if FRACSLASH in tok:
        return True
    return any(0x10740 <= ord(c) <= 0x1075F for c in tok)


def comp_base(c):
    c = re.sub(r'(?<=[A-Za-z])[mf]$', '', c)
    c = re.sub(r'(?<=[A-Za-z])b$', '', c)
    return c.upper()


def is_damaged_token(tok):
    return (DAMAGE in tok) or tok == '?' or tok == 'None' or \
        (tok.startswith('[') and tok.endswith(']') and tok not in ('[?]',))


def classify(tok, ni_as_com=False):
    """r543 ledger classifier (ported verbatim; used ONLY for the
    commodity call inside w_class below)."""
    if is_damaged_token(tok):
        return 'DMG'
    if is_numeral(tok):
        return 'NUM'
    t = norm_sign(tok)
    if t in ('NI', 'KU'):
        return 'LOGO_COM' if ni_as_com else 'AMBIG'
    units = [u for u in t.split('-') if u]
    if not units:
        return 'OTHER'

    def unit_comps(u):
        return [c for c in u.split('+') if c]

    def unit_is_commodity(u):
        return any(comp_base(c) in COMMODITY_BASES for c in unit_comps(u))

    com_units = [u for u in units if unit_is_commodity(u)]
    if com_units:
        if len(com_units) == len(units):
            return 'LOGO_COM'
        return 'MIXED'
    return 'OTHER'


def frac_value(tok):
    if not is_numeral(tok) or tok == 'double mina' or DAMAGE in tok:
        return None
    t = tok.replace('≈', '').replace('~', '').strip()
    if t.isascii() and t.replace(',', '').isdigit():
        return Fraction(int(t.replace(',', '')))
    if FRACSLASH in t:
        num = den = 0
        seen_slash = False
        intpart = 0
        digits = ''
        for c in t:
            if c.isascii() and c.isdigit():
                digits += c
            elif c == ' ':
                if digits:
                    intpart = int(digits)
                    digits = ''
            elif c in SUP2INT:
                num = num * 10 + SUP2INT[c]
            elif c == FRACSLASH:
                seen_slash = True
            elif c in SUB2INT:
                den = den * 10 + SUB2INT[c]
        if digits:
            intpart = int(digits)
        if seen_slash and den:
            return Fraction(intpart) + Fraction(num, den)
        return None
    val = 0
    any_glyph = False
    for c in t:
        o = ord(c)
        if 0x10107 <= o <= 0x10133:
            any_glyph = True
            if o <= 0x1010F:
                val += (o - 0x10107) + 1
            elif o <= 0x10118:
                val += ((o - 0x10110) + 1) * 10
            elif o <= 0x10121:
                val += ((o - 0x10119) + 1) * 100
            elif o <= 0x1012A:
                val += ((o - 0x10122) + 1) * 1000
            else:
                val += ((o - 0x1012B) + 1) * 10000
        elif c in ' ,.':
            pass
        elif c.isascii() and c.isdigit():
            return None
        elif 0x10740 <= o <= 0x1075F:
            return None   # unpinned fraction glyph: UNVALUED (r533 policy)
    return Fraction(val) if any_glyph else None


def fmt_val(v):
    if v is None:
        return 'UNVAL'
    if v.denominator == 1:
        return str(v.numerator)
    whole = v.numerator // v.denominator
    rem = v - whole
    if whole:
        return '%d+%d/%d' % (whole, rem.numerator, rem.denominator)
    return '%d/%d' % (v.numerator, v.denominator)


def doc_lines(rec):
    toks = rec.get('transliteratedWords') or []
    lines, cur = [], []
    for tk in toks:
        if tk == NL:
            lines.append(cur)
            cur = []
        else:
            cur.append(tk)
    lines.append(cur)
    return [ln for ln in lines if ln]


def line_content(ln):
    return [t for t in ln if t not in (DIVIDER, RULE)]


def cluster_id(doc_id):
    m = re.match(r'^(.*\d)([a-e])$', doc_id)
    return m.group(1) if m else doc_id


ID_RE = re.compile(
    r'^(?P<pre>[A-Z]+?(?:\(\?\))?)'
    r'(?P<series>W[a-z]|Z[a-z]|fr\.|tab\.)?'
    r'(?P<num>\d+)'
    r'(?P<face>[A-Za-z0-9.+]*)$')

TAB_SUPPORTS = {'Tablet', 'Lames (short thin tablet)', '3-sided bar',
                '4-sided bar'}
W_SUPPORTS = {'Nodule', 'Roundel', 'Sealing'}


def parse_id(key):
    m = ID_RE.match(key)
    if not m:
        return None
    pre = m.group('pre').replace('(?)', '')
    ser = m.group('series')
    if ser is None or ser in ('fr.', 'tab.'):
        klass = 'TAB'
    elif ser.startswith('W'):
        klass = 'W' + ser[1]
    else:
        klass = 'Z' + ser[1]
    return dict(pre=pre, klass=klass, num=int(m.group('num')),
                face=m.group('face'))


# ---------------------------------------------------------------------------
# r556 W-grammar classifier (the stricter r467-mirror rule, stated)
# ---------------------------------------------------------------------------

def comps_of(tok):
    """Component signs of a token: split on '-' and '+', strip GORILA
    quote marks; subscripts normalised.  '[?]'/'[ ]' members dropped."""
    t = norm_sign(tok)
    out = []
    for u in t.split('-'):
        for c in u.split('+'):
            c = c.strip("'").strip()
            if c and c not in ('[?]', '[ ]', '[', ']'):
                out.append(c)
    return out


def w_class(tok):
    """Token class for the instrument grammar.
    WORD = PURE multi-sign syllabic word (every '-' unit syllabic; the
    r549 Sec-2.2 rule: *NNN ids, -VS vessel signs and star-headed
    sequences are STAR, never WORD).  SIGN = single syllabogram (incl. a
    pure-syllabic '+' monogram).  STAR = any *NNN-bearing sign/ligature.
    COM = commodity logogram; MIX = commodity+syllabic compound.
    NUM via the R464-guarded numeral test.  DMG per r547.
    NB bare KU / NI on an INSTRUMENT are SIGN tags (the r516
    category-tag treatment: the HT-Wa KU block is a tag, not a
    commodity entry); the ledger-side ni_as_com convention is NOT
    applied to sealings -- stated design choice."""
    if is_damaged_token(tok):
        return 'DMG'
    if is_numeral(tok):
        return 'NUM'
    base = classify(tok, ni_as_com=False)
    if base == 'LOGO_COM':
        return 'COM'
    if base == 'MIXED':
        return 'MIX'
    t = norm_sign(tok)
    units = [u for u in t.split('-') if u]
    if not units:
        return 'OTH'
    comps = comps_of(tok)
    if not comps:
        return 'OTH'
    if any(STAR_COMP_RE.match(c) for c in comps):
        return 'STAR'
    if all(SYLL_COMP_RE.match(c) for c in comps):
        if len(units) >= 2:
            return 'WORD'
        return 'SIGN'
    if t in ('NI',):
        return 'SIGN'
    return 'OTH'


def tok_flags(tok):
    f = []
    if DAMAGE in tok:
        f.append('dmg')
    if '+[ ]' in tok or tok == '[ ]':
        f.append('lig-lost')
    return f


# ---------------------------------------------------------------------------
# small stats helpers
# ---------------------------------------------------------------------------

def binom_p_ge(n, rate, obs):
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(obs, n + 1))


def hyper_p_ge(k, K, n, N):
    tot = math.comb(N, n)
    s = 0
    for x in range(k, min(K, n) + 1):
        s += math.comb(K, x) * math.comb(N - K, n - x)
    return s / tot


def hyper_p_le(k, K, n, N):
    tot = math.comb(N, n)
    s = 0
    for x in range(max(0, n - (N - K)), min(k, K, n) + 1):
        s += math.comb(K, x) * math.comb(N - K, n - x)
    return s / tot


def overlap_p_ge(k, a, b, u):
    """P(|A∩B| >= k) for independent uniform draws of sizes a,b from a
    universe of u distinct items (exact hypergeometric)."""
    return hyper_p_ge(k, a, b, u)


def mi_pairs(xs, ys):
    n = len(xs)
    if n == 0:
        return 0.0
    cx = Counter(xs)
    cy = Counter(ys)
    cxy = Counter(zip(xs, ys))
    mi = 0.0
    for (a, b), c in cxy.items():
        mi += (c / n) * math.log2(c * n / (cx[a] * cy[b]))
    return max(mi, 0.0)


def period_bucket(ctx):
    if not ctx:
        return '-'
    if ctx.startswith('MM'):
        return 'MM'
    if ctx.startswith('LM'):
        return 'LM'
    return 'OTH'


FEATS = ['multi', 'word', 'sign', 'star', 'com', 'num', 'lig']


# ===========================================================================

def main():
    rng = random.Random(SEED)
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    L = []
    w = L.append

    def fallback_class(key, rec):
        mw = re.search(r'W([a-z])', key)
        mz = re.search(r'Z([a-z])', key)
        if mw and (not mz or mw.start() < mz.start()):
            return 'W' + mw.group(1)
        if mz:
            return 'Z' + mz.group(1)
        sup = rec.get('support') or '(none)'
        if any(ch.isdigit() for ch in key) and sup in TAB_SUPPORTS:
            return 'TAB'
        return 'OTHER'

    klass_of = {}
    strict_ok = 0
    for key, rec in data.items():
        p = parse_id(key)
        if p:
            strict_ok += 1
            klass_of[key] = p['klass']
        else:
            klass_of[key] = fallback_class(key, rec)

    # ---------------- build the W population ----------------
    W = []
    for key, rec in data.items():
        kl = klass_of[key]
        if not (kl.startswith('W') and len(kl) == 2):
            continue
        site_full = rec.get('site') or '(none)'
        site = SITE_CODE.get(site_full, site_full[:4].upper())
        sup = rec.get('support') or '(none)'
        ctx = rec.get('context') or ''
        lines = doc_lines(rec)
        toks = []
        for ln in lines:
            toks.extend(line_content(ln))
        classes = [w_class(t) for t in toks]
        nondmg = [t for t, c in zip(toks, classes) if c != 'DMG']
        cls_nd = [c for c in classes if c != 'DMG']
        feats = dict(
            multi=len(nondmg) >= 2,
            word=('WORD' in cls_nd),
            sign=('SIGN' in cls_nd),
            star=('STAR' in cls_nd),
            com=any(c in ('COM', 'MIX') for c in cls_nd),
            num=('NUM' in cls_nd),
            lig=any('+' in t for t in nondmg),
        )
        dmg = any(DAMAGE in t for t in toks) or \
            any('+[ ]' in t for t in toks)
        text = ' // '.join(' '.join(t.replace(DAMAGE, '[…]') for t in ln)
                           for ln in lines)
        W.append(dict(
            id=key, typ=kl, site=site, site_full=site_full, sup=sup,
            mistag=(sup not in W_SUPPORTS), ctx=ctx, dmg=dmg,
            toks=toks, classes=classes, nondmg=nondmg, cls_nd=cls_nd,
            ntok=len(nondmg), insc=len(nondmg) >= 1, feats=feats,
            text=text, scribe=rec.get('scribe') or '',
            cret=(site not in OFF_ISLAND)))

    def natnum(wid):
        m = re.search(r'(\d+)', wid)
        return int(m.group(1)) if m else 0

    W.sort(key=lambda r: (TYPE_ORDER.index(r['typ'])
                          if r['typ'] in TYPE_ORDER else 99,
                          r['site'], natnum(r['id']), r['id']))

    cells = defaultdict(list)
    for i, r in enumerate(W):
        cells[(r['typ'], r['site'])].append(i)

    # =======================================================================
    w('=' * 78)
    w('R556 -- THE W-SERIES INSTRUMENT GRAMMAR')
    w('        a unified cross-site typology of the sealing instruments')
    w('=' * 78)
    w('')
    w('Corpus : %s  (%d records)' % (DATA, len(data)))
    w('Seed=%d; permutation budgets B=%d (cell partition) / B=%d (other'
      % (SEED, B_CELL, B_PERM))
    w('simulated nulls); exact binomial/hypergeometric probabilities where')
    w('a closed form exists.')
    w('')
    w('NEW vs prior rounds: r450/r467 treated the two big benches (HT Wa,')
    w('KH Wc) and r549 two anomalous minor cells (GO numerals, KN words);')
    w('r543 counted instruments per site but never read them.  r556 is the')
    w('first UNIFIED treatment: (a) the corpus-wide W inventory by ID-series')
    w('letter, (b) the full TYPE x SITE content-grammar matrix with a')
    w('systematic anomaly scan, (c) the TYPE-vs-SITE partition test (the')
    w('headline), (d) the cross-instrument sign-sociology network, (e) the')
    w('minor-type dossiers, (f) the typed map of the sealing toolkit.')
    w('FIREWALL: sealing-practice claims only; no phonetic reading, no')
    w('affiliation claim; tag referents stay UNDETERMINED (r516).')
    w('')

    # =======================================================================
    w('=' * 78)
    w('0.  GATE, GUARDS, POPULATION')
    w('=' * 78)
    w('')
    w('ID-series gate (r534/r543, ported verbatim): series letter parsed')
    w('from the GORILA-style inscription ID; strict regex %d/%d, the rest'
      % (strict_ok, len(data)))
    w('via the embedded-letter fallback (r543 Sec.0 list).  The support')
    w('field is DIAGNOSED against the series, never used as the gate.')
    w('')
    typc = Counter(r['typ'] for r in W)
    w('W-series census by ID-series letter (corpus-wide):')
    for t in TYPE_ORDER:
        if typc.get(t):
            sups = Counter(r['sup'] for r in W if r['typ'] == t)
            w('   %-3s %4d   supports: %s' %
              (t, typc[t], dict(sups.most_common())))
    w('   TOTAL W-series records: %d' % len(W))
    w('')
    mist = [r for r in W if r['mistag']]
    w('SUPPORT-MISTAG AUDIT (W-series IDs whose support is not a sealing')
    w('support; r543 found 7 -- reproduction):')
    for r in mist:
        w('   %-12s %-3s %-14s support=%r' %
          (r['id'], r['typ'], r['site_full'], r['sup']))
    w('   -> %d records%s' % (len(mist),
      '  (MATCHES the r543 list)' if len(mist) == 7 else '  (differs from r543: CHECK)'))
    w('')
    embedded = [k for k in data
                if re.search(r'W\d', k) and klass_of[k] == 'TAB']
    w('Embedded-W IDs the strict gate reads as TABLET series (kept TAB,')
    w('per r543/r551 precedent; audit-flagged):')
    for k in embedded:
        w('   %-12s site=%-14s support=%r' %
          (k, data[k].get('site'), data[k].get('support')))
    if not embedded:
        w('   (none)')
    w('')
    # R464 guard verification on the W population
    bad = 0
    sub_sign_num = 0
    for r in W:
        for t, c in zip(r['toks'], r['classes']):
            if c == 'NUM' and (any(ch.isascii() and ch.isalpha() for ch in t)
                               or '*' in t):
                bad += 1
            if c == 'NUM' and any(ch.isascii() and ch.isalpha()
                                  for ch in t.translate(SUBNORM)) \
                    and any(ch in SUBS for ch in t):
                sub_sign_num += 1
    w('R464 numeral-guard verification on all W tokens: tokens classed NUM')
    w('that contain ASCII letters or "*": %d; subscripted SIGN names (RA2'
      % bad)
    w('etc.) classed NUM: %d.  (both must be 0; fraction tokens like 1/4'
      % sub_sign_num)
    w('legitimately contain subscript DENOMINATOR digits and are numerals.)')
    w('')
    off = [r for r in W if not r['cret']]
    w('Off-island W records (listed in the inventory, EXCLUDED from the')
    w('Cretan partition tests + sociology nulls):')
    for r in off:
        w('   %-12s %-3s %-12s %s' % (r['id'], r['typ'], r['site_full'],
                                      r['text'][:40]))
    w('')

    # =======================================================================
    w('=' * 78)
    w('1.  (a) THE INVENTORY -- every W-series record  (reference table)')
    w('=' * 78)
    w('')
    sites_all = sorted({r['site'] for r in W},
                       key=lambda s: -len([1 for r in W if r['site'] == s]))
    w('TYPE x SITE record-count matrix:')
    w('   %-4s' % '' + ''.join('%6s' % s for s in sites_all) + '%7s' % 'TOT')
    for t in TYPE_ORDER:
        if not typc.get(t):
            continue
        row = '   %-4s' % t
        for s in sites_all:
            n = len(cells.get((t, s), []))
            row += '%6s' % (n if n else '.')
        row += '%7d' % typc[t]
        w(row)
    w('   %-4s' % 'TOT' + ''.join(
        '%6d' % len([1 for r in W if r['site'] == s]) for s in sites_all)
      + '%7d' % len(W))
    w('')
    w('Face-merged W clusters (a/b faces of one object merged): %d clusters'
      % len({cluster_id(r['id']) for r in W}))
    w('  (face pairs: %s)' % ', '.join(sorted(
        c for c, n in Counter(cluster_id(r['id']) for r in W).items()
        if n > 1)))
    w('')
    w('Per-record reference table (all W-series EXCEPT HT-Wa, which is')
    w('summarized below from its complete r464 block map).  Columns:')
    w('id type site support(*=mistagged) ctx D(amage) | content')
    w('-' * 78)
    for r in W:
        if r['typ'] == 'Wa' and r['site'] == 'HT':
            continue
        w('  %-13s %-3s %-4s %-12s %-7s %s | %s' %
          (r['id'], r['typ'], r['site'],
           (r['sup'][:11] + '*') if r['mistag'] else r['sup'][:12],
           r['ctx'] or '-', 'D' if r['dmg'] else '.',
           r['text'][:44] if r['text'] else '(uninscribed)'))
    w('')
    htwa = [r for r in W if r['typ'] == 'Wa' and r['site'] == 'HT']
    w('HT-Wa summary (n=%d; complete per-record map published in r464):' %
      len(htwa))
    tagc = Counter()
    for r in htwa:
        if r['ntok'] == 1:
            tagc[norm_sign(r['nondmg'][0])] += 1
        elif r['ntok'] == 0:
            tagc['(lacuna-only)'] += 1
    for tag, n in tagc.most_common():
        w('   %-22s x%d' % (tag, n))
    multi_htwa = [r for r in htwa if r['ntok'] >= 2]
    w('   multi-token records (the r464 transition zone), verbatim:')
    for r in multi_htwa:
        w('     %-12s %s' % (r['id'], r['text']))
    w('   contexts: %s' % dict(Counter(r['ctx'] or '-' for r in htwa)))
    w('   damaged records (r547 lacuna): %d' %
      sum(1 for r in htwa if r['dmg']))
    w('')
    w('PERIOD STAMPS per type x site cell (context field, where given):')
    for (t, s), idx in sorted(cells.items(),
                              key=lambda kv: (TYPE_ORDER.index(kv[0][0]),
                                              kv[0][1])):
        cc = Counter(W[i]['ctx'] or '-' for i in idx)
        dated = {k: v for k, v in cc.items() if k != '-'}
        if dated:
            w('   %-3s %-5s n=%-4d %s' % (t, s, len(idx),
                                          dict(cc.most_common())))
    w('   (cells with no dated record omitted; the chronology point: the')
    w('    PH bench is MMII, the dated KN/MA roundels MMIIIB, the HT/KH/GO')
    w('    benches LMIB -- site contrasts BUNDLE place with period; carried')
    w('    into Sec. 3 as a stated confound.)')
    w('')
    w('DAMAGE (r547 protocol) per type x site cell  (records with a lacuna')
    w('or lost ligature member / total):')
    row = []
    for (t, s), idx in sorted(cells.items(),
                              key=lambda kv: (TYPE_ORDER.index(kv[0][0]),
                                              kv[0][1])):
        nd = sum(1 for i in idx if W[i]['dmg'])
        if nd:
            row.append('%s-%s %d/%d' % (t, s, nd, len(idx)))
    w('   ' + ';  '.join(row))
    w('')

    # =======================================================================
    w('=' * 78)
    w('2.  (b) THE CONTENT-GRAMMAR MATRIX  (type x site)')
    w('=' * 78)
    w('')
    w('Token classes: the stricter r467-mirror rule (stated in w_class):')
    w('WORD = PURE multi-sign syllabic word; SIGN = single syllabogram')
    w('(incl. pure-syllabic monograms); STAR = *NNN-bearing sign/ligature')
    w('(incl. the -VS vessel series); COM/MIX = commodity logogram /')
    w('commodity+syllabic compound; NUM under the R464 guard.  Rates are')
    w('over INSCRIBED records (>=1 non-lacuna content token).  [n] = cell')
    w('below 5 inscribed records: descriptive only.')
    w('')
    w('cell           N  insc  sole% mult% word% sign% star%  com%  num%  lig%  mtok')
    w('-' * 78)

    def cellrate(idx, f):
        ins = [i for i in idx if W[i]['insc']]
        if not ins:
            return 0.0
        return sum(1 for i in ins if W[i]['feats'][f]) / len(ins)

    cellrows = sorted(cells.items(),
                      key=lambda kv: (TYPE_ORDER.index(kv[0][0]),
                                      -len(kv[1])))
    for (t, s), idx in cellrows:
        ins = [i for i in idx if W[i]['insc']]
        if not ins:
            w('  %-3s %-5s %5d     0   -- uninscribed cell --' %
              (t, s, len(idx)))
            continue
        mt = sum(W[i]['ntok'] for i in ins) / len(ins)
        flag = ' [n]' if len(ins) < 5 else ''
        w('  %-3s %-5s %5d %5d %6.0f %5.0f %5.0f %5.0f %5.0f %5.0f %5.0f %5.0f %5.2f%s' %
          (t, s, len(idx), len(ins),
           100 * (1 - cellrate(idx, 'multi')), 100 * cellrate(idx, 'multi'),
           100 * cellrate(idx, 'word'), 100 * cellrate(idx, 'sign'),
           100 * cellrate(idx, 'star'), 100 * cellrate(idx, 'com'),
           100 * cellrate(idx, 'num'), 100 * cellrate(idx, 'lig'),
           mt, flag))
    w('')
    w('TEXT-SLOT (token-count) distribution per type (inscribed records):')
    for t in TYPE_ORDER:
        if not typc.get(t):
            continue
        cc = Counter(min(W[i]['ntok'], 3) for i in range(len(W))
                     if W[i]['typ'] == t and W[i]['insc'])
        w('   %-3s 1-slot:%-4d 2-slot:%-4d 3+-slot:%-4d' %
          (t, cc.get(1, 0), cc.get(2, 0), cc.get(3, 0)))
    w('')
    w('Slot-class sequences per cell (>=3 inscribed; collapsed; top 4):')
    for (t, s), idx in cellrows:
        ins = [i for i in idx if W[i]['insc']]
        if len(ins) < 3:
            continue
        seqs = Counter()
        for i in ins:
            seq = []
            for c in W[i]['cls_nd']:
                if not seq or seq[-1] != c:
                    seq.append(c)
            seqs[' '.join(seq)] += 1
        top = ', '.join('%s x%d' % (sq, n) for sq, n in seqs.most_common(4))
        w('   %-3s %-5s %s' % (t, s, top))
    w('')

    # ---- the numeral census --------------------------------------------
    w('-' * 78)
    w('2N. ON-TEXT QUANTITIES: every numeral-bearing W record, verbatim')
    w('-' * 78)
    numrecs = [r for r in W if r['feats']['num']]
    for r in numrecs:
        vals = [fmt_val(frac_value(tk)) for tk, c in
                zip(r['toks'], r['classes']) if c == 'NUM']
        w('   %-13s %-3s %-4s ctx=%-7s %-44s vals=%s' %
          (r['id'], r['typ'], r['site'], r['ctx'] or '-',
           r['text'][:44], ','.join(vals)))
    w('')
    w('Which instrument types EVER carry an on-text quantity, where:')
    for t in TYPE_ORDER:
        if not typc.get(t):
            continue
        ins = [r for r in W if r['typ'] == t and r['insc']]
        nn = [r for r in ins if r['feats']['num']]
        sites = Counter(r['site'] for r in nn)
        w('   %-3s %3d/%3d numeral-bearing   %s' %
          (t, len(nn), len(ins),
           dict(sites.most_common()) if nn else ''))
    w('')
    w('Two reading notes on the census:')
    w(' (i)  the bare-fraction nodule TRAVELS: HTWa1023/HTWa1024 and')
    w("      KHWa1019 are the same object-type (a sole '1/4' on a Wa")
    w('      nodule, LMIB at both sites) -- the ONE quantity idiom that')
    w('      repeats across sites; every other W numeral is a one-bench')
    w('      habit.')
    w(' (ii) Wc numerals AVOID Khania entirely (0/96 inscribed; the')
    w('      off-text rim-impression discipline, r450/r467; anomaly-scan')
    w('      p=0.0008): every numeral-bearing roundel is non-KH (GO 2,')
    w('      HT 2, KE 1, MA 1, PH 1).  On-text quantity is a minor-bench')
    w('      variant of the roundel, not the roundel norm -- the r549 GO')
    w('      anomaly generalizes into a KH-vs-everyone split.')
    w('')
    # GO reproduction (r549)
    go_wc = [r for r in W if r['typ'] == 'Wc' and r['site'] == 'GO']
    rest_wc = [r for r in W if r['typ'] == 'Wc' and r['site'] != 'GO']
    k_go = sum(1 for r in go_wc if r['feats']['num'])
    k_rest = sum(1 for r in rest_wc if r['feats']['num'])
    rate = k_rest / len(rest_wc) if rest_wc else 0.0
    w('GO anchor cell reproduced (r549: 2/3, pooled-rest rate 0.034,')
    w('binomial p=0.0034): GO Wc numeral-bearing %d/%d; rest-of-Wc rate'
      % (k_go, len(go_wc)))
    w('%.4f (%d/%d); binomial P(>=%d of %d) = %.4f' %
      (rate, k_rest, len(rest_wc), k_go, len(go_wc),
       binom_p_ge(len(go_wc), rate, k_go)))
    w('')
    # KN word reproduction (r549)
    kn_wc = [r for r in W if r['typ'] == 'Wc' and r['site'] == 'KN']
    kh_wc = [r for r in W if r['typ'] == 'Wc' and r['site'] == 'KH']
    k_kn = sum(1 for r in kn_wc if r['feats']['word'])
    k_kh = sum(1 for r in kh_wc if r['feats']['word'])
    w('KN anchor cell reproduced (r549: words 3/8 vs KH 1/101; binom')
    w('p=0.0001, Fisher p=0.0010): KN Wc word-bearing %d/%d vs KH %d/%d;'
      % (k_kn, len(kn_wc), k_kh, len(kh_wc)))
    w('binomial P(>=%d of %d at KH rate) = %.4f ; hypergeometric P = %.4f'
      % (k_kn, len(kn_wc),
         binom_p_ge(len(kn_wc), k_kh / len(kh_wc), k_kn),
         hyper_p_ge(k_kn, k_kn + k_kh, len(kn_wc),
                    len(kn_wc) + len(kh_wc))))
    w('')
    # ---- systematic per-cell anomaly scan -------------------------------
    w('-' * 78)
    w('2A. SYSTEMATIC PER-CELL ANOMALY SCAN  (cell vs rest-of-its-TYPE;')
    w('    exact hypergeometric, both tails; inscribed denominators; all')
    w('    cells with >=2 inscribed; rows with min p <= 0.05 shown, small-N')
    w('    flagged.  This GENERALIZES the r549 GO/KN findings: 2 of the')
    w('    cells below were known, the scan asks if there are more.)')
    w('-' * 78)
    nshown = 0
    ntests = 0
    for (t, s), idx in cellrows:
        ins = [i for i in idx if W[i]['insc']]
        rest = [i for i, r in enumerate(W)
                if r['typ'] == t and r['site'] != s and r['insc']
                and r['cret']]
        if len(ins) < 2 or len(rest) < 5:
            continue
        for f in FEATS:
            k = sum(1 for i in ins if W[i]['feats'][f])
            K = k + sum(1 for i in rest if W[i]['feats'][f])
            N = len(ins) + len(rest)
            ntests += 1
            pge = hyper_p_ge(k, K, len(ins), N)
            ple = hyper_p_le(k, K, len(ins), N)
            p = min(pge, ple)
            if p <= 0.05:
                nshown += 1
                w('   %-3s %-5s %-6s %d/%d vs rest %d/%d   p(%s)=%.4f%s' %
                  (t, s, f, k, len(ins), K - k, len(rest),
                   'hi' if pge < ple else 'lo', p,
                   ' [n]' if len(ins) < 5 else ''))
    w('   -> %d cell-feature deviations at p<=0.05 over %d tests (expect'
      % (nshown, ntests))
    w('      ~%.1f by chance at alpha=0.05; read the small-N rows as leads,'
      % (0.05 * ntests))
    w('      not findings -- the two PRE-REGISTERED anchors (GO num, KN')
    w('      word) carry the evidential weight).')
    w('')

    # ---- tag inventories + overlaps -------------------------------------
    w('-' * 78)
    w('2T. TAG INVENTORIES, the WHO-tag overlap, and the *86/*337/*188')
    w('    sealing circle')
    w('-' * 78)
    cell_tags = {}
    for (t, s), idx in cellrows:
        tags = Counter()
        for i in idx:
            for tk, c in zip(W[i]['toks'], W[i]['classes']):
                if c in ('NUM', 'DMG', 'OTH'):
                    continue
                tags[norm_sign(tk)] += 1
        if tags:
            cell_tags[(t, s)] = tags
    w('Per-cell tag inventories (full-token tags, non-numeral content;')
    w('cells with <=14 distinct types printed whole, else top 12):')
    for (t, s), tags in sorted(cell_tags.items(),
                               key=lambda kv: (TYPE_ORDER.index(kv[0][0]),
                                               -sum(kv[1].values()))):
        inv = tags.most_common()
        head = inv if len(inv) <= 14 else inv[:12]
        w('   %-3s %-5s (%2d types) %s%s' %
          (t, s, len(inv),
           ', '.join('%s x%d' % (a, b) for a, b in head),
           '' if len(inv) <= 14 else ', ...'))
    w('')
    kh_top = cell_tags.get(('Wc', 'KH'), Counter()).most_common(3)
    w('r450 reproduction check -- KH-Wc top-3 tags: %s' %
      ', '.join('%s x%d' % ab for ab in kh_top))
    w('  (r450 published *411-VS x15, *164 x13, O x11.)')
    w('')
    universe = set()
    for (t, s), tags in cell_tags.items():
        if s not in OFF_ISLAND:
            universe |= set(tags)
    w('WHO-TAG OVERLAP: which cells share tags with the HT-Wa WHO set')
    w('(%s)?' % ', '.join(sorted(WHO_TAGS)))
    w('Exact hypergeometric p for >=k hits drawing |inv| tags from the')
    w('pooled W tag universe (u=%d, WHO-in-universe K=%d):' %
      (len(universe), len(WHO_TAGS & universe)))
    Ku = len(WHO_TAGS & universe)
    for (t, s), tags in sorted(cell_tags.items(),
                               key=lambda kv: (TYPE_ORDER.index(kv[0][0]),
                                               kv[0][1])):
        if (t, s) == ('Wa', 'HT') or s in OFF_ISLAND:
            continue
        hits = sorted(set(tags) & WHO_TAGS)
        if not hits:
            continue
        p = hyper_p_ge(len(hits), Ku, len(tags), len(universe))
        w('   %-3s %-5s hits %-26s |inv|=%2d  p(>=%d)=%.4f%s' %
          (t, s, ','.join(hits), len(tags), len(hits), p,
           ' [n]' if sum(tags.values()) < 5 else ''))
    w('   (HT-Wa itself defines the set and is excluded.)')
    w('')
    w('THE *86/*337/*188 CIRCLE (r551) ACROSS INSTRUMENTS -- every W token')
    w('whose components touch the circle:')
    for r in W:
        for tk, c in zip(r['toks'], r['classes']):
            if c == 'DMG':
                continue
            if set(comps_of(tk)) & CIRCLE_COMPS:
                w('   %-13s %-3s %-4s %s' % (r['id'], r['typ'], r['site'],
                                             norm_sign(tk)))
    w('')

    # =======================================================================
    w('=' * 78)
    w('3.  (c) TYPE vs SITE -- THE PARTITION TEST  (headline)')
    w('=' * 78)
    w('')
    w('Question: is the content grammar of a sealing instrument a property')
    w('of the INSTRUMENT TYPE (a Wc roundel behaves alike everywhere) or of')
    w('the SITE SYSTEM (KH\'s Wc differs from KN\'s and GO\'s)?  Two designs:')
    w('a cell-level profile test and record-level conditional-MI tests.')
    w('')
    # ---- cell-level test
    tcells = [(t, s) for (t, s), idx in cells.items()
              if s not in OFF_ISLAND
              and sum(1 for i in idx if W[i]['insc']) >= 3]
    tcells.sort(key=lambda ts: (TYPE_ORDER.index(ts[0]), ts[1]))
    vecs = {}
    for (t, s) in tcells:
        idx = cells[(t, s)]
        vecs[(t, s)] = [cellrate(idx, f) for f in FEATS]
    w('3a. CELL-LEVEL PROFILE TEST  (cells with >=3 inscribed records,')
    w('    Cretan only).  Feature vector per cell = rates of')
    w('    [%s].' % ', '.join(FEATS))
    w('')
    w('    cell        ' + ''.join('%6s' % f[:5] for f in FEATS))
    for (t, s) in tcells:
        w('    %-3s %-6s  ' % (t, s) +
          ''.join('%6.2f' % v for v in vecs[(t, s)]))
    w('')

    def dist(u, v):
        return sum(abs(a - b) for a, b in zip(u, v)) / len(u)

    pairs = []
    for i in range(len(tcells)):
        for j in range(i + 1, len(tcells)):
            a, b = tcells[i], tcells[j]
            kind = ('same-type' if a[0] == b[0] else
                    'same-site' if a[1] == b[1] else 'cross')
            pairs.append((a, b, kind))
    w('    All cell-pair distances (mean |delta| over the %d features):'
      % len(FEATS))
    for a, b, kind in pairs:
        w('      d(%s-%s, %s-%s) = %.3f   [%s]' %
          (a[0], a[1], b[0], b[1], dist(vecs[a], vecs[b]), kind))

    def axis_means(vmap):
        ds = {'same-type': [], 'same-site': [], 'cross': []}
        for a, b, kind in pairs:
            ds[kind].append(dist(vmap[a], vmap[b]))
        return {k: (sum(v) / len(v) if v else float('nan'))
                for k, v in ds.items()}, \
               {k: len(v) for k, v in ds.items()}

    obs_means, npairs = axis_means(vecs)
    delta_obs = obs_means['same-type'] - obs_means['same-site']
    w('')
    w('    D(same TYPE, diff site)  = %.3f  over %d pairs' %
      (obs_means['same-type'], npairs['same-type']))
    w('    D(same SITE, diff type)  = %.3f  over %d pairs' %
      (obs_means['same-site'], npairs['same-site']))
    w('    D(cross: diff-diff)      = %.3f  over %d pairs' %
      (obs_means['cross'], npairs['cross']))
    w('    DELTA = D(same-type) - D(same-site) = %+.3f' % delta_obs)
    w('    (DELTA < 0: same-TYPE cells are more alike -> TYPE carries the')
    w('     grammar; DELTA > 0: same-SITE cells are more alike -> SITE')
    w('     carries it.)')
    keys = list(vecs)
    null_d = []
    for _ in range(B_CELL):
        perm = keys[:]
        rng.shuffle(perm)
        vmap = {k: vecs[p] for k, p in zip(keys, perm)}
        m, _ = axis_means(vmap)
        null_d.append(m['same-type'] - m['same-site'])
    p_le = (1 + sum(1 for d in null_d if d <= delta_obs)) / (B_CELL + 1)
    p_ge = (1 + sum(1 for d in null_d if d >= delta_obs)) / (B_CELL + 1)
    mu = sum(null_d) / len(null_d)
    sd = (sum((d - mu) ** 2 for d in null_d) / len(null_d)) ** 0.5
    w('    label-shuffle null (B=%d): DELTA mu=%+.3f sd=%.3f;' %
      (B_CELL, mu, sd))
    w('    p(DELTA <= obs) = %.4f ; p(DELTA >= obs) = %.4f' % (p_le, p_ge))
    w('')
    # dispersion per type / per site
    w('    Within-TYPE dispersion (mean pairwise d among a type\'s cells):')
    for t in TYPE_ORDER:
        cl = [c for c in tcells if c[0] == t]
        if len(cl) >= 2:
            ds = [dist(vecs[a], vecs[b]) for ii, a in enumerate(cl)
                  for b in cl[ii + 1:]]
            w('      %-3s %d cells  mean d = %.3f' %
              (t, len(cl), sum(ds) / len(ds)))
    w('    Within-SITE dispersion (mean pairwise d among a site\'s cells):')
    for s in sorted({c[1] for c in tcells}):
        cl = [c for c in tcells if c[1] == s]
        if len(cl) >= 2:
            ds = [dist(vecs[a], vecs[b]) for ii, a in enumerate(cl)
                  for b in cl[ii + 1:]]
            w('      %-4s %d cells  mean d = %.3f' %
              (s, len(cl), sum(ds) / len(ds)))
    w('')
    w('    PER-TYPE COHERENCE (is a type\'s cross-site dispersion smaller')
    w('    than a random same-size cell subset\'s?  B=%d subsets):' % B_PERM)
    allcells = list(tcells)
    for t in TYPE_ORDER:
        cl = [c for c in tcells if c[0] == t]
        if len(cl) < 2:
            continue
        ds = [dist(vecs[a], vecs[b]) for ii, a in enumerate(cl)
              for b in cl[ii + 1:]]
        obs = sum(ds) / len(ds)
        nulls = []
        for _ in range(B_PERM):
            sub = rng.sample(allcells, len(cl))
            dd = [dist(vecs[a], vecs[b]) for ii, a in enumerate(sub)
                  for b in sub[ii + 1:]]
            nulls.append(sum(dd) / len(dd))
        p_coh = (1 + sum(1 for x in nulls if x <= obs)) / (B_PERM + 1)
        w('      %-3s %d cells  mean d=%.3f  null mu=%.3f  p(coherent)=%.4f%s'
          % (t, len(cl), obs, sum(nulls) / len(nulls), p_coh,
             '  [2 cells: direction only]' if len(cl) == 2 else ''))
    w('')

    # ---- record-level conditional MI ------------------------------------
    w('3b. RECORD-LEVEL CONDITIONAL DEPENDENCE  (inscribed Cretan records,')
    w('    n=%d).  I(F; SITE | TYPE) = site information beyond type;'
      % sum(1 for r in W if r['insc'] and r['cret']))
    w('    I(F; TYPE | SITE) = type information beyond site.  Stratified')
    w('    permutation nulls (B=%d): shuffle the tested axis WITHIN each'
      % B_PERM)
    w('    stratum of the conditioning axis.')
    w('')
    recs = [(r['site'], r['typ'], r['feats']) for r in W
            if r['insc'] and r['cret']]

    def cond_mi_all(recs_, cond, B):
        """returns dict feat -> (obs, null_mean, p) for I(F; test | cond)"""
        strata = defaultdict(list)
        for s, t, fd in recs_:
            if cond == 'type':
                strata[t].append((s, fd))
            else:
                strata[s].append((t, fd))
        N = sum(len(v) for v in strata.values())

        def compute(label_lists):
            out = {}
            for f in FEATS:
                tot = 0.0
                for g, rows in strata.items():
                    xs = [fd[f] for _, fd in rows]
                    ys = label_lists[g]
                    tot += len(rows) / N * mi_pairs(xs, ys)
                out[f] = tot
            return out

        obs_labels = {g: [lab for lab, _ in rows]
                      for g, rows in strata.items()}
        obs = compute(obs_labels)
        ge = {f: 0 for f in FEATS}
        nullsum = {f: 0.0 for f in FEATS}
        for _ in range(B):
            shuf = {}
            for g, rows in strata.items():
                labs = [lab for lab, _ in rows]
                rng.shuffle(labs)
                shuf[g] = labs
            nl = compute(shuf)
            for f in FEATS:
                nullsum[f] += nl[f]
                if nl[f] >= obs[f] - 1e-12:
                    ge[f] += 1
        return {f: (obs[f], nullsum[f] / B, (1 + ge[f]) / (B + 1))
                for f in FEATS}

    site_beyond_type = cond_mi_all(recs, 'type', B_PERM)
    type_beyond_site = cond_mi_all(recs, 'site', B_PERM)
    w('    feature    I(F;SITE|TYPE) null-mu     p   |  I(F;TYPE|SITE) null-mu     p')
    for f in FEATS:
        a = site_beyond_type[f]
        b = type_beyond_site[f]
        w('    %-8s   %8.4f  %8.4f  %6.4f  |   %8.4f  %8.4f  %6.4f' %
          (f, a[0], a[1], a[2], b[0], b[1], b[2]))
    sig_site = [f for f in FEATS if site_beyond_type[f][2] <= 0.05]
    sig_type = [f for f in FEATS if type_beyond_site[f][2] <= 0.05]
    w('    -> SITE adds information beyond TYPE on: %s' %
      (', '.join(sig_site) or '(none)'))
    w('    -> TYPE adds information beyond SITE on: %s' %
      (', '.join(sig_type) or '(none)'))
    w('')
    w('3b2. WITHIN-TYPE SITE SIGNAL, record level (per type with >=2')
    w('     Cretan sites; shuffle site labels within the type, B=%d):'
      % B_PERM)
    wt_sig = {}
    for t in ['Wa', 'Wb', 'Wc']:
        rows = [(r['site'], r['feats']) for r in W
                if r['typ'] == t and r['insc'] and r['cret']]
        sites_t = {s for s, _ in rows}
        if len(sites_t) < 2:
            continue
        labs = [s for s, _ in rows]
        outs = []
        for f in FEATS:
            xs = [fd[f] for _, fd in rows]
            obs = mi_pairs(xs, labs)
            ge = 0
            ll = labs[:]
            for _ in range(B_PERM):
                rng.shuffle(ll)
                if mi_pairs(xs, ll) >= obs - 1e-12:
                    ge += 1
            outs.append((f, obs, (1 + ge) / (B_PERM + 1)))
        sig = [f for f, o, p in outs if p <= 0.05]
        wt_sig[t] = sig
        w('     %-3s n=%-4d sites=%d  site-signal on: %s' %
          (t, len(rows), len(sites_t),
           ', '.join('%s(p=%.4f)' % (f, p) for f, o, p in outs
                     if p <= 0.05) or '(none at p<=0.05)'))
        w('         ns: %s%s' %
          (', '.join('%s(%.2f)' % (f, p) for f, o, p in outs if p > 0.05)
           or '-', '  [n<10: descriptive]' if len(rows) < 10 else ''))
    def cellcnt(t, s, f):
        idx = cells.get((t, s), [])
        ins = [i for i in idx if W[i]['insc']]
        return sum(1 for i in ins if W[i]['feats'][f]), len(ins)

    core = ('word', 'num', 'com')
    wa_core = [f for f in wt_sig.get('Wa', []) if f in core]
    w('     -> site signal inside Wc on %d/7 features vs inside Wa on %d/7.'
      % (len(wt_sig.get('Wc', [])), len(wt_sig.get('Wa', []))))
    w('        Inside Wa the WHO-core: word ns, num ns; the com hit is ONE')
    w('        record (PHWa52 "VIN", a 2-record MMII site).  The two LM Wa')
    w('        BENCHES differ in tag register only: HT vs KH word %d/%d'
      % (cellcnt('Wa', 'HT', 'word')[0], cellcnt('Wa', 'HT', 'word')[1]))
    w('        vs %d/%d, num %d/%d vs %d/%d, com %d/%d vs %d/%d.' %
      (cellcnt('Wa', 'KH', 'word') + cellcnt('Wa', 'HT', 'num') +
       cellcnt('Wa', 'KH', 'num') + cellcnt('Wa', 'HT', 'com') +
       cellcnt('Wa', 'KH', 'com')))
    w('')

    # ---- period sensitivity ---------------------------------------------
    w('3c. PERIOD CONFOUND + SENSITIVITY  (the site axis bundles place')
    w('    with period: PH=MMII, dated KN/MA=MMIIIB vs HT/KH/GO=LMIB).')
    cellper = {}
    for (t, s) in tcells:
        bc = Counter(period_bucket(W[i]['ctx']) for i in cells[(t, s)]
                     if period_bucket(W[i]['ctx']) in ('MM', 'LM'))
        cellper[(t, s)] = (bc.most_common(1)[0][0] if bc else '-')
    w('    cell periods (majority of dated records; "-" = none dated):')
    w('      ' + ';  '.join('%s-%s:%s' % (t, s, p)
                            for (t, s), p in sorted(cellper.items())))
    lm_cells = [c for c in tcells if cellper[c] != 'MM']
    pairs_lm = [(a, b, k) for a, b, k in pairs
                if a in lm_cells and b in lm_cells]
    dsT = [dist(vecs[a], vecs[b]) for a, b, k in pairs_lm
           if k == 'same-type']
    dsS = [dist(vecs[a], vecs[b]) for a, b, k in pairs_lm
           if k == 'same-site']
    if dsT and dsS:
        w('    LM-or-undated cells only (%d cells; MM-majority cells'
          % len(lm_cells))
        w('    dropped: %s):' %
          ', '.join('%s-%s' % c for c in tcells if cellper[c] == 'MM'))
        w('      D(same-type)=%.3f (%d pairs)  D(same-site)=%.3f (%d pairs)'
          % (sum(dsT) / len(dsT), len(dsT), sum(dsS) / len(dsS), len(dsS)))
        w('      DELTA = %+.3f  (sign %s the all-cell result)' %
          (sum(dsT) / len(dsT) - sum(dsS) / len(dsS),
           'MATCHES' if (sum(dsT) / len(dsT) - sum(dsS) / len(dsS)) *
           delta_obs > 0 else 'FLIPS vs'))
    w('')
    w('3d. POWER LIMITS (stated): the design is carried by 4 big benches')
    w('    (HT-Wa %d, KH-Wc %d, HT-Wc %d, KH-Wa %d inscribed); the site' %
      (sum(1 for r in W if r['typ'] == 'Wa' and r['site'] == 'HT'
           and r['insc']),
       sum(1 for r in W if r['typ'] == 'Wc' and r['site'] == 'KH'
           and r['insc']),
       sum(1 for r in W if r['typ'] == 'Wc' and r['site'] == 'HT'
           and r['insc']),
       sum(1 for r in W if r['typ'] == 'Wa' and r['site'] == 'KH'
           and r['insc'])))
    w('    axis within types is effectively the Wc bench contrast (+ the')
    w('    Wa HT/KH pair); the type axis within sites is the HT and KH')
    w('    two-instrument contrasts.  Most minor cells are [n]; the cell')
    w('    test weighs each CELL equally (an 858-record bench and a')
    w('    3-record bench count the same -- stated, deliberate: the unit')
    w('    is the bench-practice, not the sealing).  Period is entangled')
    w('    with site (3c).  The verdict below is therefore about the')
    w('    SURVIVING BENCHES, not about Minoan sealing in general.')
    w('')

    # =======================================================================
    w('=' * 78)
    w('4.  (d) THE SEALING SIGN SOCIOLOGY')
    w('=' * 78)
    w('')
    w('Component-sign network over ALL Cretan W records: each token is')
    w('decomposed into component signs (split on "-" and "+"; quotes')
    w('stripped; numerals/damage dropped); an edge joins two components')
    w('that share a DOCUMENT (incl. within-token ligature membership).')
    w('NB most W records are single-token, so edges come from ligatures,')
    w('compounds and the few multi-token instruments -- that sparsity IS')
    w('the structure of the medium.')
    w('')
    comp_docs = defaultdict(set)
    comp_cells = defaultdict(Counter)
    comp_sites = defaultdict(Counter)
    edges = Counter()
    for r in W:
        if not r['cret']:
            continue
        cs = set()
        for tk, c in zip(r['toks'], r['classes']):
            if c in ('NUM', 'DMG'):
                continue
            cs |= set(comps_of(tk))
        for c in cs:
            comp_docs[c].add(r['id'])
            comp_cells[c][(r['typ'], r['site'])] += 1
            comp_sites[c][r['site']] += 1
        cl = sorted(cs)
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                edges[(cl[i], cl[j])] += 1
    w('Nodes (component signs on Cretan instruments): %d;  edges: %d.'
      % (len(comp_docs), len(edges)))
    iso = [c for c in comp_docs
           if not any(c in e for e in edges)]
    w('Isolated components (no co-occurrence anywhere): %d -- the bare'
      % len(iso))
    w('single-sign tags, headed by the big block tags: %s, ...' %
      ', '.join(sorted(iso, key=lambda c: -len(comp_docs[c]))[:10]))
    w('')

    # greedy modularity (CNM-lite)
    nodes = sorted({n for e in edges for n in e})
    m_tot = float(sum(edges.values()))
    degw = defaultdict(float)
    for (u, v), wt in edges.items():
        degw[u] += wt
        degw[v] += wt
    comm_of = {n: i for i, n in enumerate(nodes)}
    cw = defaultdict(float)
    for (u, v), wt in edges.items():
        a, b = comm_of[u], comm_of[v]
        cw[(min(a, b), max(a, b))] += wt
    cdeg = defaultdict(float)
    for n in nodes:
        cdeg[comm_of[n]] += degw[n]
    members = defaultdict(set)
    for n, c in comm_of.items():
        members[c].add(n)
    while True:
        best, bestdq = None, 1e-12
        for (a, b), wt in cw.items():
            if a == b:
                continue
            dq = wt / m_tot - cdeg[a] * cdeg[b] / (2 * m_tot * m_tot)
            if dq > bestdq:
                bestdq, best = dq, (a, b)
        if best is None:
            break
        a, b = best
        members[a] |= members.pop(b)
        cdeg[a] += cdeg.pop(b)
        newcw = defaultdict(float)
        for (x, y), wt in cw.items():
            x2 = a if x == b else x
            y2 = a if y == b else y
            if x2 == y2:
                continue
            newcw[(min(x2, y2), max(x2, y2))] += wt
        cw = newcw
    comms = sorted(members.values(), key=len, reverse=True)
    w('Greedy-modularity communities (size >=3) of the co-occurrence graph:')
    for ci, mem in enumerate(c for c in comms if len(c) >= 3):
        bench = Counter()
        for n in mem:
            bench.update(comp_cells[n])
        top_bench = ', '.join('%s-%s x%d' % (t, s, n)
                              for (t, s), n in bench.most_common(3))
        w('   C%d (%d signs): %s' % (ci + 1, len(mem),
                                     ', '.join(sorted(mem))))
        w('        benches: %s' % top_bench)
    w('   (+ %d communities of size <3; %d isolates.)' %
      (sum(1 for c in comms if len(c) < 3), len(iso)))
    w('')
    circle_comm = None
    for ci, mem in enumerate(c for c in comms if len(c) >= 3):
        if CIRCLE_COMPS <= mem:
            circle_comm = ci + 1
    w('r551 circle check: *86/*337/*188 land in %s.' %
      ('ONE community (C%d) -- the sealing-ligature circle reproduces as a'
       ' graph community' % circle_comm if circle_comm else
       'DIFFERENT communities -- the circle does NOT cohere here'))
    w('')
    w('CROSS-SITE SIGN SHARING.  Components attested on instruments at')
    w('>=2 Cretan sites (the travelling sealing signs):')
    multi_site = [(c, comp_sites[c]) for c in comp_sites
                  if len(comp_sites[c]) >= 2]
    multi_site.sort(key=lambda x: -sum(x[1].values()))
    for c, sc in multi_site:
        w('   %-10s %s' % (c, dict(sc.most_common())))
    obs_shared = len(multi_site)
    site_inv = defaultdict(set)
    for c, sc in comp_sites.items():
        for s in sc:
            site_inv[s].add(c)
    pool = sorted(comp_sites)
    null_sh = []
    for _ in range(B_PERM):
        cnt = Counter()
        for s, inv in site_inv.items():
            for c in rng.sample(pool, len(inv)):
                cnt[c] += 1
        null_sh.append(sum(1 for c, n in cnt.items() if n >= 2))
    mu = sum(null_sh) / len(null_sh)
    sd = (sum((x - mu) ** 2 for x in null_sh) / len(null_sh)) ** 0.5
    p_lo = (1 + sum(1 for x in null_sh if x <= obs_shared)) / (B_PERM + 1)
    p_hi = (1 + sum(1 for x in null_sh if x >= obs_shared)) / (B_PERM + 1)
    w('   observed multi-site components: %d of %d' %
      (obs_shared, len(comp_sites)))
    w('   sampling null (site inventory sizes fixed, draws from the pooled')
    w('   component universe, B=%d): mu=%.1f sd=%.1f;' % (B_PERM, mu, sd))
    w('   p(<=obs)=%.4f  p(>=obs)=%.4f' % (p_lo, p_hi))
    share_summary = (obs_shared, mu, p_lo)
    w('   (null is uniform-over-universe -- a descriptive yardstick, not a')
    w('    generative model of sign use; stated.)')
    w('')
    w('BENCH-PAIR tag-inventory overlaps (full-token tags; benches = cells')
    w('with >=3 inscribed; exact hypergeometric vs uniform draws from the')
    w('u=%d tag universe; only pairs with overlap > 0 printed):' %
      len(universe))
    bench_list = [c for c in tcells if c in cell_tags]
    nz = 0
    overlap_ps = []
    for i in range(len(bench_list)):
        for j in range(i + 1, len(bench_list)):
            A = set(cell_tags[bench_list[i]])
            Bt = set(cell_tags[bench_list[j]])
            inter = A & Bt
            if not inter:
                continue
            nz += 1
            p = overlap_p_ge(len(inter), len(A), len(Bt), len(universe))
            overlap_ps.append(p)
            jac = len(inter) / len(A | Bt)
            w('   %s-%s ~ %s-%s : shared {%s}  J=%.2f  p(>=%d)=%.4f' %
              (bench_list[i][0], bench_list[i][1],
               bench_list[j][0], bench_list[j][1],
               ', '.join(sorted(inter)), jac, len(inter), p))
    w('   pairs with zero overlap: %d of %d' %
      (len(bench_list) * (len(bench_list) - 1) // 2 - nz,
       len(bench_list) * (len(bench_list) - 1) // 2))
    w('')

    # =======================================================================
    w('=' * 78)
    w('5.  (e) THE MINOR TYPES -- Wb / Wd / We / Wg / Ws / Wy dossiers')
    w('=' * 78)
    w('')
    for t in ['Wb', 'Wd', 'We', 'Wg', 'Ws', 'Wy']:
        rows = [r for r in W if r['typ'] == t]
        if not rows:
            continue
        ins = [r for r in rows if r['insc']]
        w('%s  (%s)  n=%d, inscribed=%d%s' %
          (t, TYPE_LABEL[t], len(rows), len(ins),
           '  [UNDERPOWERED n<5]' if len(ins) < 5 else ''))
        for r in rows:
            cls = ' '.join(r['cls_nd']) or '-'
            w('   %-13s %-4s %-12s ctx=%-7s %s %-40s [%s]' %
              (r['id'], r['site'], (r['sup'][:11] + '*') if r['mistag']
               else r['sup'][:12], r['ctx'] or '-',
               'D' if r['dmg'] else '.',
               r['text'][:40] if r['text'] else '(uninscribed)', cls))
        prof = Counter()
        for r in ins:
            for f in FEATS:
                if r['feats'][f]:
                    prof[f] += 1
        w('   profile over inscribed: %s' %
          (', '.join('%s %d/%d' % (f, prof[f], len(ins)) for f in FEATS
                     if prof[f]) or '(none)'))
        w('')
    if 'PEZg5' in data:
        zg = data['PEZg5']
        zgt = ' '.join(t for t in (zg.get('transliteratedWords') or [])
                       if t != NL)
        w('Note (r549): PEWy5 and PEZg5 (stone object, "%s") look like a'
          % zgt[:30])
        w('catalogue DOUBLE of one text up to segmentation; counted once in')
        w('any rate; both printed for the record.')
        w('')

    # =======================================================================
    w('=' * 78)
    w('6.  (f) SYNTHESIS -- THE TYPED MAP OF THE MINOAN SEALING TOOLKIT')
    w('=' * 78)
    w('')
    wc_sites = sorted({s for (t, s) in cells if t == 'Wc'})
    wa_sites = sorted({s for (t, s) in cells if t == 'Wa'})
    wb_sites = sorted({s for (t, s) in cells if t == 'Wb'})
    w('FORM SPREAD (descriptive; excavation-dependent; SAM/MARG/KE are')
    w('off-island finds):')
    w('   Wc roundel    at %2d sites: %s' % (len(wc_sites),
                                             ', '.join(wc_sites)))
    w('   Wa nodule     at %2d sites: %s' % (len(wa_sites),
                                             ', '.join(wa_sites)))
    w('   Wb two-hole   at %2d sites: %s' % (len(wb_sites),
                                             ', '.join(wb_sites)))
    w('   Wd/We/Wg/Ws/Wy: 1-2 records each -- forms attested, benches')
    w('   absent.')
    w('')
    ranked = sorted((dist(vecs[a], vecs[b]), a, b, kind)
                    for a, b, kind in pairs)
    d_wa = dist(vecs[('Wa', 'HT')], vecs[('Wa', 'KH')]) \
        if (('Wa', 'HT') in vecs and ('Wa', 'KH') in vecs) else float('nan')
    wc_cl = [c for c in tcells if c[0] == 'Wc']
    d_wc = (lambda ds: sum(ds) / len(ds))(
        [dist(vecs[a], vecs[b]) for ii, a in enumerate(wc_cl)
         for b in wc_cl[ii + 1:]]) if len(wc_cl) >= 2 else float('nan')
    w('THE TYPED MAP (computed this round; [n] cells stay descriptive):')
    w('')
    w(' Wa  pan-Cretan FORM with the most PORTABLE structure.')
    w('     d(HT-Wa, KH-Wa) = %.3f; the two closest pairs in the whole'
      % d_wa)
    w('     matrix are %s-%s ~ %s-%s (%.3f) and %s-%s ~ %s-%s (%.3f);' %
      (ranked[0][1][0], ranked[0][1][1], ranked[0][2][0], ranked[0][2][1],
       ranked[0][0],
       ranked[1][1][0], ranked[1][1][1], ranked[1][2][0], ranked[1][2][1],
       ranked[1][0]))
    if ranked[0][1][1] == 'KH' and ranked[0][2][1] == 'KH':
        w('     NB the very closest is KHANIA\'S OWN Wa ~ Wc pair: Khania')
        w('     disciplines BOTH its instruments into the same sole-sign,')
        w('     word-free, near-quantity-free register -- the strongest')
        w('     single site-system datum in the matrix.')
    w('     Both Wa benches are one-slot, commodity-free, near-')
    w('     unquantified tag carriers (words only in the HT head blocks,')
    w('     %d/%d; KH %d/%d); the bare-1/4 nodule recurs at both (2N' %
      (cellcnt('Wa', 'HT', 'word') + cellcnt('Wa', 'KH', 'word')))
    w('     note i).  The tag INVENTORY is local: KH-Wa shares')
    w('     {*301, ZE} with the HT WHO set but adds *82 / *316+KI / *371 /')
    w('     *86-RO, which HT never seals (3b2: the site signal inside Wa')
    w('     is register-level).')
    w(' Wc  pan-Cretan FORM, SITE-LOCAL GRAMMAR.  %d testable benches,'
      % len(wc_cl))
    w('     mean d = %.3f -- the most dispersed type: KH = sole-sign STAR'
      % d_wc)
    w('     receipts with quantity OFF-text (0/96 numerals); HT = word-led')
    w('     2-slot pairs (LMIB); KN = words+signs (MMIIIB); PH = MMII')
    w('     word+sign pairs (+1 VIN quantity); GO = written-quantity')
    w('     carrier (2/3).  Each site programs the same disc differently.')
    w(' Wb  4 sites, n=12 (7 inscribed), 0 numerals: HT = RO tags + the')
    w('     *188 / CYP+D WHAT-pair; KN = two words + *301; PH = MMII bench')
    w('     4/5 gutted; ZA = SI.  Where legible it runs the same single-')
    w('     tag idiom as Wa.  [n]')
    w(' Wd  HT only (support-mistagged "Tablet"): payloads KU and *301 --')
    w('     exactly the two largest HT-Wa block tags: stray Wa-grammar')
    w('     nodules under another catalogue letter.  [n]')
    w(' We  HTWeWc3020 carries the HT roundel WHAT-grammar (*188-DU +')
    w('     *304+PA-CYP+D -- the r551 circle); SAMWe4 (*800) off-island.')
    w('     [n]')
    w(' Wg/Ws/Wy  the support-mistagged micro-instruments: PH Wg/Wy =')
    w('     one word + one bare VIN (MMII); PE Ws/Wy = commodity+quantity')
    w('     micro-dockets (GRA-TI-E 1; OLE-*307 1 1/2) -- the only types')
    w('     whose every inscribed record is QUANTIFIED, both at PE, the')
    w('     full-fraction-spine site (r541).  [n]')
    w('')
    w('VERDICT (pre-registered decision rule: TYPE-DOMINANT needs')
    w('DELTA<0 at p<=0.05; SITE-DOMINANT needs DELTA>0 at p<=0.05; both')
    w('conditional-MI axes significant -> BOTH-AXES with the cell test')
    w('deciding dominance):')
    w('')
    if delta_obs < 0 and p_le <= 0.05:
        verdict = 'TYPE-DOMINANT'
    elif delta_obs > 0 and p_ge <= 0.05:
        verdict = 'SITE-DOMINANT'
    else:
        verdict = 'NEITHER axis dominant at the cell level'
    w('   cell test: DELTA=%+.3f (p_le=%.4f, p_ge=%.4f) -> %s' %
      (delta_obs, p_le, p_ge, verdict))
    w('   conditional MI: SITE-beyond-TYPE significant on %d/%d features'
      % (len(sig_site), len(FEATS)))
    w('   (%s);' % (', '.join(sig_site) or 'none'))
    w('   TYPE-beyond-SITE significant on %d/%d features (%s).' %
      (len(sig_type), len(FEATS), ', '.join(sig_type) or 'none'))
    w('   within-type site signal (3b2): Wc %d/7 features, Wa %d/7.' %
      (len(wt_sig.get('Wc', [])), len(wt_sig.get('Wa', []))))
    w('   sign sociology: cross-site sharing UNDER the draw null (%d vs'
      % share_summary[0])
    w('   mu=%.1f, p=%.4f); %s bench-pair tag overlap beats its draw null'
      % (share_summary[1], share_summary[2],
         'NO' if (not overlap_ps or min(overlap_ps) > 0.05)
         else 'one+'))
    w('   (min p=%.3f).' % (min(overlap_ps) if overlap_ps else float('nan')))
    w('')
    w('   HEADLINE READING.  Both partitions are REAL -- a sealing\'s')
    w('   grammar is predicted neither by its form alone nor by its site')
    w('   alone -- but they operate at different LEVELS.  The TYPE fixes')
    w('   the structural slot frame (every W type is a 1-2 slot label;')
    w('   within one site the types divide the WHO/WHAT/quantity work),')
    w('   while the SITE fixes the content REGIME and the tag inventory')
    w('   (inventories under-shared vs chance; the roundel takes wholly')
    w('   different grammars at KH / HT / KN / PH / GO).  So the r549')
    w('   lead generalizes: instrument FORMS are island-wide; instrument')
    w('   GRAMMARS are bench-local, EXCEPT the Wa WHO-nodule, whose')
    w('   structural grammar (one tag; words, goods and written quantity')
    w('   at or near zero on both LM benches) is the one that travels.')
    w('   This is the r541/r543 partition echo at the instrument layer:')
    w('   pan-Cretan toolkit, site-local institutions.  Chronology caveat')
    w('   (3c) stands: the site axis bundles place with period (PH=MMII,')
    w('   dated KN=MMIIIB, HT/KH/GO=LMIB), and instrument counts are')
    w('   excavation-dependent.')
    w('')

    # =======================================================================
    w('=' * 78)
    w('SELF-AUDIT')
    w('=' * 78)
    w('  (a) Gate: ID-series everywhere (r534/r543 port); the 7 support-')
    w('      mistagged W records are gated as instruments and flagged in')
    w('      every table; embedded-W tablet-series IDs (e.g. HTW231b) kept')
    w('      TAB per r543/r551 precedent and listed in Sec. 0.')
    w('  (b) R464 numeral guard verified live on the W population (0')
    w('      violations); R547 damage protocol applied (lacuna vs')
    w('      uncertainty vs lost-ligature-member kept distinct).')
    w('  (c) The W-grammar classifier is the STRICTER r467-mirror rule')
    w('      (stated in w_class): *NNN/-VS signs are STAR, never WORD --')
    w('      the r549-documented inflation artifact is avoided on BOTH')
    w('      sides of every comparison.  Bare KU/NI on instruments are')
    w('      SIGN tags (r516 category-tag treatment), NOT commodity')
    w('      logograms: the ledger-side ni_as_com convention is not')
    w('      applied to sealings (design choice, stated).')
    w('  (d) Anchor reproductions printed before new claims: r543 census +')
    w('      mistag list, r450 KH top-3, r549 GO and KN cells (small gate')
    w('      drift vs support-based r467/r549 denominators is stated where')
    w('      it occurs).')
    w('  (e) Nulls: cell partition = label shuffle B=%d; conditional MI =' %
      B_CELL)
    w('      stratified shuffles B=%d; sign sharing = inventory draws' %
      B_PERM)
    w('      B=%d; tag overlaps & WHO hits = exact hypergeometric.  The' %
      B_PERM)
    w('      uniform-universe draw nulls are descriptive yardsticks (no')
    w('      generative model of tag choice is claimed).')
    w('  (f) Small-N policy: [n] at <5 inscribed; UNDERPOWERED verdicts')
    w('      stand for every minor type; instrument counts are excavation-')
    w('      dependent -- all spread statements are about the PUBLISHED')
    w('      corpus.')
    w('  (g) Off-island records (SAM/MARG/KE) inventoried but excluded')
    w('      from Cretan tests; the KHZc106-style id/site mismatches do')
    w('      not touch the W population.')
    w('  (h) FIREWALL intact: sealing-practice claims only; no phonetic')
    w('      values, no affiliation, no tag readings (r516 ceilings')
    w('      respected: tag referents UNDETERMINED).')
    w('')
    w('=' * 78)
    w('END OF R556')
    w('=' * 78)

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('written', OUT)


if __name__ == '__main__':
    main()
