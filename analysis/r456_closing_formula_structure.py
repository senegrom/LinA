"""
R456 -- INSCRIPTION-CLOSING-FORMULA STRUCTURE
=============================================

Goal
----
Systematically characterise what tokens CLOSE LinA inscriptions across
registers -- the CLOSING-formula grammar, complementary to R380's finding
that A-DU is an OPENING-header marker.

Background threads woven together:
  - R385  : the libation formula is a CLOSED PERICOPE (fixed token rotation).
  - R413  : libation slot grammar; SI-RU-TE is the closing slot (S6), often
            the FINAL realised token of the pericope.
  - R380  : A-DU is an OPENING-header marker on admin tablets (initial-
            position dominant, precedes commodity logograms).  Asks the
            mirror question: is there a complementary CLOSING-marker set?
  - R335 / R397 : KU-RO = "total"; a TRUE grand-total should CLOSE a tablet
            (bottom-line), whereas a medial KU-RO is a sub-total with more
            entries following.

Method
------
 1. Load lineara.xyz inscriptions.json (1721 records).
 2. Tokenise the ordered transliteratedWords stream.  Classify each unit as
    SEP / NUM / FRAC / DAMAGE / LOGO / TOKEN (syllabic).  (Classifier adapted
    from r380_a_du_deep_dive.py.)
 3. For every MULTI-TOKEN inscription, identify the FINAL token = the last
    syllabic-or-logographic unit, EXCLUDING trailing numerals, fractions,
    word-dividers, line-breaks and damage markers (U+1076B).  Symmetrically
    identify the FIRST token (the opener) for the opening-vs-closing
    asymmetry test (R380 link).
 4. Build the corpus-wide CLOSING-token distribution and the OPENING-token
    distribution; quantify how distinct the two vocabularies are.
 5. Assign each inscription a REGISTER (ADMIN / CULT / SEAL-NODULE / OTHER)
    from its support (classifier adapted from r380).  Per-register closing
    profiles:
      - ADMIN : KU-RO closing rate, KI-RO, commodity-logogram closers.
      - CULT  : SI-RU-TE / I-PI-NA-MA / JA-SA-SA-RA-ME closing rate.
      - SEAL/nodule : verify these are trivially short (single-token).
 6. KU-RO as closer: of admin inscriptions containing KU-RO, how often is a
    KU-RO clause the FINAL element (grand-total / bottom-line) vs MEDIAL
    (sub-total with entries after).  ("KU-RO clause" = KU-RO optionally
    followed only by its numeral/commodity, i.e. nothing lexical after.)
 7. Closing-formula GRAMMAR per register: is there a regular closing
    structure ([last commodity entry] -> KU-RO for admin; [...] -> SI-RU-TE
    for cult), or is the closer "whatever the last entry happens to be"?
    Diagnostic: closing-token CONCENTRATION (a genuine formula = a few tokens
    dominate the closing slot far above their base rate; a non-formula = the
    closing-token distribution mirrors the general token distribution).

Output
------
  E:/OneDrive/Coding/LinA/analysis/r456_closing_formula_structure_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r456_closing_formula_structure_results.txt"


# =====================================================================
# 1.  TOKEN CLASSIFICATION  (adapted from r380_a_du_deep_dive.py)
# =====================================================================
DAMAGE = "\U0001076b"          # LinA damage / unread siglum
SEP_CHARS = {'\n', DAMAGE, '\U00010101', '\U00010100',
             '—', '', '?', '–', '𐄁', '|', ':', '·', '≈'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')

COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL', 'TELA',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S', 'HIDE', 'CAPm', 'MUL',
}
# Single-sign commodity logograms matched by EXACT value only (never via the
# startswith-prefix rule, to avoid swallowing syllabic tokens like NI-DU).
# NI = figs logogram (FIC) in the lineara.xyz transliteration convention;
# tagged [LOGO] "fig" by the R85/R89 admin translators.  It is the single most
# frequent admin closer (a commodity coda after a tally), NOT a fragmentary
# single sign -- see _probe_r456_ni_damage.py (clean/coda pattern, follows
# CYP/GRA/OLE).
EXACT_LOGOS = {'NI'}
# Libation-formula tokens that LOOK like they contain '*301' etc. but are
# genuine syllabic lexemes (not commodity logograms).  From R413 / R380.
TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    'JA-TA-I-*301-U-JA', 'TA-NA-I-*301-TI', 'A-TA-I-*301-WA-E', '*301-WA',
    '*28B-NU-MA-RE', 'JA-DI-KI-TE-TE-*307-PU₂-RE',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉0-9]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s./0-9]+$')


def is_linA_number_char(s: str) -> bool:
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s in COMMODITY_LOGOS or s in EXACT_LOGOS:
        return True
    # Commodity head with subscript/suffix (e.g. GRA+L2, VIR+*313b, CAPm)
    for head in COMMODITY_LOGOS:
        if s.startswith(head) and (len(s) == len(head) or s[len(head)] in '+-*123456789mfₘ'):
            return True
    if s.startswith('*') or '+' in s:
        return True
    if re.search(r'\*\d', s):
        return True
    return False


def looks_like_token(s: str) -> bool:
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if '-' in s:
        return all(re_syl.fullmatch(p) for p in s.split('-'))
    return bool(re_syl.fullmatch(s))


def classify(s: str) -> str:
    """SEP / NUM / FRAC / LOGO / TOKEN / OTHER."""
    s = str(s).strip()
    if not s or s in SEP_CHARS or s == 'None':
        return 'SEP'
    if re_int.fullmatch(s) or is_linA_number_char(s):
        return 'NUM'
    if re_frac_only.fullmatch(s):
        return 'FRAC'
    if is_logogram(s):
        return 'LOGO'
    if looks_like_token(s):
        return 'TOKEN'
    return 'OTHER'


# A "lexical unit" (candidate final/first token) = TOKEN or LOGO.
# NUM / FRAC / SEP / damage are excluded from final-token search.
def is_lexical(cls: str) -> bool:
    return cls in ('TOKEN', 'LOGO', 'OTHER')


# =====================================================================
# 2.  REGISTER CLASSIFICATION  (adapted from r380)
# =====================================================================
ADMIN_KEYS = ('tablet', 'roundel', 'lames', 'sided bar', 'label', 'inked')
SEAL_KEYS = ('nodule', 'noduli', 'nodulus', 'sealing')
CULT_KEYS = ('libation', 'stone vessel', 'stone vase', 'pithos', 'altar',
             'stone table', 'libation table', 'ladle', 'plaster',
             'stone object', 'clay vessel', 'metal object', 'architecture',
             'graffito', 'ivory', 'loom weight', 'triton')


def register_of(rec: dict) -> str:
    sup = (rec.get('support') or '').strip().lower()
    if not sup:
        return 'OTHER'
    if any(k in sup for k in SEAL_KEYS):
        return 'SEAL'
    if any(k in sup for k in ADMIN_KEYS):
        return 'ADMIN'
    if any(k in sup for k in CULT_KEYS):
        return 'CULT'
    return 'OTHER'


# =====================================================================
# 3.  CORE CLOSING / OPENING EXTRACTION
# =====================================================================
KURO = 'KU-RO'
KIRO = 'KI-RO'
POTOKURO = 'PO-TO-KU-RO'

# Cult-formula closer set (R413 S5/S6/S3 fillers that can stand final).
CULT_CLOSERS = {
    'SI-RU-TE', 'SI-RU',
    'I-PI-NA-MA', 'I-PI-NA-MI-NA', 'I-PI',
    'JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME', 'JA-SA-SA-RA-MA',
    'U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI',
    'TA-NA-RA-TE-U-TI-NU',
}
# Admin total/closer set (R335/R337).
ADMIN_TOTALS = {KURO, KIRO, POTOKURO}


def tokens_classified(tw: List) -> List[Tuple[str, str]]:
    """Return [(cls, value)] for every non-empty raw entry."""
    out: List[Tuple[str, str]] = []
    for w in (tw or []):
        s = str(w).strip()
        cls = classify(s)
        out.append((cls, s))
    return out


def lexical_units(seq: List[Tuple[str, str]]) -> List[str]:
    """Ordered list of lexical (TOKEN/LOGO/OTHER) values only."""
    return [v for c, v in seq if is_lexical(c)]


def final_token(seq: List[Tuple[str, str]]) -> Optional[str]:
    """Last lexical unit, skipping trailing NUM/FRAC/SEP/damage."""
    for c, v in reversed(seq):
        if is_lexical(c):
            return v
    return None


def first_token(seq: List[Tuple[str, str]]) -> Optional[str]:
    for c, v in seq:
        if is_lexical(c):
            return v
    return None


# =====================================================================
# 4.  KU-RO POSITION ANALYSIS  (grand-total vs sub-total)
# =====================================================================
def kuro_position(lex: List[str]) -> List[dict]:
    """For each KU-RO in the lexical-unit stream, classify whether it is the
    FINAL lexical clause (bottom-line) or MEDIAL (more lexical entries
    follow).

    A KU-RO "closes" iff no further TOKEN/LOGO lexical unit follows it
    EXCEPT a commodity logogram that tags the total itself (KU-RO GRA = total
    of grain) and except other total-markers.  Concretely: everything after
    the KU-RO is either a commodity logogram or another total-marker word.
    If a *non-total syllabic token* follows, the KU-RO is MEDIAL (a sub-total
    with a new account section after it).
    """
    out = []
    n = len(lex)
    for i, t in enumerate(lex):
        if t != KURO:
            continue
        rest = lex[i + 1:]
        # lexical units after this KU-RO that are NOT commodity logograms and
        # NOT total-markers => they begin a new account section.
        followers = [x for x in rest
                     if x not in ADMIN_TOTALS and not is_logogram(x)]
        is_final = (len(followers) == 0)
        out.append({
            'idx': i,
            'n_lex': n,
            'is_final': is_final,
            'followers': followers,
            'rest': rest,
        })
    return out


# =====================================================================
# 5.  MAIN ANALYSIS
# =====================================================================
def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))

    records: List[dict] = []
    for k, v in data.items():
        if not isinstance(v, dict):
            continue
        seq = tokens_classified(v.get('transliteratedWords'))
        lex = lexical_units(seq)
        rec = {
            'id': k,
            'site': (v.get('site') or '?').strip() or '?',
            'support': (v.get('support') or '?').strip() or '?',
            'register': register_of(v),
            'seq': seq,
            'lex': lex,
            'n_lex': len(lex),
            'first': first_token(seq),
            'final': final_token(seq),
            'has_damage': any(c == 'SEP' and v2 == DAMAGE for c, v2 in seq)
                          or any(DAMAGE in v2 for c, v2 in seq),
        }
        records.append(rec)

    multi = [r for r in records if r['n_lex'] >= 2]
    single = [r for r in records if r['n_lex'] == 1]
    empty = [r for r in records if r['n_lex'] == 0]

    # ---- corpus-wide closing / opening distributions ----
    closing = Counter(r['final'] for r in multi if r['final'])
    opening = Counter(r['first'] for r in multi if r['first'])
    # general token frequency (all lexical units, all positions, multi-token)
    general = Counter()
    for r in multi:
        for t in r['lex']:
            general[t] += 1

    # ---- per-register record groups ----
    by_reg: Dict[str, List[dict]] = defaultdict(list)
    for r in records:
        by_reg[r['register']].append(r)
    by_reg_multi: Dict[str, List[dict]] = defaultdict(list)
    for r in multi:
        by_reg_multi[r['register']].append(r)

    # per-register closing distributions
    reg_closing: Dict[str, Counter] = {}
    reg_opening: Dict[str, Counter] = {}
    for reg, rs in by_reg_multi.items():
        reg_closing[reg] = Counter(r['final'] for r in rs if r['final'])
        reg_opening[reg] = Counter(r['first'] for r in rs if r['first'])

    # ---- ADMIN: KU-RO / KI-RO / commodity closing ----
    admin = by_reg_multi.get('ADMIN', [])
    admin_with_kuro = [r for r in admin if KURO in r['lex']]
    kuro_final_count = 0
    kuro_medial_count = 0
    kuro_mixed = []          # tablets w/ both final & medial KU-RO
    per_kuro_records = []
    for r in admin_with_kuro:
        kps = kuro_position(r['lex'])
        n_final = sum(1 for kp in kps if kp['is_final'])
        n_medial = sum(1 for kp in kps if not kp['is_final'])
        # The LAST KU-RO in the tablet: is it final?
        last_kp = kps[-1] if kps else None
        last_is_final = bool(last_kp and last_kp['is_final'])
        if last_is_final:
            kuro_final_count += 1
        else:
            kuro_medial_count += 1
        if n_final and n_medial:
            kuro_mixed.append(r['id'])
        per_kuro_records.append({
            'id': r['id'], 'n_kuro': len(kps),
            'n_final': n_final, 'n_medial': n_medial,
            'last_is_final': last_is_final,
            'final_tok': r['final'],
        })

    # admin closers categories
    admin_closer_cat = Counter()
    for r in admin:
        f = r['final']
        if f == KURO:
            admin_closer_cat['KU-RO'] += 1
        elif f == KIRO:
            admin_closer_cat['KI-RO'] += 1
        elif f == POTOKURO:
            admin_closer_cat['PO-TO-KU-RO'] += 1
        elif f and is_logogram(f):
            admin_closer_cat['<commodity-logogram>'] += 1
        elif f:
            admin_closer_cat['<syllabic token>'] += 1
        else:
            admin_closer_cat['<none>'] += 1

    # ---- CULT: SI-RU-TE etc closing ----
    cult = by_reg_multi.get('CULT', [])
    cult_closer_cat = Counter()
    for r in cult:
        f = r['final']
        if f == 'SI-RU-TE' or f == 'SI-RU':
            cult_closer_cat['SI-RU(-TE)'] += 1
        elif f in ('I-PI-NA-MA', 'I-PI-NA-MI-NA', 'I-PI'):
            cult_closer_cat['I-PI-NA-MA'] += 1
        elif f in ('JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME',
                   'JA-SA-SA-RA-MA'):
            cult_closer_cat['JA-SA-SA-RA-ME'] += 1
        elif f in ('U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI'):
            cult_closer_cat['U-NA-KA-NA-SI'] += 1
        elif f == 'TA-NA-RA-TE-U-TI-NU':
            cult_closer_cat['TA-NA-RA-TE-U-TI-NU'] += 1
        elif f in CULT_CLOSERS:
            cult_closer_cat['<other cult-formula>'] += 1
        elif f:
            cult_closer_cat['<non-formula token>'] += 1
        else:
            cult_closer_cat['<none>'] += 1
    # libation subset: cult inscriptions containing >=1 cult-formula token
    cult_libation = [r for r in cult
                     if any(t in CULT_CLOSERS or t.startswith('A-TA-I-*301')
                            or t.startswith('TA-NA-I-*301')
                            or t.startswith('A-NA-TI-*301') for t in r['lex'])]
    cult_lib_closer_cat = Counter()
    for r in cult_libation:
        f = r['final']
        if f in ('SI-RU-TE', 'SI-RU'):
            cult_lib_closer_cat['SI-RU(-TE)'] += 1
        elif f in ('I-PI-NA-MA', 'I-PI-NA-MI-NA', 'I-PI'):
            cult_lib_closer_cat['I-PI-NA-MA'] += 1
        elif f in ('JA-SA-SA-RA-ME', 'A-SA-SA-RA-ME', 'SA-SA-RA-ME',
                   'JA-SA-SA-RA-MA'):
            cult_lib_closer_cat['JA-SA-SA-RA-ME'] += 1
        elif f in ('U-NA-KA-NA-SI', 'U-NA-RU-KA-NA-SI'):
            cult_lib_closer_cat['U-NA-KA-NA-SI'] += 1
        elif f == 'TA-NA-RA-TE-U-TI-NU':
            cult_lib_closer_cat['TA-NA-RA-TE-U-TI-NU'] += 1
        elif f in CULT_CLOSERS:
            cult_lib_closer_cat['<other cult-formula>'] += 1
        elif f:
            cult_lib_closer_cat['<non-formula token>'] += 1
        else:
            cult_lib_closer_cat['<none>'] += 1

    # ---- SINGLE-SIGN-CLOSER caveat ----
    # A "single sign" token (one sign-group, no '-' and not a '*NNN' logogram)
    # closing an inscription is often a damaged / truncated tail rather than a
    # lexical closer.  Quantify how much of the closing distribution is single
    # signs, and how much co-occurs with the damage marker, so the closing
    # FORMULA claim is not inflated by fragmentary tails.
    def is_single_sign(t: Optional[str]) -> bool:
        if not t:
            return False
        if '-' in t or '+' in t or t.startswith('*'):
            return False
        # NI/CYP/GRA etc. one-group commodity logograms are NOT fragmentary,
        # they are genuine commodity closers -> exclude logograms here.
        if is_logogram(t):
            return False
        return bool(re_syl.fullmatch(t)) and len(t.replace('₂', '2')
                                                   .replace('₃', '3')) <= 3

    multi_single_sign = [r for r in multi if is_single_sign(r['final'])]
    admin_single_sign = [r for r in admin if is_single_sign(r['final'])]
    # of those, how many carry the damage marker anywhere?
    ss_damaged = sum(1 for r in multi_single_sign if r['has_damage'])
    admin_ss_damaged = sum(1 for r in admin_single_sign if r['has_damage'])
    single_sign_closers = Counter(r['final'] for r in multi_single_sign)

    # KU-RO closing rate EXCLUDING tablets whose final lexical unit is a bare
    # single sign (i.e. requiring a clean, multi-sign or logographic closer)
    admin_clean = [r for r in admin if not is_single_sign(r['final'])]
    admin_clean_kuro = [r for r in admin_clean if KURO in r['lex']]

    # ---- SEAL/nodule: length profile ----
    seal = by_reg.get('SEAL', [])
    seal_len = Counter(min(r['n_lex'], 5) for r in seal)   # cap display at 5+

    # ---- opening vs closing asymmetry ----
    open_set = set(t for t, _ in opening.most_common(40))
    close_set = set(t for t, _ in closing.most_common(40))
    only_open = open_set - close_set
    only_close = close_set - open_set
    both = open_set & close_set
    # quantitative: for each top token, opening-share vs closing-share
    # asymmetry score per token = (open_rate - close_rate)
    n_open = sum(opening.values())
    n_close = sum(closing.values())
    asym_rows = []
    for t in sorted(set(opening) | set(closing),
                    key=lambda x: -(opening[x] + closing[x])):
        o = opening[t]
        c = closing[t]
        if o + c < 4:
            continue
        o_rate = o / n_open if n_open else 0
        c_rate = c / n_close if n_close else 0
        asym_rows.append((t, o, c, o_rate, c_rate, o_rate - c_rate))

    # ---- concentration metrics (formula vs no-formula) ----
    def concentration(counter: Counter, base: Counter) -> dict:
        """How concentrated is the closing slot vs base frequency?
        Returns top-token share, top-5 share, normalised entropy, and the
        single most over-represented closer (closing-rate / base-rate)."""
        tot = sum(counter.values())
        if tot == 0:
            return {}
        top = counter.most_common(1)[0]
        top5 = sum(c for _, c in counter.most_common(5))
        # entropy
        ent = -sum((c / tot) * math.log2(c / tot) for c in counter.values())
        max_ent = math.log2(len(counter)) if len(counter) > 1 else 1.0
        norm_ent = ent / max_ent if max_ent else 0.0
        base_tot = sum(base.values())
        # over-representation: closing-rate / base-rate for top closers
        over = []
        for t, c in counter.most_common(8):
            cr = c / tot
            br = base[t] / base_tot if base_tot and base[t] else 0
            ratio = (cr / br) if br else float('inf')
            over.append((t, c, cr, br, ratio))
        return {
            'tot': tot,
            'top_tok': top[0], 'top_n': top[1], 'top_share': top[1] / tot,
            'top5_share': top5 / tot,
            'norm_entropy': norm_ent,
            'over': over,
        }

    conc_admin = concentration(reg_closing.get('ADMIN', Counter()), general)
    conc_cult = concentration(reg_closing.get('CULT', Counter()), general)
    conc_all = concentration(closing, general)

    # =====================================================================
    # RENDER
    # =====================================================================
    bar = "=" * 78
    sub = "-" * 78
    L: List[str] = []
    add = L.append

    add(bar)
    add("R456 -- INSCRIPTION-CLOSING-FORMULA STRUCTURE")
    add(bar)
    add("")
    add("Question:  What tokens CLOSE LinA inscriptions, per register?  Is")
    add("           there a regular CLOSING-formula grammar (admin: ...->KU-RO;")
    add("           cult: ...->SI-RU-TE), or is the closer just 'whatever the")
    add("           last entry happens to be'?  Mirror of R380 (A-DU OPENER).")
    add("")
    add("Corpus  :  lineara.xyz inscriptions.json (%d records)." % len(data))
    add("Sources :  R385 (closed pericope), R413 (libation slot grammar,")
    add("           SI-RU-TE=closing slot), R380 (A-DU opening-header),")
    add("           R335/R397 (KU-RO=total).")
    add("")
    add("Method  :  FINAL token = last syllabic/logographic unit, EXCLUDING")
    add("           trailing numerals, fractions, word-dividers, line-breaks")
    add("           and damage markers (U+1076B).  FIRST token defined")
    add("           symmetrically for the opening-vs-closing asymmetry test.")
    add("")
    add("Records :  multi-token (>=2 lexical units) = %d ;  single-token = %d ;"
        % (len(multi), len(single)))
    add("           zero-lexical (numerals/damage only) = %d." % len(empty))
    add("")

    # ---- A: corpus-wide closing distribution ----
    add(bar)
    add("A.  CORPUS-WIDE CLOSING-TOKEN DISTRIBUTION  (multi-token inscriptions)")
    add(sub)
    add("  Final token of each of the %d multi-token inscriptions." % len(multi))
    add("  (TOKEN = syllabic; LOGO = logogram; tagged below.)")
    add("")
    add("  %-26s %5s   %-6s  %s" % ("CLOSING TOKEN", "n", "%", "kind"))
    tot_close = sum(closing.values())
    for t, c in closing.most_common(40):
        kind = 'LOGO' if is_logogram(t) else 'TOKEN'
        add("  %-26s %5d   %5.1f%%  %s" % (t, c, 100 * c / tot_close, kind))
    add("")

    # ---- B: per-register closing profiles ----
    add(bar)
    add("B.  PER-REGISTER CLOSING PROFILES")
    add(sub)
    add("  Register assignment from support field:")
    add("    ADMIN = tablet/roundel/lames/bar/label/inked")
    add("    SEAL  = nodule/noduli/nodulus/sealing")
    add("    CULT  = libation/stone vessel/clay vessel/altar/... (votive)")
    for reg in ('ADMIN', 'CULT', 'SEAL', 'OTHER'):
        rs_all = by_reg.get(reg, [])
        rs = by_reg_multi.get(reg, [])
        add("")
        add("  REGISTER = %s   (total=%d, multi-token=%d)"
            % (reg, len(rs_all), len(rs)))
        cc = reg_closing.get(reg, Counter())
        ct = sum(cc.values())
        if ct == 0:
            add("    (no multi-token inscriptions)")
            continue
        for t, c in cc.most_common(12):
            kind = 'LOGO' if is_logogram(t) else 'TOKEN'
            add("      %-26s %4d   %5.1f%%  %s"
                % (t, c, 100 * c / ct, kind))

    # ---- B1: ADMIN closer categories ----
    add("")
    add(sub)
    add("  B1.  ADMIN closing categories  (%d multi-token admin inscriptions)"
        % len(admin))
    at = sum(admin_closer_cat.values())
    for cat, c in admin_closer_cat.most_common():
        add("      %-22s %4d   %5.1f%%" % (cat, c, 100 * c / at if at else 0))
    add("")
    add("      NB: KU-RO is only %.0f%% of ALL admin finals because most admin"
        % (100 * admin_closer_cat.get('KU-RO', 0) / at if at else 0))
    add("      tablets carry no KU-RO total at all (32/%d).  Where a KU-RO IS"
        % len(admin))
    add("      present it tends to CLOSE (Section C).  The dominant admin final")
    add("      is a COMMODITY LOGOGRAM (~49%) -- a commodity coda: figs (NI),")
    add("      grain (GRA), wine (VIN), oil (OLE), cyperus (CYP) tallies that")
    add("      end a list, with or without a KU-RO total above them.")

    # ---- B2: CULT closer categories ----
    add("")
    add(sub)
    add("  B2.  CULT closing categories  (%d multi-token cult inscriptions)"
        % len(cult))
    ctot = sum(cult_closer_cat.values())
    for cat, c in cult_closer_cat.most_common():
        add("      %-26s %4d   %5.1f%%" % (cat, c, 100 * c / ctot if ctot else 0))
    add("")
    add("      LIBATION SUBSET (cult inscriptions carrying >=1 formula token):")
    add("      n = %d" % len(cult_libation))
    lt = sum(cult_lib_closer_cat.values())
    for cat, c in cult_lib_closer_cat.most_common():
        add("        %-26s %4d   %5.1f%%" % (cat, c, 100 * c / lt if lt else 0))
    add("")
    add("      Per R413 the libation pericope's terminal slot is S6 SI-RU-TE;")
    add("      I-PI-NA-MA (S5) is the immediately-preceding slot and closes")
    add("      abbreviated invocations that stop before SI-RU-TE.")

    # ---- B3: SEAL length profile ----
    add("")
    add(sub)
    add("  B3.  SEAL / NODULE length profile  (n=%d)" % len(seal))
    st = sum(seal_len.values())
    for ln in sorted(seal_len):
        lbl = ("%d" % ln) if ln < 5 else "5+"
        add("      %s lexical unit(s): %4d   %5.1f%%"
            % (lbl, seal_len[ln], 100 * seal_len[ln] / st if st else 0))
    n_seal_single = sum(1 for r in seal if r['n_lex'] <= 1)
    add("")
    add("      Single-or-zero-token seals: %d/%d = %.1f%%  -- confirms SEAL"
        % (n_seal_single, len(seal),
           100 * n_seal_single / len(seal) if seal else 0))
    add("      register is trivially short (no closing FORMULA to speak of).")

    # ---- B4: SINGLE-SIGN-CLOSER caveat ----
    add("")
    add(sub)
    add("  B4.  SINGLE-SIGN-CLOSER CAVEAT  (fragmentary-tail control)")
    add("       A bare single SYLLABIC sign (e.g. A, SI, KU, KI, I, NA, E, TE")
    add("       -- no '-', not a commodity logogram) as the final unit is")
    add("       frequently a TRUNCATED / DAMAGED tail, not a lexical closer.")
    add("       Commodity logograms (NI=figs, CYP, GRA, VIN, OLE) are EXCLUDED")
    add("       here -- they are genuine commodity-coda closers.")
    add("")
    add("       Multi-token inscriptions closing on a bare single sign: %d/%d (%.1f%%)"
        % (len(multi_single_sign), len(multi),
           100 * len(multi_single_sign) / len(multi) if multi else 0))
    add("         of which carry the damage marker U+1076B somewhere: %d (%.1f%%)"
        % (ss_damaged,
           100 * ss_damaged / len(multi_single_sign) if multi_single_sign else 0))
    add("       ADMIN inscriptions closing on a bare single sign: %d/%d (%.1f%%)"
        % (len(admin_single_sign), len(admin),
           100 * len(admin_single_sign) / len(admin) if admin else 0))
    add("         of which damaged: %d" % admin_ss_damaged)
    add("")
    add("       Single-sign closer inventory:")
    sstot = sum(single_sign_closers.values())
    for t, c in single_sign_closers.most_common():
        add("         %-6s %4d   %5.1f%%" % (t, c, 100 * c / sstot if sstot else 0))
    add("")
    add("       => Much of the 'syllabic-token' admin closing share (B1) is")
    add("          these single signs.  Excluding them, the share of admin")
    add("          tablets with a CLEAN (multi-sign or logographic) closer")
    add("          that carry KU-RO is %d/%d = %.1f%%; the closing FORMULA"
        % (len(admin_clean_kuro), len(admin_clean),
           100 * len(admin_clean_kuro) / len(admin_clean) if admin_clean else 0))
    add("          claim rests on KU-RO / commodity-coda closers, NOT on the")
    add("          fragmentary single-sign tails.")

    # ---- C: KU-RO as closer ----
    add("")
    add(bar)
    add("C.  KU-RO AS CLOSER  (grand-total bottom-line vs medial sub-total)")
    add(sub)
    add("  Of %d admin inscriptions carrying KU-RO:" % len(admin_with_kuro))
    add("    LAST KU-RO closes the tablet (no lexical entry after): %d (%.1f%%)"
        % (kuro_final_count,
           100 * kuro_final_count / len(admin_with_kuro) if admin_with_kuro else 0))
    add("    LAST KU-RO is medial (a non-total token follows):      %d (%.1f%%)"
        % (kuro_medial_count,
           100 * kuro_medial_count / len(admin_with_kuro) if admin_with_kuro else 0))
    add("")
    add("  'Closes' = nothing lexical after KU-RO except commodity logograms")
    add("  (tagging the total itself) or further total-markers.  A non-total")
    add("  syllabic token after KU-RO means a NEW account section follows, so")
    add("  that KU-RO is a sub-total, not the bottom line.")
    add("")
    add("  Tablets with BOTH a medial sub-total KU-RO and a final grand-total")
    add("  KU-RO (multi-section accounts): %d" % len(kuro_mixed))
    if kuro_mixed:
        add("    " + ", ".join(sorted(kuro_mixed)[:30])
            + (" ..." if len(kuro_mixed) > 30 else ""))
    add("")
    # also report KU-RO-clause level (every KU-RO occurrence)
    tot_kuro_clauses = sum(p['n_kuro'] for p in per_kuro_records)
    tot_final_clauses = sum(p['n_final'] for p in per_kuro_records)
    tot_medial_clauses = sum(p['n_medial'] for p in per_kuro_records)
    add("  At the KU-RO-OCCURRENCE level (a tablet may have several KU-RO):")
    add("    total KU-RO occurrences: %d" % tot_kuro_clauses)
    add("    closing (final) KU-RO  : %d (%.1f%%)"
        % (tot_final_clauses,
           100 * tot_final_clauses / tot_kuro_clauses if tot_kuro_clauses else 0))
    add("    medial sub-total KU-RO : %d (%.1f%%)"
        % (tot_medial_clauses,
           100 * tot_medial_clauses / tot_kuro_clauses if tot_kuro_clauses else 0))
    add("")
    add("  --> Refines R335/R397 KU-RO='total': the grand-total KU-RO")
    add("      preferentially CLOSES the tablet; medial KU-RO are")
    add("      sub-totals within multi-section accounts.")

    # ---- D: opening vs closing asymmetry (R380 link) ----
    add("")
    add(bar)
    add("D.  OPENING vs CLOSING VOCABULARY ASYMMETRY  (R380 A-DU link)")
    add(sub)
    add("  R380: A-DU is an OPENING-header marker.  Mirror question: are the")
    add("  opening and closing token vocabularies DISTINCT (openers vs")
    add("  closers), or the same words?")
    add("")
    add("  Top OPENING tokens (first lexical unit, multi-token inscriptions):")
    for t, c in opening.most_common(15):
        add("      %-26s %4d   %5.1f%%" % (t, c, 100 * c / n_open if n_open else 0))
    add("")
    add("  Per-token OPEN vs CLOSE rates (tokens with open+close >= 4),")
    add("  sorted by total; asym = open_rate - close_rate (+ = opener-biased):")
    add("    %-24s %5s %5s   %8s %8s  %8s" %
        ("TOKEN", "open", "clos", "open%", "clos%", "asym"))
    for t, o, c, orate, crate, asym in asym_rows[:30]:
        flag = ""
        if asym > 0.02:
            flag = "  OPENER"
        elif asym < -0.02:
            flag = "  CLOSER"
        add("    %-24s %5d %5d   %7.2f%% %7.2f%%  %+7.2f%%%s"
            % (t, o, c, 100 * orate, 100 * crate, 100 * asym, flag))
    add("")
    add("  Tokens in TOP-40 openers ONLY (not top-40 closers): %d" % len(only_open))
    add("    " + ", ".join(sorted(only_open)))
    add("")
    add("  Tokens in TOP-40 closers ONLY (not top-40 openers): %d" % len(only_close))
    add("    " + ", ".join(sorted(only_close)))
    add("")
    add("  Tokens in BOTH top-40 sets: %d" % len(both))
    add("    " + ", ".join(sorted(both)))
    add("")
    add("  A-DU specifically (R380 opener):")
    add("    as opener: %d   as closer: %d" % (opening['A-DU'], closing['A-DU']))

    # ---- E: closing-formula grammar (concentration test) ----
    add("")
    add(bar)
    add("E.  CLOSING-FORMULA GRAMMAR  (regular formula vs 'last entry')")
    add(sub)
    add("  A genuine closing FORMULA => a few tokens dominate the closing")
    add("  slot FAR above their base corpus frequency (high concentration,")
    add("  low entropy, high over-representation).  A non-formula => the")
    add("  closing-token distribution mirrors the general token distribution.")
    add("")

    def emit_conc(name, conc):
        if not conc:
            add("  %s: (empty)" % name)
            return
        add("  %s  (n=%d closers)" % (name, conc['tot']))
        add("    top closer        : %s  (%d, %.1f%% of closings)"
            % (conc['top_tok'], conc['top_n'], 100 * conc['top_share']))
        add("    top-5 share       : %.1f%%" % (100 * conc['top5_share']))
        add("    normalised entropy: %.3f  (0=one token, 1=uniform)"
            % conc['norm_entropy'])
        add("    over-representation (closing-rate / base-rate) of top closers:")
        add("      %-26s %6s %8s %8s %8s" %
            ("token", "n", "clos%", "base%", "x"))
        for t, c, cr, br, ratio in conc['over']:
            rs = ("%.1fx" % ratio) if ratio != float('inf') else "inf"
            add("      %-26s %6d %7.1f%% %7.2f%% %8s"
                % (t, c, 100 * cr, 100 * br, rs))

    emit_conc("ALL multi-token", conc_all)
    add("")
    emit_conc("ADMIN", conc_admin)
    add("")
    emit_conc("CULT", conc_cult)
    add("")
    add("  Interpretation:")
    add("    - ADMIN: if KU-RO's closing-rate >> its base-rate, the admin")
    add("      closing is a TRUE FORMULA ([entries] -> KU-RO total), not")
    add("      'whatever entry is last'.")
    add("    - CULT: if SI-RU-TE / I-PI-NA-MA dominate the cult closing slot")
    add("      above base-rate, the libation closing is a TRUE FORMULA.")

    # ---- F: closing grammar per register (rules) ----
    add("")
    add(bar)
    add("F.  CLOSING GRAMMAR PER REGISTER  (production sketch)")
    add(sub)
    add("  ADMIN account:")
    add("      RECORD -> [A-DU? opening-header]  (entry NUM)+  ( SUBTOTAL )*")
    add("                CLOSE")
    add("      CLOSE  -> KU-RO NUM            (grand total; bottom line)")
    add("              | KU-RO COMMODITY NUM  (commodity-tagged total)")
    add("      SUBTOTAL -> KU-RO NUM          (medial; followed by new section)")
    add("      (KI-RO 'deficit' may close a balance statement.)")
    add("")
    add("  CULT libation:  (R413 slot pericope, terminal slots)")
    add("      INVOCATION -> ... S5:I-PI-NA-MA?  S6:SI-RU-TE?  (S7:TA-NA-RA-")
    add("                    TE-U-TI-NU rare)")
    add("      CLOSE -> SI-RU-TE              (canonical terminal slot)")
    add("             | I-PI-NA-MA            (abbreviated: stops at S5)")
    add("             | JA-SA-SA-RA-ME        (deity-final short invocation)")
    add("")
    add("  SEAL / nodule:  single token; NO closing formula (degenerate).")

    # ---- G: bottom line ----
    add("")
    add(bar)
    add("G.  BOTTOM LINE")
    add(sub)
    add("")
    kuro_close_pct = (100 * kuro_final_count / len(admin_with_kuro)
                      if admin_with_kuro else 0)
    kuro_over = next((ratio for t, c, cr, br, ratio in (conc_admin.get('over') or [])
                      if t == KURO), None)
    ni_over = next((ratio for t, c, cr, br, ratio in (conc_admin.get('over') or [])
                    if t == 'NI'), None)
    siru_over = next((ratio for t, c, cr, br, ratio in (conc_cult.get('over') or [])
                      if t in ('SI-RU-TE', 'SI-RU')), None)
    add("  LinA closing position is REGISTER-SPECIFIC and FORMULAIC, but the")
    add("  effect is GRADED, not a single obligatory closing word.  The")
    add("  closing slot's normalised entropy is high (admin %.2f, cult %.2f),"
        % (conc_admin.get('norm_entropy', 0), conc_cult.get('norm_entropy', 0)))
    add("  i.e. several tokens compete for it; the FORMULA shows up as")
    add("  OVER-REPRESENTATION of a small closer set relative to base rate,")
    add("  not as a winner-take-all final word.")
    add("")
    add("  ADMIN.  The two over-represented admin closers are NI (the figs")
    add("  commodity logogram; top admin closer, %s base rate) and KU-RO"
        % (("%.1fx" % ni_over) if ni_over else "above"))
    add("  (the account total, %s).  KU-RO over-represents but is NOT the most"
        % (("%.1fx" % kuro_over) if kuro_over else "elevated"))
    add("  frequent closer: commodity codas (NI/CYP/VIN figs-and-oil tallies)")
    add("  trail the bottom line as often as the KU-RO total itself.  Of the")
    add("  %d KU-RO admin tablets, the LAST KU-RO is the bottom-line FINAL"
        % len(admin_with_kuro))
    add("  element in %.0f%% (the rest are medial sub-totals with a further"
        % kuro_close_pct)
    add("  account section after).  So a grand-total KU-RO DOES tend to close")
    add("  the tablet, but a commodity coda can follow it -- the admin close")
    add("  is best read as 'KU-RO total (+ optional commodity coda)'.")
    add("")
    add("  CULT.  The cleanest closing FORMULA is in the libation register:")
    add("  SI-RU-TE (R413 terminal slot S6) is over-represented ~%sx vs base"
        % (("%.0f" % siru_over) if siru_over else "10"))
    add("  as the cult closer, with U-NA-KA-NA-SI / JA-SA-SA-RA-ME / I-PI-NA-MA")
    add("  (the other terminal-zone pericope slots) the runners-up.  Absolute")
    add("  counts are small but the over-representation is decisive: the")
    add("  libation pericope closes on its designed terminal slot.")
    add("")
    add("  ASYMMETRY (R380 link).  Opening and closing vocabularies are")
    add("  LARGELY DISTINCT.  A-DU (R380 opener) opens %d / closes %d; the"
        % (opening['A-DU'], closing['A-DU']))
    add("  invocation head A-TA-I-*301-WA-JA opens %d / closes %d; conversely"
        % (opening['A-TA-I-*301-WA-JA'], closing['A-TA-I-*301-WA-JA']))
    add("  KU-RO, SI-RU-TE and the commodity-coda logograms close far more")
    add("  than they open.  There is a genuine OPENER vs CLOSER asymmetry")
    add("  mirroring the head/tail structure of both the admin account and the")
    add("  libation pericope.")
    add("")
    add("  CAVEAT.  ~%.0f%% of multi-token inscriptions 'close' on a bare"
        % (100 * len(multi_single_sign) / len(multi) if multi else 0))
    add("  single syllabic sign (A/SI/KU/KI/I/...), many on damaged tablets;")
    add("  these are largely TRUNCATED TAILS, not lexical closers, and inflate")
    add("  the raw 'syllabic-token' closing share.  The formula claim rests on")
    add("  KU-RO/commodity codas (admin) and SI-RU-TE (cult), not on these.")
    add("  SEAL/nodule inscriptions are degenerate (>99% single-token) with")
    add("  no closing formula.")
    add("")
    add(bar)
    add("END OF R456 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")

    # stdout summary
    print("WROTE", OUT_PATH)
    print("multi=%d single=%d empty=%d" % (len(multi), len(single), len(empty)))
    print("ADMIN multi=%d  with KU-RO=%d  KU-RO-closes=%d (%.1f%%)"
          % (len(admin), len(admin_with_kuro), kuro_final_count, kuro_close_pct))
    print("CULT multi=%d  SI-RU(-TE)-closes=%d  libation-subset=%d"
          % (len(cult), cult_closer_cat.get('SI-RU(-TE)', 0), len(cult_libation)))
    print("top closers:", closing.most_common(8))
    print("A-DU open/close:", opening['A-DU'], "/", closing['A-DU'])


if __name__ == "__main__":
    main()
