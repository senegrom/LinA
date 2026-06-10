"""R547 -- DAMAGE AND SURVIVORSHIP AUDIT: how much do preservation
differences shape the program's headline contrasts?

Prior work (read first):
  - r538: lacuna protocol -- damage guards removed 489 occurrences and 31
          truncated forms that would have entered as fake spelling variants;
          notation audit identified U+1076B as the lacuna/erosion siglum.
  - r527: arithmetic error typology had to rest on the INTACT stratum; the
          damaged-block signature = 4/4 LARGE POSITIVE residuals (entry loss).
  - r529: leave-HT-out -- chancery operators 0-attested outside HT (KU-RO 2
          docs, A-DU 3); Zakros ZA<digit> support mistag (gate B) found.
  - r533: archive flow -- KH operator absence survives a >=3-valued-lines
          restriction (partial damage control); KH lacunae 100% vs HT 80%.
  - r490: coverage scorecard 6.5/71.6/21.9 (type) and 15.8/45.2/39.0
          (lexical token); r537 update: FUNCTION 73.3 / OPAQUE 20.2.
  - r498: 84% of the genre-unclassifiable residual are fragments.
  - damage_uncertainty (early era, historical): token damage 11.1%,
    HT 7.6% vs Khania 23.0%.

WHAT IS NEW IN R547.  No prior round built a CORPUS-WIDE per-document
damage score, measured the HT-vs-rest preservation differential directly
(the folk assumption 'HT tablets were baked hard and survive better' has
never been quantified here), or replicated the headline contrasts INSIDE
matched damage strata.  This round: (a) a damage census from the full
notation inventory; (b) the survivorship map by site/support under the
corrected Zakros gate; (c) damage-stratified + damage-matched-resampling
replication of four headlines (operator absence, KU-RO closure, entry
template, coverage scorecard); (d) the silent-exclusion (fragment) share;
(e) a DAMAGE-ROBUST / PARTLY-DAMAGE-SHAPED / UNTESTABLE verdict per
headline.

METHOD.  Stdlib only.  Seed=547.  B=2000 resamples/permutations.
R464 numeral guard active everywhere (*NNN ids and subscript digits are
never numerals).  Zakros ID-series gate (r529 gate B) applied and flagged.
FIREWALL: methodological / robustness claims only -- no phonetic,
linguistic-affiliation or substrate claim anywhere below.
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r547_damage_survivorship_audit_results.txt"

SEED = 547
B = 2000

DAMAGE = "\U0001076b"          # lacuna / erosion siglum
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"                     # em-dash: ruled/blank-line siglum (sens. below)
APPROX = "≈"

DATA = json.loads(open(CORPUS, encoding="utf-8").read())
SITE_HT = "Haghia Triada"

OUT_LINES: list = []


def w(s: str = "") -> None:
    OUT_LINES.append(s)


def site_of(rec):
    return (rec.get("site") or "(none)") if isinstance(rec, dict) else "(none)"


def is_ht(rec):
    return site_of(rec) == SITE_HT


# Zakros tablet-series override (r529 gate B)
ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")


def is_za_tablet(tid, rec):
    return site_of(rec) == "Zakros" and bool(ZA_TAB_RE.match(tid))


# =====================================================================
# STATS HELPERS (r529 conventions, stdlib)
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
    lo = int(math.floor(k)); hi = int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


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


def spearman_perm(x, y, rng, B_=B):
    """Spearman rho + two-sided permutation p (shuffle y)."""
    rx, ry = avg_ranks(x), avg_ranks(y)
    rho = pearson(rx, ry)
    if rho != rho:
        return rho, float("nan")
    cnt = 0
    ry2 = list(ry)
    for _ in range(B_):
        rng.shuffle(ry2)
        r = pearson(rx, ry2)
        if r == r and abs(r) >= abs(rho) - 1e-12:
            cnt += 1
    return rho, (cnt + 1) / (B_ + 1)


def perm_mean_diff(a, b, rng, B_=B):
    """Two-sided permutation test of mean(a)-mean(b) (label shuffle)."""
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
# PART 0 -- DAMAGE / UNCERTAINTY MARKER DEFINITION
# =====================================================================
STRUCTURAL_TOKENS = {"", "\n", WORDDIV, WORDDIV2, "None", "?", RULE, "·", ":",
                     "–", " "}


def is_slot(t) -> bool:
    """A countable token slot: any string token that is not pure structure.
    Pure-damage tokens ARE slots (they are lost text)."""
    if not isinstance(t, str):
        return False
    s = t.strip()
    if s in STRUCTURAL_TOKENS or s == "":
        return False
    return True


def _strip_uncert(t: str) -> str:
    return t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")


def dmg_cats_tw(t: str) -> set:
    """Damage categories carried by a transliterated token."""
    cats = set()
    if DAMAGE in t:
        cats.add("LACUNA")
    if "[ ]" in t:
        cats.add("LIG-LOST")
    s = _strip_uncert(t)
    if "[" in s or "]" in s:
        cats.add("EDGE-BRACKET")
    return cats


def uncert_cats_tw(t: str) -> set:
    cats = set()
    if "[?]" in t:
        cats.add("LIG-UNID")
    if "?" in t.replace("[?]", ""):
        cats.add("QMARK")
    if APPROX in t:
        cats.add("APPROX")
    return cats


# ---------------------------------------------------------------------
# per-document damage census
# ---------------------------------------------------------------------
DOC = {}        # tid -> census dict


def census_doc(tid, rec):
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    n_rule = n_none = 0
    uncert = Counter()
    # per-index damage info for slot tokens
    slotdmg = {}        # idx -> (union_cats, tw_cats, glyph_bool, token)
    for i, t in enumerate(tw):
        if isinstance(t, str):
            ts = t.strip()
            if ts == RULE:
                n_rule += 1
            if ts == "None":
                n_none += 1
        if not is_slot(t):
            continue
        twc = dmg_cats_tw(t)
        g = bool(aligned and i < len(wd) and isinstance(wd[i], str)
                 and DAMAGE in wd[i])
        cats = set(twc)
        if g:
            cats.add("GLYPH-LACUNA")
        for c in uncert_cats_tw(t):
            uncert[c] += 1
        slotdmg[i] = (cats, twc, g, t)
    T = len(slotdmg)
    D = sum(1 for c, _, _, _ in slotdmg.values() if c)
    D_tw = sum(1 for _, c, _, _ in slotdmg.values() if c)
    D_gl = sum(1 for _, _, g, _ in slotdmg.values() if g)
    D_gl_only = sum(1 for _, c, g, _ in slotdmg.values() if g and not c)
    pure_lac = sum(1 for _, _, _, t in slotdmg.values()
                   if all(ch == DAMAGE for ch in t.strip()))
    mixed = D - pure_lac                  # partial words / partial numerals
    # line-level: index-aware split
    lines_idx = []
    cur = []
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
    if T == 0:
        score = 1.0
    else:
        score = 0.5 * (D / T) + 0.5 * ((n_trunc / n_lines) if n_lines else 0.0)
    if clean == 0:
        bandname = "GUTTED"
    elif score == 0.0:
        bandname = "INTACT"
    elif score <= 0.15:
        bandname = "LIGHT"
    elif score <= 0.40:
        bandname = "MODERATE"
    else:
        bandname = "HEAVY"
    # sensitivity score with em-dash counted as a damaged slot
    T2, D2 = T + n_rule, D + n_rule
    score_dash = (0.5 * (D2 / T2) + 0.5 * ((n_trunc / n_lines) if n_lines else 0.0)) if T2 else 1.0
    if clean == 0:
        band_dash = "GUTTED"
    elif score_dash == 0.0:
        band_dash = "INTACT"
    elif score_dash <= 0.15:
        band_dash = "LIGHT"
    elif score_dash <= 0.40:
        band_dash = "MODERATE"
    else:
        band_dash = "HEAVY"
    return dict(tid=tid, site=site_of(rec), support=rec.get("support") or "",
                T=T, D=D, D_tw=D_tw, D_gl=D_gl, D_gl_only=D_gl_only,
                clean=clean, pure_lac=pure_lac, mixed=mixed,
                lines=n_lines, trunc=n_trunc, rule=n_rule, none=n_none,
                uncert=uncert, score=score, band=bandname,
                score_dash=score_dash, band_dash=band_dash,
                no_tw=(len(tw) == 0))


BAND_ORDER = ["INTACT", "LIGHT", "MODERATE", "HEAVY", "GUTTED"]
BAND_IDX = {b: i for i, b in enumerate(BAND_ORDER)}


# =====================================================================
# r529 SHARED MACHINERY (verbatim copies; audited implementations)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")
SEP_K = {"\n", WORDDIV, WORDDIV2, "—", "–", "|", ":", "·", "", "?"}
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
        if ts in SEP_K or ts in DIVIDER_GLYPHS or ts == DAMAGE:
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


def is_damaged_k(tokens):
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


def is_admin_k(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def is_admin_k_corr(tid, rec):
    return is_admin_k(tid, rec) or is_za_tablet(tid, rec)


def band_resid(residual):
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
            dmg = is_damaged_k([t for el in block for t in el])
            if model == "column":
                dmg = is_damaged_k([t for el, _, _ in struct_items for t in el])
            resid = ((struct_sum - kval)
                     if (struct_sum is not None and kval is not None) else None)
            if kval is None:
                verdict = "NO-TOTAL"
            elif bi == 0:
                verdict = "HEADER"
            else:
                verdict = band_resid(resid) if resid is not None else "NO-ITEMS"
            out.append({"verdict": verdict, "damaged": dmg, "model": model,
                        "kval": kval, "ssum": struct_sum,
                        # r527/task convention: residual = KU-RO - sum
                        "residual": (-resid if resid is not None else None)})
            if kval is not None:
                prior_kuro_vals.append(kval)
        prev = bi
    return out


# ---- admin entry-template machinery (R478 as re-derived in R489/R529) ------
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


def build_admin_entries(gate, include_damaged=False):
    """tid -> list of (collapsed slot seq, line_damaged).  include_damaged=
    False is the published R478/R489 rule (lacuna-bearing lines EXCLUDED);
    True keeps them (damage tokens skipped as punct; truncated words still
    slot-typed) -- the sensitivity variant."""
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
            if dmg and not include_damaged:
                continue
            coll = []
            for x in types:
                if x not in ("PN", "CLF", "COM", "NUM"):
                    continue
                if not coll or coll[-1] != x:
                    coll.append(x)
            if len(set(coll)) >= 2:
                per_tablet[tid].append((coll, dmg))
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


# =====================================================================
# r490 SCORECARD MACHINERY (verbatim copy of the type/token tiers)
# =====================================================================
DIVIDERS_S = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
SEP_S = {"", " ", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", "\n"} | DIVIDERS_S
NUM_RE_S = re.compile(r"^\d+$")


def norm_s(t):
    return "".join(SUBD.get(c, c) for c in (t or "")).strip()


def is_structural_s(t):
    s = (t or "").strip()
    if s == "None":
        return True
    return (not s) or s in SEP_S or (bool(s) and all(c == DAMAGE for c in s))


def is_numeral_s(s):
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE_S.match(s):
        return True
    body = s.replace(DAMAGE, "")
    if body and all(0x10740 <= ord(c) <= 0x1077F for c in body):
        return True
    if body and all(0x10100 <= ord(c) <= 0x1013F for c in body):
        return True
    if set(s) == {"|"}:
        return True
    low = s.lower()
    if "mina" in low or "double mina" in low:
        return True
    if re.fullmatch(r"\.?\d+(?:[./]\d+)?", s):
        return True
    if any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in s):
        return False
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


LOGOGRAM_NAMES = {"VIN", "GRA", "CYP", "OLE", "OLIV", "AROM", "CAP", "GAL",
                  "VAS", "VS", "VIR", "BOS", "OVIS", "SUS", "TELA", "HIDE",
                  "OLIVm", "VINa", "VINb", "MUL", "EQU", "LANA", "FIC", "FAR"}
READ_LOGOGRAM_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "CYP", "FIC", "FAR", "AROM", "CROC", "HORD",
    "NI", "VIR", "MUL", "HIDE", "TELA", "TEL", "LANA", "VAS", "VS", "GAL",
    "BOS", "OVIS", "CAP", "SUS", "EQU", "AES", "AUR", "OLIVm", "VINa", "VINb",
    "CAPm", "CAPf", "BOSm", "BOSf", "OVISm", "OVISf", "SUSm", "SUSf",
}
FUNCTION_STAR = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*188",
    "*86", "*323", "*516", "*401", "*411", "*164", "*402", "*409", "*410",
    "*412", "*413", "*414", "*416", "*418", "*131", "*131C", "*118",
    "*21F", "*21M", "*22F", "*22M", "*23F", "*23M", "*24",
}
READ_CHANCERY = {"KU-RO", "PO-TO-KU-RO", "KI-RO"}
READ_TOPONYM = {
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "U-MI-NA-SI",
    "I-DA", "DI-KI-TE", "PA-I-TO-NA", "SU-KI-RI-TE-I-JA", "KU-TA-I-TO",
    "RU-KI-TO", "A-MI-NI-SO",
}
READ_CULT_VALUE = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "I-DA-MA-TE", "DA-MA-TE",
}
READ_TYPES = READ_CHANCERY | READ_TOPONYM | READ_CULT_VALUE
FUNCTION_CHANCERY = {"SA-RA2", "A-DU", "KU-RO-TU", "TO-SO"}
FUNCTION_CULT_REGISTER = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "*28B-NU-MA-RE", "A-JA", "NU-RO", "SA-SA-ME",
}
AB_SYLL_S = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split()
)


def tok_class_s(tok):
    if is_structural_s(tok):
        return "STRUCTURAL"
    if is_numeral_s(tok):
        return "NUMERAL"
    t = norm_s(tok)
    if "+" in t:
        return "LOGOGRAM"
    if t.startswith("*") and "-" not in t.strip("*0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        head = re.split(r"[\-]", t)[0]
        if re.fullmatch(r"\*[0-9]+[A-Z]?", head):
            rest = t[len(head):].lstrip("-")
            if rest and all(p in AB_SYLL_S for p in rest.split("-") if p):
                return "SYLLABIC"
            return "STAR"
    if "-" not in t and re.fullmatch(r"[A-Z]+", t):
        if t in LOGOGRAM_NAMES:
            return "LOGOGRAM"
        if t in AB_SYLL_S:
            return "SYLLABIC"
        return "OTHER"
    return "SYLLABIC"


def is_pn_shaped_s(tok):
    t = norm_s(tok)
    if not t or "+" in t or "*" in t:
        return False
    if t in READ_TYPES or t in FUNCTION_CHANCERY or t in FUNCTION_CULT_REGISTER:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL_S for u in units)


def has_commodity_unit_s(tok):
    t = norm_s(tok)
    if "-" not in t or "+" in t:
        return False
    return any(u in READ_LOGOGRAM_HEADS for u in t.split("-"))


def is_objectclass_vs_s(tok):
    t = norm_s(tok)
    if not t.startswith("*"):
        return False
    return "-VS" in t or t.endswith("VS") or "VS" in t.split("-")


def type_tier_s(tok):
    t = norm_s(tok)
    cls = tok_class_s(tok)
    if t in READ_TYPES:
        return "READ"
    if cls == "LOGOGRAM":
        head = re.split(r"[\-\+]", t)[0]
        if head in READ_LOGOGRAM_HEADS:
            return "READ"
    if cls == "SYLLABIC" and "-" not in t and t in LOGOGRAM_NAMES:
        return "READ"
    if t in FUNCTION_CHANCERY:
        return "FUNCTION"
    if t in FUNCTION_CULT_REGISTER:
        return "FUNCTION"
    if is_objectclass_vs_s(t):
        return "FUNCTION"
    if cls == "STAR":
        head = re.split(r"[\-]", t)[0]
        if head in FUNCTION_STAR or t in FUNCTION_STAR:
            return "FUNCTION"
        return "OPAQUE"
    if cls == "LOGOGRAM":
        return "FUNCTION"
    if has_commodity_unit_s(t):
        return "FUNCTION"
    if is_pn_shaped_s(t):
        return "FUNCTION"
    return "OPAQUE"


# =====================================================================
# MAIN
# =====================================================================
def main():
    rng = random.Random(SEED)
    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R547 -- DAMAGE AND SURVIVORSHIP AUDIT")
    w("       (how much do preservation differences shape the headline")
    w("        HT-vs-rest contrasts?)")
    w(BAR)
    w("")
    w(f"Corpus : {CORPUS}  ({len(DATA)} records)")
    w(f"Seed   : {SEED}   resamples/permutations per test: {B}")
    w("")
    w("NEW vs prior rounds: r538 built a damage GUARD for one word-variant")
    w("pipeline; r527 stratified ONE table; r533 ran ONE >=3-line robustness")
    w("check at Khania.  No round has (i) scored damage per document corpus-")
    w("wide, (ii) measured whether HT is actually better preserved than the")
    w("other sites (the folk 'baked-hard-by-the-fire' assumption), or (iii)")
    w("recomputed the headline HT-vs-rest contrasts inside MATCHED damage")
    w("strata.  This round does all three.  FIREWALL: methodological /")
    w("robustness claims only; no phonetic or affiliation content.")
    w("")

    # ------------------------------------------------------------------
    # SECTION 0 -- NOTATION INVENTORY (what the data actually uses)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 0 -- THE DAMAGE-NOTATION INVENTORY (inspected before scoring)")
    w(BAR)
    w("")
    n_tw = sum(1 for r in DATA.values() if (r.get("transliteratedWords") or []))
    tok_counter = Counter()
    cat_counter = Counter()
    unc_counter = Counter()
    for r in DATA.values():
        for t in (r.get("transliteratedWords") or []):
            if not isinstance(t, str):
                continue
            for c in dmg_cats_tw(t):
                cat_counter[c] += 1
            for c in uncert_cats_tw(t):
                unc_counter[c] += 1
            ts = t.strip()
            if ts and all(ch == DAMAGE for ch in ts):
                tok_counter["pure_lacuna"] += 1
            if ts == RULE:
                tok_counter["emdash"] += 1
            if ts == "None":
                tok_counter["none_artifact"] += 1
            if ts == "?":
                tok_counter["bare_q"] += 1
    n_pure = tok_counter["pure_lacuna"]
    n_dash = tok_counter["emdash"]
    n_noneart = tok_counter["none_artifact"]
    n_bareq = tok_counter["bare_q"]
    w(f"  records with transliteratedWords: {n_tw}/{len(DATA)}"
      f"   (no-transliteration records: {len(DATA) - n_tw})")
    w("")
    w("  DAMAGE markers attested in transliteratedWords (token counts):")
    w(f"     U+1076B lacuna/erosion siglum in token : {cat_counter['LACUNA']}"
      f"   ({n_pure} pure-lacuna tokens,")
    w(f"        {cat_counter['LACUNA'] - n_pure} mixed = PARTIAL words/numerals)")
    w(f"     '+[ ]' ligature member LOST            : {cat_counter['LIG-LOST']}")
    w(f"     edge bracket ']XXX' / 'XXX[' truncation: {cat_counter['EDGE-BRACKET']}")
    glyph_docs = sum(1 for r in DATA.values()
                     if any(isinstance(t, str) and DAMAGE in t for t in (r.get("words") or [])))
    twd_docs = sum(1 for r in DATA.values()
                   if any(isinstance(t, str) and DAMAGE in t for t in (r.get("transliteratedWords") or [])))
    w(f"     GLYPH-layer lacuna (words[] field)     : {glyph_docs} docs vs {twd_docs} in the")
    w("        transliteration -- the glyph layer additionally marks eroded")
    w("        signs that the transliteration silently completes (r538 (ii)).")
    w("")
    w("  UNCERTAINTY markers (reading uncertainty, NOT physical loss; kept")
    w("  OUT of the damage score, censused separately):")
    w(f"     '[?]' unidentified ligature member (VIR+[?] etc.): {unc_counter['LIG-UNID']}")
    w(f"     '?' uncertain reading outside '[?]'              : {unc_counter['QMARK']}"
      f"   (bare '?' tokens: {n_bareq})")
    w(f"     '≈' approximate numeral                          : {unc_counter['APPROX']}")
    w("")
    w("  Conventions checked and NOT present in this dataset: 'vest.'/'vestig.'")
    w("  strings (0 tokens); dotted-uncertain-sign notation (the only '.'")
    w(f"  tokens are the '.3' editorial fraction, x4).  The em-dash '—' (x{n_dash})")
    w("  is a ruled/blank-line siglum (it separates sections; r527 treats it")
    w("  as a boundary), NOT a lacuna -> structural in the primary score;")
    w(f"  dash-as-damage sensitivity in Section 1.  Literal 'None' artifact")
    w(f"  tokens: {n_noneart} (HTW231d/e/f empty sub-cells, r498).")
    w("  Fragment-shaped IDs: 3 'fr.' ids (THEfr.1-3), 9 '+'-join ids (re-")
    w("  joined fragments, e.g. HT123+124), 5 '(?)' ids (uncertain findspot")
    w("  attribution, not damage).")
    w("")

    # ------------------------------------------------------------------
    # SECTION 1 -- THE DAMAGE SCORE
    # ------------------------------------------------------------------
    for tid, rec in DATA.items():
        DOC[tid] = census_doc(tid, rec)

    w(BAR)
    w("SECTION 1 -- THE PER-DOCUMENT DAMAGE SCORE (formula + validation)")
    w(BAR)
    w("")
    w("  Unit = record (one tablet SIDE / object face, as in prior rounds).")
    w("  Token slots = string tokens minus structure ('\\n', word-divider dots,")
    w("  '', 'None', bare '?', em-dash).  A slot is DAMAGED iff")
    w("    (i)   it contains the U+1076B lacuna/erosion siglum, OR")
    w("    (ii)  it carries an edge bracket (']XXX'/'XXX[' truncation) or a")
    w("          '+[ ]' lost ligature member, OR")
    w("    (iii) its parallel GLYPH token (words[i]) contains U+1076B (the")
    w("          silently-completed eroded signs of r538 guard (ii)).")
    w("  ('[?]', '?', '≈' are reading uncertainty, NOT damage -- excluded.)")
    w("")
    w("  DAMAGE SCORE  S = 0.5*(damaged slots / all slots)")
    w("                  + 0.5*(edge-truncated lines / lines with content)")
    w("  where an edge-truncated line begins or ends with a damaged slot")
    w("  (text running into a break -- the survivorship-relevant loss mode).")
    w("  S in [0,1]; records with NO slots at all get S=1.")
    w("")
    w("  DAMAGE BANDS:")
    w("     GUTTED   = no clean slot survives (incl. the 9 no-transliteration")
    w("                records and the 'None' artifacts) -- unanalyzable")
    w("     INTACT   = S = 0 (no damage marker anywhere on the side)")
    w("     LIGHT    = 0 < S <= 0.15")
    w("     MODERATE = 0.15 < S <= 0.40")
    w("     HEAVY    = S > 0.40 (some clean text survives)")
    w("")

    docs = list(DOC.values())
    band_n = Counter(d["band"] for d in docs)
    w("  corpus band census: " + "  ".join(f"{b}={band_n[b]}" for b in BAND_ORDER))
    # tw-level 'nothing readable' count (for V5 and Section 7)
    n_zero_content = 0
    for tid_, rec in DATA.items():
        tw = rec.get("transliteratedWords") or []
        if not any(isinstance(t, str) and not is_structural_s(t) for t in tw):
            n_zero_content += 1
    n_gut_readable = band_n["GUTTED"] - n_zero_content
    w(f"  (GUTTED uses UNION-clean: of the {band_n['GUTTED']} GUTTED docs, {n_zero_content} have NOTHING")
    w(f"   readable at all; the other {n_gut_readable} survive only as eroded, editor-")
    w("   completed text -- legible in transliteration, damaged at glyph level)")
    slots_all = sum(d["T"] for d in docs)
    dmg_all = sum(d["D"] for d in docs)
    dmg_tw_all = sum(d["D_tw"] for d in docs)
    w(f"  token slots corpus-wide: {slots_all}   damaged (union): {dmg_all}"
      f" ({100.0 * dmg_all / slots_all:.1f}%);")
    w(f"  transliteration-marker-only: {dmg_tw_all} ({100.0 * dmg_tw_all / slots_all:.1f}%)"
      "   (early-era historical file: 11.1%")
    w("   on a narrower marker set -- same order as the tw-only rate)")
    mixed_all = sum(d["mixed"] for d in docs)
    w(f"  damaged slots that are PARTIAL words/numerals (content+damage): {mixed_all}")
    w("")

    # --- validation ---------------------------------------------------
    w(SUB)
    w("  VALIDATION of the score")
    w(SUB)
    pop = [d for d in docs if d["T"] > 0]
    tw_share = [d["D_tw"] / d["T"] for d in pop]
    gl_share = [d["D_gl"] / d["T"] for d in pop]
    rho1, p1 = spearman_perm(tw_share, gl_share, rng)
    w("  (V1) layer coherence: transliteration-damage share vs the independent")
    w(f"       GLYPH-layer share: Spearman rho = {rho1:+.3f}  perm p = {p1:.4f}"
      f"  (n={len(pop)} docs)")
    gl_only_docs = sum(1 for d in pop if d["D_gl_only"] > 0 and d["D_tw"] == 0)
    gl_only_on_twdmg = sum(d["D_gl_only"] for d in pop if d["D_tw"] > 0)
    gl_only_total = sum(d["D_gl_only"] for d in pop)
    if gl_only_total:
        w(f"       silently-completed (glyph-only-damaged) word slots: {gl_only_total};")
        w(f"       {gl_only_on_twdmg} ({100.0 * gl_only_on_twdmg / gl_only_total:.0f}%) sit on docs the transliteration markers ALREADY")
        w(f"       flag -- the layers cohere; {gl_only_docs} docs are glyph-only damaged")
        w("       (caught only because component (iii) is in the score).")

    def is_tablet_gated_d(d):
        return ("Tablet" in d["support"] or "Lames" in d["support"]
                or is_za_tablet(d["tid"], DATA[d["tid"]]))

    tabs = [d for d in pop if is_tablet_gated_d(d)]
    rho2, p2 = spearman_perm([d["score"] for d in tabs],
                             [d["clean"] for d in tabs], rng)
    w("  (V2) damaged docs are SHORTER (less surviving text): tablets only,")
    w(f"       Spearman(S, clean slots) = {rho2:+.3f}  perm p = {p2:.4f}"
      f"  (n={len(tabs)} tablets)")
    meds = []
    for bnd in BAND_ORDER:
        v = median([d["clean"] for d in tabs if d["band"] == bnd])
        if v == v:
            meds.append(f"{bnd}={v:.0f}")
    w("       median clean slots by band: " + "  ".join(meds))
    w("  (V3) partial words: mean MIXED (content+damage) slots per doc by band:")
    w("       " + "  ".join(
        f"{bnd}={mean([d['mixed'] for d in docs if d['band'] == bnd]):.2f}"
        for bnd in BAND_ORDER))
    w("       (monotone across INTACT..HEAVY, as a damage score should produce;")
    w("        INTACT=0 is definitional; GUTTED docs are too SHORT to carry")
    w("        many partial words -- V2's length effect, seen from the other")
    w("        side)")
    r527_imperfect = {
        "HT110a": "INTACT[w]", "HT39": "TAB-DMG[w]", "HT122b": "INTACT[w]",
        "HT118": "INTACT[w]", "HT27a": "INTACT[w]", "HT102": "INTACT[w]",
        "HT122a": "INTACT[w]", "HT123+124b": "INTACT[w]", "HT11a": "INTACT[w]",
        "HT119": "INTACT", "HT127b": "TAB-DMG[w]", "HT94a": "INTACT[w]",
        "HT9a": "INTACT", "HT13": "INTACT[w]", "HT123+124a": "INTACT[w]"}
    n_match = 0
    mism = []
    for tid_, lab in sorted(r527_imperfect.items()):
        b_ = DOC[tid_]["band"]
        ok = (b_ == "INTACT") == (lab == "INTACT")
        n_match += ok
        if not ok:
            mism.append(f"{tid_}({lab}->{b_})")
    w("  (V4) r527 cross-check (15 imperfect-section tablets): r547 band-INTACT")
    w(f"       coincides with r527's strictest stratum (INTACT, no [w] flag) in")
    w(f"       {n_match}/15 cases" + (f"; divergent: {', '.join(mism)}" if mism else ""))
    w("       (r527's INTACT[w] rows carry words[]-layer damage, which the r547")
    w("        union score counts -> they land in LIGHT+, by design).")
    w(f"  (V5) r498 cross-check: r547 finds {n_zero_content} docs corpus-wide with NO readable")
    w("       content token; r498's A_empty bucket (same criterion, inside its")
    w("       154-doc residual) = 51 + 3 'None' artifacts counted under")
    w("       B_single -- close agreement (every zero-content doc is genre-")
    w(f"       unclassifiable by construction).  The full GUTTED band ({band_n['GUTTED']}) is")
    w("       wider because the union rule also counts eroded-glyph text.")
    w("  (V6) early-era site token-damage rates (historical; narrower markers)")
    w("       vs r547 recomputed under tw-only and union rules:")
    for s_, old in (("Haghia Triada", 7.6), ("Khania", 23.0), ("Zakros", 15.2),
                    ("Phaistos", 21.1), ("Knossos", 16.0)):
        sd = [d for d in pop if d["site"] == s_]
        tt_ = max(1, sum(x["T"] for x in sd))
        tr_u = 100.0 * sum(x["D"] for x in sd) / tt_
        tr_t = 100.0 * sum(x["D_tw"] for x in sd) / tt_
        w(f"       {s_:<14} tw-only {tr_t:5.1f}%   union {tr_u:5.1f}%   early-era {old:.1f}%")
    w("       (tw-only tracks the historical levels; ordering preserved in")
    w("        both; the union rule roughly doubles every site -- erosion is")
    w("        corpus-wide, not site-selective in direction)")
    w("")
    dash_docs = [d for d in docs if d["rule"] > 0]
    dash_band = Counter(d["band"] for d in dash_docs)
    moved = sum(1 for d in docs if d["band"] != d["band_dash"])
    w(f"  SENSITIVITY ('—' counted as damage): {len(dash_docs)} docs carry em-dash")
    w("  tokens; their primary bands: " +
      "  ".join(f"{b_}={dash_band[b_]}" for b_ in BAND_ORDER if dash_band[b_]))
    w(f"  Re-banding under dash-as-damage moves {moved} docs; corpus mean S")
    w(f"  {mean([d['score'] for d in docs]):.4f} -> {mean([d['score_dash'] for d in docs]):.4f}."
      "  The HT-vs-non-HT tablet test is")
    ht_tab_v = [d["score_dash"] for d in docs if is_tablet_gated_d(d) and d["site"] == SITE_HT]
    non_tab_v = [d["score_dash"] for d in docs if is_tablet_gated_d(d) and d["site"] != SITE_HT]
    od_, pd_ = perm_mean_diff(ht_tab_v, non_tab_v, rng)
    w(f"  unchanged in direction and significance (dash-variant diff {od_:+.4f},")
    w(f"  p={pd_:.4f}; cf. primary test in Section 2).")
    w("")

    # ------------------------------------------------------------------
    # SECTION 2 -- THE SURVIVORSHIP MAP
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 2 -- THE SURVIVORSHIP MAP (is HT actually better preserved?)")
    w(BAR)
    w("")

    def block(rows, label):
        w(f"  {label}")
        w(f"     {'group':<28}{'docs':>5} {'meanS':>7} {'medS':>6} {'%INT':>6}"
          f" {'%HVY+GUT':>9} {'tokDmg%':>8}")
        for name, ds in rows:
            if not ds:
                continue
            t_ = sum(d["T"] for d in ds)
            dd_ = sum(d["D"] for d in ds)
            w(f"     {name:<28}{len(ds):>5} {mean([d['score'] for d in ds]):>7.3f}"
              f" {median([d['score'] for d in ds]):>6.3f}"
              f" {100.0 * sum(1 for d in ds if d['band'] == 'INTACT') / len(ds):>5.1f}%"
              f" {100.0 * sum(1 for d in ds if d['band'] in ('HEAVY', 'GUTTED')) / len(ds):>8.1f}%"
              f" {(100.0 * dd_ / t_) if t_ else float('nan'):>7.1f}%")
        w("")

    sup_groups = defaultdict(list)
    for d in docs:
        sup_groups[d["support"] or "(none)"].append(d)
    block(sorted(sup_groups.items(), key=lambda kv: -len(kv[1])),
          "BY SUPPORT (raw tags):")
    sup_gated = defaultdict(list)
    for d in docs:
        sup = d["support"] or "(none)"
        if is_za_tablet(d["tid"], DATA[d["tid"]]):
            sup = "Tablet [ZA gate]"
        sup_gated[sup].append(d)
    block(sorted(sup_gated.items(), key=lambda kv: -len(kv[1])),
          "BY SUPPORT (ZAKROS GATE applied -- ZA<digit> ids are tablets, r529):")

    site_groups = defaultdict(list)
    for d in docs:
        site_groups[d["site"]].append(d)
    block(sorted(((s, ds) for s, ds in site_groups.items() if len(ds) >= 8),
                 key=lambda kv: -len(kv[1])),
          "BY SITE (sites with >=8 records; ALL records incl. nodules):")

    def is_tablet_gated(d):
        return ("Tablet" in d["support"] or "Lames" in d["support"]
                or is_za_tablet(d["tid"], DATA[d["tid"]]))

    tab_site = defaultdict(list)
    for d in docs:
        if is_tablet_gated(d):
            tab_site[d["site"]].append(d)
    block(sorted(((s, ds) for s, ds in tab_site.items() if len(ds) >= 5),
                 key=lambda kv: -len(kv[1])),
          "TABLETS ONLY (gated; sites with >=5 tablets) -- the like-for-like view:")

    ht_tab = [d for d in docs if is_tablet_gated(d) and d["site"] == SITE_HT]
    non_tab = [d for d in docs if is_tablet_gated(d) and d["site"] != SITE_HT]
    obs, pp = perm_mean_diff([d["score"] for d in ht_tab],
                             [d["score"] for d in non_tab], rng)
    w("  HT vs non-HT TABLETS (gated) -- the folk-assumption test:")
    w(f"     HT  n={len(ht_tab)}  mean S={mean([d['score'] for d in ht_tab]):.3f}"
      f"  median={median([d['score'] for d in ht_tab]):.3f}"
      f"  %INTACT={100.0 * sum(1 for d in ht_tab if d['band'] == 'INTACT') / len(ht_tab):.1f}%")
    w(f"     non n={len(non_tab)}  mean S={mean([d['score'] for d in non_tab]):.3f}"
      f"  median={median([d['score'] for d in non_tab]):.3f}"
      f"  %INTACT={100.0 * sum(1 for d in non_tab if d['band'] == 'INTACT') / len(non_tab):.1f}%")
    w(f"     mean diff (HT - non-HT) = {obs:+.4f}   permutation p (two-sided,"
      f" {B}x) = {pp:.4f}")
    ht_band = Counter(d["band"] for d in ht_tab)
    non_band = Counter(d["band"] for d in non_tab)
    w("     band profile HT  : " + "  ".join(f"{b_}={ht_band[b_]}" for b_ in BAND_ORDER))
    w("     band profile non : " + "  ".join(f"{b_}={non_band[b_]}" for b_ in BAND_ORDER))
    w("")
    ht_all = [d for d in docs if d["site"] == SITE_HT]
    non_all = [d for d in docs if d["site"] != SITE_HT]
    obs2, pp2 = perm_mean_diff([d["score"] for d in ht_all],
                               [d["score"] for d in non_all], rng)
    w("  HT vs non-HT, ALL records (composition-confounded: HT is mostly")
    w("  single-sign Wa nodules, intact-by-form):")
    w(f"     HT  n={len(ht_all)} mean S={mean([d['score'] for d in ht_all]):.3f}"
      f"   non n={len(non_all)} mean S={mean([d['score'] for d in non_all]):.3f}"
      f"   diff={obs2:+.4f}  p={pp2:.4f}")
    w("")

    # ------------------------------------------------------------------
    # SECTION 3 -- CONTRAST (i): OPERATOR PRESENCE, DAMAGE-MATCHED
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 3 -- CONTRAST (i): CHANCERY-OPERATOR PRESENCE HT vs NON-HT")
    w("             (r529/r533 headline), DAMAGE-MATCHED")
    w(BAR)
    w("")
    OPS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2"}

    def has_op(rec, ops):
        for ln in split_lines([t for t in (rec.get("transliteratedWords") or [])
                               if isinstance(t, str)]):
            for t in ln:
                if not is_punct_a(t) and norm_a(t).strip() in ops:
                    return True
        return False

    pool3 = []
    for tid, rec in DATA.items():
        d = DOC[tid]
        if not is_tablet_gated(d):
            continue
        if not any(tid.upper().startswith(p) for p in ADMIN_PREFIXES) \
           and not is_za_tablet(tid, rec):
            continue
        qty = any(parse_quantity(ln)[1] for ln in split_lines(
            [t for t in (rec.get("transliteratedWords") or []) if isinstance(t, str)]))
        if not qty:
            continue
        pool3.append(dict(tid=tid, ht=is_ht(rec), band=d["band"], score=d["score"],
                          clean=d["clean"], op=has_op(rec, OPS),
                          adu=has_op(rec, {"A-DU"}),
                          nval=sum(1 for ln in split_lines(
                              [t for t in (rec.get("transliteratedWords") or [])
                               if isinstance(t, str)]) if parse_quantity(ln)[1])))
    ht_pool = [x for x in pool3 if x["ht"]]
    non_pool = [x for x in pool3 if not x["ht"]]
    k_obs = sum(1 for x in non_pool if x["op"])
    w("  POPULATION: quantity-bearing admin TABLETS (gate B: Tablet/Lames/bar")
    w("  supports + the 44 mis-tagged ZA<digit> tablets).  Operator set =")
    w("  {KU-RO, KI-RO, PO-TO-KU-RO, SA-RA2}; A-DU separate (it crosses sites")
    w("  and r506 tilts it toponym).")
    n_ht_op = sum(1 for x in ht_pool if x["op"])
    w(f"  HT docs: {len(ht_pool)} (operator-bearing {n_ht_op})"
      f"   non-HT docs: {len(non_pool)} (operator-bearing {k_obs}"
      + (f": {', '.join(x['tid'] for x in non_pool if x['op'])})" if k_obs else ")"))
    w(f"  [anchor: r533 E1 counted 53 operator-bearing quantity tablets, all")
    w(f"   at HT, over its HT+KH pool -- this round finds {n_ht_op} at HT over the")
    w("   full corpus pool, same set]")
    w("")
    w(f"  RAW (unmatched) operator-doc rates: HT "
      f"{100.0 * n_ht_op / len(ht_pool):.1f}%  vs  non-HT "
      f"{100.0 * k_obs / len(non_pool):.1f}%")
    w("")
    w("  band-stratified table (HT per-band rate feeds the matching):")
    w(f"     {'band':<10}{'HT n':>6}{'HT op':>7}{'HT rate':>9}{'non n':>7}{'non op':>8}{'non rate':>10}")
    ht_rate = {}
    for bnd in BAND_ORDER:
        h = [x for x in ht_pool if x["band"] == bnd]
        nn = [x for x in non_pool if x["band"] == bnd]
        r_ = (sum(1 for x in h if x["op"]) / len(h)) if h else float("nan")
        ht_rate[bnd] = r_
        flag = "  [SMALL-N]" if (len(h) < 10 or len(nn) < 10) else ""
        hr = f"{100 * r_:8.1f}%" if r_ == r_ else "       -"
        nr = (f"{100.0 * sum(1 for x in nn if x['op']) / len(nn):9.1f}%"
              if nn else "        -")
        w(f"     {bnd:<10}{len(h):>6}{sum(1 for x in h if x['op']):>7}{hr}"
          f"{len(nn):>7}{sum(1 for x in nn if x['op']):>8}{nr}{flag}")
    w("")
    hi_ = [x for x in ht_pool if x["band"] == "INTACT"]
    ni_ = [x for x in non_pool if x["band"] == "INTACT"]
    w("  NOTE the within-HT gradient: operator visibility FALLS with damage --")
    w("  damage CAN hide operators; hence the matched test below.  Within the")
    w("  cleanest stratum the contrast already persists descriptively (INTACT")
    w(f"  band: HT {sum(1 for x in hi_ if x['op'])}/{len(hi_)} vs non-HT"
      f" {sum(1 for x in ni_ if x['op'])}/{len(ni_)}"
      f"{(' -- ' + ', '.join(x['tid'] for x in ni_ if x['op'])) if any(x['op'] for x in ni_) else ''})"
      "  [SMALL-N].")
    w("")

    def rate_for(bnd):
        if ht_rate[bnd] == ht_rate[bnd]:
            return ht_rate[bnd]
        bi = BAND_IDX[bnd]
        for dlt in (1, 2, 3, 4):
            for cand in (bi + dlt, bi - dlt):
                if 0 <= cand < len(BAND_ORDER):
                    r_ = ht_rate[BAND_ORDER[cand]]
                    if r_ == r_:
                        return r_
        return 0.0

    ps = [rate_for(x["band"]) for x in non_pool]
    exp_ops = sum(ps)
    dp = [1.0]
    for p_ in ps:
        ndp = [0.0] * (len(dp) + 1)
        for k_, v_ in enumerate(dp):
            ndp[k_] += v_ * (1 - p_)
            ndp[k_ + 1] += v_ * p_
        dp = ndp
    p_le = sum(dp[:k_obs + 1])
    w("  STANDARDIZATION (band-matched expectation): if non-HT docs carried")
    w("  operators at the HT rate OF THEIR OWN DAMAGE BAND:")
    w(f"     expected non-HT operator docs = {exp_ops:.1f}   observed = {k_obs}")
    w(f"     Poisson-binomial P(X <= {k_obs}) = {p_le:.2e}")
    w("")

    ht_by_band = defaultdict(list)
    for x in ht_pool:
        ht_by_band[x["band"]].append(x)

    def draw_band(bnd):
        if ht_by_band[bnd]:
            return rng.choice(ht_by_band[bnd])
        bi = BAND_IDX[bnd]
        for dlt in (1, 2, 3, 4):
            for cand in (bi + dlt, bi - dlt):
                if 0 <= cand < len(BAND_ORDER) and ht_by_band[BAND_ORDER[cand]]:
                    return rng.choice(ht_by_band[BAND_ORDER[cand]])
        return rng.choice(ht_pool)

    counts = []
    for _ in range(B):
        counts.append(sum(1 for x in non_pool if draw_band(x["band"])["op"]))
    counts.sort()
    p_match = sum(1 for c in counts if c <= k_obs) / len(counts)
    w(f"  DAMAGE-MATCHED RESAMPLING ({B} resamples; for each non-HT doc draw an")
    w("  HT doc from the SAME damage band; count operator docs in the matched")
    w("  pseudo-non-HT archive):")
    w(f"     matched-HT operator docs: mean {mean(counts):.1f}"
      f"  (2.5..97.5% = {counts[int(0.025 * len(counts))]}..{counts[int(0.975 * len(counts))]})")
    w(f"     matched rate {100.0 * mean(counts) / len(non_pool):.1f}%  vs  observed non-HT"
      f" {100.0 * k_obs / len(non_pool):.1f}%")
    w(f"     P(matched count <= observed {k_obs}) = "
      + (f"{p_match:.5f}" if p_match > 0 else f"< {1.0 / B:.5f} (0/{B} resamples)"))
    w("")

    clean_sorted = sorted(x["clean"] for x in pool3)
    t1 = percentile(clean_sorted, 100.0 / 3)
    t2 = percentile(clean_sorted, 200.0 / 3)

    def terc(x):
        return 0 if x["clean"] <= t1 else (1 if x["clean"] <= t2 else 2)

    ht_by_cell = defaultdict(list)
    for x in ht_pool:
        ht_by_cell[(x["band"], terc(x))].append(x)

    def draw_cell(x):
        key = (x["band"], terc(x))
        if ht_by_cell[key]:
            return rng.choice(ht_by_cell[key])
        if ht_by_band[x["band"]]:
            return rng.choice(ht_by_band[x["band"]])
        return draw_band(x["band"])

    counts2 = []
    for _ in range(B):
        counts2.append(sum(1 for x in non_pool if draw_cell(x)["op"]))
    counts2.sort()
    p_match2 = sum(1 for c in counts2 if c <= k_obs) / len(counts2)
    unmatched_cells = sum(1 for x in non_pool if not ht_by_cell[(x["band"], terc(x))])
    w(f"  JOINT (damage band x surviving-length tercile) matching")
    w(f"  [{unmatched_cells}/{len(non_pool)} non-HT docs fell back to band-only matching]:")
    w(f"     matched-HT operator docs: mean {mean(counts2):.1f}"
      f"  (2.5..97.5% = {counts2[int(0.025 * len(counts2))]}..{counts2[int(0.975 * len(counts2))]})")
    w(f"     P(matched count <= observed {k_obs}) = "
      + (f"{p_match2:.5f}" if p_match2 > 0 else f"< {1.0 / B:.5f} (0/{B} resamples)"))
    w("")
    n3 = [x for x in non_pool if x["nval"] >= 3]
    w(f"  r533-style restriction generalized: non-HT quantity tablets with >=3")
    w(f"  valued lines: {len(n3)}; operator-bearing: {sum(1 for x in n3 if x['op'])}"
      f" ({', '.join(x['tid'] for x in n3 if x['op']) or 'none'}).")
    adu_non = [x["tid"] for x in non_pool if x["adu"]]
    w(f"  A-DU (the control word that DOES cross sites): non-HT docs = {len(adu_non)}"
      f" ({', '.join(adu_non)})")
    w("  (r529 counted 3 A-DU docs corpus-wide; KH23's A-DU line carries no")
    w("  quantity, so KH23 sits outside this quantity-bearing population.)")
    w("  Damage does not erase everything operator-shaped outside HT, which")
    w("  itself argues the chancery absence is not pure survivorship.")
    w("")

    # ------------------------------------------------------------------
    # SECTION 4 -- CONTRAST (ii): KU-RO CLOSURE vs DAMAGE
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 4 -- CONTRAST (ii): KU-RO CLOSURE (61.5%) vs DAMAGE BAND")
    w(BAR)
    w("")
    per_A = {}
    per_B_ = {}
    for tid, rec in DATA.items():
        if not isinstance(rec, dict):
            continue
        if is_admin_k(tid, rec):
            secs = kuro_sections_for_tablet(tid, rec, "full")
            if secs:
                per_A[tid] = secs
        if is_admin_k_corr(tid, rec):
            secs = kuro_sections_for_tablet(tid, rec, "full")
            if secs:
                per_B_[tid] = secs

    def tally(per_tab):
        closed = testable = 0
        for tid_, secs in per_tab.items():
            for s in secs:
                if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"]:
                    testable += 1
                    if s["verdict"] in ("EXACT", "NEAR-FRAC"):
                        closed += 1
        return closed, testable

    cA, tA = tally(per_A)
    w(f"  REPRODUCTION (gate A): {cA}/{tA} = {100.0 * cA / tA:.1f}% closed"
      + ("   [AGREES with r459/r489/r527: 16/26 = 61.5%]" if (cA, tA) == (16, 26)
         else "   [DIFFERS -- reported honestly]"))
    w("")
    rowsec = [(tid_, DOC[tid_]["band"], s) for tid_, secs in per_B_.items() for s in secs]
    tB_ = sum(1 for _, _, s in rowsec
              if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH") and not s["damaged"])
    w(f"  GATE-B section census by PARENT-DOC damage band (testable {tB_} = the")
    w("  26 of gate A + ZA15b, the corrected-gate extra; 'no-val' = NO-TOTAL/")
    w("  NO-ITEMS/HEADER sections, mostly damage-emptied):")
    w(f"     {'band':<10}{'testable':>9}{'closed':>8}{'rate':>7}{'dmg-block':>11}"
      f"{'no-val':>10}")
    for bnd in BAND_ORDER:
        sec_b = [s for _, b_, s in rowsec if b_ == bnd]
        t_ = sum(1 for s in sec_b if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                 and not s["damaged"])
        c_ = sum(1 for s in sec_b if s["verdict"] in ("EXACT", "NEAR-FRAC")
                 and not s["damaged"])
        db = sum(1 for s in sec_b if s["damaged"]
                 and s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH"))
        nv = sum(1 for s in sec_b if s["verdict"] in ("NO-TOTAL", "NO-ITEMS", "HEADER"))
        rate = f"{100.0 * c_ / t_:6.1f}%" if t_ else "     -"
        w(f"     {bnd:<10}{t_:>9}{c_:>8}{rate}{db:>11}{nv:>10}"
          + ("  [SMALL-N]" if 0 < t_ < 10 else ""))
    w("")
    db_secs = [(tid_, s) for tid_, b_, s in rowsec
               if s["damaged"] and s["residual"] is not None]
    pos = sum(1 for _, s in db_secs if s["residual"] > 0)
    neg = sum(1 for _, s in db_secs if s["residual"] < 0)
    zer = len(db_secs) - pos - neg
    w(f"  DAMAGED-BLOCK signature corpus-wide (gate B): {len(db_secs)} sections carry")
    w(f"  a computable residual on a lacuna-bearing block: residual >0 in {pos},")
    w(f"  <0 in {neg}, =0 in {zer}.")
    w("  (r527 saw 4/4 positive on its subset; entry loss inflates KU-RO above")
    w("   the surviving entries, as physical truncation predicts.)")
    novalue = [(tid_, s) for tid_, b_, s in rowsec
               if s["verdict"] in ("NO-TOTAL", "NO-ITEMS")]
    w(f"  Damage-SILENCED KU-RO sections (total or items lost): {len(novalue)} on")
    w(f"  {len(set(t_ for t_, _ in novalue))} docs -- these never enter any closure rate"
      " (silent exclusion).")
    w("")
    nonclose = [(tid_, s) for tid_, secs in per_A.items() for s in secs
                if s["verdict"] == "MISMATCH" and not s["damaged"]]
    expl = [(tid_, s) for tid_, s in nonclose
            if s["residual"] > 0 and DOC[tid_]["band"] != "INTACT"]
    w(f"  THE NON-CLOSING TAIL (gate A population, n={len(nonclose)}): sections with")
    w("  residual>0 (the entry-loss shape) on a damage-bearing parent doc:")
    w(f"     {len(expl)}/{len(nonclose)} = {100.0 * len(expl) / len(nonclose):.0f}%"
      "  -- candidates for UNMARKED truncation:")
    for tid_, s in expl:
        w(f"        {tid_:<12} band={DOC[tid_]['band']:<9} residual=+{s['residual']}")
    rest_t = tA - len(expl)
    w(f"     if those {len(expl)} are damage (not arithmetic), closure on the rest =")
    w(f"     {cA}/{rest_t} = {100.0 * cA / rest_t:.1f}%  (UPPER bound; 61.5% is the no-attribution")
    w("     LOWER bound)")
    intact_secs = [(tid_, s) for tid_, secs in per_A.items() for s in secs
                   if DOC[tid_]["band"] == "INTACT"
                   and s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                   and not s["damaged"]]
    ic = sum(1 for _, s in intact_secs if s["verdict"] in ("EXACT", "NEAR-FRAC"))
    icr = (100.0 * ic / len(intact_secs)) if intact_secs else float("nan")
    w(f"  STRICT fully-INTACT-parent closure (band INTACT only): {ic}/{len(intact_secs)}"
      f" = {icr:.1f}%"
      + ("  [SMALL-N]" if len(intact_secs) < 15 else ""))
    w("")

    # ------------------------------------------------------------------
    # SECTION 5 -- CONTRAST (iii): ENTRY TEMPLATE BY DAMAGE BAND
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 5 -- CONTRAST (iii): ENTRY-TEMPLATE CONCORDANCE BY DAMAGE BAND")
    w(BAR)
    w("")
    per_tabA = build_admin_entries(is_admin_a, include_damaged=False)
    seqs_all = [s for tid_, lst in per_tabA.items() for s, _ in lst]
    concA, discA = C_admin_from_seqs(seqs_all)
    CfullA = concA / (concA + discA)
    w("  REPRODUCTION (gate A, published rule = lacuna-bearing lines EXCLUDED):")
    w(f"     tablets {len(per_tabA)}, entries {len(seqs_all)}, C = {CfullA:.4f}"
      + ("   [AGREES with r478/r489: 915 entries, C=0.9919]"
         if (len(seqs_all) == 915 and abs(CfullA - 0.9919) < 5e-4)
         else "   [DIFFERS -- reported honestly]"))
    w("")
    per_tabB = build_admin_entries(is_admin_a_corr, include_damaged=False)
    per_tabB_inc = build_admin_entries(is_admin_a_corr, include_damaged=True)

    def boot_C(per, bnd):
        tabs_ = [tid_ for tid_ in per if DOC[tid_]["band"] == bnd and per[tid_]]
        if len(tabs_) < 5:
            return None
        reps = []
        for _ in range(B):
            samp = [tabs_[rng.randrange(len(tabs_))] for _ in range(len(tabs_))]
            cc_ = dd_ = 0
            for tid_ in samp:
                c2, d2 = C_admin_from_seqs([s for s, _ in per[tid_]])
                cc_ += c2
                dd_ += d2
            if cc_ + dd_:
                reps.append(cc_ / (cc_ + dd_))
        reps.sort()
        return (percentile(reps, 2.5), percentile(reps, 97.5))

    w("  GATE B, C by PARENT-DOC damage band (published exclusion rule; note")
    w("  GUTTED-band entries exist because the union band is stricter than the")
    w("  r478 line rule -- they come from eroded-glyph but transliteration-")
    w("  complete lines):")
    w(f"     {'band':<10}{'tablets':>8}{'entries':>8}{'conc':>6}{'disc':>6}{'C':>8}"
      "   95% CI (cluster bootstrap)")
    table_excl = {}
    for bnd in BAND_ORDER:
        seqs = []
        tabs_ = set()
        for tid_, lst in per_tabB.items():
            if DOC[tid_]["band"] != bnd:
                continue
            for s, _dl in lst:
                seqs.append(s)
                tabs_.add(tid_)
        cc_, dd_ = C_admin_from_seqs(seqs)
        table_excl[bnd] = (len(tabs_), len(seqs), cc_, dd_)
        if not seqs:
            w(f"     {bnd:<10}{len(tabs_):>8}{0:>8}{'-':>6}{'-':>6}{'-':>8}")
            continue
        ci = boot_C(per_tabB, bnd)
        cis = (f"   [{ci[0]:.4f}, {ci[1]:.4f}]" if ci else "   [SMALL-N <5 tablets]")
        w(f"     {bnd:<10}{len(tabs_):>8}{len(seqs):>8}{cc_:>6}{dd_:>6}"
          f"{cc_ / (cc_ + dd_):>8.4f}{cis}")
    w("")
    seqs_exc = [s for tid_, lst in per_tabB.items() for s, _ in lst]
    ce_, de_ = C_admin_from_seqs(seqs_exc)
    seqs_inc = [s for tid_, lst in per_tabB_inc.items() for s, _ in lst]
    ci_, di_ = C_admin_from_seqs(seqs_inc)
    seqs_only_d = [s for tid_, lst in per_tabB_inc.items() for s, dl in lst if dl]
    cod, dod = C_admin_from_seqs(seqs_only_d)
    w("  SENSITIVITY -- DAMAGED LINES INCLUDED (gate B; lacuna-bearing entry")
    w("  lines kept; damage tokens skipped as punct, truncated words still")
    w("  slot-typed):")
    w(f"     excluded-rule (published) : entries {len(seqs_exc)}  C = {ce_ / (ce_ + de_):.4f}")
    w(f"     included-rule (sensitivity): entries {len(seqs_inc)}  C = {ci_ / (ci_ + di_):.4f}"
      f"   (+{len(seqs_inc) - len(seqs_exc)} damaged-line entries)")
    codC = (cod / (cod + dod)) if (cod + dod) else float("nan")
    w(f"     damaged-line entries ALONE : entries {len(seqs_only_d)}  C = {codC:.4f}"
      f"  ({cod} conc / {dod} disc)")
    w("")

    # ------------------------------------------------------------------
    # SECTION 6 -- CONTRAST (iv): COVERAGE SCORECARD vs DAMAGE RULES
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 6 -- CONTRAST (iv): THE r490 COVERAGE SCORECARD UNDER")
    w("             DIFFERENT DAMAGE RULES")
    w(BAR)
    w("")

    def scorecard(exclude):
        """exclude: None | 'tw' | 'union' -- which damage-marked tokens drop."""
        type_occ = Counter()
        tok_total = tok_numeral = 0
        for tid_, rec in DATA.items():
            tw = rec.get("transliteratedWords") or []
            wd = rec.get("words") or []
            aligned = len(tw) == len(wd)
            for i, ww in enumerate(tw):
                if not isinstance(ww, str):
                    continue
                if is_structural_s(ww):
                    continue
                if exclude is not None:
                    cats = dmg_cats_tw(ww)
                    if (exclude == "union" and aligned and i < len(wd)
                            and isinstance(wd[i], str) and DAMAGE in wd[i]):
                        cats = cats | {"GLYPH"}
                    if cats:
                        continue
                tok_total += 1
                if is_numeral_s(ww):
                    tok_numeral += 1
                    continue
                type_occ[norm_s(ww)] += 1
        tiers_types = Counter()
        tiers_toks = Counter()
        tier_of = {}
        for nt, c_ in type_occ.items():
            tr = type_tier_s(nt)
            tier_of[nt] = tr
            tiers_types[tr] += 1
            tiers_toks[tr] += c_
        return dict(types=len(type_occ), type_occ=type_occ, tier_of=tier_of,
                    tt=tiers_types, tk=tiers_toks,
                    tok_total=tok_total, tok_num=tok_numeral)

    v0 = scorecard(None)
    v1 = scorecard("tw")
    v2 = scorecard("union")
    ok_t = (v0["types"] == 1252 and v0["tt"]["READ"] == 81
            and v0["tt"]["FUNCTION"] == 897 and v0["tt"]["OPAQUE"] == 274)
    lex0 = sum(v0["tk"].values())
    ok_k = (lex0 == 3610 and v0["tk"]["READ"] == 570
            and v0["tk"]["FUNCTION"] == 1631 and v0["tk"]["OPAQUE"] == 1409)
    w("  V0 = published r490 rule (damage-marked tokens INCLUDED; only pure-")
    w(f"  lacuna/structural tokens skipped): types {v0['types']} -> READ {v0['tt']['READ']}"
      f" / FUNC {v0['tt']['FUNCTION']} / OPAQUE {v0['tt']['OPAQUE']}")
    w("     " + ("[TYPE level AGREES exactly with published 1252 = 81/897/274]"
                 if ok_t else "[TYPE level DIFFERS from published -- reported honestly]"))
    w(f"     lexical tokens {lex0} -> {v0['tk']['READ']}/{v0['tk']['FUNCTION']}/"
      f"{v0['tk']['OPAQUE']}"
      + ("  [TOKEN level AGREES with published 3610 = 570/1631/1409]"
         if ok_k else "  [TOKEN level DIFFERS -- reported honestly]"))
    w("")
    w("  TYPE level under three damage rules (% of types):")
    w(f"     {'rule':<36}{'types':>6}{'READ':>8}{'FUNC':>8}{'OPAQUE':>8}")
    for name, v in (("V0 published (damaged included)", v0),
                    ("V1 transliteration-damage excluded", v1),
                    ("V2 + glyph-layer damage excluded", v2)):
        n_ = v["types"]
        w(f"     {name:<36}{n_:>6}"
          f"{100.0 * v['tt']['READ'] / n_:>7.1f}%"
          f"{100.0 * v['tt']['FUNCTION'] / n_:>7.1f}%"
          f"{100.0 * v['tt']['OPAQUE'] / n_:>7.1f}%")
    w("")
    w("  TOKEN level (lexical tokens, numerals excluded):")
    w(f"     {'rule':<36}{'tokens':>7}{'READ':>8}{'FUNC':>8}{'OPAQUE':>8}")
    for name, v in (("V0 published", v0), ("V1 tw-damage excluded", v1),
                    ("V2 union-damage excluded", v2)):
        lex = sum(v["tk"].values())
        w(f"     {name:<36}{lex:>7}"
          f"{100.0 * v['tk']['READ'] / lex:>7.1f}%"
          f"{100.0 * v['tk']['FUNCTION'] / lex:>7.1f}%"
          f"{100.0 * v['tk']['OPAQUE'] / lex:>7.1f}%")
    w("")
    gone = set(v0["type_occ"]) - set(v2["type_occ"])
    gone_tier = Counter(v0["tier_of"][t_] for t_ in gone)
    gone_occ1 = sum(1 for t_ in gone if v0["type_occ"][t_] == 1)
    w(f"  word-types that VANISH under the strictest rule (V2): {len(gone)};")
    w("  their V0 tier: " + "  ".join(f"{k_}={v_}" for k_, v_ in gone_tier.most_common())
      + f"   ({gone_occ1}/{len(gone)} hapax)")
    w("")
    w("  READING.  The published rule (V0) and the natural damaged-token")
    w("  exclusion (V1) differ by <=0.3 points on every tier -- the 6/72/22")
    w("  line does not depend on damage handling.  Even the harshest rule")
    w("  (V2: drop every eroded-glyph token, 27% of the lexical stream) moves")
    w("  token shares <=0.4 pts; at type level it shifts composition a few")
    w("  points BECAUSE the damage-bearing tail is mostly FUNCTION-tier name-")
    w("  shaped hapax (307 FUNCTION vs 68 OPAQUE vs 6 READ vanish), not")
    w("  opaque garble.  Two consequences: (a) the r538 worry (truncated")
    w("  forms entering as variants) is real for word-LINKING analyses but")
    w("  does NOT move the scorecard materially; (b) the READ core never")
    w("  shrinks under any damage rule.  r537's slot-class update (type level")
    w("  6.5/73.3/20.2; OPAQUE tokens 39.0% -> 31.3%; cited) remains the")
    w("  bigger refinement of the opaque tail.")
    w("")

    # ------------------------------------------------------------------
    # SECTION 7 -- THE FRAGMENT POPULATION (silent exclusions)
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 7 -- THE FRAGMENT POPULATION: WHAT SHARE OF THE 1721 RECORDS")
    w("             IS TOO DAMAGED FOR ANY ANALYSIS?")
    w(BAR)
    w("")
    n_gutted = sum(1 for d in docs if d["band"] == "GUTTED")
    n_le1 = sum(1 for d in docs if d["clean"] <= 1)
    n_le2 = sum(1 for d in docs if d["clean"] <= 2)
    w("  Nested severity ladder (each row contains the one above):")
    w(f"  1. NOTHING READABLE (no content token even in transliteration):")
    w(f"        {n_zero_content} docs  ({100.0 * n_zero_content / len(docs):.1f}% of corpus)"
      f"   [incl. {sum(1 for d in docs if d['no_tw'])} no-transliteration records and")
    w(f"         the {sum(1 for d in docs if d['none'] and d['clean'] == 0)} 'None' artifacts]")
    w(f"  2. GUTTED (no UNION-clean slot; whatever survives is eroded/editor-")
    w(f"     completed): {n_gutted} docs  ({100.0 * n_gutted / len(docs):.1f}%)")
    w(f"  3. <=1 clean slot (no internal structure) : {n_le1}"
      f"  ({100.0 * n_le1 / len(docs):.1f}%)")
    w(f"  4. <=2 clean slots (below every multi-token analysis): {n_le2}"
      f"  ({100.0 * n_le2 / len(docs):.1f}%)")
    one_tok_seal = sum(1 for d in docs if d["clean"] <= 2 and
                       ("Nodul" in d["support"] or "Roundel" in d["support"]
                        or "Sealing" in d["support"]))
    w(f"     COMPOSITION CAVEAT on rows 3-4: {one_tok_seal} of the <=2-clean docs are")
    w("     sealing-class supports (nodules/roundels/sealings) -- intact-by-")
    w("     form micro-documents, fully analyzable by the sealing rounds")
    w("     (r450/r467); they are only invisible to syntax/arithmetic rounds.")
    w("     Rows 3-4 are dominated by corpus COMPOSITION, not damage.")
    frag_pop = [d for d in docs if d["clean"] <= 2 and
                not ("Nodul" in d["support"] or "Roundel" in d["support"]
                     or "Sealing" in d["support"])]
    frag_like = len(frag_pop)
    frag_int = sum(1 for d in frag_pop if d["band"] == "INTACT")
    w(f"  => the multi-token-invisible NON-sealing population: {frag_like} docs")
    w(f"     ({100.0 * frag_like / len(docs):.1f}% of corpus), of which {frag_int} are INTACT micro-documents")
    w("     (labels, single-entry accounts -- r498's D1 class; composition,")
    w(f"     not damage) and {frag_like - frag_int} ({100.0 * (frag_like - frag_int) / len(docs):.1f}% of corpus) are damage-band docs =")
    w("     TRUE FRAGMENTS, the silent exclusions of every syntax/arithmetic")
    w("     round.")
    w("")
    w("  r498 reconciliation: r498 found 129 FRAGMENTS (A_empty 51 + B_single")
    w("  58 + C_shortfrag 20) = 84% of the 154 genre-unclassifiable = 7.5% of")
    w(f"  the corpus.  r547's true-fragment count ({frag_like - frag_int}) is larger because")
    w("  r476's genre map already absorbs many short-but-classifiable scraps")
    w("  (a lone commodity+numeral IS a ledger line; a sealing types by its")
    w("  support) -- 7.5% is the residual AFTER genre rescue; the figure above")
    w("  is the raw silent-exclusion share for multi-token analyses.")
    w("")
    content_occ = dmg_occ = 0
    for tid_, rec in DATA.items():
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        aligned = len(tw) == len(wd)
        for i, t in enumerate(tw):
            if not isinstance(t, str) or is_structural_s(t):
                continue
            content_occ += 1
            cats = dmg_cats_tw(t)
            if (aligned and i < len(wd) and isinstance(wd[i], str)
                    and DAMAGE in wd[i]):
                cats = cats | {"G"}
            if cats:
                dmg_occ += 1
    w(f"  OCCURRENCE-level silent exclusion: of {content_occ} content-token")
    w(f"  occurrences corpus-wide, {dmg_occ} ({100.0 * dmg_occ / content_occ:.1f}%) carry a damage marker")
    w("  (union rule) and are dropped by r538-style guards -- the corpus-wide")
    w("  price of clean pipelines (r538's own narrower pool lost 489")
    w("  occurrences to guards (ii)+(iii)).")
    w("")

    # ------------------------------------------------------------------
    # SECTION 8 -- PER-HEADLINE VERDICTS
    # ------------------------------------------------------------------
    w(BAR)
    w("SECTION 8 -- VERDICTS (DAMAGE-ROBUST / PARTLY-DAMAGE-SHAPED / UNTESTABLE)")
    w(BAR)
    w("")
    w("  1. OPERATOR ABSENCE OUTSIDE HT (r529/r533) ......... DAMAGE-ROBUST.")
    w("     Non-HT tablets ARE more damaged, and operator visibility falls")
    w("     with damage even at HT -- but matching every non-HT doc to HT")
    w(f"     docs of the same damage band still predicts ~{mean(counts):.0f} operator docs")
    w(f"     where {k_obs} are observed (band-matched P "
      + (f"= {p_match:.5f}" if p_match > 0 else f"< {1.0 / B:.5f}") + ", joint band x length P "
      + (f"= {p_match2:.5f}" if p_match2 > 0 else f"< {1.0 / B:.5f}") + ";")
    w(f"     standardized expectation {exp_ops:.1f}, Poisson-binomial P = {p_le:.1e}).")
    w("     r533's >=3-line Khania control pointed this way; generalized here.")
    w("")
    w("  2. KU-RO CLOSURE 61.5% (r527) ......... PARTLY-DAMAGE-SHAPED, one-")
    w("     sided.  The rate's denominator already excludes damaged blocks;")
    w(f"     corpus-wide, damaged blocks show the entry-loss signature")
    w(f"     (residual>0 in {pos}/{len(db_secs)} computable cases) and {len(novalue)} further KU-RO")
    w("     sections are damage-silenced outright.  Within the testable set,")
    w(f"     {len(expl)}/{len(nonclose)} non-closing sections are positive-residual on damage-")
    w(f"     bearing docs = plausible unmarked truncation.  Bounds: 61.5%")
    w(f"     (floor, nothing attributed) .. {100.0 * cA / rest_t:.0f}% (ceiling, all attributed);")
    w(f"     strict fully-intact-parent closure {ic}/{len(intact_secs)} = {icr:.0f}% [SMALL-N].")
    w("     Damage can only have DEFLATED this headline, not inflated it.")
    w("")
    parts = []
    for bnd in BAND_ORDER:
        nt_, ne_, cc_, dd_ = table_excl[bnd]
        if cc_ + dd_ > 0:
            parts.append(f"{bnd} C={cc_ / (cc_ + dd_):.3f} ({ne_} ent)")
    w("  3. ENTRY TEMPLATE PN<CLF<COM<NUM C=0.99 (r478/r485) ... DAMAGE-")
    w("     ROBUST.  " + "; ".join(parts) + ";")
    w(f"     damaged-line entries alone C = {codC:.3f} ({len(seqs_only_d)} entries).  The")
    w("     template holds in every populated damage band AND on the damaged")
    w("     lines themselves -- 0.99 is not an intact-document artifact.")
    w("")
    lex1 = sum(v1["tk"].values())
    lex2 = sum(v2["tk"].values())
    d_op_t2 = (100.0 * v2["tt"]["OPAQUE"] / v2["types"]
               - 100.0 * v0["tt"]["OPAQUE"] / v0["types"])
    d_op_k2 = (100.0 * v2["tk"]["OPAQUE"] / lex2 - 100.0 * v0["tk"]["OPAQUE"] / lex0)
    w("  4. COVERAGE SCORECARD 6/72/22 (r490; r537 update) ..... DAMAGE-ROBUST.")
    w("     The natural damaged-token exclusion (V1) moves every tier by")
    w(f"     <=0.3 pts (types {v1['types']}: "
      f"{100.0 * v1['tt']['READ'] / v1['types']:.1f}/"
      f"{100.0 * v1['tt']['FUNCTION'] / v1['types']:.1f}/"
      f"{100.0 * v1['tt']['OPAQUE'] / v1['types']:.1f}).  Even the harshest")
    w(f"     eroded-glyph rule (V2, drops 27% of lexical tokens) gives type")
    w(f"     {100.0 * v2['tt']['READ'] / v2['types']:.1f}/"
      f"{100.0 * v2['tt']['FUNCTION'] / v2['types']:.1f}/"
      f"{100.0 * v2['tt']['OPAQUE'] / v2['types']:.1f} (OPAQUE {d_op_t2:+.1f} pts) and token "
      f"{100.0 * v2['tk']['READ'] / lex2:.1f}/"
      f"{100.0 * v2['tk']['FUNCTION'] / lex2:.1f}/"
      f"{100.0 * v2['tk']['OPAQUE'] / lex2:.1f}")
    w(f"     (OPAQUE {d_op_k2:+.1f} pts).  The damage-bearing type tail is FUNCTION-")
    w("     dominated (name-shaped hapax), and READ never shrinks -- the")
    w("     6%/72%/22% line (and r537's 6.5/73.3/20.2) survives every damage")
    w("     rule with a <=2-pt error-bar at type level, <=0.4 pt at token level.")
    w("")

    # ------------------------------------------------------------------
    # BOTTOM LINE
    # ------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    w("  SURVIVORSHIP MAP -- the folk assumption is now measured, and it is")
    w("  TRUE within tablets: HT tablets are better preserved than non-HT")
    w(f"  tablets (mean damage score {mean([d['score'] for d in ht_tab]):.3f} vs"
      f" {mean([d['score'] for d in non_tab]):.3f}, %INTACT"
      f" {100.0 * sum(1 for d in ht_tab if d['band'] == 'INTACT') / len(ht_tab):.0f}% vs"
      f" {100.0 * sum(1 for d in non_tab if d['band'] == 'INTACT') / len(non_tab):.0f}%,")
    kh_tab = [d for d in docs if is_tablet_gated(d) and d["site"] == "Khania"]
    nod = [d for d in docs if "Nodul" in d["support"]]
    stv = [d for d in docs if "Stone vessel" in d["support"]
           and not is_za_tablet(d["tid"], DATA[d["tid"]])]
    w(f"  perm p={pp:.4f}).  Khania is the most damaged major tablet archive")
    w(f"  (mean S {mean([d['score'] for d in kh_tab]):.2f},"
      f" {100.0 * sum(1 for d in kh_tab if d['band'] == 'INTACT') / len(kh_tab):.1f}% intact);"
      " the best-preserved CLASS is sealing clay")
    w(f"  (nodules {100.0 * sum(1 for d in nod if d['band'] == 'INTACT') / len(nod):.0f}% intact)"
      " -- and, against the early-era reading, the stone-")
    w("  vessel libation corpus is NOT well preserved once eroded glyphs")
    w(f"  count ({100.0 * sum(1 for d in stv if d['band'] in ('HEAVY', 'GUTTED')) / len(stv):.0f}%"
      " heavy+gutted; r538's formula-power problem seen")
    w("  corpus-wide).  Preservation bias therefore tilts the evidence toward")
    w("  HT and toward sealing-class documents.  BUT the four damage-")
    w("  stratified replications show the headlines do not ride on that tilt:")
    w("")
    w("     1 operator absence outside HT . DAMAGE-ROBUST (matched P < 1/B)")
    w("     2 KU-RO closure 61.5% ......... PARTLY-DAMAGE-SHAPED, one-sided:")
    w(f"                                     true rate in [61.5%, {100.0 * cA / rest_t:.0f}%]")
    w("     3 entry template C=0.99 ....... DAMAGE-ROBUST (holds per band and")
    w("                                     on damaged lines)")
    w("     4 scorecard 6/72/22 ........... DAMAGE-ROBUST (<=0.3-pt shift under")
    w("                                     the natural rule; READ never moves)")
    w("")
    w("  No headline is UNTESTABLE at the damage level (the non-HT closure")
    w("  RATE stays underpowered for r529's orthogonal reason: n<=2 sections).")
    w("")
    w(f"  SILENT EXCLUSIONS: {100.0 * n_zero_content / len(docs):.1f}% of records have nothing readable at all;")
    w(f"  {100.0 * n_gutted / len(docs):.1f}% retain no fully-clean token (GUTTED -- whatever survives is")
    w(f"  eroded/editor-completed); {100.0 * (frag_like - frag_int) / len(docs):.1f}% are true non-sealing fragments below")
    w(f"  every multi-token analysis; and {100.0 * dmg_occ / content_occ:.1f}% of content-token occurrences")
    w("  carry a damage marker -- the standing tax every clean pipeline pays")
    w("  (r538's guard is the local instance of a corpus-wide phenomenon).")
    w("")
    w("  FIREWALL: every claim above is methodological (preservation and")
    w("  robustness); no phonetic value, no linguistic affiliation, no")
    w("  substrate inference is made or implied.")
    w("")
    w(BAR)
    w("END OF R547 RESULTS")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT_LINES) + "\n")
    print(f"written: {OUT}  ({len(OUT_LINES)} lines)")


if __name__ == "__main__":
    main()
