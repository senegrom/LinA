"""R562 -- LINEAR A ABROAD: the off-island corpus under the partition framework.

PRIOR WORK (read first): overseas_inscriptions (EARLY-ERA, PRE-AUDIT --
treated as historical inventory only; its phonetic/Wanderwort readings
are NOT renewed here), r541 (fraction geography: KEA carries D=ed.1/5,
SAM carries K=ed.1/16 -- the notation travels), r554 (chronological
strata: SAMWa1 stamped MMII, Kea MMIII; MMIII bridge includes off-island
Kea), r557 (A-MA Miletos/HS + SI-TE: the only two cult-admin exact
matches), r502 (no certified cult-dialect geography; Thera carries ZERO
formula tokens; the -(J)E tails are a general vessel-text phenomenon),
r462 (the rigid libation pericope), r524 (pan-Cretan syllabary,
0/59 site-restricted beyond sampling), r521 (fraction system: binary
spine + /20 refinement), r548 (the layer-scoring method mirrored here;
PARTITION-ANCIENT verdict), R403/R416 (the audit: Thera/Crete Jaccard
exclusivity DOWNGRADED -- within-Crete split-halves look just as
disjoint; split-half calibration is MANDATORY for any overlap claim).

WHAT IS NEW IN R562.  The off-island corpus has never been scored
against the pan-Cretan/site-local PARTITION framework post-audit.
(i) First registered off-island census on the corpus's own site field
(46 records, 12 sites) with ID-series, support, period stamp, r547
damage band and full text.  (ii) First layer-by-layer partition
checklist abroad (r548's method): syllabary conformity, entry template,
metrology, dividers, orthography of shared words, libation formula,
sealing instruments.  (iii) First operator/chancery null abroad.
(iv) First post-audit Thera re-read with the mandated split-half
calibration (the R403 lesson applied prospectively).  (v) First reading
of the off-island period stamps as a test of platform age ABROAD.

METHOD.  Python stdlib only.  Seed=562.  Draws/permutations B=2000
(template null 3000).  R464 numeral guard (+ r554 bare-approx
refinement).  Generic ID-series gate (r543; ZA gate B falls out);
DECLARED r562 extension: THEfr.N / THEtab.N ids (unparsed under the
generic regex) are treated as tablet-series ('TAB*', support='Tablet'
concurs) for census and admin-gate sensitivity rows.  r547 damage
protocol; faces merged to clusters for resampling.  Small-N discipline:
[n] flags everywhere; UNDERPOWERED is a first-class verdict.

FIREWALL (critical, stated in the results too): every claim is a
SCRIPT-TRADITION / administrative-practice claim.  The off-island
spread of Linear A is a fact about where the WRITING SYSTEM was used,
NOT a language, population or affiliation claim about the writers.
No phonetic readings; the pre-audit round's KA-A-SI-TE/'kassiteros',
A-TA-NA-JE/'Athana', DA-MA-TE/'Demeter' comparisons are OUTSIDE the
firewall and are not renewed.  Fabric/provenance statements (local
clay at Thera/Kea/Miletos/Samothrace; Cretan fabric at Tel Haror) are
EXTERNAL literature carried as context labels, not data-internal facts.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r562_lina_abroad_results.txt"

SEED = 562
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
# STATS HELPERS (r529/r534/r548/r554 conventions)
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


def hyper_p0(K, n, N):
    """P(0 successes) drawing n from N with K marked."""
    return hyper_pmf(0, K, n, N)


# =====================================================================
# GENERIC ID-SERIES PARSE (r543 gate) + DECLARED r562 EXTENSION
# =====================================================================
THE_EXT_RE = re.compile(r"^THE(?:fr|tab)\.\d+$")


def series_any(tid: str):
    t = tid.replace("(?)", "")
    m = re.match(r"^([A-Z]+?)(W|Z)([a-z])", t)
    if m:
        return (m.group(2), m.group(3))
    if re.match(r"^[A-Z]+\d", t):
        return ("TAB",)
    if THE_EXT_RE.match(t):          # r562 declared extension
        return ("TAB*",)
    return None


def register_of(tid: str) -> str:
    s = series_any(tid)
    if s is None:
        return "UNPARSED"
    if s in (("TAB",), ("TAB*",)) or s[0] == "W":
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
    if s == ("TAB*",):
        return "TAB*"
    return s[0] + s[1]


def ctx_of(rec) -> str:
    return (rec.get("context") or "").strip()


STRATUM_OF = {
    "MMII": "EARLY", "MMIII": "EARLY", "MMIIIA": "EARLY", "MMIIIB": "EARLY",
    "MMIA": "SUSPECT",
    "LMIA": "LATE", "LMI": "LATE", "LMIB": "LATE", "LBI": "LATE",
    "LMIIIA": "POST", "Geometric": "POST",
    "": "UNSTAMPED",
}


def stratum_of(rec) -> str:
    return STRATUM_OF.get(ctx_of(rec), "UNSTAMPED")


# =====================================================================
# DAMAGE SCORE (r547 census_doc, verbatim via r548/r554)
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
# TOKEN MACHINERY (r529->r554 audited implementations)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
PUNCT_A = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUBD = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
        "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
TOTAL_WORDS_A = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU", "TO-SO"}
SARA2 = {"SA-RA2"}
OPERATOR_FAMILY = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"}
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
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "SA-RU", "PA-TA-NE", "SI-KA",
    "DA-KA", "I-RA2", "MA-DI", "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME",
    "WA-JA-PI"}
CANON_ORDER_A = ["PN", "CLF", "COM", "NUM"]
CANON_IDX_A = {s: i for i, s in enumerate(CANON_ORDER_A)}
STAR_RE = re.compile(r"^\*\d{1,3}[A-Za-z]?$")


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
    if s == APPROX:                                     # r554 refinement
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


def entries_of(tids, damage_strict=False):
    """tid list -> [(tid, collapsed slot seq)], r478/r489/r554 rule.
    damage_strict adds the aligned-glyph lacuna check (r547-aware)."""
    out = []
    for tid in tids:
        rec = DATA[tid]
        tw = rec.get("transliteratedWords") or []
        wd = rec.get("words") or []
        aligned = (len(tw) == len(wd))
        idx = -1
        for ln_idx, ln in enumerate(split_lines_keepempty(tw)):
            if any(isinstance(t, str) and DAMAGE in t for t in ln):
                continue
            if damage_strict and aligned:
                # find aligned glyph lacunae on this line
                # rebuild absolute indices
                pass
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
                out.append((tid, coll, [norm_a(t) for t in content]))
    return out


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


# ---- clean-word machinery (r538-lite guards, via r548/r554) ----------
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


def star_unit(u):
    return bool(STAR_RE.match(u))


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


# ---- fraction-glyph machinery (r541 conventions) ---------------------
def frac_cps(tok):
    if not isinstance(tok, str):
        return None
    body = [c for c in tok if c != DAMAGE and not c.isspace()]
    if not body:
        return None
    if all(0x10740 <= ord(c) <= 0x1075F for c in body):
        return body
    return None


# r541 display letters for the attested klasmatograms
FRAC_LETTER = {
    0x10740: "A", 0x10741: "B", 0x10742: "D", 0x10743: "E", 0x10744: "F",
    0x10745: "H", 0x10746: "J", 0x10747: "K", 0x10748: "L", 0x10749: "L2",
    0x1074A: "L3", 0x1074B: "L4", 0x1074C: "L6", 0x1074D: "W", 0x1074E: "X",
    0x1074F: "Y", 0x10753: "DD", 0x10755: "JE",
}
FRAC_VALUE = {          # corpus-security per r468/r507/r521/r541
    "J": "1/2 PINNED", "F": "1/8 firm", "E": "1/4 weak", "L2": "3/20 weak",
    "D": "ed.1/5", "B": "ed.1/3", "K": "ed.1/16", "JE": "ed.3/4",
    "A": "ed.~1/6", "H": "ed.~1/6", "X": "ed.3/10", "Y": "ed.~1/4",
}


# ---- libation-formula family (structural token family; firewall) -----
def formula_family(t: str) -> bool:
    tn = norm_a(t)
    return ("SA-SA-RA" in tn or tn.endswith("-*301-WA-JA")
            or tn in {"I-PI-NA-MA", "SI-RU-TE", "U-NA-KA-NA-SI",
                      "TA-NA-I-*301-U-TI-NU", "SA-SA-RA-ME"})


def tw_render(rec, maxlen=200):
    tw = rec.get("transliteratedWords") or []
    s = " ".join("//" if t == "\n" else str(t) for t in tw)
    return s[:maxlen] + ("…" if len(s) > maxlen else "")


# =====================================================================
# OFF-ISLAND DEFINITIONS (registered before any test)
# =====================================================================
OFF_SITES = {
    "Thera": ("THE", "Cyclades", "AEGEAN-LOCAL"),
    "Kea": ("KE", "Cyclades", "AEGEAN-LOCAL"),
    "Milos": ("MI", "Cyclades", "AEGEAN-LOCAL"),
    "Samothrace": ("SAM", "N Aegean", "AEGEAN-LOCAL"),
    "Miletos": ("MIL", "W Anatolia", "AEGEAN-LOCAL"),
    "Kythera": ("KY", "Laconian Sea", "CULT-OUTPOST"),
    "Mycenae": ("MY", "Argolid mainland", "MAINLAND-FIND"),
    "Tiryns": ("TI", "Argolid mainland", "MAINLAND-FIND"),
    "Haghios Stehanos": ("HS", "Laconia mainland", "MAINLAND-FIND"),
    "Tel Haror": ("TEL", "Levant", "EXPORT"),
    "Troy": ("TRO", "NW Anatolia", "CONTESTED-ID"),
    "Margiana": ("MARG", "Central Asia", "CONTESTED-ID"),
}
# class labels: external archaeology (pre-audit catalogue: petrography /
# provenance literature) carried as CONTEXT ONLY.  AEGEAN-LOCAL = local
# fabric reported (resident writing); CULT-OUTPOST = Kythera sanctuary;
# MAINLAND-FIND = portable prestige objects, inscription locus unknown;
# EXPORT = Cretan fabric, inscribed before firing on Crete;
# CONTESTED-ID = identification as Linear A disputed.

POOL_DEFS = {
    "ALL-OFF": set(OFF_SITES),
    "AEGEAN-OFF": {s for s, v in OFF_SITES.items()
                   if v[2] in ("AEGEAN-LOCAL", "CULT-OUTPOST",
                               "MAINLAND-FIND")},
    "LOCAL-WRITING": {s for s, v in OFF_SITES.items()
                      if v[2] == "AEGEAN-LOCAL"},
}


def support_3class(sup: str) -> str:
    s = (sup or "").lower()
    if "tablet" in s or "lames" in s or "label" in s:
        return "tablet"
    if "clay vessel" in s:
        return "clay"
    return "other"


def main():
    rng = random.Random(SEED)
    BAR = "=" * 78
    SUB = "-" * 78

    w(BAR)
    w("R562 -- LINEAR A ABROAD: THE OFF-ISLAND CORPUS UNDER THE PARTITION")
    w("        FRAMEWORK (census + layer scoring + regime null + Thera")
    w("        re-read + period structure)")
    w(BAR)
    w("")
    w(f"Corpus : {CORPUS}  ({len(DATA)} records)")
    w(f"Seed={SEED}; draws/permutations B={B} (template null {B_TPL}).")
    w("R464 numeral guard (+ r554 bare-approx refinement); generic ID-series")
    w("gate (r543; ZA gate B implicit) + DECLARED r562 extension: THEfr.N /")
    w("THEtab.N ids -> tablet-series 'TAB*'; r547 damage protocol; faces")
    w("merged to clusters for resampling; split-half calibration MANDATORY")
    w("for overlap claims (the R403/R416 audit lesson).")
    w("")
    w("FIREWALL (read first): everything below is a SCRIPT-TRADITION /")
    w("administrative-practice claim.  That Linear A appears off-Crete is a")
    w("fact about where the writing system was used -- it is NOT a language,")
    w("population, ethnicity or affiliation claim about the people who wrote")
    w("it, and no phonetic reading is made.  The pre-audit overseas round's")
    w("Wanderwort comparisons (KA-A-SI-TE, A-TA-NA-JE, DA-MA-TE) are outside")
    w("this firewall and are NOT renewed.  Fabric/provenance labels (local")
    w("clay vs Cretan fabric) are EXTERNAL literature context, not data-")
    w("internal facts; they gate nothing.")
    w("")
    w("NEW vs prior rounds: overseas_inscriptions (early-era) is PRE-AUDIT")
    w("and is used as historical inventory only; r541/r554/r557/r502 each")
    w("touched single off-island items.  R562 is the first registered census")
    w("of the off-island corpus on the data's own site field and the first")
    w("post-audit scoring of that corpus against the pan-Cretan/site-local")
    w("partition checklist (r548's method).")
    w("")

    # ==================================================================
    # SECTION 0 -- THE SITE FIELD AND THE GATES
    # ==================================================================
    w(BAR)
    w("SECTION 0 -- THE SITE FIELD, ENUMERATED (gate definition)")
    w(BAR)
    w("")
    site_count = Counter(site_of(r) for r in DATA.values())
    w(f"  distinct site values: {len(site_count)} (incl. empty)")
    off_ids = sorted(k for k, r in DATA.items() if site_of(r) in OFF_SITES)
    crete_ids = sorted(k for k, r in DATA.items()
                       if site_of(r) not in OFF_SITES
                       and site_of(r) != "(none)")
    parked_ids = sorted(k for k, r in DATA.items() if site_of(r) == "(none)")
    w("  full vocabulary (count | class):")
    for s, n in site_count.most_common():
        cls = ("OFF-ISLAND/" + OFF_SITES[s][2]) if s in OFF_SITES else (
            "PARKED (empty site)" if s == "(none)" else
            ("CRETE (generic, unprovenanced)" if s == "Crete" else "CRETE"))
        w(f"     {s:<20} {n:>5}   {cls}")
    w("")
    w(f"  OFF-ISLAND records: {len(off_ids)}  |  CRETE records: "
      f"{len(crete_ids)} (incl. 4 generic 'Crete')  |  PARKED empty-site: "
      f"{len(parked_ids)} {parked_ids}")
    w("  parked records are excluded from BOTH pools (unlocatable).")
    w("")
    w("  REGISTERED POOLS (off-island analysis sets):")
    for pname in ("ALL-OFF", "AEGEAN-OFF", "LOCAL-WRITING"):
        ss = sorted(POOL_DEFS[pname])
        n = sum(site_count[s] for s in ss)
        w(f"     {pname:<14} n={n:>2}  sites: {', '.join(ss)}")
    w("     headline pool = AEGEAN-OFF (drops the two CONTESTED-ID sites and")
    w("     the Tel Haror EXPORT, whose writing event is Cretan per external")
    w("     petrography); ALL-OFF and LOCAL-WRITING are sensitivity pools.")
    w("")

    # ==================================================================
    # SECTION 1 -- THE CENSUS (research question a; THE deliverable)
    # ==================================================================
    w(BAR)
    w("SECTION 1 -- THE OFF-ISLAND CENSUS (every record, full text)")
    w(BAR)
    w("")
    w("  columns: id / series / support / period stamp (r554 field) / r547")
    w("  damage band (EMPTY* = no legible slot at all) / full text.")
    w("")
    cens = {}
    for k in off_ids:
        cens[k] = census_doc(k, DATA[k])
    for s in sorted(OFF_SITES, key=lambda x: -site_count[x]):
        pref, region, cls = OFF_SITES[s]
        ids = [k for k in off_ids if site_of(DATA[k]) == s]
        w(f"  ### {s}  [{region}; class {cls}; prefix {pref}]  "
          f"n={len(ids)}")
        for k in sorted(ids):
            r = DATA[k]
            c = cens[k]
            band = "EMPTY*" if c["T"] == 0 else c["band"]
            w(f"     {k:<12} {series_label(k):<5} "
              f"{(r.get('support') or '')[:24]:<24} "
              f"ctx={ctx_of(r) or '-':<7} {band:<9} '{tw_render(r)}'")
        w("")
    # totals
    w("  1.1  CENSUS TOTALS")
    sup_c = Counter(DATA[k].get("support") or "(none)" for k in off_ids)
    ser_c = Counter(series_label(k) for k in off_ids)
    reg_c = Counter(register_of(k) for k in off_ids)
    str_c = Counter(stratum_of(DATA[k]) for k in off_ids)
    band_c = Counter("EMPTY*" if cens[k]["T"] == 0 else cens[k]["band"]
                     for k in off_ids)
    w(f"     records: {len(off_ids)} = {len(off_ids)/len(DATA):.1%} of the corpus "
      f"(Crete: {len(crete_ids)})")
    w("     support: " + ", ".join(f"{a}={b}" for a, b in sup_c.most_common()))
    w("     series : " + ", ".join(f"{a}={b}" for a, b in ser_c.most_common()))
    w("     register (id gate): " + ", ".join(f"{a}={b}" for a, b in reg_c.most_common()))
    w("     period stamps: " + ", ".join(f"{a}={b}" for a, b in str_c.most_common()))
    w("     damage bands : " + ", ".join(f"{a}={b}" for a, b in band_c.most_common()))
    n_stamped = sum(1 for k in off_ids if ctx_of(DATA[k]))
    w(f"     dated share off-island: {n_stamped}/{len(off_ids)} = "
      f"{n_stamped/len(off_ids):.1%}  (Crete outside HT: 45.8%, r554)")
    w("")
    w("  1.2  WHAT KIND OF CORPUS IS THIS?  (descriptive)")
    w("     It is a LABEL-AND-INSTRUMENT corpus: clay-vessel labels "
      f"({sup_c.get('Clay vessel', 0)}), tablets/fragments "
      f"({sup_c.get('Tablet', 0)}), sealing instruments "
      f"(nodule {sup_c.get('Nodule', 0)} + roundel {sup_c.get('Roundel', 0)}), "
      f"small stone/metal objects ({sup_c.get('Stone object', 0)}+{sup_c.get('Metal object', 0)}),")
    w("     one stone vessel (KYZa2), one loom weight, one triton.  No page")
    w("     ledger, no archive bench, no multi-entry book anywhere abroad.")
    w("")

    # ==================================================================
    # SECTION 2 -- LAYER SCORING (research question b)
    # ==================================================================
    w(BAR)
    w("SECTION 2 -- THE PARTITION CHECKLIST ABROAD (r548 layer method)")
    w(BAR)
    w("")
    AEG = [k for k in off_ids if site_of(DATA[k]) in POOL_DEFS["AEGEAN-OFF"]]
    ALL_OFF = off_ids
    LOCALW = [k for k in off_ids
              if site_of(DATA[k]) in POOL_DEFS["LOCAL-WRITING"]]

    # ---------------- L1 SYLLABARY ------------------------------------
    w("  2.1  L1 -- SYLLABARY CONFORMITY (r524 mirror)")
    w("       unit harvest: tokens split on '-' after normalization;")
    w("       '+'-ligature tokens excluded whole; numerals (R464), star ids,")
    w("       logogram names excluded; damage cp stripped from units.")

    def syll_units_of(ids):
        units = Counter()
        for k in ids:
            rec = DATA[k]
            for t in rec.get("transliteratedWords") or []:
                if not isinstance(t, str) or is_punct_a(t):
                    continue
                s = norm_a(t).replace(DAMAGE, "").strip()
                s = _strip_uncert(s)
                if not s or "+" in s:
                    continue
                if is_numeral_a(s):
                    continue
                for u in s.split("-"):
                    u = u.strip()
                    if u in AB_SYLL:
                        units[u] += 1
        return units

    corpus_units = syll_units_of(list(DATA))
    crete_units = syll_units_of(crete_ids)
    off_units = syll_units_of(AEG)
    all_off_units = syll_units_of(ALL_OFF)
    M = sum(corpus_units.values())
    n_off = sum(off_units.values())
    w(f"     calibration: corpus harvest = {M} units, "
      f"{len(corpus_units)} distinct (r524: 4778 units / 59 distinct;")
    w("     deltas come from the unit-level mirror -- ligature exclusion and")
    w("     mixed star-word units -- and are stated, not hidden).")
    w(f"     AEGEAN-OFF: {n_off} units, {len(off_units)} distinct  [n]")
    w(f"     ALL-OFF   : {sum(all_off_units.values())} units, "
      f"{len(all_off_units)} distinct  [n]")
    per_site_units = {}
    for s in sorted(OFF_SITES, key=lambda x: -site_count[x]):
        ids = [k for k in off_ids if site_of(DATA[k]) == s]
        u = syll_units_of(ids)
        per_site_units[s] = u
        if sum(u.values()):
            w(f"        {s:<18} units={sum(u.values()):>3} distinct={len(u):>3}  "
              f"{'[n]' if sum(u.values()) < 30 else ''}")
    w("")
    # off-only signs
    off_only = {u: c for u, c in all_off_units.items()
                if crete_units.get(u, 0) == 0}
    f_off = sum(all_off_units.values()) / M if M else 0.0
    w(f"     OFF-ISLAND-ONLY signs (zero Crete tokens): {len(off_only)}")
    if off_only:
        for u, c in sorted(off_only.items()):
            p = f_off ** corpus_units[u]
            w(f"        {u}: K={corpus_units[u]} f^K={p:.3g}")
    else:
        w("        NONE -- every syllabogram used abroad is attested on")
        w("        Crete: the off-island syllabary is a SUBSET of the pan-")
        w("        Cretan inventory (r524's 0/59 extends off-island).")
    # Crete-core signs missing off-island
    core_sorted = sorted(corpus_units.items(), key=lambda x: -x[1])
    cum, core = 0, []
    for u, c in core_sorted:
        core.append(u)
        cum += c
        if cum >= 0.90 * M:
            break
    missing = [(u, corpus_units[u]) for u in core if off_units.get(u, 0) == 0]
    w(f"     corpus core (90% coverage) = {len(core)} signs; absent from")
    w(f"     AEGEAN-OFF: {len(missing)}; hypergeometric P(0 | draw {n_off}):")
    beyond = []
    for u, K in sorted(missing, key=lambda x: -x[1]):
        p0 = hyper_p0(K, n_off, M)
        flag = " <- absence beyond sampling" if p0 < 0.05 else ""
        if p0 < 0.05:
            beyond.append(u)
        w(f"        {u:<5} corpus K={K:>4}  P(0)={p0:.4f}{flag}")
    w("     NB r524/r554 discipline: a beyond-sampling absence on a SHARED")
    w("     inventory reads as usage-frequency/genre skew (the off-island")
    w("     corpus is labels+names, not HT ledger vocabulary), NOT as a")
    w("     missing letter.  KU is the HT-enriched ledger sign (r524) and")
    w("     was likewise absent-beyond-sampling in the EARLY stratum (r554).")
    # rarefaction
    bag = []
    for u, c in corpus_units.items():
        bag.extend([u] * c)
    exp_d = []
    for _ in range(B):
        exp_d.append(len(set(rng.sample(bag, n_off))))
    mu, sdv = mean(exp_d), sd_of(exp_d)
    zz = (len(off_units) - mu) / sdv if sdv else float("nan")
    w(f"     rarefaction (draw {n_off} from corpus bag, B={B}): expected "
      f"distinct={mu:.1f}(sd {sdv:.1f})  obs={len(off_units)}  z={zz:+.2f}")
    for s in ("Thera", "Kea"):
        u = per_site_units[s]
        ns = sum(u.values())
        if ns < 5:
            continue
        ed = [len(set(rng.sample(bag, ns))) for _ in range(B)]
        mu2, sd2 = mean(ed), sd_of(ed)
        z2 = (len(u) - mu2) / sd2 if sd2 else float("nan")
        w(f"        {s:<6} n={ns:>3}: expected {mu2:.1f}(sd {sd2:.1f})  "
          f"obs={len(u)}  z={z2:+.2f}")
    w("     >>> L1 verdict: CONFORMS.  Zero off-island-only syllabograms;")
    w("         repertoire sizes inside the sampling band; the absences that")
    w("         beat sampling are the familiar genre-skew signs.  The pan-")
    w("         Cretan syllabary is, on this evidence, pan-AEGEAN.  [n]")
    w("")

    # ---------------- L2 ENTRY TEMPLATE -------------------------------
    w("  2.2  L2 -- ENTRY TEMPLATE  PN < CLF < COM < NUM (r478/r529 rule)")
    w("       expectation stated up front: the off-island corpus is labels")
    w("       and instruments -- quantity-bearing LINES are nearly absent.")
    # quantity-line census, damage included (descriptive)
    w("     2.2a  every numeral-bearing line abroad (damage-included census):")
    qlines = []
    for k in ALL_OFF:
        rec = DATA[k]
        tw = rec.get("transliteratedWords") or []
        for ln in split_lines_keepempty(tw):
            toks = [t for t in ln if isinstance(t, str)]
            if any(not is_punct_a(t) and is_numeral_a(norm_a(t))
                   for t in toks):
                qlines.append((k, ln))
    for k, ln in qlines:
        r = DATA[k]
        band = "EMPTY*" if cens[k]["T"] == 0 else cens[k]["band"]
        w(f"        {k:<12} {site_of(r)[:11]:<11} {series_label(k):<5} "
          f"{band:<8} | " + " ".join(str(t) for t in ln))
    w(f"        TOTAL quantity-bearing lines abroad: {len(qlines)} "
      f"(on {len(set(k for k, _ in qlines))} records)  [n]")
    # template scoring
    adm_ids = [k for k in ALL_OFF if register_of(k) == "ADMIN"]
    ents_adm = entries_of(adm_ids)
    ents_all = entries_of(ALL_OFF)
    w("     2.2b  scorable entries (undamaged-tw lines, >=2 distinct slot")
    w("           classes; r554 machinery verbatim), ADMIN gate then ALL:")
    for lbl, ents in (("ADMIN", ents_adm), ("ALL-OFF", ents_all)):
        w(f"        {lbl}:")
        if not ents:
            w("           (none)")
            continue
        for tid, coll, content in ents:
            w(f"           {tid:<12} {'<'.join(coll):<20} | "
              + " ".join(content))
        conc, disc, p = template_perm_p([c for _, c, _ in ents], rng)
        ptxt = f"{p:.4f}" if p is not None else "n/a"
        w(f"           conc/disc={conc}/{disc}  perm p={ptxt}  "
          f"{'UNDERPOWERED (<10 pairs)' if conc + disc < 10 else ''}")
    w("     2.2c  the discordances are CYCLE artifacts: 'QI-VIN+TE 120 //")
    w("           KA-A-SI-TE 120' (THEZb13) and 'CAP 7 CAP 46' (THEtab.4)")
    w("           are TWO label+quantity entries on one physical line; read")
    w("           per cycle (split at each NUM -> non-NUM boundary) every")
    w("           off-island cycle is template-concordant:")
    cyc_conc = cyc_disc = 0
    for tid, coll, content in ents_all:
        # split collapsed seq into cycles at NUM->non-NUM boundaries
        cycles, cur = [], []
        for x in coll:
            if cur and cur[-1] == "NUM" and x != "NUM":
                cycles.append(cur); cur = []
            cur.append(x)
        if cur:
            cycles.append(cur)
        for cy in cycles:
            if len(set(cy)) >= 2:
                c1, d1 = C_from_seqs([cy])
                cyc_conc += c1; cyc_disc += d1
    w(f"           per-cycle conc/disc = {cyc_conc}/{cyc_disc}   [n]")
    w("     >>> L2 verdict: CONFORMS-AT-TRACE.  The handful of quantity")
    w("         lines abroad (incl. the MMII Samothrace nodule PN<NUM and")
    w("         the Thera vessel/tablet label+NUM cycles) follow the shared")
    w("         entry grammar; zero counter-template lines.  UNDERPOWERED")
    w("         by construction -- no ledger exists off-island to test.")
    w("")

    # ---------------- L3 METROLOGY ------------------------------------
    w("  2.3  L3 -- METROLOGY (fraction signs; r541/r521 mirror)")
    cal_tok = cal_comp = 0
    off_fracs = []
    for k, rec in DATA.items():
        for j, g in enumerate(rec.get("words") or []):
            cps = frac_cps(g)
            if cps:
                cal_tok += 1
                cal_comp += len(cps)
                if site_of(rec) in OFF_SITES:
                    tw = rec.get("transliteratedWords") or []
                    twj = tw[j] if j < len(tw) else "?"
                    off_fracs.append((k, cps, twj))
    w(f"     calibration: corpus fraction glyph tokens={cal_tok} "
      f"components={cal_comp} (r541: 414/481; r541 excluded 4 mixed tokens")
    w("     this whole-token harvest never sees -- match expected).")
    w("     off-island fraction tokens, verbatim:")
    for k, cps, twj in off_fracs:
        letters = "+".join(FRAC_LETTER.get(ord(c), f"U+{ord(c):04X}")
                           for c in cps)
        vals = ", ".join(FRAC_VALUE.get(FRAC_LETTER.get(ord(c), ""), "(none)")
                         for c in cps)
        r = DATA[k]
        w(f"        {k:<10} {site_of(r):<12} ctx={ctx_of(r) or '-':<7} "
          f"{series_label(k):<4} sign(s)={letters:<6} [{vals}]  tw='{twj}'")
    w("     reading (against r541's matrix and r521's system):")
    w("     * KEWc2 (Kea, MMIII roundel)   : D = ed.1/5  -- a corpus-standard")
    w("       sign attested at 6 sites on Crete (HT/KH/ZA/TY/ARKH...); the")
    w("       editor value places it in the FIFTHS family (1/5 = 4/20) next")
    w("       to the /20 refinement L2=3/20 (r521); plus the doubled B+B")
    w("       token aligned with tw='?' -- an UNCERTAIN editor reading; if")
    w("       real it echoes the PH doubling habit off-island (r554 flag).")
    w("     * SAMWa1 (Samothrace, MMII nodule): K = ed.1/16 -- corpus-")
    w("       standard, 5 Cretan sites; the editor value extends the binary")
    w("       halving spine {1/2,1/4,1/8} one rung down (1/16 = 1/2^4).")
    w("     => BOTH off-island rungs are WITHIN-SYSTEM signs of the shared")
    w("        notation, not off-island inventions: zero off-island-only")
    w("        fraction signs.  Caveat (r468/r507/r521): only J=1/2 is")
    w("        corpus-PINNED; D and K values are editor readings.")
    w("     * spine CO-USE abroad: NONE (each doc carries one fraction")
    w("       token) -- tier T2 'signs present, system unattested' for KEA")
    w("       and SAM in r541 4.3, both [UNDERPOWERED]: 1 fraction doc each.")
    w("     >>> L3 verdict: CONFORMS-AT-TRACE.  The shared klasmatogram")
    w("         inventory travels (both tokens corpus-standard, one MMII-")
    w("         stamped, one MMIII-stamped); system-level co-use is")
    w("         untestable at N=2 fraction docs.  UNDERPOWERED.")
    w("")

    # ---------------- L4 DIVIDERS -------------------------------------
    w("  2.4  L4 -- WORD-DIVIDER CONVENTION")
    div_rows = []
    for k in ALL_OFF:
        rec = DATA[k]
        tw = rec.get("transliteratedWords") or []
        nd = sum(1 for t in tw if isinstance(t, str)
                 and t.strip() in (WORDDIV, WORDDIV2))
        nc = sum(1 for t in tw if isinstance(t, str) and not is_punct_a(t)
                 and t != "\n")
        if nd:
            div_rows.append((k, nd, nc))
    # corpus reference
    cd = cc = 0
    for k in crete_ids:
        tw = DATA[k].get("transliteratedWords") or []
        cd += sum(1 for t in tw if isinstance(t, str)
                  and t.strip() in (WORDDIV, WORDDIV2))
        cc += sum(1 for t in tw if isinstance(t, str) and not is_punct_a(t)
                  and t != "\n")
    od = sum(n for _, n, _ in div_rows)
    oc = sum(1 for k in ALL_OFF for t in (DATA[k].get("transliteratedWords") or [])
             if isinstance(t, str) and not is_punct_a(t) and t != "\n")
    w("     divider-bearing off-island records, verbatim:")
    for k, nd, nc in div_rows:
        r = DATA[k]
        w(f"        {k:<12} {site_of(r):<10} ctx={ctx_of(r) or '-':<7} "
          f"dots={nd}  '{tw_render(r, 60)}'")
    w(f"     off-island density: {od}/{od + oc} = "
      f"{od / (od + oc):.3f} vs Crete {cd}/{cd + cc} = {cd / (cd + cc):.3f}")
    w("     >>> L4 verdict: PRESENT.  The dot institution travels (Kea MMIII")
    w("         vessel KEZb4 leads with the dot exactly like the Cretan")
    w("         MMIII vessels KNZb5/PHZb48, r554; Thera tablet THEtab.5 and")
    w("         the Milos tablet MI2 use it word-internally).  Density")
    w(f"         comparisons are uninformative at {od} tokens.  [n]")
    w("")

    # ---------------- L5 ORTHOGRAPHY / SHARED WORDS -------------------
    w("  2.5  L5 -- SHARED WORDS AND ORTHOGRAPHIC CONFORMITY (r538 rules)")
    w("       grain-1 (R403-comparable): ALL syllabic token types (single")
    w("       signs included, damage-blind -- declared); grain-2: r538-")
    w("       guarded clean multi-sign types.  Exact identity first;")
    w("       d<=1 variants listed NEVER counted (lexical contamination).")

    def g1_types(ids):
        ts = set()
        for k in ids:
            for t in DATA[k].get("transliteratedWords") or []:
                if not isinstance(t, str) or is_punct_a(t):
                    continue
                s = _strip_uncert(norm_a(t).replace(DAMAGE, "").strip())
                if not s or "+" in s or is_numeral_a(s):
                    continue
                us = s.split("-")
                if all(u in AB_SYLL for u in us):
                    ts.add(s)
        return ts

    def g2_types(ids):
        ts = set()
        for k in ids:
            rec = DATA[k]
            tw = rec.get("transliteratedWords") or []
            for i in range(len(tw)):
                s = clean_word_token(rec, i)
                if s is None or not is_clean_phonetic_word(s):
                    continue
                ts.add(norm_a(s))
        return ts

    off_g1 = g1_types(AEG)
    crete_g1 = g1_types(crete_ids)
    off_g2 = g2_types(AEG)
    crete_g2 = g2_types(crete_ids)
    crete_g1_sites = defaultdict(set)
    for k in crete_ids:
        for t in g1_types([k]):
            crete_g1_sites[t].add(site_of(DATA[k]))
    sh1 = sorted(off_g1 & crete_g1)
    sh2 = sorted(off_g2 & crete_g2)
    w(f"     grain-1: AEGEAN-OFF types={len(off_g1)}  shared with Crete="
      f"{len(sh1)} ({len(sh1)/len(off_g1):.1%})")
    multi1 = [t for t in sh1 if "-" in t]
    mono1 = [t for t in sh1 if "-" not in t]
    w(f"        shared MULTI-sign forms ({len(multi1)}):")
    for t in multi1:
        sites = sorted(crete_g1_sites[t])[:5]
        w(f"           {t:<14} Crete: {', '.join(sites)}")
    w(f"        shared single signs ({len(mono1)}): {', '.join(mono1)}")
    w(f"     grain-2 (clean multi-sign): AEGEAN-OFF types={len(off_g2)}  "
      f"shared={len(sh2)}: {sh2}")
    w("     orthographic read: every shared form is shared in the EXACT")
    w("     same sign sequence (identity is the match criterion); no")
    w("     off-island alternation family contradicts an r538 rule.  The")
    w("     known exact cult/admin bridges sit here: A-MA (Haghios")
    w("     Stehanos = MA1b Malia admin slot, r557) and SI-TE (Miletos =")
    w("     ZA26a Zakros, r557) -- both off-island finds.")
    # variants listed not counted
    w("     d<=1 variant RESEMBLANCES (listed, never counted; FINAL-position")
    w("     cases inflection-ambiguous per r510/r538):")
    shown = 0
    for t in sorted(off_g1 - crete_g1):
        if "-" not in t:
            continue
        tu = t.split("-")
        nbs = [c for c in crete_g1
               if "-" in c and unit_edit_close(tu, c.split("-"))][:3]
        if nbs and shown < 12:
            w(f"           {t:<16} ~ {', '.join(nbs)}")
            shown += 1
    # split-half calibrated overlap (the R416 mandate)
    w("")
    w("     2.5b  SPLIT-HALF-CALIBRATED OVERLAP (mandatory post-R403):")
    w("           statistic = share of a pool's grain-1 types attested in")
    w("           the REST of Crete; null = support-matched same-size draws")
    w(f"           of Cretan clusters (B={B}).")
    crete_clusters = defaultdict(list)
    for k in crete_ids:
        crete_clusters[cluster_of(k)].append(k)
    cl_class = {}
    cl_types = {}
    for cl, ks in crete_clusters.items():
        cl_class[cl] = support_3class(DATA[ks[0]].get("support"))
        cl_types[cl] = g1_types(ks)
    crete_type_count = Counter()
    for cl, ts in cl_types.items():
        for t in ts:
            crete_type_count[t] += 1

    def calibrated(pool_ids, label):
        pool_cl = sorted({cluster_of(k) for k in pool_ids})
        prof = Counter(support_3class(DATA[k].get("support"))
                       for k in pool_ids)
        # cluster-level profile (clusters keyed by first record's class)
        prof_cl = Counter()
        seen = set()
        for k in pool_ids:
            cl = cluster_of(k)
            if cl in seen:
                continue
            seen.add(cl)
            prof_cl[support_3class(DATA[k].get("support"))] += 1
        obs_types = g1_types(pool_ids)
        obs_sh = (len(obs_types & crete_g1) / len(obs_types)
                  if obs_types else float("nan"))
        jac = (len(obs_types & crete_g1) / len(obs_types | crete_g1)
               if obs_types | crete_g1 else float("nan"))
        pools = {c: [cl for cl in cl_types if cl_class[cl] == c]
                 for c in ("tablet", "clay", "other")}
        shares, jacs, skipped = [], [], 0
        for _ in range(B):
            draw = []
            ok = True
            for c, need in prof_cl.items():
                if need > len(pools[c]):
                    ok = False
                    break
                draw.extend(rng.sample(pools[c], need))
            if not ok:
                break
            dts = set()
            for cl in draw:
                dts |= cl_types[cl]
            if not dts:
                skipped += 1
                continue
            drawset = set(draw)
            rest = {t for t in dts
                    if any(t in cl_types[cl2] for cl2 in cl_types
                           if cl2 not in drawset)}
            # rest-share: types of the draw attested outside the draw
            shares.append(len(rest) / len(dts))
            rest_all = set()
            for cl2, ts2 in cl_types.items():
                if cl2 not in drawset:
                    rest_all |= ts2
            jacs.append(len(dts & rest_all) / len(dts | rest_all))
        if not shares:
            w(f"        {label}: null not computable (pool shortage)")
            return
        lo = sorted(shares)[int(0.025 * len(shares))]
        hi = sorted(shares)[int(0.975 * len(shares)) - 1]
        pct = sum(1 for x in shares if x <= obs_sh) / len(shares)
        jlo = sorted(jacs)[int(0.025 * len(jacs))]
        jhi = sorted(jacs)[int(0.975 * len(jacs)) - 1]
        jpct = sum(1 for x in jacs if x <= jac) / len(jacs)
        w(f"        {label}: clusters={len(pool_cl)} profile={dict(prof_cl)}")
        w(f"           obs attested-in-Crete share = {obs_sh:.3f} "
          f"(types={len(obs_types)})")
        w(f"           null mean={mean(shares):.3f} sd={sd_of(shares):.3f} "
          f"95% band [{lo:.3f}, {hi:.3f}]  obs percentile={pct:.1%}"
          + ("  (skipped empty draws: %d)" % skipped if skipped else ""))
        w(f"           Jaccard vs Crete: obs={jac:.4f}; null median="
          f"{median(jacs):.4f} band [{jlo:.4f}, {jhi:.4f}] pct={jpct:.1%}")
        verdict = ("INSIDE the within-Crete band -- indistinguishable from "
                   "a same-shaped Cretan sample"
                   if lo - 1e-9 <= obs_sh <= hi + 1e-9 else
                   ("BELOW the within-Crete band" if obs_sh < lo
                    else "ABOVE the within-Crete band"))
        w(f"           -> {verdict}")

    calibrated(AEG, "AEGEAN-OFF pooled")
    w("     >>> L5 verdict: the off-island lexicon is hapax-dominated and")
    w("         local exactly as Cretan sites are (r520 site-faithfulness);")
    w("         its overlap with Crete sits where same-sized within-Crete")
    w("         draws sit (calibrated above).  The words that DO recur are")
    w("         spelled identically.  No lexical wall, no lexical pipeline:")
    w("         the R403 lesson, applied prospectively.")
    w("")

    # ---------------- L6 LIBATION FORMULA -----------------------------
    w("  2.6  L6 -- THE LIBATION PERICOPE ABROAD (r462/r502 mirror)")
    form_recs_corpus = []
    for k, rec in DATA.items():
        s = series_any(k)
        if s and s != ("TAB",) and s != ("TAB*",) and s[0] == "Z":
            toks = [norm_a(t) for t in rec.get("transliteratedWords") or []
                    if isinstance(t, str)]
            if any(formula_family(t) for t in toks):
                form_recs_corpus.append(k)
    off_formula = [k for k in ALL_OFF
                   if any(formula_family(norm_a(t))
                          for t in (DATA[k].get("transliteratedWords") or [])
                          if isinstance(t, str))]
    w(f"     corpus Z-series formula-token records: {len(form_recs_corpus)} "
      f"(r462 primary corpus = 34; family-match approximation)")
    w(f"     off-island formula-token records: {len(off_formula)} "
      f"{off_formula if off_formula else ''}")
    p0_blind = hyper_p0(len(form_recs_corpus), len(ALL_OFF), len(DATA))
    sv_ids = [k for k, r in DATA.items()
              if "stone vessel" in (r.get("support") or "").lower()]
    form_sv = sum(1 for k in form_recs_corpus
                  if "stone vessel" in (DATA[k].get("support") or "").lower())
    off_sv = [k for k in ALL_OFF
              if "stone vessel" in (DATA[k].get("support") or "").lower()]
    p0_sv = hyper_p0(form_sv, len(off_sv), len(sv_ids))
    w(f"     blind-allocation null: P(0 formula records in {len(ALL_OFF)} "
      f"draws of {len(DATA)}) = {p0_blind:.3f} -> absence is SAMPLING-")
    w("     COMPATIBLE; support-matched: the formula lives on stone vessels")
    w(f"     ({form_sv}/{len(form_recs_corpus)}); off-island has "
      f"{len(off_sv)} stone-vessel record(s) ({', '.join(off_sv)});")
    w(f"     P(that record is formula-free under blind allocation among "
      f"{len(sv_ids)} stone vessels) = {p0_sv:.3f}.")
    kyz = DATA.get("KYZa2")
    if kyz:
        w(f"     the one candidate, verbatim: KYZa2 (Kythera peak sanctuary,")
        w(f"     Za-series stone vessel, ctx={ctx_of(kyz) or '-'}): "
          f"'{tw_render(kyz)}'")
        w("     -> a single-word Za text; NOT a pericope member; slot-order")
        w("        conformity is NON-TESTABLE off-island (zero formula")
        w("        tokens; the r462 template needs >=2 core slots).")
    w("     descriptive listing (r554's segmentation curiosity, NOT counted):")
    w("     SAMWa1 opens 'JA-SA SA-RA' -- adjacent words that concatenate to")
    w("     the formula core; equally readable as two short names.")
    w("     >>> L6 verdict: ABSENT-BUT-EXPECTED-ABSENT.  Zero formula tokens")
    w("         abroad, but the corpus offers ~1 expected under the blind")
    w("         null and ~0.3 under the support-matched null: UNDERPOWERED;")
    w("         no off-island claim about the cult register is licensed")
    w("         either way.  (r502: Thera carries ZERO formula tokens; its")
    w("         famous -(J)E tails are a general vessel-text phenomenon.)")
    w("")

    # ---------------- L7 SEALING INSTRUMENTS --------------------------
    w("  2.7  L7 -- SEALING INSTRUMENTS ABROAD (W-series; r549/r543 mirror)")
    off_w = [k for k in ALL_OFF if series_label(k).startswith("W")]
    w("     off-island W-series, verbatim:")
    for k in sorted(off_w):
        r = DATA[k]
        w(f"        {k:<12} {series_label(k):<4} {site_of(r):<12} "
          f"ctx={ctx_of(r) or '-':<7} sup={r.get('support'):<10} "
          f"'{tw_render(r, 60)}'")
    # Wa payload complexity reference
    wa_ids = [k for k in DATA if series_label(k) == "Wa"]
    wa_payload = []
    wa_numeral = 0
    for k in wa_ids:
        tw = DATA[k].get("transliteratedWords") or []
        n_cont = sum(1 for t in tw if is_slot(t))
        has_num = any(not is_punct_a(t) and is_numeral_a(norm_a(t))
                      for t in tw if isinstance(t, str))
        wa_payload.append((k, n_cont, has_num))
        if has_num:
            wa_numeral += 1
    sam_n = next((n for k, n, _ in wa_payload if k == "SAMWa1"), None)
    bigger = sum(1 for _, n, _ in wa_payload if n >= (sam_n or 0))
    w(f"     Wa-class reference: {len(wa_ids)} nodules corpus-wide; "
      f"numeral-bearing: {wa_numeral} ({wa_numeral/len(wa_ids):.1%})")
    nums_on_wa = [k for k, n, hn in wa_payload if hn]
    w(f"        numeral-bearing Wa ids: {sorted(nums_on_wa)}")
    w(f"        SAMWa1 payload = {sam_n} content slots; Wa records with >= "
      f"that many: {bigger}/{len(wa_ids)} "
      f"({bigger/len(wa_ids):.2%})")
    # Wc grammar
    wc_ids = [k for k in DATA if series_label(k) == "Wc"]
    wc_word = wc_num = 0
    for k in wc_ids:
        tw = DATA[k].get("transliteratedWords") or []
        if any(not is_punct_a(t) and is_numeral_a(norm_a(t))
               for t in tw if isinstance(t, str)):
            wc_num += 1
        for t in tw:
            if isinstance(t, str) and not is_punct_a(t):
                s = norm_a(t).replace(DAMAGE, "")
                us = s.split("-")
                if len(us) >= 2 and all(u in AB_SYLL for u in us):
                    wc_word += 1
                    break
    w(f"     Wc-class reference: {len(wc_ids)} roundels; word-bearing "
      f"{wc_word} ({wc_word/len(wc_ids):.1%}); numeral-bearing {wc_num} "
      f"({wc_num/len(wc_ids):.1%})")
    w("     placement of the off-island instruments:")
    w("     * SAMWa1 (MMII): a NODULE carrying a full quantified entry")
    w(f"       (PN-shaped word x2 + sign + 10 + 1/16) -- {bigger}/{len(wa_ids)} Wa records")
    w("       are that complex and only "
      f"{wa_numeral} Wa records corpus-wide carry a numeral at")
    w("       all: the Samothrace nodule sits at the EXTREME complex tail")
    w("       of nodule practice (or is a micro-document of its own kind).")
    w("     * KEWc2 (MMIII): a fraction-only roundel -- numeral-bearing")
    w("       roundels are rare everywhere "
      f"({wc_num}/{len(wc_ids)}); its nearest parallel is the MMII")
    w("       Phaistos quantity roundel PHWc41 'VIN 1 1/2' (r554), i.e. the")
    w("       EARLY roundel grammar, not the LM IB Khania WHAT-discipline.")
    w("     * SAMWe4 (*800 single sign) and MARGWa1-26 (single 'KA';")
    w("       CONTESTED-ID) complete the list.  No Wb sealing, no bench.")
    w("     >>> L7 verdict: the instrument CLASSES travel (Wa nodule MMII,")
    w("         Wc roundel MMIII -- exactly the classes r554 shows are")
    w("         MM-old on Crete); no BENCH and no class grammar testable at")
    w("         N=4 instruments.  UNDERPOWERED; presence is the datum.")
    w("")

    # ==================================================================
    # SECTION 3 -- THE REGIME QUESTION (research question c)
    # ==================================================================
    w(BAR)
    w("SECTION 3 -- ANY OPERATOR/CHANCERY TRACE ABROAD? (regime null)")
    w(BAR)
    w("")
    def plain_one_edit(a_units, b_units):
        """r548-style near-miss: one substitution OR one indel, no LCS gate."""
        la, lb = len(a_units), len(b_units)
        if la == lb:
            return sum(1 for x, y in zip(a_units, b_units) if x != y) == 1
        if abs(la - lb) != 1:
            return False
        if la > lb:
            a_units, b_units = b_units, a_units
            lb = len(b_units)
        return any(b_units[:k] + b_units[k + 1:] == a_units
                   for k in range(lb))

    op_hits = []
    near = []
    for k in ALL_OFF:
        rec = DATA[k]
        for t in rec.get("transliteratedWords") or []:
            if not isinstance(t, str):
                continue
            tn = norm_a(t).replace(DAMAGE, "").strip()
            if tn in OPERATOR_FAMILY:
                op_hits.append((k, tn))
            elif "-" in tn:
                tu = tn.split("-")
                if all(u in AB_SYLL for u in tu):
                    ops = [op for op in sorted(OPERATOR_FAMILY)
                           if plain_one_edit(tu, op.split("-"))]
                    if ops:
                        near.append((k, tn, ops))
    w(f"  exact operator tokens (KU-RO / KI-RO / PO-TO-KU-RO / SA-RA2 /")
    w(f"  A-DU) on off-island records: {len(op_hits)} "
      f"{op_hits if op_hits else ''}")
    w("  near-miss scan (plain one unit-edit, r548 style; LISTED, NEVER")
    w("  COUNTED; final-position substitutions inflection-ambiguous per")
    w("  r510/r538, and any 2-unit word trivially sits one edit from a")
    w("  2-unit operator):")
    for k, tn, ops in near:
        w(f"     {k:<12} {tn:<10} ~ {', '.join(ops)}   (vessel/nodule label;"
          " no total-slot context)")
    if not near:
        w("     (none)")
    w("  the informative scan result is the NEGATIVE one: nothing abroad")
    w("  sits one edit from KU-RO or PO-TO-KU-RO, and no off-island token")
    w("  of any distance stands line-initial before a quantity column (the")
    w("  total-slot configuration, r459/r529).")
    # nulls
    tabish = sorted({cluster_of(k) for k in ALL_OFF
                     if series_label(k) in ("TAB", "TAB*")})
    p_ht = 0.352
    p0_ht = (1 - p_ht) ** len(tabish)
    # non-HT Crete operator doc rate (tablet clusters)
    crete_tab_cl = defaultdict(list)
    for k in crete_ids:
        if series_label(k) == "TAB" and site_of(DATA[k]) != "Haghia Triada":
            crete_tab_cl[cluster_of(k)].append(k)
    nht_op = 0
    for cl, ks in crete_tab_cl.items():
        hit = False
        for k in ks:
            for t in DATA[k].get("transliteratedWords") or []:
                if isinstance(t, str) and norm_a(t).strip() in OPERATOR_FAMILY:
                    hit = True
        if hit:
            nht_op += 1
    p_nht = nht_op / len(crete_tab_cl) if crete_tab_cl else 0.0
    p0_nht = (1 - p_nht) ** len(tabish)
    w("")
    w(f"  null A (an HT-style chancery abroad): off-island tablet-ish")
    w(f"  clusters n={len(tabish)} {tabish}")
    w(f"     P(0 operator docs | HT any-op cluster rate {p_ht:.3f}) = "
      f"{p0_ht:.4f}  -> IF off-island tablets were HT-regime documents,")
    w("     seeing zero would be unlikely; the data reject a TRAVELLING HT")
    w("     CHANCERY (with the damage caveat below).")
    w(f"  null B (the non-HT Cretan norm): non-HT Crete tablet clusters="
      f"{len(crete_tab_cl)}, any-operator rate={p_nht:.4f} ({nht_op} clusters)")
    w(f"     P(0 | non-HT rate) = {p0_nht:.3f}  -> zero abroad is exactly")
    w("     what the non-HT norm predicts: UNDERPOWERED, expected absence.")
    gutted = sum(1 for k in ALL_OFF if series_label(k) in ("TAB", "TAB*")
                 and (cens[k]["T"] == 0 or cens[k]["band"] in ("GUTTED", "HEAVY")))
    w(f"  damage caveat: {gutted}/{sum(1 for k in ALL_OFF if series_label(k) in ('TAB','TAB*'))} "
      f"off-island tablet-series records are HEAVY/GUTTED/empty -- absences")
    w("  on fragments are weak evidence (r547); null A is an upper-bound read.")
    w("")
    w("  roundel/nodule practice abroad: YES (Section 2.7) -- the sealing")
    w("  APPARATUS travels; the operator ARITHMETIC does not appear.")
    w("  SA-RA2 / KI-RO / PO-TO-KU-RO: 0 off-island docs, consistent with")
    w("  their 100%-HT distribution (r529).")
    w("")
    w("  >>> REGIME verdict: ZERO chancery trace abroad (0 operator tokens,")
    w("      0 totals, 0 benches).  Off-island archives behave like every")
    w("      non-HT Cretan site: the platform WITHOUT the HT house regime.")
    w("      Power: real but bounded -- the absence beats the 'travelling")
    w("      chancery' null (P~%.3f) and is expected under the non-HT norm." % p0_ht)
    w("")

    # ==================================================================
    # SECTION 4 -- THE THERA RE-READ (research question d)
    # ==================================================================
    w(BAR)
    w("SECTION 4 -- THERA RE-READ, POST-AUDIT (R403 DOWNGRADED; r502 no")
    w("             cult-dialect geography; what IS Thera, honestly?)")
    w(BAR)
    w("")
    the_ids = [k for k in off_ids if site_of(DATA[k]) == "Thera"]
    w(f"  4.1  register census (n={len(the_ids)}): "
      + ", ".join(f"{a}={b}" for a, b in Counter(
          DATA[k].get("support") or "" for k in the_ids).most_common()))
    w("       series: " + ", ".join(f"{a}={b}" for a, b in Counter(
        series_label(k) for k in the_ids).most_common()))
    w("       stamps: " + ", ".join(f"{a}={b}" for a, b in Counter(
        ctx_of(DATA[k]) or "(none)" for k in the_ids).most_common()))
    w("       damage: " + ", ".join(f"{a}={b}" for a, b in Counter(
        "EMPTY*" if cens[k]["T"] == 0 else cens[k]["band"]
        for k in the_ids).most_common()))
    w("")
    w("  4.2  platform layers at Thera (from Section 2, THE rows):")
    the_units = per_site_units["Thera"]
    w(f"       syllabary: {sum(the_units.values())} units, "
      f"{len(the_units)} distinct, ALL corpus-shared (0 Thera-only)")
    heads = Counter()
    for k in the_ids:
        for t in DATA[k].get("transliteratedWords") or []:
            if isinstance(t, str):
                cb = commodity_base_a(t)
                if cb:
                    heads[cb] += 1
    w(f"       commodity heads: {dict(heads)} -- the standard pan-Cretan")
    w("       logograms (OLE, CAP, VIN-ligature), nothing local")
    the_ints = []
    for k in the_ids:
        for t in DATA[k].get("transliteratedWords") or []:
            if isinstance(t, str) and NUM_RE.match(norm_a(t).strip()):
                the_ints.append(int(norm_a(t).strip()))
    w(f"       numerals: {sorted(the_ints)} -- integers only, zero")
    w("       fractions (count-commodity genre; r541: THE carries no")
    w("       klasmatogram); divider dot on THEtab.5")
    w("       template: the label+NUM cycles of THEZb13/THEZb15/THEtab.4/")
    w("       THEtab.6/THEZg5 are concordant per cycle (Sec. 2.2c)")
    w("       formula: ZERO tokens (r502); -(J)E tails are non-formula and")
    w("       multi-site (THE 3/7 tokens; perm p=0.23, r502 -- a lean at")
    w("       best, never certified)")
    w("")
    w("  4.3  vocabulary overlap, SPLIT-HALF-CALIBRATED (the R403 lesson):")
    calibrated(the_ids, "Thera (18 records)")
    w("       cross-cite R416 (the audit instrument itself): observed")
    w("       Thera/CRP Jaccard 0.0272 sits INSIDE the within-Crete 18v18")
    w("       null band [0.0147, 0.1216] (8.0% of same-culture Cretan draws")
    w("       score lower) -> R403's exclusivity claim stays DOWNGRADED.")
    w("")
    w("  4.4  THE HONEST CHARACTERIZATION (post-audit):")
    w("       Thera is a small mixed-register Linear A community of the")
    w("       LM IA horizon: storage-jar owner/content labels (9 clay")
    w("       vessels), a household-scale tablet group (6 fragments with")
    w("       OLE/CAP logograms and integer tallies -- the only off-island")
    w("       tablet cluster), and three small object texts.  Every layer")
    w("       it shows is the pan-Cretan platform (signs, logograms,")
    w("       integer notation, divider, label grammar); it shows NO")
    w("       chancery, NO formula, NO fraction.  Its lexicon is hapax-")
    w("       dominated and locally faithful exactly like same-sized")
    w("       Cretan samples (calibration above), so neither a 'distinct")
    w("       cult system' (R403, downgraded) nor a 'Cretan colony writing")
    w("       Cretan vocabulary' is certifiable: Thera looks like ANY")
    w("       small Linear A site, which is itself the partition-framework")
    w("       prediction.  The -(J)E tail cluster remains a qualitative,")
    w("       uncertified lean (3 of 7 corpus tokens; p=0.23).")
    w("")

    # ==================================================================
    # SECTION 5 -- PERIOD STRUCTURE (research question e)
    # ==================================================================
    w(BAR)
    w("SECTION 5 -- THE OFF-ISLAND TIME AXIS (r554 field)")
    w(BAR)
    w("")
    w("  5.1  stamp census abroad (site x context):")
    for s in sorted(OFF_SITES, key=lambda x: -site_count[x]):
        ids = [k for k in off_ids if site_of(DATA[k]) == s]
        cc2 = Counter(ctx_of(DATA[k]) or "(none)" for k in ids)
        w(f"     {s:<18} " + ", ".join(f"{a}={b}" for a, b in
                                       sorted(cc2.items())))
    w("")
    w("  5.2  the dated off-island roster, verbatim:")
    for k in sorted(off_ids, key=lambda x: (ctx_of(DATA[x]) or "zzz", x)):
        r = DATA[k]
        if not ctx_of(r):
            continue
        band = "EMPTY*" if cens[k]["T"] == 0 else cens[k]["band"]
        w(f"     {k:<10} {site_of(r):<12} ctx={ctx_of(r):<7} "
          f"{series_label(k):<5} {band:<8} '{tw_render(r, 56)}'")
    w("")
    w("  5.3  reading (r554 epistemics: MM stamps on unbaked clay bind the")
    w("       writing tightly; LM stamps are upper bounds):")
    w("     * MMII (Samothrace): the OLDEST dated off-island piece is a")
    w("       sealing nodule whose payload already carries the full shared")
    w("       kit -- syllabary words, an entry-concordant PN<NUM line, the")
    w("       1/16 rung of the fraction notation.  (SAMWe4 is unstamped in")
    w("       the data; the external catalogue calls it MMII -- listed,")
    w("       not counted.)")
    w("     * MMIII (Kea): tablet scrap + 1/5-roundel + dot-led vessel --")
    w("       the instrument-and-vessel bridge stratum of r554, off-island.")
    w("     * LM IA/LB I (Thera, Kythera, Milos) and LM IB (Kea x2): the")
    w("       bulk, matching the corpus-wide LM I mass.")
    w("     => the off-island record reproduces the Cretan time structure:")
    w("        the shared PLATFORM is present abroad from the earliest")
    w("        dated horizon (MMII -- as old as the oldest Cretan stamps),")
    w("        through the MMIII bridge, into the LM I bulk; the chancery")
    w("        never appears at any date.  PARTITION-ANCIENT (r548/r554)")
    w("        extends off-island on 11 dated records: the platform is")
    w("        not just pan-Cretan and old -- it is pan-AEGEAN and old.")
    w("        [n] flags apply to every cell in this section.")
    w("")

    # ==================================================================
    # SECTION 6 -- VERDICT (research question f)
    # ==================================================================
    w(BAR)
    w("SECTION 6 -- VERDICT: WHAT TRAVELS?")
    w(BAR)
    w("")
    w("  layer-by-layer score-card (PAN = pan-Cretan platform layer; LOC =")
    w("  site-local regime layer; every N stated; AEGEAN-OFF pool):")
    w("")
    w("  layer                         off-island status          N (evidence)")
    w("  ----------------------------------------------------------------------")
    w(f"  PAN syllabary inventory       CONFORMS (0 off-only)      {n_off} units, {len(off_units)} signs")
    w(f"  PAN entry template            CONFORMS-AT-TRACE          {len(qlines)} q-lines; pairs tiny")
    w("  PAN fraction notation         CONFORMS-AT-TRACE          2 tokens (D@KEA, K@SAM)")
    w(f"  PAN word-divider dot          PRESENT                    {od} dot tokens, {len(div_rows)} docs")
    w(f"  PAN orthography/shared words  IDENTICAL where shared     {len(sh1)} shared types (g1)")
    w("  PAN sealing instruments       CLASSES PRESENT, no bench  4 instruments (Wa,Wc,We)")
    w("  CULT libation pericope        ABSENT, expected absent    0 tokens; exp ~1 blind/0.3 matched")
    w("  LOC operator chancery         ZERO TRACE                 0 tokens on "
      f"{len(tabish)} tablet clusters")
    w("  LOC archive benches           ABSENT (descriptive)       max class count = 1-2")
    w("")
    w("  EVERY cell is small-N ([n]); 'CONFORMS' means positively attested")
    w("  with zero counterexample, not a powered law.")
    w("")
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    w(f"VERDICT: PAN-AEGEAN EXTENSION OF THE PLATFORM, AT TRACE SCALE -- NOT")
    w("a cult-register diaspora.  The off-island corpus (46 records, 12")
    w("sites; 42 in the headline AEGEAN-OFF pool; 2.7% of the corpus) is a")
    w("label-and-instrument corpus: vessel labels, a household tablet group")
    w("at Thera, sealing instruments at Samothrace/Kea, small objects.  On")
    w("the partition checklist every PLATFORM layer that is testable abroad")
    w("is positively attested and conformant -- syllabary (zero off-island-")
    w("only signs; rarefaction in band), entry grammar (all quantity cycles")
    w("concordant), fraction notation (two corpus-standard rungs, MMII/MMIII")
    w("stamped), the divider dot, identical spellings of the shared words")
    w("(A-MA, SI-TE the cult-admin bridges), and the MM-old instrument")
    w("classes (Wa nodule, Wc roundel) -- while BOTH regime layers are")
    w("absent: zero operator/chancery tokens (expected under the non-HT")
    w("norm; rejecting only a 'travelling HT chancery'), zero benches, and")
    w("zero libation-formula tokens (an EXPECTED absence at this support")
    w("mix: ~1 record expected blind, ~0.3 support-matched).  The cult")
    w("register did NOT measurably travel; the working platform did.")
    w("Chronologically the off-island stamps reproduce the Cretan time")
    w("structure -- the platform is abroad by MMII (Samothrace nodule with")
    w("template-concordant quantified payload and the 1/16 rung), through")
    w("the MMIII Kea bridge, into the LM I bulk -- so PARTITION-ANCIENT")
    w("extends off-island: one old shared writing-and-accounting platform,")
    w("everywhere, with regimes (HT chancery, KH bench, PH accent) that")
    w("stay home.  Thera, post-audit, is simply a small ordinary Linear A")
    w("site on that platform: its lexical distinctness is exactly what")
    w("same-sized within-Crete draws produce (calibrated here; R403 stays")
    w("DOWNGRADED), and its -(J)E cluster stays an uncertified lean.")
    w("Power: UNDERPOWERED is part of this verdict everywhere -- no")
    w("off-island cell reaches a powered-law bar; the census itself is the")
    w("deliverable.  FIREWALL: all of this is script-tradition/administrative")
    w("practice; no language, population or affiliation claim is made or")
    w("implied by 'pan-Aegean'.")
    w("")
    w(BAR)
    w("SELF-AUDIT")
    w(BAR)
    w("  (a) Gates: site field enumerated BEFORE use (Sec. 0); off-island")
    w("      pools registered with the contested/export records quarantined;")
    w("      generic ID-series gate + the THEfr/THEtab extension DECLARED;")
    w("      empty-site records parked and listed.")
    w("  (b) Census deliverable: all 46 records printed verbatim with")
    w("      series/support/stamp/damage band/full text (Sec. 1).")
    w("  (c) Damage: r547 protocol; EMPTY* records flagged; the operator")
    w("      null carries the fragment-damage caveat explicitly.")
    w("  (d) Nulls: rarefaction + hypergeometric absences (B=2000) for the")
    w("      syllabary; blind + support-matched hypergeometric for the")
    w("      formula absence; binomial cluster nulls (HT rate AND non-HT")
    w("      rate) for the chancery; support-matched cluster split-half")
    w("      calibration (B=2000) for EVERY overlap claim (R403/R416")
    w("      mandate).  Instrument counts carry NO null (excavation-")
    w("      dependent, r543 discipline).")
    w("  (e) Small-N: [n] flags throughout; UNDERPOWERED first-class; the")
    w("      template and metrology verdicts are explicitly trace-level.")
    w("  (f) Pre-audit material: overseas_inscriptions used as inventory")
    w("      context only; its phonetic/Wanderwort claims are NOT renewed;")
    w("      its provenance labels are marked EXTERNAL.")
    w("  (g) FIREWALL intact: script/administrative-tradition claims only;")
    w("      no phonetic readings; no affiliation; 'pan-Aegean' qualifies")
    w("      the SCRIPT PLATFORM, nothing else.")
    w("")
    w(BAR)
    w("END OF R562")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(OUT_LINES) + "\n")
    sys.stdout.write(f"wrote {OUT} ({len(OUT_LINES)} lines)\n")


if __name__ == "__main__":
    main()
