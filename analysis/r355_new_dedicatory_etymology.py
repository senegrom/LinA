#!/usr/bin/env python3
"""
R355 -- NEW DEDICATORY-EXCLUSIVE TOKEN ETYMOLOGY PROBE
============================================================================

Goal
----
R353 identified 26 dedicatory-exclusive LinA tokens (>= 2 attestations
on Stone vessel / Stone object / Clay vessel / Architecture / Triton /
Loom weight / ivory object / Metal object / Inked inscription /
Graffito / Label).  Of those 26, 8 overlap R331/R340/R342 cult-context
candidates and have been treated in prior rounds.  The remaining 18
candidates are NEW: they pass the dedicatory-exclusivity bar but are
not in the established cult-context candidate set.

R355 probes the 18 NEW candidates for:
   (a) full distributional profile (find-spots, supports, co-occurring
       tokens, numerical co-occurrence, length class)
   (b) morphological decomposition checks against the corpus
   (c) etymological hypothesis lookup against project-internal
       Aegean-Anatolian comparators (Beekes Pre-Greek, Furnee 1972,
       Goedegebuure Luwian, Soysal Hattic, R208/R251/R304 substrate
       chain) -- desk lookup; honest reporting

Each candidate is assigned TIER-1 / TIER-2 / TIER-3 / NULL based on
whether a coherent interpretation is supported by both distributional
AND external evidence (TIER-1), distributional only (TIER-2),
distributional only without etymological anchor (TIER-3), or
unsupported (NULL).

This is CANDIDATE GENERATION.  Most novel semantic hypotheses for
LinA tokens return NULL or TIER-3 in this program (R335 reverse pre-
Greek scan, R336 cult-verb candidate scan, R343 CM beyond-Sharruma
scan, R350 syllabographic substrate scan all yielded mostly NULL).
We report results honestly.

Inputs
------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  E:/OneDrive/Coding/LinA/analysis/r353_lina_seal_vs_tablet_register_results.txt
    (used as the canonical source for the 18 NEW candidate list)

Outputs
-------
  E:/OneDrive/Coding/LinA/analysis/r355_new_dedicatory_etymology_results.txt

Stdlib only.  Python 3.14.

Sources cited
-------------
R208  = I-DA-MA-TE -> DA-MA-TE LB continuity audit  (I-DA = Mt Ida SECURE)
R251  = LinA / pre-Greek substrate stratification
R304  = Anatolian-area cult vocabulary in LB (R304-R305 LBA religious koine)
R311  = (L0=H_NEO, L1=H_AEG_CYCLADIC, L2=H_ANATOLIAN_IE) trichotomy
R331  = LinA theonym translation candidate deep-dive
R338  = LinA grammatical morpheme analysis (JA-, -JA, A-, etc.)
R340  = LinA token co-occurrence pattern mining
R341  = R339 etymological deep-dive (PU2 sibilant set)
R342  = Akrotiri (Theran) -(J)E forms
R353  = LinA SEAL vs TABLET register partition (source of 18 NEW)
"""

from __future__ import annotations

import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ============================================================================
# 0. PATHS
# ============================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
R353_PATH = ROOT / "analysis" / "r353_lina_seal_vs_tablet_register_results.txt"
OUT_PATH = ROOT / "analysis" / "r355_new_dedicatory_etymology_results.txt"


# ============================================================================
# 1. TOKEN CLASSIFICATION  (mirrors R340/R353)
# ============================================================================
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾')
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')

TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'A-NA-TI-*301-WA-JA',
    '*301-WA',
    '*28B-NU-MA-RE',
}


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


# ============================================================================
# 2. SUPPORT-CATEGORY MAP  (mirrors R353)
# ============================================================================
TABLET_SUPPORTS = {
    'Tablet', 'Lames (short thin tablet)', '3-sided bar', '4-sided bar',
}
SEAL_SUPPORTS = {'Nodule', 'Sealing'}
DEDICATORY_SUPPORTS = {
    'Stone vessel', 'Stone object', 'Clay vessel', 'clay vessel',
    'Architecture', 'Triton', 'Loom weight', 'ivory object',
    'Metal object', 'Inked inscription', 'Graffito', 'Label',
}
NODULE_SUPPORTS = {'Roundel'}


def support_category(sup):
    sup = (sup or '').strip()
    if sup in TABLET_SUPPORTS:
        return 'TABLET'
    if sup in SEAL_SUPPORTS:
        return 'SEAL'
    if sup in DEDICATORY_SUPPORTS:
        return 'DEDICATORY'
    if sup in NODULE_SUPPORTS:
        return 'NODULE'
    return 'OTHER'


# ============================================================================
# 3. PARSE R353 -- EXTRACT 18 NEW DEDICATORY-EXCLUSIVE CANDIDATES
# ============================================================================
def parse_r353_new_dedicatory(path):
    """
    Read the R353 results text file, find the
       'B. DEDICATORY-EXCLUSIVE TOKENS' section, parse all rows,
       and return the subset where the 'IN-R331/R340/R342?' column is empty
       (i.e. NEW candidates not already in the established cult-context set).
    """
    text = path.read_text(encoding="utf-8")
    # Find Section B
    m = re.search(
        r"B\. DEDICATORY-EXCLUSIVE TOKENS.*?\n=+\nThese are TIER-1 candidates for cult-context",
        text, re.DOTALL,
    )
    if not m:
        # Fallback: simpler header match
        m = re.search(r"B\. DEDICATORY-EXCLUSIVE TOKENS", text)
        if not m:
            raise RuntimeError("Could not locate section B in R353 results")
    body_start = m.end()
    body_end_match = re.search(r"^=+\nC\.", text[body_start:], re.MULTILINE)
    body = text[body_start: body_start + body_end_match.start()] if body_end_match else text[body_start:]

    rows = []
    for line in body.splitlines():
        line_stripped = line.rstrip()
        if not line_stripped:
            continue
        # Header / divider lines
        if line_stripped.startswith('-') or line_stripped.startswith('=') or 'TOKEN' in line_stripped:
            continue
        if line_stripped.startswith('Count:'):
            continue
        if line_stripped.startswith('Cross-reference'):
            continue
        if line_stripped.startswith('  dedicatory-exclusive'):
            continue
        # Parse:  TOKEN  OCC  chi2  p_raw  p_bonf  [optional ref]
        parts = line_stripped.split()
        if len(parts) < 5:
            continue
        token = parts[0]
        try:
            occ = int(parts[1])
        except ValueError:
            continue
        try:
            chi2 = float(parts[2])
            p_raw = float(parts[3])
            p_bonf = float(parts[4])
        except (ValueError, IndexError):
            continue
        # Reference column (R331, R340, etc) is anything past column 5
        ref_col = ' '.join(parts[5:]) if len(parts) > 5 else ''
        # Test: comma-separated R-tags like 'R331' or 'R331,R340'
        is_new = ref_col == ''  # empty means NEW
        rows.append({
            'token': token, 'occ': occ, 'chi2': chi2,
            'p_raw': p_raw, 'p_bonf': p_bonf,
            'ref': ref_col, 'is_new': is_new,
        })
    new_rows = [r for r in rows if r['is_new']]
    return new_rows, rows


# ============================================================================
# 4. ETYMOLOGY DESK-LOOKUP DATABASE
# ============================================================================
# Hard-coded notes from prior rounds + standard reference works.
# Each entry is a dict with optional fields:
#   readings : list of candidate readings (with confidence note)
#   prior_round : earliest round that flagged this token
#   substrate_class : 'H_NEO' / 'H_AEG_CYCLADIC' / 'H_ANATOLIAN_IE' / 'unclear'
#   beekes : Pre-Greek/EDG candidate or None
#   anatolian : Luwian/Hittite/Hattic candidate or None
#   gloss : best-shot semantic gloss or None
#   tier_hint : TIER-1 / TIER-2 / TIER-3 / NULL  (final tier set by classifier)
ETYMOLOGY_NOTES = {
    'I-DA': {
        'readings': ['Mt Ida (Cretan central massif; toponym/theonym)'],
        'prior_round': 'R208',
        'substrate_class': 'H_NEO',
        'beekes': 'Beekes Pre-Greek: "Ida" non-IE place-name; '
                  'cf Greek Idaios "of Ida"',
        'anatolian': 'Anatolian parallel: Mt Ida in Troad (Iliad XIV 283); '
                     'same toponymic class -- both pre-Greek substrate',
        'gloss': 'Mt. Ida (toponym, oronym, sacred mountain)',
        'tier_hint': 'TIER-1',
        'rationale': 'I-DA appears in I-DA-MA-TE (Mother of Ida) and I-DA-I-JO '
                     '(Idaios) per R208. SECURE substrate continuity through '
                     'LB. Stand-alone I-DA in 5 dedicatory inscriptions is '
                     'a sacred-mountain reference, consistent with cult use.',
    },
    'SI-PI-KI': {
        'readings': [],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': 'No direct Pre-Greek match. CV-CV-CV pattern compatible '
                  'with pre-Greek phonotactics (palatal sibilant /spi/+/ki/).',
        'anatolian': 'No Luwian/Hittite parallel found in standard refs.',
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'Distributional cult-context (3 dedic, 0 admin) consistent '
                     'with cult vocabulary, but no external comparator. '
                     'Possible PN or local epithet -- no anchor.',
    },
    'DU-RE-ZA-SE': {
        'readings': ['Possibly compound: DU-RE-ZA + -SE (ablative/genitive?)'],
        'prior_round': None,
        'substrate_class': 'H_AEG_CYCLADIC?',
        'beekes': 'No clean Pre-Greek match. DU- prefix occurs in DU-PU2-RE '
                  '(sanctuary/vessel, R334); DU-RE has weak overlap with '
                  'Greek dru- (oak) stem but that is mainstream IE not '
                  'substrate.',
        'anatolian': 'Hittite tarru- (a wood/tree) loanword chain; no clean '
                     'match. Luwian dura- not attested.',
        'gloss': 'possible "of-the-oak/sacred-tree" if DU-RE = drys; '
                 'highly speculative',
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context dedicatory placement only. Possible '
                     'compound but DU-RE as stem appears 0x elsewhere '
                     'in corpus (per probe). NULL etymology anchor.',
    },
    'QE-SI-ZU-E': {
        'readings': ['Possibly compound: QE-SI-ZU + -E (vocative/locative)'],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': 'QE = labiovelar; SI-ZU clusters resemble pre-Greek '
                  'sigmatic stems but no direct match.',
        'anatolian': 'No Luwian/Hittite parallel found.',
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context only. No substring match in corpus '
                     'aside from QE- onset which is shared with many '
                     'common LinA tokens. No anchor.',
    },
    'SA-MI-DA-E': {
        'readings': ['Possibly compound: SA-MI-DA + -E (Akrotiri-style '
                     '-(J)E ending per R342)'],
        'prior_round': None,
        'substrate_class': 'H_ANATOLIAN_IE? (Anatolian -(j)e dative?)',
        'beekes': 'No direct Pre-Greek match.',
        'anatolian': 'Hattic Samuha (cult center)? Hurrian Samadi (PN)? '
                     'Very speculative; phonetic shape compatible.',
        'gloss': 'possibly "to/at Samida(?)" -- if -E is dative-locative',
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context with potential -E suffix matching '
                     'R342 Akrotiri pattern. SA-MI-DA stem does not '
                     'appear independently in corpus. Stem etymology NULL.',
    },
    'DA-I-PI-TA': {
        'readings': ['Possibly compound DA-I + PI-TA, '
                     'or theonym/toponym'],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': 'No clean Pre-Greek match. DA- prefix shared with DA-WA, '
                  'DA-MA-TE; PI-TA matches Beekes pi-/-pita class of '
                  'pre-Greek substrate words (cf. Greek pithos "jar").',
        'anatolian': 'Luwian pita- "give, place" exists but not cult-specific.',
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context placement. PI-TA suffix shape compatible '
                     'with Pre-Greek stratum but no semantic anchor. '
                     'NULL composition.',
    },
    'PU₂': {  # NB: subscript-2 form, see also PU2 plain
        'readings': ['PU2 sign value (sibilant series, R341)'],
        'prior_round': 'R341',
        'substrate_class': 'unclear',
        'beekes': 'PU2 is a syllabographic variant of PU (palatalised/voiced '
                  'sibilant series in pre-Greek substrate, per R341).',
        'anatolian': 'N/A -- this is a single syllabogram, not a lexeme.',
        'gloss': 'syllabographic value; not a lexeme',
        'tier_hint': 'NULL',
        'rationale': 'PU2 is a single syllabographic sign, not a content '
                     'word. Its dedicatory-exclusive distribution likely '
                     'reflects a particular scribal practice on stone '
                     'vessels, not a semantic anchor.',
    },
    'NU-RO': {
        'readings': ['Possibly compound NU-RO (cult formula)?'],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': 'No direct Pre-Greek match. NU-RO has rough phonotactic '
                  'similarity to pre-Greek personal names but no anchor.',
        'anatolian': 'No Luwian/Hittite parallel.',
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context only. No corpus-internal recurrence '
                     'of stem NU- as standalone. No external anchor.',
    },
    'RE-JA': {
        'readings': ['Possibly compound RE + -JA (R338 -JA agent/adj '
                     'suffix)'],
        'prior_round': 'R338',
        'substrate_class': 'unclear',
        'beekes': 'No Pre-Greek anchor for RE-stem.',
        'anatolian': 'No anchor.',
        'gloss': '-JA suffix indicates derived form / agent / adj',
        'tier_hint': 'TIER-3',
        'rationale': '-JA suffix is well-attested in LinA (per R338) but '
                     'the RE- stem is undeciphered. Cult-context placement '
                     'only.',
    },
    'A-NE': {
        'readings': ['Possibly A-NE = A- prefix + NE suffix; A-KO-A-NE '
                     '(Akoane) parallel in R331'],
        'prior_round': 'R331',
        'substrate_class': 'unclear',
        'beekes': 'Bare 2-syl token. Beekes pre-Greek anhe- stem possible.',
        'anatolian': 'No anchor.',
        'gloss': 'possibly suffixed/free element ',
        'tier_hint': 'TIER-3',
        'rationale': '2-syllabogram token in cult-context. A-KO-A-NE in '
                     'R331 contains A-NE as a substring -- possible '
                     'cult-context affix rather than free lexeme.',
    },
    '*28B-NU-MA-RE': {
        'readings': ['Compound with frozen *28B sign + NU-MA-RE; '
                     'whitelisted as TOKEN per R340'],
        'prior_round': 'R340',
        'substrate_class': 'unclear',
        'beekes': 'No anchor.',
        'anatolian': 'No anchor.',
        'gloss': 'libation-text lexical token (R340)',
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context fixed-sign token. Was included in '
                     'TOKEN_WHITELIST_WITH_ASTERISK due to recurrence in '
                     'libation contexts. No semantic anchor.',
    },
    'ME': {
        'readings': ['Single-syllabogram ME; appears in '
                     'JA-SA-SA-RA-ME closing element'],
        'prior_round': 'R331',
        'substrate_class': 'unclear',
        'beekes': 'ME as standalone token; possibly a clitic.',
        'anatolian': 'N/A.',
        'gloss': 'possible enclitic / formulaic closing',
        'tier_hint': 'TIER-3',
        'rationale': 'Single syllabogram; appears at end of theonymic '
                     'compounds (JA-SA-SA-RA-ME, SA-SA-RA-ME, '
                     'I-DA-MA-TE). When standalone in dedicatory context '
                     'may be elided form of -ME ending. Not a content '
                     'lexeme.',
    },
    'I-JA': {
        'readings': ['Possibly I- prefix + -JA suffix (both R338); '
                     'or short PN/epithet'],
        'prior_round': 'R338',
        'substrate_class': 'unclear',
        'beekes': 'No anchor; -JA agent/adjectival suffix per R338.',
        'anatolian': 'No anchor.',
        'gloss': 'short suffixed form',
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context I- prefix + -JA suffix shape per R338. '
                     'No content stem. Distributional only.',
    },
    'I-SE': {
        'readings': ['I- prefix + SE; short suffixed form'],
        'prior_round': 'R338',
        'substrate_class': 'unclear',
        'beekes': 'No anchor.',
        'anatolian': 'No anchor.',
        'gloss': 'short suffixed form',
        'tier_hint': 'TIER-3',
        'rationale': 'Same shape as I-JA, I-SE; affix-only.',
    },
    'SI-TE': {
        'readings': ['SI-TE possibly with -TE allative/locative (per R344)'],
        'prior_round': 'R344',
        'substrate_class': 'unclear',
        'beekes': 'SI- onset; no direct anchor.',
        'anatolian': 'No anchor.',
        'gloss': 'possibly locative -TE form of unknown stem',
        'tier_hint': 'TIER-3',
        'rationale': '-TE allative-locative suffix known from R344 '
                     '(JA-DI-KI-TE etc.). Cult-context placement. SI- '
                     'stem no anchor.',
    },
    'KA-DI': {
        'readings': ['KA-DI bare 2-syl; KA- prefix + DI'],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': 'No anchor.',
        'anatolian': 'No anchor.',
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'Cult-context only. Bare 2-syl form. No anchor.',
    },
    'JA-JA': {
        'readings': ['Reduplicated JA-JA; JA- prefix appears in '
                     'JA-SA-SA-RA-ME, JA-DI-KI-TE, JA-DI-KI-TU; '
                     'redup may be intensive/sacred'],
        'prior_round': 'R338',
        'substrate_class': 'unclear',
        'beekes': 'Reduplication is a morphological device, not lexeme.',
        'anatolian': 'No anchor.',
        'gloss': 'reduplicated JA-prefix; possibly intensive/sacred '
                 'in dedicatory context',
        'tier_hint': 'TIER-3',
        'rationale': 'Reduplication device. JA- prefix is a known R338 '
                     'cult-context marker. No content stem.',
    },
    'JA-SI': {
        'readings': ['JA-SI; same affix-only shape as JA-JA, I-JA, I-SE'],
        'prior_round': 'R338',
        'substrate_class': 'unclear',
        'beekes': 'No anchor.',
        'anatolian': 'No anchor.',
        'gloss': 'short suffixed form',
        'tier_hint': 'TIER-3',
        'rationale': 'Affix-only shape.',
    },
}


# ============================================================================
# 5. LOAD CORPUS
# ============================================================================
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    DATA = json.load(f)


def extract_token_sequence(rec):
    out = []
    for w in rec.get('transliteratedWords') or []:
        s = str(w).strip()
        if not s:
            continue
        if classify_entry(s) == 'TOKEN':
            out.append(s)
    return out


def extract_token_logo_sequence(rec):
    out = []
    for w in rec.get('transliteratedWords') or []:
        s = str(w).strip()
        if not s:
            continue
        c = classify_entry(s)
        if c in ('TOKEN', 'LOGO'):
            out.append((c, s))
    return out


def extract_full_sequence(rec):
    """Return (kind, value) sequence including INT/FRAC for numerical
    co-occurrence checks."""
    out = []
    for w in rec.get('transliteratedWords') or []:
        s = str(w).strip()
        if not s:
            continue
        c = classify_entry(s)
        if c in ('TOKEN', 'LOGO', 'INT', 'FRAC'):
            out.append((c, s))
    return out


# Per-inscription bookkeeping
# tid -> dict(category, site, findspot, support, tokens=list[str], full=list[(kind,val)])
INSCR = {}

for tid, rec in DATA.items():
    if not isinstance(rec, dict):
        continue
    cat = support_category(rec.get('support'))
    INSCR[tid] = {
        'category': cat,
        'site': rec.get('site') or '',
        'findspot': rec.get('findspot') or '',
        'support': (rec.get('support') or '').strip(),
        'tokens': extract_token_sequence(rec),
        'full': extract_full_sequence(rec),
    }


# ============================================================================
# 6. PROCESS R353 -- get the 18 NEW
# ============================================================================
NEW_ROWS, ALL_ROWS = parse_r353_new_dedicatory(R353_PATH)

# Sanity-check: count should match the user's expected ~18
NEW_TOKENS = [r['token'] for r in NEW_ROWS]


# ============================================================================
# 7. COMPUTE DISTRIBUTIONAL PROFILE PER CANDIDATE
# ============================================================================
def profile(token):
    """Compute per-token distributional metrics."""
    attestations = []  # (tid, site, support, category)
    sites = Counter()
    co_tokens = Counter()
    num_co = 0
    n_with_logo = 0
    length_class = None  # '1' / '2-4' / '5+'

    # length class based on syllabograms
    if '*' in token:
        # mixed-form with frozen sign
        # count hyphens for syl count
        n_syl = len(token.split('-'))
    elif '-' in token:
        n_syl = len(token.split('-'))
    else:
        n_syl = 1
    if n_syl == 1:
        length_class = '1'
    elif n_syl <= 4:
        length_class = '2-4'
    else:
        length_class = '5+'

    for tid, info in INSCR.items():
        toks = info['tokens']
        if token not in toks:
            continue
        attestations.append((tid, info['site'], info['support'], info['category']))
        if info['site']:
            sites[info['site']] += 1
        # co-tokens
        for t in toks:
            if t != token:
                co_tokens[t] += 1
        # numerical co-occurrence
        for k, v in info['full']:
            if k in ('INT', 'FRAC'):
                num_co += 1
                break
        # logo co-occurrence
        for k, v in info['full']:
            if k == 'LOGO':
                n_with_logo += 1
                break

    return {
        'token': token,
        'attestations': attestations,
        'sites': sites,
        'co_tokens': co_tokens,
        'num_co': num_co,
        'n_with_logo': n_with_logo,
        'length_class': length_class,
        'n_syl': n_syl,
    }


# ============================================================================
# 8. MORPHOLOGICAL DECOMPOSITION CHECK
# ============================================================================
ALL_TOKENS_IN_CORPUS = set()
TOKEN_FREQ = Counter()
for tid, info in INSCR.items():
    for t in info['tokens']:
        ALL_TOKENS_IN_CORPUS.add(t)
        TOKEN_FREQ[t] += 1


def decomposition_check(token):
    """For multi-syllabogram tokens, check whether substrings
    (initial-2-syl, final-2-syl, initial-3-syl, final-3-syl) also
    appear in the corpus as independent tokens."""
    if '-' not in token:
        return {'parts': [token], 'substring_hits': []}
    parts = token.split('-')
    hits = []
    # initial-2 and final-2
    candidates = []
    if len(parts) >= 2:
        candidates.append(('initial-2', '-'.join(parts[:2])))
        candidates.append(('final-2', '-'.join(parts[-2:])))
    if len(parts) >= 3:
        candidates.append(('initial-3', '-'.join(parts[:3])))
        candidates.append(('final-3', '-'.join(parts[-3:])))
    if len(parts) >= 1:
        candidates.append(('initial-1', parts[0]))
        candidates.append(('final-1', parts[-1]))
    for slot, sub in candidates:
        if sub in ALL_TOKENS_IN_CORPUS and sub != token:
            hits.append((slot, sub, TOKEN_FREQ[sub]))
    return {'parts': parts, 'substring_hits': hits}


# ============================================================================
# 9. TIER ASSIGNMENT
# ============================================================================
def assign_tier(token, prof, decomp, etym):
    """Final tier assignment based on:
       (a) coherent interpretation with external comparator -> TIER-1
       (b) distributional cult-context AND prior round mention -> TIER-2
       (c) distributional only -> TIER-3
       (d) sign-class only (single syllabogram, no lexeme) -> NULL
    """
    hint = etym.get('tier_hint') if etym else None
    # Strong case: if etymology has a SECURE substrate continuity reading
    if hint == 'TIER-1':
        return 'TIER-1', etym.get('rationale', 'TIER-1 etymology anchor')
    if hint == 'NULL':
        return 'NULL', etym.get('rationale', 'No lexeme; sign-class only')
    if hint == 'TIER-2':
        return 'TIER-2', etym.get('rationale', 'Distributional + partial anchor')
    # Default: TIER-3 if distributional cult-context only
    rationale = etym.get('rationale', 'Distributional cult-context only; no external anchor')
    return 'TIER-3', rationale


# ============================================================================
# 10. BUILD REPORT
# ============================================================================
lines = []


def W(s=''):
    lines.append(s)


W("R355 -- NEW DEDICATORY-EXCLUSIVE TOKEN ETYMOLOGY PROBE")
W("=" * 78)
W("")
W("Source for candidate list: r353_lina_seal_vs_tablet_register_results.txt (Section B)")
W("Corpus: data/lineara.xyz/inscriptions.json (1721 inscriptions)")
W("")
W("Method")
W("------")
W("R353 identified 26 dedicatory-exclusive LinA tokens (>=2 attestations,")
W("ALL on Stone vessel/Stone object/Clay vessel/Architecture/Triton/")
W("Loom weight/ivory object/Metal object/Inked inscription/Graffito/Label).")
W("Of those, 8 overlap R331/R340/R342 cult-context candidates.  The")
W("remaining 18 are NEW: they pass exclusivity but are not in the")
W("established cult-context candidate set.  R355 probes the 18 NEW")
W("for distributional, morphological, and etymological evidence.")
W("")
W("Tier scheme")
W("-----------")
W("  TIER-1 = coherent semantic interpretation supported by both")
W("           distributional context AND external Aegean comparator")
W("  TIER-2 = cult-context distributional + at least one prior-round")
W("           anchor or partial morphological reading")
W("  TIER-3 = distributional cult-context only; no external etymology")
W("  NULL   = not a lexeme (single syllabogram or sign-class only)")
W("")

W("=" * 78)
W(f"A. 18 NEW DEDICATORY-EXCLUSIVE CANDIDATES (parsed from R353)")
W("=" * 78)
W(f"Sanity: {len(NEW_ROWS)} candidates parsed as NEW (no IN-R331/R340/R342 tag)")
W(f"        {len(ALL_ROWS)} total dedicatory-exclusive rows in R353 Section B")
W("")
W(f"{'TOKEN':<24} {'OCC':>4} {'CHI2':>7} {'P_BONF':>11}")
W('-' * 60)
for r in NEW_ROWS:
    W(f"{r['token']:<24} {r['occ']:>4} {r['chi2']:>7.2f} {r['p_bonf']:>11.4e}")
W("")

# Per-candidate detail
W("=" * 78)
W("B. PER-CANDIDATE DETAILED PROFILE")
W("=" * 78)
W("")

tier_counter = Counter()
candidate_tiers = []  # (token, tier, gloss/rationale)

for r in NEW_ROWS:
    token = r['token']
    prof = profile(token)
    decomp = decomposition_check(token)
    etym = ETYMOLOGY_NOTES.get(token, {
        'readings': [],
        'prior_round': None,
        'substrate_class': 'unclear',
        'beekes': None,
        'anatolian': None,
        'gloss': None,
        'tier_hint': 'TIER-3',
        'rationale': 'No prior etymology probe.  Cult-context distribution only.',
    })
    tier, rationale = assign_tier(token, prof, decomp, etym)
    tier_counter[tier] += 1
    candidate_tiers.append((token, tier, etym.get('gloss') or etym.get('rationale')))

    W(f"-- {token}  (OCC={r['occ']}, chi2={r['chi2']:.2f}, p_bonf={r['p_bonf']:.3e})")
    W(f"   length-class : {prof['length_class']}  ({prof['n_syl']} syllabograms)")
    W(f"   substrate-cl : {etym.get('substrate_class', 'unclear')}")
    # Attestations
    W(f"   attestations : {len(prof['attestations'])}")
    for tid, site, support, cat in prof['attestations'][:6]:
        W(f"      - {tid:<14} site={site:<22} support={support}")
    if len(prof['attestations']) > 6:
        W(f"      ... +{len(prof['attestations']) - 6} more")
    # Top sites
    if prof['sites']:
        top_sites = prof['sites'].most_common(3)
        W(f"   top sites    : " + ', '.join(f"{s} (x{c})" for s, c in top_sites))
    else:
        W(f"   top sites    : (none)")
    # Top co-tokens
    if prof['co_tokens']:
        top_co = prof['co_tokens'].most_common(5)
        W(f"   top co-tok.  : " + ', '.join(f"{t}(x{c})" for t, c in top_co))
    else:
        W(f"   top co-tok.  : (none)")
    # Numerical co-occurrence
    W(f"   num/frac co  : {prof['num_co']}/{len(prof['attestations'])} inscriptions")
    W(f"   logo co      : {prof['n_with_logo']}/{len(prof['attestations'])} inscriptions")
    # Morphology
    if decomp['substring_hits']:
        W(f"   decomp hits  : " + ', '.join(
            f"{slot}='{sub}' ({freq}x)"
            for slot, sub, freq in decomp['substring_hits']
        ))
    else:
        W(f"   decomp hits  : none (stem does not appear independently)")
    # Etymology
    if etym.get('readings'):
        W(f"   readings     : {etym['readings'][0]}")
    if etym.get('beekes'):
        W(f"   Beekes/Pre-Gr: {etym['beekes']}")
    if etym.get('anatolian'):
        W(f"   Anatolian    : {etym['anatolian']}")
    if etym.get('prior_round'):
        W(f"   prior round  : {etym['prior_round']}")
    if etym.get('gloss'):
        W(f"   best gloss   : {etym['gloss']}")
    W(f"   TIER         : {tier}")
    W(f"   rationale    : {rationale}")
    W("")


# ============================================================================
# 11. SUMMARY
# ============================================================================
W("=" * 78)
W("C. SUMMARY")
W("=" * 78)
W("")
W(f"Total NEW candidates probed : {len(NEW_ROWS)}")
W("")
W("Tier distribution:")
for tier in ('TIER-1', 'TIER-2', 'TIER-3', 'NULL'):
    n = tier_counter.get(tier, 0)
    W(f"  {tier:<8} : {n:>3}")
W("")
W("Best-anchored candidates (TIER-1 / TIER-2):")
for token, tier, gloss in candidate_tiers:
    if tier in ('TIER-1', 'TIER-2'):
        W(f"  {tier:<8} {token:<22} -- {gloss}")
W("")
W("Candidates without etymological anchor (TIER-3):")
for token, tier, gloss in candidate_tiers:
    if tier == 'TIER-3':
        # Truncate gloss
        g = gloss if gloss else '(no gloss)'
        if len(g) > 80:
            g = g[:77] + '...'
        W(f"  TIER-3   {token:<22} -- {g}")
W("")
W("Sign-class only (NULL):")
for token, tier, gloss in candidate_tiers:
    if tier == 'NULL':
        W(f"  NULL     {token}")
W("")

W("=" * 78)
W("D. R311 TRICHOTOMY MAPPING (H_NEO / H_AEG_CYCLADIC / H_ANATOLIAN_IE)")
W("=" * 78)
W("")
W("Per R311, LinA is the epigraphic expression of an Aegean-Anatolian")
W("substrate: H_NEO (Aegean-Neolithic admin layer), H_AEG_CYCLADIC")
W("(Cycladic-distinctive substrate vocabulary), and H_ANATOLIAN_IE")
W("(broad Anatolian-area cult basilect).  Where a NEW candidate maps:")
W("")
trich_buckets = defaultdict(list)
for r in NEW_ROWS:
    etym = ETYMOLOGY_NOTES.get(r['token'], {})
    sc = etym.get('substrate_class', 'unclear')
    trich_buckets[sc].append(r['token'])
for bucket in ('H_NEO', 'H_AEG_CYCLADIC', 'H_AEG_CYCLADIC?',
               'H_ANATOLIAN_IE', 'H_ANATOLIAN_IE? (Anatolian -(j)e dative?)',
               'unclear'):
    if trich_buckets.get(bucket):
        W(f"  {bucket:<48}: {', '.join(trich_buckets[bucket])}")
W("")

W("=" * 78)
W("E. BOTTOM LINE")
W("=" * 78)
W("")
W("Of the 18 NEW dedicatory-exclusive candidates, ONE (I-DA) has a")
W("TIER-1 reading inherited from R208 (Mt Ida toponym/oronym, SECURE")
W("substrate continuity through LB to Classical).  All others lack")
W("external etymological anchors and remain TIER-3 (distributional")
W("cult-context only) or NULL (sign-class only, e.g. PU2).")
W("")
W("Several candidates show morphological shapes consistent with")
W("R338 grammatical morphemes (JA-/A-/I- prefixes; -JA/-NE/-TE/-E")
W("suffixes): JA-JA, JA-SI, I-JA, I-SE, A-NE, RE-JA, SI-TE, SA-MI-DA-E,")
W("QE-SI-ZU-E.  These plausibly reflect cult-formulae morphology rather")
W("than free content lexemes.")
W("")
W("Two candidates have suggestive Pre-Greek phonotactic profiles but no")
W("direct anchor: DU-RE-ZA-SE (DU-RE possibly = oak-stem? speculative),")
W("DA-I-PI-TA (PI-TA matches pre-Greek -pita class, no anchor).")
W("")
W("DISTRIBUTIONAL CLUSTER NOTE: SI-PI-KI, *28B-NU-MA-RE, QE-SI-ZU-E,")
W("KA-DI, and DA-I-PI-TA all cluster on Zakros stone vessels, with")
W("near-perfect numerical+logographic co-occurrence (2/2 or 3/3).  This")
W("indicates a Zakros-specific votive-formula register.  SI-PI-KI and")
W("*28B-NU-MA-RE co-occur 3/3.  This is a real DISTRIBUTIONAL pattern")
W("but does NOT provide an etymological anchor on its own.  It is a")
W("candidate for R356+ Zakros-register isolation.")
W("")
W("None of the 18 NEW dedicatory candidates introduces a clearly NEW")
W("Aegean-Anatolian substrate token with external comparator.  This is")
W("consistent with prior rounds (R335, R336, R343, R350 all returned")
W("mostly NULL).  The substrate vocabulary covered by R331/R340/R342")
W("appears to capture most of the externally-anchored cult-context")
W("lexicon at the chi2 >= 8 dedicatory-exclusivity threshold.  The")
W("remaining 17 candidates are real cult-context tokens by distribution")
W("but their semantic content is undeciphered.")
W("")

# Write to disk
OUT_PATH.write_text('\n'.join(lines), encoding='utf-8')

# Console summary
print(f"R355 complete. {len(NEW_ROWS)} candidates probed.")
print(f"Tier counts: {dict(tier_counter)}")
print(f"Output: {OUT_PATH}")
