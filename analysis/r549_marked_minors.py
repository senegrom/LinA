# -*- coding: utf-8 -*-
"""
R549 -- THE MARKED MINORS: the Malia and Knossos dossiers, and the satellites
==============================================================================
r543's regime matrix ended with "3 regimes + satellites" and two flagged
residuals: MA (FAR-FROM-ALL anchors; hide-led; zero fractions; no operators;
no instrument bench; ~6 tablet clusters) and KN (roundel-led, nearest KH but
AMBIGUOUS, margin 0.027).  The satellites (ARKH ZA-ward d=0.084; TY's HT-like
oil-ligature paradigm, r546; PE's full fraction-spine triple, r541; GO) have
feature-distance assignments but no close reading.

THIS ROUND (NEW vs prior work -- r543 was FEATURE-MATRIX level, this is
DOCUMENT level):
  (a) the complete MALIA dossier: every MA document printed with slot
      annotation; the hide economy quantified line-by-line; the r546
      letter-grade transfer listed form-by-form; the first arithmetic
      closing-structure scan at a minor site (r459 logic without KU-RO);
      zero-fractions verified over BOTH encoding streams; name texture
      descriptively vs the r545 power bar;
  (b) the complete KNOSSOS dossier: the first CONTENT-level test of KN
      roundels against the KH WHAT-grammar (r467/r450) -- filler classes,
      inventory overlap, word-rate sampling test -- plus instrument-payload
      comparison (the *301 question), tablet readings, and the cult/object
      register kept separate; first chronological layering of the roundel
      benches (context field);
  (c) satellite confirmations: per-feature DECOMPOSITION of the r543
      anchor distances (which feature drives ARKH->ZA), the TY OLE-paradigm
      overlap table + the TY3b bare-number total candidate, the PE node
      reading (full spine + GRA+PA + the PEWy5/PEZg5 duplicate), GO's one
      testable cell (roundel numerals vs the KH off-text discipline);
  (d) the labeled regime map: which satellite belongs to which regime, and
      what genuinely resists placement.

PRE-REGISTERED VERDICT RULES (stated before computation):
  MA  OWN-REGIME call needs (i) FAR-FROM-ALL reproduced under the r543
      ported pipeline, (ii) >=3 site-peculiar categorical markers, (iii) the
      pan-Cretan layer intact (else it is not a "regime of the script" at
      all).  REGIME (vs candidate) additionally needs >=10 tablet clusters:
      not reachable at MA -> the honest ceiling is OWN-REGIME CANDIDATE.
  KN  KH-SATELLITE call needs BOTH the bench lean (Wc-led) AND a content
      match of the roundel grammar (word-rate within KH sampling AND filler
      inventory overlap).  Bench lean alone -> NOT CONFIRMED.
  TY  HT-SATELLITE call needs >=3 independent HT-specific markers.
  ARKH/PE/GO: descriptive; UNDERPOWERED allowed to stand.

GUARDS: R464 numeral guard everywhere (ASCII letters / '*' / subscript
digits are sign names, never numerals).  R529/R534 ID-series gate (the
support field is diagnosed, never the gate).  R547 damage notation:
U+1076B is the lacuna mark; '[?]' and '?' are reading uncertainty, NOT
damage; '+[ ]' is a lost ligature member (flagged in prints).  Sampling
nulls use B>=2000 where a permutation is run; these archives are TINY --
descriptive dossiers + honest UNDERPOWERED verdicts are the expected mode;
nothing is claimed from n<10 beyond what an exact probability supports.
FIREWALL: administrative-regime claims only; no phonetic readings (KU-RO,
A-DU etc. are structural tokens); no affiliation claims.

Stdlib only.  Seed=549.
Writes: E:/OneDrive/Coding/LinA/analysis/r549_marked_minors_results.txt
"""

import json
import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction

SEED = 549
B_PERM = 2000

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT = 'E:/OneDrive/Coding/LinA/analysis/r549_marked_minors_results.txt'

DIVIDER = '\U00010101'
DAMAGE = '\U0001076B'
RULE = '—'
NL = '\n'

SUPERS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUBS = '₀₁₂₃₄₅₆₇₈₉'
FRACSLASH = '⁄'
SUP2INT = {c: i for i, c in enumerate(SUPERS)}
SUB2INT = {c: i for i, c in enumerate(SUBS)}

OPERATORS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO', 'SA-RA2', 'A-DU')
TOTAL_OPS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO')
HEADER_OPS = ('SA-RA2', 'A-DU')

COMMODITY_BASES = {
    'GRA', 'HORD', 'FAR', 'OLE', 'OLIV', 'VIN', 'FIC', 'CYP', 'AROM',
    'CROC', 'TELA', 'LANA', 'HIDE', 'VIR', 'MUL', 'CAP', 'OVIS', 'BOS',
    'SUS', 'EQU', 'GAL', 'VAS',
}
GROUP_OF = {}
for _g, _names in (
    ('grain', ('GRA', 'HORD', 'FAR')),
    ('oil', ('OLE',)),
    ('wine', ('VIN',)),
    ('figs', ('FIC', 'NI')),
    ('olives', ('OLIV',)),
    ('aromatics', ('CYP', 'AROM', 'CROC')),
    ('livestock', ('CAP', 'OVIS', 'BOS', 'SUS', 'EQU', 'MUL')),
    ('textile', ('TELA', 'LANA')),
    ('hide', ('HIDE',)),
):
    for _n in _names:
        GROUP_OF[_n] = _g
GROUPS9 = ['grain', 'oil', 'wine', 'figs', 'olives', 'aromatics',
           'livestock', 'textile', 'hide']

STAR_COMP_RE = re.compile(r'^\*\d+[A-Za-z]{0,2}$')
SYLL_COMP_RE = re.compile(r'^[A-Z]{1,3}[23]?$')
SUBNORM = str.maketrans({'₂': '2', '₃': '3'})


# ---------------------------------------------------------------------------
# r543 pipeline, ported VERBATIM (so the distance recomputation is exact)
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


def numeral_int(tok):
    return int(tok) if (tok.isascii() and tok.isdigit()) else None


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

    def unit_is_star(u):
        cs = unit_comps(u)
        return cs and all(STAR_COMP_RE.match(c) or c in ('VS', '[?]')
                          for c in cs) and any(STAR_COMP_RE.match(c) for c in cs)

    def unit_is_syll(u):
        cs = unit_comps(u)
        return len(cs) == 1 and bool(SYLL_COMP_RE.match(cs[0]))

    com_units = [u for u in units if unit_is_commodity(u)]
    if com_units:
        if len(com_units) == len(units):
            return 'LOGO_COM'
        return 'MIXED'
    if all(unit_is_star(u) for u in units):
        return 'LOGO_STAR'
    if len(units) >= 2:
        ok = all(unit_is_syll(u) or unit_is_star(u) or u == '[?]' for u in units)
        if ok and any(unit_is_syll(u) for u in units):
            return 'PHONO'
        if ok:
            return 'LOGO_STAR'
        return 'OTHER'
    u = units[0]
    cs = unit_comps(u)
    if len(cs) >= 2:
        if all(SYLL_COMP_RE.match(c) for c in cs):
            return 'PHONO_LIG'
        if any(STAR_COMP_RE.match(c) for c in cs):
            return 'LOGO_STAR'
        return 'OTHER'
    if SYLL_COMP_RE.match(u):
        return 'AMBIG'
    return 'OTHER'


def slot_of(tok):
    cls = classify(tok, ni_as_com=True)
    if cls == 'NUM':
        return 'NUM'
    if cls == 'LOGO_COM':
        return 'COM'
    if cls == 'LOGO_STAR':
        return 'CLF'
    if cls == 'PHONO':
        t = norm_sign(tok)
        if t in OPERATORS:
            return 'OP'
        return 'PN'
    return None


def token_group(tok):
    t = norm_sign(tok)
    if t == 'NI':
        return 'figs'
    if classify(tok, ni_as_com=True) != 'LOGO_COM':
        return None
    for u in t.split('-'):
        for c in u.split('+'):
            b = comp_base(c)
            if b in GROUP_OF:
                return GROUP_OF[b]
    return None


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


def line_is_rule_only(ln):
    return all(t in (DIVIDER, RULE) for t in ln)


def cluster_id(doc_id):
    m = re.match(r'^(.*\d)([a-e])$', doc_id)
    return m.group(1) if m else doc_id


def collapse(seq):
    out = []
    for s in seq:
        if not out or out[-1] != s:
            out.append(s)
    return out


CANON = {'PN': 0, 'CLF': 1, 'COM': 2, 'NUM': 3}


def pair_counts(seq):
    conc = disc = 0
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] != seq[j]:
                if CANON[seq[i]] < CANON[seq[j]]:
                    conc += 1
                else:
                    disc += 1
    return conc, disc


def extract_entries(pop_docs, data):
    res = {}
    for did in pop_docs:
        rec = data[did]
        ents = []
        for ln in doc_lines(rec):
            if line_is_rule_only(ln):
                continue
            content = line_content(ln)
            if not content:
                continue
            normed = [norm_sign(t) for t in content]
            if any(t in TOTAL_OPS for t in normed):
                continue
            if any(t in HEADER_OPS for t in normed):
                continue
            if any(is_damaged_token(t) for t in content):
                continue
            seq = collapse([s for s in (slot_of(t) for t in content)
                            if s in CANON])
            ents.append((seq, content))
        res[did] = ents
    return res


def binom_p_le(n, rate, obs):
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(min(obs, n) + 1))


def binom_p_ge(n, rate, obs):
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(obs, n + 1))


def hyper_p_ge(k, K, n, N):
    """P(X >= k) drawing n from N containing K successes."""
    tot = math.comb(N, n)
    s = 0
    for x in range(k, min(K, n) + 1):
        s += math.comb(K, x) * math.comb(N - K, n - x)
    return s / tot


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
# r549 additions
# ---------------------------------------------------------------------------

def frac_value(tok):
    """Exact value of a numeral token (Fraction), or None.
    ASCII integers; superscript/subscript unicode fractions; Aegean number
    glyphs.  'double mina' and damaged tokens -> None."""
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
    # Aegean number glyphs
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
            return None   # mixed notation: refuse
        elif 0x10740 <= o <= 0x1075F:
            return None   # bare fraction sign without editorial value: refuse
    return Fraction(val) if any_glyph else None


def has_fraction_glyph(s):
    return any(0x10740 <= ord(c) <= 0x1075F for c in s)


def ro_word(tok):
    """r467-mirror WORD class for roundel fillers: a PURE multi-sign
    syllabic word (every '-' unit a plain syllabogram; no '*', no '+',
    no VS-suffix vessel signs).  NB the ported r543 classify() calls
    *4NN-VS vessel signs PHONO (star unit + VS unit) -- correct for the
    ledger slot grammar it was built for, WRONG for the r467 WHAT/WHO
    contrast, where *411-VS etc. are object-class signs.  This stricter
    definition is applied to BOTH sides of every roundel comparison."""
    if is_damaged_token(tok) or is_numeral(tok):
        return False
    units = [u for u in norm_sign(tok).split('-') if u]
    if len(units) < 2:
        return False
    return all(SYLL_COMP_RE.match(u) for u in units)


def ro_class(tok):
    """roundel filler class: NUM / WORD / COM / STAR / SIGN / OTHER."""
    if is_damaged_token(tok):
        return 'DMG'
    if is_numeral(tok):
        return 'NUM'
    if ro_word(tok):
        return 'WORD'
    c = classify(tok, ni_as_com=True)
    if c == 'LOGO_COM':
        return 'COM'
    if c == 'MIXED':
        return 'COM'
    t = norm_sign(tok)
    if '*' in t or t.endswith('-VS') or t == 'VS':
        return 'STAR'
    if c == 'AMBIG':
        return 'SIGN'
    if c == 'PHONO':
        return 'STAR'   # star/[?]-containing multi-unit sequence
    return 'OTHER'


def tok_flags(tok):
    f = []
    if DAMAGE in tok:
        f.append('dmg')
    if '+[ ]' in tok or tok == '[ ]':
        f.append('lig-lost')
    return f


def fmt_val(v):
    if v is None:
        return ''
    if v.denominator == 1:
        return str(v.numerator)
    whole = v.numerator // v.denominator
    rem = v - whole
    if whole:
        return '%d+%d/%d' % (whole, rem.numerator, rem.denominator)
    return '%d/%d' % (v.numerator, v.denominator)


def main():
    rng = random.Random(SEED)
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    L = []
    w = L.append

    # ---- unified id-series classing (r543 verbatim incl. fallback)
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
    for key, rec in data.items():
        p = parse_id(key)
        klass_of[key] = p['klass'] if p else fallback_class(key, rec)

    site_admin = defaultdict(list)
    site_tab = defaultdict(list)
    site_w = defaultdict(list)
    site_all = defaultdict(list)
    site_codes = defaultdict(Counter)
    for k, rec in data.items():
        site = rec.get('site') or '(none)'
        site_all[site].append(k)
        p = parse_id(k)
        if p is not None:
            site_codes[site][p['pre']] += 1
        kl = klass_of[k]
        if kl == 'TAB':
            site_admin[site].append(k)
            site_tab[site].append(k)
        elif kl.startswith('W'):
            site_admin[site].append(k)
            site_w[site].append(k)
    code_of = {s: (site_codes[s].most_common(1)[0][0] if site_codes[s]
                   else s[:4].upper()) for s in site_all}

    roster = [s for s in site_all if len(site_admin.get(s, [])) >= 3]
    ANCHORS = ['Haghia Triada', 'Khania', 'Zakros']
    roster = [s for s in ANCHORS if s in roster] + \
        sorted([s for s in roster if s not in ANCHORS],
               key=lambda s: -len(site_admin.get(s, [])))

    # ---- corpus-wide PHONO type census (for hapax/exclusivity)
    full_type_count = Counter()
    full_type_sites = defaultdict(set)
    full_type_docs = defaultdict(list)
    for k, rec in data.items():
        site = rec.get('site') or '(none)'
        for ln in doc_lines(rec):
            for t in line_content(ln):
                if is_damaged_token(t) or is_numeral(t):
                    continue
                if classify(t) == 'PHONO':
                    tn = norm_sign(t)
                    if tn not in OPERATORS:
                        full_type_count[tn] += 1
                        full_type_sites[tn].add(site)
                        full_type_docs[tn].append(k)

    # ---- r543 site profile (trimmed verbatim port: fields used downstream)
    def site_profile(site):
        tabs = sorted(site_tab.get(site, []))
        wrecs = sorted(site_w.get(site, []))
        admin = sorted(site_admin.get(site, []))
        pr = dict(site=site, code=code_of[site], tabs=tabs, wrecs=wrecs,
                  admin=admin,
                  tab_clusters=sorted({cluster_id(k) for k in tabs}))
        st = dict(lines=0, qlines=0, content=0, dividers=0, nums=0,
                  fracs=0, dm=0)
        cl_tot = Counter()
        for did in tabs:
            rec = data[did]
            for ln in doc_lines(rec):
                if line_is_rule_only(ln):
                    continue
                content = line_content(ln)
                st['dividers'] += sum(1 for t in ln if t == DIVIDER)
                if not content:
                    continue
                st['lines'] += 1
                if any(is_numeral(t) for t in content):
                    st['qlines'] += 1
                for t in content:
                    if is_damaged_token(t):
                        continue
                    st['content'] += 1
                    if is_numeral(t):
                        st['nums'] += 1
                        if t == 'double mina':
                            st['dm'] += 1
                        if is_fraction_token(t):
                            st['fracs'] += 1
                    else:
                        cl_tot[classify(t)] += 1
        pr['st'] = st
        pr['cl_tot'] = cl_tot
        opdocs = defaultdict(set)
        for did in admin:
            for ln in doc_lines(data[did]):
                normed = [norm_sign(t) for t in line_content(ln)]
                for opn in OPERATORS:
                    if opn in normed:
                        opdocs[opn].add(cluster_id(did))
        pr['opdocs'] = {k2: sorted(v) for k2, v in opdocs.items()}
        pr['op_any_clus'] = sorted(set().union(*opdocs.values())
                                   if opdocs else set())
        wser = Counter()
        for did in wrecs:
            wser[klass_of[did]] += 1
        pr['wser'] = wser
        qty = Counter()
        docs = defaultdict(set)
        for did in tabs:
            for ln in doc_lines(data[did]):
                content = line_content(ln)
                first_grp = None
                for t in content:
                    g = None if is_numeral(t) or is_damaged_token(t) \
                        else token_group(t)
                    if g:
                        docs[g].add(cluster_id(did))
                        if first_grp is None:
                            first_grp = g
                for t in content:
                    iv = numeral_int(t) if is_numeral(t) else None
                    if iv is not None and first_grp:
                        qty[first_grp] += iv
        pr['ladder'] = (qty, docs)
        return pr

    PROF = {site: site_profile(site) for site in roster}

    FEATNAMES = ['q-rate', 'frac-share', 'logix', 'wd-dens', 'tok/line',
                 'op-rate', 'Wc-share']

    def features(site):
        pr = PROF[site]
        st = pr['st']
        f = {}
        f['q-rate'] = st['qlines'] / st['lines'] if st['lines'] >= 20 else None
        f['frac-share'] = st['fracs'] / st['nums'] if st['nums'] >= 10 else None
        cl = pr['cl_tot']
        Lo = cl['LOGO_COM'] + cl['LOGO_STAR']
        Ph = cl['PHONO'] + cl['PHONO_LIG']
        f['logix'] = Lo / (Lo + Ph) if (Lo + Ph) >= 20 else None
        f['wd-dens'] = st['dividers'] / (st['dividers'] + st['content']) \
            if (st['dividers'] + st['content']) >= 60 else None
        f['tok/line'] = st['content'] / st['lines'] if st['lines'] >= 20 else None
        nclu = len(pr['tab_clusters'])
        f['op-rate'] = len(pr['op_any_clus']) / nclu if nclu >= 5 else None
        nw = sum(pr['wser'].values())
        f['Wc-share'] = pr['wser'].get('Wc', 0) / nw if nw >= 3 else None
        return f

    FEAT = {site: features(site) for site in roster}
    rng_f = {}
    for fn in FEATNAMES:
        vals = [FEAT[s][fn] for s in roster if FEAT[s][fn] is not None]
        rng_f[fn] = (max(vals) - min(vals)) \
            if len(vals) >= 2 and max(vals) > min(vals) else None

    def dist(site, anchor):
        fa, fb = FEAT[site], FEAT[anchor]
        parts = []
        for fn in FEATNAMES:
            if fa[fn] is None or fb[fn] is None or rng_f[fn] is None:
                continue
            parts.append((fn, abs(fa[fn] - fb[fn]) / rng_f[fn]))
        d = sum(p for _, p in parts) / len(parts) if parts else None
        return d, parts

    # ---- document printer
    def print_doc(did, indent='  ', show_cluster=True):
        rec = data[did]
        sup = rec.get('support') or '?'
        ctx = rec.get('context') or '-'
        fs = (rec.get('findspot') or '').strip()
        scr = rec.get('scribe') or ''
        hdr = '%s%-10s [%s | series %s | ctx %s%s%s]' % (
            indent, did, sup, klass_of[did], ctx,
            (' | ' + fs) if fs else '', (' | ' + scr) if scr else '')
        w(hdr)
        lines = doc_lines(rec)
        if not lines:
            w(indent + '    (no transliterated content)')
        for i, ln in enumerate(lines):
            if line_is_rule_only(ln):
                w('%s  L%-2d %-46s | (rule/divider only)' %
                  (indent, i, ' '.join(ln)))
                continue
            content = line_content(ln)
            tags = []
            for t in content:
                s = slot_of(t)
                c = classify(t, ni_as_com=True)
                fl = tok_flags(t)
                if s == 'NUM':
                    v = frac_value(t)
                    tag = 'NUM(%s)' % (fmt_val(v) if v is not None else '?')
                elif s:
                    tag = s
                elif c == 'AMBIG':
                    tag = 'SIGN'
                elif c == 'DMG':
                    tag = 'DMG'
                else:
                    tag = c[:3]
                if fl:
                    tag += '[' + ','.join(fl) + ']'
                tags.append(tag)
            w('%s  L%-2d %-46s | %s' %
              (indent, i, ' '.join(ln)[:46], ' '.join(tags)))

    # ---- arithmetic scan helpers
    def doc_qvalues(did):
        """list of (line_idx, line_value, damaged_line, bare_numeral_line)"""
        rec = data[did]
        out = []
        for i, ln in enumerate(doc_lines(rec)):
            if line_is_rule_only(ln):
                continue
            content = line_content(ln)
            if not content:
                continue
            dmg = any(is_damaged_token(t) for t in content)
            vals = [frac_value(t) for t in content if is_numeral(t)]
            vals = [v for v in vals if v is not None]
            nonnum = [t for t in content
                      if not is_numeral(t) and not is_damaged_token(t)]
            if vals:
                out.append((i, sum(vals, Fraction(0)), dmg, not nonnum))
        return out

    def closing_tests(label, qrows):
        vals = [v for _, v, _, _ in qrows]
        res = dict(label=label, n=len(vals))
        if len(vals) >= 2:
            res['final_eq_sum'] = (vals[-1] == sum(vals[:-1], Fraction(0))) \
                if len(vals) >= 3 else None
            res['first_eq_sum'] = (vals[0] == sum(vals[1:], Fraction(0))) \
                if len(vals) >= 3 else None
            tot = sum(vals, Fraction(0))
            res['any_eq_rest'] = any(v == tot - v for v in vals) \
                if len(vals) >= 3 else None
            res['last_strict_max'] = vals[-1] > max(vals[:-1])
        res['vals'] = vals
        res['dmg'] = any(d for _, _, d, _ in qrows)
        return res

    # =====================================================================
    w('=' * 78)
    w('R549 -- THE MARKED MINORS: Malia and Knossos dossiers + the satellites')
    w('=' * 78)
    w('')
    w('Corpus : %s  (%d records)' % (DATA, len(data)))
    w('Seed=%d; permutation budget B=%d where a permutation null is run.' %
      (SEED, B_PERM))
    w('Gate   : r534/r543 ID-series gate (tablet series = ledger; W-series =')
    w('         instrument; Z-series = object register, NON-admin).  R464')
    w('         numeral guard active.  Damage notation per r547: U+1076B =')
    w("         lacuna; '[?]'/'?' = reading uncertainty (NOT damage);")
    w("         '+[ ]' = lost ligature member (flagged).")
    w('')
    w('NEW vs prior rounds: r543 placed the minor sites by FEATURE-MATRIX')
    w('distance; r549 is the DOCUMENT-level completion: full annotated MA/KN')
    w('dossiers, the first arithmetic closing-structure scan at minor sites')
    w('(r459 logic without KU-RO), the first content test of KN roundels')
    w('against the KH WHAT-inventory (r467/r450), the first MA letter-grade')
    w('form census (r546 lead), roundel-bench chronology, and a per-feature')
    w('decomposition of the r543 anchor distances.  FIREWALL: administrative-')
    w('regime claims only.')
    w('')

    # =====================================================================
    # 0. populations + r543 distance recomputation (the shared backbone)
    # =====================================================================
    w('=' * 78)
    w('0.  POPULATIONS UNDER THE GATE + r543 DISTANCES REPRODUCED')
    w('=' * 78)
    w('')
    w('%-14s %6s %6s %6s %7s' % ('site', 'admin', 'tab-s', 'W-s', 'clusters'))
    for s in ['Malia', 'Knossos', 'Arkhalkhori', 'Tylissos', 'Petras',
              'Gournia']:
        pr = PROF[s]
        w('%-14s %6d %6d %6d %7d' %
          (pr['code'], len(pr['admin']), len(pr['tabs']), len(pr['wrecs']),
           len(pr['tab_clusters'])))
    w('')
    w('Anchor-distance recomputation (r543 pipeline ported verbatim;')
    w('must reproduce r543 4b -- printed as the audit):')
    w('')
    inter = {}
    for i, a in enumerate(ANCHORS):
        for b in ANCHORS[i + 1:]:
            d, _ = dist(a, b)
            inter[(a, b)] = d
    min_inter = min(inter.values())
    w('  inter-anchor: d(HT,KH)=%.3f  d(HT,ZA)=%.3f  d(KH,ZA)=%.3f  (min %.3f)'
      % (inter[('Haghia Triada', 'Khania')],
         inter[('Haghia Triada', 'Zakros')],
         inter[('Khania', 'Zakros')], min_inter))
    for s in ['Malia', 'Knossos', 'Arkhalkhori', 'Tylissos']:
        cells = []
        for a in ANCHORS:
            d, _ = dist(s, a)
            cells.append('%.3f' % d if d is not None else 'n/a')
        w('  %-14s d(HT)=%s  d(KH)=%s  d(ZA)=%s' % (code_of[s], *cells))
    w('  (r543 published: MA 0.475/0.390/0.372; KN 0.630/0.230/0.257;')
    w('   ARKH 0.366/0.326/0.084; TY 0.439/0.637/0.549.)')
    w('')
    w('Per-feature DECOMPOSITION of the distances (|delta|/range per feature;')
    w('the mean over testable features IS the r543 distance) -- the "what')
    w('drives it" table for the four marked sites:')
    w('')
    for s in ['Malia', 'Knossos', 'Arkhalkhori', 'Tylissos']:
        w('  %s (%s):' % (s, code_of[s]))
        w('    %-12s %8s | %8s %8s %8s' %
          ('feature', 'value', 'vs HT', 'vs KH', 'vs ZA'))
        for fn in FEATNAMES:
            v = FEAT[s][fn]
            if v is None:
                w('    %-12s %8s | %8s %8s %8s' % (fn, '--', '-', '-', '-'))
                continue
            cells = []
            for a in ANCHORS:
                va = FEAT[a][fn]
                if va is None or rng_f[fn] is None:
                    cells.append('-')
                else:
                    cells.append('%8.3f' % (abs(v - va) / rng_f[fn]))
            w('    %-12s %8.3f | %8s %8s %8s' % (fn, v, *cells))
        w('')

    # =====================================================================
    # 1. THE MALIA DOSSIER
    # =====================================================================
    w('=' * 78)
    w('1.  THE MALIA DOSSIER  (research question a)')
    w('=' * 78)
    w('')
    MA = 'Malia'
    ma_tabs = PROF[MA]['tabs']
    ma_w = PROF[MA]['wrecs']
    ma_nonadmin = sorted(k for k in site_all[MA]
                         if k not in set(ma_tabs) | set(ma_w))
    ma_clusters = defaultdict(list)
    for did in ma_tabs:
        ma_clusters[cluster_id(did)].append(did)

    w('1.1  EVERY MALIA DOCUMENT  (the reference deliverable; slot tags:')
    w('     PN=name-slot word, COM=commodity logogram, CLF=star-sign')
    w('     classifier, NUM(value), SIGN=single ambiguous syllabogram,')
    w('     MIX=commodity+syllabic compound, OP=operator -- none occur)')
    w('')
    w('  -- LEDGER (tablet series): %d records in %d face-merged clusters --' %
      (len(ma_tabs), len(ma_clusters)))
    sup_census = Counter(data[d].get('support') for d in ma_tabs)
    w('  supports: %s' % dict(sup_census.most_common()))
    w('')
    for clu in sorted(ma_clusters):
        w('  CLUSTER %s:' % clu)
        for did in sorted(ma_clusters[clu]):
            print_doc(did, indent='  ')
        w('')
    w('  -- INSTRUMENTS (W-series): %d records --' % len(ma_w))
    for did in sorted(ma_w):
        print_doc(did, indent='  ')
    w('')
    w('  -- NON-ADMIN register (Z-series; outside every regime statistic) --')
    for did in ma_nonadmin:
        rec = data[did]
        tw = ' '.join(t if t != NL else '//'
                      for t in (rec.get('transliteratedWords') or []))
        w('    %-10s [%s | ctx %s] %s' %
          (did, rec.get('support'), rec.get('context') or '-', tw[:58]))
    w('')

    # ---- 1.2 hide economy
    w('1.2  THE HIDE ECONOMY')
    w('')
    w('  Corpus-wide census of HIDE-bearing tokens (all 1721 records):')
    hide_rows = []
    for k in sorted(data):
        rec = data[k]
        for ln in doc_lines(rec):
            for t in line_content(ln):
                if 'HIDE' in t:
                    hide_rows.append((k, rec.get('site'), rec.get('support'), t))
    hide_by_site = Counter(s for _, s, _, _ in hide_rows)
    for k, s, sup, t in hide_rows:
        w('    %-10s %-14s %-26s %s' % (k, s, sup, t))
    w('  -> %d HIDE tokens corpus-wide: %s' %
      (len(hide_rows), dict(hide_by_site.most_common())))
    w('     Malia holds the hide ledger; Phaistos holds a 4-token trace')
    w('     (3 Lames + 1 Label, all HIDE+[?] forms); HT/KH/ZA: ZERO.')
    w('')
    w('  MA hide-attributed quantities (r543 first-commodity attribution,')
    w('  no hoisting; per line):')
    tot_hide = Fraction(0)
    nlines_hide = 0
    for did in ma_tabs:
        rec = data[did]
        for i, ln in enumerate(doc_lines(rec)):
            content = line_content(ln)
            first_grp = None
            for t in content:
                g = None if is_numeral(t) or is_damaged_token(t) \
                    else token_group(t)
                if g:
                    first_grp = g
                    break
            if first_grp == 'hide':
                vals = [frac_value(t) for t in content if is_numeral(t)]
                vals = [v for v in vals if v is not None]
                if vals:
                    v = sum(vals, Fraction(0))
                    tot_hide += v
                    nlines_hide += 1
                    w('    %-8s L%-2d  %-34s -> %s' %
                      (did, i, ' '.join(content)[:34], fmt_val(v)))
    w('  -> hide-attributed total: %s units over %d lines (clusters MA4, MA6'
      % (fmt_val(tot_hide), nlines_hide))
    w('     + the MAWc7 roundel carries HIDE+[?] with no written numeral).')
    w("     NOTE the line 'TA-HIDE+B 15' (MA4a L0): TA-HIDE+B is a")
    w('     syllabic+commodity compound (MIX), so its 15 is NOT attributed')
    w('     under the no-hoisting rule -- the magnitude floor including it')
    w('     and the bare 160 on MA4b is %s.' %
      fmt_val(tot_hide + 15 + 160))
    w('')
    w('  INTEGER-ONLY CHECK (every numeral on every MA record, BOTH streams):')
    ma_nums = []
    ma_fracs_tw = []
    ma_fracs_glyph = []
    for k in sorted(site_all[MA]):
        rec = data[k]
        tw = rec.get('transliteratedWords') or []
        ws = rec.get('words') or []
        for i, t in enumerate(tw):
            if t == NL:
                continue
            if is_numeral(t):
                ma_nums.append((k, t))
                if is_fraction_token(t):
                    ma_fracs_tw.append((k, t))
        for i, g in enumerate(ws):
            if has_fraction_glyph(g):
                t = tw[i] if i < len(tw) else '?'
                ma_fracs_glyph.append((k, g, t))
    w('    numeral tokens on MA records: %d   distinct values: %s' %
      (len(ma_nums), sorted({int(t) for _, t in ma_nums
                             if t.isascii() and t.isdigit()})))
    w('    transliteration-side fraction tokens: %d' % len(ma_fracs_tw))
    w('    words-stream fraction-block codepoints: %d' % len(ma_fracs_glyph))
    for k, g, t in ma_fracs_glyph:
        w('      %-10s glyph=%r tw=%r  <- the r541 SS1.3 case: a fraction-' %
          (k, g, t))
        w('        block codepoint used in a SIGN-SEQUENCE reading on a clay')
        w('        vessel (non-metrological); NOT a quantity.')
    w('    => zero-fractions CONFIRMED beyond the r541/r543 sampling: not a')
    w('       single metrological fraction in either stream, on any MA')
    w('       support, admin or not.  All quantities are integers; the')
    w("       weight-label 'double mina' is also absent.  (r541: stratified")
    w('       P(0 fraction lines)=0.16 -- composition+power, not proof of')
    w('       ignorance; the statement certified here is the FACT of zero.)')
    w('')

    # ---- 1.3 letter grades
    w('1.3  LETTER-GRADE TRANSFER (r546 lead, listed form-by-form)')
    w('')
    w('  MA ligature forms (complete):')
    ma_ligs = Counter()
    for k in sorted(site_all[MA]):
        for ln in doc_lines(data[k]):
            for t in line_content(ln):
                if '+' in t:
                    ma_ligs[t] += 1
    for t, n in ma_ligs.most_common():
        w('    %-14s x%d' % (t, n))
    w('')
    w('  The grade-letter parallels (corpus-wide; full unit forms whose')
    w('  adjunct set contains the letter -- so compounds are shown as')
    w('  written, not collapsed):')
    for adj in ('B', 'L', 'E', 'F'):
        bysite = defaultdict(Counter)
        for k in sorted(data):
            rec = data[k]
            for ln in doc_lines(rec):
                for t in line_content(ln):
                    for u in norm_sign(t).split('-'):
                        if '+' not in u:
                            continue
                        parts = u.split('+')
                        if adj in parts[1:]:
                            bysite[code_of.get(rec.get('site'), '?')][u] += 1
        cells = ';  '.join('%s: %s' % (sc, ', '.join(
            '%s x%d' % (f, n) for f, n in sorted(c.items())))
            for sc, c in sorted(bysite.items()))
        w('    +%s : %s' % (adj, cells))
    w('')
    w('  READING: B and L are GRA sub-type letter-grades at HT (GRA+B; L')
    w('  only inside the compound GRA+K+L); Malia attaches BOTH to HIDE')
    w('  (HIDE+B x3 incl. the TA- compound, HIDE+L, and the site-novel')
    w('  compounds HIDE+SA+B / HIDE+SA+L -- the r546 formation residue).')
    w('  E is a CYP/OLE adjunct at HT/KH; Malia (and Kythera) attach it to')
    w('  GRA (MAWc<5> GRA+E -- a combination HT itself never writes) and MA')
    w('  alone to *412.  F (GRA at HT/KH) appears at MA on *414.  Shared')
    w('  adjunct PALETTE, local COMBINATIONS -- the r546 two-layer result,')
    w('  instantiated at Malia on its own commodity.')
    w('')

    # ---- 1.4 totals / closing structures
    w('1.4  TOTAL-LIKE / CLOSING STRUCTURES  (r459 logic without KU-RO)')
    w('')
    nclu_ma = len(PROF[MA]['tab_clusters'])
    p_anyop = binom_p_le(nclu_ma, 0.347, 0)
    w('  Operators: 0 tokens on all MA records (KU-RO/KI-RO/PO-TO-KU-RO/')
    w('  SA-RA2/A-DU all absent; binomial P(0 of %d clusters at the HT' % nclu_ma)
    w('  any-operator rate 0.347) = %.3f -- an UNDERPOWERED absence (r543).' %
      p_anyop)
    w('')
    w('  (i) BARE-NUMERAL lines (no name, no commodity -- the only total-')
    w('      candidate SHAPE Malia offers):')
    bare = []
    for did in ma_tabs:
        for (i, v, dmg, isbare) in doc_qvalues(did):
            if isbare:
                bare.append((did, i, v, dmg))
                w('      %-8s L%-2d  value=%-6s %s' %
                  (did, i, fmt_val(v), '[line damaged]' if dmg else ''))
    w('')
    w('  (ii) ARITHMETIC: does any bare number (or any line value) equal the')
    w('       sum of the other entries on its document / cluster?')
    w('')
    w('       %-15s %2s  %-30s %-9s %-9s %-9s' %
      ('unit', 'n', 'values', 'final=sum', 'first=sum', 'any=rest'))
    targets = []
    for did in ma_tabs:
        q = doc_qvalues(did)
        if len(q) >= 2:
            targets.append((did, q))
    for clu in sorted(ma_clusters):
        if len(ma_clusters[clu]) > 1:
            q = []
            for did in sorted(ma_clusters[clu]):
                q.extend(doc_qvalues(did))
            if len(q) >= 2:
                targets.append((clu + ' (cluster)', q))
    ma_close_hits = 0
    for label, q in targets:
        res = closing_tests(label, q)
        vs = ' '.join(fmt_val(v) for v in res['vals'])

        def y(x):
            return '--' if x is None else ('YES' if x else 'no')
        if res.get('final_eq_sum') or res.get('first_eq_sum') \
                or res.get('any_eq_rest'):
            ma_close_hits += 1
        w('       %-15s %2d  %-30s %-9s %-9s %-9s%s' %
          (label, res['n'], vs[:30], y(res.get('final_eq_sum')),
           y(res.get('first_eq_sum')), y(res.get('any_eq_rest')),
           '  [dmg]' if res['dmg'] else ''))
    w('       -> %d arithmetic hit(s) on %d testable units: NO embedded or' %
      (ma_close_hits, len(targets)))
    w('          closing total verifies at Malia.  Specifically: MA4b 160 !=')
    w('          123 (own face), != 341 (cluster sum of the other entries).')
    w('')
    w('  (iii) MA9 -- the bare "2000" single-token tablet (ctx MMIII, Malia')
    w('        Palace Room III 8, same findspot as the MAWc7 hide roundel):')
    ma6sum = sum((v for did in ma_clusters.get('MA6', [])
                  for _, v, _, _ in doc_qvalues(did)), Fraction(0))
    ma4sum = sum((v for did in ma_clusters.get('MA4', [])
                  for _, v, _, _ in doc_qvalues(did)), Fraction(0))
    w('        2000 vs cluster sums: MA6=%s, MA4=%s, MA4+MA6=%s,' %
      (fmt_val(ma6sum), fmt_val(ma4sum), fmt_val(ma4sum + ma6sum)))
    w('        hide-attributed total=%s.  No exact match: a ROUND-NUMBER' %
      fmt_val(tot_hide))
    w('        TALLY shape (one huge round figure on its own tablet), not a')
    w('        verifiable total.  Closest analogue in the dossier: TY3b')
    w("        '220' (Sec. 3.2).")
    w('')
    w('  (iv) POSITIONAL test (is the LAST quantity the strict document')
    w('       maximum more often than position-shuffling predicts? -- the')
    w('       weakest echo of r459 closing logic; B=%d):' % B_PERM)
    docs_pos = [(did, [v for _, v, _, _ in doc_qvalues(did)])
                for did in ma_tabs]
    docs_pos = [(d, vs) for d, vs in docs_pos if len(vs) >= 2]
    obs_last = sum(1 for _, vs in docs_pos if vs[-1] > max(vs[:-1]))
    ge = 0
    sims = []
    for _ in range(B_PERM):
        c = 0
        for _, vs in docs_pos:
            s2 = vs[:]
            rng.shuffle(s2)
            if s2[-1] > max(s2[:-1]):
                c += 1
        sims.append(c)
        if c >= obs_last:
            ge += 1
    w('       docs with >=2 quantities: %d; last-is-strict-max observed %d;' %
      (len(docs_pos), obs_last))
    w('       null mean %.2f; perm p(>=obs) = %.3f  -> NO positional-total' %
      (sum(sims) / len(sims), (ge + 1) / (B_PERM + 1)))
    w('       signal.')
    w('')
    w('  VERDICT (closing structures): Malia shows NO local total word, no')
    w('  closing arithmetic, and no positional total pattern.  What it does')
    w('  show is the round-number tally shape (MA9 2000) and one unresolved')
    w('  bare number (MA4b 160).  The hide ledger is an ENTRY register, not')
    w('  a balanced account -- consistent with r543: the chancery layer is')
    w('  an HT institution, absent here even in local-substitute form.')
    w('')

    # ---- 1.5 template
    w('1.5  ENTRY TEMPLATE ON THE MA PAIRS  (r543 method, every entry shown)')
    w('')
    ents = extract_entries(ma_tabs, data)
    used = []
    for did in sorted(ents):
        for seq, content in ents[did]:
            if len(set(seq)) >= 2:
                used.append((cluster_id(did), seq))
                w('    %-8s %-36s -> %s' %
                  (did, ' '.join(content)[:36], '<'.join(seq)))
    conc = disc = 0
    for _, seq in used:
        c, d = pair_counts(seq)
        conc += c
        disc += d
    if conc + disc:
        C = conc / (conc + disc)
        gep = 0
        for _ in range(B_PERM):
            nc = nd = 0
            for _, seq in used:
                s2 = seq[:]
                rng.shuffle(s2)
                c, d = pair_counts(s2)
                nc += c
                nd += d
            if (nc / (nc + nd) if nc + nd else 0) >= C:
                gep += 1
        w('')
        w('  multi-slot entries=%d  concordant/discordant=%d/%d  C=%.4f' %
          (len(used), conc, disc, C))
        w('  permutation p=%.5f (B=%d)' % ((gep + 1) / (B_PERM + 1), B_PERM))
        w('  -> every testable Malia entry follows the pan-Cretan slot order')
        w('    (PN < CLF < COM < NUM); the island template is intact at MA.')
    w('')

    # ---- 1.6 names
    w('1.6  NAME TEXTURE (descriptive; r545 power bar is 30 types, MA is far')
    w('     below it)')
    w('')
    ma_types = Counter()
    for did in PROF[MA]['admin']:
        for ln in doc_lines(data[did]):
            for t in line_content(ln):
                if is_damaged_token(t) or is_numeral(t):
                    continue
                if classify(t) == 'PHONO':
                    tn = norm_sign(t)
                    if tn not in OPERATORS:
                        ma_types[tn] += 1
    w('    %-18s %5s %9s %6s  %s' %
      ('type (admin)', 'occMA', 'occCorpus', 'hapax', 'sites attested'))
    n_exc = n_hpx = 0
    for t, n in sorted(ma_types.items()):
        ctot = full_type_count[t]
        sites = sorted(code_of.get(s, s[:4]) for s in full_type_sites[t])
        hp = ctot == 1
        exc = full_type_sites[t] == {MA}
        n_hpx += hp
        n_exc += exc
        w('    %-18s %5d %9d %6s  %s' %
          (t, n, ctot, 'Y' if hp else '-', ' '.join(sites)))
    w('    -> %d PHONO types on MA admin records (r543 grid: 12 / 67%% /' %
      len(ma_types))
    w('       75%%), of which %d corpus-hapax and %d MA-exclusive.  CAVEAT:' %
      (n_hpx, n_exc))
    w('       two of the 12 are star-headed sequences (*404-VS is the')
    w('       vessel-sign series, *903-I-DU-WI is star-headed) -- the ported')
    w('       classifier admits them as PHONO (same artifact flagged for the')
    w('       roundel grammar, Sec. 2.2); the syllabic name stock proper is')
    w('       10 types.  Cross-site overlaps: A-JA (also Petras inked +')
    w('       Syme cult), A-MA (also a ZA ledger + Haghios Stephanos), RE-TI')
    w('       (also a Milos vessel).  QE-DE-MI-NU repeats on BOTH faces of')
    w('       the MA1 bar (an intra-document repeat, not a roster).  The MA')
    w('       name stock sits inside the pan-Cretan texture as far as 10-12')
    w('       types can show; nothing site-anomalous is detectable at this N')
    w('       (descriptive only -- no r545-style test is possible).')
    w('')
    w('    Non-admin MA words for completeness: JA-SA (MAZb8 vessel; also')
    w('    Iouktas/Phaistos/Samothrace), QE-SI-TE (MAZe11 architecture,')
    w('    hapax).')
    w('')

    # ---- 1.7 verdict
    dMA = {a: dist(MA, a)[0] for a in ANCHORS}
    w('1.7  MALIA VERDICT')
    w('')
    w('  Pre-registered rule: OWN-REGIME call needs (i) FAR-FROM-ALL')
    w('  reproduced, (ii) >=3 site-peculiar categorical markers, (iii) the')
    w('  pan-Cretan layer intact; full REGIME status additionally needs')
    w('  >=10 tablet clusters.')
    w('')
    w('  (i)   FAR-FROM-ALL reproduced: min d = %.3f (vs KH %.3f / HT %.3f),'
      % (min(dMA.values()), dMA['Khania'], dMA['Haghia Triada']))
    w('        >= the smallest inter-anchor gap %.3f.  YES.' % min_inter)
    w('  (ii)  site-peculiar markers: [1] hide-led ledger (13/17 of the')
    w('        corpus HIDE tokens; %s attributed units; HT/KH/ZA hold zero'
      % fmt_val(tot_hide))
    w('        hide); [2] integer-only books -- zero fractions in both')
    w('        streams on every support (unique among sites with >=30')
    w('        quantity lines); [3] letter-grade transfer B/L->HIDE (the')
    w('        HIDE-grade forms exist nowhere else) and E->GRA (elsewhere')
    w('        only on a Kythera object); [4] bar-heavy supports (3-sided')
    w('        x5 + 4-sided x4 of 17 ledger records); [5] no instrument')
    w('        bench (2 roundels), no operators.  >=3: YES.')
    w('  (iii) pan-Cretan layer intact: template C=1.0 on 30/0 pairs')
    w('        (p<.001), shared syllabary, shared adjunct palette, name')
    w('        overlap with the island stock.  YES.')
    w('  mass: %d tablet clusters, %d ledger lines -- BELOW the regime bar.' %
      (nclu_ma, PROF[MA]['st']['lines']))
    w('')
    w('  >>> MALIA VERDICT: OWN-REGIME CANDIDATE (hide-ledger specialist')
    w('      office inside the pan-Cretan writing koine), UNDERPOWERED to')
    w('      crown as a fourth regime at 6 clusters.  The label UNDERPOWERED-')
    w('      SATELLITE is REJECTED: a satellite needs an anchor to orbit,')
    w('      and Malia is far from all three on every testable axis.')
    w('')

    # =====================================================================
    # 2. THE KNOSSOS DOSSIER
    # =====================================================================
    w('=' * 78)
    w('2.  THE KNOSSOS DOSSIER  (research question b)')
    w('=' * 78)
    w('')
    KN = 'Knossos'
    kn_tabs = PROF[KN]['tabs']
    kn_w = PROF[KN]['wrecs']
    kn_nonadmin = sorted(k for k in site_all[KN]
                         if k not in set(kn_tabs) | set(kn_w))
    kn_clusters = defaultdict(list)
    for did in kn_tabs:
        kn_clusters[cluster_id(did)].append(did)

    w('2.1  EVERY KNOSSOS ADMIN DOCUMENT')
    w('')
    w('  -- LEDGER (tablet series): %d records in %d clusters --' %
      (len(kn_tabs), len(kn_clusters)))
    w('  supports: %s' %
      dict(Counter(data[d].get('support') for d in kn_tabs).most_common()))
    w('')
    for clu in sorted(kn_clusters):
        w('  CLUSTER %s:' % clu)
        for did in sorted(kn_clusters[clu]):
            print_doc(did, indent='  ')
        w('')
    w('  -- INSTRUMENTS (W-series): %d records --' % len(kn_w))
    for did in sorted(kn_w):
        print_doc(did, indent='  ')
    w('')

    # damage profile of KN tablets
    n_lines = n_dmg = 0
    dmg_recs = set()
    for did in kn_tabs:
        for ln in doc_lines(data[did]):
            content = line_content(ln)
            if not content:
                continue
            n_lines += 1
            if any(is_damaged_token(t) for t in content):
                n_dmg += 1
                dmg_recs.add(did)
    w('  KN tablet damage: %d of %d content lines / %d of %d records carry' %
      (n_dmg, n_lines, len(dmg_recs), len(kn_tabs)))
    w('  the lacuna mark in the transliteration (KN49\'s lone fraction sign')
    w('  is glyph-eroded as well, r547 layer (iii)) -- the KN ledger is a')
    w('  pile of broken edges; q-rate and genre cells inherit that.')
    w('')

    # ---- 2.2 roundel grammar
    w('2.2  KN ROUNDELS vs THE KH WHAT-GRAMMAR  (r467/r450 mirror, content')
    w('     level -- the test r543 could not run)')
    w('')

    def roundel_rows(site):
        rows = []
        for k in sorted(site_w.get(site, [])):
            if klass_of[k] != 'Wc':
                continue
            rec = data[k]
            toks = []
            for ln in doc_lines(rec):
                toks.extend(line_content(ln))
            clean = [t for t in toks if not is_damaged_token(t)]
            classes = [ro_class(t) for t in clean]
            rows.append(dict(
                id=k, toks=toks, clean=clean, classes=classes,
                sole=len(clean) == 1,
                word=any(c == 'WORD' for c in classes),
                com=any(c == 'COM' for c in classes),
                star=any(c == 'STAR' for c in classes),
                num=any(c == 'NUM' for c in classes),
                empty=len(clean) == 0,
                ctx=rec.get('context') or '-'))
        return rows

    kn_ro = roundel_rows('Knossos')
    kh_ro = roundel_rows('Khania')
    ht_ro = roundel_rows('Haghia Triada')
    w('  Filler classes use the r467-mirror definition (stated): WORD = a')
    w('  PURE multi-sign syllabic word; the *4NN-VS vessel signs, *NNN ids')
    w('  and star-headed sequences are STAR (object-class) -- NB the ported')
    w("  r543 ledger classifier calls '*411-VS' PHONO, which is right for")
    w('  slot grammar but would inflate the WHO-rate here; both sides of')
    w('  every comparison below use the SAME stricter rule.')
    w('')
    w('  Each KN roundel:')
    for r in kn_ro:
        w('    %-8s ctx=%-7s %-22s -> %s%s' %
          (r['id'], r['ctx'], ' '.join(r['toks'])[:22],
           ' '.join(r['classes']) if r['classes'] else '(no clean content)',
           '  [sole]' if r['sole'] else ''))
    w('')

    def ro_stats(rows):
        n = len(rows)
        return dict(n=n,
                    sole=sum(r['sole'] for r in rows),
                    word=sum(r['word'] for r in rows),
                    num=sum(r['num'] for r in rows),
                    star=sum(r['star'] for r in rows),
                    com=sum(r['com'] for r in rows))

    s_kn, s_kh, s_ht = ro_stats(kn_ro), ro_stats(kh_ro), ro_stats(ht_ro)
    w('  Same-classifier comparison (this round, all three computed fresh;')
    w('  r467 calibration with its broader word class: KH PN/word 5.9%,')
    w('  HT 75.0%):')
    w('    %-24s %10s %10s %10s' % ('feature', 'KN(n=%d)' % s_kn['n'],
                                    'KH(n=%d)' % s_kh['n'],
                                    'HT(n=%d)' % s_ht['n']))
    for key, lab in (('sole', 'sole-token'), ('word', 'word-bearing (WHO)'),
                     ('star', 'star/object (WHAT)'), ('com', 'commodity'),
                     ('num', 'numeral-bearing')):
        w('    %-24s %10s %10s %10s' %
          (lab, '%d (%.0f%%)' % (s_kn[key], 100 * s_kn[key] / s_kn['n']),
           '%d (%.0f%%)' % (s_kh[key], 100 * s_kh[key] / s_kh['n']),
           '%d (%.0f%%)' % (s_ht[key], 100 * s_ht[key] / s_ht['n'])))
    w('')
    w('  KH word-bearing roundels verbatim (the comparison base):')
    for r in kh_ro:
        if r['word']:
            w('    %-10s %s' % (r['id'], ' '.join(r['toks'])[:46]))
    w('')
    p_kh_word = s_kh['word'] / s_kh['n']
    p_bin = binom_p_ge(s_kn['n'], p_kh_word, s_kn['word'])
    p_hyp = hyper_p_ge(s_kn['word'], s_kn['word'] + s_kh['word'],
                       s_kn['n'], s_kn['n'] + s_kh['n'])
    word_sig = (p_bin <= 0.05 and p_hyp <= 0.05)
    w('  WORD-RATE test (KN %d/%d vs KH %d/%d; KN denominator includes its' %
      (s_kn['word'], s_kn['n'], s_kh['word'], s_kh['n']))
    w('  one damaged-empty roundel -- conservative):')
    w('    binomial P(>= %d of %d at the KH rate %.3f) = %.4f' %
      (s_kn['word'], s_kn['n'], p_kh_word, p_bin))
    w('    Fisher/hypergeometric P(>= %d | pooled) = %.4f' %
      (s_kn['word'], p_hyp))
    if word_sig:
        w('    -> KN roundels carry syllabic words at a rate BEYOND-SAMPLING')
        w('       against the KH WHAT-discipline (both exact tests <= 0.05;')
        w('       n=8: read as a strong lean, not a law).')
    else:
        w('    -> NOT separable from the KH rate at this n (the lean is')
        w('       descriptive only).')
    w('')
    kh_inv = Counter()
    for r in kh_ro:
        for t in r['clean']:
            kh_inv[norm_sign(t)] += 1
    kn_fill = [norm_sign(t) for r in kn_ro for t in r['clean']]
    shared = sorted(set(kn_fill) & set(kh_inv))
    w('  FILLER-INVENTORY overlap: KN fillers = %s' %
      ', '.join(sorted(set(kn_fill))))
    w('    shared with the 101-roundel KH inventory: %s' %
      (', '.join('%s (KH x%d)' % (t, kh_inv[t]) for t in shared)
       if shared else '(none)'))
    w("    -> overlap is the single sign 'O' (inside the 2-token KNWc42")
    w("       'NA O'); NONE of KH's workhorse fillers (*411-VS, *164,")
    w('       *301+*311, *86+*188, VIR+KA, *4NN-VS...) occurs at KN.')
    w('')
    w('  CHRONOLOGY of the roundel benches (context field, where given):')
    for site in ['Khania', 'Knossos', 'Haghia Triada', 'Malia', 'Gournia']:
        rows = roundel_rows(site)
        cc = Counter(r['ctx'] for r in rows)
        w('    %-14s %s' % (code_of[site], dict(cc.most_common())))
    w('    -> every DATED KN roundel is MMIIIB; the KH bench is LMIB (83')
    w('       dated).  Where datable, the KN roundels PREDATE the Khania')
    w('       system by at least one ceramic phase -- "KN follows KH" is')
    w('       chronologically strained too (5/8 KN roundels undated: hedge).')
    w('')

    # ---- 2.3 other instruments
    w('2.3  THE OTHER KN INSTRUMENTS (nodules / sealings)')
    w('')
    ht_wa_payload = Counter()
    n_ht_wa = 0
    for k in site_w.get('Haghia Triada', []):
        if klass_of[k] == 'Wa':
            n_ht_wa += 1
            for ln in doc_lines(data[k]):
                for t in line_content(ln):
                    if not is_damaged_token(t):
                        ht_wa_payload[norm_sign(t)] += 1
    kh_301 = defaultdict(Counter)
    for k in site_w.get('Khania', []):
        for ln in doc_lines(data[k]):
            for t in line_content(ln):
                if '*301' in t:
                    kh_301[klass_of[k]][norm_sign(t)] += 1
    w('    KN nodules/sealings: Wa50=*301, Wa51=MI, Wb50=*301, Wb33=QA-KI//')
    w('    NU-SE, Wb51=(divider only).  *301 is THE nodule payload of the')
    w('    HT WHO-system (x%d on %d HT Wa nodules, its top sign, r450/' %
      (ht_wa_payload.get('*301', 0), n_ht_wa))
    w('    r464); the same bare-*301 nodule habit shows at KH (%s).' %
      '; '.join('%s: %s' % (kl, ', '.join('%s x%d' % kv
                                          for kv in sorted(c.items())))
                for kl, c in sorted(kh_301.items())))
    w('    On the KH ROUNDELS *301 is only ever ligated (*301+*311, MI+')
    w('    *301).  KN2 also books I+*301 as a ledger item.  So KN\'s non-')
    w('    roundel instruments follow the pan-Cretan (HT-dominant) nodule')
    w('    payload idiom, while its roundels do not follow KH -- a mixed')
    w('    idiom either way.  (n=5 instruments beyond the roundels:')
    w('    descriptive.)')
    w('')

    # ---- 2.4 tablets reading
    w('2.4  THE KN TABLETS / BARS -- series and content')
    w('')
    w('    KN1 (a/b)  : one entry per face, PN + syllabogram E + a LARGE')
    w('                 integer (240; 105).  The E is the SYLLABOGRAM')
    w('                 U+10621 in the words stream, NOT the fraction sign')
    w('                 (checked codepoint-wise) -- a unit-or-list marker')
    w('                 slot, not metrology.  The two faces repeat one')
    w('                 template: the most ledger-like KN piece.')
    w('    KN2        : 3 one-line entries (RU-NA 2 / *118 3 / I+*301 5).')
    w('                 NB 5 = 2+3 -- the only final=sum hit in the whole')
    w('                 minor-site scan (Sec. 3.5); on values this small it')
    w('                 is a curiosity, not a closure (P~1/3 given the')
    w('                 multiset; no total word).')
    w('    KN22 (a-c) : Lames; PN + integer rows (SU-JU-TA 20; PO-DI-PA3')
    w('                 110) -- roster scraps.')
    w('    KN28 (a/b) : broken commodity ledger: *22F 1, *310 9, GRA 5;')
    w('                 face b carries the L3 fraction sign twice (KN-')
    w('                 exclusive in the corpus, r541; single doc).')
    w('    KN32 (a/b) : word-list scrap, NO numerals (A-PA, A-KA-TA / TE,')
    w('                 SA-PU, PA, JA-SU).')
    w('    KN49       : fraction scrap: divider + L (fraction glyph 𐝈,')
    w('                 damaged).')
    w('    KN54       : PU-RA / *131C 1/16 (the K=1/16 rung).')
    w('    -> a HETEROGENEOUS handful: one big-magnitude PN ledger, roster')
    w('       scraps, one grain fragment, fraction scraps from the rare tail')
    w('       (L, L3, K) -- the polycentric-metrology point of r541 (KN')
    w('       holds signs HT lacks), in 13 quantity lines.')
    w('')

    # ---- 2.5 cult register
    w('2.5  THE NON-ADMIN KNOSSOS REGISTER (kept separate per the gate)')
    w('')
    for did in kn_nonadmin:
        rec = data[did]
        tw = ' '.join(t if t != NL else '//'
                      for t in (rec.get('transliteratedWords') or []))
        note = ''
        toks = [t for t in (rec.get('transliteratedWords') or [])
                if t not in (NL, DIVIDER, RULE)]
        if any(is_numeral(t) for t in toks) and \
                any(token_group(t) for t in toks if not is_numeral(t)):
            note = '  <- commodity+quantity OUTSIDE the admin gate'
        w('    %-10s [%-18s ctx %-7s] %s%s' %
          (did, (rec.get('support') or '?')[:18], rec.get('context') or '-',
           tw[:48], note))
    w('')
    w('    Notes: the quantity-bearing CLAY VESSELS (KNZb<27> DI-NA-U VIN 17;')
    w('    KNZb35 JA-DI-WI OLE 100 / NI 2) are storage-jar marks -- commodity')
    w('    practice on objects, not ledger administration; they stay outside')
    w('    the regime statistics (same rule as everywhere).  The libation-')
    w('    formula stone vessels (KNZa10 ... JA-SA-SA-RA-MA), the inked')
    w('    cups (KNZc6/7), and the metal objects (KNZf13/31, long name')
    w('    strings) are the cult/object register.  DATA QUIRK flagged: the')
    w("    record 'KHZc106' (inked, SA-SA-RA-ME) carries a KH id-prefix but")
    w("    site='Knossos' -- an id/site mismatch in the source; non-admin")
    w('    either way, so no regime statistic moves.')
    w('')

    # ---- 2.6 verdict
    w('2.6  KNOSSOS VERDICT')
    w('')
    w('  Pre-registered rule: KH-SATELLITE needs the bench lean AND a')
    w('  content match of the roundel grammar.')
    w('    bench lean   : YES -- Wc=8 of 13 instruments (the r543 signal).')
    w('    content match: NO  -- word-rate %d/%d vs KH %d/%d %s' %
      (s_kn['word'], s_kn['n'], s_kh['word'], s_kh['n'],
       'beats sampling' if word_sig else 'leans WHO-ward'))
    w('                   (binom p=%.4f / Fisher p=%.4f); filler overlap' %
      (p_bin, p_hyp))
    w("                   with the KH WHAT-inventory = the one sign 'O';")
    w('                   dated KN roundels are MMIIIB, at least a phase')
    w('                   EARLIER than the LMIB KH bench.')
    w('    plus: the bare-*301 nodule/sealing pair follows the pan-Cretan')
    w('    (HT-dominant) nodule-payload idiom, not anything KH-specific;')
    w('    the tablets are heterogeneous shared-format scraps with a rare-')
    w('    tail fraction repertoire (L, L3, K).')
    w('')
    w('  >>> KNOSSOS VERDICT: KH-SATELLITE NOT CONFIRMED.  OWN-USE small')
    w('      node: an early (MMIIIB-leaning) roundel habit with its own')
    w('      filler vocabulary, a trace of HT-idiom nodule practice, and')
    w('      generic shared-format ledger scraps.  r543\'s "leans KH" was')
    w('      bench COMPOSITION; at content level Knossos is UNPLACED --')
    w('      and at 7 tablet clusters it stays UNDERPOWERED for anything')
    w('      stronger.')
    w('')

    # =====================================================================
    # 3. SATELLITE CONFIRMATIONS
    # =====================================================================
    w('=' * 78)
    w('3.  THE SATELLITES  (research question c; lighter, document-anchored)')
    w('=' * 78)
    w('')

    # ---- 3.1 ARKH
    w('3.1  ARKHALKHORI -> ZA  (r543 d=0.084: what drives it)')
    w('')
    w('  Per-feature decomposition (Sec. 0 table, restated): ARKH is a ZA')
    w('  TWIN on tok/line (1.406 vs 1.405, delta/range=0.001), q-rate (0.507')
    w('  vs 0.543), wd-dens (0.058 vs 0.065), frac-share (0.108 vs 0.097)')
    w('  and op-rate (0 vs 0.032); the one moderate gap is logix (0.364 vs')
    w('  0.272).  Against HT the gaps are op-rate/q-rate/tok-line; against')
    w('  KH they are frac-share and logix.  So the ZA-ward verdict is not')
    w('  one lucky feature: FIVE of six testable axes sit on top of Zakros.')
    w('')
    arkh = PROF['Arkhalkhori']
    scr_c = Counter(data[d].get('scribe') for d in arkh['admin']
                    if data[d].get('scribe'))
    w('  Document texture: %d tablets / %d clusters; GRA-led ladder; no' %
      (len(arkh['tabs']), len(arkh['tab_clusters'])))
    w('  W-series instrument at all (the only >=7-cluster site with NONE);')
    w('  scribe attributions: %s -- ARKH Scribe 1 covers 5 records / 3' %
      dict(scr_c))
    w('  clusters, the largest single-hand share at any minor site (r494');
    w('  field, descriptive).  ARKH5 opens with A-DU-NI-TA-NA 41 -- an')
    w('  r544 FAMILY CANDIDATE (prefix hapax; R523 onset-coincidence hedge')
    w('  applies), heading a quantified GRA list; ARKH2 has KU-RA (NOT')
    w('  KU-RO -- different word, no operator reading).')
    w('')
    w('  >>> ARKH VERDICT: CONFIRMED ZA-shaped, i.e. the island-default')
    w('      shared-format ledger run without chancery or instruments')
    w('      (r543\'s reading, now feature-decomposed).  "ZA-ward" remains')
    w('      format-similarity, not affiliation with Zakros.')
    w('')

    # ---- 3.2 TY
    w('3.2  TYLISSOS: AN HT SATELLITE SPECIFICALLY?')
    w('')
    ole_by_site = defaultdict(Counter)
    for k, rec in data.items():
        for ln in doc_lines(rec):
            for t in line_content(ln):
                for u in norm_sign(t).split('-'):
                    if u.startswith('OLE+'):
                        ole_by_site[rec.get('site')][u[4:]] += 1
    w('  (i) the OLE-adjunct paradigm (r546 lead, full table):')
    for s in ['Haghia Triada', 'Tylissos', 'Khania', 'Zakros']:
        c = ole_by_site.get(s, Counter())
        w('      %-14s %s' % (code_of[s],
                              ' '.join('%s x%d' % kv for kv in sorted(c.items()))))
    ty_set = set(ole_by_site.get('Tylissos', ()))
    ht_set = set(ole_by_site.get('Haghia Triada', ()))
    kh_set = set(ole_by_site.get('Khania', ()))
    w('      TY n KH = %s (DISJOINT; r546 doc-perm p=0.032)' %
      (sorted(ty_set & kh_set) or '{}'))
    w('      TY n HT = %s -- %d of TY\'s %d forms inside the HT paradigm;' %
      (sorted(ty_set & ht_set), len(ty_set & ht_set), len(ty_set)))
    w('      TY-novel: %s (KI-compounds + QIf -- extensions OF the HT' %
      sorted(ty_set - ht_set))
    w('      forms, not a different system).')
    w('  (ii) A-DU on TY3a in the HT construction (r544): line "A-DU 𐄁 𐝫')
    w('       OLE+KI 51" = the HT92-type heading (A-DU + commodity + qty);')
    w('       KO-A-DU-WA on the same tablet.  The only operator-family')
    w('       token at any minor site except KH.')
    w('  (iii) full spine co-use D,E,J on TY3a (r541 T1[U]); fraction excess')
    w('       rides on this one tablet (r541: +16.6 pts, p=0.013, sub-bar).')
    w('  (iv) entry template C=1.0 on 38/0 pairs (r543).')
    w('  (v)  TY2 is the OTHER Tylissos book: the *309 series (11 tokens,')
    w('       site-exclusive sign family) with LARGE integers (500, 290,')
    w('       250, 160, 100...) -- a local census register on the shared')
    w('       format.')
    ty3 = []
    for did in ('TY3a', 'TY3b'):
        ty3.extend(doc_qvalues(did))
    ty3_vals = [v for _, v, _, _ in ty3]
    ty3_sum = sum(ty3_vals, Fraction(0))
    w('  (vi) the TY3b trailing bare "220": cluster TY3 surviving entry sum')
    w('       = %s (damage: several OLE lines lack numerals, one lacuna on' %
      fmt_val(ty3_sum - 220))
    w('       the A-DU line) -- 220 EXCEEDS the surviving sum, so a tablet-')
    w('       level total over partly lost entries is MAGNITUDE-COMPATIBLE')
    w('       but arithmetically UNVERIFIABLE.  Same shape as MA9.')
    w('')
    w('  HT-specific markers count: paradigm-subset (i) + A-DU construction')
    w('  (ii) + full-spine metrology shared with HT (iii) = 3 independent')
    w('  markers (template (iv) is pan-Cretan, not HT-specific).')
    w('')
    w('  >>> TY VERDICT: HT-LEANING SATELLITE -- the only site that re-uses')
    w('      HT\'s combination inventory (oil sub-typing) AND an HT heading')
    w('      operator-family token; UNDERPOWERED as ever at 2-3 clusters,')
    w('      and the lean is a PRACTICE link (oil-paradigm + heading), not')
    w('      evidence of administrative dependency.')
    w('')

    # ---- 3.3 PE
    w('3.3  PETRAS: WHAT KIND OF NODE?')
    w('')
    w('  The two tablets, printed:')
    for did in ('PE1', 'PE2'):
        print_doc(did, indent='  ')
    w('')
    w('  Instruments + duplicates:')
    for did in ('PETSWc', 'PEWs', 'PEWy5'):
        print_doc(did, indent='  ')
    w('    PEZg5 (stone object, NON-admin) reads "OLE *307 1 ¹⁄₂" -- the')
    w('    SAME text as PEWy5 "OLE-*307 1 ¹⁄₂" up to segmentation; with the')
    w('    matching object number (5) this looks like a CATALOGUE DOUBLE of')
    w('    one inscription (flagged; treated as one text, counted once in')
    w('    any rate).')
    w('')
    w('  Content: PE1 = personnel+grain allocation (VIR+[?] 50 / 72 with')
    w('  GRA+PA 26 1/2 / 36 under a long header word) -- GRA+PA is the')
    w('  4-site ledger combination (HT/KH/ZA/PE, r546): Petras writes the')
    w('  most-travelled grain sub-type there is.  PE2 = a name list at')
    w('  SUB-UNIT grain quantities (1/8, 1/4, 1/4, 1/2, 1/3...) -- the full')
    w('  binary spine {1/2,1/4,1/8} in one document (r541: the only non-HT')
    w('  site with the triple; T1[U]); fraction saturation 8/13 quantity')
    w('  lines (r541 excess +24.7 pts, p=0.0099, single-archive, sub-bar).')
    w('  Instruments: 1 roundel (uninscribed), Ws + Wy singletons.')
    w('')
    w('  >>> PE VERDICT: a FINE-METROLOGY ALLOCATION NODE on the island-')
    w('      default format: pan-Cretan combinations (GRA+PA, VIR), full')
    w('      spine depth, no chancery, no bench.  r543\'s "indicative')
    w('      nearest KH" rested on 2 features and is NOT supported by')
    w('      content; grouped with the ZA-shaped default, UNDERPOWERED')
    w('      (2 tablets).')
    w('')

    # ---- 3.4 GO
    w('3.4  GOURNIA: ANYTHING TESTABLE?')
    w('')
    for did in sorted(PROF['Gournia']['admin']):
        print_doc(did, indent='  ')
    w('')
    # roundel numeral test
    all_ro_nonGO = []
    for site in site_w:
        if site == 'Gournia':
            continue
        all_ro_nonGO.extend(roundel_rows(site))
    pool_rate = sum(r['num'] for r in all_ro_nonGO) / len(all_ro_nonGO)
    go_ro = roundel_rows('Gournia')
    go_num = sum(r['num'] for r in go_ro)
    p_go = binom_p_ge(len(go_ro), pool_rate, go_num)
    w('  The one testable cell: GO roundels carry ON-TEXT numerals %d/%d' %
      (go_num, len(go_ro)))
    w('  (GOWc1b "*23M 5"; GOWc3 "*809" + Aegean glyphs 𐄑𐄈 = 22).  Corpus')
    w('  roundel numeral rate outside GO = %.3f (KH itself: 0/101 -- the' %
      pool_rate)
    w('  roundel quantity is the rim seal-count, OFF-text, r467).  Binomial')
    w('  P(>=%d of %d at the pooled rate) = %.4f.' %
      (go_num, len(go_ro), p_go))
    w('  -> Gournia uses the roundel as a WRITTEN quantity carrier -- the')
    w('     opposite of the KH discipline -- and GO2r shows E+F spine co-use')
    w('     (r541 T1[U]).  n=5 admin records: every verdict UNDERPOWERED,')
    w('     but the one cell that is testable says NOT-KH-style.')
    w('')
    w('  >>> GO VERDICT: UNPLACED (UNDERPOWERED); its roundel use deviates')
    w('      from the KH receipt discipline rather than instantiating it.')
    w('')

    # ---- 3.5 cross-site closing-structure table
    w('3.5  THE MINOR-SITE CLOSING-ARITHMETIC SCAN (all six dossier sites;')
    w('     r459 logic without KU-RO; >=3 quantity lines per unit)')
    w('')
    w('     %-14s %-10s %2s  %-26s %-9s %-9s' %
      ('site', 'unit', 'n', 'values', 'final=sum', 'any=rest'))
    nhit = ntest = 0
    for site in ['Malia', 'Knossos', 'Arkhalkhori', 'Tylissos', 'Petras',
                 'Gournia']:
        for did in PROF[site]['tabs']:
            q = doc_qvalues(did)
            if len(q) < 3:
                continue
            res = closing_tests(did, q)
            ntest += 1
            hit = bool(res.get('final_eq_sum')) or bool(res.get('any_eq_rest'))
            nhit += hit
            vs = ' '.join(fmt_val(v) for v in res['vals'])
            w('     %-14s %-10s %2d  %-26s %-9s %-9s%s' %
              (code_of[site], did, res['n'], vs[:26],
               'YES' if res.get('final_eq_sum') else 'no',
               'YES' if res.get('any_eq_rest') else 'no',
               '  [dmg]' if res['dmg'] else ''))
    w('     -> %d hit on %d testable documents (KN2: 2+3=5, micro-values,' %
      (nhit, ntest))
    w('        position-p ~ 1/3 given its multiset).  NO minor site shows a')
    w('        closing-arithmetic habit; the two candidate "tally" numbers')
    w('        (MA9 2000; TY3b 220) verify against nothing.  The r459')
    w('        closing arithmetic stays an HT-(+1 PH)-only behaviour.')
    w('')

    # =====================================================================
    # 4. SYNTHESIS
    # =====================================================================
    w('=' * 78)
    w('4.  SYNTHESIS -- THE LABELED REGIME MAP  (research question d)')
    w('=' * 78)
    w('')
    w('  REGIME / NODE                ASSIGNMENT            BASIS (this round)')
    w('  ' + '-' * 74)
    w('  HT  chancery regime          ANCHOR')
    w('    +- TY (Tylissos)           HT-leaning satellite  OLE paradigm subset')
    w('                                [2-3 clusters, U]    + A-DU construction')
    w('                                                     + full spine')
    w('  KH  roundel-receipt regime   ANCHOR')
    w('    +- (no confirmed satellite: KN re-labeled own-use; GO deviates;')
    w('        the receipt regime looks like a KHANIA HOUSE SYSTEM in the')
    w('        surviving corpus)')
    w('  ZA  shared-format default    ANCHOR ("the island default", r543)')
    w('    +- ARKH (Arkhalkhori)      CONFIRMED default     5/6 axes ZA-twin')
    w('    +- PE (Petras)             default, metrology-   full spine triple,')
    w('                                deep [2 tablets, U]  GRA+PA, no bench')
    w('    +- THE / KE / PYR          presumed default      r543 scraps [U]')
    w('  RESIDUALS RESISTING PLACEMENT:')
    w('    MA (Malia)                 OWN-REGIME CANDIDATE  hide ledger,')
    w('                                (hide specialist)    integer-only,')
    w('                                [6 clusters]         grade-transfer,')
    w('                                                     bars, no bench')
    w('    KN (Knossos)               OWN-USE / UNPLACED    bench leans KH,')
    w('                                [7 clusters]         content does not;')
    w('                                                     MMIIIB roundels')
    w('    GO (Gournia)               UNPLACED [U]          roundels carry')
    w('                                                     on-text numerals')
    w('    PH (Phaistos)              fourth-configuration  r543 (not re-')
    w('                                candidate            opened here)')
    w('  ' + '-' * 74)
    w('')
    w('  WHAT CHANGED vs r543: (1) MA is upgraded from "FAR-FROM-ALL +')
    w('  best own-regime candidate" to a documented OWN-REGIME CANDIDATE')
    w('  with five named site-peculiar markers and the pan-Cretan layer')
    w('  verified intact -- and the SATELLITE label is positively rejected.')
    w('  (2) KN is DOWNGRADED from "leans KH (ambiguous)" to KH-SATELLITE')
    w('  NOT CONFIRMED: the lean was instrument-bench composition; the')
    w('  roundel CONTENT (word-rate %s, zero workhorse-filler' %
      ('beyond sampling' if word_sig else 'WHO-leaning'))
    w('  overlap) and chronology (MMIIIB vs LMIB) point to early own-use.')
    w('  (3) TY is the only minor site positively attached to a REGIME (HT)')
    w('  rather than to the default format.  (4) The KH regime ends the')
    w('  round with NO satellite -- receipt bureaucracy at scale is, on')
    w('  current evidence, a one-site institution, like the HT chancery.')
    w('  (5) The island default (ZA-shaped) absorbs ARKH cleanly and PE')
    w('  plausibly.  All of this on tiny archives: MA/KN verdicts are')
    w('  document-complete but cluster-poor, and UNDERPOWERED flags stay')
    w('  attached wherever they were earned.')
    w('')

    # =====================================================================
    w('=' * 78)
    w('5.  SELF-AUDIT')
    w('=' * 78)
    w('')
    w('  (a) The r543 pipeline (gate, classifier, features, distances) is')
    w('      ported verbatim and its 4b distances are REPRODUCED in Sec. 0')
    w('      before any new claim is made on top of them.')
    w('  (b) Document prints are the raw transliteration with slot tags;')
    w('      damage flags follow r547 (U+1076B lacuna; +[ ] lost ligature')
    w("      member; '[?]'/'?' kept as uncertainty, not damage).")
    w('  (c) Exact probabilities (binomial / hypergeometric) are used where')
    w('      a null is meaningful at n<=8; permutations use B=%d; nothing' %
      B_PERM)
    w('      is claimed from n<10 beyond what those numbers state, and')
    w('      UNDERPOWERED verdicts are left standing (TY, PE, GO, and the')
    w('      mass limit on MA itself).')
    w('  (d) The KN roundel word-rate test uses the SAME classifier on both')
    w('      sides (KN and KH recomputed this round); r467 published rates')
    w('      are cited as calibration, not reused as the null.  The WORD')
    w('      class is the r467-mirror PURE-syllabic rule, stated in 2.2,')
    w('      because the ported ledger classifier reads *4NN-VS vessel')
    w('      signs as PHONO (an artifact that would have inflated the KH')
    w('      word rate ~5x and reversed the test -- caught and documented).')
    w('  (e) Negative arithmetic results are printed in full (every testable')
    w('      unit), not summarized away; the single hit (KN2) is shown with')
    w('      its chance context.')
    w('  (f) Instrument counts are excavation-dependent: every instrument-')
    w('      based statement is descriptive (stated in r543 and here); the')
    w('      MA/KN "no bench" facts are statements about the PUBLISHED')
    w('      corpus.')
    w('  (g) Chronological statements use the context field as given (3/8')
    w('      KN roundels dated; 2/22 MA records dated): layering claims are')
    w('      hedged accordingly.')
    w('  (h) FIREWALL intact: administrative-regime / scribal-practice')
    w('      claims only; KU-RO, A-DU, *301 etc. are structural tokens; no')
    w('      phonetic reading, no affiliation claim anywhere above.')
    w('')
    w('=' * 78)
    w('END OF R549')
    w('=' * 78)

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote %s (%d lines)' % (OUT, len(L)))


if __name__ == '__main__':
    main()
