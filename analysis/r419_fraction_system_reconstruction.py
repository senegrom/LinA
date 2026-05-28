"""R419: Reconstruct the Linear A FRACTION / METROGRAM unit-value system from
arithmetic closure (builds on R397, the program's most robust result).

================================ METHOD ===============================
R397 verified KU-RO = section-total via arithmetic closure (60% close at
+/-1; 48% close EXACTLY; observed/null ~4-6x).  If KU-RO=total holds, then
on tablets where the line items (including fractions) sum to the KU-RO
total, the *values* of the fraction signs are constrained by arithmetic.

CRUCIAL DATA STRUCTURE.  The lineara.xyz corpus stores two parallel token
streams per inscription:
  * transliteratedWords / translatedWords : the EDITORIAL decimal reading,
        e.g. the metrogram J is rendered '¹⁄₂' (= the published value).
  * words                                 : the RAW Linear A glyph stream,
        where the same sign is the codepoint U+10746 (LINEAR A SIGN A707 J).

The Linear A FRACTION block is U+10740..U+10755.  The Unicode *names* carry
the conventional Younger/Bennett letters:
   U+10740 A701 A   U+10741 A702 B   U+10742 A703 D   U+10743 A704 E
   U+10744 A705 F   U+10745 A706 H   U+10746 A707 J   U+10747 A708 K
   U+10748 A709 L   U+10749 A709-2 L2  U+10753 A717 DD  U+1074E A711 X
   U+10755 A732 JE  (J+E ligature)  ...

We do NOT trust the editorial decimal values.  Instead we treat each base
glyph's value as an UNKNOWN and extract linear constraints purely from the
arithmetic of closing tablets, using an EXACT integer observable:

   For a KU-RO section,  sum_items(W_i + Frac_i) == W_total + Frac_total
   =>  sum_items(Frac_i) - Frac_total  ==  W_total - sum_items(W_i)   [= R]

   The right-hand side R is computed from WHOLE NUMBERS ONLY, so it is an
   exact, assumption-free observable.  The left-hand side is a linear form
   in the unknown glyph-values.  Each closing section therefore yields one
   exact linear equation  sum_g coeff_g * value(g) = R  over the unknowns.

We then:
  (a) bound/solve any glyph that is the SOLE unknown in some equation
      (single-unknown closure -> a direct numeric value);
  (b) run exact (Fraction) Gaussian elimination on the full system to see
      what is jointly determined;
  (c) cross-check the arithmetic-derived values against the standard
      literature values (Schoep 2002 / Younger 2000 / Bennett) and the
      lineara.xyz editorial values;
  (d) report a per-sign confidence: PINNED (>=2 independent single-unknown
      sections agree) / BOUNDED (1 single-unknown section, or interval only)
      / LITERATURE-ONLY (attested but never arithmetically isolated).

Closure tolerance follows R397: a section "closes" when the editorial
arithmetic |sigma - KU-RO| <= 1.0.  But the CONSTRAINT we extract is the
exact integer residual R; we only admit a section to the constraint system
when its whole-number bookkeeping is internally consistent (see below).

Stdlib only.  No numpy.  Python 3.12+.
"""
import json
import sys
import unicodedata
from fractions import Fraction
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT = 'E:/OneDrive/Coding/LinA/analysis/r419_fraction_system_reconstruction_results.txt'

# Linear A FRACTION sign block.
FRAC_LO = 0x10740
FRAC_HI = 0x10755
DAMAGE = '\U0001076b'

# Conventional Younger/Bennett letter per codepoint (from the Unicode name).
# We also keep the published literature value(s) to cross-check against.
# Literature columns:
#   schoep    : Schoep 2002 (most-cited synthesis)
#   younger   : Younger 2000- (lineara.info)
#   linearaxyz: the editorial value the corpus itself assigns (decimal stream)
# A value of None = the author does not commit / sign not in that scheme.
LIT = {
    0x10740: dict(letter='A',   schoep=None,           younger=None,           note='A701; rare, ~1/6 guess'),
    0x10741: dict(letter='B',   schoep=Fraction(1, 3), younger=Fraction(1, 3), note='A702'),
    0x10742: dict(letter='D',   schoep=Fraction(1, 5), younger=Fraction(1, 5), note='A703'),
    0x10743: dict(letter='E',   schoep=Fraction(1, 4), younger=Fraction(1, 4), note='A704'),
    0x10744: dict(letter='F',   schoep=Fraction(1, 8), younger=Fraction(1, 8), note='A705'),
    0x10745: dict(letter='H',   schoep=None,           younger=Fraction(1, 6), note='A706; ~1/6'),
    0x10746: dict(letter='J',   schoep=Fraction(1, 2), younger=Fraction(1, 2), note='A707; the canonical 1/2'),
    0x10747: dict(letter='K',   schoep=Fraction(1, 16),younger=Fraction(1, 16),note='A708'),
    0x10748: dict(letter='L',   schoep=None,           younger=None,           note='A709; uncertain'),
    0x10749: dict(letter='L2',  schoep=None,           younger=None,           note='A709-2; uncertain'),
    0x1074B: dict(letter='L4',  schoep=None,           younger=None,           note='A709-4; uncertain'),
    0x1074C: dict(letter='L6',  schoep=None,           younger=None,           note='A709-6; uncertain'),
    0x1074D: dict(letter='W',   schoep=None,           younger=None,           note='A710; uncertain'),
    0x1074E: dict(letter='X',   schoep=None,           younger=None,           note='A711; editorial 0.3?'),
    0x1074F: dict(letter='Y',   schoep=None,           younger=None,           note='A712; ~1/4?'),
    0x10753: dict(letter='DD',  schoep=None,           younger=None,           note='A717 "double mina"'),
    0x10755: dict(letter='JE',  schoep=Fraction(3, 4), younger=Fraction(3, 4), note='A732 = J+E ligature'),
}

# Ligature decomposition: a multi-glyph fraction token is the SUM of its parts
# (additive metrogram notation).  JE (A732) is itself a unit ligature but
# equals J+E; we keep JE as its own unknown AND record the ligature identity
# JE = J + E as an extra constraint (tested, not assumed).
LIGATURE_IDENTITIES = [
    # (composite_codepoint, [part_codepoints])  -- additive identity to TEST
    (0x10755, [0x10746, 0x10743]),  # JE ?= J + E
]

# Reference value per glyph (Schoep, else Younger, else None).  Used ONLY as a
# closure GATE: a section constrains fraction VALUES only if its fraction
# bookkeeping is EXACT under these reference values (the fractional residual is
# essentially zero).  R397's +/-1 tolerance is for whole-unit scribal slop; for
# fraction-VALUE reconstruction that slop is fatal -- it lets a section "close"
# while absorbing a 0.5-0.75 fraction error (e.g. HT9a: 2J+E demands 2 but the
# editorial fractions sum to only 1.25; the +/-1 envelope hides a 0.75 fraction
# discrepancy).  We therefore require EXACT fractional closure (FRAC_EXACT_TOL)
# to admit an equation; a section that only closes within +/-1 is reported as a
# WHOLE-UNIT-ONLY closure that does NOT pin fractions.
FRAC_EXACT_TOL = 1e-9   # exact fractional closure required to constrain values
WHOLE_TOL = 1.0         # R397 whole-unit closure envelope (reported, not used to pin)
REF_VALUE = {}
for _cp, _d in LIT.items():
    _v = _d.get('schoep')
    if _v is None:
        _v = _d.get('younger')
    REF_VALUE[_cp] = _v  # may be None (uncommitted)


def ref_frac_sum(counter):
    """Sum reference values over a Counter{cp: mult}.  Returns (value, all_known).
    all_known is False if any glyph in the counter has no reference value."""
    total = Fraction(0)
    all_known = True
    for cp, m in counter.items():
        rv = REF_VALUE.get(cp)
        if rv is None:
            all_known = False
            continue
        total += rv * m
    return total, all_known


def glyph_letter(cp):
    return LIT.get(cp, {}).get('letter', 'U+{:05X}'.format(cp))


def is_frac_glyph(t):
    """A token consisting solely of Linear A fraction-block codepoints."""
    return isinstance(t, str) and t != '' and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


def is_int_tok(t):
    if not isinstance(t, str):
        return False
    try:
        int(t)
        return True
    except ValueError:
        return False


def glyph_value_coeffs(frac_tok):
    """Return Counter{codepoint: multiplicity} for a (possibly multi-sign)
    fraction token, treating multi-sign tokens as additive."""
    c = Counter()
    for ch in frac_tok:
        c[ord(ch)] += 1
    return c


def split_lines(stream):
    lines, cur = [], []
    for t in stream:
        if t == '\n':
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


SECTION_BREAKS = {'KI-RO', 'PO-TO-KU-RO', '—'}


def load_corpus():
    return json.load(open(CORPUS, encoding='utf-8'))


# --------------------------------------------------------------------------
# 1+2.  Fraction inventory.
# --------------------------------------------------------------------------
def build_inventory(data):
    """Inventory raw fraction glyphs: frequency, commodities, whole-number ctx.

    We align transliteratedWords (editorial; carries commodity logograms and
    whole numbers) with words (raw glyphs)."""
    glyph_freq = Counter()                  # per base glyph (single codepoint)
    token_freq = Counter()                  # per full glyph token (incl. ligatures)
    glyph_commodities = defaultdict(Counter)
    glyph_editorial = defaultdict(Counter)  # base glyph -> editorial decimal token
    glyph_wholectx = defaultdict(Counter)   # base glyph -> preceding whole number
    COMMS = ('GRA', 'OLE', 'VIN', 'OLIV', 'FIC', 'CYP', 'VIR', 'NI', 'CAP',
             'TELA', 'HIDE', '*301', '*304', '*305', '*306', '*307', '*308')

    def line_commodity(line):
        for t in line:
            if not isinstance(t, str):
                continue
            for c in COMMS:
                if t == c or t.startswith(c):
                    return c
        return None

    for kk, vv in data.items():
        tlw = vv.get('transliteratedWords', [])
        wds = vv.get('words', [])
        if len(tlw) != len(wds):
            continue
        lt = split_lines(tlw)
        lw = split_lines(wds)
        if len(lt) != len(lw):
            continue
        for dline, rline in zip(lt, lw):
            comm = line_commodity(dline)
            prev_int = None
            for dec, raw in zip(dline, rline):
                if is_int_tok(dec):
                    prev_int = int(dec)
                if is_frac_glyph(raw):
                    token_freq[raw] += 1
                    for ch in raw:
                        cp = ord(ch)
                        glyph_freq[chr(cp)] += 1
                        if comm:
                            glyph_commodities[cp][comm] += 1
                        glyph_editorial[cp][dec] += 1
                        glyph_wholectx[cp][prev_int] += 1
    return dict(glyph_freq=glyph_freq, token_freq=token_freq,
                glyph_commodities=glyph_commodities,
                glyph_editorial=glyph_editorial,
                glyph_wholectx=glyph_wholectx)


# --------------------------------------------------------------------------
# 3.  Constraint extraction via arithmetic closure.
# --------------------------------------------------------------------------
def extract_sections(data):
    """Yield one record per KU-RO section that carries >=1 fraction glyph
    anywhere in items or total.

    A record collects, for the LOCAL line-item block above the KU-RO line
    (back to the previous section boundary) and the KU-RO line itself:
        W_items   : sum of integer parts of items   (exact int)
        items_frac: Counter{codepoint: multiplicity} over item fractions
        W_total   : integer part of the KU-RO total  (exact int)
        total_frac: Counter over the KU-RO total's fractions
        damaged   : LinA damage marker present in the block
    The exact residual  R = W_total - W_items  must equal
        sum(value(items_frac)) - sum(value(total_frac))
    """
    recs = []
    for kk, vv in data.items():
        tlw = vv.get('transliteratedWords', [])
        wds = vv.get('words', [])
        if 'KU-RO' not in tlw:
            continue
        if len(tlw) != len(wds):
            continue
        lt = split_lines(tlw)
        lw = split_lines(wds)
        if len(lt) != len(lw):
            continue

        # section boundaries
        breaks = set()
        for i, ln in enumerate(lt):
            if ln and (ln[0] in SECTION_BREAKS):
                breaks.add(i)
            if any(t == '—' for t in ln):
                breaks.add(i)

        kuro_idx = [i for i, ln in enumerate(lt) if ln and ln[0] == 'KU-RO']
        prev_b = -1
        for kidx in kuro_idx:
            # block start: back to previous boundary
            block_start = prev_b + 1
            for j in range(kidx - 1, prev_b, -1):
                if j in breaks:
                    block_start = j + 1
                    break
            is_header = (kidx == 0)
            if is_header:
                block_end = len(lt)
                for j in range(kidx + 1, len(lt)):
                    if j in breaks or (lt[j] and lt[j][0] == 'KU-RO'):
                        block_end = j
                        break
                block_dec = lt[kidx + 1:block_end]
                block_raw = lw[kidx + 1:block_end]
            else:
                block_dec = lt[block_start:kidx]
                block_raw = lw[block_start:kidx]

            damaged = any(DAMAGE in t for ln in block_dec for t in ln) or \
                      any(DAMAGE in t for ln in block_raw for t in ln if isinstance(t, str))

            # accumulate item whole + fractions
            W_items = 0
            items_frac = Counter()
            item_lines = 0
            for dln, rln in zip(block_dec, block_raw):
                had_val = False
                for dec, raw in zip(dln, rln):
                    if is_int_tok(dec):
                        W_items += int(dec)
                        had_val = True
                    if is_frac_glyph(raw):
                        items_frac.update(glyph_value_coeffs(raw))
                        had_val = True
                if had_val:
                    item_lines += 1

            # KU-RO line whole + fractions
            kdec = lt[kidx]
            kraw = lw[kidx]
            W_total = 0
            total_frac = Counter()
            for dec, raw in zip(kdec, kraw):
                if is_int_tok(dec):
                    W_total += int(dec)
                if is_frac_glyph(raw):
                    total_frac.update(glyph_value_coeffs(raw))

            has_any_frac = bool(items_frac) or bool(total_frac)
            recs.append(dict(
                tablet=kk, kidx=kidx, is_header=is_header, damaged=damaged,
                W_items=W_items, items_frac=items_frac,
                W_total=W_total, total_frac=total_frac,
                item_lines=item_lines, has_any_frac=has_any_frac,
                kuro_raw=' '.join(str(t) for t in kdec),
            ))
            prev_b = kidx
    return recs


def section_equation(rec):
    """Return (coeffs, R) for the linear constraint of a section, or None.

    coeffs: dict{codepoint: net multiplicity}  (item side minus total side)
    R:      integer residual  W_total - W_items
    Equation:  sum_g coeffs[g]*value(g) = R
    """
    coeffs = Counter()
    coeffs.update(rec['items_frac'])
    for g, m in rec['total_frac'].items():
        coeffs[g] -= m
    coeffs = {g: m for g, m in coeffs.items() if m != 0}
    R = rec['W_total'] - rec['W_items']
    return coeffs, R


# --------------------------------------------------------------------------
#  Exact Gaussian elimination over Fraction (RREF).
# --------------------------------------------------------------------------
def rref(matrix, ncols):
    """Reduced row echelon form over Fraction. matrix: list of rows, each row
    length ncols+1 (augmented). Returns (rref_rows, pivot_cols)."""
    rows = [row[:] for row in matrix]
    pivots = []
    r = 0
    for c in range(ncols):
        # find pivot
        piv = None
        for rr in range(r, len(rows)):
            if rows[rr][c] != 0:
                piv = rr
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for rr in range(len(rows)):
            if rr != r and rows[rr][c] != 0:
                f = rows[rr][c]
                rows[rr] = [a - f * b for a, b in zip(rows[rr], rows[r])]
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    return rows, pivots


# --------------------------------------------------------------------------
#  Reporting.
# --------------------------------------------------------------------------
def fmt_frac(x):
    if x is None:
        return '   --'
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return '{}/{} ({:.5f})'.format(x.numerator, x.denominator, float(x))
    return str(x)


def main():
    data = load_corpus()
    out = []
    A = out.append

    A('=' * 78)
    A('R419: LINEAR A FRACTION / METROGRAM UNIT-VALUE SYSTEM')
    A('       reconstructed from arithmetic closure (builds on R397)')
    A('=' * 78)
    A('')
    A('Corpus: data/lineara.xyz/inscriptions.json ({} entries)'.format(len(data)))
    A('')
    A('Two parallel token streams are exploited per inscription:')
    A('  transliteratedWords -> editorial DECIMAL reading of each metrogram')
    A('  words               -> RAW Linear A glyph (Unicode FRACTION block')
    A('                          U+10740..U+10755; the Unicode name carries the')
    A('                          conventional Younger/Bennett letter A/B/D/E/F/J...)')
    A('')
    A('We treat each base glyph value as an UNKNOWN and constrain it ONLY from')
    A('arithmetic, via the exact integer residual of each closing KU-RO section:')
    A('   sum_items(Frac) - Frac_total  =  W_total - sum_items(W)  [= R, exact int]')
    A('')

    # ---- 1+2 INVENTORY ----
    inv = build_inventory(data)
    A('=' * 78)
    A('PART 1-2.  FRACTION / METROGRAM SIGN INVENTORY (raw glyphs)')
    A('=' * 78)
    A('')
    A('Base single-glyph fraction signs attested (codepoint / Younger letter /')
    A('frequency / editorial decimal / top commodities / whole-number contexts):')
    A('')
    base_glyphs = sorted(inv['glyph_freq'].items(), key=lambda kv: -kv[1])
    for ch, freq in base_glyphs:
        cp = ord(ch)
        letter = glyph_letter(cp)
        try:
            uname = unicodedata.name(ch)
        except ValueError:
            uname = '?'
        ed = inv['glyph_editorial'][cp].most_common(3)
        comms = inv['glyph_commodities'][cp].most_common(5)
        wholes = inv['glyph_wholectx'][cp].most_common(6)
        A('  U+{:05X}  letter={:<3}  freq={:<3}  [{}]'.format(cp, letter, freq, uname))
        A('       editorial decimal : {}'.format(ed))
        A('       commodities       : {}'.format(comms if comms else '(none tagged)'))
        A('       whole-number ctx  : {}'.format(wholes))
    A('')
    A('Multi-sign (ligature / additive) fraction tokens attested:')
    multi = sorted([(t, c) for t, c in inv['token_freq'].items() if len(t) > 1],
                   key=lambda kv: -kv[1])
    for t, c in multi:
        parts = ' + '.join(glyph_letter(ord(ch)) for ch in t)
        A('  {!r:10} freq={:<3}  = {}'.format(t, c, parts))
    A('')

    # ---- 3 CONSTRAINT EXTRACTION ----
    recs = extract_sections(data)
    frac_recs = [r for r in recs if r['has_any_frac']]
    A('=' * 78)
    A('PART 3.  CONSTRAINT EXTRACTION (arithmetic closure)')
    A('=' * 78)
    A('')
    A('KU-RO sections carrying >=1 fraction glyph (items or total): {}'.format(len(frac_recs)))
    A('')
    A('For each, the EXACT linear constraint  sum_g coeff_g*value(g) = R  is')
    A('derived from whole numbers only.  A section passes the CLOSURE GATE (and')
    A('is admitted as a genuine value-constraint) when ALL of:')
    A('  - it is not damaged,')
    A('  - it has >=1 item line and a numeric total,')
    A('  - it is not a HEADER (announce-then-list) section,')
    A('  - it has a net fraction term (otherwise the fractions cancel: no info),')
    A('  - its fraction bookkeeping closes EXACTLY under reference values')
    A('    (|LHS-R| < {:g}), OR every glyph is a single unknown whose exact'.format(FRAC_EXACT_TOL))
    A('    solution R/coeff is itself a plausible unit fraction.')
    A('A section that closes only within +/-1 (R397 whole-unit slop) but NOT')
    A('exactly in its fractions (e.g. HT9a: 2J+E demands 2.0 but editorial')
    A('fractions sum to 1.25) is reported as WHOLE-ONLY and does NOT pin')
    A('fraction values -- the +/-1 envelope is hiding the fraction discrepancy.')
    A('Single-unknown exact sections directly yield value(g) = R / coeff_g.')
    A('')

    equations = []          # genuine value-constraints fed to the joint solver
    single_solutions = defaultdict(list)  # codepoint -> list of (value, tablet)
    whole_only_secs = []    # close within +/-1 but not exact in fractions
    mismatch_secs = []      # fail even the +/-1 envelope

    def plausible_unit_fraction(v):
        """v is a Fraction. Accept 0<v<1 with small denominator, or exact match
        to any reference value, as a 'plausible' single-unknown solution."""
        if v <= 0 or v >= 1:
            return False
        if v.denominator <= 20:
            return True
        return v in set(x for x in REF_VALUE.values() if x is not None)

    for r in frac_recs:
        coeffs, R = section_equation(r)
        reason = ''
        testable = True
        if r['damaged']:
            testable, reason = False, 'damaged block'
        elif r['is_header']:
            testable, reason = False, 'HEADER section'
        elif r['item_lines'] == 0:
            testable, reason = False, 'no item lines'
        elif not coeffs:
            testable, reason = False, 'fractions cancel (net 0): no info'

        lhs_ref, all_known = ref_frac_sum(coeffs)
        resid = abs(float(lhs_ref) - R) if all_known else None
        is_single = (len(coeffs) == 1)
        exact_close = testable and all_known and resid is not None and resid < FRAC_EXACT_TOL
        whole_close = testable and all_known and resid is not None and resid <= WHOLE_TOL

        single_val = None
        single_ok = False
        if testable and is_single:
            (g, m), = coeffs.items()
            single_val = Fraction(R, 1) / m
            single_ok = plausible_unit_fraction(single_val)

        if not testable:
            status = 'SKIP'
        elif exact_close:
            status = 'ADMITTED-EXACT'
        elif is_single and single_ok:
            status = 'ADMITTED-DEFINES'
        elif whole_close:
            status = 'WHOLE-ONLY'      # closes +/-1 but fractions do not pin
        else:
            status = 'MISMATCH'

        A('-' * 78)
        A('  {}   KU-RO line idx={}   {}'.format(r['tablet'], r['kidx'],
                                                 ('[' + reason + ']') if reason else ''))
        A('    W_items(sum int items) = {:>6}   item fractions = {}'.format(
            r['W_items'], _coeff_str(r['items_frac'])))
        A('    W_total(KU-RO int)     = {:>6}   total fractions = {}   (raw: {})'.format(
            r['W_total'], _coeff_str(r['total_frac']), r['kuro_raw']))
        A('    residual R = W_total - W_items = {}'.format(R))
        A('    constraint: {} = {}'.format(_eq_str(coeffs), R))
        if testable and coeffs:
            if all_known:
                A('    ref-value LHS = {}   |LHS - R| = {:.4f}'.format(
                    fmt_frac(lhs_ref), resid))
            else:
                A('    ref-value LHS : NOT computable (a glyph has no reference value)')
        if status in ('ADMITTED-EXACT', 'ADMITTED-DEFINES'):
            equations.append((coeffs, R, r['tablet']))
            if is_single:
                single_solutions[(coeffs and next(iter(coeffs)))].append((single_val, r['tablet']))
                A('    >>> SINGLE-UNKNOWN: value({}) = {}'.format(
                    glyph_letter(next(iter(coeffs))), fmt_frac(single_val)))
        elif status == 'WHOLE-ONLY':
            whole_only_secs.append((r['tablet'], _eq_str(coeffs), R, float(lhs_ref)))
        elif status == 'MISMATCH':
            mismatch_secs.append((r['tablet'], _eq_str(coeffs), R,
                                  float(lhs_ref) if all_known else None))
        A('    status: {}'.format(status))
    A('')
    A('Admitted (exact/defining) value-constraints: {}'.format(len(equations)))
    A('Whole-unit-only closures (do NOT pin fractions): {}'.format(len(whole_only_secs)))
    A('Hard mismatches: {}'.format(len(mismatch_secs)))
    if whole_only_secs:
        A('')
        A('WHOLE-UNIT-ONLY sections (close +/-1 but fractions unpinned, excluded):')
        for tab, eqs, R, lhs in whole_only_secs:
            A('  {:<14} {} = {}   (ref-LHS={:.3f}, fraction gap={:.3f})'.format(
                tab, eqs, R, lhs, abs(lhs - R)))
    if mismatch_secs:
        A('')
        A('HARD MISMATCH sections (exceed +/-1, excluded):')
        for tab, eqs, R, lhs in mismatch_secs:
            A('  {:<14} {} = {}   (ref-LHS={})'.format(
                tab, eqs, R, '{:.3f}'.format(lhs) if lhs is not None else 'n/a'))
    A('')

    # ---- 4+5 PER-SIGN: single-unknown solutions, redundancy, confidence ----
    A('=' * 78)
    A('PART 4-5.  PER-SIGN ARITHMETIC RESULT, REDUNDANCY & LITERATURE CROSS-CHECK')
    A('=' * 78)
    A('')

    # also tally how many equations each glyph participates in (any coeff)
    participation = Counter()
    for coeffs, R, tab in equations:
        for g in coeffs:
            participation[g] += 1

    confidence = {}
    derived = {}
    all_glyphs = sorted(inv['glyph_freq'], key=lambda ch: -inv['glyph_freq'][ch])
    for ch in all_glyphs:
        cp = ord(ch)
        letter = glyph_letter(cp)
        lit = LIT.get(cp, {})
        sols = single_solutions.get(cp, [])
        vals = [v for v, _ in sols]
        n_single = len(sols)
        n_part = participation.get(cp, 0)
        # determine arithmetic value + confidence
        distinct_vals = sorted(set(vals))
        if n_single >= 2 and len(distinct_vals) == 1:
            conf = 'PINNED'
            dv = distinct_vals[0]
        elif n_single >= 2 and len(distinct_vals) > 1:
            conf = 'CONFLICT'
            dv = None
        elif n_single == 1:
            conf = 'BOUNDED'
            dv = distinct_vals[0]
        elif n_part >= 1:
            conf = 'COUPLED-ONLY'   # appears in equations but never isolated
            dv = None
        else:
            conf = 'LITERATURE-ONLY'
            dv = None
        confidence[cp] = conf
        derived[cp] = dv

        sch = lit.get('schoep')
        yng = lit.get('younger')
        ed = inv['glyph_editorial'][cp].most_common(1)
        ed_tok = ed[0][0] if ed else '?'

        # verdict vs literature
        verdict = ''
        if dv is not None:
            ref = sch if sch is not None else yng
            if ref is not None:
                if dv == ref:
                    verdict = 'CONFIRMS literature ({})'.format(fmt_frac(ref))
                else:
                    verdict = 'REFUTES literature ({} != derived {})'.format(
                        fmt_frac(ref), fmt_frac(dv))
            else:
                verdict = 'literature uncommitted; arithmetic gives {}'.format(fmt_frac(dv))
        else:
            if conf == 'COUPLED-ONLY':
                verdict = 'under-determined (coupled in {} eqn(s), never isolated)'.format(n_part)
            else:
                verdict = 'under-determined (no isolating equation)'

        A('  SIGN {} (U+{:05X})  freq={}'.format(letter, cp, inv['glyph_freq'][ch]))
        A('    single-unknown solutions : {}'.format(
            [(fmt_frac(v), t) for v, t in sols] if sols else '(none)'))
        A('    appears in (admitted) eqns: {}'.format(n_part))
        A('    ARITHMETIC value          : {}'.format(fmt_frac(dv)))
        A('    CONFIDENCE                : {}'.format(conf))
        A('    Schoep 2002 / Younger     : {} / {}'.format(fmt_frac(sch), fmt_frac(yng)))
        A('    lineara.xyz editorial     : {}'.format(ed_tok))
        A('    VERDICT                   : {}'.format(verdict))
        A('')

    # ---- ligature identity test ----
    A('-' * 78)
    A('LIGATURE / ADDITIVE IDENTITY CHECK')
    A('-' * 78)
    for comp, parts in LIGATURE_IDENTITIES:
        comp_v = derived.get(comp)
        part_vs = [derived.get(p) for p in parts]
        pstr = ' + '.join(glyph_letter(p) for p in parts)
        if comp_v is not None and all(v is not None for v in part_vs):
            lhs = comp_v
            rhs = sum(part_vs, Fraction(0))
            ok = 'HOLDS' if lhs == rhs else 'FAILS'
            A('  {} ?= {}  :  {} ?= {}  -> {}'.format(
                glyph_letter(comp), pstr, fmt_frac(lhs), fmt_frac(rhs), ok))
        else:
            # fall back to literature for the identity check
            lit_comp = LIT.get(comp, {}).get('schoep') or LIT.get(comp, {}).get('younger')
            lit_parts = [LIT.get(p, {}).get('schoep') or LIT.get(p, {}).get('younger') for p in parts]
            if lit_comp is not None and all(v is not None for v in lit_parts):
                rhs = sum(lit_parts, Fraction(0))
                ok = 'HOLDS' if lit_comp == rhs else 'FAILS'
                A('  {} ?= {}  (literature values): {} ?= {} -> {}'.format(
                    glyph_letter(comp), pstr, fmt_frac(lit_comp), fmt_frac(rhs), ok))
            else:
                A('  {} ?= {}  : not testable (a value is undetermined)'.format(
                    glyph_letter(comp), pstr))
    A('')

    # ---- joint Gaussian elimination over the whole admitted system ----
    A('-' * 78)
    A('JOINT EXACT GAUSSIAN ELIMINATION OVER ALL ADMITTED EQUATIONS')
    A('-' * 78)
    glyph_index = {}
    for coeffs, R, tab in equations:
        for g in coeffs:
            if g not in glyph_index:
                glyph_index[g] = len(glyph_index)
    ncols = len(glyph_index)
    if ncols and equations:
        matrix = []
        for coeffs, R, tab in equations:
            row = [Fraction(0)] * (ncols + 1)
            for g, m in coeffs.items():
                row[glyph_index[g]] = Fraction(m)
            row[ncols] = Fraction(R)
            matrix.append(row)
        rows, pivots = rref(matrix, ncols)
        inv_index = {v: k for k, v in glyph_index.items()}
        A('  unknowns in system: {}'.format(
            ', '.join(glyph_letter(inv_index[i]) for i in range(ncols))))
        A('  rank = {} of {} unknowns'.format(len(pivots), ncols))
        # uniquely determined = pivot column whose row has no other free vars
        for ri in range(len(pivots)):
            row = rows[ri]
            pc = pivots[ri]
            others = [c for c in range(ncols) if c != pc and row[c] != 0]
            if not others:
                A('    SOLVED: value({}) = {}'.format(
                    glyph_letter(inv_index[pc]), fmt_frac(row[ncols])))
            else:
                rel = ' '.join('{:+} {}'.format(row[c], glyph_letter(inv_index[c]))
                               for c in others)
                A('    RELATION: {} = {} - ({})'.format(
                    glyph_letter(inv_index[pc]), fmt_frac(row[ncols]), rel.strip()))
        # consistency: any zero-row with nonzero RHS?
        contradiction = False
        for row in rows:
            if all(x == 0 for x in row[:ncols]) and row[ncols] != 0:
                contradiction = True
        A('  system consistency: {}'.format(
            'CONTRADICTION (over-constrained, scribal/parse noise)' if contradiction
            else 'CONSISTENT'))
    else:
        A('  (no admitted multi-term equations)')
    A('')

    # ---- 6 HONEST ASSESSMENT ----
    n_pinned = sum(1 for c in confidence.values() if c == 'PINNED')
    n_bounded = sum(1 for c in confidence.values() if c == 'BOUNDED')
    n_coupled = sum(1 for c in confidence.values() if c == 'COUPLED-ONLY')
    n_litonly = sum(1 for c in confidence.values() if c == 'LITERATURE-ONLY')
    n_conflict = sum(1 for c in confidence.values() if c == 'CONFLICT')
    n_total = len(confidence)

    A('=' * 78)
    A('PART 6.  HONEST ASSESSMENT (R410 discipline)')
    A('=' * 78)
    A('')
    A('Distinct base fraction signs attested in corpus : {}'.format(n_total))
    A('  PINNED   (>=2 single-unknown sections agree)  : {}'.format(n_pinned))
    A('  BOUNDED  (exactly 1 isolating section)         : {}'.format(n_bounded))
    A('  COUPLED  (in eqns but never isolated)          : {}'.format(n_coupled))
    A('  CONFLICT (isolating sections disagree)         : {}'.format(n_conflict))
    A('  LIT-ONLY (attested, never in any equation)     : {}'.format(n_litonly))
    A('')
    pinned_letters = [glyph_letter(cp) for cp, c in confidence.items() if c == 'PINNED']
    bounded_letters = [glyph_letter(cp) for cp, c in confidence.items() if c == 'BOUNDED']
    A('Signs arithmetically PINNED : {}'.format(', '.join(pinned_letters) or '(none)'))
    A('Signs arithmetically BOUNDED: {}'.format(', '.join(bounded_letters) or '(none)'))
    A('')
    A('Arithmetic closure was only ~60% at +/-1 unit (R397). On NON-closing or')
    A('damaged sections the fraction values cannot be constrained. The corpus')
    A('therefore PINS only the signs above; everything else rests on the')
    A('lineara.xyz editorial assignment and/or Schoep/Younger assertion.')
    A('')
    A('BOTTOM LINE')
    A('-' * 11)
    n_arith = n_pinned + n_bounded
    A('Of {} attested fraction signs, {} are arithmetically constrained'.format(n_total, n_arith))
    A('({} PINNED + {} BOUNDED); the remaining {} are literature/editorial-only.'.format(
        n_pinned, n_bounded, n_total - n_arith))
    A('This is a SMALL but genuinely-arithmetic result, NOT a full reconstruction.')
    A('')

    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))

    # stdout summary
    sys.stdout.write(
        'Wrote {}\n'.format(OUT) +
        '  attested base fraction signs: {}\n'.format(n_total) +
        '  fraction-bearing KU-RO sections: {}\n'.format(len(frac_recs)) +
        '  admitted equations: {}\n'.format(len(equations)) +
        '  PINNED={} BOUNDED={} COUPLED={} CONFLICT={} LIT-ONLY={}\n'.format(
            n_pinned, n_bounded, n_coupled, n_conflict, n_litonly) +
        '  PINNED signs : {}\n'.format(', '.join(pinned_letters) or '(none)') +
        '  BOUNDED signs: {}\n'.format(', '.join(bounded_letters) or '(none)')
    )


def _coeff_str(counter):
    if not counter:
        return '{}'
    return '{' + ', '.join('{}x{}'.format(glyph_letter(g), m) for g, m in sorted(counter.items())) + '}'


def _eq_str(coeffs):
    if not coeffs:
        return '0'
    terms = []
    for g, m in sorted(coeffs.items()):
        terms.append('{:+d}*{}'.format(m, glyph_letter(g)))
    return ' '.join(terms)


if __name__ == '__main__':
    main()
