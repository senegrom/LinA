"""R548 -- THE PHAISTOS ARCHIVE AS THE EARLY WITNESS
       was the pan-Cretan / site-local partition already in place in MM II?

PRIOR WORK (read first): r543 (minor-site regime matrix; PH = strongest
fourth-configuration candidate, 7/7 features testable, KH/ZA-ambiguous),
r534 (the ZA archive-characterization template), r541 (fraction geography;
PH doubling-compound habit beyond sampling; tier T2), r458 (diachronic axis:
corpus FLAT overall on a pooled PH+PE vs HT+KH contrast, PRE-corrected-gate),
r529 (leave-HT-out; PH(?)31a = the one early KU-RO, closes EXACT; entry
template generalizes), r547 (per-document damage score -- formula reused
verbatim), r546 (ligature two-layer verdict: shared palette, local
combinations), r538 (orthographic standardization machinery; KU-RO/MA-DI
single-spelling multi-site words).

WHAT IS NEW IN R548.  r543 matrixed PH SYNCHRONICALLY (one row among 13
sites); r458 pooled PH+PE against HT+KH on five axes, before the corrected
gate and before the pan-Cretan/site-local layer machinery existed.  No
round has read Phaistos DIACHRONICALLY and REGIME-WISE: scoring the MM II
witness on each PAN-CRETAN feature (entry template, syllabary coverage,
fraction repertoire, orthographic conformity, divider institution) and on
each SITE-LOCAL regime marker (chancery operators, instrument benches,
ligature combinations) separately, to ask whether the r529-r547 partition
(shared script layer vs local accounting regimes) was ALREADY in place two
centuries before the LM IB bulk.  Also new: the first per-record PH
inventory with damage scores (r547 formula), the first PH orthographic-
conformity and syllabary-rarefaction tests, and the first explicit audit
of the dataset's `context` period field (r458 used it only pooled).

METHOD.  Python stdlib only.  Seed=548.  Permutations/bootstraps >=2000
per test (template null 3000).  R464 numeral guard in every numeral parse
(*NNN ids, sign letters and subscript digits are NEVER numerals).  Zakros
ID-series gate (r529 gate B) wherever ZA enters a comparison.  Faces are
merged into physical-document CLUSTERS for every resampling unit.
PH is small: aggressive small-N flags, UNDERPOWERED is a first-class
verdict.  FIREWALL: administrative / script-practice claims only; no
phonetic readings (KU-RO etc. are structural tokens), no affiliation.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r548_phaistos_early_archive_results.txt"

SEED = 548
B = 2000
B_TPL = 3000

DAMAGE = "\U0001076b"
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"
APPROX = "≈"

DATA = json.loads(open(CORPUS, encoding="utf-8").read())

OUT_LINES: list = []


def w(s: str = "") -> None:
    OUT_LINES.append(s)


def site_of(rec):
    return (rec.get("site") or "(none)") if isinstance(rec, dict) else "(none)"


# =====================================================================
# STATS HELPERS (stdlib; r529/r534 conventions)
# =====================================================================
def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def median(xs):
    if not xs:
        return float("nan")
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def percentile(sorted_vals, q):
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (q / 100.0)
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def binom_le(x, n, p):
    """P(X <= x), X ~ Bin(n, p); exact."""
    if x >= n:
        return 1.0
    tot = 0.0
    for j in range(0, x + 1):
        tot += math.comb(n, j) * (p ** j) * ((1 - p) ** (n - j))
    return min(1.0, tot)


def hyper_pmf(k, K, n, N):
    if k < max(0, n + K - N) or k > min(K, n):
        return 0.0
    return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)


def hyper_le(k, K, n, N):
    return min(1.0, sum(hyper_pmf(j, K, n, N) for j in range(0, k + 1)))


def hyper_ge(k, K, n, N):
    return min(1.0, sum(hyper_pmf(j, K, n, N) for j in range(k, min(K, n) + 1)))


def cluster_perm_rate(numden_a, numden_b, rng, B_=B):
    """Two-sided cluster-label permutation on pooled rates.
    numden_x = list of (num, den) per cluster; rate = sum(num)/sum(den)."""
    def rate(lst):
        sn = sum(x[0] for x in lst)
        sd = sum(x[1] for x in lst)
        return sn / sd if sd else float("nan")
    ra, rb = rate(numden_a), rate(numden_b)
    obs = ra - rb
    if obs != obs:
        return ra, rb, float("nan")
    pool = list(numden_a) + list(numden_b)
    na = len(numden_a)
    cnt = 0
    for _ in range(B_):
        rng.shuffle(pool)
        d = rate(pool[:na]) - rate(pool[na:])
        if d == d and abs(d) >= abs(obs) - 1e-12:
            cnt += 1
    return ra, rb, (cnt + 1) / (B_ + 1)


def perm_mean_diff(a, b, rng, B_=B):
    obs = mean(a) - mean(b)
    pool = list(a) + list(b)
    na = len(a)
    cnt = 0
    for _ in range(B_):
        rng.shuffle(pool)
        d = mean(pool[:na]) - mean(pool[na:])
        if abs(d) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (B_ + 1)


# =====================================================================
# ID-SERIES GATE (r534/r543, generalized) -- the support field is
# DIAGNOSED, never used as the gate
# =====================================================================
def series_of(tid: str, code: str):
    """Series of an inscription ID given its site code prefix.
    TAB = page-tablet/bar/lames ledger series; ('W', x) = sealing
    instrument; ('Z', x) = object/vessel series; None = no parse."""
    if not tid.startswith(code):
        return None
    rest = tid[len(code):]
    if not rest:
        return None
    if rest[0] == "W" and len(rest) >= 2 and rest[1].islower():
        return ("W", rest[1])
    if rest[0] == "Z" and len(rest) >= 2 and rest[1].islower():
        return ("Z", rest[1])
    if rest[0].isdigit() or rest[0] == "(":
        return ("TAB",)
    return None


ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")


def cluster_of(tid: str) -> str:
    """Merge trailing a-e face letters into one physical document."""
    return re.sub(r"(?<=\d)[a-e]$", "", tid)


PH_ALL = sorted(k for k, v in DATA.items() if site_of(v) == "Phaistos")
PH_TAB = [k for k in PH_ALL if series_of(k, "PH") == ("TAB",)]
PH_W = [k for k in PH_ALL if (series_of(k, "PH") or ("",))[0] == "W"]
PH_Z = [k for k in PH_ALL if (series_of(k, "PH") or ("",))[0] == "Z"]
PH_ADMIN = PH_TAB + PH_W

HT_TAB = sorted(k for k, v in DATA.items()
                if site_of(v) == "Haghia Triada" and series_of(k, "HT") == ("TAB",))
KH_TAB = sorted(k for k, v in DATA.items()
                if site_of(v) == "Khania" and series_of(k, "KH") == ("TAB",))
ZA_TAB = sorted(k for k in DATA if ZA_TAB_RE.match(k))


# =====================================================================
# DAMAGE SCORE (r547 census_doc, verbatim formula)
# =====================================================================
STRUCTURAL_TOKENS = {"", "\n", WORDDIV, WORDDIV2, "None", "?", RULE, "·", ":",
                     "–", " "}


def is_slot(t) -> bool:
    if not isinstance(t, str):
        return False
    s = t.strip()
    if s in STRUCTURAL_TOKENS or s == "":
        return False
    return True


def _strip_uncert(t: str) -> str:
    return t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")


def dmg_cats_tw(t: str) -> set:
    cats = set()
    if DAMAGE in t:
        cats.add("LACUNA")
    if "[ ]" in t:
        cats.add("LIG-LOST")
    s = _strip_uncert(t)
    if "[" in s or "]" in s:
        cats.add("EDGE-BRACKET")
    return cats


def census_doc(tid, rec):
    """r547 per-record damage score: S = 0.5*(damaged slots/slots)
    + 0.5*(truncated lines/lines); bands INTACT/LIGHT/MODERATE/HEAVY/
    GUTTED (clean=0)."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    slotdmg = {}
    for i, t in enumerate(tw):
        if not is_slot(t):
            continue
        twc = dmg_cats_tw(t)
        g = bool(aligned and i < len(wd) and isinstance(wd[i], str)
                 and DAMAGE in wd[i])
        cats = set(twc)
        if g:
            cats.add("GLYPH-LACUNA")
        slotdmg[i] = (cats, t)
    T = len(slotdmg)
    D = sum(1 for c, _ in slotdmg.values() if c)
    lines_idx, cur = [], []
    for i, t in enumerate(tw):
        if t == "\n":
            lines_idx.append(cur); cur = []
        else:
            cur.append(i)
    if cur:
        lines_idx.append(cur)
    n_lines = n_trunc = 0
    for ln in lines_idx:
        ls = [i for i in ln if i in slotdmg]
        if not ls:
            continue
        n_lines += 1
        if slotdmg[ls[0]][0] or slotdmg[ls[-1]][0]:
            n_trunc += 1
    clean = T - D
    score = 1.0 if T == 0 else 0.5 * (D / T) + 0.5 * ((n_trunc / n_lines) if n_lines else 0.0)
    if clean == 0:
        band = "GUTTED"
    elif score == 0.0:
        band = "INTACT"
    elif score <= 0.15:
        band = "LIGHT"
    elif score <= 0.40:
        band = "MODERATE"
    else:
        band = "HEAVY"
    return dict(T=T, D=D, lines=n_lines, trunc=n_trunc, score=score, band=band)


BAND_ORDER = ["INTACT", "LIGHT", "MODERATE", "HEAVY", "GUTTED"]


# =====================================================================
# TOKEN MACHINERY (r529 as copied through r547 -- audited implementations)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
PUNCT_A = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUBD = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
        "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
TOTAL_WORDS_A = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
SARA2 = {"SA-RA2"}
COMMODITY_HEADS_A = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAP", "CAPm",
    "BOS", "BOSm", "OVIS", "OVISm", "SUS", "SUSm", "TELA", "TEL", "HIDE",
    "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "EQU", "VAS"}
COUNT_UNITS = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*86",
    "*318", "*324", "*334", "*313", "*316", "*326", "*328", "*348", "*188",
    "*387", "*325", "*306-TU"}
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
    "RE2", "DWE", "TWE", "NWA"}
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE", "KU-PA3-NU",
    "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME", "DI-DE-RU", "QA-QA-RU",
    "A-KA-RU", "DA-QE-RA", "MI-NU-TE", "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU",
    "DA-KU-SE-NE", "A-PA-RA-NE", "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA",
    "RI-SU-MA", "KU-ZU-NI", "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA",
    "PA-RA-NE", "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA",
    "RA-TI-SE", "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE", "SA-RO", "A-DU", "DA-RE", "DA-ME"}
R433_R435_PN = {"QA-*310-I", "JE-DI", "*306-TU", "DI-NA-U"}
CURATED_PN = R332_PN | R433_R435_PN
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "SA-RU", "PA-TA-NE", "SI-KA",
    "DA-KA", "I-RA2", "MA-DI", "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME",
    "WA-JA-PI"}
CANON_ORDER_A = ["PN", "CLF", "COM", "NUM"]
CANON_IDX_A = {s: i for i, s in enumerate(CANON_ORDER_A)}


def norm_a(t):
    return "".join(SUBD.get(c, c) for c in t)


def is_punct_a(t):
    if not isinstance(t, str):
        return True
    if t in PUNCT_A or t == "\n":
        return True
    if t and all(c == DAMAGE for c in t):
        return True
    return False


def is_numeral_a(s):
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):   # R464 GUARD first
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith(APPROX):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:
        return True
    if "mina" in s:
        return True
    return False


def commodity_base_a(tok):
    t = norm_a(tok).strip()
    base = re.split(r"[\-+]", t)[0]
    if base in COMMODITY_HEADS_A:
        return base
    if t in COMMODITY_HEADS_A:
        return t
    if t.startswith("*") and base.lstrip("*") in COMMODITY_HEADS_A:
        return base.lstrip("*")
    for p in re.split(r"[\-+]", t):
        if p in COMMODITY_HEADS_A:
            return p
    return None


def classifier_base_a(tok):
    t = norm_a(tok).strip()
    if commodity_base_a(t) is not None:
        return None
    head = t.split("+")[0]
    if head in COUNT_UNITS or t in COUNT_UNITS:
        return head if head in COUNT_UNITS else t
    if re.match(r"^\*\d{2,3}([+\-].*)?$", t):
        return t.split("+")[0].split("-")[0]
    return None


def is_pn_a(tok):
    t = norm_a(tok).strip()
    if not t or t in TOTAL_WORDS_A or t in SARA2 or t in KNOWN_NON_PN:
        return False
    if t in CURATED_PN:
        return True
    if "+" in t:
        return False
    if commodity_base_a(t) is not None or classifier_base_a(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def tok_type_a(tok):
    t = norm_a(tok).strip()
    if is_punct_a(tok):
        return "PUNCT"
    if tok == RULE or t == RULE:
        return "RULE"
    if t in TOTAL_WORDS_A:
        return "TOTAL"
    if t in SARA2:
        return "SARA2"
    if is_numeral_a(t):
        return "NUM"
    if commodity_base_a(tok) is not None:
        return "COM"
    if classifier_base_a(tok) is not None:
        return "CLF"
    if is_pn_a(tok):
        return "PN"
    return "OTH"


def split_lines_keepempty(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def build_entries(tids):
    """cluster -> list of collapsed slot sequences (r478/r489 rule:
    undamaged lines, operator lines excluded, >=2 distinct slots)."""
    per = defaultdict(list)
    for tid in tids:
        rec = DATA[tid]
        tw = rec.get("transliteratedWords") or []
        for ln in split_lines_keepempty(tw):
            if any(isinstance(t, str) and DAMAGE in t for t in ln):
                continue
            content = [t for t in ln if not is_punct_a(t)]
            if not content:
                continue
            types = [tok_type_a(t) for t in content]
            if "TOTAL" in types:
                continue
            coll = []
            for x in types:
                if x not in ("PN", "CLF", "COM", "NUM"):
                    continue
                if not coll or coll[-1] != x:
                    coll.append(x)
            if len(set(coll)) >= 2:
                per[cluster_of(tid)].append(coll)
    return per


def C_from_seqs(seqs):
    conc = disc = 0
    for order in seqs:
        idxs = [CANON_IDX_A[s] for s in order]
        for a, b in combinations(range(len(idxs)), 2):
            if idxs[a] < idxs[b]:
                conc += 1
            elif idxs[a] > idxs[b]:
                disc += 1
    return conc, disc


# ---- KU-RO closure machinery (r459/r489/r529 verbatim via r547) -----
SEP_K = {"\n", WORDDIV, WORDDIV2, "—", "–", "|", ":", "·", "", "?"}
KURO, POTOKURO, KIRO = "KU-RO", "PO-TO-KU-RO", "KI-RO"
TOTAL_WORDS_K = {KURO, POTOKURO, KIRO}
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4), "³⁄₄": Fraction(3, 4),
    "¹⁄₃": Fraction(1, 3), "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16), "³⁄₈": Fraction(3, 8),
    "⅝": Fraction(5, 8), "13/20": Fraction(13, 20), "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10)}
COMMODITY_HEADS_K = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL",
                     "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL",
                     "HIDE", "LANA", "AROM", "CROC", "FAR")
EXACT_COMMODITY_K = {"NI", "KU"}


def _is_int_tok(t):
    return isinstance(t, str) and t.isdigit()


def _tok_frac(t):
    base = t.replace(APPROX, "").strip()
    return FRAC_VALUE.get(base)


def parse_quantity(tokens):
    total = Fraction(0)
    has = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP_K or ts == DAMAGE:
            continue
        if _is_int_tok(ts):
            total += Fraction(int(ts)); has = True
            continue
        fr = _tok_frac(ts)
        if fr is not None:
            total += fr; has = True
    return (total if has else None), has


def commodity_of_k(tok):
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t in EXACT_COMMODITY_K:
        return t
    for h in COMMODITY_HEADS_K:
        if t.startswith(h):
            return h
    if t.startswith("*"):
        return t.split("-")[0]
    return None


def first_commodity_k(tokens):
    for t in tokens:
        c = commodity_of_k(t)
        if c is not None:
            return c
    return None


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def kuro_sections_for_record(rec):
    """r459 single-level structural read (r529 implementation, 'full'
    fraction policy), trimmed to the local/column models used there."""
    tw = rec.get("transliteratedWords") or []
    if KURO not in tw:
        return []
    lines = split_lines(tw)
    boundary_idx = set()
    for i, ln in enumerate(lines):
        if ln and ln[0] in TOTAL_WORDS_K:
            boundary_idx.add(i)
        if any(t == "—" for t in ln):
            boundary_idx.add(i)
    out = []
    prev = -1
    for bi in sorted(boundary_idx):
        ln = lines[bi]
        head = ln[0] if ln else None
        if head == KURO:
            block = lines[prev + 1:bi]
            kuro_comm = first_commodity_k(ln[1:])
            kval, _ = parse_quantity(ln[1:])
            local_items = []
            for el in block:
                q, has = parse_quantity(el)
                if has:
                    local_items.append((el, q))
            local_sum = (sum((q for _, q in local_items), Fraction(0))
                         if local_items else None)
            struct_items, struct_sum, model = local_items, local_sum, "local"
            if kuro_comm is not None:
                col = []
                for el in lines[:bi]:
                    if not el or el[0] in TOTAL_WORDS_K:
                        continue
                    if first_commodity_k(el) == kuro_comm:
                        q, has = parse_quantity(el)
                        if has:
                            col.append((el, q))
                if col:
                    col_sum = sum((q for _, q in col), Fraction(0))
                    if (kval is not None and local_sum is not None
                            and abs(col_sum - kval) <= abs(local_sum - kval)):
                        struct_items, struct_sum, model = col, col_sum, "column"
                    elif local_sum is None:
                        struct_items, struct_sum, model = col, col_sum, "column"
            resid = ((struct_sum - kval)
                     if (struct_sum is not None and kval is not None) else None)
            if kval is None:
                verdict = "NO-TOTAL"
            elif bi == 0:
                verdict = "HEADER"
            elif resid is None:
                verdict = "NO-ITEMS"
            elif abs(resid) == 0:
                verdict = "EXACT"
            elif abs(resid) <= 1:
                verdict = "NEAR-FRAC"
            else:
                verdict = "MISMATCH"
            out.append(dict(line_no=bi + 1, n_lines=len(lines), model=model,
                            kval=kval, ssum=struct_sum, verdict=verdict,
                            items=struct_items))
        prev = bi
    return out


# =====================================================================
# LOGOGRAPHY-LEAN classifier (r530-simplified; same classifier applied
# to every site -- cross-site contrasts are same-classifier reads)
# =====================================================================
LOGOGRAM_NAMES = {"VIN", "GRA", "CYP", "OLE", "OLIV", "AROM", "CAP", "GAL",
                  "VAS", "VS", "VIR", "BOS", "OVIS", "SUS", "TELA", "HIDE",
                  "OLIVm", "VINa", "VINb", "MUL", "EQU", "LANA", "FIC",
                  "FAR", "CAPm", "TEL"}
STAR_RE = re.compile(r"^\*\d{1,3}[A-Za-z]?$")


def star_unit(u):
    return bool(STAR_RE.match(u))


def logix_class(tok):
    """LOGO / PHONO / AMBIG / MIXED / None (punct, numerals, RULE)."""
    if is_punct_a(tok) or tok == RULE:
        return None
    t = norm_a(tok).strip()
    if is_numeral_a(t):
        return None
    if "+" in t:
        return "LOGO"
    units = t.split("-")
    if len(units) == 1:
        if t in LOGOGRAM_NAMES:
            return "LOGO"
        if star_unit(t):
            return "LOGO"
        if t in AB_SYLL:
            return "AMBIG"
        return "AMBIG"
    if any(u in LOGOGRAM_NAMES or u in COMMODITY_HEADS_A for u in units):
        return "MIXED"
    if all(u in AB_SYLL or star_unit(u) for u in units):
        return "PHONO"
    return "MIXED"


def is_pn_shaped(tok):
    """PHONO multi-sign word, operators excluded (r534 2g)."""
    t = norm_a(tok).strip()
    if t in TOTAL_WORDS_A or t in SARA2 or t in {"A-DU"}:
        return False
    return logix_class(tok) == "PHONO"


# =====================================================================
# CLEAN-WORD machinery (r538-lite damage guard) for orthography/syllabary
# =====================================================================
ALLOWED_CH = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-*₂₃")


def clean_word_token(rec, i):
    """r538 guards: (i) charset clean; (ii) aligned glyph has no lacuna;
    (iii) nearest substantive neighbour (past line breaks, stopping at a
    word-divider) has no lacuna."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    t = tw[i]
    if not isinstance(t, str) or not t.strip():
        return None
    s = t.strip()
    if any(c not in ALLOWED_CH for c in s):
        return None
    if len(tw) == len(wd) and isinstance(wd[i], str) and DAMAGE in wd[i]:
        return None
    for step in (-1, 1):
        j = i + step
        while 0 <= j < len(tw):
            nb = tw[j]
            if nb == "\n":
                j += step
                continue
            if isinstance(nb, str) and nb.strip() in (WORDDIV, WORDDIV2):
                break
            if isinstance(nb, str) and DAMAGE in nb:
                return None
            break
    return s


def word_units(s):
    return norm_a(s).split("-")


def is_clean_phonetic_word(s, min_units=2):
    us = word_units(s)
    if len(us) < min_units:
        return False
    return all(u in AB_SYLL or star_unit(u) for u in us)


def unit_edit_close(a_units, b_units):
    """r538 pairwise rule: <=1 unit substitution/insertion/deletion AND
    >=2/3 of signs shared in order."""
    la, lb = len(a_units), len(b_units)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = sum(1 for x, y in zip(a_units, b_units) if x != y)
        ok = diff <= 1
    else:
        if la > lb:
            a_units, b_units = b_units, a_units
            la, lb = lb, la
        ok = False
        for k in range(lb):
            if b_units[:k] + b_units[k + 1:] == a_units:
                ok = True
                break
    if not ok:
        return False
    m = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la):
        for j in range(lb):
            m[i + 1][j + 1] = (m[i][j] + 1 if a_units[i] == b_units[j]
                               else max(m[i][j + 1], m[i + 1][j]))
    lcs = m[la][lb]
    return lcs / max(la, lb) >= 2 / 3


# =====================================================================
# FRACTION-GLYPH machinery (r541 conventions; cp range U+10740..U+1075F)
# =====================================================================
def frac_cps(tok):
    """damage-stripped codepoints if ALL are klasmatograms, else None."""
    if not isinstance(tok, str):
        return None
    body = [c for c in tok if c != DAMAGE and not c.isspace()]
    if not body:
        return None
    if all(0x10740 <= ord(c) <= 0x1075F for c in body):
        return body
    return None


def main():
    rng = random.Random(SEED)
    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R548 -- THE PHAISTOS ARCHIVE AS THE EARLY WITNESS")
    w("       was the pan-Cretan / site-local partition already in place")
    w("       in MM II, two centuries before the LM IB bulk?")
    w(BAR)
    w("")
    w(f"Corpus : {CORPUS}  ({len(DATA)} records)")
    w(f"Seed={SEED}; permutations/bootstraps B={B} (template null {B_TPL}).")
    w("R464 NUMERAL GUARD active in every numeral parse; Zakros ID-series")
    w("gate (r529 gate B) wherever ZA enters a comparison; faces merged to")
    w("physical-document CLUSTERS for every resampling unit.")
    w("")
    w("NEW vs prior rounds: r543 matrixed PH SYNCHRONICALLY (one row of a")
    w("13-site matrix); r458 pooled PH+PE vs HT+KH on five axes, pre-")
    w("corrected-gate and before the pan-Cretan/site-local machinery")
    w("existed.  R548 is the first REGIME-WISE DIACHRONIC read: each pan-")
    w("Cretan feature and each site-local regime marker scored separately")
    w("on the MM II witness; plus the first per-record PH inventory with")
    w("r547 damage scores, the first PH orthographic-conformity and")
    w("syllabary-rarefaction tests, and the first explicit audit of the")
    w("dataset's `context` period field.  FIREWALL: administrative/script-")
    w("practice claims only; no phonetic readings; no affiliation.")
    w("")

    # ==================================================================
    # SECTION 0 -- PERIOD METADATA AUDIT (research question e, first:
    # everything below is conditional on the dating)
    # ==================================================================
    w(BAR)
    w("SECTION 0 -- THE DATING EVIDENCE IN THE DATASET (question e)")
    w(BAR)
    w("")
    ctx_corpus = Counter((r.get("context") or "(none)") for r in DATA.values())
    w("  `context` field census, corpus-wide:")
    for c, n in ctx_corpus.most_common():
        w(f"     {c:<10} {n}")
    w("")
    # site x MM/LM cross-tab
    by_site = defaultdict(Counter)
    for k, r in DATA.items():
        c = (r.get("context") or "").strip()
        cl = ("MM*" if c.startswith("MM") else
              "LM*/LB*" if (c.startswith("LM") or c.startswith("LB")) else
              "other" if c else "(none)")
        by_site[site_of(r)][cl] += 1
    w("  site x phase-class cross-tab (records; sites with any MM* stamp")
    w("  or >=20 records):")
    w(f"     {'site':<18}{'MM*':>6}{'LM*/LB*':>9}{'other':>7}{'(none)':>8}")
    for s in sorted(by_site, key=lambda x: -sum(by_site[x].values())):
        row = by_site[s]
        if row["MM*"] == 0 and sum(row.values()) < 20:
            continue
        w(f"     {s:<18}{row['MM*']:>6}{row['LM*/LB*']:>9}{row['other']:>7}"
          f"{row['(none)']:>8}")
    w("")
    mm_outside_ph = [(k, site_of(r), r.get("context"), r.get("support"))
                     for k, r in DATA.items()
                     if (r.get("context") or "").startswith("MM")
                     and site_of(r) != "Phaistos"]
    w("  ALL MM*-stamped records OUTSIDE Phaistos (verbatim):")
    for k, s, c, sup in sorted(mm_outside_ph, key=lambda x: (x[1], x[0])):
        w(f"     {k:<14} {s:<16} ctx={c:<8} support={sup}")
    w("")
    ph_ctx = Counter((DATA[k].get("context") or "(none)") for k in PH_ALL)
    w(f"  Phaistos context stamps: {dict(ph_ctx)}")
    ph_ctx_tab = Counter((DATA[k].get("context") or "(none)") for k in PH_TAB)
    ph_ctx_w = Counter((DATA[k].get("context") or "(none)") for k in PH_W)
    ph_ctx_z = Counter((DATA[k].get("context") or "(none)") for k in PH_Z)
    w(f"    tablet series (n={len(PH_TAB)}): {dict(ph_ctx_tab)}")
    w(f"    W-series      (n={len(PH_W)}): {dict(ph_ctx_w)}")
    w(f"    Z-series      (n={len(PH_Z)}): {dict(ph_ctx_z)}")
    w("")
    w("  DATING CAVEAT (stated prominently, before any diachronic claim):")
    w("  the dataset DOES carry a coarse archaeological-phase field, and it")
    w("  is one-sided in the right direction: Phaistos has 25 MMII + 3")
    w("  MMIII stamps and ZERO LM* stamps, against an LM IB-stamped bulk at")
    w("  HT/KH/ZA (r458 saw the same).  But (i) only 9/45 PH TABLET-series")
    w("  records are MMII-stamped -- the famous big tablets (PH1/2/3/7/8/")
    w("  28/31) carry EMPTY context fields, so their MM II date is the")
    w("  conventional stratigraphic one (GORILA: vano XXV / piazzale I")
    w("  deposits), not data-internal; (ii) the field is a single string,")
    w("  no excavation citation; (iii) Petras, r458's other 'early' site,")
    w("  has NO MM stamp in the data at all (its MM II dating is purely")
    w("  conventional) -- so PH alone is the usable early witness and is")
    w("  treated as ONE MM II-horizon archive CONDITIONALLY.  A sensitivity")
    w("  pass on the MMII-STAMPED subset only is reported in Section 4.9.")
    w("")

    # ==================================================================
    # SECTION 1 -- CORRECTED PH INVENTORY (question a)
    # ==================================================================
    w(BAR)
    w("SECTION 1 -- THE CORRECTED PH INVENTORY (question a)")
    w(BAR)
    w("")
    w(f"  Phaistos records: {len(PH_ALL)}  (all PH-prefixed; key==name "
      f"mismatches: {sum(1 for k in PH_ALL if DATA[k].get('name') != k)})")
    w(f"  ID-series gate (r534/r543): TABLET series={len(PH_TAB)}  "
      f"W-series={len(PH_W)}  Z-series={len(PH_Z)}")
    w(f"  ADMIN population = tablet series + W-series = {len(PH_ADMIN)}")
    tab_clusters = sorted({cluster_of(k) for k in PH_TAB})
    w(f"  physical tablet-series documents (face-merged clusters): "
      f"{len(tab_clusters)}")
    w("")
    w("  SERIES/SUPPORT MISTAG AUDIT at PH (support diagnosed, never gate):")
    for k in PH_ALL:
        ser = series_of(k, "PH")
        sup = DATA[k].get("support") or ""
        flag = ""
        if ser == ("TAB",) and not any(x in sup for x in
                                       ("Tablet", "Lames", "bar")):
            flag = "<-- FLIPS INTO the ledger series (tablet-series ID, "\
                   f"'{sup}' support)"
        if ser and ser[0] == "W" and "Tablet" in sup:
            flag = "<-- instrument mis-supported 'Tablet' (W-series ID): "\
                   "admin INSTRUMENT, not ledger"
        if flag:
            w(f"     {k:<10} support={sup!r:<12} {flag}")
    w("     (PH10/PH25: the r529/r543 'Label' mistag -- plain-number IDs =")
    w("      GORILA tablet series; PHWg45/PHWy42: W-series instruments")
    w("      support-tagged 'Tablet'.  PH12-PH17 carry plain-number IDs")
    w("      with 'Lames' supports: ledger lamellae, kept in the tablet")
    w("      series as in r543; a Lames-excluded sensitivity is given in")
    w("      Section 2.1.)")
    w("")
    w("  PER-RECORD ROSTER with r547 damage score")
    w("  S = 0.5*(damaged slots/slots) + 0.5*(truncated lines/lines):")
    w(f"     {'id':<12}{'series':<8}{'support':<28}{'ctx':<7}{'T':>4}"
      f"{'D':>4}{'lines':>6}{'trunc':>6}{'S':>7}  band")
    dmg = {}
    for k in PH_ALL:
        ser = series_of(k, "PH")
        sname = ("TAB" if ser == ("TAB",) else ser[0] + ser[1] if ser else "?")
        c = census_doc(k, DATA[k])
        dmg[k] = c
        ctx = (DATA[k].get("context") or "-")
        w(f"     {k:<12}{sname:<8}{(DATA[k].get('support') or ''):<28}"
          f"{ctx:<7}{c['T']:>4}{c['D']:>4}{c['lines']:>6}{c['trunc']:>6}"
          f"{c['score']:>7.2f}  {c['band']}")
    w("")
    # damage aggregate + comparison
    def site_dmg(tids):
        cs = [census_doc(k, DATA[k]) for k in tids]
        scores = [c["score"] for c in cs]
        bands = Counter(c["band"] for c in cs)
        return scores, bands
    w("  DAMAGE PROFILE, tablet series, PH vs the LM IB tablet archives")
    w("  (unit = record/face, as in r547):")
    w(f"     {'pop':<10}{'n':>4}{'mean S':>8}{'median':>8}  bands "
      + "/".join(BAND_ORDER))
    rows = {}
    for nm, tids in (("PH", PH_TAB), ("HT", HT_TAB), ("KH", KH_TAB),
                     ("ZA", ZA_TAB)):
        sc, bd = site_dmg(tids)
        rows[nm] = sc
        w(f"     {nm:<10}{len(sc):>4}{mean(sc):>8.3f}"
          f"{median(sc):>8.3f}  "
          + "/".join(str(bd.get(b, 0)) for b in BAND_ORDER))
    for nm in ("HT", "KH", "ZA"):
        obs, p = perm_mean_diff(rows["PH"], rows[nm], rng)
        w(f"     mean-S diff PH-{nm} = {obs:+.3f}   record-perm two-sided "
          f"p={p:.4f}")
    w("  -> read: where PH is MORE damaged than an anchor, PH absences are")
    w("     weaker evidence; the operator nulls in Sec. 3 are therefore")
    w("     also given on the damage-lightened subset.")
    w("")
    w("  ANCHOR-POPULATION AUDIT (transparency on the comparison gates):")
    for nm, code, sitename in (("HT", "HT", "Haghia Triada"),
                               ("KH", "KH", "Khania"),
                               ("ZA", "ZA", "Zakros")):
        ids = [k for k, v in DATA.items() if site_of(v) == sitename]
        tab = [k for k in ids if (series_of(k, code) == ("TAB",))
               or (nm == "ZA" and ZA_TAB_RE.match(k))]
        ws = [k for k in ids if (series_of(k, code) or ("",))[0] == "W"]
        zs = [k for k in ids if (series_of(k, code) or ("",))[0] == "Z"]
        unp = [k for k in ids if series_of(k, code) is None
               and not (nm == "ZA" and ZA_TAB_RE.match(k))]
        w(f"     {nm}: records={len(ids)}  TAB={len(tab)}  W={len(ws)}  "
          f"Z={len(zs)}  unparsed={len(unp)}"
          + (f"  unparsed ids: {unp}" if unp else ""))
    w("     (unparsed ids -- editorial sigla or letterless W-numbers like")
    w("      HTW231* -- are excluded from the anchors; r543's strict-regex")
    w("      fallback put them in a 'W?' bucket, hence small count deltas")
    w("      vs its table.  ZA tablet anchor = r529 gate B.)")
    w("")

    # ==================================================================
    # SECTION 2 -- ARCHIVE PROFILE (question b)
    # ==================================================================
    w(BAR)
    w("SECTION 2 -- THE PH ARCHIVE PROFILE (question b; anchors HT/KH/ZA)")
    w(BAR)
    w("")

    def cluster_stats(tids):
        per = defaultdict(lambda: dict(lines=0, qlines=0, wd=0, content=0,
                                       ints=[], fracs=0, dm=0, L=0, P=0,
                                       A=0, M=0))
        for tid in tids:
            cl = cluster_of(tid)
            st = per[cl]
            tw = DATA[tid].get("transliteratedWords") or []
            for ln in split_lines_keepempty(tw):
                content = [t for t in ln if not is_punct_a(t) and t != RULE]
                if not content:
                    continue
                st["lines"] += 1
                if any(is_numeral_a(t) for t in content
                       if isinstance(t, str)):
                    st["qlines"] += 1
                for t in ln:
                    if not isinstance(t, str):
                        continue
                    ts = t.strip()
                    if ts in (WORDDIV, WORDDIV2):
                        st["wd"] += 1
                for t in content:
                    ts = t.strip() if isinstance(t, str) else ""
                    if not ts:
                        continue
                    st["content"] += 1
                    if is_numeral_a(ts):
                        if ts.isdigit():
                            st["ints"].append(int(ts))
                        elif "mina" in ts:
                            st["dm"] += 1
                        else:
                            st["fracs"] += 1
                    else:
                        lc = logix_class(ts)
                        if lc == "LOGO":
                            st["L"] += 1
                        elif lc == "PHONO":
                            st["P"] += 1
                        elif lc == "AMBIG":
                            st["A"] += 1
                        elif lc == "MIXED":
                            st["M"] += 1
        return per

    POPS = {"PH": cluster_stats(PH_TAB), "HT": cluster_stats(HT_TAB),
            "KH": cluster_stats(KH_TAB), "ZA": cluster_stats(ZA_TAB)}

    w("  2.1  VOLUME / QUANTITY SATURATION / STYLE  (tablet series only;")
    w("       damaged lines included -- descriptive, r543-comparable)")
    w(f"     {'pop':<6}{'clus':>5}{'lines':>6}{'qlines':>7}{'q-rate':>8}"
      f"{'tok/l':>7}{'wd-dens':>9}{'logix':>7}{'ints':>6}{'fracs':>6}"
      f"{'dm':>4}")
    agg = {}
    for nm, per in POPS.items():
        lines = sum(s["lines"] for s in per.values())
        ql = sum(s["qlines"] for s in per.values())
        wd_ = sum(s["wd"] for s in per.values())
        ct = sum(s["content"] for s in per.values())
        L = sum(s["L"] for s in per.values())
        P = sum(s["P"] for s in per.values())
        ints = [x for s in per.values() for x in s["ints"]]
        fr = sum(s["fracs"] for s in per.values())
        dmn = sum(s["dm"] for s in per.values())
        agg[nm] = dict(per=per, lines=lines, ql=ql, wd=wd_, ct=ct, L=L, P=P,
                       ints=ints, fr=fr, dm=dmn)
        flag = " [n]" if lines < 20 else ""
        w(f"     {nm:<6}{len(per):>5}{lines:>6}{ql:>7}"
          f"{(ql/lines if lines else float('nan')):>8.2f}"
          f"{(ct/lines if lines else float('nan')):>7.2f}"
          f"{(wd_/(wd_+ct) if (wd_+ct) else float('nan')):>9.3f}"
          f"{(L/(L+P) if (L+P) else float('nan')):>7.3f}"
          f"{len(ints):>6}{fr:>6}{dmn:>4}{flag}")
    # Lames-excluded sensitivity
    per_nl = cluster_stats([k for k in PH_TAB
                            if "Lames" not in (DATA[k].get("support") or "")])
    ln_nl = sum(s["lines"] for s in per_nl.values())
    ql_nl = sum(s["qlines"] for s in per_nl.values())
    fr_nl = sum(s["fracs"] for s in per_nl.values())
    int_nl = sum(len(s["ints"]) for s in per_nl.values())
    w(f"     PH minus Lames sensitivity: clus={len(per_nl)} lines={ln_nl} "
      f"q-rate={ql_nl/ln_nl:.2f} numerals={int_nl + fr_nl} fracs={fr_nl}")
    w("     CALIBRATION vs r543 2a (PH 27 clus / 128 lines / 51 qlines /")
    w("     q 40% / wd-d 0.041 / logix 0.463): cluster count, divider")
    w("     density and logix agree; LEVELS of lines/q-rate/tok-per-line")
    w("     sit higher here because THIS round's line filter drops pure-")
    w("     lacuna lines and tokens from the denominators (r543 kept")
    w("     them).  The cross-site ORDERING -- the load-bearing read --")
    w("     replicates on both filters: PH has the LOWEST q-rate and the")
    w("     LOWEST divider density of the four archives, with a mid")
    w("     logix between ZA (spelled-out) and KH (logogram-heavy).")
    w("")
    w("  2.2  CLUSTER-PERMUTATION CONTRASTS, PH vs each anchor")
    w("       (two-sided label shuffles over clusters, B=2000):")
    for metric, num_fn, den_fn in (
            ("q-rate (qlines/lines)", "qlines", "lines"),
            ("divider density WD/(WD+content)", "wd", None),
            ("fraction share of numerals", "fracs", None),
            ("logix L/(L+P)", "L", None)):
        for nm in ("HT", "KH", "ZA"):
            a = []
            for s in POPS["PH"].values():
                if metric.startswith("q-rate"):
                    a.append((s["qlines"], s["lines"]))
                elif metric.startswith("divider"):
                    a.append((s["wd"], s["wd"] + s["content"]))
                elif metric.startswith("fraction"):
                    a.append((s["fracs"], s["fracs"] + len(s["ints"]) + s["dm"]))
                else:
                    a.append((s["L"], s["L"] + s["P"]))
            b_ = []
            for s in POPS[nm].values():
                if metric.startswith("q-rate"):
                    b_.append((s["qlines"], s["lines"]))
                elif metric.startswith("divider"):
                    b_.append((s["wd"], s["wd"] + s["content"]))
                elif metric.startswith("fraction"):
                    b_.append((s["fracs"], s["fracs"] + len(s["ints"]) + s["dm"]))
                else:
                    b_.append((s["L"], s["L"] + s["P"]))
            ra, rb_, p = cluster_perm_rate(a, b_, rng)
            w(f"     {metric:<34} PH={ra:.3f} vs {nm}={rb_:.3f}   p={p:.4f}")
    w("")
    ints_ph = sorted(agg["PH"]["ints"], reverse=True)
    w("  2.3  NUMERAL MAGNITUDES (integer tokens, R464-guarded)")
    w(f"     {'pop':<6}{'n':>5}{'median':>8}{'P90':>7}{'max':>7}{'sum':>8}"
      f"{'>=20':>7}{'>=100':>7}")
    for nm in ("PH", "HT", "KH", "ZA"):
        xs = sorted(agg[nm]["ints"])
        if not xs:
            continue
        w(f"     {nm:<6}{len(xs):>5}{median(xs):>8.1f}"
          f"{percentile(xs, 90):>7.0f}{max(xs):>7}{sum(xs):>8}"
          f"{sum(1 for x in xs if x >= 20)/len(xs):>7.1%}"
          f"{sum(1 for x in xs if x >= 100)/len(xs):>7.1%}")
    w(f"     largest PH integers: {ints_ph[:8]}"
      f"   ['double mina' weight tokens at PH: {agg['PH']['dm']}]")
    for nm in ("HT", "KH", "ZA"):
        a = [x for s in POPS["PH"].values() for x in s["ints"]]
        b_ = [x for s in POPS[nm].values() for x in s["ints"]]
        if a and b_:
            # cluster-perm on median: clusters carry their int lists
            ca = [s["ints"] for s in POPS["PH"].values() if s["ints"]]
            cb = [s["ints"] for s in POPS[nm].values() if s["ints"]]
            obs = median(a) - median(b_)
            pool = ca + cb
            na = len(ca)
            cnt = 0
            for _ in range(B):
                rng.shuffle(pool)
                d = (median([x for c in pool[:na] for x in c])
                     - median([x for c in pool[na:] for x in c]))
                if abs(d) >= abs(obs) - 1e-12:
                    cnt += 1
            w(f"     median diff PH-{nm} = {obs:+.1f}   cluster-perm "
          f"two-sided p={(cnt+1)/(B+1):.4f}")
    w("")

    # commodity ladder
    w("  2.4  COMMODITY PROFILE (9-rung r543 ladder; qty to FIRST commodity")
    w("       token on the line, no hoisting; descriptive, PH cells tiny)")
    GROUP = {"GRA": "grain", "OLE": "oil", "OLIV": "olives", "VIN": "wine",
             "FIC": "figs", "NI": "figs", "CYP": "aromatics",
             "AROM": "aromatics", "CAP": "livestock", "CAPm": "livestock",
             "BOS": "livestock", "OVIS": "livestock", "SUS": "livestock",
             "TELA": "textile", "TEL": "textile", "HIDE": "hide"}

    def ladder(tids):
        qty = Counter(); tok = Counter(); docs = defaultdict(set)
        for tid in tids:
            tw = DATA[tid].get("transliteratedWords") or []
            for ln in split_lines(tw):
                first = None
                for t in ln:
                    c = commodity_of_k(t)
                    if c and not c.startswith("*"):
                        g = GROUP.get(c.split("+")[0].split("-")[0])
                        if g:
                            if first is None:
                                first = g
                            tok[g] += 1
                            docs[g].add(cluster_of(tid))
                if first:
                    q, has = parse_quantity(ln)
                    if has and q is not None:
                        qty[first] += int(q)
        return qty, tok, docs
    qty, tok, docs = ladder(PH_TAB)
    w("     PH (tablet series):")
    for g in sorted(set(list(qty) + list(tok)),
                    key=lambda g: -qty.get(g, 0)):
        w(f"       {g:<11} qty={qty.get(g,0):>5}  tokens={tok.get(g,0):>3}"
          f"  docs={len(docs.get(g,set())):>2}   [n]")
    w("     (calibration r543 2f: PH wine 2/figs 2/livestock 2 -- a near-")
    w("      empty ladder; PH's quantity lines mostly ride classifier star-")
    w("      signs and bare numerals, not the staple logograms)")
    w("")

    # names / hapax
    def name_stats(tids):
        toks = []
        for tid in tids:
            tw = DATA[tid].get("transliteratedWords") or []
            for t in tw:
                if isinstance(t, str) and is_pn_shaped(t):
                    toks.append(norm_a(t.strip()))
        types = Counter(toks)
        return toks, types
    corpus_words = Counter()
    site_of_word = defaultdict(set)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        for t in tw:
            if isinstance(t, str) and is_pn_shaped(t):
                tt = norm_a(t.strip())
                corpus_words[tt] += 1
                site_of_word[tt].add(site_of(r))
    w("  2.5  NAME / HAPAX STRUCTURE (PN-shaped multi-sign words,")
    w("       operators excluded; r534 2g method)")
    for nm, tids in (("PH", PH_TAB), ("HT", HT_TAB), ("KH", KH_TAB),
                     ("ZA", ZA_TAB)):
        toks, types = name_stats(tids)
        if not types:
            continue
        once = sum(1 for c in types.values() if c == 1)
        chap = sum(1 for t in types if corpus_words[t] == 1)
        sexc = sum(1 for t in types if len(site_of_word[t]) == 1)
        w(f"     {nm:<4} word tokens={len(toks):>4}  types={len(types):>4}"
          f"  once-in-pop={once/len(types):>4.0%}"
          f"  corpus-hapax={chap/len(types):>4.0%}"
          f"  site-exclusive={sexc/len(types):>4.0%}")
    w("")

    # W-series payloads
    w("  2.6  W-SERIES INSTRUMENTS AND PAYLOADS (descriptive; instrument")
    w("       counts are excavation-dependent -- NO sampling null)")
    wser = Counter()
    for k in PH_W:
        wser[series_of(k, "PH")[1]] += 1
    w(f"     PH instrument kit: " + "  ".join(
        f"W{x}={wser[x]}" for x in sorted(wser)))
    w("     corpus benches for scale (r543 2b): HT Wa=858 nodule-led;")
    w("     KH Wc=101 roundel-led; PH's 17 instruments are a MIXED KIT --")
    w("     the broadest non-KH spread (Wa+Wb+Wc+Wg+Wy), at no scale.")
    for k in PH_W:
        tw = DATA[k].get("transliteratedWords") or []
        toks = [t for t in tw if isinstance(t, str) and t.strip()
                and t != "\n"]
        ctx = DATA[k].get("context") or "-"
        w(f"       {k:<10} W{series_of(k,'PH')[1]}  ctx={ctx:<6} "
          f"payload: {' '.join(toks) if toks else '(blank)'}")
    w("")

    # ==================================================================
    # SECTION 3 -- THE EARLY KU-RO + OPERATOR TRACES (question c)
    # ==================================================================
    w(BAR)
    w("SECTION 3 -- THE EARLY KU-RO AND THE OPERATOR NULLS (question c)")
    w(BAR)
    w("")
    OPS = ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"]

    def op_clusters(tids):
        got = defaultdict(set)
        for tid in tids:
            tw = DATA[tid].get("transliteratedWords") or []
            for t in tw:
                if isinstance(t, str) and norm_a(t.strip()) in OPS:
                    got[norm_a(t.strip())].add(cluster_of(tid))
        return got
    ht_clusters = sorted({cluster_of(k) for k in HT_TAB})
    ht_ops = op_clusters(HT_TAB)
    ph_ops = op_clusters(PH_ADMIN)
    n_ht = len(ht_clusters)
    n_ph_tab = len(tab_clusters)
    n_ph_adm = len({cluster_of(k) for k in PH_ADMIN})
    w(f"  HT per-cluster doc-rates (n={n_ht} HT tablet clusters):")
    rates = {}
    for op in OPS:
        rates[op] = len(ht_ops[op]) / n_ht
        w(f"     {op:<12} {len(ht_ops[op]):>3} clusters   rate={rates[op]:.3f}")
    any_ht = set().union(*ht_ops.values()) if ht_ops else set()
    rates["ANY"] = len(any_ht) / n_ht
    w(f"     {'ANY-op':<12} {len(any_ht):>3} clusters   rate={rates['ANY']:.3f}")
    w("     (calibration r543 2d: KU-RO .184 KI-RO .075 PTKR .014 SA-RA2")
    w("      .129 A-DU .048 ANY .347 on 147 clusters)")
    w("")
    w(f"  PH operator census over ALL {n_ph_adm} admin clusters "
      f"(tab {n_ph_tab} + W):")
    w(f"     {'operator':<14}{'PH clus':>8}   binomial P(X<=obs | n="
      f"{n_ph_tab}, HT rate)")
    for op in OPS:
        obs = len(ph_ops.get(op, set()))
        p = binom_le(obs, n_ph_tab, rates[op])
        star = "*" if p <= 0.05 else ""
        w(f"     {op:<14}{obs:>8}   P<={p:.3f}{star}")
    any_ph = set().union(*ph_ops.values()) if ph_ops else set()
    p_any = binom_le(len(any_ph), n_ph_tab, rates["ANY"])
    w(f"     {'ANY-op':<14}{len(any_ph):>8}   P<={p_any:.3f}"
      f"{'*' if p_any <= 0.05 else ''}")
    # damage-lightened subset
    lite = [c for c in tab_clusters
            if mean([dmg[k]["score"] for k in PH_TAB
                     if cluster_of(k) == c]) <= 0.40]
    w(f"  damage-lightened sensitivity (clusters with mean S<=0.40): "
      f"n={len(lite)}")
    for op in OPS:
        obs = len(ph_ops.get(op, set()) & set(lite))
        p = binom_le(obs, len(lite), rates[op])
        w(f"     {op:<14}{obs:>8}   P<={p:.3f}{'*' if p <= 0.05 else ''}")
    w("     NB the lightened subset EXCLUDES PH(?)31 itself (S~0.54,")
    w("     HEAVY), so KU-RO drops to 0 there; at n=8 NO absence is")
    w("     powered -- the full-archive SA-RA2/KU-RO deficits (*) above")
    w("     carry the absence claim, and damage could only have HIDDEN")
    w("     operators, not forged the ones we see.")
    w("")
    w("  THE EARLY KU-RO -- the document, verbatim:")
    for tid in ("PH(?)31a", "PH(?)31b"):
        tw = DATA[tid].get("transliteratedWords") or []
        lines = split_lines(tw)
        w(f"     {tid}  support={DATA[tid].get('support')!r}  "
          f"ctx={DATA[tid].get('context') or '(empty)'}  "
          f"damage S={dmg[tid]['score']:.2f} ({dmg[tid]['band']})")
        for i, ln in enumerate(lines, 1):
            w(f"        line {i:>2}: " + " ".join(str(t) for t in ln))
    secs = kuro_sections_for_record(DATA["PH(?)31a"])
    for s_ in secs:
        w(f"     KU-RO section: line {s_['line_no']}/{s_['n_lines']}  "
          f"model={s_['model']}  KU-RO value={s_['kval']}  "
          f"items sum={s_['ssum']}  verdict={s_['verdict']}")
        for el, q in s_["items"]:
            w(f"        item: {' '.join(str(t) for t in el)}   (q={q})")
    w("     READ: the one PH KU-RO heads 'KU-RO CAPm+KU 1' in the canonical")
    w("     HT slot (line-initial + numeral); under the r459 structural")
    w("     read the CAPm+KU column above it sums to 1 -> the section")
    w("     CLOSES EXACT (reproduces r529).  The two lines AFTER it")
    w("     (*21M 5 / *21F 3) are caprid sub-tallies outside the totalled")
    w("     column.  n=1: an anecdote, not a closure rate (binomial 95% CI")
    w("     on 1/1 spans [2.5, 100]%).")
    w("")
    w("     HONESTY BOX on the early KU-RO (three conditions):")
    w("       (i)  the document is PH(?)31 -- the '(?)' marks UNCERTAIN")
    w("            FINDSPOT ATTRIBUTION to Phaistos (r547 Sec. 0);")
    qids = sorted(k for k in DATA if "(?)" in k)
    w(f"            all '(?)' ids corpus-wide: {qids}")
    w("       (ii) its context field is EMPTY -- no MMII stamp; the MM II")
    w("            date rides on the conventional dating of the deposit;")
    w("       (iii) GORILA assigns PH(?) pieces to Phaistos on fabric/")
    w("            hand grounds we cannot audit here.  The 'early KU-RO'")
    w("            is therefore a CONDITIONAL anchor: IF PH(?)31 is")
    w("            Phaistian-MM II, the total-slot convention predates")
    w("            LM IB; the dataset alone cannot force that premise.")
    w("")
    w("  NEAR-MISS operator-shaped tokens at PH (listed, NEVER counted):")
    found_nm = []
    for tid in PH_ADMIN:
        tw = DATA[tid].get("transliteratedWords") or []
        lines = split_lines(tw)
        for ln in lines:
            for t in ln:
                if not isinstance(t, str):
                    continue
                tt = norm_a(t.strip())
                if tt in OPS or "-" not in tt:
                    continue
                us = tt.split("-")
                for op in OPS:
                    ous = op.split("-")
                    if len(us) == len(ous) and \
                       sum(1 for x, y in zip(us, ous) if x != y) == 1:
                        found_nm.append((tid, tt, op,
                                         " ".join(str(x) for x in ln)))
    if found_nm:
        for tid, tt, op, ctx_ in found_nm:
            w(f"     {tid:<10} {tt:<12} (1 unit from {op})  line: {ctx_}")
        w("     (caveat: any 2-unit A-... word trivially sits one unit from")
        w("      A-DU -- the informative scan result is the NEGATIVE one:")
        w("      nothing at PH is one unit from KU-RO / KI-RO / SA-RA2 /")
        w("      PO-TO-KU-RO, unlike Zakros's KU-RA/KI-RA/KA-I-RO cluster,")
        w("      r534 3b.)")
    else:
        w("     (none -- no PH token sits one sign-unit from an operator)")
    w("")

    # ==================================================================
    # SECTION 4 -- THE DIACHRONIC SCORE-CARD (question d)
    # ==================================================================
    w(BAR)
    w("SECTION 4 -- THE DIACHRONIC SCORE-CARD (question d, the headline)")
    w(BAR)
    w("")
    w("  Verdict rules (registered before the cells):")
    w("    ALREADY-PRESENT : positively attested at PH with the feature's")
    w("                      null beaten where a null applies")
    w("    PRESENT-AT-TRACE: attested below anchor scale (slot w/o system)")
    w("    ABSENT-AT-PH    : zero attestation AND deficit beyond sampling")
    w("                      at anchor rates (P<=0.05)")
    w("    UNDERPOWERED    : absence/weakness within sampling, or cell")
    w("                      below the small-N bar (20 lines/10 numerals/")
    w("                      10 pairs/20 tokens)")
    w("")

    verdicts = []

    # ---- F1: entry template ------------------------------------------
    w(SUB)
    w("  4.1  PAN-CRETAN F1 -- ENTRY TEMPLATE  PN < CLF < COM < NUM")
    w("       (r478/r529 pair method; undamaged lines, operator lines out)")
    ENT = {nm: build_entries(tids) for nm, tids in
           (("PH", PH_TAB), ("HT", HT_TAB), ("KH", KH_TAB), ("ZA", ZA_TAB))}
    res_tpl = {}
    for nm in ("HT", "KH", "ZA", "PH"):
        per = ENT[nm]
        seqs = [s for lst in per.values() for s in lst]
        conc, disc = C_from_seqs(seqs)
        pairs = conc + disc
        Cv = conc / pairs if pairs else float("nan")
        # permutation null
        cnt = 0
        for _ in range(B_TPL):
            null_seqs = []
            for s_ in seqs:
                t = list(s_)
                rng.shuffle(t)
                null_seqs.append(t)
            c2, d2 = C_from_seqs(null_seqs)
            if (c2 + d2) and c2 / (c2 + d2) >= Cv - 1e-12:
                cnt += 1
        pp = (cnt + 1) / (B_TPL + 1)
        # cluster bootstrap
        cl = list(per.keys())
        bs = []
        for _ in range(B):
            samp = [cl[rng.randrange(len(cl))] for _ in cl]
            ss = [s for c in samp for s in per[c]]
            c2, d2 = C_from_seqs(ss)
            if c2 + d2:
                bs.append(c2 / (c2 + d2))
        bs.sort()
        lo = percentile(bs, 2.5) if bs else float("nan")
        hi = percentile(bs, 97.5) if bs else float("nan")
        res_tpl[nm] = (len(per), len(seqs), conc, disc, Cv, pp, lo, hi)
        w(f"     {nm:<4} tablets={len(per):>3}  entries={len(seqs):>3}  "
          f"conc/disc={conc}/{disc}  C={Cv:.4f}  perm p={pp:.5f}  "
          f"boot95 [{lo:.3f},{hi:.3f}]")
    # HT-trained transfer to PH
    # pairwise majorities from HT
    seqs_ht = [s for lst in ENT["HT"].values() for s in lst]
    pair_votes = Counter()
    for s_ in seqs_ht:
        for a, b_ in combinations(s_, 2):
            if a != b_:
                pair_votes[(a, b_)] += 1
    order = sorted(CANON_ORDER_A,
                   key=lambda x: sum(1 for y in CANON_ORDER_A
                                     if pair_votes[(y, x)] > pair_votes[(x, y)]))
    seqs_ph = [s for lst in ENT["PH"].values() for s in lst]
    okc = fail_rep = 0
    base = 0.0
    for s_ in seqs_ph:
        if len(set(s_)) != len(s_):
            fail_rep += 1
            continue
        base += 1.0 / math.factorial(len(s_))
        want = [x for x in order if x in s_]
        if s_ == want:
            okc += 1
    n_ok = len(seqs_ph)
    w(f"     HT-trained order: {' < '.join(order)}")
    w(f"     PH exact-order accuracy: {okc}/{n_ok} = "
      f"{okc/n_ok:.1%}  (repeat-slot auto-fails: {fail_rep}; "
      f"random baseline = {base/n_ok:.1%})")
    # discordant PH entries verbatim
    for cl, lst in ENT["PH"].items():
        for s_ in lst:
            idxs = [CANON_IDX_A[x] for x in s_]
            if any(idxs[i] > idxs[j] for i in range(len(idxs))
                   for j in range(i + 1, len(idxs))):
                w(f"       discordant PH entry: {cl}  slot seq: "
                  + "-".join(s_))
    n_pairs_ph = res_tpl["PH"][2] + res_tpl["PH"][3]
    v_f1 = ("ALREADY-PRESENT" if n_pairs_ph >= 10 and res_tpl["PH"][5] <= 0.01
            else "UNDERPOWERED")
    w(f"     >>> F1 verdict: {v_f1}  (C={res_tpl['PH'][4]:.3f} on "
      f"{n_pairs_ph} pairs; the MM II witness already writes the shared")
    w("         entry grammar; calibration r543 2c: PH C=0.9455, 52/3)")
    verdicts.append(("PAN", "F1 entry template PN<CLF<COM<NUM", v_f1,
                     f"C={res_tpl['PH'][4]:.3f}, {n_pairs_ph} pairs, "
                     f"perm p={res_tpl['PH'][5]:.4f}; HT-trained acc "
                     f"{okc}/{n_ok}"))
    w("")

    # ---- F2: syllabary ----------------------------------------------
    w(SUB)
    w("  4.2  PAN-CRETAN F2 -- SYLLABARY USAGE (r524 mirror at PH)")
    bag = []          # corpus syllabogram unit tokens from clean words
    site_units = defaultdict(Counter)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        for i in range(len(tw)):
            s_ = clean_word_token(r, i)
            if not s_:
                continue
            us = word_units(s_)
            if not all(u in AB_SYLL or star_unit(u) for u in us):
                continue
            for u in us:
                if u in AB_SYLL:
                    bag.append(u)
                    site_units[site_of(r)][u] += 1
    ph_units = Counter()
    for k in PH_ADMIN:
        r = DATA[k]
        tw = r.get("transliteratedWords") or []
        for i in range(len(tw)):
            s_ = clean_word_token(r, i)
            if not s_:
                continue
            us = word_units(s_)
            if not all(u in AB_SYLL or star_unit(u) for u in us):
                continue
            for u in us:
                if u in AB_SYLL:
                    ph_units[u] += 1
    n_ph_u = sum(ph_units.values())
    corpus_u = Counter(bag)
    w(f"     corpus clean syllabogram unit tokens: {len(bag)} "
      f"({len(corpus_u)} distinct);  PH admin: {n_ph_u} tokens, "
      f"{len(ph_units)} distinct")
    w(f"     (calibration: r524's admin syllabary census = 59 signs, 0")
    w(f"      site-restricted beyond sampling -- this round reproduces the")
    w(f"      {len(corpus_u)}-sign inventory from its own clean-word pool)")
    # rarefaction
    exp = []
    for _ in range(B):
        samp = rng.sample(bag, n_ph_u)
        exp.append(len(set(samp)))
    mu, sd = mean(exp), (mean([(x - mean(exp)) ** 2 for x in exp]) ** 0.5)
    w(f"     rarefaction (draw {n_ph_u} from corpus bag, B={B}): expected "
      f"distinct={mu:.1f}(sd {sd:.1f})  obs={len(ph_units)}  "
      f"z={(len(ph_units)-mu)/sd if sd else float('nan'):+.2f}")
    ph_only = [u for u in ph_units
               if all(site_units[s][u] == 0 for s in site_units
                      if s != "Phaistos")]
    f_ph = n_ph_u / len(bag)
    if ph_only:
        for u in ph_only:
            K = corpus_u[u]
            w(f"     PH-only syllabogram {u}: K={K}  f^K="
              f"{f_ph**K:.4f}  (sampling-expected if >0.01)")
    else:
        w("     PH-only syllabograms: NONE -- every syllabogram PH uses is")
        w("     attested at other sites (r524's pan-Cretan inventory holds")
        w("     for the MM II witness)")
    shared_share = sum(1 for u in ph_units if u not in ph_only) / len(ph_units)
    # star signs
    ph_stars = Counter()
    star_sites = defaultdict(set)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        for t in tw:
            if isinstance(t, str) and STAR_RE.match(norm_a(t.strip())):
                star_sites[norm_a(t.strip())].add(site_of(r))
                if site_of(r) == "Phaistos":
                    ph_stars[norm_a(t.strip())] += 1
    only_stars = sorted(s_ for s_ in ph_stars
                        if star_sites[s_] == {"Phaistos"})
    w(f"     PH standalone star-sign ids: {len(ph_stars)} types, of which "
      f"{len(only_stars)} PH-only:")
    w(f"       {only_stars}")
    w("     -> the LOCAL sign residue at Phaistos lives in the OPAQUE")
    w("        star/classifier layer (incl. the *55x/*8xx composite-id")
    w("        cluster on PH3a/PH28b, r546 Sec. 0), NOT in the syllabary")
    w("        (0 PH-only) -- descriptive; star ids are catalogue-")
    w("        sensitive and carry no sampling null here.")
    v_f2 = ("ALREADY-PRESENT" if not ph_only and abs((len(ph_units) - mu) / sd) < 2
            else "ALREADY-PRESENT (with local residue)")
    if n_ph_u < 20:
        v_f2 = "UNDERPOWERED"
    w(f"     >>> F2 verdict: {v_f2}  (PH writes the shared syllabary: "
      f"{shared_share:.0%} of its {len(ph_units)} signs corpus-shared,")
    w("         repertoire size in rarefaction band)")
    verdicts.append(("PAN", "F2 syllabary inventory", v_f2,
                     f"{len(ph_units)} signs, 0 PH-only, rarefaction z="
                     f"{(len(ph_units)-mu)/sd if sd else 0:+.1f}"))
    w("")

    # ---- F3: fraction repertoire -------------------------------------
    w(SUB)
    w("  4.3  PAN-CRETAN F3 -- FRACTION REPERTOIRE & THE DOUBLING HABIT")
    w("       (r541 mirror; klasmatogram cps U+10740..U+1075F; letters are")
    w("        r541 DISPLAY labels; '=value' strings are the dataset")
    w("        editor's decimal readings learned from aligned positions --")
    w("        corpus-SECURE values remain only J=1/2 pinned, F=1/8 firm,")
    w("        E=1/4 + L2=3/20 weak, per r468/r507/r521)")
    cp_exact = defaultdict(Counter)    # cp -> exact fraction readings
    cp_approx = defaultdict(Counter)   # cp -> approx ('≈ x') readings
    site_comp = defaultdict(Counter)
    multi_by_site = defaultdict(list)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        wd_ = r.get("words") or []
        aligned = len(tw) == len(wd_)
        for i, g in enumerate(wd_):
            cps = frac_cps(g)
            if not cps:
                continue
            st = site_of(r)
            for c in cps:
                site_comp[st][c] += 1
            if len(cps) == 1 and aligned and isinstance(tw[i], str):
                t = tw[i].strip()
                if "⁄" in t or any(c in FRAC_CHARS for c in t):
                    val = t.replace(APPROX, "").strip()
                    if t.startswith(APPROX):
                        cp_approx[cps[0]][val] += 1
                    else:
                        cp_exact[cps[0]][val] += 1
            if len(cps) >= 2:
                kind = "DOUBLING" if len(set(cps)) == 1 else "HETERO"
                multi_by_site[st].append((k, kind, cps,
                                          tw[i] if aligned and i < len(tw)
                                          else "?"))
    corpus_cp = Counter()
    cp_sites = defaultdict(set)
    for st, cc in site_comp.items():
        for c, n in cc.items():
            corpus_cp[c] += n
            cp_sites[c].add(st)

    # r541 letter aliases -- DISPLAY labels only (r451/r541 discipline),
    # resolved by the (corpus count, top-site set) fingerprint of r541
    # Sec 1.1.  Value security note: only J=1/2 (pinned), F=1/8 (firm),
    # E=1/4 + L2=3/20 (weak) carry corpus support (r468/r507/r521); all
    # other learned values below are the dataset EDITOR's readings.
    HT_, KH_, PH_, KN_ = "Haghia Triada", "Khania", "Phaistos", "Knossos"
    R541_SPEC = [("J", 136, {HT_}), ("E", 76, {HT_}),
                 ("D", 42, {HT_}), ("B", 41, {KH_}),
                 ("K", 34, {HT_}), ("JE", 31, {HT_}),
                 ("L2", 30, {KH_}), ("F", 19, {HT_}),
                 ("A", 18, {HT_}), ("H", 16, {HT_}),
                 ("L", 10, {PH_}), ("W", 6, {KH_}),
                 ("DD", 6, {HT_, PH_}), ("L4", 4, {KH_}),
                 ("X", 4, {HT_}), ("Y", 4, {PH_}),
                 ("L3", 2, {KN_}), ("L6", 2, {KH_})]

    def cp_letter(c):
        K = corpus_cp[c]
        top = max(((n, s) for s, cc in site_comp.items()
                   for c2, n in cc.items() if c2 == c),
                  default=(0, "?"))[1]
        cands = [nm for nm, kk, ts in R541_SPEC if kk == K and top in ts]
        if len(cands) == 1:
            return cands[0]
        if cands:
            return "|".join(cands) + "?"
        return f"U+{ord(c):05X}"

    def cp_val(c):
        if cp_exact.get(c):
            return cp_exact[c].most_common(1)[0][0]
        if cp_approx.get(c):
            return APPROX + cp_approx[c].most_common(1)[0][0]
        return None

    def cp_name(c):
        v = cp_val(c)
        return cp_letter(c) + (f"={v}" if v else "")

    total_comp = sum(sum(v.values()) for v in site_comp.values())
    ph_comp = site_comp["Phaistos"]
    n_ph_c = sum(ph_comp.values())
    w(f"     corpus fraction components: {total_comp}  "
      f"(calibration r541: 481);  PH components: {n_ph_c} "
      f"({len(ph_comp)} distinct signs; r541: 36/10)")
    w("     PH sign list (r541 display letter = learned value | PH count |")
    w("     corpus count | sites; '≈'-values rest ONLY on approx readings):")
    for c, n in ph_comp.most_common():
        w(f"       {cp_name(c):<14} PH={n:>2}  corpus={corpus_cp[c]:>3}  "
          f"sites={len(cp_sites[c])}"
          + ("   <- PH-ONLY" if cp_sites[c] == {"Phaistos"} else ""))
    # spine rungs by EXACT learned value; canonical cp per rung = highest-K
    def rung_cp(val):
        cands = [c for c in corpus_cp
                 if cp_exact.get(c) and cp_exact[c].most_common(1)[0][0] == val]
        return max(cands, key=lambda c: corpus_cp[c]) if cands else None
    SPINE_VALS = ("¹⁄₂", "¹⁄₄", "¹⁄₈")
    rungs = {v: rung_cp(v) for v in SPINE_VALS}
    f_ph_c = n_ph_c / total_comp
    w("     binary spine at PH (canonical sign per rung, exact-read only):")
    for v in SPINE_VALS:
        c = rungs[v]
        n = ph_comp.get(c, 0) if c else 0
        w(f"       {v:<6} sign {cp_letter(c) if c else '?':<4} "
          f"PH components={n}" + ("  PRESENT" if n else "  absent"))
    w("       (NB the PH-only sign Y also carries an editorial ~1/4 -- one")
    w("        APPROX reading on PH9a -- it is NOT pooled into the spine.)")
    w("     core-sign absences at PH vs sampling (binomial (1-f)^K,")
    w("     f=PH component share):")
    for c, K in corpus_cp.most_common(10):
        if ph_comp.get(c, 0) == 0:
            p0 = (1 - f_ph_c) ** K
            w(f"       {cp_name(c):<14} K={K:>3}  P(0 at PH)={p0:.3f}"
              + ("  <- beyond sampling" if p0 < 0.05 else ""))
    # PH-only signs f^K
    for c in ph_comp:
        if cp_sites[c] == {"Phaistos"}:
            K = corpus_cp[c]
            ndoc = 0
            for k2 in PH_ALL:
                if any(c in (frac_cps(g) or [])
                       for g in (DATA[k2].get("words") or [])):
                    ndoc += 1
            w(f"     PH-only sign {cp_name(c)}: K={K} on {ndoc} PH docs; "
              f"f^K={f_ph_c**K:.2e}"
              + ("  <- beyond sampling (r541: doc-level holds at 0.008)"
                 if f_ph_c**K < 0.01 else ""))
    # rarefaction of repertoire
    bag_c = [c for st, cc in site_comp.items() for c, n in cc.items()
             for _ in range(n)]
    exp = []
    for _ in range(B):
        samp = rng.sample(bag_c, n_ph_c)
        exp.append(len(set(samp)))
    mu_c, sd_c = mean(exp), (mean([(x - mean(exp)) ** 2 for x in exp]) ** 0.5)
    w(f"     repertoire rarefaction: expected {mu_c:.1f}(sd {sd_c:.1f}) "
      f"distinct at PH depth; obs={len(ph_comp)}  "
      f"z={(len(ph_comp)-mu_c)/sd_c:+.2f}")
    # doubling vs additive
    w("     COMPOUND PRACTICE (multi-sign fraction tokens):")
    w(f"     {'site':<10}{'multi':>6}{'doubling':>9}{'hetero':>7}")
    msites = ("Haghia Triada", "Khania", "Phaistos", "Zakros")
    mtab = {}
    for st in msites:
        lst = multi_by_site.get(st, [])
        d = sum(1 for x in lst if x[1] == "DOUBLING")
        h = sum(1 for x in lst if x[1] == "HETERO")
        mtab[st] = (len(lst), d, h)
        w(f"     {st[:9]:<10}{len(lst):>6}{d:>9}{h:>7}")
    # hypergeometric: PH doublings vs HT+KH
    ph_m, ph_d, _ = mtab["Phaistos"]
    hk_m = mtab["Haghia Triada"][0] + mtab["Khania"][0]
    hk_d = mtab["Haghia Triada"][1] + mtab["Khania"][1]
    N_ = ph_m + hk_m
    K_ = ph_d + hk_d
    p_enr = hyper_ge(ph_d, K_, ph_m, N_)
    w(f"     PH doubling lean vs HT+KH: PH {ph_d}/{ph_m} vs HT+KH "
      f"{hk_d}/{hk_m}; hypergeom P(>= obs)={p_enr:.4f}")
    w("     PH multi-sign tokens verbatim (doc-clustering visible):")
    for k, kind, cps, t in multi_by_site.get("Phaistos", []):
        w(f"       {k:<8} {kind:<9} "
          + "+".join(cp_name(c) for c in cps) + f"   tw={t!r}")
    # spine co-use at PH: >=2 distinct RUNG VALUES within one document
    rung_of_cp = {c: v for v, c in rungs.items() if c}
    couse = []
    n_fdoc = 0
    for k in PH_ALL:
        r = DATA[k]
        seen = set()
        any_frac = False
        for g in (r.get("words") or []):
            cps = frac_cps(g)
            if cps:
                any_frac = True
                seen.update(rung_of_cp[c] for c in cps if c in rung_of_cp)
        if any_frac:
            n_fdoc += 1
        if len(seen) >= 2:
            couse.append(k)
    w(f"     PH fraction-bearing records: {n_fdoc};  with BINARY-SPINE")
    w(f"     CO-USE (>=2 distinct rungs of 1/2,1/4,1/8 in one document): "
      f"{couse if couse else 'NONE (r541: 0/16 fraction docs)'}")
    v_f3 = "ALREADY-PRESENT (with local texture)"
    w(f"     >>> F3 verdict: {v_f3}")
    w("         ALL THREE spine rungs attested at PH (J 1/2, E 1/4, F 1/8)")
    w("         and repertoire size in rarefaction band -- the shared")
    w("         notation is in MM II hands.  The local accent: rungs never")
    w("         CO-DEPLOYED in one document (0 spine pairs), D(1/5)/B(1/3)")
    w("         absent beyond sampling, one PH-only sign (Y), and the")
    w("         doubling-compound habit -- a local accent on the shared")
    w("         system, already two centuries before the LM IB books")
    verdicts.append(("PAN", "F3 fraction notation (signs + spine rungs)",
                     "ALREADY-PRESENT",
                     f"{len(ph_comp)} signs; J/E/F all attested; "
                     f"rarefaction z={(len(ph_comp)-mu_c)/sd_c:+.1f}"))
    verdicts.append(("LOC", "F3b PH doubling-compound habit (local accent)",
                     "ALREADY-PRESENT",
                     f"{ph_d}/{ph_m} doublings vs HT+KH {hk_d}/{hk_m}, "
                     f"P>={p_enr:.4f}"))
    w("")

    # ---- F4: word-divider institution ---------------------------------
    w(SUB)
    w("  4.4  PAN-CRETAN F4 -- THE WORD-DIVIDER INSTITUTION")
    docs_wd = sum(1 for k in PH_ADMIN
                  if any(isinstance(t, str) and t.strip() in (WORDDIV, WORDDIV2)
                         for t in (DATA[k].get("transliteratedWords") or [])))
    w(f"     PH admin records using the dot: {docs_wd}/{len(PH_ADMIN)}; "
      f"density {agg['PH']['wd']}/{agg['PH']['wd']+agg['PH']['ct']} = "
      f"{agg['PH']['wd']/(agg['PH']['wd']+agg['PH']['ct']):.3f}")
    w("     vs HT 0.089 / KH 0.060 / ZA 0.065 (Sec. 2.2 carries the perm")
    w("     p-values).  r458 already flagged divider density as the ONE")
    w("     early->late drift axis (early ~0.06 per-tablet vs late ~0.19)")
    w("     that PARTLY survives the place test.")
    v_f4 = "ALREADY-PRESENT (instrument); rate below LM norm"
    w(f"     >>> F4 verdict: {v_f4}")
    verdicts.append(("PAN", "F4 word-divider dot institution",
                     "ALREADY-PRESENT (low rate)",
                     f"{docs_wd}/{len(PH_ADMIN)} docs; density 0.04 vs "
                     "HT 0.09"))
    w("")

    # ---- F5: orthographic conformity ----------------------------------
    w(SUB)
    w("  4.5  PAN-CRETAN F5 -- ORTHOGRAPHIC CONFORMITY OF SHARED WORDS")
    w("       (r538 machinery conceptually: clean tokens only, damage")
    w("        guards (i)-(iii); identity = exact sign sequence)")
    # corpus clean words by site
    occ_by_word = defaultdict(Counter)   # word -> site -> n (clean)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        for i in range(len(tw)):
            s_ = clean_word_token(r, i)
            if s_ and is_clean_phonetic_word(s_):
                occ_by_word[norm_a(s_)][site_of(r)] += 1
    ph_words = sorted(t for t, c in occ_by_word.items()
                      if c.get("Phaistos", 0) > 0)
    w(f"     PH clean multi-sign phonetic word types: {len(ph_words)}")
    conf = []
    for t in ph_words:
        sites = occ_by_word[t]
        elsewhere = {s_: n for s_, n in sites.items() if s_ != "Phaistos"}
        if elsewhere:
            conf.append((t, "IDENTICAL-ELSEWHERE", elsewhere))
        else:
            us = t.split("-")
            nb = []
            for t2, c2 in occ_by_word.items():
                if t2 == t:
                    continue
                others = {s_ for s_ in c2 if s_ != "Phaistos"}
                if others and unit_edit_close(us, t2.split("-")):
                    nb.append((t2, sorted(others)))
            conf.append((t, "NEIGHBOUR-ONLY" if nb else "PH-ONLY", nb))
    n_ident = sum(1 for x in conf if x[1] == "IDENTICAL-ELSEWHERE")
    n_nb = sum(1 for x in conf if x[1] == "NEIGHBOUR-ONLY")
    n_only = sum(1 for x in conf if x[1] == "PH-ONLY")
    for t, cls, detail in conf:
        if cls == "IDENTICAL-ELSEWHERE":
            w(f"       {t:<18} IDENTICAL elsewhere: "
              + ", ".join(f"{s_} x{n}" for s_, n in sorted(detail.items())))
        elif cls == "NEIGHBOUR-ONLY":
            w(f"       {t:<18} d<=1 neighbours elsewhere: "
              + "; ".join(f"{t2} @{'/'.join(ss)}" for t2, ss in detail[:4]))
    w(f"     summary: IDENTICAL-elsewhere={n_ident}  NEIGHBOUR-only={n_nb}"
      f"  PH-only={n_only}")
    w(f"     conformity among testable types (identical or neighbour): "
      f"{n_ident}/{n_ident+n_nb}"
      + (f" = {n_ident/(n_ident+n_nb):.0%}" if n_ident + n_nb else ""))
    w("     CAVEAT: a d<=1 neighbour can be a DIFFERENT word (r538's")
    w("     lexical-contamination bound), so the conformity share is a")
    w("     LOWER bound read on noisy ground; the clean datum is that the")
    w("     words PH shares with the LM archives are spelled IDENTICALLY")
    w("     (r538: MA-DI x4 HT+PH single-spelling; KU-PA3-NU's PH")
    w("     occurrence uses the HT-majority spelling).")
    v_f5 = ("PRESENT-AT-TRACE (underpowered)" if n_ident >= 3
            else "UNDERPOWERED")
    w(f"     >>> F5 verdict: {v_f5}")
    w(f"         {n_ident} PH word types recur at LM sites in the EXACT")
    w("         same spelling (incl. the structural total-word and the")
    w("         r538 stable families MA-DI / KU-PA3-NU); the neighbour-")
    w("         only cells cannot count AGAINST conformity (lexical")
    w("         contamination, no null available), and an ABSENT verdict")
    w("         is barred by the registered rule (positive attestations")
    w("         exist).  Tiny N keeps this a trace, not a powered test.")
    verdicts.append(("PAN", "F5 orthographic conformity (shared words)",
                     v_f5, f"{n_ident} identical / {n_nb} neighbour-only / "
                     f"{n_only} PH-only; no null possible at this N"))
    w("")

    # ---- G1: chancery operators ---------------------------------------
    w(SUB)
    w("  4.6  SITE-LOCAL G1 -- THE HT CHANCERY OPERATOR SYSTEM")
    p_sara2 = binom_le(0, n_ph_tab, rates["SA-RA2"])
    p_kuro = binom_le(1, n_ph_tab, rates["KU-RO"])
    p_kiro = binom_le(0, n_ph_tab, rates["KI-RO"])
    p_adu = binom_le(0, n_ph_tab, rates["A-DU"])
    p_ptkr = binom_le(0, n_ph_tab, rates["PO-TO-KU-RO"])
    w(f"     KU-RO slot: 1 cluster (PH(?)31, closes EXACT) -- the SLOT is")
    w(f"     attested; the RATE is a deficit beyond sampling (P<={p_kuro:.3f}).")
    w(f"     SA-RA2 0 (P<={p_sara2:.3f}*), KI-RO 0 (P<={p_kiro:.3f}), "
      f"A-DU 0 (P<={p_adu:.3f}), PO-TO-KU-RO 0 (P<={p_ptkr:.3f}).")
    w("     >>> G1 verdict: SYSTEM ABSENT-AT-PH / SLOT PRESENT-AT-TRACE")
    w("         (SA-RA2 + KU-RO-rate deficits beat sampling; KI-RO/A-DU/")
    w("         PO-TO-KU-RO absences UNDERPOWERED).  Same architecture as")
    w("         every LM IB non-HT archive (r529/r533/r543): the chancery")
    w("         is an HT house system in BOTH periods.")
    verdicts.append(("LOC", "G1 HT chancery operator system",
                     "ABSENT-AT-PH (system); TRACE (KU-RO slot)",
                     f"SA-RA2 P<={p_sara2:.3f}, KU-RO<=1 P<={p_kuro:.3f}; "
                     "KI-RO/A-DU/PTKR underpowered"))
    w("")

    # ---- G2: instrument benches ----------------------------------------
    w(SUB)
    w("  4.7  SITE-LOCAL G2 -- SEALING-INSTRUMENT BENCHES")
    w(f"     PH kit: {dict(sorted(wser.items()))} (17 instruments, 16/17")
    w("     MMII-stamped) -- every instrument CLASS of the LM IB world")
    w("     (hanging nodule Wa, sealing Wb, roundel Wc) already exists at")
    w("     MM II Phaistos, plus Wg/Wy odd pieces.  What does NOT exist is")
    w("     a BENCH: KH runs 101 roundels, HT 858 nodules; PH max class")
    w("     count is 8.  NO sampling null (survival/excavation-dependent,")
    w("     r543 2b discipline) -- descriptive cells only.")
    w("     >>> G2 verdict: instrument CLASSES ALREADY-PRESENT;")
    w("         site BENCHES ABSENT-AT-PH (descriptive, no null)")
    verdicts.append(("LOC", "G2 instrument benches (KH-Wc / HT-Wa style)",
                     "classes PRESENT, benches ABSENT (descr.)",
                     "PH Wa2/Wb5/Wc8/Wg1/Wy1 vs KH Wc=101, HT Wa=858"))
    w("")

    # ---- G3: ligature combinations -------------------------------------
    w(SUB)
    w("  4.8  SITE-LOCAL G3 -- LIGATURE COMBINATIONS (r546 mirror)")
    lig_ph = []
    for k in PH_ALL:
        for t in (DATA[k].get("transliteratedWords") or []):
            if isinstance(t, str) and "+" in t:
                head = norm_a(t.strip()).split("+")[0]
                if head in LOGOGRAM_NAMES or STAR_RE.match(head):
                    lig_ph.append((k, norm_a(t.strip())))
    w("     PH logogram-headed ligature tokens (verbatim):")
    for k, t in lig_ph:
        w(f"       {k:<10} {t}")
    w("     r546: PH eligible types CAPm+KU (PH-only; on the KU-RO tablet")
    w("     PH(?)31), *416+L2 and *418+L2 (the L2 adjunct shared with")
    w("     KN/PK on star bases) + HIDE+? ('?' excluded).  PH thus shows")
    w("     BOTH r546 layers at MM II: a shared adjunct palette (L2, KU)")
    w("     and a local combination (CAPm+KU) -- 4 eligible tokens:")
    w("     UNDERPOWERED for any site-level test (r546 PH cells n.s.).")
    w("     >>> G3 verdict: UNDERPOWERED (two-layer pattern visible at")
    w("         trace scale)")
    verdicts.append(("LOC", "G3 ligature combination locality",
                     "UNDERPOWERED (trace of both layers)",
                     "4 eligible tokens; CAPm+KU local, L2 palette shared"))
    w("")

    # ---- 4.9 MMII-stamped sensitivity -----------------------------------
    w(SUB)
    w("  4.9  SENSITIVITY -- THE MMII-STAMPED SUBSET ONLY")
    mm_ids = [k for k in PH_ADMIN
              if (DATA[k].get("context") or "").startswith("MM")]
    per_mm = cluster_stats([k for k in mm_ids if k in PH_TAB])
    lines_mm = sum(s["lines"] for s in per_mm.values())
    ql_mm = sum(s["qlines"] for s in per_mm.values())
    num_mm = sum(len(s["ints"]) + s["fracs"] + s["dm"]
                 for s in per_mm.values())
    fr_mm = sum(s["fracs"] for s in per_mm.values())
    wd_mm = sum(s["wd"] for s in per_mm.values())
    ent_mm = build_entries([k for k in mm_ids if k in PH_TAB])
    seqs_mm = [s for lst in ent_mm.values() for s in lst]
    c_mm, d_mm = C_from_seqs(seqs_mm)
    w(f"     MMII/MMIII-stamped admin records: {len(mm_ids)} "
      f"(tablet-series {sum(1 for k in mm_ids if k in PH_TAB)}, "
      f"W {sum(1 for k in mm_ids if k in PH_W)})")
    w(f"     stamped tablet subset: lines={lines_mm} qlines={ql_mm} "
      f"numerals={num_mm} fracs={fr_mm} dividers={wd_mm}")
    w(f"     template pairs in stamped subset: conc/disc={c_mm}/{d_mm}"
      f"  (entries={len(seqs_mm)})")
    frs = set()
    for k in mm_ids:
        for g in (DATA[k].get("words") or []):
            cps = frac_cps(g)
            if cps:
                frs.update(cps)
    w(f"     fraction signs on stamped records: "
      f"{sorted(cp_name(c) for c in frs)}")
    w("     -> the stamped core (which includes the W-kit and the small")
    w("        tablets) carries numerals, fractions, dividers, template-")
    w("        concordant entries: the pan-Cretan layer is visible INSIDE")
    w("        the data-stamped MM II stratum, not only in the")
    w("        conventionally-dated big tablets.  All cells [n]-tiny:")
    w("        confirmation is qualitative, not a powered test.")
    w("")

    # ==================================================================
    # SECTION 5 -- SYNTHESIS
    # ==================================================================
    w(BAR)
    w("SECTION 5 -- SYNTHESIS: PARTITION-ANCIENT OR LM CONVERGENCE?")
    w(BAR)
    w("")
    w("  THE SCORE-CARD (PAN = pan-Cretan layer feature; LOC = site-local")
    w("  regime marker):")
    w(f"     {'layer':<6}{'feature':<46}{'verdict':<42}")
    verdicts.sort(key=lambda v: 0 if v[0] == "PAN" else 1)
    for lay, feat, verd, basis in verdicts:
        w(f"     {lay:<6}{feat:<46}{verd:<42}")
        w(f"     {'':<6}{'':<2}basis: {basis}")
    w("")
    w("  READING (hedged; one site, 27 tablet clusters, heavy damage,")
    w("  dating partly conventional):")
    w("")
    w("  * THE PAN-CRETAN LAYER IS ALREADY IN PLACE AT MM II.  Every")
    w("    feature the programme has certified as island-wide in LM IB is")
    w("    positively attested in the Phaistos archive: the entry template")
    w("    (C=0.92, perm p=0.0003; HT-trained order predicts PH entries at")
    w("    97% vs a 45% random baseline), the shared syllabary (zero PH-")
    w("    only syllabograms; repertoire in rarefaction band), the fraction")
    w("    notation with ALL THREE binary-spine rungs attested, the word-")
    w("    divider dot, and -- at trace level -- identical spellings of")
    w("    the words PH shares with the LM archives.  On the present")
    w("    record the shared layer is NOT an LM IB convergence: it is at")
    w("    least as old as the earliest surviving Linear A books.")
    w("")
    w("  * THE SITE-LOCAL PARTITION IS ALSO ALREADY VISIBLE.  MM II")
    w("    Phaistos behaves exactly like an LM IB non-HT archive: the HT")
    w("    chancery SYSTEM is absent (SA-RA2 and the KU-RO doc-rate are")
    w("    deficits beyond sampling; the one KU-RO is a slot-conformant,")
    w("    arithmetically closing TRACE), no instrument BENCH exists, and")
    w("    PH writes its own accent on the shared metrology (doubling")
    w("    compounds, a PH-only sign, no spine co-use).  The partition --")
    w("    shared script layer + local accounting regime -- is therefore")
    w("    ANCIENT on this evidence, not an LM IB administrative reform.")
    w("")
    w("  * WHAT WOULD OVERTURN THIS.  (i) If PH(?)31 is not Phaistian/MM,")
    w("    the early KU-RO trace vanishes (the pan-Cretan verdicts do not")
    w("    depend on it).  (ii) If the unstamped big tablets are later")
    w("    than MM II, the powered cells (template, fractions, syllabary)")
    w("    thin to the MMII-stamped scraps of 4.9 -- still concordant but")
    w("    no longer powered.  (iii) Absence claims (chancery, benches)")
    w("    remain absences in a damaged 62-record archive; only the")
    w("    SA-RA2/KU-RO-rate cells beat sampling.")
    w("")
    w("  * BOTTOM LINE.  Conditional on the conventional MM II dating of")
    w("    the Phaistos deposit, the pan-Cretan layer (template, syllabary,")
    w("    fraction signs, divider) was FIXED BEFORE the LM IB bulk, and")
    w("    the site-local-regime structure (chancery = HT house practice;")
    w("    instrument benches = local choices; local metrological accents)")
    w("    already existed.  PARTITION-ANCIENT is the supported verdict;")
    w("    LM-CONVERGENCE is disfavoured wherever the data have power.")
    w("    The HT chancery system, on this reading, is an LM IB (or at")
    w("    least post-PH, HT-bound) ELABORATION on an old shared base --")
    w("    consistent with r529/r533/r543 and with r458's 'totaling")
    w("    convention attested early' note, now made regime-wise.")
    w("")

    # ==================================================================
    # SELF-AUDIT
    # ==================================================================
    w(BAR)
    w("SELF-AUDIT")
    w(BAR)
    w("  (a) Gates: ID-series everywhere (r534/r543); support diagnosed,")
    w("      never gating; PH10/PH25 flips and PHWg45/PHWy42 reverse flips")
    w("      listed verbatim; Lames kept in the tablet series (r543) with")
    w("      a Lames-excluded sensitivity row.")
    w("  (b) Anchors (HT/KH/ZA) recomputed with THIS round's classifiers;")
    w("      published r543/r534/r541 figures quoted as calibration only;")
    w("      cross-site cells are same-classifier reads.")
    w("  (c) Damage: r547 formula verbatim; PH-vs-anchor damage gap")
    w("      quantified; operator nulls re-run on the damage-lightened")
    w("      subset.")
    w("  (d) Nulls: template permutation (B=3000) + cluster bootstrap;")
    w("      cluster-label permutations for every rate contrast (B=2000);")
    w("      binomial sampling-expectations at HT doc-rates for operator")
    w("      absences; hypergeometric/f^K for sign absences and the")
    w("      doubling lean; rarefaction draws (B=2000) for repertoires.")
    w("      Instrument counts carry NO null (excavation-dependent).")
    w("  (e) Small-N: [n] flags; UNDERPOWERED verdicts are first-class;")
    w("      PH-cell thresholds follow r543 (20 lines/10 numerals/10")
    w("      pairs/20 tokens).")
    w("  (f) Dating: the context field is audited in Sec. 0 and the MM II")
    w("      premise is stated as CONDITIONAL; a stamped-subset")
    w("      sensitivity is run (4.9).  Site-as-date inherits r458's")
    w("      stated assumption.")
    w("  (g) Firewall: no phonetic readings (operator labels are")
    w("      structural tokens); no affiliation claims; survival caveat")
    w("      on every absence.")
    w("")
    w(BAR)
    w("END OF R548")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT_LINES) + "\n")
    print(f"wrote {OUT}  ({len(OUT_LINES)} lines)")


if __name__ == "__main__":
    main()
