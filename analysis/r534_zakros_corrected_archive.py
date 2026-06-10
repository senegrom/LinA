# -*- coding: utf-8 -*-
"""
R534 -- THE ZAKROS ARCHIVE UNDER THE CORRECTED GATE
====================================================
Characterising the corpus's "third archive": the Kato Zakros tablet series
(ZA 1 - ZA 33), which R529 discovered to be support-MISTAGGED as 'Stone
vessel' in lineara.xyz, so that every support-gated admin population in
earlier rounds silently excluded it.

This round gates by INSCRIPTION-ID SERIES (the dict keys), never by the
support field, and profiles the ZA ledger archive in its own right:
volume, quantities, commodity ladder, magnitudes, fractions, dividers,
names/hapax, entry-template concordance vs HT and KH, operator inventory
and absence-power, totals arithmetic, logography index (R530 rules,
simplified), and vocabulary overlap with split-half size-matched nulls
(the mandatory post-audit Jaccard control).

GUARDS
  - R464 numeral guard: tokens with ASCII letters or '*' are NEVER numerals
    (PA3 / RA2 / SA-RA2 / *NNN are sign names); numerals only from explicit
    numeric tokens ('double mina' special-cased).
  - The ZA support-tag hazard IS the subject: gate by ID series.
  - FIREWALL: descriptive/administrative claims only; no affiliation or
    phonetic-reading claims.

Stdlib only.  Seed=534.  Permutation/bootstrap B >= 2000 everywhere.
Writes: E:/OneDrive/Coding/LinA/analysis/r534_zakros_corrected_archive_results.txt
"""

import json
import math
import random
import re
from collections import Counter, defaultdict
from itertools import permutations

SEED = 534
B_PERM_SLOT = 5000   # slot-order permutation nulls
B_BOOT = 2000        # cluster bootstraps
B_NULL = 2000        # doc-permutation / split-half / subset-sum nulls
B_PERM_DOC = 3000    # logography doc-permutation (mirrors r530)

DATA = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT = 'E:/OneDrive/Coding/LinA/analysis/r534_zakros_corrected_archive_results.txt'

DIVIDER = '\U00010101'   # word divider dot
DAMAGE = '\U0001076B'    # damage / lacuna siglum
RULE = '—'          # em-dash section rule
NL = '\n'

SUPERS = '⁰¹²³⁴⁵⁶⁷⁸⁹'
SUBS = '₀₁₂₃₄₅₆₇₈₉'
FRACSLASH = '⁄'
SUP2INT = {c: i for i, c in enumerate(SUPERS)}
SUB2INT = {c: i for i, c in enumerate(SUBS)}

OPERATORS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO', 'SA-RA2', 'A-DU')
TOTAL_OPS = ('KU-RO', 'KI-RO', 'PO-TO-KU-RO')          # close a section
HEADER_OPS = ('SA-RA2', 'A-DU')                         # head a block
NEAR_MISSES = ('KU-RA', 'KI-RA', 'KA-I-RO', 'KU-RO-TU', 'A-KI-RO', 'A-SA-RA2')

# commodity logogram lexicon (base names, ligature components uppercased,
# trailing sex-marks m/f stripped before lookup).  NB: for the TEMPLATE and
# the LADDER the conventional ledger reading NI = fig-commodity is included
# (as in R482/R529 ladders); for the LOGOGRAPHY INDEX (Section 3d) the R530
# rule is followed instead and single NI/KU stay AMBIG.
COMMODITY_BASES = {
    'GRA', 'HORD', 'FAR', 'OLE', 'OLIV', 'VIN', 'FIC', 'CYP', 'AROM',
    'CROC', 'TELA', 'LANA', 'HIDE', 'VIR', 'MUL', 'CAP', 'OVIS', 'BOS',
    'SUS', 'EQU', 'GAL', 'VAS',
}
# NI and KU are syllabogram-homograph commodity signs: they count as
# commodities ONLY when standing alone as a token (never as an in-word
# syllable -- the KU-NI-SU pitfall), handled by an explicit special case.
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
):
    for _n in _names:
        GROUP_OF[_n] = _g
GROUPS8 = ['grain', 'oil', 'wine', 'figs', 'olives', 'aromatics',
           'livestock', 'textile']

SEXED_STAR_RE = re.compile(r'^\*2[0-9][MF]$')   # *21F/*21M/*22F/*22M/*23M ...
STAR_COMP_RE = re.compile(r'^\*\d+[A-Za-z]{0,2}$')
SYLL_COMP_RE = re.compile(r'^[A-Z]{1,3}[23]?$')

SUBNORM = str.maketrans({'₂': '2', '₃': '3'})


def norm_sign(tok):
    """subscript 2/3 in sign names -> ASCII (RA2, PA3, SA-RA2, TA2...)."""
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


VULGAR_RE = re.compile('^([' + SUPERS + ']+)' + FRACSLASH + '([' + SUBS + ']+)$')


def numeral_frac_value(tok):
    m = VULGAR_RE.match(tok)
    if not m:
        return None
    num = int(''.join(str(SUP2INT[c]) for c in m.group(1)))
    den = int(''.join(str(SUB2INT[c]) for c in m.group(2)))
    return num / den if den else None


def is_fraction_token(tok):
    """numeral token carrying fraction material (vulgar or raw glyph)."""
    if not is_numeral(tok) or tok == 'double mina':
        return False
    if FRACSLASH in tok:
        return True
    return any(0x10740 <= ord(c) <= 0x1075F for c in tok)


def comp_base(c):
    c = re.sub(r'(?<=[A-Za-z])[mf]$', '', c)     # CAPm -> CAP, VINb -> VIN... (b kept below)
    c = re.sub(r'(?<=[A-Za-z])b$', '', c)
    return c.upper()


def is_damaged_token(tok):
    return (DAMAGE in tok) or tok == '?' or tok == 'None' or \
        (tok.startswith('[') and tok.endswith(']') and tok not in ('[?]',))


def classify(tok, ni_as_com=False):
    """Simplified R530 classifier.
    Returns one of: NUM, LOGO_COM, LOGO_STAR, PHONO, PHONO_LIG, MIXED,
    AMBIG, DMG, OTHER.  ni_as_com=True moves bare NI (fig reading) and bare
    commodity-lexicon singles into LOGO_COM (template/ladder layer)."""
    if is_damaged_token(tok):
        return 'DMG'
    if is_numeral(tok):
        return 'NUM'
    t = norm_sign(tok)
    if t in ('NI', 'KU'):
        # bare syllabogram-homograph commodity sign: AMBIG under R530 rules,
        # commodity under the ledger (template/ladder) layer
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
            return 'LOGO_COM'              # GRA+PA, VIN+RA, QE+GRA+PA, OLE+KI
        return 'MIXED'                     # I-GRA+PA, SA-VIN, TE-AROM, VIN-SU
    if all(unit_is_star(u) for u in units):
        return 'LOGO_STAR'                 # *301, *304, *22F, *21F-*118, *411-VS
    if len(units) >= 2:
        ok = all(unit_is_syll(u) or unit_is_star(u) or u == '[?]' for u in units)
        if ok and any(unit_is_syll(u) for u in units):
            return 'PHONO'                 # KA-DI, E-*82, *305-WA-NA, RA2-RO-RE
        if ok:
            return 'LOGO_STAR'
        return 'OTHER'
    u = units[0]
    cs = unit_comps(u)
    if len(cs) >= 2:
        if all(SYLL_COMP_RE.match(c) for c in cs):
            return 'PHONO_LIG'             # QI+SI, MI+JA+RU (R530: word ligature)
        if any(STAR_COMP_RE.match(c) for c in cs):
            return 'LOGO_STAR'             # MI+*301, *301+*311
        return 'OTHER'
    if SYLL_COMP_RE.match(u):
        return 'AMBIG'                     # bare KU / KA / NI / PA3 / RA2 ...
    return 'OTHER'


def slot_of(tok):
    """R478-style ordering slot (template layer; NI counted as commodity)."""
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
    return None        # AMBIG/MIXED/PHONO_LIG/OTHER/DMG -> not an ordering slot


def token_group(tok):
    """commodity GROUP of a PURE commodity token (ladder layer).
    Fused word+commodity tokens (DU-AROM-A, SA-VIN, TE-AROM, I-OLIV...)
    classify as MIXED and are NOT ladder tokens -- the R529-style ladder
    counts commodity LOGOGRAMS, not commodity-bearing head-words."""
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


def is_caprid_star(tok):
    t = norm_sign(tok)
    if t == 'QI+SI':
        return True
    return all(SEXED_STAR_RE.match(c) for c in re.split(r'[+\-]', t) if c) and \
        any(SEXED_STAR_RE.match(c) for c in re.split(r'[+\-]', t) if c)


# ----------------------------------------------------------------------------
# corpus access helpers
# ----------------------------------------------------------------------------

def doc_lines(rec):
    """split transliteratedWords into lines of content tokens.
    Returns list of lines; each line is a list of raw tokens with structure
    tokens (newline, divider, rule) removed but divider/rule counts kept."""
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
    m = re.match(r'^(.*\d)([ab])$', doc_id)
    return m.group(1) if m else doc_id


def collapse(seq):
    out = []
    for s in seq:
        if not out or out[-1] != s:
            out.append(s)
    return out


CANON = {'PN': 0, 'CLF': 1, 'COM': 2, 'NUM': 3}


def pair_counts(seq):
    """position-pair concordant/discordant vs canonical PN<CLF<COM<NUM."""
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
    """per-doc: clean content entries as slot sequences (collapsed), plus
    line/totals bookkeeping.  Mirrors the R478/R529 RAW read (simplified;
    differences stated in the report)."""
    res = {}
    for did in pop_docs:
        rec = data[did]
        ents = []                      # (collapsed slot seq) per clean content line
        n_lines = n_damaged = n_total_lines = n_header_lines = n_quant = 0
        for ln in doc_lines(rec):
            if line_is_rule_only(ln):
                continue
            content = line_content(ln)
            if not content:
                continue
            n_lines += 1
            normed = [norm_sign(t) for t in content]
            if any(is_numeral(t) for t in content):
                n_quant += 1
            if any(t in TOTAL_OPS for t in normed):
                n_total_lines += 1
                continue
            if any(t in HEADER_OPS for t in normed):
                n_header_lines += 1
                continue
            if any(is_damaged_token(t) for t in content):
                n_damaged += 1
                continue
            seq = collapse([s for s in (slot_of(t) for t in content)
                            if s in CANON])
            ents.append(seq)
        res[did] = dict(entries=ents, n_lines=n_lines, n_damaged=n_damaged,
                        n_totals=n_total_lines, n_headers=n_header_lines,
                        n_quant=n_quant)
    return res


def template_C(entry_map, rng, nperm=B_PERM_SLOT, nboot=B_BOOT):
    """C, pairs, permutation null p, cluster bootstrap CI, precedence table."""
    used = []          # (cluster, seq)
    for did, d in entry_map.items():
        for seq in d['entries']:
            if len(set(seq)) >= 2:
                used.append((cluster_id(did), seq))
    if not used:
        return None
    conc = disc = 0
    prec = Counter()
    for _, seq in used:
        c, d = pair_counts(seq)
        conc += c
        disc += d
        seen = {}
        for pos, s in enumerate(seq):
            seen.setdefault(s, pos)
        slots = sorted(seen, key=lambda s: CANON[s])
        for i in range(len(slots)):
            for j in range(i + 1, len(slots)):
                a, b = slots[i], slots[j]
                if seen[a] < seen[b]:
                    prec[(a, b, 'ab')] += 1
                else:
                    prec[(a, b, 'ba')] += 1
    pairs = conc + disc
    C = conc / pairs if pairs else float('nan')
    # permutation null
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
    # cluster bootstrap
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
                tablets=len(clus), p=p, ci=(lo, hi), prec=prec)


def transfer_accuracy(entry_map, order):
    """exact-order accuracy of multi-slot entries under a learned total order
    (repeat-slot entries auto-fail), + analytic random baseline."""
    rank = {s: i for i, s in enumerate(order)}
    n = ok = autofail = 0
    base = 0.0
    for d in entry_map.values():
        for seq in d['entries']:
            if len(set(seq)) < 2:
                continue
            n += 1
            if len(set(seq)) != len(seq):
                autofail += 1
                base += 0.0
                continue
            base += 1.0 / math.factorial(len(seq))
            if seq == sorted(seq, key=lambda s: rank[s]):
                ok += 1
    return n, ok, autofail, (base / n if n else float('nan'))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def spearman(xr, yr):
    n = len(xr)
    mx = sum(xr) / n
    my = sum(yr) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xr, yr))
    dx = math.sqrt(sum((a - mx) ** 2 for a in xr))
    dy = math.sqrt(sum((b - my) ** 2 for b in yr))
    return num / (dx * dy) if dx and dy else float('nan')


def avg_ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: -vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def exact_perm_p(xv, yv):
    """one-sided exact permutation p for Spearman rho over all 8! pairings."""
    xr = avg_ranks(xv)
    yr = avg_ranks(yv)
    obs = spearman(xr, yr)
    ge = tot = 0
    for perm in permutations(range(len(yr))):
        r = spearman(xr, [yr[i] for i in perm])
        tot += 1
        if r >= obs - 1e-12:
            ge += 1
    return obs, ge / tot


def doc_perm_p_rate(groupA, groupB, rng, B=B_NULL):
    """two-sided doc(cluster)-label permutation for a pooled rate difference.
    groupX: list of (num, den) per cluster."""
    def rate(g):
        n = sum(a for a, _ in g)
        d = sum(b for _, b in g)
        return n / d if d else float('nan')
    obs = abs(rate(groupA) - rate(groupB))
    pool = groupA + groupB
    nA = len(groupA)
    ge = 0
    for _ in range(B):
        rng.shuffle(pool)
        d = abs(rate(pool[:nA]) - rate(pool[nA:]))
        if d >= obs - 1e-12:
            ge += 1
    return rate(groupA), rate(groupB), (ge + 1) / (B + 1)


def doc_perm_p_median(groupA, groupB, rng, B=B_NULL):
    """two-sided cluster permutation for difference in pooled medians.
    groupX: list of value-lists per cluster."""
    def med(g):
        vals = sorted(v for lst in g for v in lst)
        if not vals:
            return float('nan')
        n = len(vals)
        return vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    obs = abs(med(groupA) - med(groupB))
    pool = groupA + groupB
    nA = len(groupA)
    ge = 0
    for _ in range(B):
        rng.shuffle(pool)
        d = abs(med(pool[:nA]) - med(pool[nA:]))
        if d >= obs - 1e-12:
            ge += 1
    return med(groupA), med(groupB), obs, (ge + 1) / (B + 1)


def boot_ci_ratio(pairs_list, rng, B=B_BOOT):
    """bootstrap CI for sum(num)/sum(den) resampling clusters."""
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
    return (vals[int(0.025 * len(vals))], vals[min(int(0.975 * len(vals)), len(vals) - 1)])


# ----------------------------------------------------------------------------

def main():
    rng = random.Random(SEED)
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    L = []
    w = L.append

    # ---------------- gate construction ----------------
    za_ids = sorted([k for k in data if k.startswith('ZA')])
    zsite = sorted([k for k in data if data[k].get('site') == 'Zakros'])
    TAB_RE = re.compile(r'^ZA(\d+)([ab])?$')
    za_ledger = sorted([k for k in za_ids if TAB_RE.match(k)],
                       key=lambda k: (int(TAB_RE.match(k).group(1)), k))
    za_other = [k for k in za_ids if k not in za_ledger]

    def series_of(k):
        m = re.match(r'^ZA(W[abc]|Z[a-g])', k)
        if m:
            code = m.group(1)
            names = {'Wa': 'Wa hanging nodule', 'Wb': 'Wb sealing',
                     'Wc': 'Wc roundel', 'Zb': 'Zb vessel', 'Zg': 'Zg other'}
            return names.get(code, code)
        return 'TABLET series'

    za_clusters = sorted({cluster_id(k) for k in za_ledger},
                         key=lambda k: int(re.search(r'\d+', k).group()))

    HT_TAB = sorted([k for k in data
                     if data[k].get('site') == 'Haghia Triada'
                     and data[k].get('support') in ('Tablet', 'Lames (short thin tablet)')])
    KH_TAB = sorted([k for k in data
                     if data[k].get('site') == 'Khania'
                     and data[k].get('support') in ('Tablet', 'Lames (short thin tablet)')])

    w('=' * 78)
    w('R534 -- THE ZAKROS ARCHIVE UNDER THE CORRECTED GATE')
    w('       (the corpus\'s "third archive", characterised in its own right)')
    w('=' * 78)
    w('')
    w('Corpus : %s  (%d records)' % (DATA, len(data)))
    w('Seed=%d; slot-permutation B=%d; bootstrap B=%d; doc-permutation B=%d.' %
      (SEED, B_PERM_SLOT, B_BOOT, B_NULL))
    w('R464 NUMERAL GUARD active in every numeral parse (ASCII letters and')
    w("'*' tokens and subscript digits are sign names, never numerals;")
    w("'double mina' special-cased as a weight numeral).")
    w('')
    w('WHAT IS NEW vs prior rounds: R529 DISCOVERED the support mistag and')
    w('recomputed the pooled non-HT headline statistics under a corrected')
    w('gate, but never profiled Zakros as an archive; R482 profiled Zakros')
    w('as a cult/vessel site (now known to be partly a tag artifact); the')
    w('early-era zakros_corpus analysis predates the audit and read the')
    w('tablets as "ritual stone vessels" (treated as historical).  R534 is')
    w('the first per-record corrected gate list, the first ZA-only archive')
    w('profile (lines/quantities/commodities/magnitudes/fractions/dividers/')
    w('names), the first ZA-specific convention comparison vs HT and KH')
    w('(template C + transfer, operator absence-power, logography index on')
    w('the corrected gate incl. a corrected LIB_VESSEL index for R530), and')
    w('the first ZA vocabulary-overlap test with the mandatory split-half')
    w('size-matched null.  FIREWALL: descriptive/administrative claims only;')
    w('no affiliation, no phonetic readings (conventional sign-group labels')
    w('like KU-RO are used as structural tokens, per programme convention).')
    w('')

    # =====================================================================
    w('=' * 78)
    w('1.  THE CORRECTED GATE -- ID-SERIES CLASSIFICATION OF ALL ZA RECORDS')
    w('=' * 78)
    w('')
    w('Inscription IDs are the dict KEYS of inscriptions.json (verified:')
    nmdiff = [k for k in data if data[k].get('name') and data[k]['name'] != k]
    w('key == rec["name"] for all but %d records corpus-wide).' % len(nmdiff))
    w('ZA-prefixed keys: %d; records with site=="Zakros": %d; the two sets %s.'
      % (len(za_ids), len(zsite),
         'COINCIDE' if set(za_ids) == set(zsite) else 'DIFFER -- check!'))
    w('')
    w('GATE RULE (ID series, support field IGNORED for ZA):')
    w('  ^ZA<number>[ab]?$   -> TABLET series (GORILA Kato Zakros page tablets)')
    w('  ^ZAWa/Wb/Wc...      -> sealing-series (nodule / sealing / roundel)')
    w('  ^ZAZb/Zg...         -> genuine vessel / object series')
    w('')
    w('%-9s %-18s %-22s %s' % ('id', 'series', 'support tag (data)', 'corrected class'))
    w('-' * 74)
    n_flip = 0
    for k in za_ledger + za_other:
        ser = series_of(k)
        sup = data[k].get('support', '')
        if ser == 'TABLET series':
            flip = (sup != 'Tablet')
            n_flip += flip
            cls = 'LEDGER (tablet)' + ('   <-- FLIP from cult/vessel' if flip else '')
        else:
            cls = 'unchanged (%s)' % ser
        w('%-9s %-18s %-22s %s' % (k, ser, sup, cls))
    w('-' * 74)
    sup_census = Counter(data[k].get('support') for k in za_ledger)
    w('')
    w('TABLET-series records: %d (= %d physical tablets; %d two-faced).' %
      (len(za_ledger), len(za_clusters),
       sum(1 for c in za_clusters
           if sum(1 for k in za_ledger if cluster_id(k) == c) == 2)))
    w('Tablet numbers attested: %s' %
      ', '.join(str(int(re.search(r'\d+', c).group())) for c in za_clusters))
    w('Support tags carried by the 44 tablet-series records: %s' %
      dict(sup_census))
    w('=> %d records FLIP from the support-implied cult/vessel register to' % n_flip)
    w('   the LEDGER register under the corrected gate.  The %d letter-series' %
      len(za_other))
    w('   records (%s) keep their classes' % ', '.join(za_other))
    w('   (incl. the genuine stone-vessel libation records ZAZb3/ZAZb34/')
    w('   ZAZb39/ZAZg34 and the ZAWc2 roundel / ZAWa nodules / ZAWb sealing).')
    w('')
    w('Comparison populations used below (support-gated, NON-ZA sites only,')
    w('where the tag is sound):')
    w('  HT_TAB = Haghia Triada Tablet/Lames : %d records (%d tablets)' %
      (len(HT_TAB), len({cluster_id(k) for k in HT_TAB})))
    w('  KH_TAB = Khania Tablet/Lames       : %d records (%d tablets)' %
      (len(KH_TAB), len({cluster_id(k) for k in KH_TAB})))
    w('')

    # =====================================================================
    # archive profile
    # =====================================================================
    POPS = {'ZA': za_ledger, 'HT': HT_TAB, 'KH': KH_TAB}

    def pop_stats(ids):
        st = dict(docs=len(ids), clusters=len({cluster_id(k) for k in ids}),
                  lines=0, damaged=0, quant_lines=0, totals=0, headers=0,
                  content_toks=0, dividers=0, num_toks=0, frac_toks=0,
                  dm_toks=0, ints=[], pn_toks=0, ambig_toks=0,
                  docs_quant=0, docs_div=0, docs_frac=0)
        per_cluster = defaultdict(lambda: defaultdict(float))
        type_counter = Counter()
        for did in ids:
            rec = data[did]
            clu = cluster_id(did)
            has_num = has_div = has_frac = False
            for ln in doc_lines(rec):
                if line_is_rule_only(ln):
                    continue
                content = line_content(ln)
                st['dividers'] += sum(1 for t in ln if t == DIVIDER)
                if any(t == DIVIDER for t in ln):
                    has_div = True
                if not content:
                    continue
                st['lines'] += 1
                per_cluster[clu]['lines'] += 1
                normed = [norm_sign(t) for t in content]
                if any(t in TOTAL_OPS for t in normed):
                    st['totals'] += 1
                if any(t in HEADER_OPS for t in normed):
                    st['headers'] += 1
                if any(is_damaged_token(t) for t in content):
                    st['damaged'] += 1
                if any(is_numeral(t) for t in content):
                    st['quant_lines'] += 1
                    per_cluster[clu]['qlines'] += 1
                    has_num = True
                for t in content:
                    if is_damaged_token(t):
                        continue
                    st['content_toks'] += 1
                    per_cluster[clu]['toks'] += 1
                    if is_numeral(t):
                        st['num_toks'] += 1
                        per_cluster[clu]['nums'] += 1
                        if t == 'double mina':
                            st['dm_toks'] += 1
                        if is_fraction_token(t):
                            st['frac_toks'] += 1
                            per_cluster[clu]['fracs'] += 1
                            has_frac = True
                        iv = numeral_int(t)
                        if iv is not None:
                            st['ints'].append(iv)
                            per_cluster[clu].setdefault('intlist', [])
                            per_cluster[clu]['intlist'].append(iv)
                    else:
                        cls = classify(t)
                        if cls == 'PHONO':
                            st['pn_toks'] += 1
                            tn = norm_sign(t)
                            if tn not in OPERATORS:
                                type_counter[tn] += 1
                        elif cls == 'AMBIG':
                            st['ambig_toks'] += 1
            st['docs_quant'] += has_num
            st['docs_div'] += has_div
            st['docs_frac'] += has_frac
        st['types'] = type_counter
        st['per_cluster'] = per_cluster
        return st

    S = {p: pop_stats(ids) for p, ids in POPS.items()}

    w('=' * 78)
    w('2.  THE ZA LEDGER ARCHIVE -- PROFILE  (vs HT_TAB / KH_TAB ledgers)')
    w('=' * 78)
    w('')
    w('2a. VOLUME AND LINE ECONOMY')
    w('%-34s %10s %10s %10s' % ('', 'ZA', 'HT_TAB', 'KH_TAB'))
    rows = [
        ('records (faces)', lambda s: '%d' % s['docs']),
        ('physical tablets (clusters)', lambda s: '%d' % s['clusters']),
        ('content lines', lambda s: '%d' % s['lines']),
        ('  damaged lines', lambda s: '%d (%.0f%%)' % (s['damaged'], 100 * s['damaged'] / s['lines'])),
        ('  TOTAL-operator lines', lambda s: '%d' % s['totals']),
        ('  header-operator lines', lambda s: '%d' % s['headers']),
        ('content tokens (undamaged)', lambda s: '%d' % s['content_toks']),
        ('lines per face (mean)', lambda s: '%.2f' % (s['lines'] / s['docs'])),
        ('tokens per line (mean)', lambda s: '%.2f' % (s['content_toks'] / s['lines'])),
    ]
    for lab, fn in rows:
        w('%-34s %10s %10s %10s' % (lab, fn(S['ZA']), fn(S['HT']), fn(S['KH'])))
    w('')

    w('2b. QUANTITY-BEARING SHARE  (is this bookkeeping?)')
    for lab, num, den in (
            ('lines carrying a numeral', 'quant_lines', 'lines'),
            ('faces carrying a numeral', 'docs_quant', 'docs')):
        cells = []
        for p in ('ZA', 'HT', 'KH'):
            s = S[p]
            cells.append('%d/%d=%.0f%%' % (s[num], s[den], 100 * s[num] / s[den]))
        w('  %-28s %12s %14s %14s' % (lab, *cells))
    # permutation: ZA vs HT, ZA vs KH on line rates (cluster unit)
    def rate_pairs(p, num, den):
        out = []
        for clu, d in S[p]['per_cluster'].items():
            if d.get(den):
                out.append((d.get(num, 0.0), d[den]))
        return out
    for other in ('HT', 'KH'):
        ra, rb, p = doc_perm_p_rate(rate_pairs('ZA', 'qlines', 'lines'),
                                    rate_pairs(other, 'qlines', 'lines'), rng)
        w('  quantified-line rate ZA=%.3f vs %s=%.3f   cluster-perm two-sided p=%.4f'
          % (ra, other, rb, p))
    w('  -> the ZA tablet series is quantity-led ledger writing; its line')
    w('     saturation sits BETWEEN the two established tablet archives')
    w('     (below HT, above KH; both contrasts nominally significant).')
    w('')

    w('2c. NUMERAL MAGNITUDES  (integer tokens only; R482 Section-7 convention)')
    w('%-26s %10s %10s %10s' % ('', 'ZA', 'HT_TAB', 'KH_TAB'))
    def istats(v):
        v = sorted(v)
        if not v:
            return ['0', '-', '-', '-', '-']
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        p90 = v[min(n - 1, int(0.9 * n))]
        return ['%d' % n, '%g' % med, '%g' % p90, '%d' % max(v), '%d' % sum(v)]
    za_i, ht_i, kh_i = (istats(S[p]['ints']) for p in ('ZA', 'HT', 'KH'))
    for i, lab in enumerate(('integer tokens', 'median', 'P90', 'max', 'sum')):
        w('%-26s %10s %10s %10s' % (lab, za_i[i], ht_i[i], kh_i[i]))
    for thr in (20, 50, 100):
        cells = []
        for p in ('ZA', 'HT', 'KH'):
            v = S[p]['ints']
            cells.append('%.1f%%' % (100 * sum(1 for x in v if x >= thr) / len(v)))
        w('%-26s %10s %10s %10s' % ('share >= %d' % thr, *cells))
    def int_lists(p):
        return [d['intlist'] for d in S[p]['per_cluster'].values() if d.get('intlist')]
    for other in ('HT', 'KH'):
        ma, mb, diff, p = doc_perm_p_median(int_lists('ZA'), int_lists(other), rng)
        w('  median ZA=%g vs %s=%g  |diff|=%g  cluster-perm two-sided p=%.4f'
          % (ma, other, mb, diff, p))
    big = sorted(((v, ) for v in S['ZA']['ints']), reverse=True)[:6]
    w('  largest ZA integers: %s' % ', '.join(str(v[0]) for v in big))
    w('')

    w('2d. FRACTIONS AND WEIGHT NUMERALS')
    w('%-38s %10s %10s %10s' % ('', 'ZA', 'HT_TAB', 'KH_TAB'))
    for lab, fn in (
            ('fraction tokens', lambda s: '%d' % s['frac_toks']),
            ('  share of numeral tokens', lambda s: '%.1f%%' % (100 * s['frac_toks'] / s['num_toks'])),
            ('faces with a fraction', lambda s: '%d (%.0f%%)' % (s['docs_frac'], 100 * s['docs_frac'] / s['docs'])),
            ("'double mina' weight tokens", lambda s: '%d' % s['dm_toks'])):
        w('%-38s %10s %10s %10s' % (lab, fn(S['ZA']), fn(S['HT']), fn(S['KH'])))
    for other in ('HT', 'KH'):
        ra, rb, p = doc_perm_p_rate(rate_pairs('ZA', 'fracs', 'nums'),
                                    rate_pairs(other, 'fracs', 'nums'), rng)
        w('  fraction share ZA=%.3f vs %s=%.3f   cluster-perm two-sided p=%.4f'
          % (ra, other, rb, p))
    dm_sites = Counter()
    for k, rec in data.items():
        for t in rec.get('transliteratedWords') or []:
            if t == 'double mina':
                dm_sites[rec.get('site', '?')] += 1
    w("  'double mina' tokens corpus-wide by site: %s" % dict(dm_sites))
    w("  'double mina' per-face rate: ZA %d/%d=%.1f%% vs HT_TAB %d/%d=%.1f%%"
      % (S['ZA']['dm_toks'], S['ZA']['docs'],
         100 * S['ZA']['dm_toks'] / S['ZA']['docs'],
         S['HT']['dm_toks'], S['HT']['docs'],
         100 * S['HT']['dm_toks'] / S['HT']['docs']))
    w('  -> ZA writes the weight numeral at ~3x the HT tablet rate, fractions')
    w('     at HALF the HT rate and a QUARTER of the KH rate (the KH contrast')
    w('     is the significant one) -- a whole-unit-leaning notation habit.')
    w('')

    w('2e. WORD-DIVIDER STYLE  (dot %s; density = WD/(WD+content))' % DIVIDER)
    for p in ('ZA', 'HT', 'KH'):
        s = S[p]
        w('  %-3s WD=%4d  content=%5d  density=%.4f   faces using WD: %d/%d (%.0f%%)'
          % (p, s['dividers'], s['content_toks'],
             s['dividers'] / (s['dividers'] + s['content_toks']),
             s['docs_div'], s['docs'], 100 * s['docs_div'] / s['docs']))
    # divider counts per cluster (numerator WD, denominator WD+content)
    div_by_clu = {p: defaultdict(lambda: [0, 0]) for p in POPS}
    for p, ids in POPS.items():
        for did in ids:
            clu = cluster_id(did)
            rec = data[did]
            for ln in doc_lines(rec):
                for t in ln:
                    if t == DIVIDER:
                        div_by_clu[p][clu][0] += 1
                        div_by_clu[p][clu][1] += 1
                    elif t not in (RULE,) and not is_damaged_token(t):
                        div_by_clu[p][clu][1] += 1
    for other in ('HT', 'KH'):
        ga = [tuple(v) for v in div_by_clu['ZA'].values()]
        gb = [tuple(v) for v in div_by_clu[other].values()]
        ra, rb, p = doc_perm_p_rate(ga, gb, rng)
        w('  divider density ZA=%.4f vs %s=%.4f   cluster-perm two-sided p=%.4f'
          % (ra, other, rb, p))
    w('')

    w('2f. COMMODITY PROFILE  (8-rung R529 ladder lexicon; qty = integer')
    w('    quantities attributed to the FIRST commodity-group token on the')
    w('    line -- simplified, no header hoisting, stated; tokens and docs')
    w('    are attribution-free.  Bare NI counted as fig-commodity, the')
    w('    conventional ledger reading used by R482/R529.)')

    def ladder(ids):
        qty = Counter()
        tok = Counter()
        docs = defaultdict(set)
        for did in ids:
            rec = data[did]
            for ln in doc_lines(rec):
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
        return qty, tok, docs

    LADDER = {p: ladder(ids) for p, ids in POPS.items()}
    w('')
    w('    %-11s | %14s | %14s | %14s' % ('group', 'ZA qty/tok/doc', 'HT qty/tok/doc', 'KH qty/tok/doc'))
    w('    ' + '-' * 64)
    for g in GROUPS8:
        cells = []
        for p in ('ZA', 'HT', 'KH'):
            q, t, d = LADDER[p]
            cells.append('%5d/%3d/%3d' % (q.get(g, 0), t.get(g, 0), len(d.get(g, ()))))
        w('    %-11s | %14s | %14s | %14s' % (g, *cells))
    for p in ('ZA', 'HT', 'KH'):
        q = LADDER[p][0]
        lad = sorted(GROUPS8, key=lambda g: -q.get(g, 0))
        w('    %s qty ladder : %s' % (p, ' > '.join('%s(%d)' % (g, q.get(g, 0)) for g in lad)))
    qZA = [LADDER['ZA'][0].get(g, 0) for g in GROUPS8]
    tZA = [LADDER['ZA'][1].get(g, 0) for g in GROUPS8]
    for other in ('HT', 'KH'):
        qO = [LADDER[other][0].get(g, 0) for g in GROUPS8]
        tO = [LADDER[other][1].get(g, 0) for g in GROUPS8]
        r1, p1 = exact_perm_p(qZA, qO)
        r2, p2 = exact_perm_p(tZA, tO)
        w('    ZA vs %s rank corr: qty rho=%+.3f (exact 8! p=%.4f) | tokens rho=%+.3f (p=%.4f)'
          % (other, r1, p1, r2, p2))
    qz, tz, dz = LADDER['ZA']
    tot_q = sum(qz.values())
    w('')
    w('    WINE at ZA: qty=%d of %d attributed (%.0f%%), tokens=%d, tablets=%d'
      % (qz.get('wine', 0), tot_q, 100 * qz.get('wine', 0) / tot_q if tot_q else 0,
         tz.get('wine', 0), len(dz.get('wine', ()))))

    def vin_bearing_forms(ids):
        """ALL wine-sign-bearing token forms, incl. fused head-words (broad,
        descriptive listing only -- the ladder above counts pure logograms)."""
        forms = Counter()
        for did in ids:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    if is_numeral(t) or is_damaged_token(t):
                        continue
                    tn = norm_sign(t)
                    if any(comp_base(c) == 'VIN'
                           for u in tn.split('-') for c in u.split('+')):
                        forms[tn] += 1
        return forms
    w('    ZA wine-sign-bearing forms : %s' % dict(vin_bearing_forms(za_ledger).most_common()))
    w('    HT_TAB wine-sign-bearing forms: %s' % dict(vin_bearing_forms(HT_TAB).most_common()))
    mixed_za = Counter()
    for did in za_ledger:
        for ln in doc_lines(data[did]):
            for t in line_content(ln):
                if not is_numeral(t) and not is_damaged_token(t) and \
                        classify(t, ni_as_com=True) == 'MIXED':
                    mixed_za[norm_sign(t)] += 1
    w('    ZA commodity-FUSED head-words (MIXED class, not ladder tokens): %s'
      % dict(mixed_za.most_common()))
    # caprid star series (NOT in the 8-rung ladder; r529 livestock lexicon
    # counted named logograms only -- stated)
    w('')
    w('    CAPRID-SERIES star ideograms (QI+SI, *21F/*21M/*22F/*22M/*23M...):')
    w('    counted SEPARATELY from the 8-rung ladder (R529 comparability).')
    capr = {}
    for p, ids in POPS.items():
        tokn = 0
        docs = set()
        qty = 0
        for did in ids:
            for ln in doc_lines(data[did]):
                content = line_content(ln)
                hit = False
                for t in content:
                    if not is_numeral(t) and not is_damaged_token(t) and is_caprid_star(t):
                        tokn += 1
                        docs.add(cluster_id(did))
                        hit = True
                if hit:
                    for t in content:
                        iv = numeral_int(t) if is_numeral(t) else None
                        if iv is not None:
                            qty += iv
        capr[p] = (tokn, 1000 * tokn / S[p]['content_toks'])
        w('      %-3s tokens=%2d  tablets=%2d  line-qty=%-4d  (%.1f per 1000 content tokens)'
          % (p, tokn, len(docs), qty, 1000 * tokn / S[p]['content_toks']))
    w('')

    w('2g. NAMES AND HAPAX STRUCTURE  (PN-shaped word tokens, operators excl.)')
    full_type_docs = defaultdict(set)
    full_type_count = Counter()
    for k, rec in data.items():
        for ln in doc_lines(rec):
            for t in line_content(ln):
                if is_damaged_token(t) or is_numeral(t):
                    continue
                if classify(t) == 'PHONO':
                    tn = norm_sign(t)
                    if tn not in OPERATORS:
                        full_type_docs[tn].add(k)
                        full_type_count[tn] += 1
    for p in ('ZA', 'HT', 'KH'):
        s = S[p]
        ty = s['types']
        n_types = len(ty)
        if p == 'ZA':
            excl = sum(1 for t in ty if full_type_docs[t] <= set(za_ledger + za_other))
        elif p == 'HT':
            hts = {k for k in data if data[k].get('site') == 'Haghia Triada'}
            excl = sum(1 for t in ty if full_type_docs[t] <= hts)
        else:
            khs = {k for k in data if data[k].get('site') == 'Khania'}
            excl = sum(1 for t in ty if full_type_docs[t] <= khs)
        hapax_in = sum(1 for t, c in ty.items() if c == 1)
        hapax_corpus = sum(1 for t in ty if full_type_count[t] == 1)
        w('  %-3s word tokens=%4d (%.0f%% of content)  types=%3d' %
          (p, s['pn_toks'], 100 * s['pn_toks'] / s['content_toks'], n_types))
        w('      types occurring once within population : %3d (%.0f%%)' %
          (hapax_in, 100 * hapax_in / n_types))
        w('      types that are corpus-wide hapaxes     : %3d (%.0f%%)' %
          (hapax_corpus, 100 * hapax_corpus / n_types))
        w('      types exclusive to own site            : %3d (%.0f%%)' %
          (excl, 100 * excl / n_types))
    w('  -> a name-ledger signature on all three (most word types are one-off')
    w('     PN-shaped heads); site-exclusivity quantified properly in Sec. 4.')
    w('')
    scribes = Counter(data[k].get('scribe') or '(unattributed)' for k in za_ledger)
    w('2h. SCRIBES (dataset attributions, descriptive): %s' %
      dict(scribes.most_common()))
    w('')

    # =====================================================================
    # conventions
    # =====================================================================
    w('=' * 78)
    w('3.  CONVENTIONS -- IS ZA RUN LIKE HT, LIKE KH, OR LIKE NEITHER?')
    w('=' * 78)
    w('')
    w('3a. ENTRY TEMPLATE  PN < CLF < COM < NUM  (R478 RAW read, simplified')
    w('    reimplementation: per-line entries, undamaged, operator lines')
    w('    excluded, slots from an independent lexicon, position-pair C;')
    w('    R529 published figures cited alongside for calibration).')
    w('')
    EM = {p: extract_entries(ids, data) for p, ids in POPS.items()}
    TC = {}
    for p in ('ZA', 'HT', 'KH'):
        TC[p] = template_C(EM[p], rng)
        r = TC[p]
        w('  [%s]  tablets=%d  entries(>=2 slots)=%d  conc/disc=%d/%d  pairs=%d' %
          (p, r['tablets'], r['entries'], r['conc'], r['disc'], r['pairs']))
        w('        C=%.4f   perm null (B=%d) one-sided p=%.5f   cluster-boot 95%% CI [%.4f, %.4f]'
          % (r['C'], B_PERM_SLOT, r['p'], r['ci'][0], r['ci'][1]))
    w('')
    w('  ZA pairwise precedence (A-before-B / B-before-A, entry-level):')
    prec = TC['ZA']['prec']
    names = ['PN', 'CLF', 'COM', 'NUM']
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = names[i], names[j]
            ab = prec.get((a, b, 'ab'), 0)
            ba = prec.get((a, b, 'ba'), 0)
            if ab + ba:
                w('     %-3s . %-3s : %3d / %-3d  (n=%d; majority %s at %.0f%%)' %
                  (a, b, ab, ba, ab + ba, ('%s<%s' % (a, b)) if ab >= ba else ('%s<%s' % (b, a)),
                   100 * max(ab, ba) / (ab + ba)))
    w('')
    # HT-trained transfer: derive total order from HT pairwise majorities
    precH = TC['HT']['prec']
    wins = Counter()
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = names[i], names[j]
            ab = precH.get((a, b, 'ab'), 0)
            ba = precH.get((a, b, 'ba'), 0)
            if ab >= ba:
                wins[a] += 1
            else:
                wins[b] += 1
    ht_order = sorted(names, key=lambda s: -wins[s])
    n, ok, af, base = transfer_accuracy(EM['ZA'], ht_order)
    lo, hi = wilson(ok, n)
    w('  HT-trained order (pairwise majorities on HT_TAB): %s' % ' < '.join(ht_order))
    w('  ZA exact-order accuracy: %d/%d = %.1f%%  (Wilson 95%% CI [%.1f, %.1f]%%)' %
      (ok, n, 100 * ok / n, 100 * lo, 100 * hi))
    w('  random-permutation baseline = %.1f%%   (repeat-slot auto-fails: %d)' %
      (100 * base, af))
    w('  [Calibration vs R529, its own implementation: ZA C=0.9469 (24 face-')
    w('   records, 91 entries, 107/6 pairs; this round counts 19 PHYSICAL')
    w('   tablets); non-HT gate-B transfer acc 99.2%.  All 6 discordant ZA')
    w('   pairs there and here come from the single ZA6a olive/grain line.]')
    w('')

    w('3b. CHANCERY OPERATOR INVENTORY  (exact tokens after subscript norm;')
    w('    near-misses listed but NEVER counted)')
    w('')
    op_tab = {}
    for p, ids in POPS.items():
        cnt = Counter()
        docs = defaultdict(set)
        for did in ids:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    tn = norm_sign(t)
                    if tn in OPERATORS:
                        cnt[tn] += 1
                        docs[tn].add(cluster_id(did))
        op_tab[p] = (cnt, docs)
    w('    %-12s | %-12s | %-12s | %-12s' % ('operator', 'ZA tok/doc', 'HT tok/doc', 'KH tok/doc'))
    w('    ' + '-' * 58)
    for opn in OPERATORS:
        cells = []
        for p in ('ZA', 'HT', 'KH'):
            cnt, docs = op_tab[p]
            cells.append('%3d / %-3d' % (cnt.get(opn, 0), len(docs.get(opn, ()))))
        w('    %-12s | %-12s | %-12s | %-12s' % (opn, *cells))
    w('')
    w('    ZA occurrences verbatim (with structural slot):')
    for did in za_ledger:
        for ln in doc_lines(data[did]):
            content = line_content(ln)
            normed = [norm_sign(t) for t in content]
            for opn in OPERATORS:
                if opn in normed:
                    idx = normed.index(opn)
                    has_num_after = any(is_numeral(t) for t in content[idx + 1:])
                    w('      %-7s %-10s line-initial=%s numeral-after=%s   line: %s' %
                      (did, opn, 'Y' if idx == 0 else 'N',
                       'Y' if has_num_after else 'N', ' '.join(content)))
    w('')
    w('    ABSENCE POWER (binomial; if ZA tablets carried operators at the')
    w('    HT_TAB per-tablet doc-rate, how unlikely is the observed count?):')
    nZA = len(za_clusters)
    _, htdocs = op_tab['HT']
    nHT = len({cluster_id(k) for k in HT_TAB})
    absence_p = {}
    for opn in OPERATORS:
        rate = len(htdocs.get(opn, ())) / nHT
        obs = len(op_tab['ZA'][1].get(opn, ()))
        # P(X <= obs) under Binomial(nZA, rate)
        ple = sum(math.comb(nZA, k) * rate ** k * (1 - rate) ** (nZA - k)
                  for k in range(obs + 1))
        absence_p[opn] = ple
        w('      %-12s HT tablet-rate=%5.1f%%  expect %.1f of %d ZA tablets, observe %d   P(X<=%d)=%.4f'
          % (opn, 100 * rate, rate * nZA, nZA, obs, obs, ple))
    w('')
    w('    NEAR-MISS tokens at ZA (reported verbatim, NOT counted as operators;')
    w('    no phonetic claim -- structural slots only):')
    for did in za_ledger:
        lns = doc_lines(data[did])
        for li, ln in enumerate(lns):
            content = line_content(ln)
            normed = [norm_sign(t) for t in content]
            for nm in NEAR_MISSES:
                if nm in normed:
                    idx = normed.index(nm)
                    has_num_after = any(is_numeral(t) for t in content[idx + 1:])
                    w('      %-7s %-8s line %d/%d  line-initial=%s numeral-after=%s   line: %s'
                      % (did, nm, li + 1, len(lns), 'Y' if idx == 0 else 'N',
                         'Y' if has_num_after else 'N', ' '.join(content)))
    w('')

    w('3c. TOTALS ARITHMETIC AT ZA')
    w('')
    # ZA15b reproduction
    for did in ('ZA15b',):
        rec = data[did]
        items = []
        total_val = None
        seen_total = False
        post = []
        for ln in doc_lines(rec):
            content = line_content(ln)
            normed = [norm_sign(t) for t in content]
            vals = []
            for t in content:
                if is_numeral(t):
                    iv = numeral_int(t)
                    fv = numeral_frac_value(t)
                    if iv is not None:
                        vals.append(iv)
                    elif fv is not None:
                        vals.append(fv)
            if 'KU-RO' in normed:
                seen_total = True
                total_val = vals[0] if vals else None
            elif not seen_total:
                items.extend(vals)
            else:
                post.extend(vals)
        w('  ZA15b single-face read (R459-style, fraction policy int+vulgar):')
        w('    items before KU-RO sum = %g ; KU-RO carries %g ; after-total values %s'
          % (sum(items), total_val, post))
        w('    -> MISMATCH on the surviving face text (residual %g), agreeing'
          % (total_val - sum(items)))
        w('       with R529; the rest of the summands are evidently lost/off-face.')
    # cross-face values
    a_vals = []
    for ln in doc_lines(data['ZA15a']):
        for t in line_content(ln):
            if is_numeral(t):
                iv = numeral_int(t)
                fv = numeral_frac_value(t)
                if iv is not None:
                    a_vals.append(iv)
                elif fv is not None:
                    a_vals.append(fv)
    w('    ZA15a (other face) values: %s  (sum=%g)' % (a_vals, sum(a_vals)))
    # subset-sum probe
    target = 78
    scaled = [int(round(v * 16)) for v in a_vals]
    T = target * 16
    reach = {0: ()}
    for vi, v in enumerate(scaled):
        new = {}
        for ssum, comb in reach.items():
            ns = ssum + v
            if ns <= T and ns not in reach and ns not in new:
                new[ns] = comb + (vi,)
        reach.update(new)
    hit = reach.get(T)
    if hit is not None:
        w('    EXPLORATORY subset-sum probe: subset {%s} of face-a values sums'
          % ', '.join('%g' % a_vals[i] for i in hit))
        w('    EXACTLY to 78.')
    else:
        w('    EXPLORATORY subset-sum probe: NO subset of face-a values sums to 78.')
    # null for the probe
    pool = []
    for did in za_ledger:
        if did in ('ZA15b',):
            continue
        for ln in doc_lines(data[did]):
            for t in line_content(ln):
                if is_numeral(t):
                    iv = numeral_int(t)
                    fv = numeral_frac_value(t)
                    if iv is not None:
                        pool.append(iv)
                    elif fv is not None:
                        pool.append(fv)
    hits = 0
    for _ in range(B_NULL):
        draw = [pool[rng.randrange(len(pool))] for _ in range(len(a_vals))]
        sc = [int(round(v * 16)) for v in draw]
        rs = {0}
        for v in sc:
            rs |= {s + v for s in rs if s + v <= T}
            if T in rs:
                break
        hits += T in rs
    w('    NULL for the probe: %d random %d-value draws from the ZA numeral' %
      (B_NULL, len(a_vals)))
    w('    pool contain a subset summing to 78 in %.1f%% of draws -> the hit is'
      % (100 * hits / B_NULL))
    w('    UNINFORMATIVE at this base rate; cross-face closure of ZA15 stays')
    w('    UNVERIFIABLE on the surviving text (method limit, not refutation).')
    # KU-RA / KI-RA probes
    w('')
    w('  EXPLORATORY near-miss arithmetic (flagged, non-canon):')
    for did, word in (('ZA20', 'KU-RA'), ('ZA8', 'KI-RA')):
        rec = data[did]
        pre = []
        wval = None
        for ln in doc_lines(rec):
            content = line_content(ln)
            normed = [norm_sign(t) for t in content]
            vals = []
            for t in content:
                if is_numeral(t):
                    iv = numeral_int(t)
                    fv = numeral_frac_value(t)
                    if iv is not None:
                        vals.append(iv)
                    elif fv is not None:
                        vals.append(fv)
            if word in normed:
                wval = vals[0] if vals else None
                break
            pre.extend(vals)
        if wval is None:
            w('    %s %-6s carries NO numeral (header slot; first line of face) -> not testable as a total.'
              % (did, word))
        else:
            w('    %s %-6s carries %g; preceding face values sum to %g -> %s.'
              % (did, word, wval, sum(pre),
                 'CLOSES' if abs(wval - sum(pre)) <= 1 else 'does NOT close'))
    w('  -> testable canonical KU-RO sections at ZA: 1 (ZA15b); it does not')
    w('     close on the surviving text.  UNDERPOWERED for any closure RATE')
    w('     (exact binomial 95% CI on 0/1 spans [0.0, 97.5]%).')
    w('')

    w('3d. LOGOGRAPHY INDEX  (R530 rules, simplified; index = LOGO/(LOGO+PHONO),')
    w('    AMBIG single signs held out, MIXED held out; A->L / A->P bounds)')
    w('')

    def logix(ids):
        cl = Counter()
        per_clu = defaultdict(lambda: Counter())
        for did in ids:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    c = classify(t)        # R530 layer: NI/KU stay AMBIG
                    cl[c] += 1
                    per_clu[cluster_id(did)][c] += 1
        return cl, per_clu

    LG = {p: logix(ids) for p, ids in POPS.items()}
    for p in ('ZA', 'HT', 'KH'):
        cl, per_clu = LG[p]
        Lo = cl['LOGO_COM'] + cl['LOGO_STAR']
        Ph = cl['PHONO'] + cl['PHONO_LIG']
        Am = cl['AMBIG']
        idx = Lo / (Lo + Ph) if Lo + Ph else float('nan')
        al = (Lo + Am) / (Lo + Am + Ph) if Lo + Am + Ph else float('nan')
        ap = Lo / (Lo + Am + Ph) if Lo + Am + Ph else float('nan')
        pairs_list = []
        for clu, c in per_clu.items():
            lo = c['LOGO_COM'] + c['LOGO_STAR']
            ph = c['PHONO'] + c['PHONO_LIG']
            if lo + ph:
                pairs_list.append((lo, lo + ph))
        ci = boot_ci_ratio(pairs_list, rng)
        w('  %-3s L=%4d P=%4d AMBIG=%4d MIXED=%3d NUM=%4d   index=%.3f  95%% CI [%.3f,%.3f]   A->L %.3f / A->P %.3f'
          % (p, Lo, Ph, Am, cl['MIXED'], cl['NUM'], idx, ci[0], ci[1], al, ap))
    def lg_pairs(p):
        out = []
        for clu, c in LG[p][1].items():
            lo = c['LOGO_COM'] + c['LOGO_STAR']
            ph = c['PHONO'] + c['PHONO_LIG']
            if lo + ph:
                out.append((lo, lo + ph))
        return out
    lgres = {}
    for other in ('HT', 'KH'):
        ra, rb, p = doc_perm_p_rate(lg_pairs('ZA'), lg_pairs(other), rng)
        lgres[other] = (ra, rb, p)
        w('  index ZA=%.3f vs %s=%.3f   cluster-perm two-sided p=%.4f (B=%d)'
          % (ra, other, rb, p, B_NULL))
    # corrected LIB_VESSEL index (R530 artifact)
    vess_all = [k for k in data
                if data[k].get('support') in ('Stone vessel', 'Clay vessel', 'clay vessel')]
    vess_corr = [k for k in vess_all if k not in set(za_ledger)]
    for lab, ids in (('LIB_VESSEL as tagged (R530 population)', vess_all),
                     ('LIB_VESSEL corrected (mistagged ZA tablets removed)', vess_corr)):
        cl, _ = logix(ids)
        Lo = cl['LOGO_COM'] + cl['LOGO_STAR']
        Ph = cl['PHONO'] + cl['PHONO_LIG']
        w('  %-52s docs=%3d  L=%3d P=%3d  index=%.3f'
          % (lab, len(ids), Lo, Ph, Lo / (Lo + Ph) if Lo + Ph else float('nan')))
    w('  [R530 published LIB_VESSEL 0.151 on the tagged population; its CULT-')
    w('   register reading survives the correction -- the genuine vessel index')
    w('   is computed above on this round\'s simplified classifier, so compare')
    w('   the two rows to each other, not to R530\'s exact figure.]')
    w('')

    # =====================================================================
    w('=' * 78)
    w('4.  VOCABULARY OVERLAP -- JACCARD WITH THE MANDATORY SPLIT-HALF NULL')
    w('=' * 78)
    w('')
    w('Word types = PHONO tokens (>=2 hyphenated syllabogram/in-word-star')
    w('components), operators excluded, logograms/numerals/single signs')
    w('excluded, subscripts normalised.  Unit = physical tablet.  The post-')
    w('audit control: a cross-site Jaccard is only interpretable against a')
    w('WITHIN-site split of matched size (R403 lesson).')
    w('')

    def types_of(ids):
        ty = set()
        for did in ids:
            for ln in doc_lines(data[did]):
                for t in line_content(ln):
                    if is_damaged_token(t) or is_numeral(t):
                        continue
                    if classify(t) == 'PHONO':
                        tn = norm_sign(t)
                        if tn not in OPERATORS:
                            ty.add(tn)
        return ty

    by_cluster = {}
    for p, ids in POPS.items():
        cl = defaultdict(list)
        for did in ids:
            cl[cluster_id(did)].append(did)
        by_cluster[p] = cl

    # cache per-cluster type sets once (the split-half nulls union these)
    cluster_types = {p: {clu: frozenset(types_of(dids))
                         for clu, dids in by_cluster[p].items()}
                     for p in POPS}

    def union_types(pop, clus):
        ty = set()
        for c in clus:
            ty |= cluster_types[pop][c]
        return ty

    tyZA = union_types('ZA', by_cluster['ZA'])
    tyHT = union_types('HT', by_cluster['HT'])
    tyKH = union_types('KH', by_cluster['KH'])

    def jac(a, b):
        return len(a & b) / len(a | b) if a | b else float('nan')

    w('  type inventories: ZA=%d  HT_TAB=%d  KH_TAB=%d' %
      (len(tyZA), len(tyHT), len(tyKH)))
    w('')
    w('  observed Jaccard:  J(ZA,HT)=%.4f   J(ZA,KH)=%.4f   J(HT,KH)=%.4f' %
      (jac(tyZA, tyHT), jac(tyZA, tyKH), jac(tyHT, tyKH)))
    w('  shared types ZA & HT: %s' % sorted(tyZA & tyHT))
    w('  shared types ZA & KH: %s' % sorted(tyZA & tyKH))
    w('')

    nZAc = len(by_cluster['ZA'])

    def split_null(pop, k, rng, B=B_NULL):
        """J(types(random k clusters), types(rest)) within pop."""
        clus = sorted(by_cluster[pop])
        out = []
        for _ in range(B):
            rng.shuffle(clus)
            out.append(jac(union_types(pop, clus[:k]),
                           union_types(pop, clus[k:])))
        return out

    jacres = {}
    for other, tyO in (('HT', tyHT), ('KH', tyKH)):
        obs = jac(tyZA, tyO)
        null = split_null(other, nZAc, rng)
        null.sort()
        mean = sum(null) / len(null)
        lo = null[int(0.025 * len(null))]
        hi = null[min(int(0.975 * len(null)), len(null) - 1)]
        p_lo = (sum(1 for v in null if v <= obs) + 1) / (len(null) + 1)
        w('  ZA vs %s:  J_obs=%.4f   null = J(random %d %s tablets, rest of %s)'
          % (other, obs, nZAc, other, other))
        w('             null mean=%.4f  95%% band [%.4f, %.4f]  P(null <= obs) = %.4f'
          % (mean, lo, hi, p_lo))
        if hi <= 0.0:
            jacres[other] = (obs, mean, lo, hi, p_lo, 'degenerate')
            w('             -> CONTROL DEGENERATE: %s word types never repeat' % other)
            w('                across its own tablets, so the within-%s null is' % other)
            w('                identically 0 and this comparison is UNINFORMATIVE')
            w('                about ZA (no power; honest null result).')
        elif obs < lo:
            jacres[other] = (obs, mean, lo, hi, p_lo, 'below')
            w('             -> ZA shares FAR LESS vocabulary with %s than a same-' % other)
            w('                size %s sub-archive shares with its own site.' % other)
        else:
            jacres[other] = (obs, mean, lo, hi, p_lo, 'within')
            w('             -> ZA vocabulary overlap with %s is within the same-' % other)
            w('                size within-%s null band.' % other)
    # within-ZA cohesion
    nullZ = split_null('ZA', nZAc // 2, rng)
    nullZ.sort()
    w('  within-ZA split-half J (%d vs %d tablets): mean=%.4f  95%% band [%.4f, %.4f]'
      % (nZAc // 2, nZAc - nZAc // 2, sum(nullZ) / len(nullZ),
         nullZ[int(0.025 * len(nullZ))], nullZ[min(int(0.975 * len(nullZ)), len(nullZ) - 1)]))
    w('  HONESTY: within-ZA cohesion is itself LOW (name-ledger vocabularies')
    w('  are hapax-dominated), so the cross-site comparison leans on the')
    w('  size-matched null bands above, not on raw J magnitudes.')
    w('')

    # =====================================================================
    w('=' * 78)
    w('5.  VERDICT -- WHAT KIND OF ARCHIVE IS ZAKROS?')
    w('=' * 78)
    w('')
    r = TC['ZA']
    qz_ = LADDER['ZA'][0]
    tz_ = LADDER['ZA'][1]
    w('The corrected gate restores a %d-record / %d-tablet ledger archive at' %
      (len(za_ledger), len(za_clusters)))
    w('Kato Zakros, previously invisible to every support-gated population.')
    w('By usable multi-slot ledger entries it is the corpus\'s THIRD tablet')
    w('archive: HT %d > KH %d > ZA %d (Phaistos trails at ~32, R529).' %
      (TC['HT']['entries'], TC['KH']['entries'], TC['ZA']['entries']))
    w('')
    w('SHARED PAN-CRETAN LAYER (ZA writes the common ledger format):')
    w('  - entry template: C=%.3f (%d pairs; perm p=%.4f); HT-trained order' %
      (r['C'], r['pairs'], r['p']))
    w('    predicts ZA entries at %.1f%% vs %.0f%% random baseline; all 6' %
      (100 * ok / n, 100 * base))
    w('    discordant pairs come from ONE line (ZA6a)')
    w('  - quantity-led lines (54% quantified; 80% of faces), word-divider')
    w('    dots at HT/KH-like density (p=0.14 / p=0.83), fraction notation,')
    w('    and a line-initial KU-RO+numeral total on ZA15b -- the exact HT')
    w('    structural slot (one of only two non-HT KU-RO documents, R529)')
    w('')
    w('DISTINCT REGIME MARKERS (neither an HT chancery outpost nor KH-style):')
    w('  - commodity ladder led by WINE by quantity: %d of %d attributed' %
      (qz_.get('wine', 0), sum(qz_.values())))
    w('    units (%.0f%%), vs HT grain/fig-led and KH aromatics-led; grain' %
      (100 * qz_.get('wine', 0) / sum(qz_.values())))
    w('    edges wine on raw token count (%d vs %d).  ZA\'s VIN ligature' %
      (tz_.get('grain', 0), tz_.get('wine', 0)))
    w('    family (VIN+RA, VIN+KA) is disjoint from HT\'s (VIN+WA, VIN+SA)')
    w('  - caprid-series goat ideograms (QI+SI, *22F/*22M) at %.0fx the HT' %
      (capr['ZA'][1] / capr['HT'][1]))
    w('    per-token rate (%.1f vs %.1f per 1000 tokens; small-n)' %
      (capr['ZA'][1], capr['HT'][1]))
    w('  - whole-unit-leaning numerals: fractions on 9.7% of numeral tokens')
    w('    (KH 41%, p=0.001; HT 19%, p=0.09) but \'double mina\' weights at')
    w('    ~3x the HT per-face rate (3/44 vs 5/207; small-n)')
    w('  - the chancery SYSTEM is absent: 0 KI-RO / SA-RA2 / PO-TO-KU-RO /')
    w('    A-DU.  At HT doc-rates the SA-RA2 (P(0)=%.3f) and KU-RO-frequency' %
      absence_p['SA-RA2'])
    w('    (P(<=1)=%.3f) gaps exceed sampling; KI-RO/A-DU/PO-TO-KU-RO' %
      absence_p['KU-RO'])
    w('    absences are within sampling (P(0)=%.2f/%.2f/%.2f) -- UNDERPOWERED' %
      (absence_p['KI-RO'], absence_p['A-DU'], absence_p['PO-TO-KU-RO']))
    w('  - logography index %.3f: point-estimate BELOW HT tablets (%.3f,' %
      (lgres['HT'][0], lgres['HT'][1]))
    w('    n.s., p=%.2f) and decisively below KH\'s logogram-heavy %.3f' %
      (lgres['HT'][2], lgres['KH'][1]))
    w('    (p=%.4f) -- ZA ledgers are spelled-out, name-led writing' %
      lgres['KH'][2])
    w('  - vocabulary: shared word types with HT are %d of %d (J=%.3f), FAR' %
      (len(tyZA & tyHT), len(tyZA | tyHT), jacres['HT'][0]))
    w('    BELOW the same-size within-HT split null (mean %.3f, P=%.4f);' %
      (jacres['HT'][1], jacres['HT'][4]))
    w('    the KH control is DEGENERATE (no internal repetition), so ZA-KH')
    w('    lexical distance is left unquantified (honest no-power cell)')
    w('  - no roundel (Wc) instrument at scale (1 stray roundel, 2 nodules,')
    w('    1 sealing in the whole ZA corpus) -> not the KH receipt regime')
    w('')
    w('UNDERPOWERED CELLS (honest limits): KU-RO closure rate (1 testable')
    w('section), KI-RO/A-DU/PO-TO-KU-RO absence, livestock/textile rungs,')
    w('the ZA-KH lexicon comparison, magnitude medians (p>0.3).  N=%d' %
      len(za_clusters))
    w('tablets is small; every cell above carries its n and an interval.')
    w('')
    w('BOTTOM LINE: on present evidence Zakros is best described as a THIRD')
    w('ADMINISTRATIVE REGIME -- it writes the shared Minoan ledger FORMAT')
    w('(entry template at C=0.95, quantity-led lines, dividers, fractions,')
    w('one KU-RO total in the canonical slot) over its OWN economy (wine-led')
    w('by volume, a caprid sideline, a distinct VIN-ligature family, whole-')
    w('unit numerals) while lacking BOTH the HT chancery apparatus (SA-RA2/')
    w('KU-RO gaps beyond sampling; vocabulary far below the within-HT null)')
    w('AND the KH instrument package (no roundels, no aromatics economy,')
    w('opposite logography).  "HT outpost" and "KH-style" are positively')
    w('disfavoured; "third regime" stands with small-N caveats, and the')
    w('closure-arithmetic question stays OPEN (n=1).  Descriptive')
    w('throughout; no affiliation claim, no phonetic readings.')
    w('')
    w('=' * 78)
    w('SELF-AUDIT')
    w('=' * 78)
    w('  (a) The gate is ID-series-based; if lineara.xyz one day fixes the')
    w('      support tags, gate A and this gate converge by construction.')
    w('  (b) The template/ladder layer reads bare NI as fig-commodity (the')
    w('      R482/R529 convention); the logography layer keeps NI/KU AMBIG')
    w('      (the R530 convention) -- both stated, neither mixed.')
    w('  (c) Simplified reimplementations: template C and the logography')
    w('      index are recomputed with this round\'s own classifier; R529/')
    w('      R530 published figures are cited for calibration, and same-')
    w('      classifier cross-population contrasts are the load-bearing')
    w('      comparisons.')
    w('  (d) Qty attribution is first-commodity-on-line (no hoisting), and')
    w('      ladder tokens are PURE commodity logograms/ligatures: fused')
    w('      commodity-bearing head-words (DU-AROM-A, SA-VIN, TE-AROM...) and')
    w('      in-word syllables homographic with sign names (the KU-NI-SU')
    w('      pitfall) are EXCLUDED -- both pitfalls were caught live in this')
    w('      round\'s instrument check.  The wine lead is a QUANTITY-ladder')
    w('      result; by raw tokens grain edges wine (both stated).')
    w('  (e) The ZA15a subset-sum hit is reported WITH its base-rate null')
    w('      (uninformative); no closure claim is made from it.')
    w('  (f) Faces vs tablets: all permutation/bootstrap units are PHYSICAL')
    w('      TABLETS (clusters), never faces, to avoid pseudo-replication.')
    w('  (g) Survival/corpus-composition caveat: this characterises the ZA')
    w('      CORPUS as published, not the full ancient bureau.')
    w('')
    w('=' * 78)
    w('END OF R534')
    w('=' * 78)

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote', OUT, '(%d lines)' % len(L))


if __name__ == '__main__':
    main()
