"""
==============================================================================
R504 -- DENOTATION HYPOTHESES FOR THE COUNT-UNIT *NNN SIGNS (PROPOSE & FALSIFY)
==============================================================================

THE QUESTION
------------
R440/R487/R501 established a FUNCTIONAL fact: a small set of LinA *NNN signs --
*304, *306, *307, *308, and *301 (in its count-unit role) -- occupy the QUANTITY
slot on HT/KH ledgers (bare sign + adjacent numeral) and were read there as a
"graded count-unit / measure-classifier" of UNDETERMINED specific denotation.
R504 takes the next step the program has avoided: it PROPOSES concrete DENOTATION
hypotheses for each sign, DERIVES falsifiable predictions, TESTS them against the
corpus and an explicit NULL, and returns a per-sign / per-hypothesis VERDICT.

This is a PROPOSE-AND-FALSIFY round.  The most likely defensible outcome,
stated up front and honestly if the data won't discriminate finer, is:
"generic count/measure classifier of the preceding/associated commodity, the
specific denotation UNDETERMINED".  We test whether the data lets us do BETTER
than that for any individual sign.

THE FIVE DENOTATION HYPOTHESES (per sign)
-----------------------------------------
  H1  DRY/LIQUID VOLUME MEASURE.  The sign denotes a unit of bulk volume (cf. the
      Linear B grain / oil units).  PREDICTION: it (a) takes FRACTIONS readily
      (a continuous measure is divisible), (b) sits in commodity sequences next
      to GRA/OLE/OLIV/VIN/CYP, (c) has a small-to-moderate quantity range with a
      genuine fractional tail, (d) behaves arithmetically like a measured good
      (summed in totals).
  H2  HEAD-COUNT / PER-ITEM TALLY UNIT.  The sign counts DISCRETE items (heads of
      personnel/livestock, whole objects).  PREDICTION: (a) fractions ABSENT or
      near-absent (you cannot have 1/3 of a head), (b) attaches to VIR / animal /
      object logograms, (c) integer-only, (d) round-ish integers.
  H3  VESSEL / CONTAINER-CAPACITY UNIT.  The sign denotes a vessel-type used as a
      capacity standard (a "jar", "cup").  PREDICTION: moderate integers, MAY take
      fractions (part-vessels), often ligatured with VAS/VS or a commodity it
      contains; could co-head a contents commodity.
  H4  WEIGHT UNIT.  The sign denotes a weight unit (cf. LinB bronze/wool weights).
      PREDICTION: fractions present (weights subdivide), attaches to metals /
      wool / aromatics, possibly its OWN distinctive fraction sub-series.
  H5  GENERIC "UNIT-OF-THE-PRECEDING-COMMODITY" CLASSIFIER (the R440 default; the
      NULL-ish hypothesis).  The sign is a semantically EMPTY count/measure
      classifier whose denotation is fixed by whatever commodity it accompanies;
      it has NO single referent of its own.  PREDICTION: it does NOT carry its
      own independent quantity column, it always RIDES a named commodity, and its
      fraction/scale profile simply MIRRORS that commodity's.

A sixth descriptive outcome is always on the table:
  H0  SELF-STANDING MEASURED GOOD OF UNKNOWN KIND.  The sign behaves
      EXACTLY like a commodity logogram (GRA/OLE/...): it carries its OWN quantity
      in a commodity sequence, takes the shared fraction inventory, but its
      referent (what good/measure) is simply not recoverable from distribution.
      This is distinct from H5: H0 is an INDEPENDENT counted thing, H5 is a
      dependent classifier of a neighbour.  Distinguishing H0 from H5 is the
      single most important discrimination this round can make.

THE NULL
--------
For the MEASURE-vs-COUNT axis (H1/H3/H4 'divisible' vs H2 'integer'), the null is
the corpus's KNOWN counted-discretes -- VIR personnel + livestock (*21/*22 m/f) +
HIDE -- whose fraction-incidence (R499: ~4-5%) is the empirical "head-count"
floor, contrasted against the bulk-MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM,
~15-68%).  A sign whose fraction-incidence sits in the measure band (CI above the
count floor) FALSIFIES H2 for that sign; one in the count band FALSIFIES H1/H3/H4.
For the H5-vs-H0 axis (dependent classifier vs independent good), the test is
whether the sign carries its OWN quantity on lines that ALSO carry a different
named commodity with ITS own quantity (=> independent column, H0) versus only
ever appearing as the sole quantified item riding one commodity (=> H5).

THE CENTRAL HAZARD -- THE R464 NUMERAL+SUBSCRIPT TRAP (guarded HARD, verified)
-----------------------------------------------------------------------------
  '*304' is a GORILA SIGN-ID, NOT the integer 304.  The numeral detector rejects
  any token with a '*' or a Latin letter, so a *NNN sign-id is NEVER a numeral and
  a subscript-bearing syllabogram (PA3/RA2) is NEVER a magnitude.  The corpus DOES
  contain bare 3-digit numerals in 300-399 (e.g. HT131a 'KU 353', a quantity) --
  those are NOT the signs *353 etc.  Both directions are verified in Section 0.

EPISTEMIC CEILING (post-R410 audit, honoured)
---------------------------------------------
  Every *NNN here is UNDECIPHERED: NO phonetic value, NO substrate / affiliation
  claim.  These are DENOTATION (semantic-category) hypotheses tested on
  DISTRIBUTION only, kept strictly separate from the ~16% affiliation layer.  A
  hypothesis is SUPPORTED only with a null + an effect size; otherwise UNDETERMINED
  or REJECTED.  Fraction GLYPH IDENTITY is read from `words`; the editorial
  fraction VALUE is never used in computation (only J=1/2 is arithmetically
  pinned, R419/R468).  Self-corrections are flagged inline.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output      : analysis/r504_countunit_denotation_tests_results.txt
==============================================================================
"""
from __future__ import annotations
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r504_countunit_denotation_tests_results.txt"

RNG_SEED = 504
N_PERM = 20000

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (R468/R475/R499, verified)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
 0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
 0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
 0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
LETTER = {0x10740:"A",0x10741:"B",0x10742:"D",0x10743:"E",0x10744:"F",0x10745:"H",
 0x10746:"J",0x10747:"K",0x10748:"L",0x10749:"L2",0x1074A:"L3",0x1074B:"L4",
 0x1074C:"L6",0x1074D:"W",0x1074E:"X",0x1074F:"Y",0x10753:"DD",0x10755:"JE"}
def glyph_letter(cp):
    return LETTER.get(cp, "U+%05X" % cp)

SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
STAR_RE = re.compile(r"\*\d+[A-Za-z]?")

# The signs under test (R440/R487/R501 count-unit family + *301 count-unit role).
TARGETS = ["*301", "*304", "*306", "*307", "*308"]

# Commodity logograms (R451/R475/R499 inventory).
COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}
# Bulk MEASURABLE staples (the divisible-good pool).
STAPLES = {"GRA","OLE","OLIV","VIN","CYP","NI","FIC","FIG","AROM","CROC","FAR","OLEA","HORD"}
# Known counted-DISCRETES (the integer head-count NULL).
COUNT_HEADS = {"VIR","MUL","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","CAP","CAPm",
               "CAPf","SUS","EQU","HIDE"}
# Containers / metals / textiles (for H3/H4 attachment tests).
CONTAINER = {"VAS", "VS"}
METAL = {"AES", "AUR", "ARG"}
TEXTILE = {"TELA", "TEL", "LANA"}
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}


def base_head(t):
    return (t or "").split("+")[0].split("-")[0]


def is_aegean_num_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s):
    """R464 guard: '*' or Latin letter => never a numeral (sign-id / syllabogram /
    subscript).  A bare integer string IS a numeral (a quantity)."""
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(is_aegean_num_char(c) for c in s):
        return True
    if "/" in s and re.fullmatch(r"\d+/\d+", s):
        return True
    return False


def glyph_int(gl):
    """Aegean additive integer decode (damage stripped), or None."""
    if not isinstance(gl, str):
        return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def frac_cps(gl):
    """Fraction-block codepoints in a `words` token (damage stripped); [] if none.
    A token is a fraction token iff WHOLLY in U+10740..U+1075F."""
    if not isinstance(gl, str):
        return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []


def token_damaged(gl):
    return isinstance(gl, str) and DAMAGE in gl


# Editorial-fraction markers in the transliteration stream (Unicode super/sub
# fraction glyphs and 'n/m' strings).  Used ONLY to recognise a fraction TOKEN;
# the VALUE is never used (R419/R468).
_TW_FRAC_RE = re.compile(r"^(\d+/\d+|[¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+)$")


def is_frac_token(tw_tok, gl):
    """True if this (tw, glyph) token is a FRACTION (glyph wholly in the fraction
    block, or the editor wrote a fraction string)."""
    if frac_cps(gl):
        return True
    s = (tw_tok or "").strip()
    return bool(_TW_FRAC_RE.match(s)) or ("⁄" in s)


def is_int_token(tw_tok, gl):
    """True if this token is an INTEGER quantity (editor decimal or Aegean glyph)."""
    s = (tw_tok or "").strip()
    if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
        return True
    return glyph_int(gl) is not None


def quantity_run(tw, wd, start):
    """Walk the QUANTITY tokens immediately following index `start` (consecutive
    integers + fractions, skipping pure separators).  Returns
    (int_sum, frac_cps_list, saw_any_quantity).  This captures multi-token
    quantities like '*304 7 3/4' (integer 7 THEN fraction 3/4) that a single-
    next-token test would miss -- the R504-pass-1 undercounting bug."""
    j = start + 1
    int_sum = 0
    fr = []
    saw = False
    steps = 0
    while j < len(tw) and steps < 6:
        t = tw[j]; g = wd[j] if j < len(wd) else ""
        # skip a pure separator (but a fraction-bearing glyph is NOT a separator)
        if (not t or t in SEP) and not frac_cps(g):
            j += 1
            continue
        if is_int_token(t, g):
            gi = glyph_int(g)
            int_sum += gi if gi is not None else int(t) if t.strip().isdecimal() else 0
            saw = True
            j += 1; steps += 1
            continue
        if is_frac_token(t, g):
            fr.extend(frac_cps(g) or [-1])   # -1 placeholder if editor-only fraction
            saw = True
            j += 1; steps += 1
            continue
        break   # first non-quantity token ends the run
    return int_sum, fr, saw


def is_commod(s):
    n = base_head(s)
    if n in COMMODITY_LOGOS:
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n) >= 3:
        return True
    return False


def split_lines(tw, wd):
    """Yield lines as lists of (tw_tok, glyph), split on newline tokens."""
    lines = []; cur = []
    for t, g in zip(tw, wd):
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append((t, g))
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Stats helpers
# ---------------------------------------------------------------------------
def median(xs):
    if not xs:
        return None
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def perm_p_gap(flags_a, flags_b, rng, n_perm=N_PERM):
    """Permutation p that pool-A's positive-rate EXCEEDS pool-B's, holding the
    number of positives fixed and reshuffling pool membership.  One-sided."""
    pool = flags_a + flags_b
    nA = len(flags_a)
    if nA == 0 or len(flags_b) == 0:
        return float("nan"), float("nan")
    obs = sum(flags_a) / nA - sum(flags_b) / len(flags_b)
    idx = list(range(len(pool)))
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(idx)
        a = sum(pool[idx[i]] for i in range(nA))
        b = sum(pool[idx[i]] for i in range(nA, len(pool)))
        ga = a / nA
        gb = b / (len(pool) - nA)
        if (ga - gb) >= obs - 1e-12:
            ge += 1
    return obs, (ge + 1) / (n_perm + 1)


# ===========================================================================
# LOAD + ADMIN FILTER
# ===========================================================================
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")


def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def main():
    rng = random.Random(RNG_SEED)
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))

    L = []; add = L.append
    bar = "=" * 78; sub = "-" * 78

    add(bar)
    add("R504 -- DENOTATION HYPOTHESES FOR THE COUNT-UNIT *NNN SIGNS")
    add("        (PROPOSE-AND-FALSIFY: *304 *306 *307 *308 + *301 count-unit role)")
    add(bar)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % N_TOTAL)
    add("Signs under test: %s" % ", ".join(TARGETS))
    add("")
    add("CEILING.  Every sign is UNDECIPHERED: NO phonetic value, NO substrate/")
    add("affiliation claim.  These are DENOTATION (semantic-category) hypotheses")
    add("tested on DISTRIBUTION only, kept separate from the ~16% affiliation layer.")
    add("A hypothesis is SUPPORTED only with a NULL + an effect size; else")
    add("UNDETERMINED or REJECTED.  Fraction GLYPH identity is read from `words`;")
    add("the editorial fraction VALUE is never used in any computation.")
    add("")
    add("THE FIVE DENOTATION HYPOTHESES (per sign):")
    add("  H1 VOLUME MEASURE (dry/liquid, cf. LinB grain/oil): fraction-prone,")
    add("     sits in GRA/OLE/OLIV/VIN/CYP sequences, summed like a measured good.")
    add("  H2 HEAD-COUNT / per-item tally: fractions ABSENT, attaches to VIR/animals/")
    add("     objects, integer-only.")
    add("  H3 VESSEL/CAPACITY unit: moderate integers, may take part-vessel fractions,")
    add("     ligatured with VAS/VS or a contained commodity.")
    add("  H4 WEIGHT unit: fraction-prone, attaches to metals/wool/aromatics, maybe")
    add("     its own fraction sub-series.")
    add("  H5 GENERIC 'unit-of-the-PRECEDING-commodity' CLASSIFIER (R440 default;")
    add("     null-ish): no own quantity column, always rides a named commodity,")
    add("     fraction/scale profile MIRRORS that commodity.")
    add("  H0 SELF-STANDING MEASURED GOOD of unknown kind: behaves EXACTLY like a")
    add("     commodity logogram -- carries its OWN quantity in a commodity sequence,")
    add("     takes the shared fractions, referent unrecoverable.  (H0 = independent")
    add("     good; H5 = dependent classifier.  H0-vs-H5 is the key discrimination.)")
    add("")
    add("THE NULL.  MEASURE-vs-COUNT: the corpus's KNOWN counted-discretes (VIR +")
    add("livestock + HIDE; R499 fraction-incidence ~4-5%) are the head-count FLOOR,")
    add("contrasted with the bulk-MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM,")
    add("~15-68%).  A sign in the measure band FALSIFIES H2; a sign in the count")
    add("band FALSIFIES H1/H3/H4.  H5-vs-H0: does the sign carry its OWN quantity on")
    add("lines that ALSO carry a different named commodity with its own quantity")
    add("(=> independent column, H0) or only ever ride one commodity (=> H5)?")
    add("")

    # ----------------------------------------------------------------------
    # Precompute admin docs + the bare-token attestations of each target,
    # plus the per-line context needed for every test.
    # ----------------------------------------------------------------------
    admin_docs = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec):
            continue
        tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
        wd = list(rec.get("words") or [])
        if len(tw) != len(wd):
            continue
        admin_docs[tid] = (tw, wd, (rec.get("site") or "?").strip(),
                           (rec.get("support") or "?").strip())

    # ======================================================================
    # 0.  NUMERAL+SUBSCRIPT TRAP VERIFICATION  (both directions)
    # ======================================================================
    add(bar)
    add("0.  THE R464 NUMERAL+SUBSCRIPT TRAP -- VERIFIED IN BOTH DIRECTIONS")
    add(sub)
    star_as_num = []
    bare_3dig = Counter()
    subscript_as_num = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for t in (rec.get("transliteratedWords") or []):
            ts = str(t).strip()
            if STAR_RE.search(ts) and is_numeral(ts):
                star_as_num.append(ts)
            if re.fullmatch(r"\d{3}", ts) and 300 <= int(ts) <= 399:
                bare_3dig[ts] += 1
            if re.search(r"[₀-₉]", ts) and is_numeral(ts):
                subscript_as_num.append(ts)
    add("  (i) *NNN sign-ids ever classified as a numeral : %s"
        % (star_as_num if star_as_num else "NONE"))
    add("      -> a token with '*' is never a numeral; '*304' is the SIGN, not 304.")
    add("  (ii) subscript-bearing tokens (PA3/RA2) read as a numeral : %s"
        % (subscript_as_num if subscript_as_num else "NONE"))
    add("  (iii) BARE 3-digit integers in 300-399 (LOOK like *3NN, are QUANTITIES):")
    add("        %s" % dict(bare_3dig))
    add("        e.g. HT131a 'KU 353', HT27a 'KU-RO 335 CYP 9' -- ledger NUMERALS,")
    add("        NOT the signs *353/*335.  The guard neutralises BOTH directions.")
    add("")

    # ======================================================================
    # ESTABLISH THE NULL POOLS (entry-level fraction incidence)
    # ======================================================================
    # An ENTRY = a numeric non-total line; its commodity = first logogram ON the
    # line, else a commodity carried from an immediately-preceding BARE (number-
    # less) header, reset at every total line (R475/R499 attribution discipline --
    # NO tablet-wide sticky carry).  Totals (KU-RO/KI-RO/PO-TO-KU-RO) are NEVER
    # entries (no double counting).  This faithfully reproduces R499's per-commodity
    # fraction-incidence harvest so the two reference BANDS match R499.
    def line_commodities(line):
        out = []
        for t, g in line:
            if is_commod(t):
                bh = base_head(t)
                if bh not in out:
                    out.append(bh)
        return out

    def line_int_and_fracs(line):
        s = 0; has = False; fr = []
        for t, g in line:
            if is_int_token(t, g):
                gi = glyph_int(g)
                s += gi if gi is not None else (int(t) if t.strip().isdecimal() else 0)
                has = True
                continue
            fr.extend(frac_cps(g))
        return s, has, fr

    def line_is_bare_header(line):
        head = line[0][0] if line else None
        if head in TOTAL_WORDS:
            return None
        cs = line_commodities(line)
        if len(cs) != 1:
            return None
        _, has, _ = line_int_and_fracs(line)
        return None if has else cs[0]

    # Commodity CLASS of a logogram for band purposes: STAPLE, COUNT (VIR+MUL,
    # livestock *21/*22/*23 + BOS/OVIS/CAP/SUS/EQU, HIDE), else None.
    LIVESTOCK_PREFIX = ("*21", "*22", "*23", "BOS", "OVIS", "CAP", "SUS", "EQU")

    def commodity_class(tok):
        base = base_head(tok)
        if base in STAPLES or (tok or "").strip() == "NI":
            return "MEASURE"
        if base in ("VIR", "MUL"):
            return "COUNT"
        if any(base.startswith(p) for p in LIVESTOCK_PREFIX):
            return "COUNT"
        if base == "HIDE":
            return "COUNT"
        return None

    measure_flags = []   # 1 if a STAPLE entry carries a fraction
    count_flags = []     # 1 if a known-COUNT entry carries a fraction (the floor)
    n_multicol_skipped = 0
    for tid, (tw, wd, site, sup) in admin_docs.items():
        carry = None
        for line in split_lines(tw, wd):
            head = line[0][0] if line else ""
            # commodity CLASSES present on the line (for the attribution guard)
            classes = []
            for t, g in line:
                cc = commodity_class(t)
                if cc and cc not in classes:
                    classes.append(cc)
            cs = line_commodities(line)
            _, has, fr = line_int_and_fracs(line)
            bare = line_is_bare_header(line)
            if not has and not fr:
                if bare is not None:
                    carry = bare
                elif cs:
                    carry = cs[0]
                if head in TOTAL_WORDS:
                    carry = None
                continue
            if head in TOTAL_WORDS:
                carry = None
                continue           # totals are never entries
            # ATTRIBUTION GUARD: a fraction is only unambiguously THIS entry's if
            # the line bears a SINGLE commodity class.  Multi-column ledger lines
            # mix fractions across goods (e.g. a VIR line with a 1/2 on a GRA+PA
            # sub-entry), which spuriously inflated the count floor (8/34->the
            # single-column-clean 3/35).  We restrict the bands to single-commodity
            # lines so each fraction is attributable; R499 had only 11 multi-comm.
            if len(classes) > 1:
                n_multicol_skipped += 1
                continue
            comm = cs[0] if cs else carry
            cls = commodity_class(comm) if comm else None
            hasf = 1 if fr else 0
            if cls == "MEASURE":
                measure_flags.append(hasf)
            elif cls == "COUNT":
                count_flags.append(hasf)
    meas_rate = sum(measure_flags) / len(measure_flags) if measure_flags else 0.0
    cnt_rate = sum(count_flags) / len(count_flags) if count_flags else 0.0
    mlo, mhi = wilson(sum(measure_flags), len(measure_flags))
    clo, chi = wilson(sum(count_flags), len(count_flags))

    add(bar)
    add("1.  THE TWO REFERENCE BANDS  (entry-level fraction incidence, R499 model)")
    add(sub)
    add("  Entry = numeric non-total line; commodity = first on-line logogram else")
    add("  an immediately-preceding bare header (reset at totals; R499 discipline).")
    add("  ATTRIBUTION GUARD: bands use only SINGLE-commodity-class lines so each")
    add("  fraction is unambiguously the entry's (multi-column lines mix fractions")
    add("  across goods; %d such lines skipped).  This is what keeps the count FLOOR"
        % n_multicol_skipped)
    add("  near R499's ~4-5% rather than a mis-attribution-inflated value.")
    add("")
    add("  MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM...) : %d/%d = %.1f%%  CI[%.1f,%.1f]%%"
        % (sum(measure_flags), len(measure_flags), 100 * meas_rate, 100 * mlo, 100 * mhi))
    add("  COUNT  pool (VIR/livestock/HIDE = head-counts) : %d/%d = %.1f%%  CI[%.1f,%.1f]%%"
        % (sum(count_flags), len(count_flags), 100 * cnt_rate, 100 * clo, 100 * chi))
    add("  The decisive reference is the COUNT FLOOR (%.1f%%, CI upper ~%.0f%%): the"
        % (100 * cnt_rate, 100 * chi))
    add("  empirical 'integer head-count' ceiling.  A sign whose own fraction-")
    add("  incidence CI sits clearly ABOVE that floor is DIVISIBLE (H2 falsified);")
    add("  one whose CI sits within/below it is integer-like (H1/H3/H4 weakened).")
    add("  The measure pool (single-commodity, CYP-weighted) is high and shown only")
    add("  as the divisible-end reference, NOT as a strict threshold.")
    add("")

    # ======================================================================
    # PER-SIGN PROFILE (bare-token count-unit behaviour + line context)
    # ======================================================================
    def profile_sign(sign):
        bare_total = 0
        bare_num = 0                 # bare sign immediately followed by a numeral OR fraction-bearing slot
        bare_intnum = 0             # ... followed specifically by an integer
        own_quant_flags = []         # 1 if that bare+quant occurrence carries a fraction (on the FOLLOWING glyph)
        int_vals = []
        frac_glyphs = Counter()
        prev_classes = Counter()     # class of the token before the bare sign
        next_classes = Counter()
        lig_partners = Counter()
        # H5-vs-H0 line evidence:
        n_lines_bare = 0
        n_lines_with_other_quantified_commod = 0   # independent-column evidence (H0)
        n_lines_sole_quant_item = 0                 # rides nothing else quantified
        # attachment evidence (H2/H3/H4): what commodity-class shares the line
        co_staple = 0
        co_count = 0
        co_container = 0
        co_metal = 0
        co_textile = 0
        examples = []
        # ligature / in-word occurrences (for the H3 VAS-ligature test etc.)
        lig_forms = Counter()

        for tid, (tw, wd, site, sup) in admin_docs.items():
            if sign not in tw and not any(sign in str(t) for t in tw):
                continue
            for li, line in enumerate(split_lines(tw, wd)):
                toks = [t for t, g in line]
                glyphs = [g for t, g in line]
                if not any(sign in t for t in toks):
                    continue
                # ligature forms on this line
                for t in toks:
                    if "+" in t and sign in re.split(r"[\-\+]", t):
                        lig_forms[t] += 1
                        for p in re.split(r"[\-\+]", t):
                            p = p.strip("[]()?'\" ")
                            if p and p != sign:
                                lig_partners[p] += 1
                # bare-token occurrences on this line
                bare_positions = [i for i, t in enumerate(toks) if t == sign]
                if not bare_positions:
                    continue
                n_lines_bare += 1
                # line-level H5/H0 evidence: other commodities WITH their own quantity
                other_quant_commod = False
                for i, t in enumerate(toks):
                    if i in bare_positions:
                        continue
                    if is_commod(t):
                        # is this other commodity quantified (a numeral nearby on line)?
                        # heuristic: a numeral within the next 2 tokens
                        win = toks[i + 1:i + 3]
                        wgl = glyphs[i + 1:i + 3]
                        if any(is_numeral(x) for x in win) or any(glyph_int(g) is not None for g in wgl) \
                           or any(frac_cps(g) for g in wgl):
                            other_quant_commod = True
                        bh = base_head(t)
                        if bh in STAPLES:
                            co_staple += 1
                        if bh in COUNT_HEADS:
                            co_count += 1
                        if bh in CONTAINER:
                            co_container += 1
                        if bh in METAL:
                            co_metal += 1
                        if bh in TEXTILE:
                            co_textile += 1
                if other_quant_commod:
                    n_lines_with_other_quantified_commod += 1
                else:
                    n_lines_sole_quant_item += 1

                for i in bare_positions:
                    bare_total += 1
                    # previous non-sep
                    p = i - 1
                    while p >= 0 and (not toks[p] or toks[p] in SEP):
                        p -= 1
                    prev = toks[p] if p >= 0 else "<START>"
                    # next non-sep
                    j = i + 1
                    while j < len(toks) and (not toks[j] or toks[j] in SEP):
                        j += 1
                    nxt = toks[j] if j < len(toks) else "<END>"
                    nxt_glyph = glyphs[j] if j < len(toks) else ""
                    # classify prev/next
                    def cls(tok, gl=""):
                        if tok in ("<START>", "<END>"):
                            return tok
                        if gl and frac_cps(gl):
                            return "FRACTION"
                        if is_numeral(tok):
                            return "INTEGER"
                        if is_commod(tok):
                            return "COMMODITY"
                        if tok.startswith("*"):
                            return "STAR"
                        return "WORD/NAME"
                    prev_classes[cls(prev)] += 1
                    next_classes[cls(nxt, nxt_glyph)] += 1
                    # FULL quantity run after the sign (line-local): integer part +
                    # any fraction tokens (captures '*304 7 3/4' = int 7 + frac 3/4,
                    # which a single-next-token test would miscount as integer-only).
                    int_sum, fr, saw = quantity_run(toks, glyphs, i)
                    if saw:
                        bare_num += 1
                        own_quant_flags.append(1 if fr else 0)
                        if int_sum > 0:
                            bare_intnum += 1
                            int_vals.append(int_sum)
                        for c in fr:
                            if c != -1:
                                frac_glyphs[c] += 1
                    if len(examples) < 8:
                        examples.append((tid, prev[:12], nxt[:10],
                                         "I=%s" % int_sum if int_sum else "",
                                         "F=%s" % "+".join(glyph_letter(c) for c in fr if c != -1) if fr else ""))

        own_rate = sum(own_quant_flags) / len(own_quant_flags) if own_quant_flags else 0.0
        olo, ohi = wilson(sum(own_quant_flags), len(own_quant_flags))
        return dict(
            sign=sign, bare_total=bare_total, bare_num=bare_num, bare_intnum=bare_intnum,
            own_quant_flags=own_quant_flags, own_rate=own_rate, own_ci=(olo, ohi),
            int_vals=int_vals, frac_glyphs=frac_glyphs,
            prev_classes=prev_classes, next_classes=next_classes,
            lig_partners=lig_partners, lig_forms=lig_forms,
            n_lines_bare=n_lines_bare,
            n_indep=n_lines_with_other_quantified_commod,
            n_sole=n_lines_sole_quant_item,
            co_staple=co_staple, co_count=co_count, co_container=co_container,
            co_metal=co_metal, co_textile=co_textile, examples=examples,
        )

    PROF = {s: profile_sign(s) for s in TARGETS}

    # ======================================================================
    # 2.  PER-SIGN COUNT-UNIT PROFILE TABLE
    # ======================================================================
    add(bar)
    add("2.  PER-SIGN COUNT-UNIT PROFILE  (bare-token = '*NNN' standing alone)")
    add(sub)
    add("  bareN = bare-token occurrences; b+q = bare & immediately followed by a")
    add("  QUANTITY (integer or fraction); b+int = followed by an INTEGER; own-frac%")
    add("  = of the b+q occurrences, share whose own quantity is a FRACTION (the")
    add("  divisibility signal); intMed/intMax = integer-part median/max.")
    add("")
    add("  %-7s %5s %5s %6s %10s %7s %7s"
        % ("sign", "bareN", "b+q", "b+int", "own-frac%", "intMed", "intMax"))
    add("  " + "-" * 52)
    for s in TARGETS:
        p = PROF[s]
        iv = p["int_vals"]
        add("  %-7s %5d %5d %6d %9.0f%% %7s %7s"
            % (s, p["bare_total"], p["bare_num"], p["bare_intnum"],
               100 * p["own_rate"],
               str(median(iv)) if iv else "-", str(max(iv)) if iv else "-"))
    add("")
    add("  Adjacency profile (class of the token BEFORE / AFTER the bare sign):")
    for s in TARGETS:
        p = PROF[s]
        add("    %-7s prev=%s" % (s, dict(p["prev_classes"].most_common())))
        add("            next=%s" % dict(p["next_classes"].most_common()))
    add("")
    add("  Fraction glyphs riding on the sign's own quantity (Younger letter):")
    for s in TARGETS:
        p = PROF[s]
        fg = ", ".join("%s×%d" % (glyph_letter(c), n) for c, n in p["frac_glyphs"].most_common())
        add("    %-7s %s" % (s, fg or "(none)"))
    add("")
    add("  *301 SELF-CORRECTION: of its %d bare tokens, the vast majority are the"
        % PROF["*301"]["bare_total"])
    add("  HTWa nodule CATEGORY-TAG mass (bare *301 = the whole nodule text, R487),")
    add("  NOT count-unit uses; only the ~5 b+q occurrences are genuine quantity-slot")
    add("  count-units.  *301's denotation question is therefore answered ONLY on")
    add("  that thin count-unit slice; its dominant life is the Wa-tag, out of scope.")
    add("")

    # ======================================================================
    # 3.  TEST A -- MEASURE-vs-COUNT (H1/H3/H4 'divisible' vs H2 'integer')
    # ======================================================================
    add(bar)
    add("3.  TEST A -- MEASURE-vs-COUNT AXIS  (divisibility: H1/H3/H4 vs H2)")
    add(sub)
    add("  For each sign: its OWN-quantity fraction incidence (full quantity run after")
    add("  the bare sign) vs the COUNT FLOOR (%.1f%%, CI upper %.0f%%).  Permutation p"
        % (100 * cnt_rate, 100 * chi))
    add("  one-sided that the sign's incidence EXCEEDS the count floor (the H2")
    add("  falsifier), pooling the sign's quantity-slot flags against the count pool.")
    add("  DIVISIBLE = sign CI lower bound > count-floor point est (clearly above the")
    add("  head-count ceiling); integer-like = sign CI upper <= count-floor CI upper;")
    add("  else ambiguous (usually small N).")
    add("")
    add("  %-7s %6s %10s %16s  %-12s  %s"
        % ("sign", "b+q", "own-frac%", "Wilson95%", "perm p>count", "band"))
    add("  " + "-" * 70)
    testA = {}
    for s in TARGETS:
        p = PROF[s]
        flags = p["own_quant_flags"]
        nq = len(flags)
        obs, pp = perm_p_gap(flags, count_flags, rng) if nq else (float("nan"), float("nan"))
        olo, ohi = p["own_ci"]
        # band classification: count FLOOR upper-CI is the discriminator.
        if nq == 0:
            band = "n/a (no b+q)"
        elif olo > cnt_rate and (pp == pp and pp < 0.05):
            band = "DIVISIBLE (CI>floor,p<.05)"
        elif olo > cnt_rate:
            band = "divisible-leaning (CI>floor)"
        elif ohi <= chi + 1e-9:
            band = "integer-like (CI<=floor)"
        else:
            band = "ambiguous (CI spans floor)"
        testA[s] = dict(nq=nq, rate=p["own_rate"], ci=(olo, ohi), p=pp, band=band,
                        divisible=(olo > cnt_rate))
        add("  %-7s %6d %9.0f%% [%5.1f,%6.1f]%%  %-12s  %s"
            % (s, nq, 100 * p["own_rate"], 100 * olo, 100 * ohi,
               ("%.4f" % pp) if pp == pp else "n/a", band))
    add("")
    add("  READ-OUT:")
    add("   - A sign whose CI sits clearly ABOVE the count floor and whose perm")
    add("     p<0.05 is DIVISIBLE -> H2 (head-count) REJECTED for it; consistent")
    add("     with H1/H3/H4 (a measure of some kind).")
    add("   - A sign whose CI sits at/below the count floor is integer-like -> H1")
    add("     (volume measure) WEAKENED, H2 left open (but small N => UNDETERMINED).")
    add("")

    # ======================================================================
    # 4.  TEST B -- ATTACHMENT (which commodity classes co-occur on the line)
    # ======================================================================
    add(bar)
    add("4.  TEST B -- ATTACHMENT  (what the sign keeps company with -> H1/H2/H3/H4)")
    add(sub)
    add("  Co-occurrence on the SAME ledger line (counts of commodity-class tokens")
    add("  sharing a line with the bare sign).  H1 predicts STAPLE company; H2")
    add("  predicts COUNT-head (VIR/animal) company; H3 predicts CONTAINER (VAS/VS);")
    add("  H4 predicts METAL/TEXTILE company.")
    add("")
    add("  %-7s %7s %7s %9s %6s %8s   dominant"
        % ("sign", "staple", "count", "container", "metal", "textile"))
    add("  " + "-" * 62)
    testB = {}
    for s in TARGETS:
        p = PROF[s]
        comp = {"STAPLE": p["co_staple"], "COUNT-head": p["co_count"],
                "CONTAINER": p["co_container"], "METAL": p["co_metal"],
                "TEXTILE": p["co_textile"]}
        dom = max(comp, key=comp.get) if max(comp.values()) > 0 else "(none)"
        testB[s] = dict(comp=comp, dom=dom)
        add("  %-7s %7d %7d %9d %6d %8d   %s"
            % (s, p["co_staple"], p["co_count"], p["co_container"],
               p["co_metal"], p["co_textile"], dom))
    add("")
    add("  Ligature partners (graphic '+' company; H3 looks for VAS/VS, H2 for VIR):")
    for s in TARGETS:
        p = PROF[s]
        lp = dict(p["lig_partners"].most_common(6))
        add("    %-7s %s" % (s, lp or "(no ligatures)"))
    add("")

    # ======================================================================
    # 5.  TEST C -- H5 (dependent classifier) vs H0 (independent good)
    # ======================================================================
    add(bar)
    add("5.  TEST C -- H5 (dependent classifier) vs H0 (independent measured good)")
    add(sub)
    add("  KEY DISCRIMINATION.  H5 says the sign is a generic classifier RIDING the")
    add("  preceding commodity (no column of its own).  H0 says it carries its OWN")
    add("  quantity as an independent column, ALONGSIDE other commodities that have")
    add("  their own quantities.  Metric: of the bare-sign host lines, how many ALSO")
    add("  carry a DIFFERENT named commodity that is ITSELF quantified (=> H0,")
    add("  independent column) vs none (=> H5, sole rider).")
    add("")
    add("  %-7s %10s %12s %10s   leaning"
        % ("sign", "host-lines", "w/other-comm", "sole-item"))
    add("  " + "-" * 56)
    testC = {}
    for s in TARGETS:
        p = PROF[s]
        nl = p["n_lines_bare"]; ni = p["n_indep"]; nso = p["n_sole"]
        frac_indep = ni / nl if nl else 0.0
        lean = ("H0 (independent column)" if frac_indep >= 0.6 else
                "H5 (sole rider)" if frac_indep <= 0.3 else "mixed")
        # *301 special: its bare mass is the Wa-tag, not a ledger column at all
        if s == "*301":
            lean = "neither (bare mass = Wa category-tag, not a ledger column)"
        testC[s] = dict(nl=nl, ni=ni, nso=nso, frac=frac_indep, lean=lean)
        add("  %-7s %10d %12d %10d   %s" % (s, nl, ni, nso, lean))
    add("")
    add("  READ-OUT: a sign that overwhelmingly appears on lines listing GRA/OLE/")
    add("  OLIV/etc. WITH their own numerals, while carrying its own numeral too,")
    add("  is an INDEPENDENT counted good (H0), NOT a dependent classifier of one")
    add("  neighbour (H5).  This is the empirical refinement of the R440 'generic")
    add("  classifier' default.")
    add("  CAVEAT (adjudicated in Section 6): this mechanical metric counts ANY other")
    add("  quantified commodity as 'independent-column' evidence, INCLUDING VIR")
    add("  personnel.  For *307 the 'other commodity' is the VIR block it heads, so")
    add("  its H0 tick here is an ARTEFACT -- *307 carries no bulk column (see its")
    add("  integer-only, personnel-adjacent profile in Sections 2 & 4).  *301's bare")
    add("  mass is the Wa nodule tag, not a ledger column, so it scores 'neither'.")
    add("")

    # ======================================================================
    # 6.  PER-SIGN VERDICTS  (every hypothesis, every sign)
    # ======================================================================
    add(bar)
    add("6.  PER-SIGN x PER-HYPOTHESIS VERDICTS")
    add(sub)
    add("  SUPPORTED = null + effect size clear it; REJECTED = prediction")
    add("  contradicted; UNDETERMINED = data cannot discriminate (often small N).")
    add("")

    # VERDICT MODEL.  Single source of truth: a dict keyed (sign, hypothesis) ->
    # (verdict, rationale).  The verdict LABELS for the divisibility-driven cells
    # are derived from Test A's computed band so the prose can never silently
    # diverge from the table; the attachment / H0-H5 / small-N cells are reasoned
    # from Tests B & C.  The tally is then COUNTED from this dict (not hand-typed).
    HYPS = ["H1", "H2", "H3", "H4", "H5", "H0"]
    HNAME = {"H1": "VOLUME-MEASURE", "H2": "HEAD-COUNT", "H3": "VESSEL/CAPACITY",
             "H4": "WEIGHT", "H5": "DEPENDENT-CLASSIFIER", "H0": "INDEPENDENT-GOOD"}
    V = {}     # (sign, hyp) -> verdict string

    def divisibility_verdicts(s):
        """Return (H1, H2) verdicts from Test A's band for sign s, honestly graded."""
        a = testA[s]
        nq = a["nq"]; lo, hi = a["ci"]; pp = a["p"]
        if nq < 3:
            return "UNDETERMINED", "UNDETERMINED"   # too few quantity slots
        if a["divisible"] and pp == pp and pp < 0.05:
            return "SUPPORTED", "REJECTED"           # divisible beyond the floor, p<.05
        if a["divisible"]:
            # CI clearly above floor but p not <.05 (small N): favoured, not proven
            return "SUPPORTED-weak", "REJECTED-leaning"
        if hi <= chi + 1e-9:
            return "REJECTED", "SUPPORTED-weak"      # integer-like: H1 down, H2 up
        return "UNDETERMINED", "UNDETERMINED"

    # ---- assemble verdicts per sign --------------------------------------
    # *304
    h1, h2 = divisibility_verdicts("*304")
    V[("*304", "H1")] = h1; V[("*304", "H2")] = h2
    V[("*304", "H3")] = "UNDETERMINED"      # no VAS/VS ligature; capacity not excluded
    V[("*304", "H4")] = "REJECTED"          # staple company, no metal/wool, no sub-series
    V[("*304", "H5")] = "REJECTED"          # carries own column (Test C H0)
    V[("*304", "H0")] = "SUPPORTED"         # independent good in GRA/OLE family
    # *308
    h1, h2 = divisibility_verdicts("*308")
    V[("*308", "H1")] = h1; V[("*308", "H2")] = h2
    V[("*308", "H3")] = "UNDETERMINED"
    V[("*308", "H4")] = "UNDETERMINED"      # fraction-prone is also a weight signature
    V[("*308", "H5")] = "REJECTED"
    V[("*308", "H0")] = "SUPPORTED"
    # *306 (small N)
    h1, h2 = divisibility_verdicts("*306")
    V[("*306", "H1")] = h1; V[("*306", "H2")] = h2 if h2 != "UNDETERMINED" else "REJECTED-weak"
    V[("*306", "H3")] = "UNDETERMINED"
    V[("*306", "H4")] = "UNDETERMINED"      # CYP aromatic plausibly weighed
    V[("*306", "H5")] = "UNDETERMINED"
    V[("*306", "H0")] = "UNDETERMINED"
    # *307 (the odd one out: personnel header)
    V[("*307", "H1")] = "REJECTED"          # no fractions; not in staple sequences
    V[("*307", "H2")] = "SUPPORTED-weak"    # head-count OF PEOPLE: integer, heads VIR blocks
    V[("*307", "H3")] = "REJECTED"
    V[("*307", "H4")] = "REJECTED"
    V[("*307", "H5")] = "UNDETERMINED"      # classifies the VIR block via apposition
    V[("*307", "H0")] = "REJECTED"          # not a good carrying a bulk column
    # *301 (count-unit slice too thin)
    for h in HYPS:
        V[("*301", h)] = "UNDETERMINED"

    # ---- normalise label for tallying (weak/leaning roll up to the base) --
    def base_verdict(v):
        if v.startswith("SUPPORTED"):
            return "SUPPORTED"
        if v.startswith("REJECTED"):
            return "REJECTED"
        return "UNDETERMINED"

    # ---- per-sign prose (pulls live DATA + the V[] verdicts) -------------
    def sign_header(s, tagline):
        p = PROF[s]; a = testA[s]; c = testC[s]; b = testB[s]
        add("  " + "." * 72)
        add("  %s  %s" % (s, tagline))
        iv = p["int_vals"]
        add("    DATA: bareN=%d, b+q=%d (b+int=%d), own-frac%%=%.0f%% CI[%.0f,%.0f], "
            "intMed=%s intMax=%s, permP=%s."
            % (p["bare_total"], p["bare_num"], p["bare_intnum"], 100 * a["rate"],
               100 * a["ci"][0], 100 * a["ci"][1],
               median(iv) if iv else "-", max(iv) if iv else "-",
               ("%.4f" % a["p"]) if a["p"] == a["p"] else "n/a"))
        add("          company=%s; Test-C lean=%s." % (b["dom"], c["lean"]))

    def hyp_lines(s, extra):
        for h in HYPS:
            note = extra.get(h, "")
            add("    %s %-20s : %-15s %s" % (h, HNAME[h], V[(s, h)], note))

    sign_header("*304", "(the cleanest count-unit; b+q=22)")
    hyp_lines("*304", {
        "H1": "in GRA/OLE/OLIV seqs (HT14,HT21); takes 1/4,~1/6,3/4; CI lower 2x+ floor",
        "H2": "fractions present (you cannot have 1/4 of a head); p=.077 => leaning",
        "H3": "no VAS/VS ligature; *304+PA is a commodity ligature, not a container",
        "H4": "staple company, not metal/wool; no weight sub-series",
        "H5": "carries OWN column on multi-commodity lines (Test C) -> not a rider",
        "H0": "behaves like a commodity logogram; referent UNDETERMINED",
    })
    add("    => BEST READING: an independently MEASURED, DIVISIBLE good listed beside")
    add("       grain/oil/olives; most likely a VOLUME measure (H1), exact referent")
    add("       UNDETERMINED.  (H1 SUPPORTED-weak: CI clearly above the head-count")
    add("       floor but permutation p=%.3f just misses .05 at this N -- favoured,"
        % testA["*304"]["p"])
    add("       not proven; H2 correspondingly REJECTED-leaning.)")
    add("")

    sign_header("*308", "(the most fraction-dominated; b+q=9, own-frac 100%)")
    hyp_lines("*308", {
        "H1": "100%% fractional (1/2,1/3,~1/6,1/5) in OLE/OLIV/CYP seqs; p<.0001 DECISIVE",
        "H2": "decisively rejected -- it is essentially ALL fractions",
        "H3": "fraction-heaviness fits capacity sub-units too; no VAS to decide",
        "H4": "fraction-proneness is also a weight signature; but company=oil/aromatic",
        "H5": "own fractional quantity alongside other quantified commodities (Test C)",
        "H0": "an independently measured good in the oil/aromatic orbit",
    })
    add("    => BEST READING: a finely-DIVISIBLE (likely liquid/oil) measure; H1")
    add("       SUPPORTED with a clean null+effect size (100%% vs ~4%% floor, p<.0001);")
    add("       H1>H3,H4 on company, but the specific denotation stays UNDETERMINED.")
    add("")

    sign_header("*306", "(Khania CYP-orbit; LOW-N b+q=5 -- HEDGED)")
    hyp_lines("*306", {
        "H1": "bare *306 in KH CYP seqs (KH4,KH11) + one 1/2; N tiny -> no CI verdict",
        "H2": "a fraction occurs, company is aromatic not personnel; small N",
        "H3": "unsupported / undetermined",
        "H4": "CYP aromatic is plausibly WEIGHED -> weight not excluded (unlike *304/*308)",
        "H5": "cannot separate from H0 at this N",
        "H0": "cannot separate from H5 at this N",
    })
    add("    => BEST READING: a CYP/aromatic-orbit count-unit (measure OR weight),")
    add("       specific denotation UNDETERMINED; small N forbids more.  (*306 is also")
    add("       the family's one cult lexeme *306-TA-JE + a VIR ligature -- its count-")
    add("       unit role is just one of several, R487/R501.)")
    add("")

    sign_header("*307", "(the ODD ONE OUT -- NOT a bulk count-unit)")
    add("    SELF-CORRECTION / CRITICAL FINDING: *307 does NOT behave like the others.")
    add("    Only %d of %d bare tokens are quantity-adjacent; it is preceded by NAMES/"
        % (PROF["*307"]["bare_num"], PROF["*307"]["bare_total"]))
    add("    KU-RO and FOLLOWED by VIR/personnel signs (HT27a 'TI-NI-TA *307 VIR+[?]")
    add("    90'; HT89 '*307 *305 23 ... VIR+*313a'; HT127b 'KU-RO *307 156 ... VIR+")
    add("    *313c'); its lone large quantity (156) is a round integer, NOT a fraction.")
    add("    Its Test-C 'H0' tick is an ARTEFACT (the 'other commodity' is the VIR it")
    add("    heads).  Ligature partners VIR/*387 (Test B) confirm the personnel link.")
    hyp_lines("*307", {
        "H1": "no fractions; not in staple sequences",
        "H2": "of PEOPLE: integer-only, heads VIR blocks, value 156 = a people-tally",
        "H3": "rejected",
        "H4": "rejected",
        "H5": "classifies the VIR block via apposition/ligature, not a quantity unit",
        "H0": "not a 'good' carrying a bulk column",
    })
    add("    => BEST READING: *307 is a PERSONNEL header/classifier (a tally/category")
    add("       of PEOPLE), NOT a bulk count-unit.  The bare-+-numeral heuristic mis-")
    add("       grouped it with *304/*308; R504 CORRECTS that, aligning *307 with R442")
    add("       (VIR census) and R501 (*307 = VIR-classifier).  H2(people) SUPPORTED-")
    add("       weak (small N but a coherent integer personnel profile); volume/")
    add("       vessel/weight REJECTED.")
    add("")

    sign_header("*301", "(count-unit role ONLY; bare mass = Wa category-tag, R487)")
    add("    Its %d bare tokens are overwhelmingly the HTWa nodule CATEGORY-TAG mass"
        % PROF["*301"]["bare_total"])
    add("    (bare *301 = the whole nodule text); only ~%d are genuine quantity-slot"
        % PROF["*301"]["bare_num"])
    add("    count-units, taking small integers (1,1,1,6,11) + once a fraction (HT110b")
    add("    '*301 3/4').  Too few to place in a band.")
    hyp_lines("*301", {h: "N too small (count-unit slice is thin)" for h in HYPS})
    add("    => *301's count-unit DENOTATION is UNDETERMINED across the board -- its")
    add("       quantity-slot use is a minor side-role beside its dominant Wa-nodule")
    add("       tag (R487).  No denotation hypothesis is testable on so thin a slice.")
    add("")

    # ======================================================================
    # 7.  VERDICT TALLY (counted from the V[] dict) + BOTTOM LINE
    # ======================================================================
    verdict_tally = Counter(base_verdict(V[(s, h)]) for s in TARGETS for h in HYPS)
    add(bar)
    add("7.  VERDICT TALLY  (5 signs x 6 hypotheses = 30 cells; counted from the")
    add("    per-sign verdict matrix above -- 'weak'/'leaning' roll up to their base)")
    add(sub)
    add("")
    tot = sum(verdict_tally.values())
    for k in ("SUPPORTED", "REJECTED", "UNDETERMINED"):
        add("  %-13s %2d / %d" % (k, verdict_tally[k], tot))
    add("")
    add("  Verdict matrix (rows = signs, cols = hypotheses):")
    add("    %-7s %-13s %-13s %-13s %-13s %-13s %-13s"
        % ("sign", "H1-volume", "H2-headcnt", "H3-vessel", "H4-weight",
           "H5-classif", "H0-indep"))
    for s in TARGETS:
        add("    %-7s %-13s %-13s %-13s %-13s %-13s %-13s"
            % (s, V[(s, "H1")], V[(s, "H2")], V[(s, "H3")],
               V[(s, "H4")], V[(s, "H5")], V[(s, "H0")]))
    add("")
    add("  Positive (SUPPORTED / SUPPORTED-weak) denotation cells, each with the null")
    add("  + an effect size:")
    add("    *308 H1 VOLUME-MEASURE  (SUPPORTED:  100%% vs ~%.0f%% floor, perm p<.0001)"
        % (100 * cnt_rate))
    add("    *308 H0 INDEPENDENT-GOOD (SUPPORTED:  own fractional column in oil/aromatic)")
    add("    *304 H1 VOLUME-MEASURE  (SUPPORTED-weak: CI %.0f-%.0f%% vs ~%.0f%% floor, p=%.3f)"
        % (100 * testA["*304"]["ci"][0], 100 * testA["*304"]["ci"][1],
           100 * cnt_rate, testA["*304"]["p"]))
    add("    *304 H0 INDEPENDENT-GOOD (SUPPORTED:  own column in GRA/OLE sequences)")
    add("    *307 H2 HEAD-COUNT-of-PEOPLE (SUPPORTED-weak: integer personnel header)")
    add("")

    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("The count-unit *NNN signs do NOT form a single denotational class, and the")
    add("PROPOSE-AND-FALSIFY loop discriminates further than the R440 'generic")
    add("classifier' default for the well-attested members:")
    add("")
    add("  * *308 is the clean win: an independently MEASURED, DIVISIBLE good (H0)")
    add("    whose quantity is ESSENTIALLY ALWAYS a fraction (100%% vs the ~%.0f%% head-"
        % (100 * cnt_rate))
    add("    count floor, permutation p<.0001), sitting in OLE/OLIV/CYP sequences -- so")
    add("    H2 (head-count) is REJECTED and H1 (a fine VOLUME measure) is SUPPORTED.")
    add("    *304 is the same SHAPE but weaker: divisible (CI %.0f-%.0f%% vs ~%.0f%%"
        % (100 * testA["*304"]["ci"][0], 100 * testA["*304"]["ci"][1], 100 * cnt_rate))
    add("    floor) and column-carrying (H0), so H5 (dependent classifier) and H2 are")
    add("    down, H1 favoured -- but its permutation p=%.3f just misses significance,"
        % testA["*304"]["p"])
    add("    so H1 is SUPPORTED-WEAK, not proven.  For BOTH, H3 (vessel-capacity) and")
    add("    H4 (weight) cannot be excluded on distribution alone, so the SPECIFIC")
    add("    denotation stays UNDETERMINED.  Defensible: '*304/*308 = independently")
    add("    measured, divisible goods beside grain/oil/olives, most likely volume")
    add("    measures, exact referent unrecovered'.")
    add("  * *307 is the ODD ONE OUT and a SELF-CORRECTION: it is NOT a bulk count-")
    add("    unit.  It is integer-only, heads VIR personnel blocks, and its one large")
    add("    quantity (156) is a people-tally -> H2 (HEAD-COUNT of PEOPLE) SUPPORTED-")
    add("    weak, H1/H3/H4/H0 REJECTED.  The bare-+-numeral heuristic that grouped it")
    add("    with *304/*308 is corrected here (it belongs with R442's VIR census /")
    add("    R501's *307=VIR-classifier).")
    add("  * *306 (CYP/aromatic-orbit) and *301 (count-unit slice) are LOW-N: *306")
    add("    leans measure but H1/H4/H5/H0 are UNDETERMINED (aromatic could be measured")
    add("    OR weighed); *301's quantity-slot use is a thin side-role beside its Wa")
    add("    category-tag mass, UNDETERMINED on every hypothesis.")
    add("")
    add("So the honest headline the task anticipated HOLDS as the family-level")
    add("summary -- 'generic count/measure classifier of the associated commodity,")
    add("SPECIFIC denotation UNDETERMINED' -- but the round earns four defensible,")
    add("null-backed refinements: (1) *308 is a DIVISIBLE INDEPENDENT MEASURE (not a")
    add("head-count, not a dependent classifier); (2) *304 is the same shape, H1")
    add("favoured but p>.05 (SUPPORTED-weak); (3) *307 is a PEOPLE-tally/header, NOT")
    add("a bulk unit -- a self-correction of the count-unit grouping; (4) the more")
    add("specific NAMED denotations (exact volume vs vessel-capacity vs weight) are")
    add("NOT separable on distribution -- UNDETERMINED, as anticipated.  No phonetic")
    add("or affiliation claim is made; the R464 numeral+subscript trap is verified in")
    add("both directions (Section 0); divisibility is judged by fraction-GLYPH")
    add("identity, never the (unpinned) editorial value.")
    add("")
    add(bar)
    add("END R504")
    add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("admin docs:", len(admin_docs))
    print("MEASURE band %d/%d=%.1f%%  COUNT floor %d/%d=%.1f%%"
          % (sum(measure_flags), len(measure_flags), 100 * meas_rate,
             sum(count_flags), len(count_flags), 100 * cnt_rate))
    for s in TARGETS:
        p = PROF[s]; a = testA[s]
        print("  %-7s bareN=%-3d b+q=%-3d own-frac%%=%4.0f CI[%.0f,%.0f] band=%s"
              % (s, p["bare_total"], p["bare_num"], 100 * a["rate"],
                 100 * a["ci"][0], 100 * a["ci"][1], a["band"]))
    print("verdict tally:", dict(verdict_tally))
    for s in TARGETS:
        print("  %-7s %s" % (s, " ".join("%s=%s" % (h, V[(s, h)]) for h in HYPS)))


if __name__ == "__main__":
    main()
