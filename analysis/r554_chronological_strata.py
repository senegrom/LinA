"""R554 -- THE CHRONOLOGICAL STRATA
       corpus-wide census of the context/period field + stratified
       persistence tests MM II -> LM IB.

PRIOR WORK (read first): r548 (the field discovery: PH 25 MMII + 3 MMIII
stamps, zero LM; only 9/45 PH tablet records stamped; PARTITION-ANCIENT
verdict), r458 (diachronic axis -- used SITE-AS-DATE proxy, EARLY=PH+PE;
the context field only as a pooled cross-check; verdict 'flat'), r549
(all dated KN roundels MMIIIB; roundel-bench chronology), r524 (site sign
repertoires, rarefaction machinery), r543 (minor-site regime matrix,
ID-series gate corpus-wide), r547 (damage protocol), r541 (fraction
geography, display letters), r538 (clean-word guards, unit-edit rule).

WHAT IS NEW IN R554.  (i) The first full SCHEMA ENUMERATION of the
lineara.xyz record format (r548 audited only `context`; r458 predates the
gate) and the first corpus-wide CENSUS of every dating-relevant field:
stamps by site x period x support x ID-series x register, dated shares,
single-period vs mixed archives, mis-stamp/surprise audit.  (ii) The
first explicit STRATA DEFINITION on the data's own field (EARLY=MM-
stamped / LATE=LM I-stamped / POST / UNSTAMPED) with the selection biases
stated.  (iii) The first stratified PERSISTENCE TESTS run on stamped
records only: lexicon survival with a late-internal sampling null and
split-half controls, sign survival (syllabary + fractions + logogram
heads) vs sampling nulls, format survival (template, dividers, numeral
practice), instrument classes per stratum incl. the roundel question
(r549).  (iv) The first MMIII-BRIDGE dossier (all 16 records verbatim).
(v) The first Lames-vs-tablet document-form test (r548 kept Lames with a
sensitivity; here they are the object).

METHOD.  Python stdlib only.  Seed=554.  Permutations/draws >=2000
(template null 3000).  R464 numeral guard in every numeral parse (sign
letters, *NNN ids, subscript digits are NEVER numerals; NEW declared
refinement: a bare approx-marker token (just the symbol) is not a
numeral either -- delta vs r548 noted where it bites).  Zakros ID-series
gate (r529 gate B) wherever ZA enters: the generic series parser reads
ZA\\d+ as TABLET regardless of the support field.  r547 damage protocol
(lacuna cp; '[?]'/'?' = reading uncertainty, NOT damage; '+[ ]' = lost
ligature member).  Faces merged to physical-document clusters for every
resampling unit.  Stamped cells are SMALL: aggressive [n] flags;
UNDERPOWERED is a first-class verdict.  FIREWALL: script/administrative-
tradition claims only; operator/formula labels are structural tokens; no
phonetic readings; no affiliation claims.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r554_chronological_strata_results.txt"

SEED = 554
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
# STATS HELPERS (r529/r534/r548 conventions)
# =====================================================================
def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def sd_of(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5


def median(xs):
    if not xs:
        return float("nan")
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def hyper_pmf(k, K, n, N):
    if k < max(0, n + K - N) or k > min(K, n):
        return 0.0
    return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)


def hyper_le(k, K, n, N):
    return min(1.0, sum(hyper_pmf(j, K, n, N) for j in range(0, k + 1)))


def hyper_ge(k, K, n, N):
    return min(1.0, sum(hyper_pmf(j, K, n, N) for j in range(k, min(K, n) + 1)))


def fisher_two_sided(a, b, c, d):
    """2x2 [[a,b],[c,d]] two-sided Fisher (sum of pmf <= pmf(obs))."""
    K, N, n = a + b, a + b + c + d, a + c
    p_obs = hyper_pmf(a, K, n, N)
    tot = 0.0
    for j in range(0, min(K, n) + 1):
        pj = hyper_pmf(j, K, n, N)
        if pj <= p_obs + 1e-12:
            tot += pj
    return min(1.0, tot)


def cluster_perm_rate(numden_a, numden_b, rng, B_=B):
    """Two-sided cluster-label permutation on pooled rates."""
    def rate(lst):
        sn = sum(x[0] for x in lst)
        sdn = sum(x[1] for x in lst)
        return sn / sdn if sdn else float("nan")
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
# GENERIC ID-SERIES PARSE (r543 gate, corpus-wide; support DIAGNOSED,
# never gating; ZA gate B falls out automatically: ZA\d+ = TAB)
# =====================================================================
def series_any(tid: str):
    t = tid.replace("(?)", "")
    m = re.match(r"^([A-Z]+?)(W|Z)([a-z])", t)
    if m:
        return (m.group(2), m.group(3))
    if re.match(r"^[A-Z]+\d", t):
        return ("TAB",)
    return None


def register_of(tid: str) -> str:
    s = series_any(tid)
    if s is None:
        return "UNPARSED"
    if s == ("TAB",) or s[0] == "W":
        return "ADMIN"
    return "OBJECT"


def cluster_of(tid: str) -> str:
    return re.sub(r"(?<=\d)[a-e]$", "", tid)


def series_label(tid: str) -> str:
    s = series_any(tid)
    if s is None:
        return "UNPARSED"
    if s == ("TAB",):
        return "TAB"
    return s[0] + s[1]


# =====================================================================
# PHASE / STRATUM ASSIGNMENT (registered before any test)
# =====================================================================
STRATUM_OF = {
    "MMII": "EARLY", "MMIII": "EARLY", "MMIIIA": "EARLY", "MMIIIB": "EARLY",
    "MMIA": "SUSPECT",
    "LMIA": "LATE", "LMI": "LATE", "LMIB": "LATE", "LBI": "LATE",
    "LMIIIA": "POST", "Geometric": "POST",
    "": "UNSTAMPED",
}
SUBSTRATUM_OF = {
    "MMII": "MMII-CORE", "MMIII": "MMIII-BRIDGE", "MMIIIA": "MMIII-BRIDGE",
    "MMIIIB": "MMIII-BRIDGE",
    "LMIA": "LMI-EARLY", "LMI": "LMI-EARLY",
    "LMIB": "LMIB-BULK", "LBI": "LMIB-BULK",
}


def ctx_of(rec) -> str:
    return (rec.get("context") or "").strip()


def stratum_of(rec) -> str:
    return STRATUM_OF.get(ctx_of(rec), "UNSTAMPED")


# =====================================================================
# DAMAGE SCORE (r547 census_doc, verbatim via r548)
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


# =====================================================================
# TOKEN MACHINERY (r529->r548 audited implementations)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
PUNCT_A = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUBD = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
        "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
TOTAL_WORDS_A = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
SARA2 = {"SA-RA2"}
OPERATOR_FAMILY = TOTAL_WORDS_A | SARA2 | {"A-DU"}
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
TOPONYM_CAND = {"PA-I-TO", "SU-KI-RI-TA", "SE-TO-I-JA", "KU-NI-SU"}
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
    if s == APPROX:                                     # r554 refinement:
        return False                                    # bare approx-marker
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
    """cluster -> list of collapsed slot sequences (r478/r489 rule)."""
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
                per[cluster_of(tid)].append((tid, coll))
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


def template_perm_p(seqs, rng, B_=B_TPL):
    conc, disc = C_from_seqs(seqs)
    tot = conc + disc
    if tot == 0:
        return conc, disc, None
    obs = conc / tot
    cnt = 0
    for _ in range(B_):
        c2 = d2 = 0
        for s in seqs:
            t = list(s)
            rng.shuffle(t)
            cc, dd = C_from_seqs([t])
            c2 += cc; d2 += dd
        if (c2 / (c2 + d2) if (c2 + d2) else 0.0) >= obs - 1e-12:
            cnt += 1
    return conc, disc, (cnt + 1) / (B_ + 1)


# ---- logography-lean classifier (r530-simplified, via r548) ---------
LOGOGRAM_NAMES = {"VIN", "GRA", "CYP", "OLE", "OLIV", "AROM", "CAP", "GAL",
                  "VAS", "VS", "VIR", "BOS", "OVIS", "SUS", "TELA", "HIDE",
                  "OLIVm", "VINa", "VINb", "MUL", "EQU", "LANA", "FIC",
                  "FAR", "CAPm", "TEL"}
STAR_RE = re.compile(r"^\*\d{1,3}[A-Za-z]?$")


def star_unit(u):
    return bool(STAR_RE.match(u))


def logix_class(tok):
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
        return "AMBIG"
    if any(u in LOGOGRAM_NAMES or u in COMMODITY_HEADS_A for u in units):
        return "MIXED"
    if all(u in AB_SYLL or star_unit(u) for u in units):
        return "PHONO"
    return "MIXED"


# ---- clean-word machinery (r538-lite guards, via r548) --------------
ALLOWED_CH = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-*₂₃")


def clean_word_token(rec, i):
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


def is_clean_phonetic_word(s, min_units=2):
    us = norm_a(s).split("-")
    if len(us) < min_units:
        return False
    return all(u in AB_SYLL or star_unit(u) for u in us)


def unit_edit_close(a_units, b_units):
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


# ---- fraction-glyph machinery (r541 conventions, via r548) ----------
def frac_cps(tok):
    if not isinstance(tok, str):
        return None
    body = [c for c in tok if c != DAMAGE and not c.isspace()]
    if not body:
        return None
    if all(0x10740 <= ord(c) <= 0x1075F for c in body):
        return body
    return None


# ---- libation-formula family (structural token family; firewall:
#      these are recurring TOKEN SEQUENCES, no reading claimed) -------
def formula_family(t: str) -> bool:
    tn = norm_a(t)
    return ("SA-SA-RA" in tn or tn.endswith("-*301-WA-JA")
            or tn in {"I-PI-NA-MA", "SI-RU-TE", "U-NA-KA-NA-SI",
                      "TA-NA-I-*301-U-TI-NU", "SA-SA-RA-ME"})


def tw_render(rec, maxlen=120):
    tw = rec.get("transliteratedWords") or []
    s = " ".join("//" if t == "\n" else str(t) for t in tw)
    return s[:maxlen] + ("…" if len(s) > maxlen else "")


def main():
    rng = random.Random(SEED)
    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R554 -- THE CHRONOLOGICAL STRATA")
    w("       corpus-wide census of the context/period field and the")
    w("       stratified persistence tests MM II -> LM IB")
    w(BAR)
    w("")
    w(f"Corpus : {CORPUS}  ({len(DATA)} records)")
    w(f"Seed={SEED}; permutations/draws B={B} (template null {B_TPL}).")
    w("R464 numeral guard (+ r554 bare-approx refinement, declared); generic")
    w("ID-series gate incl. ZA gate B; r547 damage protocol; faces merged to")
    w("clusters for resampling.  FIREWALL: script/administrative-tradition")
    w("claims only; no phonetic readings; no affiliation.")
    w("")
    w("NEW vs prior rounds: r548 audited the `context` field for PH only and")
    w("scored PH regime-wise; r458 used SITE-AS-DATE (EARLY=PH+PE) with the")
    w("field as a pooled cross-check; r549 dated the KN roundels.  R554 is")
    w("the first full SCHEMA ENUMERATION, the first corpus-wide stamp census")
    w("(site x period x support x series x register), the first registered")
    w("STRATA definition on the data's own field, and the first stratified")
    w("persistence tests (lexicon/signs/format/instruments) EARLY vs LATE,")
    w("plus the MMIII-bridge dossier and the Lames document-form test.")
    w("")

    # ==================================================================
    # SECTION 0 -- THE SCHEMA (research question a, step 1)
    # ==================================================================
    w(BAR)
    w("SECTION 0 -- THE RECORD SCHEMA, ENUMERATED")
    w(BAR)
    w("")
    fieldcount = Counter()
    fieldnonempty = Counter()
    ftypes = defaultdict(Counter)
    for k, r in DATA.items():
        for f, v in r.items():
            fieldcount[f] += 1
            ftypes[f][type(v).__name__] += 1
            if v not in (None, "", [], {}):
                fieldnonempty[f] += 1
    w(f"  {'field':<22}{'present':>8}{'nonempty':>9}  type      dating-relevant?")
    NOTES = {
        "context": "YES -- the ONLY period field (archaeological phase string)",
        "findspot": "no (architectural locus; populated almost only at HT)",
        "site": "indirectly (site-as-date proxy, r458's axis)",
        "support": "no (document form)",
        "scribe": "no (hand attributions, LM-site records only -- see 0.2)",
        "name": "no", "names": "no (alias list; 30 records have >1)",
        "parsedInscription": "no", "transcription": "no",
        "transliteratedWords": "no", "translatedWords": "no", "words": "no",
        "images": "no", "facsimileImages": "no", "imageRights": "no",
        "imageRightsURL": "no (publication volume, NOT a date)",
    }
    for f in sorted(fieldcount):
        ty = "/".join(sorted(ftypes[f]))
        w(f"  {f:<22}{fieldcount[f]:>8}{fieldnonempty[f]:>9}  {ty:<9} "
          f"{NOTES.get(f, '?')}")
    w("")
    w("  0.1  THE DATING-RELEVANT FIELDS, AUDITED")
    fs_by_site = defaultdict(lambda: [0, 0])
    for r in DATA.values():
        s = site_of(r)
        fs_by_site[s][1] += 1
        if (r.get("findspot") or "").strip():
            fs_by_site[s][0] += 1
    fs_tot = sum(a for a, _ in fs_by_site.values())
    ht_fs = fs_by_site["Haghia Triada"][0]
    w(f"     findspot: {fs_tot}/{len(DATA)} filled, of which HT={ht_fs} "
      f"(+ Malia {fs_by_site['Malia'][0]}); all values are architectural")
    fs_vals = Counter((r.get("findspot") or "").strip()
                      for r in DATA.values() if (r.get("findspot") or "").strip())
    for v, n in fs_vals.most_common():
        w(f"        {v!r:<40} {n}")
    w("     -> findspot carries NO period token anywhere; it cannot date.")
    iru = Counter()
    for r in DATA.values():
        iru[(r.get("imageRightsURL") or "").split("#")[0]] += 1
    w(f"     imageRightsURL: top bases "
      + ", ".join(f"{v or '(none)'}={n}" for v, n in iru.most_common(4)))
    w("     -> encodes the GORILA volume (publication unit), not a date.")
    w("     => `context` (single free string, no excavation citation) is the")
    w("        corpus's ENTIRE internal dating evidence.")
    w("")
    w("  0.2  scribe x context (can hands be dated?):")
    sc_strat = Counter()
    for r in DATA.values():
        if (r.get("scribe") or "").strip():
            sc_strat[stratum_of(r)] += 1
    w(f"     scribe-attributed records by stratum: {dict(sc_strat)}")
    w("     -> NO MM-stamped record carries a scribe attribution: hand-level")
    w("        diachrony is untestable in this dataset.")
    w("")
    w("  0.3  WHAT r458 ACTUALLY USED (the mandated check):")
    w("     r458's partition was SITE-AS-DATE ('STATED ASSUMPTION'): EARLY =")
    w("     Phaistos+Petras, LATE = HT+ZA+KH; `context` appeared only as a")
    w("     pooled cross-check table.  Three consequences now visible:")
    w("     (i) its EARLY included 12 Petras records -- the data stamp ZERO")
    w("         Petras records MM; the only dated PE records are 5x LMIB")
    w("         (all object-register: Zb/Zc/Zg; the PE tablets are UNdated);")
    w("     (ii) its LATE pools included KH100/KH102 (LMIIIA) and the")
    w("         Geometric roundel -- post-LM IB deposits;")
    w("     (iii) the 'flat corpus' verdict was therefore a SITE contrast,")
    w("         not a dated-strata contrast.  R554 is the first read on the")
    w("         field itself.")
    w("")

    # ==================================================================
    # SECTION 1 -- THE CENSUS (research question a)
    # ==================================================================
    w(BAR)
    w("SECTION 1 -- THE CENSUS OF THE CONTEXT FIELD")
    w(BAR)
    w("")
    ctx_corpus = Counter(ctx_of(r) or "(none)" for r in DATA.values())
    w("  1.1  context values corpus-wide (12 distinct incl. empty):")
    for c, n in ctx_corpus.most_common():
        w(f"     {c:<10} {n:>5}   -> class {STRATUM_OF.get('' if c == '(none)' else c, '?')}")
    n_stamped = len(DATA) - ctx_corpus["(none)"]
    w(f"     dated share: {n_stamped}/{len(DATA)} = {n_stamped/len(DATA):.1%}")
    non_ht = [r for r in DATA.values() if site_of(r) != "Haghia Triada"]
    n_nht = sum(1 for r in non_ht if ctx_of(r))
    w(f"     ... but HT is BLANKET-stamped (1110/1110 'LMIB', one value, zero")
    w(f"     variance -> a site-level assignment, near-zero per-record info).")
    w(f"     dated share OUTSIDE HT: {n_nht}/{len(non_ht)} = {n_nht/len(non_ht):.1%}")
    w("")

    # site x phase
    w("  1.2  site x context (every site with >=2 records or any stamp):")
    phases = [c for c, _ in ctx_corpus.most_common() if c != "(none)"]
    phase_order = ["MMIA", "MMII", "MMIII", "MMIIIA", "MMIIIB",
                   "LMIA", "LMI", "LMIB", "LBI", "LMIIIA", "Geometric"]
    by_site = defaultdict(Counter)
    for k, r in DATA.items():
        by_site[site_of(r)][ctx_of(r) or "(none)"] += 1
    hdr = "".join(f"{p[:6]:>7}" for p in phase_order) + f"{'(none)':>8}"
    w(f"     {'site':<18}{hdr}")
    for s in sorted(by_site, key=lambda x: -sum(by_site[x].values())):
        row = by_site[s]
        tot = sum(row.values())
        anystamp = sum(v for c, v in row.items() if c != "(none)")
        if tot < 2 and anystamp == 0:
            continue
        cells = "".join(f"{row.get(p, 0) or '':>7}" for p in phase_order)
        w(f"     {s:<18}{cells}{row.get('(none)', 0):>8}")
    w("")

    # series x phase, support x phase, register x phase
    w("  1.3  ID-series x stratum / support x stratum / register x stratum:")
    strata_order = ["EARLY", "LATE", "POST", "SUSPECT", "UNSTAMPED"]
    ser_tab = defaultdict(Counter)
    sup_tab = defaultdict(Counter)
    reg_tab = defaultdict(Counter)
    unparsed_ids = []
    for k, r in DATA.items():
        st = stratum_of(r)
        ser_tab[series_label(k)][st] += 1
        sup_tab[(r.get("support") or "(none)")][st] += 1
        reg_tab[register_of(k)][st] += 1
        if series_any(k) is None:
            unparsed_ids.append(k)
    w(f"     {'series':<12}" + "".join(f"{s:>11}" for s in strata_order))
    for ser in sorted(ser_tab, key=lambda x: -sum(ser_tab[x].values())):
        w(f"     {ser:<12}" + "".join(f"{ser_tab[ser].get(s, 0) or '':>11}"
                                      for s in strata_order))
    w("")
    w(f"     {'support':<28}" + "".join(f"{s:>11}" for s in strata_order))
    for sup in sorted(sup_tab, key=lambda x: -sum(sup_tab[x].values())):
        w(f"     {sup[:27]:<28}" + "".join(f"{sup_tab[sup].get(s, 0) or '':>11}"
                                           for s in strata_order))
    w("")
    w(f"     {'register':<12}" + "".join(f"{s:>11}" for s in strata_order))
    for reg in ("ADMIN", "OBJECT", "UNPARSED"):
        w(f"     {reg:<12}" + "".join(f"{reg_tab[reg].get(s, 0) or '':>11}"
                                      for s in strata_order))
    w(f"     unparsed ids (excluded from register stats, all unstamped or")
    w(f"     listed): {sorted(unparsed_ids)}")
    w("")

    # single-period vs mixed
    w("  1.4  single-period vs mixed archives (sites with >=2 stamps):")
    for s in sorted(by_site, key=lambda x: -sum(by_site[x].values())):
        row = by_site[s]
        stamps = {c: v for c, v in row.items() if c != "(none)"}
        ns = sum(stamps.values())
        if ns < 2:
            continue
        classes = {STRATUM_OF[c] for c in stamps}
        kind = ("SINGLE-" + next(iter(classes)) if len(classes) == 1
                else "MIXED " + "+".join(sorted(classes)))
        w(f"     {s:<16} stamps={ns:>4}  {kind:<22} {dict(sorted(stamps.items()))}")
    w("     reading: HT single-LMIB (blanket); PH the only SINGLE-EARLY")
    w("     archive (MM stamps only, zero LM); KN dated material is entirely")
    w("     PRE-LM IB (MMIIIB+LMIA/LMI, no LMIB stamp at all); SY spans")
    w("     MMIIIA->LMI on one support class (stone vessels) -- the longest")
    w("     continuously dated CULT bench; KH spans MMIII->Geometric.")
    w("")

    # surprises
    w("  1.5  SURPRISES / MIS-STAMP AUDIT (verbatim):")
    w("     (a) HT blanket: every single HT record stamped 'LMIB' -- a site-")
    w("         level assignment; per-record dating information ~ zero;")
    w("         site and period are perfectly confounded at HT.")
    w("     (b) Knossos has NO LMIB stamp: dated KN = 5x MMIIIB + 5x LMIA +")
    w("         1x LMI.  Within this dataset, dated KN Linear A is entirely")
    w("         pre-LM IB (48/59 KN records undated: a lean, not a law).")
    w("     (c) Petras: PE1/PE2 tablets UNDATED; the 5 dated PE records are")
    w("         LMIB object-register pieces.  r458's 'EARLY=PH+PE' rested on")
    w("         convention; the field supports PH only.")
    arkh8 = DATA["ARKHZc8"]
    w(f"     (d) ARKHZc8 ctx='MMIA' ({arkh8.get('support')}, payload "
      f"'{tw_render(arkh8, 40)}'): MM IA predates the conventional emergence")
    w("         of Linear A -- a mis-stamp suspect; parked as SUSPECT stratum")
    w("         (sensitivity: 1 record, 1 star-headed word; no test moves).")
    w("     (e) post-LM IB stamps (Linear A in later deposits):")
    for k in sorted(DATA):
        if STRATUM_OF.get(ctx_of(DATA[k])) == "POST":
            r = DATA[k]
            w(f"         {k:<12} {site_of(r):<18} ctx={ctx_of(r):<10} "
              f"{r.get('support'):<20} '{tw_render(r, 44)}'")
    w("         KH100/KH102 are real ledger scraps in LM IIIA contexts; the")
    w("         Geometric roundel is centuries adrift.  PROOF the field dates")
    w("         the DEPOSIT, not the writing event.")
    w("     (f) MI2 ctx='LBI' -- the mainland/Cycladic phase label for the")
    w("         LM IB horizon (kept in LATE; flagged).")
    w("     (g) ZAZg35: Zg object-series id stamped LMIA with support")
    w("         'Label' -- series/support tension (r543 cross-tab case).")
    w("     (h) KHZc106 carries a KH id but site='Knossos' (r549 quirk);")
    w("         unstamped, so no stratum moves.")
    w("")
    w("  1.6  EPISTEMICS OF THE STAMP (stated before any persistence claim):")
    w("     the context value is the phase of the archaeological DEPOSIT.")
    w("     For unbaked clay administrative documents (tablets, sealings,")
    w("     roundels: accidentally fired in destructions) deposit ~ use, so")
    w("     an MMII stamp bounds the writing tightly.  For durable OBJECTS")
    w("     (stone vessels, metal, redeposited clay) a late deposit does NOT")
    w("     date the writing (heirlooms; see 1.5e).  Early stamps are strong")
    w("     evidence; late stamps are weak upper bounds per record.")
    w("")

    # ==================================================================
    # SECTION 2 -- STRATA DEFINITION (research question b)
    # ==================================================================
    w(BAR)
    w("SECTION 2 -- THE USABLE STRATA (registered definitions)")
    w(BAR)
    w("")
    strata_recs = defaultdict(list)
    for k, r in DATA.items():
        strata_recs[stratum_of(r)].append(k)
    sub_recs = defaultdict(list)
    for k, r in DATA.items():
        c = ctx_of(r)
        if c in SUBSTRATUM_OF:
            sub_recs[SUBSTRATUM_OF[c]].append(k)
    w("  STRATUM    = context classes                           records")
    w(f"  EARLY      = MMII+MMIII+MMIIIA+MMIIIB                  {len(strata_recs['EARLY']):>5}")
    w(f"    MMII-CORE    (MMII)                                  {len(sub_recs['MMII-CORE']):>5}")
    w(f"    MMIII-BRIDGE (MMIII+MMIIIA+MMIIIB)                   {len(sub_recs['MMIII-BRIDGE']):>5}")
    w(f"  LATE       = LMIA+LMI+LMIB+LBI                         {len(strata_recs['LATE']):>5}")
    w(f"    LMI-EARLY    (LMIA+LMI)                              {len(sub_recs['LMI-EARLY']):>5}")
    w(f"    LMIB-BULK    (LMIB+LBI)                              {len(sub_recs['LMIB-BULK']):>5}")
    w(f"  POST       = LMIIIA+Geometric (excluded from tests)    {len(strata_recs['POST']):>5}")
    w(f"  SUSPECT    = MMIA (ARKHZc8; parked)                    {len(strata_recs['SUSPECT']):>5}")
    w(f"  UNSTAMPED  = empty context                             {len(strata_recs['UNSTAMPED']):>5}")
    w("")
    EARLY = sorted(strata_recs["EARLY"])
    LATE = sorted(strata_recs["LATE"])
    w("  composition of the test strata (site / series / register):")
    for nm, pool in (("EARLY", EARLY), ("LATE", LATE)):
        sites = Counter(site_of(DATA[k]) for k in pool)
        sers = Counter(series_label(k) for k in pool)
        regs = Counter(register_of(k) for k in pool)
        w(f"     {nm:<6} sites: " + ", ".join(f"{s}={n}" for s, n in sites.most_common(8)))
        w(f"            series: " + ", ".join(f"{s}={n}" for s, n in sers.most_common(10)))
        w(f"            register: {dict(regs)}")
    w("")
    w("  EARLY records, complete roster (id / site / ctx / series / support /")
    w("  r547 damage band / payload):")
    for k in EARLY:
        r = DATA[k]
        c = census_doc(k, r)
        w(f"     {k:<12} {site_of(r)[:14]:<14} {ctx_of(r):<7} "
          f"{series_label(k):<5} {(r.get('support') or '')[:22]:<22} "
          f"{c['band']:<9} '{tw_render(r, 46)}'")
    w("")
    w("  SELECTION BIASES, stated plainly:")
    early_admin = [k for k in EARLY if register_of(k) == "ADMIN"]
    ph_share = sum(1 for k in early_admin if site_of(DATA[k]) == "Phaistos")
    w(f"     (i)   EARLY is {ph_share}/{len(early_admin)} Phaistos on the admin side:")
    w("           EARLY-vs-LATE is inseparable from PH-vs-(HT/KH/ZA); every")
    w("           r543 site-regime difference rides along.  Likewise LATE is")
    w("           HT-dominated and HT is blanket-stamped: at HT, site=period.")
    w("     (ii)  outside HT only ~46% of records are dated: the strata are")
    w("           samples of DEPOSITS that excavators could phase, not of the")
    w("           corpus; stamped records skew toward distinctive contexts.")
    lmi_early = sub_recs["LMI-EARLY"]
    n_cult = sum(1 for k in lmi_early if register_of(k) == "OBJECT")
    w(f"     (iii) the LMI-EARLY sub-stratum is {n_cult}/{len(lmi_early)} object-register")
    w("           (libation vessels etc.): PERIOD and REGISTER are confounded")
    w("           in the dated subset; persistence tests below are register-")
    w("           gated wherever stated.")
    w("     (iv)  deposit-vs-writing (1.6): late stamps are upper bounds.")
    w("     (v)   the famous PH big tablets (PH1/2/3/7/8/28/31, the KU-RO")
    w("           witness) are context-EMPTY: the powered r548 cells ride on")
    w("           conventional dating and are NOT re-claimed here; r554 tests")
    w("           use STAMPED records only.")
    w("")

    # ==================================================================
    # SECTION 3 -- PERSISTENCE TESTS (research question c)
    # ==================================================================
    w(BAR)
    w("SECTION 3 -- PERSISTENCE TESTS, EARLY vs LATE (stamped records only)")
    w(BAR)
    w("")

    # ---------- 3.1 lexicon survival ---------------------------------
    w("  3.1  LEXICON SURVIVAL")
    w("       clean multi-sign word types (r538 guards: charset-clean token,")
    w("       no aligned-glyph lacuna, no lacuna neighbour) on EARLY records;")
    w("       recurrence = exact normalized type attested on LATE records.")
    w("")

    def word_tokens_of(pool, admin_only=False):
        toks = []   # (cluster, type, record)
        for k in pool:
            if admin_only and register_of(k) != "ADMIN":
                continue
            rec = DATA[k]
            tw = rec.get("transliteratedWords") or []
            for i in range(len(tw)):
                s = clean_word_token(rec, i)
                if s is None:
                    continue
                if not is_clean_phonetic_word(s):
                    continue
                toks.append((cluster_of(k), norm_a(s), k))
        return toks

    early_toks = word_tokens_of(EARLY)
    late_toks = word_tokens_of(LATE)
    late_types = Counter(t for _, t, _ in late_toks)
    late_by_cluster = defaultdict(list)
    for cl, t, _ in late_toks:
        late_by_cluster[cl].append(t)
    early_types = Counter(t for _, t, _ in early_toks)
    w(f"     EARLY clean word tokens={len(early_toks)}  types={len(early_types)}   [n]")
    w(f"     LATE  clean word tokens={len(late_toks)}  types={len(late_types)}")
    w("")
    w("     every EARLY type, classed, with its LATE fate:")
    w(f"     {'type':<22}{'class':<12}{'E-occ':>6}{'LATE-occ':>9}  LATE sites / d<=1 neighbours")

    def word_class(t):
        if t in OPERATOR_FAMILY:
            return "OPERATOR"
        if formula_family(t):
            return "FORMULA"
        if t in TOPONYM_CAND:
            return "TOPONYM-C"
        if any(star_unit(u) for u in t.split("-")):
            return "STAR-SEQ"
        return "PN-SHAPED"

    late_sites_of = defaultdict(set)
    for cl, t, k in late_toks:
        late_sites_of[t].add(site_of(DATA[k]))
    survived, died = [], []
    rows31 = []
    for t in sorted(early_types):
        cls = word_class(t)
        locc = late_types.get(t, 0)
        nb = []
        if locc == 0:
            tu = t.split("-")
            nbs = set()
            for lt in late_types:
                if lt != t and unit_edit_close(tu, lt.split("-")):
                    nbs.add(lt)
            nb = sorted(nbs)[:3]
        info = (("@" + ",".join(sorted(x[:2] for x in late_sites_of[t])))
                if locc else ("d1: " + "; ".join(nb) if nb else "--"))
        rows31.append((t, cls, early_types[t], locc, info))
        (survived if locc else died).append((t, cls))
        w(f"     {t:<22}{cls:<12}{early_types[t]:>6}{locc:>9}  {info}")
    w("")
    n_e = len(early_types)
    n_s = len(survived)
    w(f"     EXACT recurrence: {n_s}/{n_e} EARLY types attested in LATE")
    by_cls = defaultdict(lambda: [0, 0])
    for t, cls in survived:
        by_cls[cls][0] += 1
        by_cls[cls][1] += 1
    for t, cls in died:
        by_cls[cls][1] += 1
    for cls in sorted(by_cls):
        a, b = by_cls[cls]
        w(f"        {cls:<12} {a}/{b} recur")
    pn_s, pn_t = by_cls.get("PN-SHAPED", [0, 0])
    oth_s = n_s - pn_s
    oth_t = n_e - pn_t
    if pn_t and oth_t:
        pfish = fisher_two_sided(pn_s, pn_t - pn_s, oth_s, oth_t - oth_s)
        w(f"     PN-shaped vs other classes recurrence: {pn_s}/{pn_t} vs "
          f"{oth_s}/{oth_t}; Fisher two-sided p={pfish:.3f}  [n]")
    w("")
    w("     ANNOTATIONS on the two exact survivors (audited token-by-token):")
    w("     * DI-NA-U: the SOLID one.  MMIIIB owner-slot vessel text")
    w("       (KNZb<27> 'DI-NA-U 𐄁 VIN 17') -> HT LM IB ledger rows (HT9a/")
    w("       HT9b/HT16/HT25a; 5 raw tokens, 4 pass the clean guard).  An")
    w("       r433/r435-curated PN-functional word: a recurrent DESIGNATION")
    w("       can outlive a person, so this is lexical persistence, not a")
    w("       200-year individual.")
    w("     * JA-SA: counts with an ASTERISK.  Its one clean LATE witness is")
    w("       IOZa12, where JA-SA is the first half of the LINE-SPLIT formula")
    w("       'JA-SA / SA-RA-ME'; the freestanding LMIA witness (MAZb8) is")
    w("       glyph-lacuna-excluded by the registered guard.  As a free word")
    w("       the recurrence is 1 solid type, not 2.")
    w("     * segmentation curiosity, listed not counted: the MMII nodule")
    w("       SAMWa1 opens 'JA-SA SA-RA' -- the adjacent pair concatenates to")
    w("       the formula core (cf. IOZa12's split); equally readable as two")
    w("       short names.  Descriptive only.")
    w("")
    w("     >=3-sign sensitivity (2-sign types are r538 contamination-prone):")
    e3 = {t: c for t, c in early_types.items() if len(t.split('-')) >= 3}
    s3 = [t for t in e3 if late_types.get(t, 0)]
    w(f"        {len(s3)}/{len(e3)} recur: {sorted(s3) if s3 else '(none)'}")
    w("")
    # the SU-KI-RI-TA highlight
    suki = [(k, site_of(DATA[k]), ctx_of(DATA[k]), t)
            for k, r in DATA.items()
            for t in (r.get("transliteratedWords") or [])
            if isinstance(t, str) and norm_a(t).startswith("SU-KI-RI")]
    w("     the toponym-anchor highlight (descriptive; prefix family, not an")
    w("     exact match -- printed verbatim):")
    for k, s, c, t in sorted(suki):
        w(f"        {k:<12} {s:<14} ctx={c or '-':<7} {t}")
    w("     -> SU-KI-RI-TA (MMIII nodule payload) has no exact LATE match;")
    w("        the LM IB witness is the suffixed SU-KI-RI-TE-I-JA (HT vessel)")
    w("        -- a stem recurrence across two centuries, listed not counted.")
    w("")
    # operators
    op_stamped = [(k, t) for k, r in DATA.items()
                  for t in (r.get("transliteratedWords") or [])
                  if isinstance(t, str) and norm_a(t.strip()) in OPERATOR_FAMILY
                  and stratum_of(r) == "EARLY"]
    w(f"     OPERATORS on EARLY-stamped records: {len(op_stamped)} tokens")
    w("     -> the chancery operator family (KU-RO/KI-RO/PO-TO-KU-RO/SA-RA2/")
    w("        A-DU) has ZERO MM-stamped attestation; the 'early KU-RO'")
    w("        (PH(?)31) is context-EMPTY (r548 honesty box).  Operator")
    w("        persistence is UNTESTABLE on stamps alone.")
    w("")
    # nulls
    w("     SAMPLING NULLS (cluster-respecting, B=2000):")
    target = len(early_toks)
    late_clusters = [cl for cl in late_by_cluster]
    obs_rate = n_s / n_e if n_e else float("nan")
    null_rates = []
    for _ in range(B):
        rng.shuffle(late_clusters)
        samp, ntok = [], 0
        for cl in late_clusters:
            samp.append(cl)
            ntok += len(late_by_cluster[cl])
            if ntok >= target:
                break
        samp_set = set(samp)
        s_types = set()
        for cl in samp:
            s_types.update(late_by_cluster[cl])
        rest_types = set()
        for cl in late_by_cluster:
            if cl not in samp_set:
                rest_types.update(late_by_cluster[cl])
        if s_types:
            null_rates.append(len(s_types & rest_types) / len(s_types))
    mu, sdv = mean(null_rates), sd_of(null_rates)
    p_lo = (sum(1 for x in null_rates if x <= obs_rate) + 1) / (len(null_rates) + 1)
    w(f"     (A) LATE-internal null: draw LATE clusters to ~{target} tokens,")
    w(f"         share of sampled types recurring in the REST of LATE:")
    w(f"         null mean={mu:.3f} (sd {sdv:.3f});  EARLY observed={obs_rate:.3f}")
    w(f"         P(null <= obs) = {p_lo:.4f}")
    w("         -> asks: does the EARLY lexicon recur in LATE *less* than a")
    w("            same-sized LATE sample recurs in its own period?")
    # early-internal split-half
    early_by_cluster = defaultdict(set)
    for cl, t, _ in early_toks:
        early_by_cluster[cl].add(t)
    ecl = sorted(early_by_cluster)
    halves = []
    for _ in range(B):
        rng.shuffle(ecl)
        h = len(ecl) // 2
        A = set().union(*(early_by_cluster[c] for c in ecl[:h])) if h else set()
        Bv = set().union(*(early_by_cluster[c] for c in ecl[h:])) if ecl[h:] else set()
        if A:
            halves.append(len(A & Bv) / len(A))
    w(f"     (B) EARLY-internal split-half: cross-half type overlap mean="
      f"{mean(halves):.3f} (sd {sd_of(halves):.3f}) over {len(ecl)} clusters")
    w("         -> the early lexicon barely recurs within ITSELF (hapax-")
    w("            dominated, r444): low cross-stratum overlap is the")
    w("            expected texture of names, not evidence of turnover.")
    # admin-only sensitivity
    e_adm = word_tokens_of(EARLY, admin_only=True)
    l_adm = word_tokens_of(LATE, admin_only=True)
    l_adm_types = set(t for _, t, _ in l_adm)
    e_adm_types = set(t for _, t, _ in e_adm)
    s_adm = sorted(t for t in e_adm_types if t in l_adm_types)
    w(f"     (C) ADMIN-only sensitivity: EARLY {len(e_adm)} tokens/"
      f"{len(e_adm_types)} types; recur in LATE-admin: {len(s_adm)}"
      f" ({', '.join(s_adm) if s_adm else 'none'})  [n]")
    w("")
    w("     >>> 3.1 verdict: PN-shaped early words essentially do NOT recur")
    w(f"         (exact survivors: DI-NA-U + asterisked JA-SA = {n_s}/{n_e}")
    w(f"         types), and EARLY recurrence ({obs_rate:.2f}) falls BELOW the")
    w(f"         late-internal null ({mu:.2f}+/-{sdv:.2f}, p={p_lo:.3f}) -- a")
    w("         nominal turnover signal consistent with 'names are people',")
    w("         but inseparable from the site shift (EARLY words are PH/KN/")
    w("         SY stock, the LATE bag is HT-dominated) and from the register")
    w("         mix; at ~21 clean tokens it stays a LEAN, not a law.  The")
    w("         word-families that DO cross the bridge are non-personal:")
    w("         the SU-KI-RI- stem, DI-NA-U, the libation formula (3.5).")
    w("")

    # ---------- 3.2 sign survival -------------------------------------
    w(SUB)
    w("  3.2  SIGN SURVIVAL (syllabary / fractions / logogram heads)")
    w("")

    def syll_units_of(pool):
        bag = []
        for k in pool:
            rec = DATA[k]
            tw = rec.get("transliteratedWords") or []
            for i in range(len(tw)):
                s = clean_word_token(rec, i)
                if s is None:
                    continue
                for u in norm_a(s).split("-"):
                    if u in AB_SYLL:
                        bag.append(u)
        return bag

    e_bag = syll_units_of(EARLY)
    l_bag = syll_units_of(LATE)
    e_set, l_set = set(e_bag), set(l_bag)
    w(f"     (a) SYLLABARY: EARLY units={len(e_bag)} distinct={len(e_set)}  [n<100]")
    w(f"                    LATE  units={len(l_bag)} distinct={len(l_set)}")
    dead = sorted(e_set - l_set)
    w(f"         EARLY signs absent from LATE: {dead if dead else 'NONE'}")
    w("         -> no early syllabogram dies: the MM-stamped repertoire is a")
    w("            subset of the LM-stamped repertoire.")
    # rarefaction: EARLY size vs draws from LATE bag
    if e_bag and l_bag:
        draws = []
        for _ in range(B):
            samp = rng.sample(l_bag, min(len(e_bag), len(l_bag)))
            draws.append(len(set(samp)))
        mu_r, sd_r = mean(draws), sd_of(draws)
        zz = (len(e_set) - mu_r) / sd_r if sd_r else float("nan")
        w(f"         rarefaction (draw {len(e_bag)} from LATE bag, B={B}):")
        w(f"         expected distinct={mu_r:.1f} (sd {sd_r:.1f});  EARLY obs="
          f"{len(e_set)}  z={zz:+.2f}")
        # missing-late-core signs
        w("         LATE-core signs missing from EARLY (hypergeometric P(0)")
        w("         under draw-from-LATE; P<0.05 = absence beyond sampling):")
        N_l = len(l_bag)
        lc = Counter(l_bag)
        flagged = 0
        for sgn, K in lc.most_common():
            if sgn in e_set:
                continue
            p0 = hyper_le(0, K, len(e_bag), N_l)
            if p0 < 0.05:
                flagged += 1
                w(f"            {sgn:<5} LATE K={K:>4}  P(0 in EARLY)={p0:.4f}"
                  f"  <- beyond sampling")
        if not flagged:
            w("            (none -- every absence is sampling-expected)")
        w("         NB r524: PH is DEPLETED in KA/KU beyond FDR as a site-")
        w("         usage skew; any flagged sign here is read as the same")
        w("         genre/onomastic skew (EARLY~PH), NOT as a younger sign.")
    w("")
    # fractions
    w("     (b) FRACTIONS (klasmatogram codepoints; r541 display letters):")
    site_comp = defaultdict(Counter)
    strat_comp = defaultdict(Counter)
    cp_exact = defaultdict(Counter)
    e_sign_recs = defaultdict(list)
    for k, r in DATA.items():
        tw = r.get("transliteratedWords") or []
        wd_ = r.get("words") or []
        aligned = len(tw) == len(wd_)
        st = stratum_of(r)
        for i, g in enumerate(wd_):
            cps = frac_cps(g)
            if not cps:
                continue
            for c in cps:
                site_comp[site_of(r)][c] += 1
                strat_comp[st][c] += 1
                if st == "EARLY":
                    twi = (tw[i] if aligned and i < len(tw) else "?")
                    e_sign_recs[c].append((k, twi))
            if len(cps) == 1 and aligned and isinstance(tw[i], str):
                t = tw[i].strip()
                if "⁄" in t or any(ch in FRAC_CHARS for ch in t):
                    if not t.startswith(APPROX):
                        cp_exact[cps[0]][t] += 1
    corpus_cp = Counter()
    cp_sites = defaultdict(set)
    for stn, cc in site_comp.items():
        for c, n in cc.items():
            corpus_cp[c] += n
            cp_sites[c].add(stn)
    HT_, KH_, PH_, KN_ = "Haghia Triada", "Khania", "Phaistos", "Knossos"
    R541_SPEC = [("J", 136, {HT_}), ("E", 76, {HT_}), ("D", 42, {HT_}),
                 ("B", 41, {KH_}), ("K", 34, {HT_}), ("JE", 31, {HT_}),
                 ("L2", 30, {KH_}), ("F", 19, {HT_}), ("A", 18, {HT_}),
                 ("H", 16, {HT_}), ("L", 10, {PH_}), ("W", 6, {KH_}),
                 ("DD", 6, {HT_, PH_}), ("L4", 4, {KH_}), ("X", 4, {HT_}),
                 ("Y", 4, {PH_}), ("L3", 2, {KN_}), ("L6", 2, {KH_})]

    def cp_letter(c):
        K = corpus_cp[c]
        top = max(((n, s) for s, cc in site_comp.items()
                   for c2, n in cc.items() if c2 == c), default=(0, "?"))[1]
        cands = [nm for nm, kk, ts in R541_SPEC if kk == K and top in ts]
        if len(cands) == 1:
            return cands[0]
        if cands:
            return "|".join(cands) + "?"
        return f"U+{ord(c):05X}"

    def cp_name(c):
        v = cp_exact[c].most_common(1)[0][0] if cp_exact.get(c) else None
        return cp_letter(c) + (f"={v}" if v else "")

    e_comp = strat_comp["EARLY"]
    l_comp = strat_comp["LATE"]
    w(f"         EARLY components={sum(e_comp.values())} "
      f"({len(e_comp)} signs)   [n] ;  LATE components={sum(l_comp.values())} "
      f"({len(l_comp)} signs);  UNSTAMPED={sum(strat_comp['UNSTAMPED'].values())}")
    w(f"         {'sign':<12}{'EARLY':>6}{'LATE':>6}{'corpus':>8}  fate / EARLY carriers")
    for c, n in e_comp.most_common():
        ln = l_comp.get(c, 0)
        fate = ("PERSISTS" if ln else
                ("EARLY-ONLY (corpus-wide: PH-only -- site & period "
                 "inseparable)" if cp_sites[c] == {PH_} else
                 "EARLY-only in dated subset (survives on UNSTAMPED records)"))
        carriers = ",".join(sorted({k for k, _ in e_sign_recs[c]}))
        w(f"         {cp_name(c):<12}{n:>6}{ln:>6}{corpus_cp[c]:>8}  {fate}"
          f"  [{carriers}]")
    w("         FRAGILITY FLAG: B's two EARLY components are the doubled")
    w("         glyph 𐝁𐝁 on KEWc2 aligned with transliteration '?' -- an")
    w("         UNCERTAIN editor reading on the Kea MMIII roundel.  r548's")
    w("         'B absent at PH beyond sampling' is untouched (no PH B");
    w("         anywhere); and if the reading holds, KEWc2 carries a")
    w("         DOUBLING compound -- the r548 PH doubling habit echoed off-")
    w("         island in MMIII (one uncertain token: listed, not counted).")
    spine = []
    for c in corpus_cp:
        v = cp_exact[c].most_common(1)[0][0] if cp_exact.get(c) else None
        if v in ("¹⁄₂", "¹⁄₄", "¹⁄₈", "¹⁄₅", "¹⁄₁₆"):
            spine.append((v, c))
    w("         value-pinned rungs by stratum (exact-read canonical cps):")
    for v in ("¹⁄₂", "¹⁄₄", "¹⁄₈", "¹⁄₅", "¹⁄₁₆"):
        cands = [c for vv, c in spine if vv == v]
        if not cands:
            continue
        c = max(cands, key=lambda x: corpus_cp[x])
        w(f"            {v:<6} sign {cp_letter(c):<4} EARLY={e_comp.get(c, 0):>2} "
          f"LATE={l_comp.get(c, 0):>3}")
    yset = [c for c in e_comp if cp_sites[c] == {PH_}]
    for c in yset:
        K = corpus_cp[c]
        f_l = sum(l_comp.values()) / sum(corpus_cp.values())
        w(f"         the dead sign: {cp_name(c)} K={K} corpus tokens, all PH,")
        w(f"         {e_comp[c]} MMII-stamped, 0 LATE; P(0 in LATE | blind "
          f"alloc)={(1-f_l)**K:.2e}")
        w("         -> 'beyond sampling', BUT Phaistos has no LM stratum at")
        w("            all: a PH-local sign and an MM-only sign are the SAME")
        w("            fact here; cannot separate sign-death from site-death.")
    w("         note: 1/16 (K) is MMII-stamped OFF-ISLAND (SAMWa1) and 1/5")
    w("         (D) is MMIII-stamped off-island (KEWc2): the rare tail of the")
    w("         shared notation already travels in MM II-III.")
    w("")
    # logogram heads
    w("     (c) COMMODITY / LOGOGRAM HEADS by stratum (token census of")
    w("         commodity-classified tokens; descriptive + exact tests):")
    strat_heads = defaultdict(Counter)
    for k, r in DATA.items():
        st = stratum_of(r)
        for t in (r.get("transliteratedWords") or []):
            if not isinstance(t, str) or is_punct_a(t):
                continue
            cb = commodity_base_a(t)
            if cb:
                strat_heads[st][cb] += 1
    eh, lh = strat_heads["EARLY"], strat_heads["LATE"]
    w(f"         EARLY heads ({sum(eh.values())} tokens): "
      + ", ".join(f"{h}={n}" for h, n in eh.most_common()))
    w(f"         LATE  heads ({sum(lh.values())} tokens), top 12: "
      + ", ".join(f"{h}={n}" for h, n in lh.most_common(12)))
    only_e = sorted(set(eh) - set(lh))
    w(f"         EARLY heads with ZERO LATE tokens: {only_e if only_e else 'none'}")
    if "HIDE" in eh:
        a = eh["HIDE"]; bb = sum(eh.values()) - a
        cc_ = lh.get("HIDE", 0); dd_ = sum(lh.values()) - cc_
        pf = fisher_two_sided(a, bb, cc_, dd_)
        w(f"         HIDE: EARLY {a}/{sum(eh.values())} vs LATE "
          f"{cc_}/{sum(lh.values())}; Fisher two-sided p={pf:.4f}")
        hide_sites = Counter(site_of(DATA[k]) for k, r in DATA.items()
                             for t in (r.get("transliteratedWords") or [])
                             if isinstance(t, str)
                             and commodity_base_a(t) == "HIDE")
        w(f"         corpus HIDE by site: {dict(hide_sites)} -- the head is a")
        w("         PH+MA commodity (r549); MA is essentially unstamped, PH")
        w("         has no LM stratum: the 'death' of HIDE in LATE is again")
        w("         site-confounded; flagged, not certified as diachrony.")
    dm = {st: sum(1 for k in pool for t in (DATA[k].get("transliteratedWords") or [])
                  if isinstance(t, str) and "mina" in t)
          for st, pool in (("EARLY", EARLY), ("LATE", LATE))}
    w(f"         'double mina' weight tokens: EARLY={dm['EARLY']}  LATE={dm['LATE']}")
    w("")
    w("     >>> 3.2 verdict: NOTHING IN THE WRITING SYSTEM DIES.  Every")
    w("         EARLY-stamped syllabogram, every value-pinned fraction rung")
    w("         (1/2, 1/4, 1/16 stamped MMII; 1/5 MMIII) and every commodity")
    w("         head except HIDE recurs in the LM I-stamped bulk; the two")
    w("         early-only items (sign Y, head HIDE) are exactly the site-")
    w("         local accents of PH/MA and cannot be separated from site.")
    w("")

    # ---------- 3.3 format survival -----------------------------------
    w(SUB)
    w("  3.3  FORMAT SURVIVAL (template / dividers / numeral practice)")
    w("")
    # template
    e_adm_ids = [k for k in EARLY if register_of(k) == "ADMIN"]
    l_tab_ids = [k for k in LATE if series_label(k) == "TAB"]
    per_e = build_entries(e_adm_ids)
    seqs_e = [s for v in per_e.values() for _, s in v]
    w("     (a) ENTRY TEMPLATE  PN < CLF < COM < NUM  (r478/r529 pair rule;")
    w("         EARLY = ALL stamped admin records incl. non-PH -- extends")
    w("         r548 Sec 4.9 beyond Phaistos):")
    w("         EARLY entries verbatim:")
    for cl, v in sorted(per_e.items()):
        for tid, s in v:
            w(f"            {tid:<12} {'<'.join(s)}")
    ce, de, pe_ = template_perm_p(seqs_e, rng)
    w(f"         EARLY: entries={len(seqs_e)}  conc/disc={ce}/{de}"
      + (f"  perm p={pe_:.5f}" if pe_ else "") + "   [n] UNDERPOWERED bar=10 pairs")
    per_l = build_entries(l_tab_ids)
    seqs_l = [s for v in per_l.values() for _, s in v]
    cl_, dl_, pl_ = template_perm_p(seqs_l, rng)
    Cl = cl_ / (cl_ + dl_) if (cl_ + dl_) else float("nan")
    w(f"         LATE (TAB series): tablets={len(per_l)}  entries={len(seqs_l)}  "
      f"conc/disc={cl_}/{dl_}  C={Cl:.4f}" + (f"  perm p={pl_:.5f}" if pl_ else ""))
    # the dated object-register entry
    w("         (the MMIIIB vessel KNZb<27> 'DI-NA-U VIN 17' = PN<COM<NUM on")
    w("         an OBJECT-register piece: template-concordant, outside the")
    w("         admin gate -- listed, not counted.)")
    w("")
    # dividers
    w("     (b) WORD-DIVIDER DENSITY (dot tokens / (dots+content)):")

    def wd_cells(pool, gate):
        cells = defaultdict(lambda: [0, 0])
        for k in pool:
            if gate == "TAB" and series_label(k) != "TAB":
                continue
            if gate == "ADMIN" and register_of(k) != "ADMIN":
                continue
            rec = DATA[k]
            for t in (rec.get("transliteratedWords") or []):
                if not isinstance(t, str):
                    continue
                ts = t.strip()
                if ts in (WORDDIV, WORDDIV2):
                    cells[cluster_of(k)][0] += 1
                elif not is_punct_a(t) and t != "\n" and is_slot(t):
                    cells[cluster_of(k)][1] += 1
        return [(a, a + b) for a, b in cells.values()]

    for gate in ("TAB", "ADMIN", "ALL"):
        ea = wd_cells(EARLY, gate if gate != "ALL" else "NONE")
        la = wd_cells(LATE, gate if gate != "ALL" else "NONE")
        ra, rb, pp = cluster_perm_rate(ea, la, rng)
        ne_, nl_ = sum(x[1] for x in ea), sum(x[1] for x in la)
        flag = "  [n]" if ne_ < 20 else ""
        w(f"         {gate:<6} EARLY={ra:.3f} (n tok {ne_}) vs LATE={rb:.3f} "
          f"(n tok {nl_})  cluster-perm p={pp:.4f}{flag}")
    w("         r458/r548 calibration: the divider institution exists in both")
    w("         strata (PH6 MMII; vessels PHZb48/KNZb5/KEZb4/SYZa1 carry the")
    w("         dot in MMIII deposits); the density gap is the one axis r458")
    w("         flagged, and it only PARTLY survives the place test there.")
    w("")
    # numerals
    w("     (c) NUMERAL PRACTICE by stratum (R464-guarded; all stamped")
    w("         records, split by register):")

    def num_census(pool):
        ints, fracs, mina = [], 0, 0
        per_reg = defaultdict(lambda: [0, 0])
        for k in pool:
            rec = DATA[k]
            reg = register_of(k)
            for t in (rec.get("transliteratedWords") or []):
                if not isinstance(t, str):
                    continue
                ts = t.strip()
                if not ts or is_punct_a(t) or not is_numeral_a(ts):
                    continue
                if ts.isdigit():
                    ints.append(int(ts))
                    per_reg[reg][0] += 1
                elif "mina" in ts:
                    mina += 1
                else:
                    fracs += 1
                    per_reg[reg][1] += 1
        return ints, fracs, mina, per_reg

    ei, ef, em, ereg = num_census(EARLY)
    li, lf, lm, lreg = num_census(LATE)
    w(f"         {'':<8}{'ints':>6}{'fracs':>7}{'frac-share':>11}{'median':>8}"
      f"{'P90':>6}{'max':>7}")
    for nm, ii, ff in (("EARLY", ei, ef), ("LATE", li, lf)):
        ii_s = sorted(ii)
        p90 = ii_s[int(0.9 * (len(ii_s) - 1))] if ii_s else float("nan")
        w(f"         {nm:<8}{len(ii):>6}{ff:>7}"
          f"{(ff/(ff+len(ii)) if (ff+len(ii)) else float('nan')):>11.3f}"
          f"{median(ii):>8.1f}{p90:>6}{(max(ii) if ii else 0):>7}"
          + ("   [n]" if len(ii) + ff < 10 else ""))
    w(f"         EARLY integers verbatim: {sorted(ei)}")
    w(f"         EARLY by register (ints, fracs): {dict(ereg)}")
    w("         note MA9 '2000' (MMIII): a bare round tally is already the")
    w("         largest EARLY integer; LATE max "
      f"{max(li) if li else 0} (HT).  PH11 (MMII) carries a 13-stroke")
    w("         '|||||||||||||' token the numeral guard refuses -- a tally-")
    w("         row curiosity on an MMII tablet, listed not parsed.")
    ef_cells = []
    lf_cells = []
    for k in EARLY:
        rec = DATA[k]
        a = b = 0
        for t in (rec.get("transliteratedWords") or []):
            if isinstance(t, str) and not is_punct_a(t) and is_numeral_a(t.strip()):
                if t.strip().isdigit():
                    b += 1
                elif "mina" not in t:
                    a += 1
        if a + b:
            ef_cells.append((a, a + b))
    for k in LATE:
        rec = DATA[k]
        a = b = 0
        for t in (rec.get("transliteratedWords") or []):
            if isinstance(t, str) and not is_punct_a(t) and is_numeral_a(t.strip()):
                if t.strip().isdigit():
                    b += 1
                elif "mina" not in t:
                    a += 1
        if a + b:
            lf_cells.append((a, a + b))
    ra, rb, pp = cluster_perm_rate(ef_cells, lf_cells, rng)
    w(f"         fraction share EARLY={ra:.3f} vs LATE={rb:.3f}  record-perm "
      f"p={pp:.4f}   [n EARLY numerals={ef+len(ei)}]")
    w("")
    w("     >>> 3.3 verdict: the FORMS persist -- template-concordant entries,")
    w("         the divider dot, integer+fraction notation and even the bare")
    w("         round-number tally are all inside the MM-stamped stratum.")
    w("         Template and divider DRIFT cells are UNDERPOWERED (EARLY")
    w("         [n]-flagged).  The ONE format contrast that beats its null is")
    w(f"         the numeral MIX (fraction share {ra:.2f} vs {rb:.2f}, p={pp:.3f},")
    w("         11 EARLY numerals = exactly the r543 bar): early stamped")
    w("         numeracy is fraction-leaning vs the LM ledger integer mass --")
    w("         read as GENRE+SITE mix (dockets/roundels vs HT books; r548")
    w("         found the same PH fraction lean on the conventional dating),")
    w("         NOT certified as diachronic drift.")
    w("")

    # ---------- 3.4 instruments ---------------------------------------
    w(SUB)
    w("  3.4  INSTRUMENT CLASSES PER STRATUM (descriptive census -- counts")
    w("       are excavation-dependent, NO sampling null, r543 discipline)")
    w("")
    inst_tab = defaultdict(Counter)
    for k, r in DATA.items():
        s = series_any(k)
        if s and s[0] == "W":
            inst_tab["W" + s[1]][stratum_of(r)] += 1
    w(f"     {'class':<8}" + "".join(f"{s:>11}" for s in strata_order))
    for cls in sorted(inst_tab):
        w(f"     {cls:<8}" + "".join(f"{inst_tab[cls].get(s, 0) or '':>11}"
                                     for s in strata_order))
    w("")
    w("     the ROUNDEL TIMELINE (r549's question, corpus-wide; dated only):")
    rd = defaultdict(Counter)
    for k, r in DATA.items():
        s = series_any(k)
        if s == ("W", "c"):
            rd[ctx_of(r) or "(undated)"][site_of(r)] += 1
    for c in phase_order + ["(undated)"]:
        if c in rd:
            w(f"        {c:<10} " + ", ".join(f"{s}={n}" for s, n in rd[c].most_common()))
    w("     -> the roundel is NOT an MMIII innovation: Phaistos has EIGHT")
    w("        MMII-stamped roundels; KN/MA/KE MMIII(B) continue the class;")
    w("        what is LM IB is the BENCH (KH 83 dated roundels, HT 23).")
    w("        r549's 'KN roundels predate the KH bench' generalizes to:")
    w("        the dated roundel series is CONTINUOUS MMII -> LM IB.")
    w("")
    w("     roundel CONTENT GRAMMAR across strata (r549 strict classes:")
    w("     WORD = pure multi-sign syllabic; star-seqs are STAR):")

    def roundel_class(k):
        rec = DATA[k]
        tw = rec.get("transliteratedWords") or []
        has_word = has_num = False
        n_cont = 0
        for t in tw:
            if not isinstance(t, str) or is_punct_a(t) or t == "\n":
                continue
            ts = norm_a(t.strip())
            if not ts or all(ch == DAMAGE for ch in ts):
                continue
            n_cont += 1
            if is_numeral_a(ts):
                has_num = True
            us = ts.split("-")
            if (len(us) >= 2 and all(u in AB_SYLL for u in us)):
                has_word = True
        return has_word, has_num, n_cont

    eW = eN = eT = 0
    lW = lN = lT = 0
    for k, r in DATA.items():
        if series_any(k) != ("W", "c"):
            continue
        st = stratum_of(r)
        hw, hn, nc = roundel_class(k)
        if st == "EARLY":
            eT += 1; eW += hw; eN += hn
        elif st == "LATE":
            lT += 1; lW += hw; lN += hn
    pw = fisher_two_sided(eW, eT - eW, lW, lT - lW)
    pn_ = fisher_two_sided(eN, eT - eN, lN, lT - lN)
    w(f"        word-bearing : EARLY {eW}/{eT} vs LATE {lW}/{lT}  Fisher p={pw:.3f}")
    w(f"        numeral-bear.: EARLY {eN}/{eT} vs LATE {lN}/{lT}  Fisher p={pn_:.3f}")
    w("        -> NO powered period effect: the late pool mixes the KH WHAT-")
    w("           discipline (1/83 words) with HT's word-habit (15/23), and")
    w("           the early roundels sit in between.  Roundel content varies")
    w("           BY SITE (r549's regimes), not by period.  The chronological")
    w("           residue stands where r549 left it: every dated KN roundel")
    w("           is MMIIIB and none follows the KH grammar.")
    w("")
    w("     >>> 3.4 verdict: all three instrument CLASSES (nodule Wa, sealing")
    w("         Wb, roundel Wc) are already in the MMII-stamped stratum; the")
    w("         LM IB novelty is SCALE (benches), a descriptive fact with no")
    w("         null.  The roundel is a MM II-old class that KH industrial-")
    w("         ized in LM IB on the surviving record.")
    w("")

    # ---------- 3.5 cult register --------------------------------------
    w(SUB)
    w("  3.5  THE CULT REGISTER ACROSS STRATA (the one register dated on")
    w("       BOTH sides of the bridge; formula tokens are structural)")
    w("")
    w("     libation-formula family tokens (SA-SA-RA core / -*301-WA-JA tail /")
    w("     curated members) on DATED records, by phase:")
    fam = []
    for k, r in DATA.items():
        c = ctx_of(r)
        if not c:
            continue
        for t in (r.get("transliteratedWords") or []):
            if isinstance(t, str) and formula_family(t.strip()):
                fam.append((phase_order.index(c) if c in phase_order else 99,
                            c, k, site_of(r), t.strip()))
    for _, c, k, s, t in sorted(fam):
        w(f"        {c:<8} {k:<12} {s:<14} {t}")
    w("     -> the formula institution is dated MMIIIB (SYZa1) -> LMIA (SY/")
    w("        IO/PR) -> LMI (SY/IO) -> LMIIIA deposit (POZc1), always on")
    w("        the object register; with KNZb5's MMIIIB dotted vessel text,")
    w("        the CULT register is the only one whose dated series crosses")
    w("        the MM/LM line at more than one site.  Descriptive (the")
    w("        formula's identification is prior art, r476/r490 line).")
    w("")

    # ==================================================================
    # SECTION 4 -- THE MMIII BRIDGE (research question d)
    # ==================================================================
    w(BAR)
    w("SECTION 4 -- THE MMIII BRIDGE (all MMIII/MMIIIA/MMIIIB records)")
    w(BAR)
    w("")
    bridge = sorted(sub_recs["MMIII-BRIDGE"],
                    key=lambda k: (ctx_of(DATA[k]), site_of(DATA[k]), k))
    w(f"  {len(bridge)} records, verbatim:")
    for k in bridge:
        r = DATA[k]
        c = census_doc(k, r)
        w(f"     {k:<12} {site_of(r)[:13]:<13} {ctx_of(r):<7} "
          f"{series_label(k):<5} {(r.get('support') or '')[:20]:<20} "
          f"{c['band']:<8} '{tw_render(r, 48)}'")
    sites_b = Counter(site_of(DATA[k]) for k in bridge)
    sers_b = Counter(series_label(k) for k in bridge)
    regs_b = Counter(register_of(k) for k in bridge)
    w("")
    w(f"  composition: sites={dict(sites_b)}")
    w(f"               series={dict(sers_b)}  register={dict(regs_b)}")
    w("")
    w("  WHAT THE BRIDGE CONTAINS (descriptive; every cell [n]-tiny):")
    w("     * GEOGRAPHY: six sites incl. OFF-ISLAND Kea -- between the PH-")
    w("       only MMII horizon and the LM IB bulk, the dated record already")
    w("       shows island-wide+Aegean dispersal.")
    w("     * INSTRUMENTS: 5 roundels (KN x3, MA, KE) + 1 nodule (PHWa32):")
    w("       the sealing apparatus continues without a gap.")
    w("     * LEDGER: essentially absent -- the two 'tablets' are MA9 (a")
    w("       bare '2000' tally) and KE1 (a one-word scrap).  No MMIII book")
    w("       survives; the MMIII stratum is instruments+vessels.")
    w("     * CONTINUITY ITEMS: the divider dot (KNZb5, KEZb4, PHZb48), the")
    w("       quantified commodity formula on a vessel (KNZb<27> DI-NA-U 𐄁")
    w("       VIN 17, template-concordant), fraction D=1/5 (KEWc2), the")
    w("       libation formula (SYZa1), name-payload roundels (KNWc3/30 --")
    w("       exactly the PH MMII Wc texture, r549).")
    n_btab = len({cluster_of(k) for k in bridge if series_label(k) == "TAB"})
    w("     * NO operator, no KU-RO, no bench, no big ledger -- whether that")
    w("       is absence-of-system or absence-of-survival is UNDECIDABLE:")
    w(f"       the bridge holds {n_btab} tablet clusters; binomial vs the HT")
    w("       any-operator doc-rate 0.347 (operators are a TABLET behaviour)")
    w(f"       gives P(0)={(1-0.347)**n_btab:.2f} -- UNDERPOWERED.")
    w("")
    w("  >>> MMIII verdict: a REAL but THIN stratum; coherent in the weak")
    w("      sense (same apparatus, wider geography, no chancery), and every")
    w("      'transitional' metric is below the power bar.  The bridge shows")
    w("      CONTINUITY of the instrument-and-vessel layer; it cannot show")
    w("      when the LM IB ledger superstructure (operators, benches) arose.")
    w("")

    # ==================================================================
    # SECTION 5 -- THE PH LAMES (research question e)
    # ==================================================================
    w(BAR)
    w("SECTION 5 -- THE LAMES AS A DOCUMENT-FORM STRATUM?")
    w(BAR)
    w("")
    lames_all = sorted(k for k, r in DATA.items()
                       if "Lames" in (r.get("support") or ""))
    w(f"  corpus Lames census: {len(lames_all)} records: "
      + ", ".join(f"{k}({site_of(DATA[k])[:2]})" for k in lames_all))
    w("  -> three sites: PH x14, KN x3 (KN22a-c), PYR x1 (PYR2).  All 18")
    w("     UNSTAMPED (the form itself is undated by the field).")
    pyr2 = DATA.get("PYR2")
    if pyr2 is not None:
        w(f"     PYR2 payload: '{tw_render(pyr2, 60)}'")
    w("")
    ph_lames = [k for k in lames_all if site_of(DATA[k]) == "Phaistos"]
    ph_tab_rest = sorted(k for k, r in DATA.items()
                         if site_of(r) == "Phaistos"
                         and series_label(k) == "TAB" and k not in ph_lames)
    w(f"  PH Lames records={len(ph_lames)} (clusters="
      f"{len({cluster_of(k) for k in ph_lames})}); PH tablet-series rest="
      f"{len(ph_tab_rest)} (clusters={len({cluster_of(k) for k in ph_tab_rest})})")
    w("")

    def fmt_cells(pool):
        lines_c, q_c, frac_c, int_c, wd_c, words_c = [], [], 0, 0, 0, 0
        hide = 0
        per_lines = defaultdict(int)
        per_q = defaultdict(int)
        tokline = []
        for k in pool:
            rec = DATA[k]
            tw = rec.get("transliteratedWords") or []
            for ln in split_lines_keepempty(tw):
                content = [t for t in ln if not is_punct_a(t) and t != RULE]
                if not content:
                    continue
                per_lines[cluster_of(k)] += 1
                tokline.append(len(content))
                if any(is_numeral_a(t.strip()) for t in content
                       if isinstance(t, str)):
                    per_q[cluster_of(k)] += 1
                for t in content:
                    ts = t.strip() if isinstance(t, str) else ""
                    if not ts:
                        continue
                    if is_numeral_a(ts):
                        if ts.isdigit():
                            int_c += 1
                        elif "mina" not in ts:
                            frac_c += 1
                    elif commodity_base_a(ts) == "HIDE":
                        hide += 1
                    if is_clean_phonetic_word(ts):
                        words_c += 1
            for t in tw:
                if isinstance(t, str) and t.strip() in (WORDDIV, WORDDIV2):
                    wd_c += 1
        cells_q = [(per_q[c], per_lines[c]) for c in per_lines]
        return dict(lines=sum(per_lines.values()), qcells=cells_q,
                    fracs=frac_c, ints=int_c, wd=wd_c, words=words_c,
                    hide=hide, tokline=tokline)

    A = fmt_cells(ph_lames)
    Bc = fmt_cells(ph_tab_rest)
    w("  format profile (damaged lines included, r543-comparable):")
    w(f"     {'pop':<12}{'lines':>6}{'q-rate':>8}{'ints':>6}{'fracs':>7}"
      f"{'frac-share':>11}{'tok/l':>7}{'dots':>6}{'words':>7}{'HIDE':>6}")
    for nm, X in (("PH-Lames", A), ("PH-tablets", Bc)):
        qr = (sum(a for a, _ in X["qcells"]) / sum(b for _, b in X["qcells"])
              if X["qcells"] else float("nan"))
        fs = (X["fracs"] / (X["fracs"] + X["ints"])
              if (X["fracs"] + X["ints"]) else float("nan"))
        w(f"     {nm:<12}{X['lines']:>6}{qr:>8.2f}{X['ints']:>6}{X['fracs']:>7}"
          f"{fs:>11.2f}{mean(X['tokline']):>7.2f}{X['wd']:>6}{X['words']:>7}"
          f"{X['hide']:>6}" + ("   [n]" if X["lines"] < 20 else ""))
    ra, rb, p_q = cluster_perm_rate(A["qcells"], Bc["qcells"], rng)
    w(f"     q-rate cluster-perm: Lames={ra:.2f} vs tablets={rb:.2f}  p={p_q:.4f}")
    obs, p_t = perm_mean_diff(A["tokline"], Bc["tokline"], rng)
    w(f"     tok/line line-perm: diff={obs:+.2f}  p={p_t:.4f}")
    fr_cells_a = [(A["fracs"], A["fracs"] + A["ints"])]
    # per-cluster fraction cells
    def frac_cells(pool):
        per = defaultdict(lambda: [0, 0])
        for k in pool:
            rec = DATA[k]
            for t in (rec.get("transliteratedWords") or []):
                if not isinstance(t, str) or is_punct_a(t):
                    continue
                ts = t.strip()
                if is_numeral_a(ts):
                    if ts.isdigit():
                        per[cluster_of(k)][1] += 1
                    elif "mina" not in ts:
                        per[cluster_of(k)][0] += 1
        return [(a, a + b) for a, b in per.values() if a + b]
    ra2, rb2, p_f = cluster_perm_rate(frac_cells(ph_lames),
                                      frac_cells(ph_tab_rest), rng)
    w(f"     fraction-share cluster-perm: Lames={ra2:.2f} vs tablets={rb2:.2f}"
      f"  p={p_f:.4f}")
    # HIDE concentration: hypergeometric on PH HIDE tokens over lines
    ph_hide = [(k, t) for k in ph_lames + ph_tab_rest
               for t in (DATA[k].get("transliteratedWords") or [])
               if isinstance(t, str) and commodity_base_a(t) == "HIDE"]
    n_hl = sum(1 for k, _ in ph_hide if k in ph_lames)
    p_h = hyper_ge(n_hl, len(ph_hide), A["lines"], A["lines"] + Bc["lines"])
    w(f"     strict-head HIDE tokens on Lames: {n_hl}/{len(ph_hide)} on "
      f"{A['lines']}/{A['lines']+Bc['lines']} lines; hypergeom P(>=obs)={p_h:.3f}")
    w("     (the 4th HIDE-BEARING token, PH12a 'VIR+[?]-*339-HIDE+[?]', heads")
    w("      as VIR under the first-head rule; r549's HIDE-bearing census =")
    w("      3 Lames + 1 Label -- the Lames lean is 3/4 on that count.)")
    # doubling compounds on Lames (from r548 list: PH12a/12b/13a/13c)
    dbl = []
    for k in ph_lames + ph_tab_rest:
        for g in (DATA[k].get("words") or []):
            cps = frac_cps(g)
            if cps and len(cps) >= 2 and len(set(cps)) == 1:
                dbl.append(k)
    n_dl = sum(1 for k in dbl if k in ph_lames)
    w(f"     doubling-compound tokens: {n_dl}/{len(dbl)} on Lames")
    dmgA = [census_doc(k, DATA[k])["score"] for k in ph_lames]
    dmgB = [census_doc(k, DATA[k])["score"] for k in ph_tab_rest]
    od, pd_ = perm_mean_diff(dmgA, dmgB, rng)
    w(f"     damage: Lames mean S={mean(dmgA):.2f} vs tablets {mean(dmgB):.2f}"
      f"  perm p={pd_:.4f}")
    w("")
    w("  KN22a-c (the only non-PH/PYR Lames) for contrast: PN + LARGE-integer")
    w("  roster rows (SU-JU-TA 20; PO-DI-PA3 110) -- not the PH texture.")
    w("")
    n_gut = sum(1 for k in ph_lames
                if census_doc(k, DATA[k])["band"] == "GUTTED")
    w("  >>> LAMES verdict: at Phaistos the Lames lean fraction-heavy")
    w(f"      (frac-share {ra2:.2f} vs {rb2:.2f} on the page tablets), carry the")
    w("      HIDE concentration (2/3 strict-head, 3/4 HIDE-bearing) and 4/7")
    w("      of PH's doubling compounds, BUT (i) NO contrast passes its null")
    w(f"      at 6 clusters (fraction lean p={p_f:.2f}; q-rate p={p_q:.2f}; HIDE")
    w(f"      P={p_h:.2f}) -- all UNDERPOWERED; (ii) Lames are the most damaged")
    w(f"      class (mean S {mean(dmgA):.2f} vs {mean(dmgB):.2f}; {n_gut}/14 GUTTED), so single-")
    w("      line 'format' partly = breakage; (iii) all Lames are unstamped.")
    w("      A coherent document-form LEAN (small-commodity / fraction")
    w("      dockets vs page ledgers), NOT a certified stratum.  KN's Lames")
    w("      carry a different (roster) content: the form does not bind the")
    w("      content corpus-wide.")
    w("")

    # ==================================================================
    # SECTION 6 -- SYNTHESIS (research question f)
    # ==================================================================
    w(BAR)
    w("SECTION 6 -- HONEST SYNTHESIS: WHAT THE STAMPS CAN AND CANNOT SAY")
    w(BAR)
    w("")
    w("  THE CENSUS HEADLINE:")
    w(f"   * {n_stamped}/{len(DATA)} records (80.8%) carry a phase stamp, but the value")
    w("     is HT's blanket 'LMIB' for 1110 of them; outside HT the dated")
    w(f"     share is {n_nht}/{len(non_ht)} (45.8%).  The usable early evidence is 43")
    w("     MM-stamped records (27 MMII, 16 MMIII*), i.e. 2.5% of the corpus,")
    w("     vs 1341 LM I-stamped; 331 unstamped; 5 post-LM I; 1 suspect.")
    w("   * the dated strata are GENRE-SKEWED: MMII ~ PH admin+instruments;")
    w("     MMIII ~ instruments+vessels (6 sites incl. Kea); LMIA/LMI ~ cult")
    w("     objects (28/30); LMIB ~ the admin bulk.  Period, site and")
    w("     register are pairwise confounded in the dated subset.")
    w("")
    w("  PERSISTENCE VERDICTS (EARLY=MM-stamped vs LATE=LM I-stamped):")
    w("   * SIGNS PERSIST WHOLESALE: no early syllabogram, no value-pinned")
    w("     fraction rung, and no commodity head except HIDE fails to recur")
    w("     in LATE; the only early-only items (fraction sign Y; head HIDE)")
    w("     are PH/MA site-locals -- site-death and sign-death inseparable.")
    w("   * WORDS BEHAVE AS NAMES SHOULD: PN-shaped early types essentially")
    w("     do not recur (early recurrence 0.10 vs late-internal null 0.42,")
    w("     p=0.025 -- nominal, site-confounded); what crosses the bridge is")
    w("     non-personal: DI-NA-U (MMIIIB vessel -> HT LM IB ledgers, the one")
    w("     solid survivor), the SU-KI-RI- stem, and the libation formula")
    w("     A-TA-I-*301-WA-JA from MMIIIB on.")
    w("   * FORMATS PERSIST AS POSITIVE ATTESTATION: template-concordant")
    w("     entries, the divider dot, integer+fraction notation, the round-")
    w("     number tally -- all inside MM-stamped records; template/divider")
    w("     drift cells are unpowered; the one significant contrast (numeral")
    w("     mix, p=0.007) reads as genre+site, not time.  Operator persist-")
    w("     ence is UNTESTABLE on stamps (zero MM-stamped operator tokens;")
    w("     PH(?)31 is context-empty).")
    w("   * INSTRUMENT CLASSES are MM II-old (Wa/Wb/Wc all stamped at PH);")
    w("     the LM IB novelty is bench SCALE; roundel content grammar varies")
    w("     by SITE not period.")
    w("")
    w("  THE MMIII BRIDGE: real, thin (16 records, 6 sites incl. off-island")
    w("  Kea), instrument-and-vessel shaped, ledger-free; it carries the")
    w("  divider, fraction D, a template-concordant quantified vessel text,")
    w("  name-payload roundels and the libation formula across the MM/LM")
    w("  line -- continuity of apparatus, silence on the chancery.")
    w("")
    w("  WHAT CANNOT BE SAID (hard limits):")
    w("   * HT = LM IB by blanket: any HT-specific institution (the chancery")
    w("     operator system) cannot be dated against HT itself; 'LM IB")
    w("     elaboration' (r548) remains conditional on the PH comparison.")
    w("   * EARLY ~ Phaistos: every EARLY-vs-LATE contrast is also PH-vs-")
    w("     (HT/KH/ZA).  With one early archive there is NO degree of")
    w("     freedom to separate time from place; r458's 'flat' verdict and")
    w("     r548's 'partition-ancient' verdict both survive this round, but")
    w("     neither gains power from the stamps.")
    w("   * the unstamped majority outside HT (54%) and deposit-vs-writing")
    w("     (Geometric/LMIIIA stamps on Linear A) cap every claim: strata")
    w("     are deposit samples, late stamps are upper bounds only.")
    w("")
    w("  BOTTOM LINE: the data-internal chronology, read for the first time")
    w("  corpus-wide, shows ONE writing-and-accounting apparatus present from")
    w("  the MMII deposits onward -- syllabary, fraction system incl. the")
    w("  rare tail, commodity logography, entry template, divider, sealing")
    w("  classes, even off-island use -- with ZERO powered counterexample to")
    w("  continuity, and a personnel layer (names) that turns over exactly")
    w("  as a personnel layer should.  Diachronic CHANGE claims (operator")
    w("  rise, bench industrialization, divider densification) remain")
    w("  conditional/underpowered because the early stratum is one site and")
    w("  43 records.  PARTITION-ANCIENT stands; nothing here can promote it")
    w("  to a powered law.")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("SELF-AUDIT")
    w(BAR)
    w("  (a) Schema enumerated BEFORE use; context shown to be the only")
    w("      dating field; findspot/imageRightsURL ruled out explicitly.")
    w("  (b) Strata registered before tests (Sec. 2); MMIA parked as")
    w("      SUSPECT with sensitivity note; POST excluded and listed.")
    w("  (c) Gates: generic ID-series parse (ZA gate B emerges from it);")
    w("      register gating stated per test; support diagnosed never gating;")
    w("      unparsed ids listed.  R464 guard + declared bare-approx")
    w("      refinement (PHWc46 '≈' no longer counts as a numeral; r548's")
    w("      PH fraction counts shift by that one token where relevant).")
    w("  (d) Damage: r547 protocol; bands printed in every roster; the Lames")
    w("      damage confound quantified and folded into the verdict.")
    w("  (e) Nulls: cluster-respecting draws/permutations B=2000 (template")
    w("      3000); exact hypergeometric/Fisher where cells are tiny; the")
    w("      lexicon test carries BOTH a late-internal null and an early-")
    w("      internal split-half control.  Instrument counts carry NO null.")
    w("      Token-level audits behind the headline cells: JA-SA's late")
    w("      witness re-read as a formula fragment; KEWc2's B-components")
    w("      flagged as an uncertainty-marked reading.")
    w("  (f) Small-N: [n] flags on every EARLY cell; UNDERPOWERED verdicts")
    w("      kept first-class (lexical turnover, MMIII transition, Lames,")
    w("      roundel grammar, operator persistence = UNTESTABLE).")
    w("  (g) Site/period/register confounds stated at every load-bearing")
    w("      step; no claim promoted past them.")
    w("  (h) FIREWALL intact: structural tokens only; no phonetic readings;")
    w("      no affiliation.")
    w("")
    w(BAR)
    w("END OF R554")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT_LINES) + "\n")
    print(f"written: {OUT}  ({len(OUT_LINES)} lines)")


if __name__ == "__main__":
    main()
