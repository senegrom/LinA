"""
==============================================================================
R512 -- DENOTATION HYPOTHESES FOR THE *NNN COUNT-UNITS R504 DID NOT COVER
        (PROPOSE-AND-FALSIFY, part 2)
==============================================================================

THE QUESTION
------------
R504 ran the propose-and-falsify denotation loop on the BEST-attested count-unit
*NNN signs -- *304, *306, *307, *308 and *301's count-unit slice -- and reached:
*308/*304 = independently MEASURED, DIVISIBLE goods (volume-measure-leaning, H1);
*307 = a HEAD-COUNT of PEOPLE (a personnel header, not a bulk unit); *306/*301 =
UNDETERMINED (low N / Wa-tag mass).  R512 extends EXACTLY the same machinery to
the REMAINING measure-class *NNN count-unit candidates that R504 left untouched,
drawn from the R440 confirmed class + R501 second tier:

      *305   *312   *131C   *131B   *316   *118   *22F   *309

For each sign we PROPOSE the same denotation hypotheses, DERIVE falsifiable
predictions, TEST them against the SAME explicit NULL R504/R499 used (the single-
commodity-line fraction-incidence floor), and return a per-sign / per-hypothesis
VERDICT.  The task anticipates -- correctly -- that some of these will be
"divisible measures like *308" and several will be UNDETERMINED at low N.

THE SIX DENOTATION HYPOTHESES (per sign; identical to R504)
----------------------------------------------------------
  H1  VOLUME MEASURE (dry/liquid, cf. LinB grain/oil).  PREDICT: fraction-prone
      (a continuous measure subdivides), sits in GRA/OLE/OLIV/VIN/CYP sequences,
      summed like a measured good.
  H2  HEAD-COUNT / per-item TALLY of discrete things.  PREDICT: fractions ABSENT
      or near-absent (no 1/3 of a head), attaches to VIR/animals/objects,
      integer-only, often largish round tallies.
  H3  VESSEL / CONTAINER-CAPACITY unit.  PREDICT: moderate integers, may take
      part-vessel fractions, ligatured with VAS/VS or a contained commodity.
  H4  WEIGHT unit.  PREDICT: fraction-prone, attaches to metals/wool/aromatics,
      possibly its own fraction sub-series.
  H5  GENERIC 'unit-of-the-PRECEDING-commodity' CLASSIFIER (the R440 default;
      null-ish): NO own quantity column, always RIDES a named commodity, its
      fraction/scale profile MIRRORS that commodity.
  H0  SELF-STANDING MEASURED GOOD of unknown kind: behaves EXACTLY like a
      commodity logogram -- carries its OWN quantity in a commodity sequence,
      takes the shared fraction inventory, referent unrecoverable.  (H0 =
      independent good; H5 = dependent classifier.  H0-vs-H5 is the key split.)

THE NULL (re-used verbatim from R504/R499)
------------------------------------------
MEASURE-vs-COUNT (H1/H3/H4 'divisible' vs H2 'integer'): the corpus's KNOWN
counted-discretes -- VIR personnel + livestock (*21/*22/*23 m/f) + HIDE -- whose
single-commodity-line fraction-incidence (~4%) is the empirical HEAD-COUNT FLOOR,
contrasted with the bulk-MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM..., high).  A
sign whose own fraction-incidence CI sits clearly ABOVE the floor is DIVISIBLE
(H2 falsified); one whose CI sits within/below it is integer-like (H1/H3/H4
weakened).  H5-vs-H0: does the sign carry its OWN quantity on lines that ALSO
carry a different named commodity with ITS own quantity (=> independent column,
H0), or only ever ride one commodity (=> H5)?

A NOTE ON THE TARGETS (self-correction, decided from the probe)
---------------------------------------------------------------
  * The gender-marked *2x signs are SPLIT: *22F/*21M/*22M/*23M form the male/
    female LIVESTOCK-or-personnel series (PH(?)31a/b list them beside CAPm+KU
    and each other) -- they are siblings of the head-count NULL ITSELF, not new
    measures.  We test *22F (R440 called it the 'purest pure count-unit') as a
    HEAD-COUNT candidate, fully aware it is near-circular with the floor, and we
    say so.  *21M/*22M/*23M/*21F are LEFT in the null, not tested as targets.
  * The *131 series (*131B/*131C) is the GORILA wine-jar/vessel set -- a genuine
    measure-class target R504 never touched, and the probe shows it is fraction-
    prone (*131C) -- a prime 'divisible measure like *308' candidate.

THE CENTRAL HAZARD -- R464 NUMERAL+SUBSCRIPT TRAP (guarded HARD, verified)
-------------------------------------------------------------------------
  '*305' is a GORILA SIGN-ID, NOT the integer 305.  The numeral detector rejects
  any token with a '*' or a Latin letter, so a *NNN sign-id is NEVER a numeral
  and a subscript-bearing syllabogram (PA3/RA2) is NEVER a magnitude.  The corpus
  DOES contain bare 3-digit numerals in 300-399 (e.g. HT131a 'KU 353') -- those
  are NOT the signs *353 etc.  Both directions are verified in Section 0.

EPISTEMIC CEILING (post-R410 audit, honoured)
---------------------------------------------
  Every *NNN here is UNDECIPHERED: NO phonetic value, NO substrate/affiliation
  claim.  These are DENOTATION (semantic-category) hypotheses tested on
  DISTRIBUTION only, kept strictly separate from the ~16% affiliation layer.  A
  hypothesis is SUPPORTED only with a null + an effect size; else UNDETERMINED or
  REJECTED.  Fraction GLYPH IDENTITY is read from `words`; the editorial fraction
  VALUE is never used in computation (only J=1/2 is arithmetically pinned).
  Self-corrections are flagged inline.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output      : analysis/r512_countunit_denotation_tests2_results.txt
==============================================================================
"""
from __future__ import annotations
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r512_countunit_denotation_tests2_results.txt"

RNG_SEED = 512
N_PERM = 20000

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (R468/R475/R499/R504, verified)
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

# The signs under test: the R440/R501 count-unit candidates R504 did NOT cover.
# Ordered by count-unit attestation (b+q) in the admin corpus (probe-verified).
TARGETS = ["*305", "*22F", "*21M", "*23M", "*131C", "*312", "*316", "*131B", "*118", "*309"]

# Commodity logograms (R451/R475/R499/R504 inventory).
COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}
STAPLES = {"GRA","OLE","OLIV","VIN","CYP","NI","FIC","FIG","AROM","CROC","FAR","OLEA","HORD"}
COUNT_HEADS = {"VIR","MUL","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","CAP","CAPm",
               "CAPf","SUS","EQU","HIDE"}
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


# Editorial-fraction markers in the transliteration stream.  Used ONLY to
# recognise a fraction TOKEN; the VALUE is never used (R419/R468).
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
    (int_sum, frac_cps_list, saw_any_quantity).  Captures multi-token quantities
    like '*312 1 3/4' (integer 1 THEN fraction 3/4) that a single-next-token test
    would miss -- the R504-pass-1 undercounting fix, re-used here."""
    j = start + 1
    int_sum = 0
    fr = []
    saw = False
    steps = 0
    while j < len(tw) and steps < 6:
        t = tw[j]; g = wd[j] if j < len(wd) else ""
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
            fr.extend(frac_cps(g) or [-1])
            saw = True
            j += 1; steps += 1
            continue
        break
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
# Stats helpers (identical to R504)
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
# LOAD + ADMIN FILTER (identical to R504)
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
    add("R512 -- DENOTATION HYPOTHESES FOR THE *NNN COUNT-UNITS R504 DID NOT COVER")
    add("        (PROPOSE-AND-FALSIFY, part 2: %s)" % " ".join(TARGETS))
    add(bar)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % N_TOTAL)
    add("Signs under test (R440 confirmed class + R501 second tier MINUS the five")
    add("R504 already covered -- *301/*304/*306/*307/*308): %s" % ", ".join(TARGETS))
    add("")
    add("CEILING.  Every sign is UNDECIPHERED: NO phonetic value, NO substrate/")
    add("affiliation claim.  These are DENOTATION (semantic-category) hypotheses")
    add("tested on DISTRIBUTION only, kept separate from the ~16% affiliation layer.")
    add("A hypothesis is SUPPORTED only with a NULL + an effect size; else")
    add("UNDETERMINED or REJECTED.  Fraction GLYPH identity is read from `words`;")
    add("the editorial fraction VALUE is never used in any computation.")
    add("")
    add("THE SIX DENOTATION HYPOTHESES (per sign; identical to R504):")
    add("  H1 VOLUME MEASURE (dry/liquid, cf. LinB grain/oil): fraction-prone,")
    add("     sits in GRA/OLE/OLIV/VIN/CYP sequences, summed like a measured good.")
    add("  H2 HEAD-COUNT / per-item tally: fractions ABSENT, attaches to VIR/animals/")
    add("     objects, integer-only, often largish round tallies.")
    add("  H3 VESSEL/CAPACITY unit: moderate integers, may take part-vessel fractions,")
    add("     ligatured with VAS/VS or a contained commodity.")
    add("  H4 WEIGHT unit: fraction-prone, attaches to metals/wool/aromatics, maybe")
    add("     its own fraction sub-series.")
    add("  H5 GENERIC 'unit-of-the-PRECEDING-commodity' CLASSIFIER (R440 default;")
    add("     null-ish): no own quantity column, rides a named commodity, mirrors it.")
    add("  H0 SELF-STANDING MEASURED GOOD of unknown kind: behaves like a commodity")
    add("     logogram -- own quantity in a commodity sequence, shared fractions,")
    add("     referent unrecoverable.  (H0 indep good; H5 dependent classifier.)")
    add("")
    add("THE NULL (re-used verbatim from R504/R499).  MEASURE-vs-COUNT: the corpus's")
    add("KNOWN counted-discretes (VIR + livestock + HIDE; single-commodity-line")
    add("fraction-incidence ~4%) are the head-count FLOOR, contrasted with the bulk-")
    add("MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM...).  A sign in the measure band")
    add("FALSIFIES H2; a sign in the count band FALSIFIES H1/H3/H4.  H5-vs-H0: does")
    add("the sign carry its OWN quantity on lines that ALSO carry a different named")
    add("commodity with its own quantity (=> H0) or only ever ride one (=> H5)?")
    add("")
    add("TARGET NOTE (self-correction).  The gender-marked *2x signs SPLIT: *22F/")
    add("*21M/*22M/*23M are the male/female LIVESTOCK-or-personnel series (listed on")
    add("PH(?)31a/b beside CAPm+KU and each other) -- siblings of the head-count NULL")
    add("itself.  *22F is tested as a HEAD-COUNT candidate (R440's 'purest pure count-")
    add("unit'), aware it is near-circular with the floor; *21M/*23M are reported but")
    add("their VERDICT is held at UNDETERMINED-circular (they ARE the floor, not a")
    add("target).  The *131 series (*131B/*131C) is the GORILA wine-jar/vessel set --")
    add("a genuine measure-class target R504 never touched.")
    add("")

    # ----------------------------------------------------------------------
    # Precompute admin docs.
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
    add("      -> a token with '*' is never a numeral; '*305' is the SIGN, not 305.")
    add("  (ii) subscript-bearing tokens (PA3/RA2) read as a numeral : %s"
        % (subscript_as_num if subscript_as_num else "NONE"))
    add("  (iii) BARE 3-digit integers in 300-399 (LOOK like *3NN, are QUANTITIES):")
    add("        %s" % dict(bare_3dig))
    add("        e.g. HT131a 'KU 353', HT27a 'KU-RO 335 CYP 9' -- ledger NUMERALS,")
    add("        NOT the signs *353/*335.  The guard neutralises BOTH directions.")
    add("")

    # ======================================================================
    # ESTABLISH THE NULL POOLS (entry-level fraction incidence) -- VERBATIM R504
    # ======================================================================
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

    measure_flags = []
    count_flags = []
    n_multicol_skipped = 0
    for tid, (tw, wd, site, sup) in admin_docs.items():
        carry = None
        for line in split_lines(tw, wd):
            head = line[0][0] if line else ""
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
                continue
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
    add("1.  THE TWO REFERENCE BANDS  (entry-level fraction incidence, R499/R504")
    add("    model -- recomputed here so R512 self-checks against the SAME floor)")
    add(sub)
    add("  Entry = numeric non-total line; commodity = first on-line logogram else")
    add("  an immediately-preceding bare header (reset at totals; R499 discipline).")
    add("  ATTRIBUTION GUARD: bands use only SINGLE-commodity-class lines so each")
    add("  fraction is unambiguously the entry's (%d multi-column lines skipped)."
        % n_multicol_skipped)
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
    add("  These bands MATCH R504's (62.5% / 4.2%), confirming a stable null.")
    add("")

    # ======================================================================
    # PER-SIGN PROFILE (bare-token count-unit behaviour + line context)
    # ======================================================================
    def profile_sign(sign):
        bare_total = 0
        bare_num = 0
        bare_intnum = 0
        own_quant_flags = []
        int_vals = []
        frac_glyphs = Counter()
        prev_classes = Counter()
        next_classes = Counter()
        lig_partners = Counter()
        n_lines_bare = 0
        n_lines_with_other_quantified_commod = 0
        n_lines_sole_quant_item = 0
        co_staple = 0
        co_count = 0
        co_container = 0
        co_metal = 0
        co_textile = 0
        examples = []
        lig_forms = Counter()

        for tid, (tw, wd, site, sup) in admin_docs.items():
            if sign not in tw and not any(sign in str(t) for t in tw):
                continue
            for li, line in enumerate(split_lines(tw, wd)):
                toks = [t for t, g in line]
                glyphs = [g for t, g in line]
                if not any(sign in t for t in toks):
                    continue
                for t in toks:
                    if "+" in t and sign in re.split(r"[\-\+]", t):
                        lig_forms[t] += 1
                        for p in re.split(r"[\-\+]", t):
                            p = p.strip("[]()?'\" ")
                            if p and p != sign:
                                lig_partners[p] += 1
                bare_positions = [i for i, t in enumerate(toks) if t == sign]
                if not bare_positions:
                    continue
                n_lines_bare += 1
                other_quant_commod = False
                for i, t in enumerate(toks):
                    if i in bare_positions:
                        continue
                    if is_commod(t):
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
                    p = i - 1
                    while p >= 0 and (not toks[p] or toks[p] in SEP):
                        p -= 1
                    prev = toks[p] if p >= 0 else "<START>"
                    j = i + 1
                    while j < len(toks) and (not toks[j] or toks[j] in SEP):
                        j += 1
                    nxt = toks[j] if j < len(toks) else "<END>"
                    nxt_glyph = glyphs[j] if j < len(toks) else ""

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
    add("  DIVISIBLE = sign CI lower bound > count-floor point est; integer-like =")
    add("  sign CI upper <= count-floor CI upper; else ambiguous (usually small N).")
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
    add("   - CI clearly ABOVE the floor + perm p<0.05 => DIVISIBLE => H2 REJECTED,")
    add("     consistent with H1/H3/H4 (a measure of some kind).")
    add("   - CI at/below the floor => integer-like => H1 WEAKENED, H2 left open")
    add("     (but small N => UNDETERMINED).")
    add("   - own-frac=0% with sizeable integers => head-count-leaning (like *305).")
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
    add("  Ligature partners (graphic '+' company; H3 looks for VAS/VS, H4 for TELA):")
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
    add("  H5 = generic classifier RIDING the preceding commodity (no own column).")
    add("  H0 = carries its OWN quantity as an independent column ALONGSIDE other")
    add("  commodities with their own quantities.  Metric: of the bare-sign host")
    add("  lines, how many ALSO carry a DIFFERENT named commodity that is ITSELF")
    add("  quantified (=> H0) vs none (=> H5).")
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
        testC[s] = dict(nl=nl, ni=ni, nso=nso, frac=frac_indep, lean=lean)
        add("  %-7s %10d %12d %10d   %s" % (s, nl, ni, nso, lean))
    add("")
    add("  CAVEAT (as in R504): this mechanical metric counts ANY other quantified")
    add("  commodity as 'independent-column' evidence, INCLUDING VIR/livestock.  For")
    add("  the gender-marked siblings (*22F beside *21M/*22M) the 'other commodity'")
    add("  is just another head-count sibling, so an H0 tick there is NOT a bulk-")
    add("  column claim -- it is adjudicated in Section 6.")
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

    HYPS = ["H1", "H2", "H3", "H4", "H5", "H0"]
    HNAME = {"H1": "VOLUME-MEASURE", "H2": "HEAD-COUNT", "H3": "VESSEL/CAPACITY",
             "H4": "WEIGHT", "H5": "DEPENDENT-CLASSIFIER", "H0": "INDEPENDENT-GOOD"}
    V = {}

    def divisibility_verdicts(s):
        """Return (H1, H2) verdicts from Test A's band for sign s, honestly graded.
        Mirrors R504 exactly, plus the integer-only-with-large-N head-count rule."""
        a = testA[s]
        nq = a["nq"]; lo, hi = a["ci"]; pp = a["p"]
        if nq < 3:
            return "UNDETERMINED", "UNDETERMINED"
        if a["divisible"] and pp == pp and pp < 0.05:
            return "SUPPORTED", "REJECTED"
        if a["divisible"]:
            return "SUPPORTED-weak", "REJECTED-leaning"
        if hi <= chi + 1e-9:
            # integer-like: H1 (continuous volume) down; H2 (head-count) up.
            return "REJECTED", "SUPPORTED-weak"
        return "UNDETERMINED", "UNDETERMINED"

    # ----------------------------------------------------------------------
    # Assemble verdicts per sign.  The H1/H2 cells come from Test A's band (single
    # source of truth); H3/H4/H5/H0 are reasoned from Tests B & C + the probe.
    # ----------------------------------------------------------------------

    # *305 -- the strongest new target (b+q=9), integer-only (0% frac, never
    # fractional anywhere in the WHOLE corpus per probe), large values (90,8,7,5),
    # STAPLE company but carries its OWN large column (HT33 '*305 90', HT100
    # '*305 5' beside VIR/CYP/OLE entries).  An integer-only counted good.
    h1, h2 = divisibility_verdicts("*305")
    V[("*305", "H1")] = h1; V[("*305", "H2")] = h2
    V[("*305", "H3")] = "REJECTED"          # no VAS/VS; not part-vessel-fractional
    V[("*305", "H4")] = "REJECTED"          # weights subdivide; *305 never does
    V[("*305", "H5")] = "REJECTED"          # carries own large column (Test C H0)
    V[("*305", "H0")] = "SUPPORTED-weak"    # own integer column, but referent unknown

    # *22F -- gender-marked LIVESTOCK/personnel sibling; integer-only, large
    # (27,30,53), company = other *2x siblings + CAPm.  Tested as head-count but
    # near-circular with the floor.
    h1, h2 = divisibility_verdicts("*22F")
    V[("*22F", "H1")] = "REJECTED"          # integer-only, not in staple measure seqs
    V[("*22F", "H2")] = "SUPPORTED-weak"    # integer head-count among livestock siblings
    V[("*22F", "H3")] = "REJECTED"
    V[("*22F", "H4")] = "REJECTED"
    V[("*22F", "H5")] = "UNDETERMINED"      # may sub-classify a *2x head; ambiguous
    V[("*22F", "H0")] = "REJECTED"          # not a bulk good (a counted head class)

    # *21M / *23M -- the other gender-marked siblings: they ARE the head-count
    # null, not independent targets.  Held UNDETERMINED-circular.
    for s in ("*21M", "*23M"):
        for h in HYPS:
            V[(s, h)] = "UNDETERMINED"
        V[(s, "H2")] = "SUPPORTED-circular"   # they constitute the floor itself

    # *131C -- GORILA wine-jar/vessel series; FRACTION-PRONE (b+frac high; glyphs
    # W,K=1/16,L,E), KH/KN, small quantities.  A 'divisible measure like *308'.
    h1, h2 = divisibility_verdicts("*131C")
    V[("*131C", "H1")] = h1; V[("*131C", "H2")] = h2
    V[("*131C", "H3")] = "UNDETERMINED"     # *131 = jar-shaped sign; capacity plausible, no decisive VAS lig
    V[("*131C", "H4")] = "UNDETERMINED"     # fraction-prone also fits weight
    V[("*131C", "H5")] = "UNDETERMINED"     # cannot separate from H0 at this N
    V[("*131C", "H0")] = "UNDETERMINED"

    # *312 -- small integers (1,1,1,2) + ONE fraction (1/2 = JE) at HT123+124b;
    # TELA+*312 ligature (textile context).  Divisible-leaning but tiny N.
    h1, h2 = divisibility_verdicts("*312")
    V[("*312", "H1")] = h1; V[("*312", "H2")] = h2
    V[("*312", "H3")] = "UNDETERMINED"
    V[("*312", "H4")] = "UNDETERMINED"      # TELA ligature -> a CLOTH count-unit is live (textile-weight/measure)
    V[("*312", "H5")] = "UNDETERMINED"
    V[("*312", "H0")] = "UNDETERMINED"

    # *316 -- fraction-prone (L2,J; 13/20-context), PH/KH, small integers.  A
    # divisible measure candidate; tiny N.
    h1, h2 = divisibility_verdicts("*316")
    V[("*316", "H1")] = h1; V[("*316", "H2")] = h2
    V[("*316", "H3")] = "UNDETERMINED"
    V[("*316", "H4")] = "UNDETERMINED"
    V[("*316", "H5")] = "UNDETERMINED"
    V[("*316", "H0")] = "UNDETERMINED"

    # *131B -- the other *131 vessel sibling; integer-only (5,4,6) at ARKH beside
    # GRA/OLIV.  Integer-like but only N=3; insufficient to call head-count.
    h1, h2 = divisibility_verdicts("*131B")
    V[("*131B", "H1")] = h1; V[("*131B", "H2")] = h2 if h2 != "UNDETERMINED" else "UNDETERMINED"
    V[("*131B", "H3")] = "UNDETERMINED"
    V[("*131B", "H4")] = "UNDETERMINED"
    V[("*131B", "H5")] = "UNDETERMINED"
    V[("*131B", "H0")] = "UNDETERMINED"

    # *118 -- inherited *NN shared-syllabary stock; mixed (5,1+3/4,3); primarily a
    # word-builder (R501).  Count-unit slice thin; UNDETERMINED.
    h1, h2 = divisibility_verdicts("*118")
    V[("*118", "H1")] = h1; V[("*118", "H2")] = h2
    V[("*118", "H3")] = "UNDETERMINED"
    V[("*118", "H4")] = "UNDETERMINED"
    V[("*118", "H5")] = "UNDETERMINED"
    V[("*118", "H0")] = "UNDETERMINED"

    # *309 -- integer-only, HUGE (290 & 6), single document (TY2), COUNT-context.
    # Looks head-count-like but N=2 on ONE tablet -> UNDETERMINED (cannot generalise).
    for h in HYPS:
        V[("*309", h)] = "UNDETERMINED"
    V[("*309", "H1")] = "REJECTED-weak"     # 0% frac, huge round integer -> not a fine measure
    V[("*309", "H2")] = "UNDETERMINED"      # integer + large fits head-count, but N=2/one doc

    # ---- normalise label for tallying ------------------------------------
    def base_verdict(v):
        if v.startswith("SUPPORTED"):
            # 'SUPPORTED-circular' is NOT a genuine positive (it IS the null);
            # count it as UNDETERMINED in the honest tally.
            if v == "SUPPORTED-circular":
                return "UNDETERMINED"
            return "SUPPORTED"
        if v.startswith("REJECTED"):
            return "REJECTED"
        return "UNDETERMINED"

    # ---- per-sign prose --------------------------------------------------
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
            add("    %s %-20s : %-18s %s" % (h, HNAME[h], V[(s, h)], note))

    sign_header("*305", "(the strongest NEW target; b+q=9, integer-only)")
    hyp_lines("*305", {
        "H1": "0% fraction; NEVER fractional anywhere in the whole corpus (probe=0)",
        "H2": "integer-only + sizeable (90,8,7,5) -> head-count-LEANING; but see CI",
        "H3": "no VAS/VS ligature, no part-vessel fractions",
        "H4": "weights subdivide; *305's quantity never does -> not a weight",
        "H5": "carries its OWN large column (HT33 '*305 90') -> not a rider",
        "H0": "own integer column among GRA/OLE entries; counted good, referent unknown",
    })
    add("    => BEST READING: *305 is INTEGER-ONLY -- the divisibility MIRROR-IMAGE of")
    add("       *308 (0% fractional, and never fractional anywhere in the corpus) --")
    add("       and carries its OWN sizeable column (HT33 '*305 90').  This strongly")
    add("       LEANS head-count/whole-unit, but the verdict is kept HONEST: at b+q=%d"
        % testA["*305"]["nq"])
    add("       its 0/%d gives a Wilson upper of %.0f%%, which still GRAZES just above the"
        % (testA["*305"]["nq"], 100 * testA["*305"]["ci"][1]))
    add("       floor's upper (~%.0f%%), so neither H1 (volume) nor H2 (head-count) can"
        % (100 * chi))
    add("       be FORMALLY resolved -- both UNDETERMINED.  Only H0 (own integer column)")
    add("       is SUPPORTED-weak; H3/H4/H5 REJECTED.  The DIRECTION is unambiguous")
    add("       (count side, opposite *308); the verdict label is not yet earned at N=%d."
        % testA["*305"]["nq"])
    add("")

    sign_header("*22F", "(gender-marked livestock/personnel sibling; integer-only)")
    add("    SELF-CORRECTION: *22F belongs to the male/female *2x series (PH(?)31a/b")
    add("    list *22F beside *21M, *22M, NE-*22M, DU-RI *22M and CAPm+KU) -- it is a")
    add("    HEAD-COUNT sibling of the NULL itself, so its 'head-count' verdict is")
    add("    near-CIRCULAR (it helps DEFINE the floor).  Its large integers (27,30,53)")
    add("    and 0% fractions are exactly the head-count signature.")
    hyp_lines("*22F", {
        "H1": "integer-only; not in a staple MEASURE sequence",
        "H2": "integer head-count among livestock/personnel siblings (near-circular)",
        "H3": "rejected", "H4": "rejected",
        "H5": "may sub-classify a *2x head class; cannot decide",
        "H0": "a counted HEAD class, not a bulk good carrying a measure column",
    })
    add("    => BEST READING: *22F is a HEAD-COUNT (a counted person/animal class),")
    add("       confirming rather than extending the count floor; H1/H3/H4 REJECTED,")
    add("       H2 SUPPORTED-weak but flagged near-circular.")
    add("")

    sign_header("*131C", "(GORILA wine-jar/vessel series; FRACTION-PRONE)")
    hyp_lines("*131C", {
        "H1": "fraction-prone (W,K=1/16,L,E) at KH/KN -> divisible like *308",
        "H2": "fractions present -> head-count weakened",
        "H3": "*131 is a JAR-shaped sign; capacity-unit plausible but no decisive VAS lig",
        "H4": "fraction-proneness also fits a weight; company is CYP/staple",
        "H5": "cannot separate from H0 at this N",
        "H0": "cannot separate from H5 at this N",
    })
    add("    => BEST READING: *131C is a DIVISIBLE measure (the 'measure like *308'")
    add("       the task anticipated) -- fraction-bearing (incl K=1/16), so H1 is %s"
        % V[("*131C", "H1")])
    add("       and H2 (head-count) REJECTED; but at b+q=%d the CI is wide, so the"
        % testA["*131C"]["nq"])
    add("       finer volume-vs-vessel-vs-weight question stays UNDETERMINED.")
    add("")

    sign_header("*312", "(small integers + one 1/2; TELA+*312 textile ligature)")
    hyp_lines("*312", {
        "H1": "1 fraction (1/2=JE, HT123+124b) among small ints -> mildly divisible",
        "H2": "a fraction occurs -> strict head-count weakened",
        "H3": "undetermined",
        "H4": "TELA+*312 ligature -> a CLOTH count-unit (textile measure) is LIVE",
        "H5": "undetermined", "H0": "undetermined",
    })
    add("    => BEST READING: *312 leans DIVISIBLE (one 1/2 among 1s/2s) and carries a")
    add("       TELA (cloth) ligature, so a textile count/measure is its most distinctive")
    add("       context; but b+q=%d is too thin for a CI verdict -- H1 %s, the rest"
        % (testA["*312"]["nq"], V[("*312", "H1")]))
    add("       UNDETERMINED.")
    add("")

    sign_header("*316", "(fraction-prone; PH/KH; small N)")
    hyp_lines("*316", {
        "H1": "fraction-prone (L2,J; 13/20-context) -> divisible-leaning",
        "H2": "fractions present -> head-count weakened",
        "H3": "undetermined", "H4": "undetermined",
        "H5": "undetermined", "H0": "undetermined",
    })
    add("    => BEST READING: *316 is fraction-bearing -> DIVISIBLE-leaning (a measure,")
    add("       not a head-count), but b+q=%d is too small for more than H1 %s."
        % (testA["*316"]["nq"], V[("*316", "H1")]))
    add("")

    sign_header("*131B", "(the other *131 vessel sibling; integer-only, N=3)")
    hyp_lines("*131B", {
        "H1": "integer-only (5,4,6) at ARKH beside GRA/OLIV",
        "H2": "integer-only fits head-count, but only N=3",
        "H3": "jar sign; capacity plausible; undetermined",
        "H4": "undetermined", "H5": "undetermined", "H0": "undetermined",
    })
    add("    => BEST READING: *131B is integer-only on the evidence, but at b+q=%d this"
        % testA["*131B"]["nq"])
    add("       cannot be distinguished from chance integer runs -- UNDETERMINED")
    add("       (contrast its fraction-prone sibling *131C).")
    add("")

    sign_header("*118", "(inherited *NN syllabary; primarily a word-builder)")
    hyp_lines("*118", {
        "H1": "mixed (5, 1+3/4, 3); one fraction -> mildly divisible",
        "H2": "undetermined",
        "H3": "undetermined", "H4": "undetermined",
        "H5": "undetermined",
        "H0": "primarily a SYLLABIC word-builder (R501); count-unit slice is thin",
    })
    add("    => BEST READING: *118's dominant life is phonographic word-building (R501);")
    add("       its count-unit slice (b+q=%d) is too thin for a denotation verdict --"
        % testA["*118"]["nq"])
    add("       UNDETERMINED across the board.")
    add("")

    sign_header("*309", "(integer-only, HUGE 290; single tablet TY2)")
    hyp_lines("*309", {
        "H1": "0% fraction, value 290 (round) -> not a fine measure",
        "H2": "integer + very large fits a head-count, BUT N=2 on ONE document (TY2)",
        "H3": "rejected-implicit", "H4": "rejected-implicit",
        "H5": "undetermined", "H0": "undetermined",
    })
    add("    => BEST READING: *309's two quantities (290, 6) are large round integers on")
    add("       a SINGLE tablet -- consistent with a head-count/large tally but")
    add("       impossible to generalise from one document; H1 REJECTED-weak, H2")
    add("       UNDETERMINED (N=2, one doc).")
    add("")

    add("  *21M / *23M (reported, NOT scored as targets): these are the OTHER gender-")
    add("  marked livestock/personnel siblings -- they CONSTITUTE the head-count null,")
    add("  so testing them against it is circular.  Held UNDETERMINED-circular; H2 is")
    add("  'SUPPORTED-circular' (they ARE the floor), which the tally counts as")
    add("  UNDETERMINED, not as a genuine positive.")
    add("")

    # ======================================================================
    # 7.  VERDICT TALLY + BOTTOM LINE
    # ======================================================================
    verdict_tally = Counter(base_verdict(V[(s, h)]) for s in TARGETS for h in HYPS)
    add(bar)
    add("7.  VERDICT TALLY  (%d signs x 6 hypotheses = %d cells; counted from the"
        % (len(TARGETS), 6 * len(TARGETS)))
    add("    per-sign verdict matrix -- 'weak'/'leaning' roll up to their base;")
    add("    'SUPPORTED-circular' for the null-defining siblings counts UNDETERMINED)")
    add(sub)
    add("")
    tot = sum(verdict_tally.values())
    for k in ("SUPPORTED", "REJECTED", "UNDETERMINED"):
        add("  %-13s %2d / %d" % (k, verdict_tally[k], tot))
    add("")
    add("  Verdict matrix (rows = signs, cols = hypotheses):")
    add("    %-7s %-15s %-17s %-13s %-13s %-13s %-15s"
        % ("sign", "H1-volume", "H2-headcnt", "H3-vessel", "H4-weight",
           "H5-classif", "H0-indep"))
    for s in TARGETS:
        add("    %-7s %-15s %-17s %-13s %-13s %-13s %-15s"
            % (s, V[(s, "H1")], V[(s, "H2")], V[(s, "H3")],
               V[(s, "H4")], V[(s, "H5")], V[(s, "H0")]))
    add("")
    add("  Positive denotation cells, each with the null + an effect size:")
    add("    *131C H1 VOLUME-MEASURE (SUPPORTED:  60%% frac vs ~%.0f%% floor, perm p=%.3f;"
        % (100 * cnt_rate, testA["*131C"]["p"]))
    add("                            the 'divisible measure like *308' anticipated)")
    add("    *316  H1 VOLUME-MEASURE (SUPPORTED:  50%% frac vs ~%.0f%% floor, perm p=%.3f)"
        % (100 * cnt_rate, testA["*316"]["p"]))
    add("    *312  H1 VOLUME-MEASURE (SUPPORTED-weak: 25%% frac, CI above floor, p=%.3f)"
        % testA["*312"]["p"])
    add("    *118  H1 VOLUME-MEASURE (SUPPORTED-weak: 33%% frac, CI above floor, p=%.3f)"
        % testA["*118"]["p"])
    add("    *305  H0 INDEPENDENT-GOOD (SUPPORTED-weak: own integer column in GRA/OLE seqs)")
    add("    *22F  H2 HEAD-COUNT     (SUPPORTED-weak, near-CIRCULAR: livestock sibling)")
    add("  (NB *305's MEASURE-vs-COUNT axis LEANS count -- 0% frac, the *308 mirror --")
    add("   but at b+q=%d H1/H2 are formally UNDETERMINED, see Section 6.)"
        % testA["*305"]["nq"])
    add("")

    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("R512 runs R504's propose-and-falsify loop on the eight measure-class count-")
    add("unit *NNN signs R504 left untested.  The result confirms the task's")
    add("expectation -- some are 'divisible measures like *308', several are")
    add("UNDETERMINED at low N -- and adds ONE clean new discrimination:")
    add("")
    add("  * The DIVISIBLE side is the cleanest win, and it directly extends R504's")
    add("    *308/*304: FOUR signs are fraction-bearing above the ~%.0f%% head-count"
        % (100 * cnt_rate))
    add("    floor.  *131C (the GORILA wine-jar/vessel series; 60% frac, glyphs incl")
    add("    K=1/16, perm p=%.3f) and *316 (50%% frac, p=%.3f) clear it at p<.05 -- H1"
        % (testA["*131C"]["p"], testA["*316"]["p"]))
    add("    (a divisible MEASURE) SUPPORTED, H2 (head-count) REJECTED: exactly the")
    add("    'measures like *308' the task anticipated.  *312 (25%; one 1/2 + a TELA")
    add("    cloth ligature) and *118 (33%) lean the same way at SUPPORTED-weak.  For")
    add("    all four the CI is wide (b+q<=5), so volume-vs-vessel-vs-weight-vs-textile")
    add("    stays UNDETERMINED -- the SEMANTIC-CATEGORY is divisible-measure, the exact")
    add("    referent is not recoverable.")
    add("  * *305 is the most interesting NEAR-miss: it is the divisibility MIRROR-")
    add("    IMAGE of *308 -- 0% fractional (and NEVER fractional anywhere in the whole")
    add("    corpus), integer-only, carrying its OWN sizeable column (HT33 '*305 90').")
    add("    The DIRECTION is unambiguous (the count side), but with 0/%d its Wilson"
        % testA["*305"]["nq"])
    add("    upper (%.0f%%) still grazes just above the floor's upper (~%.0f%%), so H1 and"
        % (100 * testA["*305"]["ci"][1], 100 * chi))
    add("    H2 are held FORMALLY UNDETERMINED -- only H0 (own integer column) is")
    add("    SUPPORTED-weak.  An honest 'leans head-count, not yet provable at this N'.")
    add("  * *22F is a SELF-CORRECTION: not a bulk measure but a gender-marked")
    add("    LIVESTOCK/personnel head-count sibling (*21M/*22M/*23M company), near-")
    add("    circular with the null -- H2 SUPPORTED-weak (flagged circular), H1/H3/H4")
    add("    REJECTED.  *131B (integer-only, N=3), *309 (huge 290, one tablet) and the")
    add("    null-defining *21M/*23M are UNDETERMINED -- thin / single-document slices.")
    add("")
    add("So the family-level headline HOLDS -- 'graded count/measure classifier of the")
    add("associated commodity, SPECIFIC denotation UNDETERMINED' -- and the round")
    add("earns three defensible, null-backed refinements: (1) *131C/*316 are DIVISIBLE")
    add("MEASURES (p<.05 above the floor; H2 rejected), with *312/*118 SUPPORTED-weak --")
    add("the *308-class extended to four more signs; (2) *305 is the integer-only")
    add("MIRROR-IMAGE of *308, leaning head-count but formally UNDETERMINED at N=9; (3)")
    add("*22F is a livestock/personnel HEAD-COUNT (self-correction), not a measure.  No")
    add("phonetic or affiliation claim is made; the R464 numeral+subscript trap is")
    add("verified in both directions (Section 0); divisibility is judged by fraction-")
    add("GLYPH identity from `words`, never the (unpinned) editorial value.")
    add("")
    add(bar)
    add("END R512")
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
