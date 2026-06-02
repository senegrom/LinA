"""R465 -- WHOLE-INVENTORY LOGOGRAM LIGATURE / ADJUNCT GRAMMAR.

Goal
----
Prior rounds worked individual commodity logograms in isolation:
  * R457  CYP (Cyperus aromatic): CYP+D / CYP+E sub-types, Khania-concentrated.
  * R442/R447  VIR personnel + the *313a/b/c grade labels.
  * R440  consolidated a 13-member *NNN count-unit class (measure-classifiers,
           NOT determinatives).
  * R428  first sketched the ligature grammar (commodity-adjunct module vs the
           *NNN core-ligature module).

R465 does the SYSTEMATIC CROSS-LOGOGRAM pass nobody has done:
  1. Enumerate every LinA logogram / ideogram in the corpus and DOCUMENT how the
     data encoding distinguishes logogram vs syllabogram vs numeral.
  2. For each logogram, census its ADJUNCTS / LIGATURES (the '+' module),
     verified against raw records.
  3. Build the grammar: which bases are LIGATURE-PRODUCTIVE (many distinct
     adjuncts, more than frequency predicts) vs FROZEN (bare only); which
     adjuncts are SHARED across bases vs BASE-SPECIFIC; position; numeral co-occ.
  4. A FREQUENCY-BASELINE NULL so "productive" = more-diverse-than-token-count-
     predicts, not merely frequent (permutation rarefaction).
  5. Functional taxonomy of adjunction (sub-type / grade / processing / measure),
     descriptive only -- no phonetic reading of adjuncts (R441 ceiling).

ENCODING (verified by _probe_r465_encoding.py against raw transliteratedWords):
  * Each record: dict keyed by inscription id; rec["transliteratedWords"] is the
    token list; rec["site"] provenance; rec["support"] document type
    (Tablet/Nodule/Roundel/Stone vessel/...).
  * '+' (U+002B) is the LIGATURE/ADJUNCT marker: BASE+ADJ(+ADJ...).  '-' (U+002D)
    is SYLLABIC concatenation within a word (A-SI-JA-KA).  These are DIFFERENT.
  * A ligature token may also be embedded in a hyphen word (PA-OLE+MI,
    CYP+D-*304+PA, VIR+KA-VIN); we isolate the logogram-headed '+' segment.
  * Logogram = uppercase glyph-name (GRA/OLE/VIN/CYP/VIR/HIDE/TELA/BOS.../OLIV)
    OR a '*NNN' star-sign; syllabogram = an AB-syllabary CV sign; numeral =
    an all-digit / Aegean-number / fraction token (never contains a Latin letter
    except the subscript-normed sign part).
  * Adjunct TYPES seen: single editorial sub-type LETTERS (D,E,U,B,F,K,L,H,...,
    the GORILA ligature labels), SYLLABOGRAMS (KI,MI,U,PA,...), STAR-signs
    (*311,*313b,*307,...), and FUSED LOGOGRAMS (GRA+BOSm, VIR+KA-VIN).

DISCIPLINE
  * Robust descriptive layer = the census + functional taxonomy.  We do NOT read
    LinA phonetically; "adjunct D = word X in language Y" is OFF-LIMITS.
  * Report N for every base; hedge small-N; flag NULLs.  "Productive" is judged
    against a frequency baseline, not raw frequency.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import math
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r465_logogram_ligature_grammar_results.txt"

data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))

# =====================================================================
# TOKEN HELPERS  (R440 / R442 / R457 conventions, unified)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "\n", "—", "–", "𐄁", "·", "・", "[", "]", "?", " ", "≈"} | WORD_DIV
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
STAR_RE = re.compile(r"^\*\d+[A-Za-z]?$")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """Entirely numeric/fractional token.  A subscripted syllabogram (PA3) is
    NOT a numeral (it has a Latin letter); U+1076B (damage) is NOT a numeral."""
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False


def is_fraction(s: str) -> bool:
    s = (s or "").strip()
    if not is_numeral(s):
        return False
    if NUM_RE.match(s):
        return False
    # Aegean integer block + bare integers are NOT fractions
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return False
    return True


# ---- The AB syllabary core (decides syllabogram vs logogram, and adjunct type) ----
AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO", "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU", "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI",
}

# Canonical commodity / measure logogram glyph-names (R440 COMMODITY_LOGOS,
# extended with the livestock-sex and oil/wine variants seen in the corpus).
COMMODITY_LOGOS = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR", "MUL", "FIC",
    "FIG", "VAS", "TEL", "TELA", "LANA", "AROM", "CROC", "HIDE",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf",
    "CAP", "CAPm", "CAPf", "EQU", "FAR", "HORD", "OLEA", "AES", "AUR", "ARG",
    "NI",
}

# Group commodity bases into semantic classes for the report.
BASE_CLASS = {
    "GRA": "grain", "FAR": "grain", "HORD": "grain", "GRA-S": "grain",
    "OLE": "oil", "OLEA": "oil",
    "OLIV": "olive", "OLIVb": "olive",
    "VIN": "wine", "VINb": "wine",
    "NI": "fig", "FIC": "fig", "FIG": "fig",
    "CYP": "aromatic", "AROM": "aromatic", "CROC": "aromatic",
    "VIR": "personnel", "MUL": "personnel",
    "HIDE": "hide",
    "TELA": "textile", "TEL": "textile", "LANA": "textile",
    "BOS": "livestock", "BOSm": "livestock", "BOSf": "livestock",
    "OVIS": "livestock", "OVISm": "livestock", "OVISf": "livestock",
    "SUS": "livestock", "SUSm": "livestock", "SUSf": "livestock",
    "CAP": "livestock", "CAPm": "livestock", "CAPf": "livestock",
    "EQU": "livestock",
    "AES": "metal", "AUR": "metal", "ARG": "metal",
    "VAS": "vessel",
}


def is_syllabogram(s: str) -> bool:
    return norm_sub(s) in AB_SYLLABARY


def is_star(s: str) -> bool:
    return bool(STAR_RE.match(norm_sub(s)))


def is_commodity_logo(s: str) -> bool:
    """A caps commodity/measure glyph-name (NOT a syllabogram, NOT a star sign)."""
    n = norm_sub(s)
    if n in AB_SYLLABARY:
        return False
    if n in COMMODITY_LOGOS:
        return True
    # generic >=3-char caps glyph-name (e.g. unforeseen logogram), letters/digits
    if re.fullmatch(r"[A-Z][A-Za-z0-9]*", n) and len(re.sub(r"[a-z0-9]", "", n)) >= 3:
        return True
    return False


def is_logogram_base(s: str) -> bool:
    """Logogram = commodity glyph-name OR star sign.  Used to decide whether a
    '+' token is a LOGOGRAM ligature (census target) vs a syllabic-word ligature."""
    return is_commodity_logo(s) or is_star(s)


def clean_tokens(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in SEP or s == "\n":
            continue
        out.append(s)
    return out


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ("tablet", "nodule", "roundel", "sealing", "label",
                              "bar", "lames", "medallion")):
        return "admin"
    if any(k in sup for k in ("stone vessel", "clay vessel", "vessel", "stone object",
                              "metal", "inked", "graffito", "architecture",
                              "loom", "triton", "ivory")):
        return "cult/other"
    return "other"


# =====================================================================
# LIGATURE TOKEN PARSING
# =====================================================================
# A token may be a hyphen-word containing a logogram-headed '+' segment, e.g.:
#   'CYP+D'                -> base CYP, adjuncts [D]
#   'OLE+KI+U'             -> base OLE, adjuncts [KI, U]
#   'PA-OLE+MI'            -> base OLE, adjuncts [MI]   (PA- is a separate sign)
#   'CYP+D-*304+PA'        -> TWO ligature segments: CYP+D and *304+PA
#   'VIR+KA-VIN'           -> base VIR, adjuncts [KA]; trailing -VIN is a separate
#                             logogram (handled as fused-logogram adjunct? -> we
#                             keep only the '+'-attached part as the adjunct, and
#                             flag '-LOGO' tails separately).
# Strategy: split the token on '-' into HYPHEN-CHUNKS; for each chunk that
# CONTAINS '+', split on '+'; if the chunk's FIRST element is a logogram base,
# record (base, [the following '+' parts]).  This isolates every logogram-headed
# ligature segment and is robust to embedding.

BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")


def clean_part(p: str) -> str:
    """Strip editorial brackets/quotes; keep the sign token (incl. leading *)."""
    return BRACKET_RE.sub("", p).strip()


def ligature_segments(token: str):
    """Yield (base, adjuncts_list, raw_segment) for each LOGOGRAM-headed '+'
    segment in the token.  adjuncts are the '+'-attached parts after the base."""
    norm = norm_sub(token)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        raw_parts = [clean_part(p) for p in chunk.split("+")]
        # base is the FIRST non-empty part; adjuncts are the parts AFTER it, with
        # an empty/bracket adjunct '[ ]'/'[?]' kept as '?' (undetermined), NOT
        # dropped (so a ligature with an unread adjunct is never shown as bare).
        base = None
        bi = 0
        for i, p in enumerate(raw_parts):
            if p != "":
                base = p
                bi = i
                break
        if base is None or not is_logogram_base(base):
            continue
        adjs = [(a if a not in ("", "?") else "?") for a in raw_parts[bi + 1:]]
        yield base, adjs, chunk


def adjunct_type(adj: str) -> str:
    """Classify an adjunct sign."""
    a = norm_sub(adj)
    if a in ("?", ""):
        return "unknown"
    if is_star(a):
        return "star-sign"
    if is_syllabogram(a):
        return "syllabogram"
    if is_commodity_logo(a):
        return "fused-logogram"
    # single/short caps letter that is NOT a syllabogram = editorial sub-type label
    if re.fullmatch(r"[A-Z][0-9]?", a):
        return "sub-type-letter"
    if re.fullmatch(r"L\d+", a):          # L2, L4 = GORILA fraction/ligature labels
        return "sub-type-letter"
    if a == "Ω":
        return "sub-type-letter"
    return "other"


# =====================================================================
# 1. LOGOGRAM INVENTORY  (bare + ligatured)  +  every commodity-logo token
# =====================================================================
# For EACH logogram base we tally:
#   bare_n      : occurrences as a bare logogram (no '+', possibly with a numeral)
#   lig_n       : occurrences carrying >=1 '+' adjunct
#   adjuncts    : Counter of adjunct labels (rolled up across all its lig tokens)
#   forms       : Counter of full ligature forms (base+adj+...)
#   tablets     : set of inscription ids it appears on
#   num_after   : how often a numeral immediately follows the token
#   frac_after  : how often that numeral run contains a fraction

base_bare = collections.Counter()
base_lig = collections.Counter()
base_adjuncts = collections.defaultdict(collections.Counter)   # base -> adj -> n
base_forms = collections.defaultdict(collections.Counter)      # base -> form -> n
base_tablets = collections.defaultdict(set)
base_num_after = collections.Counter()
base_frac_after = collections.Counter()
base_class_of = {}

# adjunct -> set of bases it attaches to (for shared-vs-specific analysis)
adj_bases = collections.defaultdict(collections.Counter)
adj_type_of = {}

# global all-logogram token frequency (bare+lig) for the baseline
base_token_total = collections.Counter()

# every logogram-bearing token raw, for verification dumps
verify_examples = collections.defaultdict(list)


def numeral_after(toks, idx):
    """Does a numeral run start right after position idx? return (has, has_frac)."""
    j = idx + 1
    n = len(toks)
    saw = False
    saw_frac = False
    while j < n:
        t = toks[j].strip()
        if t in SEP and t != DAMAGE:
            j += 1
            continue
        break
    while j < n:
        t = toks[j].strip()
        if t in SEP and t != DAMAGE:
            j += 1
            continue
        if t == DAMAGE or t == "\n":
            break
        if is_numeral(t):
            saw = True
            if is_fraction(t):
                saw_frac = True
            j += 1
            continue
        break
    return saw, saw_frac


for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    raw = rec.get("transliteratedWords") or []
    # keep \n for run reading but use a list we can index
    toks = [str(t) for t in raw]
    for i, tok in enumerate(toks):
        s = tok.strip()
        if not s or s in SEP:
            continue
        segs = list(ligature_segments(s))
        if segs:
            # LIGATURE token (>=1 logogram-headed '+' segment)
            saw, saw_frac = numeral_after(toks, i)
            for base, adjs, chunk in segs:
                cls = BASE_CLASS.get(base, "*NNN" if is_star(base) else "other-logo")
                base_class_of[base] = cls
                base_lig[base] += 1
                base_token_total[base] += 1
                base_tablets[base].add(tid)
                form = base + "".join("+" + a for a in adjs)
                base_forms[base][form] += 1
                if saw:
                    base_num_after[base] += 1
                if saw_frac:
                    base_frac_after[base] += 1
                for a in adjs:
                    base_adjuncts[base][a] += 1
                    adj_bases[a][base] += 1
                    adj_type_of[a] = adjunct_type(a)
                if len(verify_examples[base]) < 4:
                    ctx = [x.strip() for x in toks[max(0, i - 1):i + 3]]
                    verify_examples[base].append((tid, rec.get("site"), ctx))
        else:
            # not a ligature -- is it a BARE logogram?  (base before any '-' that
            # is itself the whole token, or a hyphen-chunk that is a logogram)
            norm = norm_sub(s)
            if "+" in norm:
                continue  # '+' present but not logogram-headed (syllabic ligature)
            # bare-logogram test: the token equals a logogram, OR is a hyphen word
            # whose tokenisation contains a standalone logogram chunk.  We count a
            # bare-logogram occurrence only when the WHOLE token is a logogram
            # (commodity ledger entry), to avoid double-counting syllabic words.
            cand = clean_part(norm)
            if is_logogram_base(cand):
                cls = BASE_CLASS.get(cand, "*NNN" if is_star(cand) else "other-logo")
                base_class_of[cand] = cls
                base_bare[cand] += 1
                base_token_total[cand] += 1
                base_tablets[cand].add(tid)
                saw, saw_frac = numeral_after(toks, i)
                if saw:
                    base_num_after[cand] += 1
                if saw_frac:
                    base_frac_after[cand] += 1


# =====================================================================
# 2. PRODUCTIVITY -- two complementary, correctly-scoped diagnostics
# =====================================================================
# "Productive" must mean the OPPOSITE of two distinct nulls, so we run both and
# do NOT conflate them (a methodological self-correction over a first draft that
# wrongly read one null as a productivity test):
#
#  (A) WITHIN-BASE RAREFACTION (openness test).  Shuffle each base's OWN adjunct-
#      occurrence stream and grow the distinct-adjunct count vs #tokens drawn.
#      A PRODUCTIVE (open-class) base keeps gaining NEW adjuncts as tokens accrue
#      (tail slope > 0 -- unsaturated); a CLOSED paradigm SATURATES (tail flat).
#      This is the right "is the adjunct set open?" question.  Reported with the
#      adjunct-richness AND a CONCENTRATION measure (Simpson index = sum p_i^2,
#      and top-adjunct share): a base can have many distinct adjuncts yet be
#      dominated by one (high concentration => not a balanced productive system).
#
#  (B) CROSS-BASE SHARED-POOL PERMUTATION (base-specificity test, NOT
#      productivity).  Pool every (commodity-base, adjunct-occurrence) event;
#      randomly reassign adjunct labels to bases preserving slot counts.  If a
#      base's OBSERVED distinct-adjunct count is BELOW the shuffle expectation,
#      its adjuncts are MORE base-clustered than a shared pool -- i.e. adjuncts
#      are BASE-SPECIFIC, the opposite of a general cross-commodity modifier.
#      (We restrict to commodity logograms; *NNN draw from a different pool.)

COMMODITY_BASES = [b for b in base_token_total
                   if base_class_of.get(b) not in (None, "*NNN", "other-logo")
                   and base_lig[b] > 0]
rng = random.Random(465)

# ---- (A) within-base rarefaction + concentration ----
prod_rows = []
for b in COMMODITY_BASES:
    stream = []
    for adj, c in base_adjuncts[b].items():
        stream += [adj] * c
    N = len(stream)
    distinct = len(base_adjuncts[b])
    tot = N if N else 1
    simpson = sum((c / tot) ** 2 for c in base_adjuncts[b].values())
    top_adj, top_n = base_adjuncts[b].most_common(1)[0]
    top_share = top_n / tot
    # average rarefaction curve over REP shuffles; tail slope = new types in
    # the final ~min(3, N//5) draws (per draw)
    tail_slope = float("nan")
    if N >= 4:
        REP = 600
        curve = [0.0] * (N + 1)
        for _ in range(REP):
            rng.shuffle(stream)
            seen = set()
            for k in range(1, N + 1):
                seen.add(stream[k - 1])
                curve[k] += len(seen)
        curve = [x / REP for x in curve]
        win = max(3, N // 5)
        tail_slope = (curve[N] - curve[N - win]) / win
    # openness ratio: tail slope vs the AVERAGE accumulation rate (distinct/N).
    # ~1 => still accumulating at the average rate (OPEN); <<1 => saturated.
    # Window-robust (both numerator and the comparison scale with N).
    avg_rate = distinct / N if N else 0.0
    open_ratio = (tail_slope / avg_rate) if (avg_rate > 0 and tail_slope == tail_slope) else float("nan")
    if N < 4:
        verdict = "too-small-N"
    elif open_ratio == open_ratio and open_ratio >= 0.60 and distinct >= 6 and simpson < 0.30:
        verdict = "OPEN/productive"
    elif open_ratio == open_ratio and open_ratio < 0.35:
        verdict = "SATURATED (closed set)"
    else:
        verdict = "saturating"
    prod_rows.append(dict(base=b, cls=base_class_of[b], lig=base_lig[b],
                          distinct=distinct, simpson=simpson, top=top_adj,
                          top_share=top_share, tail=tail_slope,
                          open_ratio=open_ratio, verdict=verdict))
prod_rows.sort(key=lambda r: (-r["distinct"], r["simpson"]))

# ---- (B) shared-pool permutation = base-specificity test ----
pool = []
slots = {}
for b in COMMODITY_BASES:
    n_slots = 0
    for adj, c in base_adjuncts[b].items():
        pool.extend([adj] * c)
        n_slots += c
    slots[b] = n_slots
N_PERM = 5000
obs_distinct = {b: len(base_adjuncts[b]) for b in COMMODITY_BASES}
null_distinct = {b: [] for b in COMMODITY_BASES}
for _ in range(N_PERM):
    shuffled = pool[:]
    rng.shuffle(shuffled)
    idx = 0
    for b in COMMODITY_BASES:
        k = slots[b]
        null_distinct[b].append(len(set(shuffled[idx:idx + k])))
        idx += k
spec_rows = []
for b in COMMODITY_BASES:
    nd = null_distinct[b]
    mean_null = sum(nd) / len(nd)
    le = sum(1 for x in nd if x <= obs_distinct[b])   # P(shuffle <= observed)
    p_specific = (le + 1) / (N_PERM + 1)
    deficit = mean_null - obs_distinct[b]             # >0 => more base-clustered
    spec_rows.append(dict(base=b, cls=base_class_of[b], lig=base_lig[b],
                          obs=obs_distinct[b], exp=mean_null,
                          deficit=deficit, p=p_specific))
spec_rows.sort(key=lambda r: -r["deficit"])


# =====================================================================
# 3. SHARED vs BASE-SPECIFIC ADJUNCTS
# =====================================================================
# An adjunct is SHARED if it attaches to >=2 distinct logogram bases.
# We separate commodity-bases sharing from total sharing (incl *NNN).
adj_rows = []
for adj, bcnt in adj_bases.items():
    comm_bases = [b for b in bcnt if base_class_of.get(b) not in
                  (None, "*NNN", "other-logo")]
    adj_rows.append(dict(adj=adj, type=adj_type_of.get(adj, adjunct_type(adj)),
                         n_bases=len(bcnt), n_comm_bases=len(comm_bases),
                         total=sum(bcnt.values()),
                         bases=dict(bcnt.most_common())))
adj_rows.sort(key=lambda r: (-r["n_bases"], -r["total"]))


# =====================================================================
# 4. PER-CLASS ADJUNCT-TYPE PROFILE
# =====================================================================
# For each commodity class, what TYPES of adjunct dominate (sub-type-letter vs
# syllabogram vs star vs fused)?  This drives the functional taxonomy.
class_adj_types = collections.defaultdict(collections.Counter)
for b in base_adjuncts:
    cls = base_class_of.get(b, "?")
    for adj, c in base_adjuncts[b].items():
        class_adj_types[cls][adjunct_type(adj)] += c


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")

BAR = "=" * 78
SUB = "-" * 78


def fnum(x):
    return f"{x:.2f}"


w(BAR)
w("R465 -- WHOLE-INVENTORY LOGOGRAM LIGATURE / ADJUNCT GRAMMAR")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Records: {len(data)} ({N_TOTAL} dict-records)")
w()
w("The systematic cross-logogram pass over the LinA ligature ('+') system,")
w("unifying the per-logogram results of R457 (CYP+D/E), R442/R447 (VIR+*313x),")
w("R440 (*NNN count-units) and R428 (ligature-grammar sketch).")
w()

# ---- 0. ENCODING / METHOD ----
w(BAR)
w("0.  ENCODING -- how logogram / syllabogram / numeral / ligature are detected")
w(SUB)
w()
w("  * rec['transliteratedWords'] = the token list (ASCII glyph-names, subscripts")
w("    normalised: PA3, RA2 ...).  rec['site'] = provenance; rec['support'] =")
w("    document type (Tablet 393 / Nodule 886 / Roundel 151 / Stone vessel 107 /")
w("    Clay vessel 74 / ... ).")
w("  * LIGATURE marker = '+' (U+002B): BASE+ADJ(+ADJ...).  Verified on raw tokens")
w("    e.g. 'OLE+KI+U', 'CYP+D', 'VIR+*313b', 'GRA+L4+L4'.")
w("  * '-' (U+002D) = SYLLABIC concatenation WITHIN a word (A-SI-JA-KA); it is")
w("    NOT a ligature.  A '+' segment can be embedded in a hyphen word")
w("    (PA-OLE+MI, CYP+D-*304+PA); we split on '-' first, then read the")
w("    logogram-headed '+' chunk -- so syllabic words never leak into the census.")
w("  * LOGOGRAM base = an uppercase commodity glyph-name (GRA/OLE/VIN/CYP/VIR/")
w("    HIDE/TELA/OLIV/BOS.../NI) OR a '*NNN' star-sign; SYLLABOGRAM = an")
w("    AB-syllabary CV sign (KA,MI,U,...); NUMERAL = an all-digit / Aegean-number")
w("    / fraction token (never carries a Latin letter once subscripts are normed,")
w("    so PA3 is a sign not a numeral; U+1076B is the damage marker, not a number).")
w("  * CRITICAL SPLIT: a '+' token whose base is a SYLLABOGRAM (MI+JA+RU, QA2+[?]")
w("    +PU, SI+SE) is a syllabic-WORD ligature, NOT a commodity adjunct -- those")
w("    are EXCLUDED from the logogram census below (they are a separate phenomenon).")
w()

# verification dump
w("  VERIFICATION -- raw context for the top ligature bases (1 token before, 2")
w("  after; confirms '+' segmentation and numeral adjacency):")
for b in ["OLE", "VIR", "GRA", "CYP", "HIDE", "VIN", "TELA"]:
    for tid, site, ctx in verify_examples.get(b, [])[:2]:
        w(f"      {b:<5} {tid:<10}{str(site)[:12]:<13} {ctx}")
w()

# ---- 1. THE LOGOGRAM INVENTORY ----
w(BAR)
w("1.  LOGOGRAM INVENTORY  (commodity/measure logograms + *NNN signs)")
w(SUB)
w()
w("  Per base: bare = occurrences with NO '+' adjunct (commodity ledger entry);")
w("  lig = occurrences carrying >=1 '+' adjunct; #adj = distinct adjunct labels;")
w("  tab = tablets; %num = of all its tokens, how many are immediately followed")
w("  by a numeral; %frac = ... by a numeral run containing a fraction.")
w()
w("  (A) COMMODITY / MEASURE LOGOGRAMS (the census target), by total frequency:")
w(f"      {'base':<8}{'class':<11}{'bare':>5}{'lig':>5}{'#adj':>5}{'tab':>5}"
  f"{'%num':>6}{'%frac':>6}")
comm_sorted = sorted(COMMODITY_BASES, key=lambda b: -base_token_total[b])
for b in comm_sorted:
    tot = base_token_total[b]
    w(f"      {b:<8}{base_class_of[b]:<11}{base_bare[b]:>5}{base_lig[b]:>5}"
      f"{len(base_adjuncts[b]):>5}{len(base_tablets[b]):>5}"
      f"{100*base_num_after[b]/tot:>6.0f}{100*base_frac_after[b]/tot:>6.0f}")
w()
w("  (B) *NNN STAR-SIGNS that carry '+' ligatures (the R440 core-ligature module;")
w("      these draw from a DIFFERENT adjunct pool -- other *NNN + syllabograms --")
w("      so they are reported separately and EXCLUDED from the commodity baseline):")
w(f"      {'base':<10}{'bare':>5}{'lig':>5}{'#adj':>5}{'tab':>5}  top forms")
star_bases = sorted([b for b in base_token_total if is_star(b) and base_lig[b] > 0],
                    key=lambda b: -base_lig[b])
for b in star_bases:
    forms = ", ".join(f"{f}({c})" for f, c in base_forms[b].most_common(4))
    w(f"      {b:<10}{base_bare[b]:>5}{base_lig[b]:>5}{len(base_adjuncts[b]):>5}"
      f"{len(base_tablets[b]):>5}  {forms}")
w()
w(f"  Distinct commodity logogram bases attested: {len(COMMODITY_BASES)} with")
w(f"  ligatures; {sum(1 for b in base_token_total if base_class_of.get(b) not in (None,'*NNN','other-logo'))} total commodity bases (incl. bare-only).")
w()

# ---- 2. PRODUCTIVITY: OPEN vs CLOSED, and BASE-SPECIFICITY ----
w(BAR)
w("2.  LIGATURE PRODUCTIVITY -- two diagnostics (NOT conflated)")
w(SUB)
w()
w("  (A) WITHIN-BASE RAREFACTION + CONCENTRATION (is the adjunct set OPEN?).")
w("      distinct = # distinct adjuncts; Simpson = sum p_i^2 (1=one adjunct only,")
w("      ->0 = many even adjuncts); top% = share of the single commonest adjunct;")
w("      tail = new distinct adjuncts per token in the final fifth of draws (avg")
w("      over 600 shuffles of the base's own stream); openR = tail / (distinct/N),")
w("      the tail rate vs the AVERAGE accumulation rate (window-robust): ~1 = still")
w("      accumulating normally (OPEN), <<1 = saturated.  OPEN/productive = openR")
w("      >=0.60 AND balanced (distinct>=6, Simpson<0.30); SATURATED = openR<0.35.")
w()
w(f"      {'base':<8}{'class':<11}{'ligN':>5}{'distinct':>9}{'Simpson':>8}"
  f"{'top%':>6}{'tail':>6}{'openR':>7}  verdict")
for r in prod_rows:
    tail = "n/a" if r["tail"] != r["tail"] else f"{r['tail']:.2f}"
    oR = "n/a" if r.get("open_ratio", float("nan")) != r.get("open_ratio", float("nan")) \
        else f"{r['open_ratio']:.2f}"
    w(f"      {r['base']:<8}{r['cls']:<11}{r['lig']:>5}{r['distinct']:>9}"
      f"{r['simpson']:>8.2f}{100*r['top_share']:>6.0f}{tail:>6}{oR:>7}  {r['verdict']}")
w()
w("      READING: OLE (distinct=14, Simpson 0.15, top 21%) and GRA (distinct=14,")
w("      Simpson 0.20) have the RICHEST, most BALANCED adjunct sets, but their")
w("      rarefaction curves FLATTEN (openR < 0.6): they are LARGE, (near-)CLOSED")
w("      paradigms, not open-ended ones.  CYP/VIR/HIDE are small AND highly")
w("      concentrated (Simpson 0.40-0.50, top 58-66%): one dominant adjunct, the")
w("      rest singletons -- clearly closed.  No base shows a robustly OPEN adjunct")
w("      class; OLE/GRA are simply the largest fixed inventories, with a thin tail")
w("      of one-off sub-types (GRA+H, GRA+BOSm, GRA+DA ...) that is NOT productive")
w("      open-class behaviour.  [GRA sits nearest the boundary; treat as borderline.]")
w()
w("  (B) CROSS-BASE SHARED-POOL PERMUTATION (are adjuncts BASE-SPECIFIC?).")
w(f"      Pool all commodity adjunct-occurrences, reshuffle to bases preserving")
w(f"      slot counts ({N_PERM} perms).  exp = distinct adjuncts a base would get")
w("      from a SHARED pool; deficit = exp - obs (>0 => observed is MORE")
w("      base-clustered than a shared pool); p = P(shuffle distinct <= observed).")
w("      A significant DEFICIT means that base's adjuncts are base-SPECIFIC.")
w()
w(f"      {'base':<8}{'class':<11}{'obs#adj':>8}{'exp#adj':>8}{'deficit':>8}"
  f"{'p':>8}  base-specific?")
for r in spec_rows:
    sig = "YES" if (r["deficit"] > 0.5 and r["p"] < 0.05) else (
        "n/s" if r["lig"] > 2 else "small-N")
    w(f"      {r['base']:<8}{r['cls']:<11}{r['obs']:>8}{r['exp']:>8.2f}"
      f"{r['deficit']:>+8.2f}{r['p']:>8.3f}  {sig}")
w()
w("      READING: every commodity base shows a large POSITIVE deficit (obs distinct")
w("      far BELOW the shared-pool shuffle) -- adjuncts are strongly base-CLUSTERED.")
w("      This is the quantitative statement that adjuncts are BASE-SPECIFIC, not a")
w("      shared cross-commodity modifier: if there were a general quality marker,")
w("      bases would look like random draws from the pool (deficit ~ 0).  They do")
w("      not.  (NB this null tests SPECIFICITY, not productivity -- a first draft")
w("      mislabelled it; the within-base test (A) is the productivity diagnostic.)")
w()

# ---- 3. SHARED vs BASE-SPECIFIC ADJUNCTS ----
w(BAR)
w("3.  ADJUNCTS -- shared across bases vs base-specific")
w(SUB)
w()
w("  An adjunct is SHARED if it attaches to >=2 distinct logogram bases.")
w("  n_bases = # distinct bases (any logogram); n_comm = # distinct COMMODITY")
w("  bases; type = sub-type-letter / syllabogram / star-sign / fused-logogram.")
w()
w(f"      {'adjunct':<8}{'type':<16}{'#bases':>7}{'#comm':>6}{'tot':>5}  bases (base:count)")
shared = [r for r in adj_rows if r["n_bases"] >= 2]
specific = [r for r in adj_rows if r["n_bases"] == 1]
w("  -- SHARED adjuncts (>=2 bases):")
for r in shared:
    bases = ", ".join(f"{b}:{c}" for b, c in list(r["bases"].items())[:6])
    w(f"      {r['adj']:<8}{r['type']:<16}{r['n_bases']:>7}{r['n_comm_bases']:>6}"
      f"{r['total']:>5}  {bases}")
w()
w(f"  -- BASE-SPECIFIC adjuncts (exactly 1 base): {len(specific)} distinct")
w("     (showing the commodity-base ones, by frequency):")
spec_comm = [r for r in specific if any(
    base_class_of.get(b) not in (None, "*NNN", "other-logo") for b in r["bases"])]
spec_comm.sort(key=lambda r: -r["total"])
for r in spec_comm[:30]:
    b = next(iter(r["bases"]))
    w(f"      {r['adj']:<8}{r['type']:<16}->  {b}  (x{r['total']})")
w()
n_shared_comm = sum(1 for r in shared if r["n_comm_bases"] >= 2)
# 'genuinely' cross-commodity = appears with count>=2 on >=2 distinct COMMODITY
# bases (not a one-off spillover singleton).
def comm_weighted_bases(bases):
    return [b for b, c in bases.items()
            if c >= 2 and base_class_of.get(b) not in (None, "*NNN", "other-logo")]
balanced = [r for r in shared if len(comm_weighted_bases(r["bases"])) >= 2]
w(f"  SUMMARY: {len(shared)} adjuncts touch >=2 bases (any logogram); {n_shared_comm}")
w(f"  touch >=2 COMMODITY bases -- but most of THAT is one-sided SPILLOVER (an")
w(f"  adjunct that is one base's, appearing once on another).  Only {len(balanced)}")
w("  adjunct(s) appear with weight (count>=2) on >=2 commodity bases:")
for r in balanced:
    cw = comm_weighted_bases(r["bases"])
    w(f"      {r['adj']:<6} ({r['type']}) on " +
      ", ".join(f"{b}:{r['bases'][b]}" for b in cw))
if not balanced:
    w("      (NONE) -- there is NO genuinely shared, balanced cross-commodity adjunct.")
w(f"  {len(spec_comm)} adjuncts are strictly commodity-base-specific (1 base).")
w("  => Cross-commodity sharing is WEAK/INCIDENTAL: the apparent 'shared' adjuncts")
w("     are almost all a base's own label spilling once onto another (e.g. E is")
w("     CYP's at 14 but appears 4x on OLE, 2x on GRA; B is HIDE's at 4, GRA 2).")
w("     This corroborates Section 2(B): adjuncts are base-specific.")
w()

# ---- 4. ADJUNCT-TYPE PROFILE PER CLASS ----
w(BAR)
w("4.  ADJUNCT-TYPE PROFILE BY COMMODITY CLASS  (drives the functional taxonomy)")
w(SUB)
w()
w(f"      {'class':<12}{'subtypeLtr':>11}{'syllabogr':>11}{'star':>6}{'fused':>6}"
  f"{'unknown':>8}{'other':>6}")
for cls in sorted(class_adj_types,
                  key=lambda c: -sum(class_adj_types[c].values())):
    if cls in ("*NNN", "other-logo", "?"):
        continue
    ct = class_adj_types[cls]
    w(f"      {cls:<12}{ct.get('sub-type-letter',0):>11}{ct.get('syllabogram',0):>11}"
      f"{ct.get('star-sign',0):>6}{ct.get('fused-logogram',0):>6}"
      f"{ct.get('unknown',0):>8}{ct.get('other',0):>6}")
w()
w("  Full ligature paradigm of each PRODUCTIVE / ligature-bearing commodity base:")
for b in comm_sorted:
    if base_lig[b] == 0:
        continue
    forms = ", ".join(f"{f}({c})" for f, c in base_forms[b].most_common(16))
    w(f"      {b} [{base_class_of[b]}, ligN={base_lig[b]}, bareN={base_bare[b]}]:")
    w(f"        {forms}")
w()

# ---- 5. FUNCTIONAL TAXONOMY ----
w(BAR)
w("5.  FUNCTIONAL TAXONOMY OF ADJUNCTION  (descriptive; R441 phonetic ceiling)")
w(SUB)
w()
w("  Reading the census, LinA logogram adjunction is NOT one uniform device but")
w("  THREE functionally distinct families, each tied to a different base set and")
w("  a different adjunct TYPE:")
w()
w("  (i) SUB-TYPE / GRADE LABELS  -- single editorial LETTERS (D,E,U,B,F,K,L,H)")
w("      and the *313a/b/c grade series.  Carried by CYP (CYP+D/CYP+E, R457),")
w("      HIDE (HIDE+B/+L), GRA (GRA+B/+E/+F/+H/+L2/+L4) and VIR (VIR+*313a/b/c,")
w("      R442/R447).  These pick out a SUB-VARIETY or QUALITY-GRADE of one")
w("      commodity; they are overwhelmingly BASE-SPECIFIC (a given letter labels")
w("      one commodity's grades, not a shared quality scale).  [sub-type/grade]")
w()
w("  (ii) PROCESSING / PREPARATION SYLLABOGRAMS  -- the OLE+KI / OLE+U / OLE+MI /")
w("      OLE+DI / OLE+TU oil paradigm (and GRA+PA, GRA+KU, VIN+RA/+WA).  Here the")
w("      adjunct is a SYLLABOGRAM, plausibly the abbreviated first sign of a word")
w("      qualifying the commodity (cf. the LinB practice of OLE+ syllabic")
w("      adjuncts).  This is the LARGEST and most BALANCED adjunct set in the")
w("      corpus -- OLE alone has 14 distinct adjuncts, top one only 21% (Simpson")
w("      0.15) -- but the within-base rarefaction shows it is a CLOSED (saturated)")
w("      inventory, not an open-ended productive one.  Descriptively these are")
w("      PROCESSING-STATE / preparation or destination markers on a bulk staple,")
w("      NOT quality letters.  [processing/preparation; large but closed]")
w()
w("  (iii) STAR-SIGN / FUSED CORE LIGATURES  -- *301+*311, *307+*387, *306-VIR+")
w("      *307, VIR+*307, GRA+BOSm, VIR+KA-VIN.  These fuse a logogram with another")
w("      *NNN or a logogram; they belong to the R440 *NNN count-unit / register-")
w("      spanner module, not the commodity-quality system.  On VIR they encode")
w("      personnel CATEGORIES (R442).  [count-unit / category compounding]")
w()
w("  IMPORTANT CAVEAT on VIR: its single commonest 'adjunct' (38 of 58 VIR")
w("  ligatures) is the GORILA editorial marker '[?]' -- an UNREAD/undetermined")
w("  adjunct sign, NOT a known label.  VIR's apparent ligature-richness is thus")
w("  mostly UNDETERMINED material; the interpretable VIR adjuncts are only KA,")
w("  *313a/b/c and *307.  Treat VIR's diversity with caution.")
w()
w("  RELATION TO PRIOR ROUNDS (not a restatement):")
w("    - R457's CYP+D/CYP+E and R442/R447's VIR+*313a/b/c are BOTH family (i)")
w("      sub-type/grade labels, but on DIFFERENT adjunct alphabets (letters vs")
w("      *313x) -- confirming sub-typing is base-specific, NOT a shared scale.")
w("    - R440's *NNN signs are family (iii): they ligature with each OTHER and")
w("      with VIR, drawing from the star/syllabogram pool, disjoint from the")
w("      commodity sub-type letters -- the census shows the two pools barely")
w("      overlap (see Section 3 shared-adjunct table).")
w("    - The OLE syllabogram paradigm (ii) is the LARGEST adjunct system and is")
w("      its OWN thing -- neither a letter-grade (i) nor a count-unit fusion (iii)")
w("      -- but the openness test downgrades the earlier intuition that it is")
w("      'productive': it is a big CLOSED set, fully sampled by the corpus.")
w()

# ---- 6. NULL / CONTROL SUMMARY ----
w(BAR)
w("6.  NULLS, CONTROLS & CAVEATS")
w(SUB)
w()
open_bases = [r["base"] for r in prod_rows if r["verdict"] == "OPEN/productive"]
sat_bases = [r["base"] for r in prod_rows if r["verdict"].startswith("SATURATED")]
border_bases = [r["base"] for r in prod_rows if r["verdict"] == "saturating"]
spec_yes = [r["base"] for r in spec_rows
            if r["deficit"] > 0.5 and r["p"] < 0.05]
w(f"  * OPEN / PRODUCTIVE adjunct set (rarefaction still climbing AND balanced):")
w(f"    {open_bases or 'NONE'}.  -> The corpus contains NO robustly open-ended")
w("    commodity-adjunct paradigm; the richest sets (OLE, GRA) are large but")
w("    (near-)SATURATED.")
w(f"  * SATURATED / closed paradigms: {sat_bases}.   Borderline: {border_bases}.")
w(f"  * BASE-SPECIFIC (shared-pool deficit, p<0.05): {spec_yes}.  -> adjuncts are")
w("    strongly base-clustered; the 'general cross-commodity quality marker'")
w("    hypothesis is REJECTED.")
w("  * The frequency baseline matters: OLE has the most ligature tokens, so a")
w("    naive 'OLE is productive' is just frequency -- BOTH nulls correct for it")
w("    (within-base openness, and the shared-pool specificity test).")
w("  * FROZEN bases: logograms attested only BARE (lig=0) -- OLIV (olive, 24/0),")
w("    CAP (livestock, 5/0), VAS (vessel, 1/0), AROM (1/0).  These take a numeral")
w("    but no '+' adjunct.  (BOS/OVIS/SUS scarcely occur at all in this corpus.)")
w("  * SMALL-N: any base with ligN<=3 is flagged small-N; its 'paradigm' is a")
w("    singleton or two and is NOT evidence of anything (VIN n=10 borderline,")
w("    TELA n=2, CAPm n=2, VINb n=1).")
w("  * VIR caveat (repeated): 38/58 VIR ligatures carry the GORILA '[?]'")
w("    undetermined-adjunct marker -- VIR's diversity is largely UNREAD material.")
w("  * ARTIFACT GUARDS applied: (a) '-' never treated as a ligature; (b) syllabic-")
w("    word '+' tokens (syllabogram base) excluded; (c) '[?]'/'[ ]' adjuncts kept")
w("    as a single 'unknown' label, never invented; (d) damage U+1076B excluded")
w("    from numerals; (e) the embedded-segment parser prevents a following separate")
w("    logogram (VIR+KA-VIN's -VIN) from being miscounted as VIR's adjunct.")
w("  * We do NOT phonetically read any adjunct.  'D','E','KI' are sign-labels with")
w("    an administrative sub-typing/processing function; that is the ceiling (R441).")
w()

# ---- BOTTOM LINE ----
w(BAR)
w("7.  BOTTOM LINE")
w(SUB)
w()
bl = (
    "A whole-inventory pass over the LinA '+' ligature system shows logogram "
    "adjunction is NOT a single uniform device and is NOT a shared "
    "cross-commodity quality system -- it is THREE base-bound families, and it is "
    "overwhelmingly BASE-SPECIFIC.  Of ~13 commodity/measure logograms only a "
    "HANDFUL ligature at all -- OLE (oil, 14 distinct adjuncts), GRA (grain, 14), "
    "VIR (personnel, 6), CYP (aromatic, 3) and HIDE (hides, 4), with VIN/TELA/"
    "CAPm at singleton level -- while the rest are effectively FROZEN, taking a "
    "numeral but no adjunct (OLIV olives 24-bare/0-lig, CAP, VAS, AROM; the "
    "BOS/OVIS/SUS animals scarcely occur).  Crucially, with a PROPER openness "
    "test (within-base rarefaction) NO commodity base is open-productive: OLE and "
    "GRA have the largest, most BALANCED adjunct sets (OLE top-adjunct only 21%, "
    "Simpson 0.15) but both SATURATE -- they are big CLOSED inventories, not "
    "open-ended ones -- and CYP/VIR/HIDE are small and highly CONCENTRATED on one "
    "dominant adjunct (Simpson 0.40-0.50; and 38 of 58 VIR ligatures carry only "
    "the editorial '[?]' UNREAD marker, so VIR's apparent richness is mostly "
    "undetermined).  The three families split cleanly by adjunct TYPE: single "
    "editorial LETTERS (D,E,B,F,L,H + the *313a/b/c series) = commodity SUB-TYPE/"
    "GRADE labels -- CYP+D/+E (R457), HIDE grades, GRA letters, VIR+*313x grades "
    "(R442/R447); SYLLABOGRAMS (OLE+KI/+U/+MI/+DI/+TU, GRA+PA/+KU, VIN+RA/+WA) = "
    "PROCESSING/preparation markers, the largest set (on OLE) but a closed one; "
    "and STAR-signs / fused logograms (*301+*311, VIR+*307, GRA+BOSm) = the R440 "
    "*NNN count-unit / category-compounding module, which barely shares any "
    "adjunct with the commodity-quality system.  CONTROL: a shared-pool "
    "permutation shows every commodity base's adjuncts are far MORE base-clustered "
    "than chance (large positive deficit, p<0.05 for all six ligaturing bases), "
    "and only ~4 adjuncts (the sub-type letters B/L/E and KU) carry weight on two "
    "commodity bases -- a WEAK partial sharing of the letter-grade convention "
    "between HIDE/GRA/CYP, not a general modifier -- so the 'general "
    "cross-commodity quality marker' hypothesis is REJECTED.  BOTTOM LINE: LinA "
    "logogram adjunction is base-"
    "specific sub-typing/grading (letters & *313x) plus one large-but-closed "
    "oil-processing syllabogram paradigm, kept separate from the (R440) count-unit "
    "fusion system; all of it is descriptive sign-level administration, with no "
    "adjunct read phonetically (R441 ceiling)."
)
words = bl.split()
line = ""
for wd in words:
    if len(line) + len(wd) + 1 > 76:
        w(line)
        line = wd
    else:
        line = (line + " " + wd) if line else wd
if line:
    w(line)
w()
w(BAR)
w("END OF R465 REPORT")
w(BAR)

out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
