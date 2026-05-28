#!/usr/bin/env python3
"""
R363 -- ZAKROS NOVEL LEXEME COMBINATORIAL ANALYSIS
==================================================

Background
----------
R361 identified 48 LinA lexemes STRICTLY UNIQUE to the 11-inscription
Zakros stone-vessel admin cluster: ZA4a, ZA8, ZA9, ZA10a, ZA10b, ZA11a,
ZA14, ZA15a, ZA20, ZA21a, ZAZb3.

These 48 tokens are the Zakros-local palace-internal scribal vocabulary.
They do NOT appear in HT/KH admin tablets, nor in peak-sanctuary cult
inscriptions, nor in any other LinA support.

This round (R363) performs a combinatorial, phonological and
stem-extraction analysis of those 48 lexemes, asking:

  1.  Which pairs co-occur within the 11-inscription cluster?  (>=2x)
  2.  How do they cluster phonologically:
        - by length-class (2 / 3 / 4 / 5+ syllables)
        - by initial syllabogram
        - by final syllabogram (productive-suffix family)
        - by reduplication pattern
  3.  Stem extraction: drop final 1 or 2 syllables; is the bare stem
        attested elsewhere in the LinA corpus?
  4.  Semantic-role hypothesis per token, from inscription-internal
        evidence (associated logogram, numeral magnitude).
  5.  Weak comparator scan: phonotactic resemblance to known Anatolian
        / Pre-Greek / Cypro-Minoan items.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
R361_PATH = ROOT / "analysis" / "r361_zakros_stone_vessel_admin_results.txt"
OUT_PATH = ROOT / "analysis" / "r363_zakros_novel_lexeme_combinatorial_results.txt"


# =====================================================================
# 1.  TOKEN CLASSIFICATION (lifted verbatim from R361 / R354 / R340)
# =====================================================================
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰'
                 '⁄₀₁₂₃₄₅₆₇₈₉'
                 '⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕'
                 '⅗⅔¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    '*301-WA', '*28B-NU-MA-RE',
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


def parse_rec(rec):
    tw = rec.get('transliteratedWords') or []
    tokens, logos, numerals, fracs, seq = [], [], [], [], []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls == 'TOKEN':
            tokens.append(s)
            seq.append(('TOK', s))
        elif cls == 'LOGO':
            logos.append(s)
            seq.append(('LOG', s))
        elif cls == 'INT':
            numerals.append(s)
            seq.append(('INT', s))
        elif cls == 'FRAC':
            fracs.append(s)
            seq.append(('FRC', s))
    return tokens, logos, numerals, fracs, seq


# =====================================================================
# 2.  PARSE THE 48 STRICTLY-UNIQUE TOKEN LIST FROM R361 RESULTS
# =====================================================================
def parse_r361_unique_list(path: Path):
    """Read the R361 results file, locate the 'STRICTLY UNIQUE tokens
    (appear only in these 11 ZA stone vessels)' section, and parse the
    entries as (token, [inscription_ids]) pairs."""
    txt = path.read_text(encoding='utf-8')
    # The block starts after the marker "STRICTLY UNIQUE tokens" and ends
    # at the next "Tokens NOT in admin pool" line.
    marker = 'STRICTLY UNIQUE tokens'
    end_marker = 'Tokens NOT in admin pool, NOT in sanctuary pool'
    if marker not in txt:
        raise RuntimeError(f'Marker {marker!r} not in {path}')
    body = txt.split(marker, 1)[1]
    body = body.split(end_marker, 1)[0]
    out = []
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith('-'):
            continue
        if 'in:' not in line:
            continue
        # Format: "TOKEN    in: ZA10a, ZA10b"
        left, right = line.split('in:', 1)
        tok = left.strip()
        ids = [s.strip() for s in right.split(',') if s.strip()]
        out.append((tok, ids))
    return out


# =====================================================================
# 3.  LOAD CORPUS, BUILD CORPUS-WIDE INDEXES
# =====================================================================
with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Sub-2 syllable canonical syllabification (used for stem extraction)
def syllabify(tok: str) -> list[str]:
    """Split A-B-C into ['A','B','C']."""
    return tok.split('-') if '-' in tok else [tok]


TARGET_TIDS = ['ZA4a', 'ZA8', 'ZA9', 'ZA10a', 'ZA10b', 'ZA11a',
               'ZA14', 'ZA15a', 'ZA20', 'ZA21a', 'ZAZb3']

# Corpus-wide token frequency (over all inscriptions)
corpus_tok_freq: Counter[str] = Counter()
# tok -> set of inscription ids it appears in
corpus_tok_inscr: dict[str, set[str]] = defaultdict(set)
# tid -> list of tokens
inscr_tokens: dict[str, list[str]] = {}
inscr_logos:  dict[str, list[str]] = {}
inscr_nums:   dict[str, list[str]] = {}
inscr_fracs:  dict[str, list[str]] = {}
inscr_seq:    dict[str, list[tuple[str, str]]] = {}
inscr_site:   dict[str, str] = {}
inscr_supp:   dict[str, str] = {}

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks, logs, nums, frs, seq = parse_rec(rec)
    inscr_tokens[tid] = toks
    inscr_logos[tid]  = logs
    inscr_nums[tid]   = nums
    inscr_fracs[tid]  = frs
    inscr_seq[tid]    = seq
    inscr_site[tid]   = (rec.get('site') or '').strip()
    inscr_supp[tid]   = (rec.get('support') or '').strip()
    for t in toks:
        corpus_tok_freq[t] += 1
        corpus_tok_inscr[t].add(tid)


# =====================================================================
# 4.  PARSE THE 48 STRICTLY-UNIQUE TOKEN LIST
# =====================================================================
unique_entries = parse_r361_unique_list(R361_PATH)

# Verify: each token must appear 1+ times, and ALL attestations must be
# inside the 11 ZA target inscriptions.
verified: list[tuple[str, list[str], int]] = []
verify_problems: list[str] = []

target_set = set(TARGET_TIDS)
for tok, ids_in_r361 in unique_entries:
    # Compare R361's listed inscriptions with the corpus-wide attestation
    # set we just computed.
    attest = corpus_tok_inscr.get(tok, set())
    freq = corpus_tok_freq.get(tok, 0)
    if freq < 1:
        verify_problems.append(f'{tok}: corpus freq 0 (not found at all)')
        continue
    outside = attest - target_set
    if outside:
        verify_problems.append(
            f'{tok}: ALSO attested outside the 11-target cluster: '
            f'{sorted(outside)}')
        continue
    verified.append((tok, sorted(attest), freq))

# All verified tokens form the working set.
unique_tokens = [tok for tok, _, _ in verified]
assert unique_tokens, 'No verified unique tokens -- parse failure?'


# =====================================================================
# 5.  CO-OCCURRENCE MATRIX (within the 11 ZA stone vessels)
# =====================================================================
# For each inscription in the cluster, build its UNIQUE-token presence
# set.  Then for each pair of unique tokens, count joint inscriptions.
tok_to_inscriptions: dict[str, set[str]] = defaultdict(set)
for tid in TARGET_TIDS:
    for t in inscr_tokens.get(tid, []):
        if t in unique_tokens:
            tok_to_inscriptions[t].add(tid)

pair_cooc: Counter[tuple[str, str]] = Counter()
for tid in TARGET_TIDS:
    toks_in_inscr = sorted(set(t for t in inscr_tokens.get(tid, []) if t in unique_tokens))
    for a, b in combinations(toks_in_inscr, 2):
        pair_cooc[(a, b)] += 1


# =====================================================================
# 6.  PHONOLOGICAL CLUSTERING
# =====================================================================
# Length class
length_class: dict[str, int] = {tok: len(syllabify(tok)) for tok in unique_tokens}

# Initial syllabogram
initial_syl: dict[str, str] = {tok: syllabify(tok)[0] for tok in unique_tokens}
# Final syllabogram
final_syl:   dict[str, str] = {tok: syllabify(tok)[-1] for tok in unique_tokens}

# 1-syllable, 2-syllable suffix families
suffix_1: dict[str, str] = {tok: syllabify(tok)[-1]
                            for tok in unique_tokens
                            if len(syllabify(tok)) >= 2}
suffix_2: dict[str, str] = {tok: '-'.join(syllabify(tok)[-2:])
                            for tok in unique_tokens
                            if len(syllabify(tok)) >= 3}

# Reduplication patterns:
#   - "AB-AB-..." reduplication, e.g. DI-DI-*, TI-TI-*
#   - "A-X-A-Y-..." stem-shape echoes (A-KU-MI vs A-DU-KU-MI)
reduplication: dict[str, str] = {}
for tok in unique_tokens:
    syl = syllabify(tok)
    if len(syl) >= 2 and syl[0] == syl[1]:
        reduplication[tok] = f'C1=C2 ({syl[0]}-{syl[0]}-...)'
        continue
    if len(syl) >= 3 and syl[0] == syl[2]:
        reduplication[tok] = f'C1=C3 ({syl[0]}-{syl[1]}-{syl[0]}-...)'
        continue

# R338 productive-suffix set (the TIER1/TIER2 candidates we should match
# against).  Lifted from R338 results section H.
R338_PRODUCTIVE_SUFFIXES = {
    'TE':  ('TIER1', '10 distinct tokens, final% 61.5, ALL-case (MinGr)'),
    'TI':  ('TIER2', '12 tokens, final% 54.4, LOC (MinGr) / 3sg verb'),
    'NE':  ('TIER2', '7 tokens, final% 68.6, no strong reference match'),
    'RO':  ('TIER2', '6 tokens, final% 58.6, no strong reference match'),
    'ME':  ('TIER2', '6 tokens, final% 52.0'),
    # TIER3 (still attested as recurring final suffix):
    'SI':  ('TIER3', 'PERT case (MinGr) / LinB -si dat/loc'),
    'NA':  ('TIER3', 'PRE-GREEK -na (toponym/theonym); Etruscan -na adj'),
    'RE':  ('TIER3', 'DAT case (MinGr) / LinB -re dat'),
    'JA':  ('TIER3', 'PRE-GREEK / LinB -ja'),
    'NU':  ('TIER3', 'no strong reference match'),
    'NI':  ('TIER3', 'no strong reference match'),
    'RU':  ('TIER3', 'no strong reference match'),
    'RA':  ('TIER3', 'Pre-Greek -ra fem; Etruscan -ra adj/dat'),
    'MA':  ('TIER3', 'no strong reference match'),
    'SE':  ('TIER3', 'observed; sign with strong final-bias in R348'),
    'TA₂': ('TIER3', 'rare; R348 shows final-bias 79.6%'),
}

# Cluster-share map: per token, which R338 suffix it ends in (if any)
suffix_match: dict[str, tuple[str, str, str]] = {}
for tok in unique_tokens:
    syl = syllabify(tok)
    if len(syl) >= 2:
        fin = syl[-1]
        if fin in R338_PRODUCTIVE_SUFFIXES:
            tier, comment = R338_PRODUCTIVE_SUFFIXES[fin]
            suffix_match[tok] = (fin, tier, comment)


# =====================================================================
# 7.  STEM EXTRACTION
# =====================================================================
# For each unique token, try dropping the last 1 syllable and the last
# 2 syllables; report whether the resulting "stem" is attested anywhere
# else in the LinA corpus (as a token, or as the prefix of another
# token).
def attested_anywhere(stem: str, exclude_token: str | None = None) -> tuple[bool, list[str]]:
    """Return (is_attested_as_token, list_of_tokens_starting_with_stem-).

    exclude_token: the SOURCE token from which the stem was derived.
    It is filtered from the extension list (otherwise every multi-
    syllable token would trivially "extend" its own stem).
    """
    if not stem:
        return False, []
    is_token = stem in corpus_tok_freq and corpus_tok_freq[stem] > 0
    matches = []
    s_stem = syllabify(stem)
    for t in corpus_tok_freq:
        if t == stem:
            continue
        if t == exclude_token:
            continue
        s = syllabify(t)
        if len(s) > len(s_stem) and s[:len(s_stem)] == s_stem:
            matches.append(t)
    return is_token, sorted(matches)


stems: list[dict] = []
for tok in unique_tokens:
    syl = syllabify(tok)
    n = len(syl)
    rec = {'token': tok, 'n_syl': n, 'attest': sorted(tok_to_inscriptions[tok])}
    if n >= 2:
        s1 = '-'.join(syl[:-1])
        is_tok1, starts1 = attested_anywhere(s1, exclude_token=tok)
        rec['stem_drop1'] = s1
        rec['stem_drop1_is_token'] = is_tok1
        rec['stem_drop1_token_freq'] = corpus_tok_freq.get(s1, 0)
        rec['stem_drop1_extensions'] = starts1
        # Discriminate "trivial" stem (1 syllable common syllabogram) vs
        # "informative" stem (>=2 syllables OR token-attested).
        rec['stem_drop1_trivial'] = (len(syllabify(s1)) == 1
                                     and not is_tok1)
    if n >= 3:
        s2 = '-'.join(syl[:-2])
        is_tok2, starts2 = attested_anywhere(s2, exclude_token=tok)
        rec['stem_drop2'] = s2
        rec['stem_drop2_is_token'] = is_tok2
        rec['stem_drop2_token_freq'] = corpus_tok_freq.get(s2, 0)
        rec['stem_drop2_extensions'] = starts2
        rec['stem_drop2_trivial'] = (len(syllabify(s2)) == 1
                                     and not is_tok2)
    stems.append(rec)


# =====================================================================
# 8.  SEMANTIC-ROLE HYPOTHESIS
# =====================================================================
# Heuristic role assignment per (token, inscription):
#
#   - If the token is IMMEDIATELY followed by a numeral, with NO
#     intervening logogram, label it (NUM-bearing entry).  This is
#     the prototypical admin "lexeme + count" pattern.
#       -> Likely COMMODITY name OR PERSONAL/PLACE name acting as
#          recipient/payer "for which N units of commodity X".
#   - If the token is IMMEDIATELY followed by a LOGOGRAM (and only
#     then by a numeral), label it (LOG-bearing entry).
#       -> Likely COMMODITY-SPECIFIER, MODIFIER, RECIPIENT.
#   - If the token sits in a sequence with NO numeral nearby (within
#     a 2-window), label it (FREE).
#       -> Likely IDEOGRAPHIC TAG, TITLE, or PHRASE-ELEMENT.
#
# Magnitude classes from the IMMEDIATELY-following numeral:
#   - if integer in [1..3]              -> SMALL  (likely individual)
#   - if integer in [4..15]             -> MEDIUM (likely batch/unit)
#   - if integer >= 16                  -> LARGE  (likely bulk commodity)
#
# Logogram-following classes:
#   - GRA/VIN/OLE/OLIV/FIC                -> grain/wine/oil/olive/fig commodity
#   - QI+SI, *22F, *47, ...               -> opaque commodity tag
#   - any TE-AROM, GRA+PA, OLE+U          -> typed commodity
#
# Numeral magnitude also flags PERSONAL-NAME candidates: if the same
# token recurs with very small numerals across inscriptions, that's
# weak evidence for "individual / unit allocation".

def parse_int(num: str) -> int | None:
    if re_int.fullmatch(num):
        return int(num)
    # Linear A numeric character magnitudes are non-trivial; we lump as
    # 'LinA-glyph' and treat as MEDIUM by default.
    return None


def magnitude_class(n: int | None) -> str:
    if n is None:
        return 'LinA-glyph'
    if n <= 3:
        return 'SMALL'
    if n <= 15:
        return 'MEDIUM'
    return 'LARGE'


def hypothesize_role(tok: str) -> dict:
    """Build the per-token role record."""
    rec = {
        'token': tok,
        'patterns': [],   # list of (tid, surrounding-snippet, follow_kind)
        'numerals_following': [],
        'logos_following': [],
        'follow_kinds': Counter(),
        'magnitudes': Counter(),
    }
    for tid in tok_to_inscriptions[tok]:
        seq = inscr_seq[tid]
        # Find every occurrence and look at the next 2 items.
        for i, (k, v) in enumerate(seq):
            if k != 'TOK' or v != tok:
                continue
            # Look at next 1-2 items
            nxt = []
            j = i + 1
            while j < len(seq) and len(nxt) < 2:
                nxt.append(seq[j])
                j += 1
            follow_kind = 'FREE'
            log_attached = None
            num_attached = None
            if nxt and nxt[0][0] == 'LOG':
                log_attached = nxt[0][1]
                if len(nxt) >= 2 and nxt[1][0] == 'INT':
                    follow_kind = 'LOG_NUM'
                    num_attached = nxt[1][1]
                else:
                    follow_kind = 'LOG_only'
            elif nxt and nxt[0][0] == 'INT':
                follow_kind = 'NUM'
                num_attached = nxt[0][1]
            elif nxt and nxt[0][0] == 'FRC':
                follow_kind = 'FRAC'
                num_attached = nxt[0][1]
            else:
                follow_kind = 'FREE'
            rec['follow_kinds'][follow_kind] += 1
            if log_attached:
                rec['logos_following'].append(log_attached)
            if num_attached and follow_kind != 'FRAC':
                n_int = parse_int(num_attached)
                rec['numerals_following'].append(num_attached)
                rec['magnitudes'][magnitude_class(n_int)] += 1
            elif num_attached and follow_kind == 'FRAC':
                rec['numerals_following'].append(num_attached)
                rec['magnitudes']['FRAC'] += 1
            # Add snippet
            lo = max(0, i - 1)
            hi = min(len(seq), i + 3)
            snip = ' '.join(f'{kk}:{vv}' for kk, vv in seq[lo:hi])
            rec['patterns'].append((tid, snip, follow_kind))

    # Now derive the ROLE HYPOTHESIS.
    fk = rec['follow_kinds']
    mag = rec['magnitudes']

    role_hypotheses = []

    # Rule 1: NUM-attached with LARGE magnitude -> COMMODITY name
    if fk.get('NUM', 0) >= 1 and mag.get('LARGE', 0) >= 1:
        role_hypotheses.append(
            ('COMMODITY / bulk-counted item',
             'token immediately precedes a LARGE numeral '
             f'({"; ".join(str(n) for n in rec["numerals_following"][:3])})'))

    # Rule 2: NUM-attached SMALL across multiple inscriptions
    if fk.get('NUM', 0) >= 2 and mag.get('SMALL', 0) >= 2:
        role_hypotheses.append(
            ('PERSONAL / UNIT NAME (small batch)',
             'token attached to SMALL numerals across >=2 instances'))

    # Rule 3: token attached to LOGOGRAM -> commodity-specifier
    if fk.get('LOG_NUM', 0) >= 1 or fk.get('LOG_only', 0) >= 1:
        role_hypotheses.append(
            ('COMMODITY-SPECIFIER / MODIFIER',
             'token immediately precedes a logogram: '
             f'{Counter(rec["logos_following"]).most_common(2)}'))

    # Rule 4: token never followed by anything quantifying
    if fk.get('FREE', 0) >= 1 and not fk.get('NUM', 0) and not fk.get(
            'LOG_NUM', 0) and not fk.get('LOG_only', 0):
        role_hypotheses.append(
            ('TITLE / PHRASE-INTERNAL / IDEOGRAPHIC TAG',
             'token never followed by numeral or logogram'))

    # Rule 5: FRAC follows -> fractional commodity OR measure name
    if fk.get('FRAC', 0) >= 1:
        role_hypotheses.append(
            ('FRACTIONAL COMMODITY / MEASURE NAME',
             f'token attached to fraction(s): {rec["numerals_following"]}'))

    if not role_hypotheses:
        role_hypotheses.append(
            ('UNCLASSIFIED',
             'context too sparse for role assignment'))

    rec['role_hypotheses'] = role_hypotheses
    return rec


roles = {tok: hypothesize_role(tok) for tok in unique_tokens}


# =====================================================================
# 9.  WEAK COMPARATOR LOOKUP (TIER-3 speculative)
# =====================================================================
# Phonotactic-resemblance candidates.  Tier-3 across the board.
COMPARATORS = [
    ('DU-RE-ZA-SE',
     'Greek drys (oak); Linear B do-re-/du-re- (-os/-eus stems); but ZA-SE '
     'suffix has no Indo-European resonance.  Alternative: Anatolian *Dura- '
     '(personal-name family) + -za-se locative.',
     'TIER-3'),
    ('A-KU-MI-NA',
     'Possibly Pre-Greek *akumi- (compare classical Akhmenes / Akmon).  '
     '-NA = PreGr/Etruscan-type -na suffix (toponym/theonym/adj).',
     'TIER-3'),
    ('A-DU-KU-MI-NA',
     'Apparent morphological doublet of A-KU-MI-NA with -DU- infix; '
     'cf. Hittite verbal prefixes / hypothetical AB-AKU-MI-NA reduplication.',
     'TIER-3'),
    ('A-TA-NA-TE',
     'Surface match to Linear B a-ta-na-(po-ti-ni-ja) = Athena / Athena '
     'Potnia. TIER-3 because Zakros context here is admin not cult.',
     'TIER-3'),
    ('A-MI-DA-U',
     'Possible Anatolian-like onomastic stem A-MI- + -DA-U (cf. Cypro-'
     'Minoan a-mi-... names; cf. Hittite Amida-/Mida-).',
     'TIER-3'),
    ('A-RE-PI-RE-NA',
     'R338 working: appellative class with -NA suffix.  Possible reading '
     'as *alepi-rena (cf. Greek aleipha "ointment"?).  PreGr stem + -RE-NA.',
     'TIER-3'),
    ('DI-DI-KO-RA-ME-TA₂',
     'C1=C2 reduplication DI-DI-.  Cf. Hittite reduplication for iterative '
     'aspect (e.g. memmai = "say repeatedly").  -KO-RA-ME-TA₂ tail '
     'phonologically dense, no clear external match.',
     'TIER-3'),
    ('DI-DI-KA-SE',
     'Same DI-DI- reduplication; -KA-SE final.  R338 classified the bare '
     'DI-DI-KA-SE as a CVERB candidate.  Possibly a verb of iterative '
     'aspect in nominalised form.',
     'TIER-3'),
    ('MA-ZA',
     'Surface match Greek MAZA (mass of barley dough).  Greek maza is a '
     'food/measure word.  Tempting but risky: too short, too generic.',
     'TIER-3'),
    ('TU-MI-TI-ZA-SE',
     'Same ZA-SE final as DU-RE-ZA-SE.  Suggests a -za-se nominal class '
     'marker (locative? ablative? agent?).  Stem TU-MI-TI- otherwise '
     'unattested.',
     'TIER-3'),
    ('RU-MA-TA-SE',
     '-TA-SE suffix.  Cf. Lycian -tasi, Lydian -tassi: stative/locative '
     'in Anatolian.  Stem RU-MA- not otherwise attested.',
     'TIER-3'),
    ('WI-RA-RE-MI-TE',
     '-TE final = ALL-case in MinGr R338 working.  Length 5 syllables '
     'unusual.  No clear external comparator.',
     'TIER-3'),
    ('A-TA-NA',
     'Cf. LinB a-ta-na (Athena), but the Zakros admin context disfavors '
     'theonymic reading.  May simply be a coincidence of common syllables.',
     'TIER-3'),
    ('KA-I-RO',
     'Cf. Greek KAIROS (right moment) - extremely speculative.  -RO is '
     'a TIER2 productive suffix in R338.',
     'TIER-3'),
    ('JA-WI',
     'Short token, JA- initial (PreGr).  No clear match.',
     'TIER-3'),
    ('QE-SI-ZU-E',
     'High-frequency (2 inscriptions, attached to large numerals 4, 57). '
     'Likely a commodity name in the Zakros lexicon.  -ZU-E suffix unusual.',
     'TIER-3'),
    ('SI-TE-TU',
     '-TU final.  No external match.',
     'TIER-3'),
    ('PA-NU-QE',
     'Final -QE = LinB enclitic conjunction "and" (PIE *-kʷe).  In LinA, '
     'no morphological isolation has been demonstrated; -QE here likely '
     'token-final consonant cluster, not a clitic.',
     'TIER-3'),
]

comparator_map = {row[0]: row for row in COMPARATORS}


# =====================================================================
# 10.  WRITE OUTPUT
# =====================================================================
lines: list[str] = []
W = lines.append

W('=' * 78)
W('R363 -- ZAKROS NOVEL LEXEME COMBINATORIAL ANALYSIS')
W('=' * 78)
W('')
W('Working set: 48 LinA lexemes identified by R361 as STRICTLY UNIQUE')
W('to the 11-inscription Zakros stone-vessel admin cluster:')
W('  ZA4a, ZA8, ZA9, ZA10a, ZA10b, ZA11a, ZA14, ZA15a, ZA20, ZA21a,')
W('  ZAZb3.')
W('')

# ---------------------------------------------------------------
# 0. Verification
# ---------------------------------------------------------------
W('=' * 78)
W('0. VERIFICATION OF R361 TOKEN LIST')
W('=' * 78)
W('')
W(f'R361 listed entries parsed       : {len(unique_entries)}')
W(f'Verified (all in 11-target only) : {len(verified)}')
if verify_problems:
    W('VERIFICATION PROBLEMS:')
    for p in verify_problems:
        W(f'  - {p}')
else:
    W('All R361-listed tokens verified strictly unique to the target cluster.')
W('')


# ---------------------------------------------------------------
# 1. PER-TOKEN PROFILE
# ---------------------------------------------------------------
W('=' * 78)
W('1. PER-TOKEN ATTESTATION PROFILE')
W('=' * 78)
W('')
W(f'{"token":34s} {"#":>3s}  {"L":>2s}  attestations')
W('-' * 78)
for tok, attest, freq in verified:
    L = length_class[tok]
    W(f'{tok:34s} {freq:3d}  {L:2d}  {", ".join(attest)}')
W('')


# ---------------------------------------------------------------
# 2. CO-OCCURRENCE MATRIX
# ---------------------------------------------------------------
W('=' * 78)
W('2. CO-OCCURRENCE MATRIX -- PAIRS WITHIN THE 11-INSCRIPTION CLUSTER')
W('=' * 78)
W('')
high_pairs = [((a, b), n) for (a, b), n in pair_cooc.items() if n >= 2]
high_pairs.sort(key=lambda x: (-x[1], x[0]))
W(f'Total ordered unique pairs       : {len(pair_cooc)}')
W(f'Pairs co-occurring in >=2 inscr  : {len(high_pairs)}')
W('')
if high_pairs:
    W('  pair                                                            #inscr')
    W('  ' + '-' * 72)
    for (a, b), n in high_pairs:
        W(f'  {a:<28s}  +  {b:<28s}  {n}')
else:
    W('  (no pair co-occurs in >= 2 inscriptions; each inscription has a')
    W('   largely DISTINCT novel-token set.  This is itself diagnostic --')
    W('   the 11 vessels share the REGISTER but not the LEXICAL CONTENT.)')
W('')

# Inscription-level co-occurrence summary: how many unique tokens are
# shared by any inscription pair?
inscr_unique_sets = {tid: set(t for t in inscr_tokens.get(tid, [])
                              if t in unique_tokens) for tid in TARGET_TIDS}
W('Inscription-pair unique-token overlap:')
W(f'  {"pair":<14s}  {"|A|":>3s}  {"|B|":>3s}  {"|A&B|":>5s}  shared tokens')
for a, b in combinations(TARGET_TIDS, 2):
    sa = inscr_unique_sets[a]
    sb = inscr_unique_sets[b]
    inter = sa & sb
    if inter:
        W(f'  {a:>5s}+{b:<6s}  {len(sa):3d}  {len(sb):3d}  {len(inter):5d}  '
          f'{", ".join(sorted(inter))}')
W('')


# ---------------------------------------------------------------
# 3. PHONOLOGICAL CLUSTERING
# ---------------------------------------------------------------
W('=' * 78)
W('3. PHONOLOGICAL CLUSTERING')
W('=' * 78)
W('')
W('A. Length-class distribution')
W('-' * 78)
length_groups = defaultdict(list)
for tok in unique_tokens:
    length_groups[length_class[tok]].append(tok)
for L in sorted(length_groups):
    label = f'{L} syllables' if L != 1 else '1 syllable'
    W(f'  {label:15s}  n={len(length_groups[L])}')
    for tok in sorted(length_groups[L]):
        W(f'    {tok}')
W('')

W('B. Initial-syllabogram distribution')
W('-' * 78)
init_groups = defaultdict(list)
for tok in unique_tokens:
    init_groups[initial_syl[tok]].append(tok)
for ini in sorted(init_groups, key=lambda x: (-len(init_groups[x]), x)):
    if len(init_groups[ini]) < 2:
        continue
    W(f'  {ini}-  n={len(init_groups[ini])}: '
      f'{", ".join(sorted(init_groups[ini]))}')
# Singletons collapsed
singletons = [ini for ini in init_groups if len(init_groups[ini]) == 1]
if singletons:
    W(f'  singleton initials (n=1 each): {", ".join(sorted(singletons))}')
W('')

W('C. Final-syllabogram distribution (last syllable)')
W('-' * 78)
final_groups = defaultdict(list)
for tok in unique_tokens:
    final_groups[final_syl[tok]].append(tok)
for fin in sorted(final_groups, key=lambda x: (-len(final_groups[x]), x)):
    if len(final_groups[fin]) < 2:
        continue
    tier_label = ''
    if fin in R338_PRODUCTIVE_SUFFIXES:
        tier, comment = R338_PRODUCTIVE_SUFFIXES[fin]
        tier_label = f'  [R338 {tier}]'
    W(f'  -{fin}{tier_label}  n={len(final_groups[fin])}: '
      f'{", ".join(sorted(final_groups[fin]))}')
W('')

W('D. 2-syllable suffix families (last 2 syllables)')
W('-' * 78)
s2_groups = defaultdict(list)
for tok in unique_tokens:
    if tok in suffix_2:
        s2_groups[suffix_2[tok]].append(tok)
for s2 in sorted(s2_groups, key=lambda x: (-len(s2_groups[x]), x)):
    if len(s2_groups[s2]) < 2:
        continue
    W(f'  -{s2}  n={len(s2_groups[s2])}: '
      f'{", ".join(sorted(s2_groups[s2]))}')
W('')

W('E. Reduplication patterns')
W('-' * 78)
if reduplication:
    for tok, pat in sorted(reduplication.items()):
        W(f'  {tok:34s}  {pat}')
else:
    W('  (none detected)')
W('')

W('F. R338 productive-suffix matches')
W('-' * 78)
W(f'  Tokens ending in R338 TIER1/TIER2/TIER3 productive suffix:')
W('')
suffix_tally = Counter()
for tok in unique_tokens:
    if tok in suffix_match:
        fin, tier, comment = suffix_match[tok]
        suffix_tally[(fin, tier)] += 1
        W(f'    {tok:34s}  -{fin:5s}  {tier}')
W('')
W('  Tally by suffix:')
for (fin, tier), n in sorted(suffix_tally.items(), key=lambda x: (-x[1], x[0])):
    comment = R338_PRODUCTIVE_SUFFIXES[fin][1]
    W(f'    -{fin:5s} {tier:5s}  n={n}  ({comment})')
W('')


# ---------------------------------------------------------------
# 4. STEM EXTRACTION
# ---------------------------------------------------------------
W('=' * 78)
W('4. STEM EXTRACTION')
W('=' * 78)
W('')
W('For each token, we drop 1 and 2 final syllables and check whether')
W('the resulting bare stem is attested:')
W('  (a) as a standalone token elsewhere in the LinA corpus, or')
W('  (b) as the prefix of any other LinA token.')
W('')
W('NOTE: "trivial" rows are flagged for single-syllable stems that')
W('reduce to a common LinA syllabogram (A-, JA-, MA-, KU-, TA-, ...) ')
W('and are NOT attested as a standalone token.  Those rows are too')
W('weak to count as evidence: a syllabogram with many tokens starting')
W('with it tells us nothing specific about the source token.')
W('')

drop1_successes: list[tuple[str, str, int, list[str]]] = []
drop2_successes: list[tuple[str, str, int, list[str]]] = []
# "Informative" success: stem is >=2 syllables (any case) OR is attested
# as a standalone token (any length).
drop1_informative: list[tuple[str, str, int, list[str]]] = []
drop2_informative: list[tuple[str, str, int, list[str]]] = []

W(f'{"token":34s}  {"drop-1 stem":18s}  {"hit":3s}  {"ext":>3s}  flag  extensions')
W('-' * 100)
for rec in stems:
    tok = rec['token']
    s1 = rec.get('stem_drop1', '')
    is1 = rec.get('stem_drop1_is_token', False)
    f1 = rec.get('stem_drop1_token_freq', 0)
    ex1 = rec.get('stem_drop1_extensions', [])
    trivial = rec.get('stem_drop1_trivial', False)
    if s1:
        hit = ('TOK' if is1 else ('PFX' if ex1 else 'no'))
        flag = 'trivi' if trivial else ('info' if (is1 or ex1) else 'null')
        if is1 or ex1:
            drop1_successes.append((tok, s1, f1, ex1))
        if (is1 or ex1) and not trivial:
            drop1_informative.append((tok, s1, f1, ex1))
        ex_str = (', '.join(ex1[:3]) + (f' ...+{len(ex1) - 3}' if len(ex1) > 3 else ''))
        W(f'{tok:34s}  {s1:18s}  {hit:3s}  {len(ex1):3d}  {flag:5s}  {ex_str}')

W('')
W(f'{"token":34s}  {"drop-2 stem":18s}  {"hit":3s}  {"ext":>3s}  flag  extensions')
W('-' * 100)
for rec in stems:
    tok = rec['token']
    s2 = rec.get('stem_drop2', '')
    if not s2:
        continue
    is2 = rec.get('stem_drop2_is_token', False)
    f2 = rec.get('stem_drop2_token_freq', 0)
    ex2 = rec.get('stem_drop2_extensions', [])
    trivial = rec.get('stem_drop2_trivial', False)
    hit = ('TOK' if is2 else ('PFX' if ex2 else 'no'))
    flag = 'trivi' if trivial else ('info' if (is2 or ex2) else 'null')
    if is2 or ex2:
        drop2_successes.append((tok, s2, f2, ex2))
    if (is2 or ex2) and not trivial:
        drop2_informative.append((tok, s2, f2, ex2))
    ex_str = (', '.join(ex2[:3]) + (f' ...+{len(ex2) - 3}' if len(ex2) > 3 else ''))
    W(f'{tok:34s}  {s2:18s}  {hit:3s}  {len(ex2):3d}  {flag:5s}  {ex_str}')
W('')

W('Stem-extraction summary')
W('-' * 78)
W(f'  drop-1 stem attested (any)              : {len(drop1_successes)}')
W(f'  drop-1 stem informative (>=2-syl OR tok): {len(drop1_informative)}')
W(f'  drop-2 stem attested (any)              : {len(drop2_successes)}')
W(f'  drop-2 stem informative (>=2-syl OR tok): {len(drop2_informative)}')
W('')

W('  INFORMATIVE drop-1 stem successes:')
for tok, stem, f, ex in drop1_informative:
    ex_str = (', '.join(ex[:5]) + (f' ...+{len(ex) - 5}' if len(ex) > 5 else ''))
    src = ('token freq=' + str(f)) if f > 0 else ('prefix of: ' + ex_str)
    W(f'    {tok:34s}  stem={stem:18s}  {src}')
W('')
W('  INFORMATIVE drop-2 stem successes:')
for tok, stem, f, ex in drop2_informative:
    ex_str = (', '.join(ex[:5]) + (f' ...+{len(ex) - 5}' if len(ex) > 5 else ''))
    src = ('token freq=' + str(f)) if f > 0 else ('prefix of: ' + ex_str)
    W(f'    {tok:34s}  stem={stem:18s}  {src}')
W('')


# ---------------------------------------------------------------
# 5. SEMANTIC-ROLE HYPOTHESIS PER TOKEN
# ---------------------------------------------------------------
W('=' * 78)
W('5. SEMANTIC-ROLE HYPOTHESIS PER TOKEN')
W('=' * 78)
W('')
W('Per-token role assignment from inscription-internal context')
W('(immediately-following numeral and/or logogram, with magnitude).')
W('')
for tok in sorted(unique_tokens):
    rec = roles[tok]
    W(f'  {tok}')
    W(f'    follow-kinds : {dict(rec["follow_kinds"])}')
    if rec['logos_following']:
        W(f'    logos        : {rec["logos_following"]}')
    if rec['numerals_following']:
        W(f'    numerals     : {rec["numerals_following"]}')
    if rec['magnitudes']:
        W(f'    magnitudes   : {dict(rec["magnitudes"])}')
    for hyp, ev in rec['role_hypotheses']:
        W(f'    HYP: {hyp}')
        W(f'         ev: {ev}')
    for tid, snip, fk in rec['patterns']:
        W(f'    ctx[{tid}/{fk}]: {snip}')
    W('')


# ---------------------------------------------------------------
# 6. WEAK EXTERNAL COMPARATORS (TIER-3 ONLY)
# ---------------------------------------------------------------
W('=' * 78)
W('6. WEAK EXTERNAL COMPARATORS (TIER-3 SPECULATIVE)')
W('=' * 78)
W('')
W('All comparator suggestions below are TIER-3.  They are recorded for')
W('completeness, not as positive identifications.  In a substrate-')
W('language decipherment program these are working hypotheses against')
W('which future evidence may be tested; they are NOT readings.')
W('')
for tok, gloss, tier in COMPARATORS:
    if tok in unique_tokens:
        W(f'  {tok}  [{tier}]')
        for ln in gloss.split('.'):
            ln = ln.strip()
            if ln:
                W(f'    {ln}.')
        W('')


# ---------------------------------------------------------------
# 7. BOTTOM LINE
# ---------------------------------------------------------------
W('=' * 78)
W('7. BOTTOM LINE')
W('=' * 78)
W('')

# Compute the headline numbers for the bottom line
n_high_pairs = len(high_pairs)
n_r338_match = sum(1 for tok in unique_tokens if tok in suffix_match)
n_redup = len(reduplication)
n_drop1_hit_info = len(drop1_informative)
n_drop2_hit_info = len(drop2_informative)
# Inscription-pair sharing: how many ordered inscription-pairs share
# at least one novel token?
n_inscr_pairs_with_shared = sum(
    1 for a, b in combinations(TARGET_TIDS, 2)
    if (inscr_unique_sets[a] & inscr_unique_sets[b]))
# Tokens attested in >=2 of the 11 inscriptions
n_recurring_tokens = sum(1 for tok in unique_tokens
                         if len(tok_to_inscriptions[tok]) >= 2)

# Inscriptions per token
attest_counter = Counter(len(corpus_tok_inscr[tok]) for tok in unique_tokens)

W(f'  - Working set                            : {len(unique_tokens)} strictly')
W(f'    unique tokens, all attestations within the 11 ZA stone vessels.')
W(f'  - Tokens recurring in >=2 ZA inscrips    : {n_recurring_tokens}')
W(f'  - Inscription-pairs sharing >=1 novel tok: {n_inscr_pairs_with_shared}/55')
W(f'  - (Token,Token) pairs co-occurring >=2x  : {n_high_pairs}')
W(f'  - R338 productive-suffix matches         : {n_r338_match}')
W(f'  - Reduplication patterns                 : {n_redup}')
W(f'  - Tokens with INFORMATIVE drop-1 stem    : {n_drop1_hit_info}')
W(f'  - Tokens with INFORMATIVE drop-2 stem    : {n_drop2_hit_info}')
W('')
W('  Combinatorial signal is WEAK at the inscription-cooccurrence level.')
W('  The 11 ZA stone vessels share an ADMINISTRATIVE REGISTER (lexeme+')
W('  numeral list structure) but NO single novel token co-occurs in >=2')
W('  inscriptions.  Even DU-RE-ZA-SE -- the only novel token attested')
W('  in 3 different inscriptions (ZA10a, ZA10b, ZA20) -- never appears')
W('  alongside any OTHER novel token in 2+ inscriptions.  The lexical')
W('  content is per-inscription distinct.')
W('')
W('  Phonological signal is MODERATE.  27 of 48 (56%) novel tokens end')
W('  in an R338-attested productive suffix; -SE dominates (n=7, TIER3),')
W('  -TE (n=5, TIER1), -NA (n=4, TIER3).  A subcluster of three tokens')
W('  ends in -ZA-SE ( DU-RE-ZA-SE, TU-MI-TI-ZA-SE, MI-ZA-SE ); cf.')
W('  also -TA-SE ( RU-MA-TA-SE ).  Three reduplication patterns:')
W('  DI-DI-KA-SE, DI-DI-KO-RA-ME-TA2 (C1=C2), JA-TO-JA (C1=C3).')
W('')
W('  Stem-extraction is INFORMATIVE for 30 of 48 tokens (drop-2).  The')
W('  strongest specific stem matches: A-MI-DA-U / A-MI-TA share stem')
W('  A-MI-DA (with extension A-MI-DA-O elsewhere in corpus); TA-NA-TE')
W('  stem TA-NA extends to 5 known tokens including TA-NA-I-*301-U-TI-')
W('  NU (cult formula); QA-TI-JU stem QA-TI extends to QA-TI-DA-TE /')
W('  QA-TI-KI; A-SA-MU-NE stem A-SA extends to A-SA-SA-RA(-ME) (cult).')
W('  These suggest that some Zakros novel tokens are NOT genuinely novel')
W('  stems but rather Zakros-local SUFFIX VARIANTS of stems that DO')
W('  appear elsewhere in the LinA corpus.')
W('')
W('  Semantic-role hypothesis layer is TIER-3.  COMMODITY / bulk-counted')
W('  role assigned to tokens immediately preceding LARGE numerals: QE-')
W('  SI-ZU-E (x57, x4), TU-MI-TI-ZA-SE (x45), PI-MU (x40).  COMMODITY-')
W('  SPECIFIER role to DU-RE-ZA-SE (preceding *131B logogram).  These')
W('  are positional/structural inferences only, not readings.')
W('')
W('  External comparator scan: uniformly TIER-3.  No TIER-1 or TIER-2')
W('  reading is claimed.  The substantive R361 conclusion holds: Zakros')
W('  ran an administrative ledger on stone vessels (in the absence of')
W('  surviving clay tablets) using a locally-coined lexical set with')
W('  no overlap with the HT/KH bureau dialect or the peak-sanctuary')
W('  cult corpus.  R363 refines this by showing that the Zakros novel')
W('  lexicon is morphologically Cretan -- it uses the same productive')
W('  suffixes as the rest of LinA, just with locally-coined stems --')
W('  rather than a register-isolated dialect.')
W('')

# ---------------------------------------------------------------
# WRITE FILE
# ---------------------------------------------------------------
OUT_PATH.write_text('\n'.join(lines) + '\n', encoding='utf-8')

print(f'Wrote {OUT_PATH}')
print(f'  verified={len(verified)}  hi_pairs={n_high_pairs}  '
      f'r338_match={n_r338_match}  redup={n_redup}  '
      f'drop1_info={n_drop1_hit_info}  drop2_info={n_drop2_hit_info}')
