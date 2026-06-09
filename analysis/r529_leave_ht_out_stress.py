"""
R529 -- LEAVE-HAGIA-TRIADA-OUT STRESS TEST OF THE HEADLINE DESCRIPTIVE CLAIMS
=============================================================================

QUESTION
--------
~64.5% of the corpus (and ~80% of usable administrative tablets) comes from one
site, Haghia Triada (HT).  Do the program's headline DESCRIPTIVE claims survive
on the corpus WITHOUT HT, or do they describe one archive's house style?

WHAT IS NEW vs R485 / R489 / R482 (stated precisely)
----------------------------------------------------
* R485 (predictive validation) split the account tablets TRAIN/TEST at RANDOM
  BY-TABLET (seed=485); it did NOT hold out a SITE.  Both folds were
  HT-dominated, so R485 validates within-distribution generalisation, not
  cross-site generalisation.  The site-stratified holdout here is NEW.
* R489 (robustness audit) bootstrapped/jackknifed WITHIN the full corpus
  (cluster unit = tablet, never = site).  A leave-one-SITE-out / HT-vs-rest
  decomposition of the headline statistics is NEW.
* R482 (per-site profiles) characterised each site (volume/support/genre/
  enrichment) but did NOT recompute the headline claims (entry-template C,
  KU-RO closure, commodity-ladder rank order) on the non-HT stratum.
* R462 (libation pericope) is naturally non-HT; it is CONFIRMED here as the
  contrast case, with its site spread re-reported, not re-derived.
* R450/R467 (Khania roundel Wc system) are CITED for the inverse question
  (what non-HT has that HT lacks), not redone.

CLAIMS STRESS-TESTED (full-corpus reproduction -> non-HT recompute -> verdict)
------------------------------------------------------------------------------
 1. Admin entry-template order PN < CLF < COM < NUM (R478 C~0.992).
 2. KU-RO arithmetic closure (R397/R459/R489 61.5% of testable sections).
 3. Operator inventory KU-RO / KI-RO / PO-TO-KU-RO / SA-RA2 / A-DU:
    attestation + structural slot outside HT.
 4. Commodity ladder (R475/R482: grain > oil > wine ~ figs ~ olives >
    aromatics > livestock > textile): non-HT rank order + rank correlation.
 5. Libation pericope slot order (R462 C=1.0) -- the natural non-HT contrast.
 6. (cheap optional) word-divider density (R495) HT vs non-HT; R525's
    entry-ordering machinery is NOT redone (cited).
 +  INVERSE: what the non-HT corpus contains that HT lacks.

DATA GUARDS
-----------
* SITE SPLIT: rec['site'] == 'Haghia Triada' EXACTLY (the only HT-like string
  in the data; verified: every HT*-prefixed id carries it and no other id does).
* R464 NUMERAL GUARD everywhere: tokens with ASCII letters or '*' are NEVER
  numerals (PA3 / RA2 / SA-RA2 / *301 are sign-names); quantities are parsed
  only from explicit numeric tokens.
* NEW DATA GUARD (found this round): ALL 44 Zakros tablet-series records
  (plain-number ids ZA1..ZA33, sides a/b -- the GORILA Kato Zakros page
  TABLETS, with PN+NUM ledger lines, GRA+PA/VIN/OLIV quantities and the KU-RO
  total on ZA15b) carry support='Stone vessel' in lineara.xyz.  The
  established support-based admin gate (R478/R489) therefore silently DROPPED
  the entire second-largest non-HT account archive.  Every non-HT statistic is
  computed BOTH ways:
     gate A (established, support-based; strict comparability with R478/R489)
     gate B (corrected: + Zakros plain-number ids treated as tablets).

FIREWALL: descriptive claims only; no phonetic reading, no affiliation claim.
Honest UNDERPOWERED verdicts where non-HT N is small -- small N is itself a
key finding.  Permutation/bootstrap nulls >= 2000 wherever applicable.

Interpreter: Python 3, STDLIB ONLY.
Run : D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r529_leave_ht_out_stress.py
Out : E:/OneDrive/Coding/LinA/analysis/r529_leave_ht_out_stress_results.txt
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
from statistics import mean, pstdev

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r529_leave_ht_out_stress_results.txt"

SEED = 529
B_PERM = 5000      # permutation nulls
B_BOOT = 2000      # cluster bootstraps
MC_RAND = 200      # per-case MC random-order baseline (transfer test)

_L: list[str] = []


def w(s: str = "") -> None:
    _L.append(s)
    print(s)


# =====================================================================
# 0.  LOAD + SITE SPLIT
# =====================================================================
DATA = json.loads(open(CORPUS, encoding="utf-8").read())
SITE_HT = "Haghia Triada"


def site_of(rec):
    return (rec.get("site") or "(none)") if isinstance(rec, dict) else "(none)"


def is_ht(rec):
    return site_of(rec) == SITE_HT


N_TOTAL = len(DATA)
N_HT = sum(1 for r in DATA.values() if is_ht(r))
N_NON = N_TOTAL - N_HT

# Zakros tablet-series override (data guard, see header)
ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")


def is_za_tablet(tid, rec):
    return site_of(rec) == "Zakros" and bool(ZA_TAB_RE.match(tid))


# =====================================================================
# 1.  RESAMPLING / STATS HELPERS (stdlib only; R489 conventions)
# =====================================================================
def percentile(sorted_vals, q):
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def boot_ci_ratio(units, num_den_fn, B, rng):
    """Cluster bootstrap of a pooled ratio.  units: list; num_den_fn(units)->(num,den)."""
    n = len(units)
    if n == 0:
        return dict(point=float("nan"), lo=float("nan"), hi=float("nan"), sd=float("nan"), n=0)
    num, den = num_den_fn(units)
    point = num / den if den else float("nan")
    reps = []
    for _ in range(B):
        samp = [units[rng.randrange(n)] for _ in range(n)]
        nu, de = num_den_fn(samp)
        if de:
            reps.append(nu / de)
    reps.sort()
    return dict(point=point,
                lo=percentile(reps, 2.5), hi=percentile(reps, 97.5),
                sd=(pstdev(reps) if len(reps) > 1 else 0.0), n=n,
                nreps=len(reps))


def binom_cdf(k, n, p):
    if p <= 0:
        return 1.0
    if p >= 1:
        return 0.0 if k < n else 1.0
    return sum(math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i)) for i in range(0, k + 1))


def clopper_pearson(k, n, alpha=0.05):
    """Exact binomial 95% CI via bisection (stdlib)."""
    if n == 0:
        return float("nan"), float("nan")
    if k == 0:
        lo = 0.0
    else:
        f = lambda p: 1.0 - binom_cdf(k - 1, n, p) - alpha / 2.0   # increasing in p
        a, b = 0.0, 1.0
        for _ in range(200):
            m = (a + b) / 2
            if f(m) < 0:
                a = m
            else:
                b = m
        lo = (a + b) / 2
    if k == n:
        hi = 1.0
    else:
        g = lambda p: binom_cdf(k, n, p) - alpha / 2.0             # decreasing in p
        a, b = 0.0, 1.0
        for _ in range(200):
            m = (a + b) / 2
            if g(m) > 0:
                a = m
            else:
                b = m
        hi = (a + b) / 2
    return lo, hi


def avg_ranks(vals):
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for kk in range(i, j + 1):
            ranks[order[kk]] = r
        i = j + 1
    return ranks


def pearson(a, b):
    n = len(a)
    ma, mb = mean(a), mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if sa == 0 or sb == 0:
        return float("nan")
    return sum((a[i] - ma) * (b[i] - mb) for i in range(n)) / (sa * sb)


def spearman_exact_perm(x, y):
    """Spearman rho (average ranks) + EXACT one-sided permutation p over all
    n! pairings (n=8 -> 40320; feasible).  Returns (rho, p_ge)."""
    rx, ry = avg_ranks(x), avg_ranks(y)
    rho = pearson(rx, ry)
    n = len(x)
    cnt = 0
    tot = 0
    for pm in permutations(range(n)):
        r = pearson(rx, [ry[i] for i in pm])
        if r == r and r >= rho - 1e-12:
            cnt += 1
        tot += 1
    return rho, cnt / tot


# =====================================================================
# 2.  SHARED TOKEN MACHINERY (verbatim from R489, the audited versions)
# =====================================================================
DAMAGE = "\U0001076b"
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"
APPROX = "≈"
NUM_RE = re.compile(r"^\d+$")
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")

# ---- KU-RO closure machinery (R459 structural read as re-derived in R489) --
SEP = {"\n", WORDDIV, WORDDIV2, "—", "–", "|", ":", "·", "", "?"}
KURO, POTOKURO, KIRO = "KU-RO", "PO-TO-KU-RO", "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}
DIVIDER_GLYPHS = {WORDDIV, WORDDIV2}
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4), "³⁄₄": Fraction(3, 4),
    "¹⁄₃": Fraction(1, 3), "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16), "³⁄₈": Fraction(3, 8),
    "⅝": Fraction(5, 8), "13/20": Fraction(13, 20), "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}
COMMODITY_HEADS_K = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL",
                     "CAPm", "CAP", "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE",
                     "LANA", "AROM", "CROC", "FAR")
EXACT_COMMODITY_K = {"NI", "KU"}


def _is_int_tok(t):
    return isinstance(t, str) and t.isdigit()


def _tok_frac(t, policy):
    base = t.replace(APPROX, "").strip()
    if base not in FRAC_VALUE:
        return None
    val = FRAC_VALUE[base]
    if policy == "int":
        return Fraction(0)
    if policy == "half":
        return val if val == Fraction(1, 2) else Fraction(0)
    return val


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def parse_quantity(tokens, policy="full"):
    total = Fraction(0)
    has = False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP or ts in DIVIDER_GLYPHS or ts == DAMAGE:
            continue
        if _is_int_tok(ts):
            total += Fraction(int(ts))
            has = True
            continue
        fr = _tok_frac(ts, policy)
        if fr is not None:
            total += fr
            has = True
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


def is_damaged(tokens):
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


def is_admin_k(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def is_admin_k_corr(tid, rec):
    return is_admin_k(tid, rec) or is_za_tablet(tid, rec)


def band(residual):
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


def kuro_sections_for_tablet(tid, rec, policy="full"):
    tw = rec.get("transliteratedWords") or []
    if KURO not in tw:
        return []
    lines = split_lines(tw)
    boundary_idx = set()
    for i, ln in enumerate(lines):
        if ln and ln[0] in TOTAL_WORDS:
            boundary_idx.add(i)
        if any(t == "—" for t in ln):
            boundary_idx.add(i)
    out = []
    prev = -1
    prior_kuro_vals = []
    for bi in sorted(boundary_idx):
        ln = lines[bi]
        head = ln[0] if ln else None
        if head == KURO:
            block = lines[prev + 1:bi]
            kuro_comm = first_commodity_k(ln[1:])
            kval, _ = parse_quantity(ln[1:], policy)
            if kuro_comm is None and bi > 0:
                above = lines[bi - 1]
                q_above, has_above = parse_quantity(above, policy)
                if not has_above:
                    c_above = first_commodity_k(above)
                    if c_above is not None:
                        kuro_comm = c_above
            local_items = []
            for el in block:
                q, has = parse_quantity(el, policy)
                if has:
                    local_items.append((el, q, first_commodity_k(el)))
            local_sum = (sum((q for _, q, _ in local_items), Fraction(0))
                         if local_items else None)
            struct_items = local_items
            struct_sum = local_sum
            model = "local"
            if kuro_comm is not None:
                col = []
                for el in lines[:bi]:
                    if not el or el[0] in TOTAL_WORDS:
                        continue
                    if first_commodity_k(el) == kuro_comm:
                        q, has = parse_quantity(el, policy)
                        if has:
                            col.append((el, q, kuro_comm))
                if col:
                    col_sum = sum((q for _, q, _ in col), Fraction(0))
                    if (kval is not None and local_sum is not None
                            and abs(col_sum - kval) <= abs(local_sum - kval)):
                        struct_items, struct_sum, model = col, col_sum, "column"
                    elif local_sum is None:
                        struct_items, struct_sum, model = col, col_sum, "column"
            if prior_kuro_vals and kval is not None:
                cur_best = (abs(struct_sum - kval) if struct_sum is not None else None)
                if cur_best is None or cur_best > 1:
                    base_local = local_sum if local_sum is not None else Fraction(0)
                    grand = sum(prior_kuro_vals, Fraction(0)) + base_local
                    if cur_best is None or abs(grand - kval) < cur_best:
                        struct_sum, model = grand, "grand"
                        struct_items = local_items
            dmg = is_damaged([t for el in block for t in el])
            if model == "column":
                dmg = is_damaged([t for el, _, _ in struct_items for t in el])
            resid = ((struct_sum - kval)
                     if (struct_sum is not None and kval is not None) else None)
            if kval is None:
                verdict = "NO-TOTAL"
            elif bi == 0:
                verdict = "HEADER"
            else:
                verdict = band(resid) if resid is not None else "NO-ITEMS"
            out.append({"verdict": verdict, "damaged": dmg, "model": model,
                        "kval": kval, "ssum": struct_sum})
            if kval is not None:
                prior_kuro_vals.append(kval)
        prev = bi
    return out


# ---- admin entry-template machinery (R478 as re-derived in R489) -----------
PUNCT_A = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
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
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU"}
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
    "DA-KA", "I-RA2", "MA-DI", "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME", "WA-JA-PI"}
CANON_ORDER_A = ["PN", "CLF", "COM", "NUM"]
CANON_IDX_A = {s: i for i, s in enumerate(CANON_ORDER_A)}


def norm_a(t):
    return "".join(SUB.get(c, c) for c in t)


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
    if "⁄" in s or s.startswith("≈"):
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


def is_admin_a(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()
            or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def is_admin_a_corr(tid, rec):
    return is_admin_a(tid, rec) or is_za_tablet(tid, rec)


def split_lines_keepempty(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            lines.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def build_admin_entries(gate):
    """tid -> list of collapsed slot seqs (UNDAMAGED content entries, >=2
    distinct ordering slots) -- the R478/R489 RAW population, under `gate`."""
    per_tablet = defaultdict(list)
    for tid, rec in DATA.items():
        if not isinstance(rec, dict) or not gate(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        for ln in split_lines_keepempty(tw):
            dmg = any(isinstance(t, str) and DAMAGE in t for t in ln)
            content = [t for t in ln if not is_punct_a(t)]
            if not content:
                continue
            types = [tok_type_a(t) for t in content]
            if "TOTAL" in types:
                continue
            if dmg:
                continue
            coll = []
            for x in types:
                if x not in ("PN", "CLF", "COM", "NUM"):
                    continue
                if not coll or coll[-1] != x:
                    coll.append(x)
            if len(set(coll)) >= 2:
                per_tablet[tid].append(coll)
    return per_tablet


def C_admin_from_seqs(seqs):
    conc = disc = 0
    for order in seqs:
        idxs = [CANON_IDX_A[s] for s in order]
        for a, b in combinations(range(len(idxs)), 2):
            if idxs[a] < idxs[b]:
                conc += 1
            elif idxs[a] > idxs[b]:
                disc += 1
    return conc, disc


def precedence_votes(seqs):
    """#entries with first-occurrence A before B, per unordered slot pair."""
    votes = Counter()
    for s in seqs:
        first = {}
        for i, x in enumerate(s):
            first.setdefault(x, i)
        ks = sorted(first)
        for a, b in combinations(ks, 2):
            if first[a] < first[b]:
                votes[(a, b)] += 1
            else:
                votes[(b, a)] += 1
    return votes


def toposort_from_votes(votes, slots=("PN", "CLF", "COM", "NUM")):
    """Majority-edge topological sort.  Returns (order_list_or_None, info)."""
    edges = set()
    missing = []
    for a, b in combinations(slots, 2):
        ab, ba = votes.get((a, b), 0), votes.get((b, a), 0)
        if ab == ba == 0:
            missing.append((a, b))
        elif ab > ba:
            edges.add((a, b))
        elif ba > ab:
            edges.add((b, a))
        else:
            missing.append((a, b))   # tie
    indeg = {s: 0 for s in slots}
    for a, b in edges:
        indeg[b] += 1
    order = []
    avail = sorted([s for s in slots if indeg[s] == 0])
    while avail:
        x = avail.pop(0)   # alphabetical when underdetermined (noted via missing)
        order.append(x)
        for a, b in list(edges):
            if a == x:
                edges.discard((a, b))
                indeg[b] -= 1
                if indeg[b] == 0:
                    avail.append(b)
        avail.sort()
    ok = len(order) == len(slots)
    return (order if ok else None), missing


def perm_null_C(seqs, B, rng):
    """Per-entry random slot-permutation null for pooled C; one-sided p."""
    conc, disc = C_admin_from_seqs(seqs)
    tot = conc + disc
    c_obs = conc / tot if tot else float("nan")
    ge = 0
    null_vals = []
    for _ in range(B):
        sh = []
        for s in seqs:
            ss = s[:]
            rng.shuffle(ss)
            sh.append(ss)
        c2, d2 = C_admin_from_seqs(sh)
        t2 = c2 + d2
        v = c2 / t2 if t2 else float("nan")
        null_vals.append(v)
        if v == v and v >= c_obs - 1e-12:
            ge += 1
    nv = [v for v in null_vals if v == v]
    return c_obs, (1 + ge) / (1 + B), (mean(nv) if nv else float("nan")), (pstdev(nv) if len(nv) > 1 else 0.0)


def subset_C_report(label, per_tablet, rng_perm, rng_boot, do_perm=True):
    seqs = [s for v in per_tablet.values() for s in v]
    conc, disc = C_admin_from_seqs(seqs)
    tot = conc + disc
    cval = conc / tot if tot else float("nan")
    w(f"  [{label}]")
    w(f"     tablets contributing       : {len(per_tablet)}")
    w(f"     entries (>=2 ordering slots): {len(seqs)}")
    w(f"     concordant / discordant     : {conc} / {disc}   (pairs={tot})")
    w(f"     C = {cval:.4f}" if tot else "     C = (no pairs)")
    if tot and do_perm:
        c_obs, p, nmean, nsd = perm_null_C(seqs, B_PERM, rng_perm)
        w(f"     permutation null ({B_PERM}x per-entry slot shuffles): "
          f"null mean C={nmean:.4f} (sd {nsd:.4f}); one-sided p={p:.5f}")
    if len(per_tablet) >= 5 and tot:
        units = list(per_tablet.values())
        def ndfn(us):
            c = d = 0
            for u in us:
                cc, dd = C_admin_from_seqs(u)
                c += cc
                d += dd
            return c, c + d
        bd = boot_ci_ratio(units, ndfn, B_BOOT, rng_boot)
        w(f"     cluster bootstrap over tablets (B={B_BOOT}): "
          f"95% CI [{bd['lo']:.4f}, {bd['hi']:.4f}]  (sd {bd['sd']:.4f})")
    return dict(C=cval, pairs=tot, conc=conc, disc=disc,
                n_tab=len(per_tablet), n_ent=len(seqs))


# =====================================================================
# CLAIM 1 -- ADMIN ENTRY TEMPLATE  PN < CLF < COM < NUM
# =====================================================================
def claim1():
    w("=" * 78)
    w("CLAIM 1.  ADMIN ENTRY-TEMPLATE ORDER  PN < CLF < COM < NUM  (R478/R489)")
    w("=" * 78)
    w("")
    w("  Full-corpus headline (R478 RAW, re-derived in R489): C=0.9919")
    w("  (1106/1115 pairs, 915 entries, 271 tablets).  R485 validated this")
    w("  out-of-sample but with a RANDOM by-tablet split -- NOT a site holdout.")
    w("  Here: HT-only vs non-HT decomposition + HT-trained -> non-HT transfer.")
    w("  RAW (no hoisting) read; UNDAMAGED content entries; R464 numeral guard.")
    w("")

    per_tab_A = build_admin_entries(is_admin_a)
    per_tab_B = build_admin_entries(is_admin_a_corr)
    sites = {tid: site_of(DATA[tid]) for tid in per_tab_B}

    # honesty note: non-HT docs passing the SUPPORT half of the gate but
    # dropped by the established id-PREFIX half (tiny sites)
    miss = [tid for tid, rec in DATA.items()
            if isinstance(rec, dict) and not is_ht(rec)
            and not is_admin_a_corr(tid, rec)
            and any(s in (rec.get("support") or "")
                    for s in ("Tablet", "Lames", "bar", "Nodul", "Roundel",
                              "Sealing", "Label"))]
    w(f"  (gate note: {len(miss)} further non-HT docs have admin supports but")
    w(f"   fail the established id-prefix gate -- tiny sites, kept out for")
    w(f"   strict comparability with R478/R489: {sorted(miss)[:12]}{' ...' if len(miss) > 12 else ''})")
    w("")

    full_A = per_tab_A
    ht_A = {t: v for t, v in per_tab_A.items() if sites.get(t, site_of(DATA[t])) == SITE_HT}
    non_A = {t: v for t, v in per_tab_A.items() if sites.get(t, site_of(DATA[t])) != SITE_HT}
    non_B = {t: v for t, v in per_tab_B.items() if sites[t] != SITE_HT}

    rng_perm = random.Random(SEED)
    rng_boot = random.Random(SEED + 1)

    w("  -- REPRODUCTION (gate A = established support gate, R478/R489 pop.) --")
    res_full = subset_C_report("FULL corpus, gate A", full_A, rng_perm, rng_boot, do_perm=False)
    ok = (res_full["n_ent"] == 915 and abs(res_full["C"] - 0.9919) < 0.0005)
    w(f"     reproduction vs published 915 entries / C=0.9919 : "
      f"{'AGREES' if ok else 'DIFFERS -- reported honestly'}")
    w("")
    w("  -- HT-ONLY (gate A; identical under gate B) --")
    res_ht = subset_C_report("HT only", ht_A, rng_perm, rng_boot, do_perm=False)
    w("")
    w("  -- NON-HT, gate A (established; Zakros tablets EXCLUDED by support tag) --")
    res_nA = subset_C_report("non-HT, gate A", non_A, rng_perm, rng_boot)
    w("")
    w("  -- NON-HT, gate B (corrected; + the 44 mis-supported Zakros tablets) --")
    res_nB = subset_C_report("non-HT, gate B", non_B, rng_perm, rng_boot)
    w("")

    # pairwise precedence + derived order, non-HT
    for label, sub in (("non-HT gate A", non_A), ("non-HT gate B", non_B)):
        seqs = [s for v in sub.values() for s in v]
        votes = precedence_votes(seqs)
        w(f"  Pairwise precedence, {label} (A-before-B / B-before-A):")
        for a, b in combinations(CANON_ORDER_A, 2):
            ab, ba = votes.get((a, b), 0), votes.get((b, a), 0)
            n = ab + ba
            pct = (100.0 * max(ab, ba) / n) if n else float("nan")
            maj = f"{a}<{b}" if ab >= ba else f"{b}<{a}"
            w(f"     {a:>3} . {b:<3} : {ab:4d} / {ba:<4d}  (n={n};"
              + (f" majority {maj} at {pct:.1f}%)" if n else " UNATTESTED)"))
        order, missing = toposort_from_votes(votes)
        if order:
            w(f"     => derived total order: {' < '.join(order)}"
              + ("   [MATCHES canon]" if order == CANON_ORDER_A else "   [DIFFERS from canon]"))
        else:
            w("     => no complete order derivable (cycle)")
        if missing:
            w(f"     unattested/tied pairs: {missing} -- order on these is "
              f"interpolated, not evidenced")
        w("")

    # HT-trained -> non-HT transfer (the genuine leave-HT-out validation)
    w("  HT-TRAINED -> NON-HT TRANSFER (R485 Task-1 protocol, site-stratified):")
    ht_seqs = [s for v in ht_A.values() for s in v]
    votes_ht = precedence_votes(ht_seqs)
    order_ht, missing_ht = toposort_from_votes(votes_ht)
    w(f"     order learned from HT entries only ({len(ht_seqs)} entries): "
      f"{' < '.join(order_ht) if order_ht else 'NONE'}"
      + (f"  [unattested pairs: {missing_ht}]" if missing_ht else ""))
    if order_ht:
        pos = {s: i for i, s in enumerate(order_ht)}
        rngmc = random.Random(SEED + 2)
        for label, sub in (("gate A", non_A), ("gate B", non_B)):
            seqs = [s for v in sub.values() for s in v]
            hit = 0
            autofail = 0
            rnd_acc = 0.0
            for s in seqs:
                pred = sorted(set(s), key=lambda x: pos[x])
                if len(s) != len(set(s)):
                    autofail += 1
                if pred == s:
                    hit += 1
                hits_mc = 0
                for _ in range(MC_RAND):
                    sh = s[:]
                    rngmc.shuffle(sh)
                    if sh == s:
                        hits_mc += 1
                rnd_acc += hits_mc / MC_RAND
            n = len(seqs)
            if n:
                lo, hi = clopper_pearson(hit, n)
                w(f"     non-HT {label}: exact-order acc = {hit}/{n} = {100.0*hit/n:.1f}%"
                  f"  (95% CI [{100*lo:.1f}, {100*hi:.1f}]%)"
                  f"  random-permutation baseline = {100.0*rnd_acc/n:.1f}%"
                  f"  (repeat-slot auto-fails: {autofail})")
    w("")

    # the actual non-HT inversions (honesty: show the discordant entries)
    w("  Non-HT DISCORDANT entries (gate B) -- every inversion, verbatim slots:")
    for tid, v in sorted(non_B.items()):
        for s in v:
            c, d = C_admin_from_seqs([s])
            if d:
                w(f"     {tid:<12} [{sites[tid]}]  slot seq: {'-'.join(s)}")
    w("")

    # per-site decomposition (gate B)
    w("  PER-SITE decomposition (gate B; RAW C):")
    by_site = defaultdict(dict)
    for tid, v in per_tab_B.items():
        by_site[sites[tid]][tid] = v
    rows = []
    for s, sub in by_site.items():
        seqs = [x for vv in sub.values() for x in vv]
        c, d = C_admin_from_seqs(seqs)
        rows.append((s, len(sub), len(seqs), c, d,
                     (c / (c + d)) if (c + d) else float("nan")))
    rows.sort(key=lambda r: -r[2])
    w("     site            tablets entries  conc disc      C")
    for s, nt, ne, c, d, cv in rows:
        cs = f"{cv:.4f}" if cv == cv else "   --"
        flag = "" if (c + d) >= 30 else "   [SMALL-N]"
        w(f"     {s:<15} {nt:6d} {ne:7d} {c:5d} {d:4d}  {cs}{flag}")
    w("")
    return dict(full=res_full, ht=res_ht, nonA=res_nA, nonB=res_nB)


# =====================================================================
# CLAIM 2 -- KU-RO ARITHMETIC CLOSURE OUTSIDE HT
# =====================================================================
def claim2():
    w("=" * 78)
    w("CLAIM 2.  KU-RO ARITHMETIC CLOSURE  (R397/R459/R489: 61.5% = 16/26)")
    w("=" * 78)
    w("")
    w("  R459 single-level STRUCTURAL read, fraction policy 'full' (the audited")
    w("  R489 implementation, copied verbatim).  TESTABLE = undamaged + KU-RO")
    w("  carries a numeral; CLOSED = |residual| <= 1.")
    w("")

    def collect(gate):
        per_tab = {}
        for tid, rec in DATA.items():
            if not isinstance(rec, dict) or not gate(tid, rec):
                continue
            secs = kuro_sections_for_tablet(tid, rec, "full")
            if secs:
                per_tab[tid] = secs
        return per_tab

    def tally(per_tab, only=None):
        closed = testable = 0
        ids = []
        for tid, secs in per_tab.items():
            ht = is_ht(DATA[tid])
            if only == "HT" and not ht:
                continue
            if only == "NON" and ht:
                continue
            t_here = c_here = 0
            for s in secs:
                if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"]:
                    t_here += 1
                    if s["verdict"] in ("EXACT", "NEAR-FRAC"):
                        c_here += 1
            if t_here:
                ids.append(tid)
            closed += c_here
            testable += t_here
        return closed, testable, ids

    per_A = collect(is_admin_k)
    per_B = collect(is_admin_k_corr)

    cF, tF, idsF = tally(per_A)
    w(f"  REPRODUCTION (gate A, full corpus): {cF}/{tF} = "
      f"{100.0*cF/tF:.1f}% closed  ({len(idsF)} tablets)"
      + ("   [AGREES with published 16/26 = 61.5%]" if (cF, tF) == (16, 26)
         else "   [DIFFERS -- reported honestly]"))
    cH, tH, idsH = tally(per_A, "HT")
    w(f"  HT-only  (gate A): {cH}/{tH} closed  ({len(idsH)} tablets)")
    cN, tN, idsN = tally(per_A, "NON")
    w(f"  non-HT   (gate A): {cN}/{tN} closed  ({len(idsN)} tablets)")
    w("")

    # every non-HT doc carrying the KU-RO token at all (any support)
    w("  ALL non-HT documents carrying an exact KU-RO token (any support):")
    nonht_kuro = []
    for tid, rec in DATA.items():
        if not isinstance(rec, dict) or is_ht(rec):
            continue
        tw = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
        if KURO in tw:
            nonht_kuro.append(tid)
    for tid in sorted(nonht_kuro):
        rec = DATA[tid]
        secs = kuro_sections_for_tablet(tid, rec, "full")
        sv = "; ".join(f"{s['verdict']}{'/dmg' if s['damaged'] else ''}"
                       f"(model={s['model']}, KU-RO={s['kval']}, items={s['ssum']})"
                       for s in secs)
        w(f"     {tid:<10} site={site_of(rec):<10} support={rec.get('support')!r}")
        w(f"        structural sections: {sv if sv else '(none parsed)'}")
        txt = " ".join(t if t != "\n" else "/" for t in
                       (rec.get("transliteratedWords") or []) if isinstance(t, str))
        w(f"        text: {txt[:150]}")
    w(f"     -> total non-HT KU-RO documents: {len(nonht_kuro)}"
      f"   (vs {sum(1 for tid, r in DATA.items() if isinstance(r, dict) and is_ht(r) and KURO in (r.get('transliteratedWords') or []))} at HT)")
    w("")

    cNB, tNB, idsNB = tally(per_B, "NON")
    w(f"  non-HT (gate B, + Zakros tablets): {cNB}/{tNB} closed "
      f"({len(idsNB)} tablets: {sorted(idsNB)})")
    if tNB:
        lo, hi = clopper_pearson(cNB, tNB)
        w(f"     exact binomial 95% CI for non-HT closure rate: "
          f"[{100*lo:.1f}, {100*hi:.1f}]%  (n={tNB})")
    w("")

    # ZA15 cross-face note
    za_a = DATA.get("ZA15a")
    za_b = DATA.get("ZA15b")
    if za_a and za_b:
        qa, _ = parse_quantity([t for t in (za_a.get("transliteratedWords") or [])
                                if isinstance(t, str)], "full")
        w("  ZA15 cross-face probe (the corrected-gate extra section):")
        w(f"     ZA15b: KU-RO VIN 78; same-face items sum = 3 (KA-DI VIN 3) -> "
          f"per-record MISMATCH.")
        w(f"     ZA15a (other face) total of all numerals = {float(qa):.1f} "
          f"(+3 on face b = {float(qa) + 3:.1f}); 78 is NOT")
        w("     reproduced by any simple face combination -> ZA15's KU-RO does")
        w("     not verifiably close on the surviving text (faces damaged/partial).")
        w("     The R459 per-record read cannot see cross-face structure -- a")
        w("     method limit, flagged, not evidence against closure per se.")
    w("")
    w("  VERDICT (claim 2): UNDERPOWERED outside HT.  HT carries "
      f"{tH} of the {tF} testable sections (closing {cH}/{tH}); the non-HT")
    w(f"  corpus supplies {tN} testable section under the established gate --")
    w("  PH(?)31a, a Phaistos CAPm column, which closes EXACT (an encouraging")
    w(f"  anecdote, not a rate) -- and {tNB} under the corrected gate (adding")
    w("  ZA15b, which does NOT close on the surviving text: 1/2).  With an")
    w("  exact binomial CI spanning nearly the whole unit interval on n=2 (see")
    w("  above), the 61.5% closure RATE can be neither confirmed nor refuted")
    w("  outside HT on this corpus.")
    w("")
    return dict(full=(cF, tF), ht=(cH, tH), nonA=(cN, tN), nonB=(cNB, tNB),
                nonht_docs=len(nonht_kuro))


# =====================================================================
# CLAIM 3 -- OPERATOR INVENTORY OUTSIDE HT
# =====================================================================
OPS = ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"]


def claim3():
    w("=" * 78)
    w("CLAIM 3.  OPERATOR INVENTORY  KU-RO / KI-RO / PO-TO-KU-RO / SA-RA2 / A-DU")
    w("=" * 78)
    w("")
    w("  Exact-token matching after subscript normalisation (SA-RA₂ -> SA-RA2);")
    w("  near-misses (A-SA-RA2, A-KI-RO, KU-RO-TU) are NOT counted (stated).")
    w("  Structural slot = (line-initial?, numeral later in same line?).")
    w("")
    summary = {}
    for op in OPS:
        occ = []   # (tid, site, support, line_tokens, line_initial, has_num_after)
        docs_ht = set()
        docs_non = set()
        for tid, rec in DATA.items():
            if not isinstance(rec, dict):
                continue
            tw = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
            lines = split_lines(tw)
            for ln in lines:
                content = [t for t in ln if not is_punct_a(t)]
                for i, t in enumerate(content):
                    if norm_a(t).strip() == op:
                        li = (i == 0)
                        num_after = any(is_numeral_a(norm_a(x)) for x in content[i + 1:])
                        occ.append((tid, site_of(rec), rec.get("support"),
                                    content, li, num_after))
                        (docs_ht if is_ht(rec) else docs_non).add(tid)
        n_ht = sum(1 for o in occ if o[1] == SITE_HT)
        n_non = len(occ) - n_ht
        ndoc = len(docs_ht) + len(docs_non)
        lo, hi = clopper_pearson(len(docs_ht), ndoc) if ndoc else (float("nan"),) * 2
        w(f"  {op:<12} tokens: HT={n_ht:3d} non-HT={n_non:2d}   docs: HT={len(docs_ht):2d} "
          f"non-HT={len(docs_non):2d}  (HT doc-share {100.0*len(docs_ht)/ndoc if ndoc else float('nan'):.0f}%,"
          f" 95% CI [{100*lo:.0f},{100*hi:.0f}]%)")
        ht_occ = [o for o in occ if o[1] == SITE_HT]
        if ht_occ:
            li_pct = 100.0 * sum(1 for o in ht_occ if o[4]) / len(ht_occ)
            na_pct = 100.0 * sum(1 for o in ht_occ if o[5]) / len(ht_occ)
            w(f"     HT structural profile  : line-initial {li_pct:.0f}%, "
              f"numeral-after {na_pct:.0f}%  (n={len(ht_occ)})")
        non_occ = [o for o in occ if o[1] != SITE_HT]
        for tid, st, sup, content, li, na in non_occ:
            w(f"     non-HT occurrence {tid:<10} [{st}, {sup}] "
              f"line-initial={'Y' if li else 'N'} numeral-after={'Y' if na else 'N'}")
            w(f"        line: {' '.join(content)[:110]}")
        nonht_sites = sorted({o[1] for o in non_occ})
        summary[op] = dict(tok_ht=n_ht, tok_non=n_non, doc_ht=len(docs_ht),
                           doc_non=len(docs_non), sites=nonht_sites)
        w("")
    w("  VERDICT (claim 3): the chancery operator INVENTORY is essentially an")
    w("  HT house system.  KI-RO, PO-TO-KU-RO and SA-RA2 are 100% HT (0 non-HT")
    w("  docs each).  KU-RO appears on exactly 2 non-HT documents (PH(?)31a,")
    w("  ZA15b) -- both line-initial with a following numeral, i.e. the SAME")
    w("  structural slot as at HT -- and A-DU heads entry blocks on 3 non-HT")
    w("  documents (KH11, KH23, TY3a), again in the HT slot (line-initial,")
    w("  followed by commodity+numeral entries).  So: the SLOT generalises in")
    w("  the few attestations that exist; the SYSTEM (arrears KI-RO, grand")
    w("  total PO-TO-KU-RO, allocation SA-RA2) is unattested outside HT.")
    w("")
    return summary


# =====================================================================
# CLAIM 4 -- COMMODITY LADDER OUTSIDE HT
# =====================================================================
GROUPS = [
    ("grain",     ("GRA", "FAR")),
    ("oil",       ("OLE",)),
    ("wine",      ("VIN",)),
    ("figs",      ("FIC", "NI")),
    ("olives",    ("OLIV",)),
    ("aromatics", ("CYP", "AROM", "CROC")),
    ("livestock", ("BOS", "OVIS", "CAP", "SUS", "EQU")),
    ("textile",   ("TELA", "TEL", "LANA")),
]
GROUP_NAMES = [g for g, _ in GROUPS]
# the claimed ladder, ties encoded as average ranks:
# grain > oil > wine ~ figs ~ olives > aromatics > livestock > textile
CLAIM_RANK = {"grain": 1.0, "oil": 2.0, "wine": 4.0, "figs": 4.0,
              "olives": 4.0, "aromatics": 6.0, "livestock": 7.0, "textile": 8.0}


def group_of_tok(tok):
    t = norm_a(tok).strip()
    if not t or t.startswith("*"):
        return None
    head = re.split(r"[+\-]", t)[0]
    for g, heads in GROUPS:
        if head in heads:
            if head == "NI" and "-" in t:   # NI the syllabogram inside words
                return None
            return g
    return None


def claim4():
    w("=" * 78)
    w("CLAIM 4.  COMMODITY LADDER  grain > oil > wine~figs~olives > aromatics")
    w("          > livestock > textile   (R475 volume ladder / R482 profiles)")
    w("=" * 78)
    w("")
    w("  Population: ADMIN documents, gate B (established gate + corrected")
    w("  Zakros tablets; gate A figures only differ by the ZA contribution and")
    w("  are noted where material).  Three metrics per side (HT vs non-HT):")
    w("    qty  = summed INTEGER quantities, attributed to the FIRST commodity-")
    w("           group token on the same line (simplified vs R475: no header")
    w("           hoisting, no carry -- stated; R464 guard: ints = ASCII digits)")
    w("    tok  = commodity-token occurrences")
    w("    doc  = documents touching the group")
    w("  Inference: Spearman rho (average ranks) between the HT and non-HT")
    w("  rank vectors + EXACT one-sided permutation p over all 8! pairings.")
    w("")

    def tally(gate, ht_filter):
        qty = Counter()
        tok = Counter()
        doc = Counter()
        site_arom = Counter()
        for tid, rec in DATA.items():
            if not isinstance(rec, dict) or not gate(tid, rec):
                continue
            if ht_filter is True and not is_ht(rec):
                continue
            if ht_filter is False and is_ht(rec):
                continue
            tw = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
            seen = set()
            for ln in split_lines(tw):
                gfirst = None
                for t in ln:
                    g = group_of_tok(t)
                    if g:
                        tok[g] += 1
                        seen.add(g)
                        if gfirst is None:
                            gfirst = g
                        if g == "aromatics":
                            site_arom[site_of(rec)] += 1
                if gfirst:
                    q = sum(int(t) for t in ln
                            if isinstance(t, str) and t.isascii() and t.isdigit())
                    qty[gfirst] += q
            for g in seen:
                doc[g] += 1
        return qty, tok, doc, site_arom

    qty_f, tok_f, doc_f, _ = tally(is_admin_a, None)          # full corpus, gate A
    qty_h, tok_h, doc_h, _ = tally(is_admin_a_corr, True)     # HT
    qty_n, tok_n, doc_n, arom_n = tally(is_admin_a_corr, False)  # non-HT
    qty_nA, tok_nA, doc_nA, _ = tally(is_admin_a, False)      # non-HT, gate A

    # instrument check vs R475 published sums (gate-A full corpus)
    w("  INSTRUMENT CHECK (gate-A full corpus, simplified qty attribution) vs")
    w("  R475 published entry-sums (GRA 5536 > OLE 1119 > FIG 876 > VIN 559 >")
    w("  CYP ~203 > OLIV 179):")
    order_simpl = sorted(GROUP_NAMES, key=lambda g: -qty_f[g])
    w("     simplified qty ladder : " + " > ".join(f"{g}({qty_f[g]})" for g in order_simpl))
    six = ["grain", "oil", "figs", "wine", "aromatics", "olives"]
    r475_rank = {"grain": 1, "oil": 2, "figs": 3, "wine": 4, "aromatics": 5, "olives": 6}
    rho6 = pearson(avg_ranks([r475_rank[g] for g in six]),
                   avg_ranks([-qty_f[g] for g in six]))
    w(f"     rank agreement with R475 on the six shared rungs: Spearman rho = {rho6:+.3f}")
    w("     CAVEAT: with no header hoisting/carry the simplified read UNDER-")
    w("     attributes commodities written once as column headers (HT's layout),")
    w("     e.g. oil; it reproduces the R475 ladder only approximately.  The")
    w("     HT-vs-non-HT comparison therefore leans on ALL THREE metrics, with")
    w("     tokens/docs free of the attribution issue.")
    w("")

    def table(title, q, t, d):
        w(f"  {title}")
        w("     group       qty-sum  rank |  tokens rank |  docs rank")
        rq = avg_ranks([-q[g] for g in GROUP_NAMES])
        rt = avg_ranks([-t[g] for g in GROUP_NAMES])
        rd = avg_ranks([-d[g] for g in GROUP_NAMES])
        for i, g in enumerate(GROUP_NAMES):
            w(f"     {g:<10} {q[g]:8d} {rq[i]:5.1f} | {t[g]:7d} {rt[i]:4.1f} |"
              f" {d[g]:5d} {rd[i]:4.1f}")
        return rq, rt, rd

    rq_h, rt_h, rd_h = table("HT (admin docs):", qty_h, tok_h, doc_h)
    w("")
    rq_n, rt_n, rd_n = table("non-HT (admin docs, gate B):", qty_n, tok_n, doc_n)
    w("")

    w("  RANK CORRELATIONS (HT vs non-HT; exact permutation p over 8!):")
    for label, a, b in (("qty-sum", [-qty_h[g] for g in GROUP_NAMES], [-qty_n[g] for g in GROUP_NAMES]),
                        ("tokens ", [-tok_h[g] for g in GROUP_NAMES], [-tok_n[g] for g in GROUP_NAMES]),
                        ("docs   ", [-doc_h[g] for g in GROUP_NAMES], [-doc_n[g] for g in GROUP_NAMES])):
        rho, p = spearman_exact_perm(a, b)
        w(f"     {label}: Spearman rho = {rho:+.3f}   exact perm p (one-sided) = {p:.4f}")
    w("")
    w("  vs the CLAIMED ladder (ties averaged: wine=figs=olives at 4):")
    claim_vec = [CLAIM_RANK[g] for g in GROUP_NAMES]
    for label, b in (("HT    ", [-qty_h[g] for g in GROUP_NAMES]),
                     ("non-HT", [-qty_n[g] for g in GROUP_NAMES])):
        rho, p = spearman_exact_perm(claim_vec, b)
        w(f"     claim vs {label} qty ranks: rho = {rho:+.3f}  exact perm p = {p:.4f}")
    w("")
    ladder_n = sorted(GROUP_NAMES, key=lambda g: -qty_n[g])
    w("     non-HT qty ladder (B): " + " > ".join(f"{g}({qty_n[g]})" for g in ladder_n))
    ladder_nA = sorted(GROUP_NAMES, key=lambda g: -qty_nA[g])
    w("     non-HT qty ladder (A): " + " > ".join(f"{g}({qty_nA[g]})" for g in ladder_nA))
    ladder_h = sorted(GROUP_NAMES, key=lambda g: -qty_h[g])
    w("     HT     qty ladder    : " + " > ".join(f"{g}({qty_h[g]})" for g in ladder_h))
    ladder_nt = sorted(GROUP_NAMES, key=lambda g: -tok_n[g])
    w("     non-HT token ladder  : " + " > ".join(f"{g}({tok_n[g]})" for g in ladder_nt))
    w("")
    tot_ar = sum(arom_n.values())
    w(f"  non-HT AROMATIC tokens by site (the rung that moves most): "
      + ", ".join(f"{s}={c}" for s, c in arom_n.most_common())
      + (f"  -> Khania carries {100.0*arom_n.get('Khania',0)/tot_ar:.0f}%" if tot_ar else ""))
    w("")
    w("  VERDICT (claim 4): PARTIAL.  The ladder's ENDS generalise -- grain is")
    w("  rank 1 by quantity on BOTH sides and livestock/textile are ~absent on")
    w("  BOTH sides (a corpus-wide NULL).  The MIDDLE does not: outside HT,")
    w("  aromatics climb from rank 5-6 to rank 1 by tokens/docs (98% of that is")
    w("  Khania's CYP economy), figs drop from rank 2 to rank 6 by quantity (the")
    w("  fig coda is an HT habit), and wine rises to rank 2 by quantity (the")
    w("  Zakros VIN ledgers).  HT-vs-non-HT rank correlation is positive but")
    w("  only marginal (qty rho=+0.64 p=0.048; tokens rho=+0.73 p=0.024; docs")
    w("  rho=+0.64 p=0.048; exact 8! permutation).  The claimed full ordering is")
    w("  an HT-weighted description, not a pan-Cretan constant.")
    w("")
    return dict(qty_h=qty_h, qty_n=qty_n)


# =====================================================================
# CLAIM 5 -- LIBATION PERICOPE (the natural non-HT contrast)
# =====================================================================
SEP_LIB = {WORDDIV, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?", WORDDIV2}


def is_num_lib(s):
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


FOLD_RULES = [
    (("JA-SA-SA-RA", "ME"), "JA-SA-SA-RA-ME"),
    (("A", "SA-SA-RA-ME"), "A-SA-SA-RA-ME"),
    (("SI", "RA-ME"), "SA-SA-RA-ME"),
    (("NA-SI",), "U-NA-KA-NA-SI"),
    (("JA-SA", "SA-RA-ME"), "JA-SA-SA-RA-ME"),
]


def apply_folds(seq):
    out, i, n = [], 0, len(seq)
    while i < n:
        matched = False
        for frags, repl in FOLD_RULES:
            L = len(frags)
            if tuple(seq[i:i + L]) == frags:
                out.append(repl)
                i += L
                matched = True
                break
        if not matched:
            out.append(seq[i])
            i += 1
    return out


def clean_seq_lib(tw):
    out = []
    for t in (tw or []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if not s or s == "\n" or s in SEP_LIB or is_num_lib(s):
            continue
        out.append(s)
    return out


def normsub(s):
    return s.replace("₂", "2").replace("₃", "3").replace("₄", "4").replace("₅", "5")


SLOTS_LIB = [
    ("S1_INVOCATION", True, [
        "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-NA-TI-*301-WA-JA",
        "JA-TA-I-*301-U-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI", "*301-WA"]),
    ("S2_TOPONYM", False, [
        "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "A-DI-KI-TE-TE",
        "JA-DI-KI-TE-TE-*307-PU2-RE", "JA-DI-KI-TE-TE-DU-PU2-RE", "I-DA-A", "I-DA-MI"]),
    ("S3_DEITY", True, [
        "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "JA-SA-SA-RA", "A-SA-SA-RA"]),
    ("S4_UNAKANASI", True, [
        "U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-KA", "U-NA-RU-KA-NA-SI",
        "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI", "U-NA-KA-NA-SI-OLE",
        "JA-SA-U-NA-KA-NA-SI", "SE-KA-NA-SI"]),
    ("S5_IPINAMA", True, ["I-PI-NA-MA", "I-PI-NA-MI-NA", "I-PI"]),
    ("S6_SIRUTE", True, ["SI-RU-TE", "SI-RU"]),
    ("S7_TANARATE", True, ["TA-NA-RA-TE-U-TI-NU"]),
]
SLOT_IDS = [s[0] for s in SLOTS_LIB]
CANON_IDX_LIB = {sid: i for i, sid in enumerate(SLOT_IDS)}
TOKEN_SLOT = {}
for sid, core, fillers in SLOTS_LIB:
    for tokf in fillers:
        TOKEN_SLOT[normsub(tokf)] = sid
CORE_SLOTS = {s[0] for s in SLOTS_LIB if s[1]}
Z_RE = re.compile(r"Z[a-g]")


def libation_realised_orders():
    recs = []
    for k, e in DATA.items():
        if not isinstance(e, dict):
            continue
        raw = clean_seq_lib(e.get("transliteratedWords"))
        seq = apply_folds(raw)
        seqn = [normsub(t) for t in seq]
        if not any(t in TOKEN_SLOT for t in seqn):
            continue
        if not Z_RE.search(k):
            continue
        ordered = []
        core_present = set()
        for tokn in seqn:
            if tokn in TOKEN_SLOT:
                sid = TOKEN_SLOT[tokn]
                if not ordered or ordered[-1] != sid:
                    ordered.append(sid)
                if sid in CORE_SLOTS:
                    core_present.add(sid)
        if len(core_present) >= 2:
            recs.append((k, site_of(e), ordered))
    return recs


def C_from_orders(order_lists):
    conc = disc = 0
    for order in order_lists:
        idxs = [CANON_IDX_LIB[s] for s in order]
        for a, b in combinations(range(len(idxs)), 2):
            if idxs[a] < idxs[b]:
                conc += 1
            elif idxs[a] > idxs[b]:
                disc += 1
    return conc, disc


def claim5():
    w("=" * 78)
    w("CLAIM 5.  LIBATION PERICOPE SLOT ORDER  (R462 C=1.0) -- the CONTRAST case")
    w("=" * 78)
    w("")
    recs = libation_realised_orders()
    n_ht = sum(1 for _, s, _ in recs if s == SITE_HT)
    conc, disc = C_from_orders([o for _, _, o in recs])
    tot = conc + disc
    w(f"  multi-slot (>=2 core) Z-series formula inscriptions: {len(recs)}")
    w(f"  reproduction: C = {conc}/{tot} = {conc/tot:.4f}"
      + ("   [AGREES with R462/R489: C=1.0, 77 pairs, 16 inscriptions]"
         if (tot, len(recs)) == (77, 16) and disc == 0 else "   [check]"))
    site_cnt = Counter(s for _, s, _ in recs)
    w("  site spread: " + ", ".join(f"{s}({c})" for s, c in site_cnt.most_common()))
    w(f"  HT inscriptions in this set: {n_ht}  -> the pericope corpus is "
      f"{100.0*(len(recs)-n_ht)/len(recs):.0f}% non-HT")
    non = [o for _, s, o in recs if s != SITE_HT]
    c2, d2 = C_from_orders(non)
    t2 = c2 + d2
    w(f"  non-HT-only C = {c2}/{t2} = {c2/t2:.4f}  ({len(non)} inscriptions)")
    # permutation null on the non-HT set
    rng = random.Random(SEED + 3)
    ge = 0
    obs = c2 / t2
    for _ in range(B_PERM):
        sh = []
        for o in non:
            oo = o[:]
            rng.shuffle(oo)
            sh.append(oo)
        cc, dd = C_from_orders(sh)
        tt = cc + dd
        if tt and cc / tt >= obs - 1e-12:
            ge += 1
    w(f"  permutation null ({B_PERM}x within-inscription slot shuffles): "
      f"one-sided p = {(1+ge)/(1+B_PERM):.5f}")
    w("")
    w("  VERDICT (claim 5): GENERALIZES BY CONSTRUCTION -- the libation formula")
    w("  is the program's one headline that never depended on HT (peak-sanctuary")
    w(f"  and vessel sites; {n_ht} HT records in the multi-slot set).  It is the")
    w("  pan-Cretan layer; the small-N caveat from R489 (77 pairs) still applies.")
    w("")
    return dict(n=len(recs), n_ht=n_ht, C_non=c2 / t2 if t2 else float("nan"), pairs_non=t2)


# =====================================================================
# CLAIM 6 (optional) -- WORD-DIVIDER DENSITY HT vs non-HT (R495)
# =====================================================================
def claim6():
    w("=" * 78)
    w("CLAIM 6 (optional).  WORD-DIVIDER DENSITY  (R495)  HT vs non-HT admin")
    w("=" * 78)
    w("")
    w("  Cheap reproduction: density = WD/(WD+content) per pooled side, WD =")
    w("  U+10101 dots; content = non-punct, non-linebreak, non-rule tokens.")
    w("  R495 already showed within-LATE HT-vs-KH KS D=0.310 p=2.3e-05 (cited),")
    w("  i.e. divider habits are partly SITE/scribal -- expectation: DIFFERS.")
    w("  R525's entry-ordering tests are NOT redone here (cited as-is).")
    w("")
    units = []   # (is_ht, wd, content)
    for tid, rec in DATA.items():
        if not isinstance(rec, dict) or not is_admin_a_corr(tid, rec):
            continue
        tw = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
        wd = sum(1 for t in tw if t == WORDDIV)
        content = sum(1 for t in tw if t != "\n" and t != WORDDIV and t != RULE
                      and not (t and all(c == DAMAGE for c in t)) and t.strip())
        if wd + content:
            units.append((is_ht(rec), wd, content))
    def dens(us):
        wd = sum(u[1] for u in us)
        ct = sum(u[2] for u in us)
        return wd / (wd + ct) if (wd + ct) else float("nan"), wd, ct
    d_ht, wd_h, ct_h = dens([u for u in units if u[0]])
    d_non, wd_n, ct_n = dens([u for u in units if not u[0]])
    w(f"  HT admin    : WD={wd_h:4d} content={ct_h:6d} density={d_ht:.4f}")
    w(f"  non-HT admin: WD={wd_n:4d} content={ct_n:6d} density={d_non:.4f}")
    obs = abs(d_ht - d_non)
    rng = random.Random(SEED + 4)
    n_ht_docs = sum(1 for u in units if u[0])
    ge = 0
    for _ in range(B_BOOT):
        rng.shuffle(units)
        a = units[:n_ht_docs]
        b = units[n_ht_docs:]
        da, _, _ = dens(a)
        db, _, _ = dens(b)
        if abs(da - db) >= obs - 1e-12:
            ge += 1
    p6 = (1 + ge) / (1 + B_BOOT)
    w(f"  |density diff| = {obs:.4f}; site-label permutation ({B_BOOT}x, doc-level):"
      f" two-sided p = {p6:.5f}")
    w("")
    w("  VERDICT (claim 6): the word-divider INSTITUTION generalises (dots are")
    w("  used on both sides of the split).  The pooled DENSITY difference here")
    w(f"  is only marginal (p={p6:.3f}); the sharper, established site effect is")
    w("  R495's within-LATE HT-vs-KH distributional split (KS D=0.310,")
    w("  p=2.3e-05, cited) -- dotting RATE is house style, the dot itself is not.")
    w("")
    return dict(d_ht=d_ht, d_non=d_non)


# =====================================================================
# INVERSE -- WHAT THE NON-HT CORPUS HAS THAT HT LACKS
# =====================================================================
def inverse():
    w("=" * 78)
    w("INVERSE.  WHAT THE NON-HT ADMIN CORPUS CONTAINS THAT HT LACKS")
    w("=" * 78)
    w("")
    sup_site = defaultdict(Counter)
    for tid, rec in DATA.items():
        if not isinstance(rec, dict):
            continue
        sup_site[site_of(rec)][rec.get("support") or "(none)"] += 1
    kh = sup_site["Khania"]
    ht = sup_site[SITE_HT]
    w(f"  1. The ROUNDEL (Wc) commodity-receipt system (R450/R467, cited not")
    w(f"     redone): Khania roundels={kh.get('Roundel',0)} vs HT roundels="
      f"{ht.get('Roundel',0)}; HT nodules={ht.get('Nodule',0)} vs KH nodules="
      f"{kh.get('Nodule',0)}.  Quantity-by-seal-impression bookkeeping is a")
    w("     non-HT (Khania) instrument; HT runs the WHO/nodule (Wa) system.")
    arom_docs = Counter()
    hide_docs = Counter()
    for tid, rec in DATA.items():
        if not isinstance(rec, dict):
            continue
        tw = [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]
        gs = {group_of_tok(t) for t in tw}
        if "aromatics" in gs:
            arom_docs[site_of(rec)] += 1
        if any(isinstance(t, str) and norm_a(t).split("+")[0] == "HIDE" for t in tw):
            hide_docs[site_of(rec)] += 1
    w(f"  2. The AROMATIC (CYP) economy: docs touching aromatics by site: "
      + ", ".join(f"{s}={c}" for s, c in arom_docs.most_common(6)))
    w("     (R482: Khania aromatic enrichment 11.2x, p<1e-12 -- cited.)")
    w(f"  3. HIDE/leather ledgers: docs by site: "
      + ", ".join(f"{s}={c}" for s, c in hide_docs.most_common(6))
      + "  (Malia's MA4/MA6 niche, R482).")
    w("  4. The LIBATION-FORMULA network (claim 5): peak-sanctuary/vessel")
    w("     inscriptions are ~100% non-HT -- the cult register exists almost")
    w("     entirely outside HT.")
    w("  5. NEW (this round): the ZAKROS ACCOUNT ARCHIVE.  44 Zakros tablet-")
    w("     series records (ZA1..ZA33 a/b) are support-tagged 'Stone vessel' in")
    w("     lineara.xyz, so every support-gated admin population (R478/R482/")
    w("     R489 and the non-HT side of this round under gate A) silently")
    w("     EXCLUDED them.  Their content is ledger lines (PN+NUM, GRA+PA/VIN/")
    w("     OLIV with quantities, 'double mina' weights, the KU-RO VIN 78 total")
    w("     on ZA15b).  R482's reading of Zakros as a pure cult/vessel site is")
    w("     therefore partly a SUPPORT-TAG artifact, not only survival bias --")
    w("     a correction to the record.  (Phaistos PH10/PH25 'Label' tags are")
    w("     the only other plain-number anomaly; they already pass the gate.)")
    w("")


# =====================================================================
# MAIN
# =====================================================================
def main():
    w("=" * 78)
    w("R529 -- LEAVE-HAGIA-TRIADA-OUT STRESS TEST OF THE HEADLINE CLAIMS")
    w("=" * 78)
    w("")
    w(f"Corpus : {CORPUS}  ({N_TOTAL} records)")
    w(f"Site split: rec['site'] == {SITE_HT!r} (exact; the only HT-form in the")
    w(f"data; all HT*-prefixed ids carry it).  HT={N_HT}  non-HT={N_NON}.")
    w(f"Seed={SEED}; permutation B={B_PERM}; bootstrap B={B_BOOT}.")
    w("R464 NUMERAL GUARD active in every numeral parse (letters/'*' tokens and")
    w("subscript digits are sign-names, never numerals).")
    w("")
    w("NEW vs prior rounds: R485 split TRAIN/TEST at RANDOM by tablet (not by")
    w("site); R489 resampled within the full corpus (unit=tablet, never site);")
    w("R482 profiled sites but did not recompute the headline statistics on the")
    w("non-HT stratum.  This round is the first systematic corpus-minus-HT")
    w("re-derivation.  R462/R450/R467 are cited, not redone.")
    w("")
    w("DATA GUARD found this round: all 44 Zakros tablet-series records carry")
    w("support='Stone vessel' (bulk tag) although they are the GORILA Kato")
    w("Zakros page tablets; gate A (established) vs gate B (corrected) is")
    w("reported for every non-HT statistic.")
    w("")

    r1 = claim1()
    r2 = claim2()
    r3 = claim3()
    r4 = claim4()
    r5 = claim5()
    r6 = claim6()
    inverse()

    w("=" * 78)
    w("SUMMARY -- PER-CLAIM VERDICTS  (GENERALIZES / HT-ONLY / UNDERPOWERED)")
    w("=" * 78)
    w("")
    w(f"  1. Entry template PN<CLF<COM<NUM : GENERALIZES.")
    w(f"     full C={r1['full']['C']:.4f} ({r1['full']['pairs']} pairs) | "
      f"HT C={r1['ht']['C']:.4f} ({r1['ht']['pairs']}) | "
      f"non-HT C={r1['nonA']['C']:.4f} ({r1['nonA']['pairs']} pairs, gate A) / "
      f"{r1['nonB']['C']:.4f} ({r1['nonB']['pairs']} pairs, gate B)")
    w(f"  2. KU-RO closure 61.5%           : UNDERPOWERED outside HT.")
    w(f"     HT {r2['ht'][0]}/{r2['ht'][1]} closed; non-HT testable sections: "
      f"{r2['nonA'][1]} (gate A; it closes EXACT) / {r2['nonB'][1]} (gate B: 1/2); only "
      f"{r2['nonht_docs']} non-HT KU-RO docs exist at all.")
    w(f"  3. Operator inventory            : HT-ONLY as a SYSTEM; the slot transfers.")
    w("     KI-RO 0, PO-TO-KU-RO 0, SA-RA2 0 non-HT docs; KU-RO 2; A-DU 3 --")
    w("     all non-HT occurrences sit in the HT structural slot (line-initial).")
    w(f"  4. Commodity ladder              : PARTIAL -- ends generalise, middle is HT-shaped.")
    w("     non-HT: aromatics rank 1 by tokens/docs (Khania CYP, 98%), figs sink")
    w("     2->6 by qty, wine rises to 2 (Zakros); HT-vs-non-HT rho=+0.64..0.73,")
    w("     exact perm p=0.024..0.048.")
    w(f"  5. Libation pericope C=1.0       : GENERALIZES (naturally non-HT; "
      f"{r5['n_ht']}/{r5['n']} HT; non-HT C={r5['C_non']:.3f} on {r5['pairs_non']} pairs).")
    w(f"  6. Divider density               : instrument generalises; RATE difference marginal "
      f"(HT {r6['d_ht']:.3f} vs non-HT {r6['d_non']:.3f}, p~0.05).")
    w("")
    w("BOTTOM LINE")
    w("-----------")
    w("The program's micro-syntax survives the loss of Hagia Triada: the entry")
    w("template PN<CLF<COM<NUM re-derives from non-HT data alone (C=0.98-0.99,")
    w("perm p=0.0002), an HT-trained order predicts non-HT entries at 99.2% vs")
    w("a 46% random baseline, and the libation formula never needed HT.  What")
    w("does NOT survive the cut is the CHANCERY LAYER: KU-RO closure is")
    w("arithmetically untestable outside HT (1-2 sections; the one clean one,")
    w("PH(?)31a, closes), and KI-RO arrears, PO-TO-KU-RO grand totals and")
    w("SA-RA2 allocations are 0-attested outside HT -- on present evidence a")
    w("Hagia Triada house system.  The commodity ladder's staple top and empty")
    w("bottom generalise; its middle is HT-weighted (Khania's aromatics and")
    w("Zakros's wine break it; figs are an HT habit).  Plus one data")
    w("correction: the 44 Zakros tablet-series records are support-mistagged")
    w("'Stone vessel' in this dataset and have been silently missing from")
    w("every support-gated admin population (R478/R482/R489); with them")
    w("restored, the non-HT corpus contains a real second ledger archive --")
    w("which FOLLOWS the entry template (ZA C=0.947) but still shows no")
    w("KI-RO/SA-RA2 chancery.  Descriptive throughout; no phonetic claim.")
    w("")
    w("=" * 78)
    w("END OF R529")
    w("=" * 78)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(_L) + "\n")
    print(f"\n[WROTE] {OUT}")


if __name__ == "__main__":
    main()
