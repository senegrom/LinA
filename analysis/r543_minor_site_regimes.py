# -*- coding: utf-8 -*-
"""
R543 -- THE MINOR-SITE REGIME MATRIX
=====================================
Completing the administrative-regime partition beyond HT, Khania and Zakros.

The programme's organising picture (r529/r533/r534/r541): a PAN-CRETAN layer
(syllabary, entry template, orthography, metrology) over SITE-LOCAL accounting
regimes (HT chancery with operators; KH roundel-receipt regime; ZA third
regime: shared format over its own wine-led economy, no chancery).  The minor
sites (Phaistos, Malia, Tylissos, Petras, Gournia, Palaikastro, Knossos,
Arkhalkhori, Thera, Pyrgos, ...) have never been systematically placed in
this typology: R482 profiled sites PRE-correction (support-gated, so the ZA
ledger was invisible and any similar mistag elsewhere would be too); R529
aggregated them as 'non-HT'.

THIS ROUND (new):
 (a) the corrected ID-SERIES gate (r534's Zakros logic) applied to EVERY
     site, with a corpus-wide support-mistag audit;
 (b) a SITE x FEATURE matrix over every site with >=3 admin documents:
     volume / lines / quantity lines; entry-template C (>=10 pairs);
     operator presence with r534-style binomial sampling-expectation
     P-values at HT doc-rates; sealing instruments by ID-series letter;
     fraction usage + r541 system tier (IMPORTED, not recomputed);
     commodity top-2 by attributed quantity; logography lean (simplified
     r530 rules); hapax share;
 (c) the first cross-site HAND-CROSSING check on the scribe field
     (r494 never tested whether any attributed hand spans sites);
 (d) regime clustering: HT-like / KH-like / ZA-like / own-regime /
     UNDERPOWERED, by simple feature distance plus the sampling nulls.

GUARDS
  - R464 numeral guard: tokens with ASCII letters or '*' are NEVER numerals
    (PA3 / RA2 / *NNN are sign names; subscript digits are sign indices);
    'double mina' special-cased as a weight numeral.
  - All permutation/bootstrap units are PHYSICAL documents (face-merged
    clusters), never faces.
  - FIREWALL: administrative-regime claims only; no affiliation claims, no
    phonetic readings (KU-RO etc. are structural tokens, programme convention).

Stdlib only.  Seed=543.
Writes: E:/OneDrive/Coding/LinA/analysis/r543_minor_site_regimes_results.txt
"""

import json
import math
import random
import re
from collections import Counter, defaultdict

SEED = 543
B_PERM = 3000      # template slot-permutation null
B_BOOT = 1000      # cluster bootstrap CIs

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT = 'E:/OneDrive/Coding/LinA/analysis/r543_minor_site_regimes_results.txt'

DIVIDER = '\U00010101'   # word divider dot
DAMAGE = '\U0001076B'    # damage / lacuna siglum
RULE = '—'               # em-dash section rule
NL = '\n'

SUPERS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUBS = '₀₁₂₃₄₅₆₇₈₉'
FRACSLASH = '⁄'
SUP2INT = {c: i for i, c in enumerate(SUPERS)}
SUB2INT = {c: i for i, c in enumerate(SUBS)}

OPERATORS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO', 'SA-RA2', 'A-DU')
TOTAL_OPS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO')
HEADER_OPS = ('SA-RA2', 'A-DU')

# commodity logogram lexicon (r534's, EXTENDED by the 'hide' rung so the
# Malia MA4/MA6 leather ledgers are visible -- stated extension; the 8-rung
# r529/r534 ladder is unchanged underneath).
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
    ('hide', ('HIDE',)),          # r543 extension (MA leather ledgers)
):
    for _n in _names:
        GROUP_OF[_n] = _g
GROUPS9 = ['grain', 'oil', 'wine', 'figs', 'olives', 'aromatics',
           'livestock', 'textile', 'hide']

STAR_COMP_RE = re.compile(r'^\*\d+[A-Za-z]{0,2}$')
SYLL_COMP_RE = re.compile(r'^[A-Z]{1,3}[23]?$')
SUBNORM = str.maketrans({'₂': '2', '₃': '3'})


def norm_sign(tok):
    return tok.translate(SUBNORM)


def is_numeral(tok):
    """R464-guarded numeral test on the RAW token."""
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
        elif 0x10107 <= o <= 0x10133:            # Aegean numbers
            has_core = True
        elif 0x10740 <= o <= 0x1075F:            # Linear A fraction signs
            has_core = True
        elif c == '|':                            # tally strokes (PH25b)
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
    """Simplified R530 classifier (verbatim r534).  NUM / LOGO_COM /
    LOGO_STAR / PHONO / PHONO_LIG / MIXED / AMBIG / DMG / OTHER."""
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
    """clean content entries as collapsed slot sequences (r534 RAW read)."""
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
            ents.append(seq)
        res[did] = dict(entries=ents)
    return res


def template_C(entry_map, rng, nperm=B_PERM, nboot=B_BOOT):
    used = []
    for did, d in entry_map.items():
        for seq in d['entries']:
            if len(set(seq)) >= 2:
                used.append((cluster_id(did), seq))
    if not used:
        return None
    conc = disc = 0
    for _, seq in used:
        c, d = pair_counts(seq)
        conc += c
        disc += d
    pairs = conc + disc
    if pairs == 0:
        return None
    C = conc / pairs
    ge = 0
    seqs = [seq for _, seq in used]
    for _ in range(nperm):
        nc = nd = 0
        for seq in seqs:
            s2 = seq[:]
            rng.shuffle(s2)
            c, d = pair_counts(s2)
            nc += c
            nd += d
        if (nc / (nc + nd) if nc + nd else 0) >= C:
            ge += 1
    p = (ge + 1) / (nperm + 1)
    byclu = defaultdict(list)
    for clu, seq in used:
        byclu[clu].append(seq)
    clus = sorted(byclu)
    boots = []
    for _ in range(nboot):
        bc = bd = 0
        for _k in range(len(clus)):
            cl = clus[rng.randrange(len(clus))]
            for seq in byclu[cl]:
                c, d = pair_counts(seq)
                bc += c
                bd += d
        if bc + bd:
            boots.append(bc / (bc + bd))
    boots.sort()
    lo = boots[int(0.025 * len(boots))] if boots else float('nan')
    hi = boots[min(int(0.975 * len(boots)), len(boots) - 1)] if boots else float('nan')
    return dict(C=C, conc=conc, disc=disc, pairs=pairs, entries=len(used),
                tablets=len(clus), p=p, ci=(lo, hi))


def boot_ci_ratio(pairs_list, rng, B=B_BOOT):
    if not pairs_list:
        return (float('nan'), float('nan'))
    vals = []
    n = len(pairs_list)
    for _ in range(B):
        s = [pairs_list[rng.randrange(n)] for _ in range(n)]
        den = sum(b for _, b in s)
        if den:
            vals.append(sum(a for a, _ in s) / den)
    vals.sort()
    if not vals:
        return (float('nan'), float('nan'))
    return (vals[int(0.025 * len(vals))],
            vals[min(int(0.975 * len(vals)), len(vals) - 1)])


def binom_p_le(n, rate, obs):
    """P(X <= obs) under Binomial(n, rate)."""
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(min(obs, n) + 1))


# ----------------------------------------------------------------------------
# ID parsing (the generalized r534 gate)
# ----------------------------------------------------------------------------

ID_RE = re.compile(
    r'^(?P<pre>[A-Z]+?(?:\(\?\))?)'
    r'(?P<series>W[a-z]|Z[a-z]|fr\.|tab\.)?'
    r'(?P<num>\d+)'
    r'(?P<face>[A-Za-z0-9.+]*)$')

TAB_SUPPORTS = {'Tablet', 'Lames (short thin tablet)', '3-sided bar',
                '4-sided bar'}
W_SUPPORTS = {'Nodule', 'Roundel', 'Sealing'}

W_NAMES = {'a': 'Wa nodule', 'b': 'Wb sealing', 'c': 'Wc roundel',
           'd': 'Wd', 'e': 'We flat-based nodule', 'g': 'Wg', 'y': 'Wy'}


def parse_id(key):
    m = ID_RE.match(key)
    if not m:
        return None
    pre = m.group('pre').replace('(?)', '')
    ser = m.group('series')
    if ser is None or ser in ('fr.', 'tab.'):
        klass = 'TAB'
        sname = 'tablet' if ser is None else 'tablet(%s)' % ser
    elif ser.startswith('W'):
        klass = 'W' + ser[1]
        sname = W_NAMES.get(ser[1], ser)
    else:
        klass = 'Z' + ser[1]
        sname = ser
    return dict(pre=pre, series=ser, klass=klass, sname=sname,
                num=int(m.group('num')), face=m.group('face'))


# r541 SECTION 4.3 SYSTEM-ATTESTATION TIERS, imported verbatim (per round
# brief: read r541's per-site results and IMPORT its tiers, do not recompute).
# T1+ = priced additive ligature; T1 = spine co-use within a document;
# T2 = signs present, system unattested; T3 = quantity lines but no fraction
# signs at all; [U] = r541 flagged the tier call UNDERPOWERED.
R541_TIERS = {
    'Haghia Triada': ('T1+', 'priced ligatures; 16/84 spine-pair docs'),
    'Khania':        ('T1+', 'priced 13/20 ligature KH91; F=1/8 absent beyond sampling'),
    'Phaistos':      ('T2',  '16 frac docs, 0 spine pairs; doubling-compound lean (E+E/J+J/L+L beyond sampling)'),
    'Zakros':        ('T1',  'spine co-use 2/10 frac docs; doubling lean w/ PH'),
    'Petras':        ('T1[U]', 'full 1/2+1/4+1/8 triple on PE2'),
    'Tylissos':      ('T1[U]', 'spine co-use on TY3a only'),
    'Arkhalkhori':   ('T2[U]', '3 frac docs, no co-use'),
    'Knossos':       ('T2[U]', '3 frac docs, no co-use'),
    'Gournia':       ('T1[U]', 'E+F co-use on GO2r'),
    'Kea':           ('T2[U]', '1 frac doc'),
    'Palaikastro':   ('T2[U]', '1 frac doc'),
    'Pyrgos':        ('T2[U]', '1 frac doc (Lames)'),
    'Samothrace':    ('T2[U]', '1 frac doc (nodule)'),
    'Malia':         ('T3',  '0 fraction signs on 31 quantity lines'),
}


def main():
    rng = random.Random(SEED)
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    L = []
    w = L.append

    w('=' * 78)
    w('R543 -- THE MINOR-SITE REGIME MATRIX')
    w('       completing the administrative-regime partition beyond HT / KH / ZA')
    w('=' * 78)
    w('')
    w('Corpus : %s  (%d records)' % (DATA, len(data)))
    w('Seed=%d; template permutation B=%d; cluster bootstrap B=%d.' %
      (SEED, B_PERM, B_BOOT))
    w('R464 NUMERAL GUARD active in every numeral parse (ASCII letters and')
    w("'*' tokens and subscript digits are sign names, never numerals).")
    w('')
    w('NEW vs prior rounds: R482 profiled sites under the (support-gated) pre-')
    w('correction populations; R529 found the ZA mistag but pooled non-HT;')
    w('R534 profiled ZA alone; R541 mapped fraction tiers; R494 counted hands')
    w('per site but never tested CROSS-SITE hands.  R543 is (i) the corpus-')
    w('wide ID-series mistag audit (the Zakros check at every site), (ii) the')
    w('first systematic SITE x FEATURE regime matrix over all sites with >=3')
    w('admin documents, (iii) the first hand-crossing test, and (iv) the first')
    w('explicit regime-count clustering (HT-like / KH-like / ZA-like / own /')
    w('UNDERPOWERED).  FIREWALL: administrative-regime claims only; no')
    w('affiliation, no phonetic readings (KU-RO etc. are structural tokens).')
    w('')

    # =====================================================================
    # 0. ID-SERIES PARSE + CORPUS-WIDE MISTAG AUDIT
    # =====================================================================
    w('=' * 78)
    w('0.  THE CORRECTED GATE, GENERALIZED -- ID-SERIES AUDIT OF ALL %d RECORDS'
      % len(data))
    w('=' * 78)
    w('')
    w('Gate rule (r534, applied corpus-wide): the GORILA-style inscription ID')
    w('(dict key) carries the document series.  <SITE><number>[face] = page-')
    w('tablet/bar/lame LEDGER series; <SITE>W<x><number> = sealing instrument')
    w('(Wa hanging nodule / Wb sealing / Wc roundel / We flat-based ...);')
    w('<SITE>Z<x><number> = object/vessel series (Za stone vessel, Zb clay')
    w('vessel, Zc inked, Zd graffito, Ze architecture, Zf metal, Zg stone ...).')
    w('ADMIN = tablet-series + W-series.  The support field is DIAGNOSED')
    w('against the series, never used as the gate.')
    w('')

    def fallback_class(key, rec):
        """series for IDs the strict regex cannot parse (editorial sigla:
        angle brackets, '?', '(bis)', no number...).  W/Z series letters are
        still read off the id; series-less ids are OTHER (excluded), listed."""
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

    parsed = {}
    unparsed = []
    for key, rec in data.items():
        p = parse_id(key)
        if p is None:
            unparsed.append(key)
        else:
            parsed[key] = p

    nmdiff = [k for k in data if data[k].get('name') and data[k]['name'] != k]
    w('key == rec["name"] mismatches corpus-wide: %d' % len(nmdiff))
    w('IDs parsed by the strict series regex: %d / %d.' % (len(parsed), len(data)))
    w('Editorial-siglum IDs (angle brackets / "?" / "(bis)" / no number),')
    w('series read by fallback from the embedded W/Z letter:')
    if unparsed:
        for k in sorted(unparsed):
            w('    %-14s site=%-18s support=%-22r -> %s' %
              (k, data[k].get('site', '?'), data[k].get('support'),
               fallback_class(k, data[k])))
    else:
        w('    (none)')
    w("    ('OTHER' = no series letter and no number: excluded from every")
    w('     population -- the lone case is the KNsceau seal-stone record,')
    w("     support-tagged 'Tablet', which is neither ledger nor instrument.)")
    w('')

    # unified class map (strict parse, else fallback)
    klass_of = {}
    for key, rec in data.items():
        p = parsed.get(key)
        klass_of[key] = p['klass'] if p else fallback_class(key, rec)

    # series x support cross-tab
    xtab = Counter()
    for k in data:
        if klass_of[k] == 'OTHER':
            continue
        sup = data[k].get('support') or '(none)'
        xtab[(klass_of[k], sup)] += 1
    w('SERIES x SUPPORT cross-tab (corpus-wide):')
    klasses = sorted({a for a, _ in xtab},
                     key=lambda s: ('TAB', 'Wa', 'Wb', 'Wc', 'Wd', 'We', 'Wg',
                                    'Wy').index(s) if s in
                     ('TAB', 'Wa', 'Wb', 'Wc', 'Wd', 'We', 'Wg', 'Wy') else 99)
    for kl in klasses:
        cells = sorted(((s, n) for (a, s), n in xtab.items() if a == kl),
                       key=lambda x: -x[1])
        w('  %-4s: %s' % (kl, ', '.join('%s=%d' % (s, n) for s, n in cells)))
    w('')

    # mistag lists
    w('MISTAG AUDIT (the Zakros check at every site):')
    w('')
    w('(1) TABLET-series IDs whose support is NOT a ledger support')
    w('    (these FLIP into the admin population under the corrected gate):')
    flips = []
    for k in sorted(data):
        if klass_of[k] == 'TAB':
            sup = data[k].get('support') or '(none)'
            if sup not in TAB_SUPPORTS:
                flips.append((k, data[k].get('site', '?'), sup))
    by_site_flip = Counter(s for _, s, _ in flips)
    for k, s, sup in flips:
        w('    %-12s %-16s support=%r' % (k, s, sup))
    w('    -> %d records; per site: %s' %
      (len(flips), dict(by_site_flip.most_common()) or '{}'))
    w('')
    w('(2) W-series IDs whose support is NOT a sealing support')
    w('    (reverse-direction analogue: instruments masquerading as tablets):')
    wmis = []
    for k in sorted(data):
        if klass_of[k].startswith('W') and klass_of[k] != 'W?':
            sup = data[k].get('support') or '(none)'
            if sup not in W_SUPPORTS:
                wmis.append((k, data[k].get('site', '?'), sup))
    for k, s, sup in wmis:
        w('    %-12s %-16s support=%r' % (k, s, sup))
    if not wmis:
        w('    (none)')
    w('')
    w('(3) Z-series (object) IDs whose support claims a ledger/sealing support')
    w('    (would deflate the admin population if real):')
    zmis = []
    for k in sorted(data):
        if klass_of[k].startswith('Z'):
            sup = data[k].get('support') or '(none)'
            if sup in TAB_SUPPORTS | W_SUPPORTS:
                zmis.append((k, data[k].get('site', '?'), sup))
    for k, s, sup in zmis:
        w('    %-12s %-16s support=%r' % (k, s, sup))
    if not zmis:
        w('    (none)')
    w('')
    w('AUDIT VERDICT: the Zakros mistag (44 records, a whole buried ledger')
    w('archive) is UNIQUE.  Every other series/support disagreement is a')
    w('scatter of single records: 2 Phaistos tablet-series records tagged')
    w("'Label' (PH10/PH25, already known from r529), %d W-series instruments" % len(wmis))
    w("tagged 'Tablet' (HT Wd / PH Wg+Wy / PE Wy+Ws / SAM We -- small sealing-")
    w('class documents, kept in the admin pool as instruments, NOT ledgers),')
    w('and the series-less KNsceau record.  NO second ZA-scale buried archive')
    w('exists at any site.')
    w('')

    # =====================================================================
    # site populations under the corrected gate
    # =====================================================================
    site_admin = defaultdict(list)      # site -> admin record ids
    site_tab = defaultdict(list)        # site -> tablet-series record ids
    site_w = defaultdict(list)          # site -> W-series record ids
    site_all = defaultdict(list)
    site_codes = defaultdict(Counter)
    for k, rec in data.items():
        site = rec.get('site') or '(none)'
        site_all[site].append(k)
        p = parsed.get(k)
        if p is not None:
            site_codes[site][p['pre']] += 1
        kl = klass_of[k]
        if kl == 'TAB':
            site_admin[site].append(k)
            site_tab[site].append(k)
        elif kl.startswith('W'):
            site_admin[site].append(k)
            site_w[site].append(k)

    code_of = {s: (site_codes[s].most_common(1)[0][0] if site_codes[s] else s[:4].upper())
               for s in site_all}

    w('=' * 78)
    w('1.  SITE ROSTER UNDER THE CORRECTED GATE  (>=3 admin records profiled)')
    w('=' * 78)
    w('')
    w('%-18s %-5s %6s %6s %7s %7s %7s   %s' %
      ('site', 'code', 'all', 'admin', 'tab-s', 'W-s', 'clus', 'in matrix?'))
    w('-' * 78)
    roster = []
    for site in sorted(site_all, key=lambda s: -len(site_admin.get(s, []))):
        na = len(site_admin.get(site, []))
        if na == 0:
            continue
        nt = len(site_tab.get(site, []))
        nw = len(site_w.get(site, []))
        ncl = len({cluster_id(k) for k in site_admin.get(site, [])})
        inm = 'YES' if na >= 3 else 'no (<3)'
        if na >= 3:
            roster.append(site)
        w('%-18s %-5s %6d %6d %7d %7d %7d   %s' %
          (site[:18], code_of[site], len(site_all[site]), na, nt, nw, ncl, inm))
    w('-' * 78)
    w('Admin records (corrected gate) corpus-wide: %d of %d.' %
      (sum(len(v) for v in site_admin.values()), len(data)))
    w('Profiled sites (>=3 admin records): %d.' % len(roster))
    zero_admin = sorted((s for s in site_all
                         if s not in site_admin and len(site_all[s]) >= 2),
                        key=lambda s: -len(site_all[s]))
    w('Sites with >=2 records but ZERO admin documents under the gate (cult/')
    w('object register only -- NOT placeable in the regime typology at all):')
    w('    %s' % ', '.join('%s(%d)' % (s, len(site_all[s])) for s in zero_admin))
    w('NOTE vs r529: the established id-prefix gate excluded tiny-site admin')
    w('docs (THE/PYR/MI/PA/SAM...); the generalized gate admits them, so the')
    w('roster can include sites absent from every earlier admin pool.')
    w('Palaikastro lands at 2 admin documents and so falls BELOW the >=3 gate')
    w('despite its 25-record (cult-dominated) corpus.')
    w('')

    # order roster: anchors first, then by admin size
    ANCHORS = ['Haghia Triada', 'Khania', 'Zakros']
    roster = [s for s in ANCHORS if s in roster] + \
             [s for s in roster if s not in ANCHORS]

    # =====================================================================
    # 2. per-site feature computation
    # =====================================================================
    full_type_count = Counter()
    full_type_sites = defaultdict(set)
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

    def site_profile(site):
        tabs = sorted(site_tab.get(site, []))
        wrecs = sorted(site_w.get(site, []))
        admin = sorted(site_admin.get(site, []))
        pr = dict(site=site, code=code_of[site], tabs=tabs, wrecs=wrecs,
                  admin=admin,
                  tab_clusters=sorted({cluster_id(k) for k in tabs}),
                  adm_clusters=sorted({cluster_id(k) for k in admin}))
        # ---- line stats on the tablet series (the ledger register)
        st = dict(lines=0, damaged=0, qlines=0, content=0, dividers=0,
                  nums=0, fracs=0, dm=0, ints=[], pn=0)
        per_clu_q = defaultdict(lambda: [0, 0])     # qlines, lines
        per_clu_f = defaultdict(lambda: [0, 0])     # frac toks, num toks
        per_clu_lp = defaultdict(lambda: [0, 0])    # logo, logo+phono
        types = Counter()
        cl_tot = Counter()
        for did in tabs:
            rec = data[did]
            clu = cluster_id(did)
            for ln in doc_lines(rec):
                if line_is_rule_only(ln):
                    continue
                content = line_content(ln)
                st['dividers'] += sum(1 for t in ln if t == DIVIDER)
                if not content:
                    continue
                st['lines'] += 1
                per_clu_q[clu][1] += 1
                if any(is_damaged_token(t) for t in content):
                    st['damaged'] += 1
                if any(is_numeral(t) for t in content):
                    st['qlines'] += 1
                    per_clu_q[clu][0] += 1
                for t in content:
                    if is_damaged_token(t):
                        continue
                    st['content'] += 1
                    if is_numeral(t):
                        st['nums'] += 1
                        per_clu_f[clu][1] += 1
                        if t == 'double mina':
                            st['dm'] += 1
                        if is_fraction_token(t):
                            st['fracs'] += 1
                            per_clu_f[clu][0] += 1
                        iv = numeral_int(t)
                        if iv is not None:
                            st['ints'].append(iv)
                    else:
                        c = classify(t)
                        cl_tot[c] += 1
                        if c in ('LOGO_COM', 'LOGO_STAR'):
                            per_clu_lp[clu][0] += 1
                            per_clu_lp[clu][1] += 1
                        elif c in ('PHONO', 'PHONO_LIG'):
                            per_clu_lp[clu][1] += 1
                        if c == 'PHONO':
                            tn = norm_sign(t)
                            if tn not in OPERATORS:
                                st['pn'] += 1
        pr['st'] = st
        pr['cl_tot'] = cl_tot
        pr['per_clu_q'] = {k: tuple(v) for k, v in per_clu_q.items()}
        pr['per_clu_f'] = {k: tuple(v) for k, v in per_clu_f.items()}
        pr['per_clu_lp'] = {k: tuple(v) for k, v in per_clu_lp.items()}
        # ---- PHONO types over ALL admin records (tabs + W)
        ty = Counter()
        for did in admin:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    if is_damaged_token(t) or is_numeral(t):
                        continue
                    if classify(t) == 'PHONO':
                        tn = norm_sign(t)
                        if tn not in OPERATORS:
                            ty[tn] += 1
        pr['types'] = ty
        # ---- operators (over admin records; doc unit = cluster)
        opdocs = defaultdict(set)
        optoks = Counter()
        for did in admin:
            for ln in doc_lines(data[did]):
                content = line_content(ln)
                normed = [norm_sign(t) for t in content]
                for opn in OPERATORS:
                    if opn in normed:
                        optoks[opn] += 1
                        opdocs[opn].add(cluster_id(did))
        pr['optoks'] = optoks
        pr['opdocs'] = {k: sorted(v) for k, v in opdocs.items()}
        pr['op_any_clus'] = sorted(set().union(*opdocs.values()) if opdocs else set())
        # ---- sealing instruments by series letter
        wser = Counter()
        for did in wrecs:
            wser[klass_of[did]] += 1
        pr['wser'] = wser
        # W payload (top tokens on W-series records)
        wtok = Counter()
        for did in wrecs:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    if not is_damaged_token(t):
                        wtok[norm_sign(t)] += 1
        pr['wtok'] = wtok
        # ---- commodity ladder on tablet series
        qty = Counter()
        tok = Counter()
        docs = defaultdict(set)
        for did in tabs:
            for ln in doc_lines(data[did]):
                content = line_content(ln)
                first_grp = None
                for t in content:
                    g = None if is_numeral(t) or is_damaged_token(t) else token_group(t)
                    if g:
                        tok[g] += 1
                        docs[g].add(cluster_id(did))
                        if first_grp is None:
                            first_grp = g
                for t in content:
                    iv = numeral_int(t) if is_numeral(t) else None
                    if iv is not None and first_grp:
                        qty[first_grp] += iv
        pr['ladder'] = (qty, tok, docs)
        # ---- template
        pr['template'] = template_C(extract_entries(tabs, data), rng) \
            if tabs else None
        # ---- scribes on admin records
        scr = Counter()
        for did in admin:
            s = data[did].get('scribe')
            if s:
                scr[s] += 1
        pr['scribes'] = scr
        return pr

    PROF = {}
    for site in roster:
        PROF[site] = site_profile(site)

    # HT anchor rates for the operator binomials
    HTp = PROF['Haghia Triada']
    nHT = len(HTp['tab_clusters'])
    HT_rates = {opn: len(HTp['opdocs'].get(opn, ())) / nHT for opn in OPERATORS}
    HT_any_rate = len(HTp['op_any_clus']) / nHT

    # =====================================================================
    w('=' * 78)
    w('2.  THE SITE x FEATURE MATRIX')
    w('=' * 78)
    w('')
    w('All text statistics are computed on the TABLET SERIES (the ledger')
    w('register); sealing instruments are counted from the W-series IDs;')
    w('operators are scanned over ALL admin records (doc unit = face-merged')
    w('cluster).  Cells on <20 lines / <10 numerals / <20 classifiable tokens')
    w("carry a '[n]' small-N flag and are excluded from clustering (Sec. 4).")
    w('')

    w('2a. VOLUME, LINES, QUANTITY SATURATION  (tablet series)')
    w('')
    w('%-14s %5s %5s %5s %5s %6s %6s %-16s %5s %6s' %
      ('site', 'admin', 'tabs', 'clus', 'W-s', 'lines', 'qline',
       'q-rate [boot 95%]', 'tok/l', 'wd-d'))
    w('-' * 96)
    for site in roster:
        pr = PROF[site]
        st = pr['st']
        qr = st['qlines'] / st['lines'] if st['lines'] else float('nan')
        ci = boot_ci_ratio([v for v in pr['per_clu_q'].values()], rng) \
            if pr['per_clu_q'] else (float('nan'),) * 2
        tl = st['content'] / st['lines'] if st['lines'] else float('nan')
        wd = st['dividers'] / (st['dividers'] + st['content']) \
            if (st['dividers'] + st['content']) else float('nan')
        flag = ' [n]' if st['lines'] < 20 else ''
        w('%-14s %5d %5d %5d %5d %6d %6d %5.0f%% [%2.0f,%3.0f]%s %5.2f %6.3f' %
          (pr['code'], len(pr['admin']), len(pr['tabs']),
           len(pr['tab_clusters']), len(pr['wrecs']), st['lines'],
           st['qlines'], 100 * qr if qr == qr else float('nan'),
           100 * ci[0], 100 * ci[1], flag, tl, wd))
    w('-' * 96)
    w('(q-rate = share of content lines carrying a numeral; tok/l = content')
    w(' tokens per line; wd-d = word-divider density WD/(WD+content).)')
    w('')

    w('2b. SEALING INSTRUMENTS BY ID-SERIES LETTER  (+ top W payload tokens)')
    w('')
    w('%-14s %4s %4s %4s %4s %4s  %-10s %s' %
      ('site', 'Wa', 'Wb', 'Wc', 'We', 'W?', 'regime', 'top W-series tokens'))
    w('-' * 96)
    for site in roster:
        pr = PROF[site]
        ws = pr['wser']
        tot = sum(ws.values())
        wa, wb, wc, we = (ws.get(x, 0) for x in ('Wa', 'Wb', 'Wc', 'We'))
        wq = tot - wa - wb - wc - we
        if tot == 0:
            reg = 'none'
        elif wc > wa + wb + we + wq:
            reg = 'roundel-led'
        elif wa > wc + wb + we + wq:
            reg = 'nodule-led'
        else:
            reg = 'mixed'
        if tot < 3 and tot > 0:
            reg += ' [n]'
        top = ', '.join('%s x%d' % (t, n) for t, n in pr['wtok'].most_common(3))
        w('%-14s %4d %4d %4d %4d %4d  %-10s %s' %
          (pr['code'], wa, wb, wc, we, wq, reg, top[:44]))
    w('-' * 96)
    w('(Wa = hanging nodule [HT WHO-system]; Wc = roundel [KH WHAT-receipt];')
    w(' Wb = sealing; We = flat-based nodule.  No sampling null is attached:')
    w(' instrument counts are excavation-dependent -- descriptive cells.)')
    w('')

    w('2c. ENTRY TEMPLATE  PN<CLF<COM<NUM  (r478/r529 pair method, this')
    w("    round's simplified classifier; reported only where >=10 pairs)")
    w('')
    w('%-14s %7s %8s %10s %9s %9s   %s' %
      ('site', 'tablets', 'entries', 'conc/disc', 'C', 'perm-p', 'boot 95% CI'))
    w('-' * 86)
    for site in roster:
        pr = PROF[site]
        r = pr['template']
        if r is None:
            w('%-14s %7s %8s %10s %9s %9s   %s' %
              (pr['code'], '-', '0', '-', 'n/a', '-', 'no usable entries'))
            continue
        if r['pairs'] < 10:
            w('%-14s %7d %8d %10s %9s %9s   %s' %
              (pr['code'], r['tablets'], r['entries'],
               '%d/%d' % (r['conc'], r['disc']),
               'n/a', '-', 'UNDERPOWERED (<10 pairs)'))
            continue
        w('%-14s %7d %8d %10s %9.4f %9.5f   [%.3f, %.3f]' %
          (pr['code'], r['tablets'], r['entries'],
           '%d/%d' % (r['conc'], r['disc']), r['C'], r['p'],
           r['ci'][0], r['ci'][1]))
    w('-' * 86)
    w('(Calibration: r529 per-site gate-B table -- HT 0.9936, KH 0.9937,')
    w(' ZA 0.9469, PH 0.9268, MA/TY/ARKH/PK/KN/PE/GO 1.0000 on small pair')
    w(' counts.  Same-classifier cross-site comparison is the load-bearing')
    w(' read; tiny-pair C=1.0 cells are NOT evidence of stronger order.)')
    w('')

    w('2d. CHANCERY OPERATORS  (exact tokens, subscript-normalised; binomial')
    w('    sampling-expectation at HT per-tablet doc-rates, r534 method)')
    w('')
    w('    HT per-cluster doc-rates (n=%d HT tablet clusters): %s; ANY=%.3f' %
      (nHT, ', '.join('%s=%.3f' % (o, HT_rates[o]) for o in OPERATORS),
       HT_any_rate))
    w('')
    w('%-14s %5s | %-13s %-13s %-13s %-13s %-13s | %-13s' %
      ('site', 'n-clu', 'KU-RO', 'KI-RO', 'PO-TO-KU-RO', 'SA-RA2', 'A-DU', 'ANY-op'))
    w('-' * 118)
    for site in roster:
        pr = PROF[site]
        n = len(pr['tab_clusters'])
        cells = []
        for opn in OPERATORS:
            obs = len(pr['opdocs'].get(opn, ()))
            if site == 'Haghia Triada':
                cells.append('%2d (anchor)' % obs)
            else:
                ple = binom_p_le(n, HT_rates[opn], obs)
                star = '*' if ple < 0.05 else ' '
                cells.append('%2d P<=%.3f%s' % (obs, ple, star))
        obs_any = len(pr['op_any_clus'])
        if site == 'Haghia Triada':
            anyc = '%2d (anchor)' % obs_any
        else:
            ple = binom_p_le(n, HT_any_rate, obs_any)
            star = '*' if ple < 0.05 else ' '
            anyc = '%2d P<=%.3f%s' % (obs_any, ple, star)
        w('%-14s %5d | %-13s %-13s %-13s %-13s %-13s | %-13s' %
          (pr['code'], n, *cells, anyc))
    w('-' * 118)
    w("(cells = operator-bearing clusters observed; P<= is the binomial prob.")
    w(' of seeing that few clusters if the site ran operators at the HT rate;')
    w(" '*' = deficit beyond sampling at 0.05.  Small n => P stays high: an")
    w(' UNDERPOWERED absence, not evidence of presence.)')
    w('')
    w('    Non-HT operator occurrences verbatim:')
    any_nonht = False
    for site in roster:
        if site == 'Haghia Triada':
            continue
        pr = PROF[site]
        for did in pr['admin']:
            for ln in doc_lines(data[did]):
                content = line_content(ln)
                normed = [norm_sign(t) for t in content]
                for opn in OPERATORS:
                    if opn in normed:
                        any_nonht = True
                        w('      %-10s %-12s %-12s line: %s' %
                          (pr['code'], did, opn, ' '.join(content)[:46]))
    if not any_nonht:
        w('      (none)')
    # corpus-wide completeness: operators outside the roster admin gate
    extra = []
    roster_admin = {d for s in roster for d in PROF[s]['admin']}
    for k, rec in data.items():
        if k in roster_admin:
            continue
        for ln in doc_lines(rec):
            normed = [norm_sign(t) for t in line_content(ln)]
            for opn in OPERATORS:
                if opn in normed:
                    extra.append((k, rec.get('site', '?'), opn))
    w('    Operator tokens OUTSIDE the profiled admin populations: %s' %
      (', '.join('%s(%s,%s)' % e for e in extra) if extra else 'none'))
    w('')

    w('2e. FRACTIONS  (descriptive counts here; SYSTEM TIER imported from')
    w('    r541 Sec. 4.3 verbatim -- r541 carries the sampling nulls)')
    w('')
    w('%-14s %6s %6s %8s %5s  %-7s %s' %
      ('site', 'n-num', 'fracs', 'frac-sh', "'dm'", 'tier', 'r541 basis'))
    w('-' * 96)
    for site in roster:
        pr = PROF[site]
        st = pr['st']
        fs = st['fracs'] / st['nums'] if st['nums'] else float('nan')
        flag = '[n]' if st['nums'] < 10 else '   '
        fcell = ('%6.1f%%' % (100 * fs)) if fs == fs else '    --'
        tier, basis = R541_TIERS.get(site, ('n/t', 'not tiered in r541 (outside its admin pool / 0 fraction tokens)'))
        w('%-14s %6d %6d %s%s %5d  %-7s %s' %
          (pr['code'], st['nums'], st['fracs'], fcell, flag, st['dm'],
           tier, basis[:48]))
    w('-' * 96)
    w('')

    w('2f. COMMODITY PROFILE  (9-rung ladder = r529/r534 8 rungs + hide;')
    w('    qty attributed to FIRST commodity token on the line, no hoisting)')
    w('')
    w('%-14s %-44s %s' % ('site', 'top-2 by attributed qty', 'top-2 by tokens'))
    w('-' * 96)
    for site in roster:
        pr = PROF[site]
        qty, tok, docs = pr['ladder']
        ql = [(g, qty[g]) for g in GROUPS9 if qty.get(g, 0) > 0]
        ql.sort(key=lambda x: (-x[1], GROUPS9.index(x[0])))
        tl = [(g, tok[g]) for g in GROUPS9 if tok.get(g, 0) > 0]
        tl.sort(key=lambda x: (-x[1], GROUPS9.index(x[0])))
        q2 = ' > '.join('%s(%d;%dd)' % (g, v, len(docs[g])) for g, v in ql[:2]) or '--'
        t2 = ' > '.join('%s(%d)' % (g, v) for g, v in tl[:2]) or '--'
        nflag = ' [n]' if sum(qty.values()) < 20 else ''
        w('%-14s %-44s %s' % (pr['code'], (q2 + nflag)[:44], t2))
    w('-' * 96)
    w('(;Nd = distinct tablet clusters carrying the group.  Rungs with qty<20')
    w(' total are flagged [n].  Star-sign classifier payloads -- the caprid')
    w(' series, *301 etc. -- are NOT ladder rungs; see 2b for W payloads.)')
    w('')

    w('2g. LOGOGRAPHY LEAN + NAME/HAPAX STRUCTURE  (tablet series / admin)')
    w('')
    w('%-14s %5s %5s %6s %-22s %6s %8s %8s' %
      ('site', 'L', 'P', 'AMBIG', 'logix [boot 95%]', 'types', 'corp-hpx', 'site-exc'))
    w('-' * 96)
    for site in roster:
        pr = PROF[site]
        cl = pr['cl_tot']
        Lo = cl['LOGO_COM'] + cl['LOGO_STAR']
        Ph = cl['PHONO'] + cl['PHONO_LIG']
        idx = Lo / (Lo + Ph) if Lo + Ph else float('nan')
        ci = boot_ci_ratio([v for v in pr['per_clu_lp'].values() if v[1]], rng)
        lflag = ' [n]' if (Lo + Ph) < 20 else ''
        ty = pr['types']
        ntypes = len(ty)
        hpx = sum(1 for t in ty if full_type_count[t] == 1)
        exc = sum(1 for t in ty if full_type_sites[t] == {site})
        tflag = '[n]' if ntypes < 10 else '   '
        w('%-14s %5d %5d %6d %.3f [%.2f,%.2f]%-4s %5d%s %7.0f%% %7.0f%%' %
          (pr['code'], Lo, Ph, cl['AMBIG'], idx if idx == idx else float('nan'),
           ci[0], ci[1], lflag, ntypes, tflag,
           100 * hpx / ntypes if ntypes else float('nan'),
           100 * exc / ntypes if ntypes else float('nan')))
    w('-' * 96)
    w('(logix = LOGO/(LOGO+PHONO), AMBIG held out, r530-simplified; corp-hpx')
    w(' = share of the site\'s PHONO word types that are corpus-wide hapaxes;')
    w(' site-exc = share attested at this site only.  [n] cells excluded from')
    w(' clustering.)')
    w('')

    # =====================================================================
    # 3. hand-crossing
    # =====================================================================
    w('=' * 78)
    w('3.  HAND-CROSSING -- DOES ANY ATTRIBUTED SCRIBE APPEAR AT >1 SITE?')
    w('=' * 78)
    w('')
    scribe_sites = defaultdict(set)
    scribe_docs = defaultdict(list)
    for k, rec in data.items():
        s = rec.get('scribe')
        if s:
            scribe_sites[s].add(rec.get('site') or '(none)')
            scribe_docs[s].append(k)
    nsc = len(scribe_sites)
    cross = {s: st for s, st in scribe_sites.items() if len(st) > 1}
    w('Attributed scribe labels corpus-wide: %d on %d records.' %
      (nsc, sum(len(v) for v in scribe_docs.values())))
    w('Scribe labels attested at MORE THAN ONE site: %d' % len(cross))
    if cross:
        for s, st in sorted(cross.items()):
            w('  %-22s sites=%s  docs=%s' %
              (s, sorted(st), sorted(scribe_docs[s])[:8]))
    else:
        w('  -> none: every attributed hand label is confined to a single site.')
    w('')
    # prefix-vs-site consistency
    w('Scribe-label prefix vs find-site consistency (typo screen):')
    mism = []
    for s, st in scribe_sites.items():
        pref = s.split()[0]
        for site in st:
            if not code_of.get(site, '').startswith(pref) and \
               not pref.startswith(code_of.get(site, '')):
                mism.append((s, site))
    if mism:
        for s, site in sorted(mism):
            w('  label %-22s at site %-16s (prefix!=site code)' % (s, site))
        w('  (the "H Wc Scribe 54" label is the known r381/r494 typo for')
        w('   "KH Wc Scribe 54" -- a data-entry slip, NOT a cross-site hand;')
        w('   r494 merged it for its 101-hand census.)')
    else:
        w('  (no prefix/site mismatches)')
    w('')
    w('STRUCTURAL LIMIT (stated): the catalogue numbers hands WITHIN sites')
    w('("HT Scribe 9", "ZA Scribe 1", ...), so a genuine itinerant scribe')
    w('would appear under two different labels and is UNDETECTABLE from this')
    w('field; the testable question is only whether the dataset itself ever')
    w('assigns one label to two sites.  Answer above.  Cross-site identity')
    w('would need palaeography, which the transliteration corpus lacks.')
    w('')

    # =====================================================================
    # 4. clustering
    # =====================================================================
    w('=' * 78)
    w('4.  REGIME CLUSTERING  (feature distance to the three anchors)')
    w('=' * 78)
    w('')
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
        rng_f[fn] = (max(vals) - min(vals)) if len(vals) >= 2 and max(vals) > min(vals) else None

    w('4a. FEATURE TABLE  ("--" = below the small-N threshold, not clustered)')
    w('')
    w('%-14s %7s %10s %7s %8s %8s %8s %8s   %s' %
      ('site', 'q-rate', 'frac-sh', 'logix', 'wd-dens', 'tok/l', 'op-rate',
       'Wc-share', 'testable'))
    w('-' * 96)
    for site in roster:
        f = FEAT[site]
        cells = []
        for fn in FEATNAMES:
            v = f[fn]
            cells.append('--' if v is None else '%.3f' % v)
        nt = sum(1 for fn in FEATNAMES if f[fn] is not None)
        w('%-14s %7s %10s %7s %8s %8s %8s %8s   %d/7' %
          (PROF[site]['code'], *cells, nt))
    w('-' * 96)
    w('')

    def dist(site, anchor):
        fa, fb = FEAT[site], FEAT[anchor]
        ds = []
        used = []
        for fn in FEATNAMES:
            if fa[fn] is None or fb[fn] is None or rng_f[fn] is None:
                continue
            ds.append(abs(fa[fn] - fb[fn]) / rng_f[fn])
            used.append(fn)
        return (sum(ds) / len(ds) if ds else None), used

    w('4b. NORMALISED DISTANCE TO EACH ANCHOR  (mean |delta|/range over the')
    w('    mutually testable features; verdict needs >=4 site-side features')
    w('    AND >=5 tablet clusters, else UNDERPOWERED)')
    w('')
    inter = {}
    for i, a in enumerate(ANCHORS):
        for b in ANCHORS[i + 1:]:
            d, _ = dist(a, b)
            inter[(a, b)] = d
    min_inter = min(v for v in inter.values() if v is not None)
    w('    Inter-anchor scale: d(HT,KH)=%.3f  d(HT,ZA)=%.3f  d(KH,ZA)=%.3f' %
      (inter[('Haghia Triada', 'Khania')], inter[('Haghia Triada', 'Zakros')],
       inter[('Khania', 'Zakros')]))
    w('    -> a site whose NEAREST anchor is >= %.3f away (the smallest' % min_inter)
    w('       anchor-anchor gap) is as far from every regime as the regimes')
    w('       are from each other: tagged FAR-FROM-ALL (own-profile signal).')
    w('    NB: KH is the most isolated anchor on these TEXT features; HT and')
    w('    ZA share the spelled-out ledger style and differ mainly on the')
    w('    INSTITUTIONS (operators 2d, instruments 2b).  "ZA-ward" therefore')
    w('    means "plain shared-format ledger", not affiliation with Zakros.')
    w('')
    w('%-14s %8s %8s %8s %6s %7s  %s' %
      ('site', 'd(HT)', 'd(KH)', 'd(ZA)', 'nfeat', 'margin', 'verdict'))
    w('-' * 96)
    verdicts = {}
    for site in roster:
        pr = PROF[site]
        if site in ANCHORS:
            verdicts[site] = 'ANCHOR'
            dd = []
            for a in ANCHORS:
                if a == site:
                    dd.append('  --  ')
                else:
                    key = (site, a) if (site, a) in inter else (a, site)
                    d = inter[key]
                    dd.append('%6.3f' % d if d is not None else '   n/a')
            w('%-14s %8s %8s %8s %6s %7s  %s' %
              (pr['code'], *dd, '7/7', '', 'ANCHOR (regime definition)'))
            continue
        dd = {}
        for a in ANCHORS:
            d, used = dist(site, a)
            dd[a] = d
        nf = sum(1 for fn in FEATNAMES if FEAT[site][fn] is not None)
        nclu = len(pr['tab_clusters'])
        vals = [(dd[a], a) for a in ANCHORS if dd[a] is not None]
        vals.sort()
        if not vals:
            verdict = 'UNDERPOWERED (no testable features)'
            margin = float('nan')
        else:
            best_d, best_a = vals[0]
            margin = (vals[1][0] - vals[0][0]) if len(vals) > 1 else float('nan')
            code_a = {'Haghia Triada': 'HT', 'Khania': 'KH', 'Zakros': 'ZA'}
            far = (best_d >= min_inter)
            if nf < 4 or nclu < 5:
                verdict = 'UNDERPOWERED (nf=%d, clus=%d; indicative nearest=%s)' % \
                    (nf, nclu, code_a[best_a])
            elif far:
                verdict = 'FAR-FROM-ALL anchors (min d=%.3f >= %.3f); nearest=%s' % \
                    (best_d, min_inter, code_a[best_a])
            elif margin == margin and margin < 0.05:
                verdict = 'nearest %s but AMBIGUOUS (margin %.3f)' % \
                    (code_a[best_a], margin)
            else:
                verdict = 'patterns %s-ward (margin %.3f)' % (code_a[best_a], margin)
        verdicts[site] = verdict
        cells = ['%6.3f' % dd[a] if dd[a] is not None else '   n/a'
                 for a in ANCHORS]
        w('%-14s %8s %8s %8s %6s %7s  %s' %
          (pr['code'], *cells, '%d/7' % nf,
           ('%.3f' % margin) if margin == margin else '', verdict))
    w('-' * 96)
    w('')
    w('4c. CATEGORICAL REGIME MARKERS PER SITE  (the nulls that matter)')
    w('')
    for site in roster:
        if site in ANCHORS:
            continue
        pr = PROF[site]
        st = pr['st']
        marks = []
        # operator marker
        n = len(pr['tab_clusters'])
        obs_any = len(pr['op_any_clus'])
        ple = binom_p_le(n, HT_any_rate, obs_any)
        if obs_any:
            ops = sorted({o for o, d in pr['opdocs'].items() if d})
            marks.append('operator trace: %s on %d cluster(s)' %
                         ('/'.join(ops), obs_any))
        elif ple < 0.05:
            marks.append('NO operators, deficit beyond sampling (P<=%.3f)' % ple)
        else:
            marks.append('no operators, within sampling (P<=%.2f, n=%d)' % (ple, n))
        # sealing marker
        ws = pr['wser']
        tot = sum(ws.values())
        if tot == 0:
            marks.append('no sealing instruments in corpus')
        else:
            marks.append('instruments: %s' %
                         ','.join('%s=%d' % (k, v) for k, v in sorted(ws.items())))
        # fraction tier
        tier, _ = R541_TIERS.get(site, ('n/t', ''))
        marks.append('fraction tier %s (r541)' % tier)
        # commodity lead
        qty = pr['ladder'][0]
        ql = sorted(((g, v) for g, v in qty.items() if v > 0),
                    key=lambda x: (-x[1], GROUPS9.index(x[0])))
        if ql:
            marks.append('ladder head: %s' % ql[0][0])
        w('  %-14s %s' % (pr['code'], '; '.join(marks)))
    w('')

    # =====================================================================
    # 5. synthesis
    # =====================================================================
    w('=' * 78)
    w('5.  SYNTHESIS -- HOW MANY REGIMES DOES THE CORPUS SHOW?')
    w('=' * 78)
    w('')
    n_under = sum(1 for s, v in verdicts.items() if v.startswith('UNDERPOWERED'))
    n_total = len([s for s in roster if s not in ANCHORS])
    w('Of %d non-anchor sites with >=3 admin documents, %d are UNDERPOWERED' %
      (n_total, n_under))
    w('for a regime assignment by feature distance; 4a lists WHICH features')
    w('are even testable per site -- the honest deliverable at these sizes.')
    w('')
    # data-driven notes for the named candidates
    for site, label in (('Phaistos', 'PH'), ('Malia', 'MA'),
                        ('Knossos', 'KN'), ('Arkhalkhori', 'ARKH')):
        if site not in PROF:
            continue
        pr = PROF[site]
        st = pr['st']
        qty = pr['ladder'][0]
        ql = sorted(((g, v) for g, v in qty.items() if v > 0),
                    key=lambda x: (-x[1], GROUPS9.index(x[0])))
        ddtxt = '  '.join('d(%s)=%s' % (c, ('%.3f' % dist(site, a)[0])
                                        if dist(site, a)[0] is not None else 'n/a')
                          for a, c in (('Haghia Triada', 'HT'),
                                       ('Khania', 'KH'), ('Zakros', 'ZA')))
        w('%-4s admin=%d (tab %d / W %d), lines=%d, qlines=%d, fracs=%d/%d,' %
          (label, len(pr['admin']), len(pr['tabs']), len(pr['wrecs']),
           st['lines'], st['qlines'], st['fracs'], st['nums']))
        w('     operators=%s, instruments=%s, ladder=%s, tier=%s' %
          (dict(pr['optoks']) or '{}',
           dict(pr['wser']) or '{}',
           ' > '.join('%s(%d)' % (g, v) for g, v in ql[:3]) or '--',
           R541_TIERS.get(site, ('n/t',))[0]))
        w('     %s   verdict: %s' % (ddtxt, verdicts.get(site, '')))
        w('')
    w('READING (hedged, small-N everywhere):')
    w(' * THREE-REGIME PARTITION NOT CONTRADICTED.  No minor site shows the')
    w('   operator SYSTEM (KI-RO / SA-RA2 / PO-TO-KU-RO stay 0 outside HT --')
    w('   2d reconfirms r529/r533 on the corrected gate at every site), and')
    w('   no minor site fields a sealing-instrument BENCH at scale: the only')
    w('   roundel system beyond Khania is a scatter (KN 8, PH 8, GO 3, four')
    w('   singletons), the only nodule system beyond HT is KH\'s 20.')
    def d3(site):
        out = {}
        for a, c in (('Haghia Triada', 'HT'), ('Khania', 'KH'),
                     ('Zakros', 'ZA')):
            out[c] = dist(site, a)[0]
        return out

    dA = d3('Arkhalkhori')
    w(' * THE UNMARKED REGIME IS ZA-SHAPED.  Where minor ledgers are testable')
    w('   they sit nearest the Zakros configuration -- the shared entry format')
    w('   run WITHOUT chancery operators and WITHOUT an instrument bench:')
    w('   ARKHALKHORI is the clean case (d(ZA)=%.3f vs d(KH)=%.3f/d(HT)=%.3f,' %
      (dA['ZA'], dA['KH'], dA['HT']))
    w('   6/7 features; grain-led, T2 fractions, no operators, no')
    w('   instruments).  This says the ZA "third regime" is not a Zakros')
    w('   oddity but the DEFAULT way a Minoan site kept books; HT and KH are')
    w('   the marked, institutionally elaborated regimes.')
    dP = d3('Phaistos')
    fP = FEAT['Phaistos']
    w(' * PHAISTOS: the only minor site with all 7 features testable, and it')
    w('   lands BETWEEN KH and ZA (d=%.3f vs %.3f -- formally ambiguous) and' %
      (dP['KH'], dP['ZA']))
    w('   far from HT (%.3f).  Its package is mixed: a real instrument' % dP['HT'])
    w('   scatter (Wc roundels 8 + Wb sealings 5 + 2 nodules -- the broadest')
    w('   non-KH instrument spread), ONE early KU-RO (PH(?)31a, the closure')
    w('   that closes, r529), tier T2 with the beyond-sampling doubling-')
    w('   compound habit (r541: E+E/J+J/L+L), the lowest word-divider density')
    w('   among the tablet archives (%.3f), and a mid logography index' %
      (fP['wd-dens'] if fP['wd-dens'] is not None else float('nan')))
    w('   (%.3f).  That is a FOURTH-CONFIGURATION CANDIDATE -- an early/own' %
      (fP['logix'] if fP['logix'] is not None else float('nan')))
    w('   variant of the shared format with receipt instruments -- but %d' %
      len(PROF['Phaistos']['tab_clusters']))
    w('   tablet clusters and heavy damage keep it a candidate, not a')
    w('   verdict.')
    w(' * MALIA is the one FAR-FROM-ALL site: min anchor distance %.3f >=' %
      min(d for d in (dist('Malia', a)[0] for a in ANCHORS) if d is not None))
    w('   the smallest anchor-anchor gap (%.3f), on 6/7 testable features.' % min_inter)
    w('   Its profile is an own-niche package: hide-led ladder (MA4/MA6')
    w('   leather ledgers; 2446 attributed units), bar supports, ZERO')
    w('   fractions on 30 numeral tokens (r541 T3; composition+power, not')
    w('   proof of ignorance), zero operators (within sampling at n=6), no')
    w('   instrument bench.  Six tablet clusters are too few to crown a')
    w('   fourth REGIME, but Malia is the corpus\'s best own-regime candidate')
    w('   after Phaistos -- on different axes (commodity+metrology vs')
    w('   instruments+fractions).')
    dK = d3('Knossos')
    ple_kn = binom_p_le(len(PROF['Knossos']['tab_clusters']), HT_any_rate,
                        len(PROF['Knossos']['op_any_clus']))
    w(' * KNOSSOS leans KH-ward (d(KH)=%.3f vs d(ZA)=%.3f, d(HT)=%.3f):' %
      (dK['KH'], dK['ZA'], dK['HT']))
    w('   roundel-led instruments (Wc=%d of %d), no operators (ANY-op deficit' %
      (PROF['Knossos']['wser'].get('Wc', 0), sum(PROF['Knossos']['wser'].values())))
    w('   P<=%.3f at HT rates).  A receipt-style fragment, not a chancery' % ple_kn)
    w('   outpost -- but %d tablet clusters only.' %
      len(PROF['Knossos']['tab_clusters']))
    w(' * EVERYTHING ELSE IS UNDERPOWERED, with named single-document archives')
    w('   doing all the work: TY = one tablet (TY3a: A-DU + OLE+KI 51 + spine')
    w('   co-use -- the most HT-flavoured non-HT document in the minor set),')
    w('   PE = PE1/PE2 (the full 1/2+1/4+1/8 triple, T1), GO = 3 roundels +')
    w('   GO2r, THE/PYR/KE = 1-6 scraps.  These attest the PAN-CRETAN layer')
    w('   (template-conformant entries, metrology head) and nothing site-')
    w('   distinguishing.  Palaikastro (2 admin docs) and Samothrace (2) sit')
    w('   below the gate entirely.')
    w('')
    w('BOTTOM LINE (research question d): the corpus supports a 3-REGIME +')
    w('SATELLITES picture, not (yet) a 4-regime one.  HT (chancery+nodule),')
    w('KH (roundel-receipt) and ZA (format-without-chancery) remain the only')
    w('archives large enough to DEFINE regimes; the minor sites split into')
    w('(i) ZA-shaped unmarked ledgers (ARKH cleanly; the pattern suggests the')
    w('third regime is the island default), (ii) KH-leaning receipt fragments')
    w('(KN, and the GO/KE/PYR/TY roundel singletons), and (iii) two own-')
    w('profile candidates -- PHAISTOS (mixed instruments + doubling fractions')
    w('+ early KU-RO; formally ambiguous KH/ZA) and MALIA (FAR-FROM-ALL:')
    w('hide ledgers, zero fractions) -- each of which would be a fourth')
    w('configuration if it had the document mass to prove it.  UNDERPOWERED')
    w('is the verdict for %d of %d non-anchor sites, and that limit is the' %
      (n_under, n_total))
    w('result: outside the three big archives, Crete\'s surviving record is')
    w('the shared writing system plus local single-document habits.')
    w('')

    # =====================================================================
    w('=' * 78)
    w('SELF-AUDIT')
    w('=' * 78)
    w('  (a) The gate is ID-series-based everywhere (r534 generalized); the')
    w('      support field is never the gate, only diagnosed against it.')
    w('      Mistag flips are LISTED verbatim (Sec. 0) so the delta vs the')
    w('      established gate is fully visible.')
    w('  (b) Anchors are computed with the SAME pipeline as the minor sites')
    w('      (HT/KH tablet series under the ID gate), so matrix cells are')
    w('      same-classifier comparisons; r529/r534 published figures are')
    w('      cited only as calibration.')
    w('  (c) Sampling nulls: operator cells carry r534 binomial expectations')
    w('      at HT doc-rates; template cells carry permutation nulls (>=10')
    w('      pairs) and cluster-bootstrap CIs; rate cells carry cluster-')
    w('      bootstrap CIs; fraction tiers import r541 nulls.  Sealing-')
    w('      instrument counts have NO null (excavation-dependent) and are')
    w('      labelled descriptive.')
    w('  (d) Small-N policy: [n] flags at fixed thresholds (20 lines / 10')
    w('      numerals / 20 classifiable tokens / 5 clusters / 3 W-records);')
    w('      flagged cells are excluded from the distance computation, and')
    w('      UNDERPOWERED is the default verdict, not a fallback.')
    w('  (e) Hand-crossing is a NEGATIVE-control test by construction: the')
    w('      catalogue\'s site-scoped hand labels cannot reveal a true')
    w('      itinerant scribe (stated in Sec. 3).')
    w('  (f) The 9th ladder rung (hide) is an r543 extension over r529/r534')
    w('      (needed for Malia); the 8-rung ladder is unchanged underneath.')
    w('  (g) Faces vs documents: clusters merge trailing a-e face letters;')
    w('      all doc-level units are clusters.')
    w('  (h) Survival caveat: site profiles describe the PUBLISHED corpus,')
    w('      not the ancient bureaux; instrument absences especially.')
    w('')
    w('=' * 78)
    w('END OF R543')
    w('=' * 78)

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote', OUT, '(%d lines)' % len(L))


if __name__ == '__main__':
    main()
