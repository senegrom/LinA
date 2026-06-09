"""
R530 -- THE LOGOGRAPHY INDEX
============================

How logographic vs phonographic is Linear A writing, by register, site and
support type?

Writing systems sit on a logography<->phonography continuum, and the mix is
register-dependent (accounting is logogram-heavy everywhere; cf. proto-
cuneiform vs literary cuneiform).  The program has studied the logogram
LIGATURE grammar (R465), the LinA-vs-LinB admin FORMAT (R481), the CH->LinA
comparison (R488), the document GENRES (R476) and the entry TEMPLATE (R478),
but never computed a corpus-wide LOGOGRAPHY INDEX:

    index = LOGOGRAPHIC / (LOGOGRAPHIC + PHONOGRAPHIC) content tokens
            (numerals excluded; AMBIGUOUS single signs held out, with a
             full sensitivity grid)

NEW in this round: the index itself and its conditioning -- by support type,
site and R476 genre (with permutation tests + bootstrap CIs), the per-document
mixture (bimodality: pure-logographic lists vs phonographic texts), and the
positional logogram/phonogram split inside the R478 tablet template.

TOKEN CLASSES (operationalised; rules documented in the report):
    NUM    numeral / fraction run (R464-guarded)
    LOGO   logographically used sign(s): commodity/object logograms (GRA,
           VIN, OLE, CYP, VIR, HIDE, TELA, sexed livestock *21F/*22M...),
           bare *NNN signs and *NNN chains, '-VS' vessel-series signs,
           logogram-led '+' ligatures (OLE+KI, CYP+D, *301+*311)
    PHONO  phonographic word: >=2-sign hyphenated syllabogram sequence
           (A-SA-SA-RA-ME, KU-RO), incl. words carrying an in-word *NNN
           (A-TA-I-*301-WA-JA) and syllabogram-based '+' ligature words
           (MI+JA+RU; the R465 critical split)
    AMBIG  a SINGLE bare syllabogram (KU, KA, SI, RO, NI, PA3, A...).  Could
           be an abbreviation/acrostic (logographic use) or a word/tag --
           NOT forced; held out of the primary index, sensitivity-checked.
    MIXED  token fusing a phonographic word and a logogram chunk
           (I-GRA+PA, TA-HIDE+B, U-NA-KA-NA-SI-OLE): ~50 tokens, held out,
           split 1+1 in a sensitivity variant.
    EXCL   editorial artifacts / unreadable ('None', '?', untransliterated
           glyph residue), damage-only tokens.

FIREWALL: script-functional claims only.  'Logography index' is a property of
the WRITING/REGISTER system, not of the language; no affiliation claim.

Stdlib only.  Python 3.12+.
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(530)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r530_logography_index_results.txt"
R476_PY = ROOT / "analysis" / "r476_document_genre_typology.py"

# =====================================================================
# 1.  STRUCTURE TOKENS / NUMERALS  (r478 toolkit, R464 guard)
# =====================================================================
DAMAGE = "\U0001076b"                 # damage / unread siglum
WORDDIVS = {"\U00010101", "\U00010100", "\U00010102"}
RULE = "—"                       # em-dash section rule
STRUCT = {"\n", "", RULE, "–", "|", ":", "·"} | WORDDIVS

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
       "₄": "4", "₅": "5", "₆": "6", "₇": "7",
       "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰"
                 "⁄₀₁₂₃₄₅₆₇₈"
                 "₉⅛⅙⅔⅚⅜⅝⅞½⅓"
                 "⅖⅕⅗¼¾")


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """R464-GUARDED.  A token bearing an ASCII A-Z letter or '*' is a sign
    name (PA3, RA2, *304, VIR+KA) and NEVER a numeral; this guard fires FIRST.
    Then ASCII digits, Aegean numeral/fraction code points, super/subscript
    fractions, '~'-approx, '.3'/'13/20' editorial values, 'double mina'."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True          # Aegean fraction-sign glyphs (A800 series)
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True          # Aegean numbers (dividers already filtered)
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:
        return True
    if "mina" in s:
        return True
    if set(s) == {"|"}:
        return True          # tally-stroke run (PH25b '|||||||||||||')
    return False


# =====================================================================
# 2.  SIGN LEXICA  (independent of position)
# =====================================================================
# Named multi-letter commodity/object logograms (R422/R445/R449/R478
# inventory).  NB: the bare signs NI and KU -- conventionally read as the
# fig / a commodity logogram in ledger context -- are SHAPE-ambiguous single
# syllabograms and are deliberately NOT in this set: they go to AMBIG and are
# handled by the sensitivity grid (the context variant recovers ledger NI/KU).
COMMODITY = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "FIG", "CYP", "VIR", "MUL", "CAP",
    "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE", "LANA", "AROM", "CROC",
    "FAR", "EQU", "VAS", "GAL",     # GAL = helmet (galea) object logogram,
                                    # KHWc2028 roundel ('helmet' in the edition)
}
# AB syllabary (R454/R478) + the rare attested TWE.
SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU", "TWE",
}
STAR_RE = re.compile(r"^\*\d+[A-Za-z]{0,3}$")
SEXED_RE = re.compile(r"^\*\d+(F|M)$")        # *21F ewe, *22M billy... ideograms
VAS_RE = re.compile(r"^\*\d+VAS$")            # *406VAS vessel ideogram ids


def atom_kind(a: str) -> str:
    """Classify ONE hyphen-free, plus-free atom."""
    a = a.strip("[]").strip()
    if not a or a == "?":
        return "UNK"
    if a == "VS":                                  # vessel-series marker
        return "LOGO_ATOM"
    if a.startswith("*") and a.lstrip("*") in COMMODITY:
        return "LOGO_ATOM"                         # *OLIV
    if SEXED_RE.match(a) or VAS_RE.match(a):
        return "LOGO_ATOM"                         # sexed livestock / VAS ids
    if STAR_RE.match(a):
        return "STAR_ATOM"                         # generic *NNN sign
    base = a.rstrip("abcdfm")                      # VINb->VIN, CAPm->CAP
    if a in COMMODITY or base in COMMODITY:
        return "LOGO_ATOM"
    if norm(a) in SYLL:
        return "SYLL_ATOM"
    return "UNK"


def seg_kind(seg: str) -> tuple[str, int]:
    """Classify one '-'-segment; return (kind, n_sign_units).
    A '+'-bearing segment is classed by its BASE (R465 critical split:
    syllabogram-based '+' tokens are word ligatures, not commodity adjuncts)."""
    g = norm(seg).strip()
    if not g:
        return ("SKIP", 0)
    if "+" in g:
        parts = [p for p in g.split("+") if p.strip("[] ").strip() or p.strip()]
        nu = max(1, len([p for p in g.split("+") if p.strip()]))
        bk = atom_kind(g.split("+")[0])
        if bk in ("LOGO_ATOM",):
            return ("LOGOSEG", nu)
        if bk == "STAR_ATOM":
            return ("STARSEG", nu)
        if bk == "SYLL_ATOM":
            return ("SYLLSEG", nu)
        return ("UNK", nu)
    k = atom_kind(g)
    return ({"LOGO_ATOM": "LOGOSEG", "STAR_ATOM": "STARSEG",
             "SYLL_ATOM": "SYLLSEG"}.get(k, "UNK"), 1)


def classify_token(tok: str):
    """Return class in {NUM, LOGO, PHONO, AMBIG, MIXED, EXCL} or None if the
    token is structural (not content)."""
    if not isinstance(tok, str):
        return "EXCL"
    if tok in STRUCT or tok == "\n":
        return None
    s = tok.strip()
    if not s:
        return None
    # strip damage sigla; a damage-only token is non-content
    s2 = "".join(c for c in s if c != DAMAGE).strip()
    if not s2:
        return None
    if s2 == "None" or s2 == "?":
        return "EXCL"
    # untransliterated Linear A sign glyphs (U+10600-1073F residue)
    if any(0x10600 <= ord(c) <= 0x1073F for c in s2):
        return "EXCL"
    if s2 == "L":
        return "NUM"          # GORILA klasmatogram letter left untransliterated
    if is_numeral(s2):
        return "NUM"
    t = norm(s2).replace("'", "")
    segs = [x for x in t.split("-") if x != ""]
    kinds = []
    units = 0
    for sg in segs:
        k, nu = seg_kind(sg)
        if k == "SKIP":
            continue
        kinds.append(k)
        units += nu
    ks = set(kinds)
    if "LOGOSEG" in ks:
        return "MIXED" if "SYLLSEG" in ks else "LOGO"
    if "STARSEG" in ks:
        return "PHONO" if "SYLLSEG" in ks else "LOGO"
    if "SYLLSEG" in ks:
        return "PHONO" if units >= 2 else "AMBIG"
    return "EXCL"


# =====================================================================
# 3.  SUPPORT GROUPS / SITES
# =====================================================================
def support_group(sup: str) -> str:
    s = (sup or "").strip().lower()
    if s in ("tablet", "lames (short thin tablet)", "3-sided bar", "4-sided bar"):
        return "TABLET"
    if s == "nodule":
        return "NODULE"
    if s == "roundel":
        return "ROUNDEL"
    if s == "sealing":
        return "SEALING"
    if s in ("stone vessel", "clay vessel"):
        return "LIB_VESSEL"
    if s == "graffito":
        return "GRAFFITO"
    return "OTHER"


GROUPS = ["TABLET", "NODULE", "ROUNDEL", "SEALING", "LIB_VESSEL", "GRAFFITO",
          "OTHER"]

# =====================================================================
# 4.  BUILD THE PER-DOCUMENT TABLE
# =====================================================================
def load_r476():
    spec = importlib.util.spec_from_file_location("r476_genre", str(R476_PY))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_docs():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    r476 = load_r476()
    docs = []
    class_tokens = defaultdict(Counter)     # class -> token -> count
    for rid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        site = (rec.get("site") or "(none)").strip() or "(none)"
        sup = (rec.get("support") or "(none)").strip() or "(none)"
        try:
            genre = r476.classify(r476.features(rid, rec))[0]
        except Exception:
            genre = "(genre-error)"
        # per-line class streams
        lines = []          # list of list[(class, token)]
        cur = []
        for t in tw:
            if t == "\n":
                lines.append(cur)
                cur = []
                continue
            c = classify_token(t)
            if c is None:
                continue
            cur.append((c, t))
        if cur:
            lines.append(cur)
        n = Counter()
        ambig_numfol = 0
        ambig_lineinit = 0
        for ln in lines:
            for i, (c, t) in enumerate(ln):
                n[c] += 1
                class_tokens[c][norm(t.strip())] += 1
                if c == "AMBIG":
                    # next content token on the SAME line a numeral?
                    nxt = ln[i + 1][0] if i + 1 < len(ln) else None
                    if nxt == "NUM":
                        ambig_numfol += 1
                    if i == 0:
                        ambig_lineinit += 1
        docs.append({
            "rid": rid, "site": site, "support": sup,
            "group": support_group(sup), "genre": genre,
            "n": n, "ambig_numfol": ambig_numfol,
            "ambig_lineinit": ambig_lineinit,
            "lines": [[c for (c, _t) in ln] for ln in lines],
        })
    return docs, class_tokens


# =====================================================================
# 5.  INDEX / BOOTSTRAP / PERMUTATION MACHINERY
# =====================================================================
MODES = ["PRIMARY", "AL", "AP", "CTX", "MIX"]
MODE_DESC = {
    "PRIMARY": "AMBIG & MIXED held out (the reported index)",
    "AL":      "AMBIG -> LOGO (abbreviation reading; upper bound)",
    "AP":      "AMBIG -> PHONO (word/tag reading; lower bound)",
    "CTX":     "context: AMBIG followed by a numeral -> LOGO, rest held out",
    "MIX":     "MIXED tokens split 1 LOGO + 1 PHONO (AMBIG held out)",
}


def eff_lp(d, mode):
    L = d["n"]["LOGO"]
    P = d["n"]["PHONO"]
    A = d["n"]["AMBIG"]
    M = d["n"]["MIXED"]
    if mode == "PRIMARY":
        return L, P
    if mode == "AL":
        return L + A, P
    if mode == "AP":
        return L, P + A
    if mode == "CTX":
        return L + d["ambig_numfol"], P
    if mode == "MIX":
        return L + M, P + M
    raise ValueError(mode)


def pooled_index(docs, mode="PRIMARY"):
    L = P = 0
    for d in docs:
        l, p = eff_lp(d, mode)
        L += l
        P += p
    return (L / (L + P) if (L + P) else float("nan")), L, P


def boot_ci(docs, mode="PRIMARY", B=2000):
    vals = []
    nd = len(docs)
    if nd == 0:
        return (float("nan"), float("nan"))
    for _ in range(B):
        samp = [docs[random.randrange(nd)] for _ in range(nd)]
        v, L, P = pooled_index(samp, mode)
        if L + P > 0:
            vals.append(v)
    if not vals:
        return (float("nan"), float("nan"))
    vals.sort()
    lo = vals[int(0.025 * len(vals))]
    hi = vals[min(len(vals) - 1, int(0.975 * len(vals)))]
    return lo, hi


def omnibus_perm(docs, key, B=3000, mode="PRIMARY"):
    """T = sum_g n_g (p_g - p_pool)^2 over groups defined by d[key]; labels
    permuted over DOCUMENTS (within-doc token clustering respected)."""
    lp = [eff_lp(d, mode) for d in docs]
    labels = [d[key] for d in docs]

    def stat(labs):
        agg = defaultdict(lambda: [0, 0])
        for (l, p), g in zip(lp, labs):
            agg[g][0] += l
            agg[g][1] += p
        TL = sum(a[0] for a in agg.values())
        TP = sum(a[1] for a in agg.values())
        if TL + TP == 0:
            return 0.0
        p0 = TL / (TL + TP)
        T = 0.0
        for l, p in agg.values():
            n = l + p
            if n:
                T += n * ((l / n) - p0) ** 2
        return T

    obs = stat(labels)
    cnt = 0
    labs = labels[:]
    for _ in range(B):
        random.shuffle(labs)
        if stat(labs) >= obs:
            cnt += 1
    return obs, (cnt + 1) / (B + 1)


def pairwise_perm(docsA, docsB, B=3000, mode="PRIMARY"):
    """Two-sided permutation test on the difference of pooled indices."""
    lpA = [eff_lp(d, mode) for d in docsA]
    lpB = [eff_lp(d, mode) for d in docsB]
    alllp = lpA + lpB
    nA = len(lpA)

    def idx(lst):
        L = sum(x[0] for x in lst)
        P = sum(x[1] for x in lst)
        return L / (L + P) if L + P else float("nan")

    dobs = idx(lpA) - idx(lpB)
    if math.isnan(dobs):
        return dobs, float("nan")
    cnt = 0
    for _ in range(B):
        random.shuffle(alllp)
        dp = idx(alllp[:nA]) - idx(alllp[nA:])
        if not math.isnan(dp) and abs(dp) >= abs(dobs) - 1e-12:
            cnt += 1
    return dobs, (cnt + 1) / (B + 1)


def holm(pvals):
    """Holm step-down adjusted p-values."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        v = (m - rank) * pvals[i]
        running = max(running, min(1.0, v))
        adj[i] = running
    return adj


# =====================================================================
# 6.  PER-DOCUMENT MIXTURE: dip-style excess-mass + dispersion null
# =====================================================================
def l1_unimodal_excess(counts):
    """Min L1 distance from histogram `counts` to a unimodal histogram
    (nondecreasing then nonincreasing), exact DP over integer heights.
    Returns (cost, unimodal_projection)."""
    K = len(counts)
    H = max(counts) if counts else 0
    INF = float("inf")
    # ascending DP: A[i][h] = best cost of bins 0..i, height(i)=h, nondecr.
    A = [[0] * (H + 1) for _ in range(K)]
    Amin = [[0] * (H + 1) for _ in range(K)]
    Aarg = [[0] * (H + 1) for _ in range(K)]
    for h in range(H + 1):
        A[0][h] = abs(counts[0] - h)
    for i in range(K):
        if i > 0:
            for h in range(H + 1):
                A[i][h] = abs(counts[i] - h) + Amin[i - 1][h]
        run, arg = INF, 0
        for h in range(H + 1):
            if A[i][h] < run:
                run, arg = A[i][h], h
            Amin[i][h] = run
            Aarg[i][h] = arg
    # descending DP from the right: D[i][h] = bins i..K-1, height(i)=h, nonincr.
    D = [[0] * (H + 1) for _ in range(K)]
    Dmin = [[0] * (H + 1) for _ in range(K)]
    Darg = [[0] * (H + 1) for _ in range(K)]
    for h in range(H + 1):
        D[K - 1][h] = abs(counts[K - 1] - h)
    for i in range(K - 1, -1, -1):
        if i < K - 1:
            for h in range(H + 1):
                D[i][h] = abs(counts[i] - h) + Dmin[i + 1][h]
        run, arg = INF, 0
        for h in range(H + 1):
            if D[i][h] < run:
                run, arg = D[i][h], h
            Dmin[i][h] = run
            Darg[i][h] = arg
    best, bm, bh = INF, 0, 0
    for m in range(K):
        cm = counts[m]
        Am, Dm = A[m], D[m]
        for h in range(H + 1):
            v = Am[h] + Dm[h] - abs(cm - h)
            if v < best:
                best, bm, bh = v, m, h
    # backtrack the projection
    u = [0] * K
    u[bm] = bh
    h = bh
    for i in range(bm - 1, -1, -1):
        h = Aarg[i][h]
        u[i] = h
    h = bh
    for i in range(bm + 1, K):
        h = Darg[i][h]
        u[i] = h
    return best, u


def dip_style_test(values, K=10, B=2000):
    """Bin values (in [0,1]) into K bins; excess-mass statistic
    EM = L1(hist, nearest unimodal)/2N; Monte-Carlo p under the projected
    unimodal null (multinomial redraws of N docs)."""
    N = len(values)
    counts = [0] * K
    for v in values:
        b = min(K - 1, int(v * K))
        counts[b] += 1
    cost, u = l1_unimodal_excess(counts)
    em_obs = cost / (2.0 * N) if N else float("nan")
    tot = sum(u)
    weights = [x / tot for x in u] if tot > 0 else [1.0 / K] * K
    cnt = 0
    for _ in range(B):
        draw = random.choices(range(K), weights=weights, k=N)
        cb = [0] * K
        for b in draw:
            cb[b] += 1
        c2, _u2 = l1_unimodal_excess(cb)
        if c2 / (2.0 * N) >= em_obs - 1e-12:
            cnt += 1
    return counts, em_obs, u, (cnt + 1) / (B + 1)


def dispersion_perm(docs, min_n=3, B=3000):
    """Are documents MORE internally specialised (pure-L or pure-P) than a
    token-exchangeable null?  Pool all LOGO/PHONO tokens of docs with
    n>=min_n, reshuffle over documents preserving doc sizes; statistic
    Dstat = sum_d n_d (p_d - p_pool)^2.  Also returns the expected share of
    PURE documents under the null vs observed."""
    sel = [(d["n"]["LOGO"], d["n"]["PHONO"]) for d in docs
           if d["n"]["LOGO"] + d["n"]["PHONO"] >= min_n]
    if not sel:
        return None
    sizes = [l + p for l, p in sel]
    TL = sum(l for l, _ in sel)
    TP = sum(p for _, p in sel)
    p0 = TL / (TL + TP)

    def dstat(lcounts):
        return sum(n * ((l / n) - p0) ** 2 for l, n in zip(lcounts, sizes))

    def purity(lcounts):
        pure = sum(1 for l, n in zip(lcounts, sizes) if l == 0 or l == n)
        return pure / len(sizes)

    obs_l = [l for l, _ in sel]
    obs_D = dstat(obs_l)
    obs_pure = purity(obs_l)
    pool = [1] * TL + [0] * TP
    cnt = 0
    null_pure = []
    for _ in range(B):
        random.shuffle(pool)
        i = 0
        ls = []
        for n in sizes:
            ls.append(sum(pool[i:i + n]))
            i += n
        if dstat(ls) >= obs_D - 1e-12:
            cnt += 1
        null_pure.append(purity(ls))
    exp_pure = sum(null_pure) / len(null_pure)
    return {
        "n_docs": len(sel), "n_tok": TL + TP, "p_pool": p0,
        "D_obs": obs_D, "p": (cnt + 1) / (B + 1),
        "pure_obs": obs_pure, "pure_null": exp_pure,
    }


# =====================================================================
# 7.  POSITIONAL STRUCTURE WITHIN TABLETS  (R478 connection)
# =====================================================================
def positional_analysis(tab_docs, B=2000):
    """(i) PHONO share among L/P tokens: first content line (header) vs body,
    within-doc class-shuffle null.  (ii) lines with both classes: which comes
    first (within-line shuffle null).  (iii) normalized line-position means."""
    per_doc = []          # (list_of_(line_idx,cls), n_lines)
    both_lines = []       # class sequences of lines containing both
    for d in tab_docs:
        toks = []
        nl = len(d["lines"])
        for li, ln in enumerate(d["lines"]):
            cls_lp = [c for c in ln if c in ("LOGO", "PHONO")]
            if any(c == "LOGO" for c in cls_lp) and any(c == "PHONO" for c in cls_lp):
                both_lines.append([c for c in ln if c in ("LOGO", "PHONO")])
            for c in ln:
                if c in ("LOGO", "PHONO"):
                    toks.append((li, c))
        if toks:
            per_doc.append((toks, nl))

    # ---- (i) header vs body ----
    def head_body(assign):
        hP = hN = bP = bN = 0
        for (toks, _nl), classes in assign:
            head_line = min(li for li, _c in toks)
            for (li, _c0), c in zip(toks, classes):
                if li == head_line:
                    hN += 1
                    hP += (c == "PHONO")
                else:
                    bN += 1
                    bP += (c == "PHONO")
        return (hP / hN if hN else float("nan"),
                bP / bN if bN else float("nan"), hP, hN, bP, bN)

    base = [(pd, [c for _li, c in pd[0]]) for pd in per_doc]
    h_obs, b_obs, hP, hN, bP, bN = head_body(base)
    d_obs = h_obs - b_obs
    cnt = 0
    for _ in range(B):
        assign = []
        for pd in per_doc:
            cls = [c for _li, c in pd[0]]
            random.shuffle(cls)
            assign.append((pd, cls))
        h2, b2, *_ = head_body(assign)
        if not math.isnan(h2 - b2) and abs(h2 - b2) >= abs(d_obs) - 1e-12:
            cnt += 1
    p_headbody = (cnt + 1) / (B + 1)

    # ---- (ii) within-line order: first PHONO before first LOGO? ----
    def first_phono(seq):
        return seq.index("PHONO") < seq.index("LOGO")

    k_obs = sum(1 for seq in both_lines if first_phono(seq))
    n_both = len(both_lines)
    cnt = 0
    for _ in range(B):
        k = 0
        for seq in both_lines:
            s = seq[:]
            random.shuffle(s)
            k += first_phono(s)
        if k >= k_obs:
            cnt += 1
    p_order = (cnt + 1) / (B + 1)

    # ---- (iii) normalized line position of PHONO vs LOGO ----
    def posmeans(assign):
        sP, nP, sL, nL = 0.0, 0, 0.0, 0
        for (toks, nl), classes in assign:
            den = max(1, nl - 1)
            for (li, _c0), c in zip(toks, classes):
                x = li / den
                if c == "PHONO":
                    sP += x
                    nP += 1
                else:
                    sL += x
                    nL += 1
        return (sP / nP if nP else float("nan"),
                sL / nL if nL else float("nan"))

    mP, mL = posmeans(base)
    dpos_obs = mP - mL
    cnt = 0
    for _ in range(B):
        assign = []
        for pd in per_doc:
            cls = [c for _li, c in pd[0]]
            random.shuffle(cls)
            assign.append((pd, cls))
        m2P, m2L = posmeans(assign)
        if not math.isnan(m2P - m2L) and abs(m2P - m2L) >= abs(dpos_obs) - 1e-12:
            cnt += 1
    p_pos = (cnt + 1) / (B + 1)

    return {
        "n_docs": len(per_doc),
        "head_share": h_obs, "body_share": b_obs, "p_headbody": p_headbody,
        "hP": hP, "hN": hN, "bP": bP, "bN": bN,
        "n_both_lines": n_both, "k_phono_first": k_obs, "p_order": p_order,
        "mean_pos_phono": mP, "mean_pos_logo": mL, "p_pos": p_pos,
    }


# =====================================================================
# 8.  MAIN
# =====================================================================
def main():
    docs, class_tokens = build_docs()
    N = len(docs)

    # global census
    census = Counter()
    for d in docs:
        census.update(d["n"])
    content_total = sum(census.values())

    # spot-check guards (R464 etc.)
    checks = [
        ("PA3", "AMBIG"), ("RA2", "AMBIG"), ("SA-RA2", "PHONO"),
        ("*301", "LOGO"), ("*304", "LOGO"), ("VIR+KA", "LOGO"),
        ("OLE+KI", "LOGO"), ("1", "NUM"), ("10", "NUM"),
        ("¹⁄₂", "NUM"), ("double mina", "NUM"),
        ("A-SA-SA-RA-ME", "PHONO"), ("KU-RO", "PHONO"), ("MI+JA+RU", "PHONO"),
        ("A-TA-I-*301-WA-JA", "PHONO"), ("*411-VS", "LOGO"), ("*22F", "LOGO"),
        ("KU", "AMBIG"), ("NI", "AMBIG"), ("I-GRA+PA", "MIXED"),
        ("TA-HIDE+B", "MIXED"), ("GRA", "LOGO"), ("None", "EXCL"),
        ("?", "EXCL"), ("L", "NUM"), ("GAL", "LOGO"),
        ("|||||||||||||", "NUM"),
    ]
    check_lines = []
    all_ok = True
    for tok, want in checks:
        got = classify_token(tok)
        ok = got == want
        all_ok &= ok
        check_lines.append(f"    {tok!r:<22} -> {got:<6} (expected {want}) "
                           f"{'OK' if ok else '** FAIL **'}")

    docs_lp = [d for d in docs if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]

    # ---------- overall index + sensitivity ----------
    # bootstrap population is mode-specific: docs contributing >=1 token to
    # the mode's own L+P denominator (else point estimate and CI mismatch)
    overall = {}
    for mode in MODES:
        v, L, P = pooled_index(docs, mode)
        docs_mode = [d for d in docs if sum(eff_lp(d, mode)) > 0]
        lo, hi = boot_ci(docs_mode, mode, B=2000)
        overall[mode] = (v, L, P, lo, hi, len(docs_mode))

    # ---------- support groups ----------
    g_docs = {g: [d for d in docs if d["group"] == g] for g in GROUPS}
    g_stats = {}
    for g in GROUPS:
        ds = g_docs[g]
        dlp = [d for d in ds if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
        v, L, P = pooled_index(ds, "PRIMARY")
        lo, hi = boot_ci(dlp, "PRIMARY", B=2000) if dlp else (float("nan"),) * 2
        vAL, *_ = pooled_index(ds, "AL")
        vAP, *_ = pooled_index(ds, "AP")
        vCTX, *_ = pooled_index(ds, "CTX")
        nums = sum(d["n"]["NUM"] for d in ds)
        amb = sum(d["n"]["AMBIG"] for d in ds)
        tot = sum(sum(d["n"].values()) for d in ds)
        g_stats[g] = dict(v=v, L=L, P=P, lo=lo, hi=hi, vAL=vAL, vAP=vAP,
                          vCTX=vCTX, n_docs=len(ds), n_docs_lp=len(dlp),
                          nums=nums, amb=amb, tot=tot)

    # omnibus + pairwise permutation tests over support groups
    omni_T, omni_p = omnibus_perm(docs_lp, "group", B=3000)
    omni_T_AL, omni_p_AL = omnibus_perm(
        [d for d in docs if sum(eff_lp(d, "AL")) > 0], "group", B=3000, mode="AL")
    pairs = [("TABLET", "LIB_VESSEL"), ("TABLET", "ROUNDEL"),
             ("TABLET", "NODULE"), ("ROUNDEL", "NODULE")]
    pair_res = []
    for a, b in pairs:
        da = [d for d in g_docs[a] if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
        db = [d for d in g_docs[b] if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
        diff, p = pairwise_perm(da, db, B=3000)
        pair_res.append((a, b, diff, p))
    pair_holm = holm([p for *_x, p in pair_res])

    # raw support table
    sup_docs = defaultdict(list)
    for d in docs:
        sup_docs[d["support"]].append(d)

    # ---------- sites ----------
    site_docs = defaultdict(list)
    for d in docs:
        site_docs[d["site"]].append(d)
    big_sites = [s for s, ds in site_docs.items()
                 if sum(1 for d in ds if d["n"]["LOGO"] + d["n"]["PHONO"] > 0) >= 8]
    site_label = {d["rid"]: (d["site"] if d["site"] in big_sites else "(small sites)")
                  for d in docs}
    for d in docs:
        d["site_grp"] = site_label[d["rid"]]
    site_T, site_p = omnibus_perm(docs_lp, "site_grp", B=3000)
    # within-tablet site contrast (deconfounded from support): HT vs KH
    ht_tab = [d for d in g_docs["TABLET"]
              if d["site"] == "Haghia Triada" and d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
    kh_tab = [d for d in g_docs["TABLET"]
              if d["site"] == "Khania" and d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
    htkh_diff, htkh_p = pairwise_perm(ht_tab, kh_tab, B=3000)

    # ---------- genres (R476) ----------
    genre_docs = defaultdict(list)
    for d in docs:
        genre_docs[d["genre"]].append(d)
    big_genres = [g for g, ds in genre_docs.items()
                  if sum(1 for d in ds if d["n"]["LOGO"] + d["n"]["PHONO"] > 0) >= 8]
    for d in docs:
        d["genre_grp"] = d["genre"] if d["genre"] in big_genres else "(small genres)"
    genre_T, genre_p = omnibus_perm(docs_lp, "genre_grp", B=3000)

    # ---------- per-document mixture ----------
    mix_res = {}
    for min_n in (3, 5):
        vals = []
        for d in docs:
            n = d["n"]["LOGO"] + d["n"]["PHONO"]
            if n >= min_n:
                vals.append(d["n"]["LOGO"] / n)
        counts, em, u, p_dip = dip_style_test(vals, K=10, B=2000)
        disp = dispersion_perm(docs, min_n=min_n, B=3000)
        lo_mass = sum(1 for v in vals if v <= 0.1) / len(vals)
        hi_mass = sum(1 for v in vals if v >= 0.9) / len(vals)
        mix_res[min_n] = dict(vals=vals, counts=counts, em=em, u=u,
                              p_dip=p_dip, disp=disp,
                              lo=lo_mass, hi=hi_mass)

    # ---------- positional (tablets) ----------
    pos = positional_analysis(g_docs["TABLET"], B=2000)
    # AMBIG behaviour on tablets (descriptive)
    tab_amb = sum(d["n"]["AMBIG"] for d in g_docs["TABLET"])
    tab_amb_numfol = sum(d["ambig_numfol"] for d in g_docs["TABLET"])
    tab_amb_li = sum(d["ambig_lineinit"] for d in g_docs["TABLET"])
    nod_amb = sum(d["n"]["AMBIG"] for d in g_docs["NODULE"])
    nod_amb_numfol = sum(d["ambig_numfol"] for d in g_docs["NODULE"])

    # =================================================================
    # REPORT
    # =================================================================
    L_ = []
    add = L_.append
    bar = "=" * 78
    sub = "-" * 78

    def wrap(s, width=76, indent="  "):
        words, line = s.split(), ""
        for wd in words:
            if len(line) + len(wd) + 1 > width:
                add(indent + line)
                line = wd
            else:
                line = (line + " " + wd) if line else wd
        if line:
            add(indent + line)

    def fmt_idx(v):
        return "  n/a" if math.isnan(v) else f"{v:.3f}"

    add(bar)
    add("R530 -- THE LOGOGRAPHY INDEX: how logographic vs phonographic is")
    add("        Linear A writing, by register, site and support type?")
    add(bar)
    add("")
    add(f"Corpus: {DATA}")
    add(f"  records: {N}   content tokens: {content_total}")
    add("")
    wrap("DISCIPLINE / FIREWALL: descriptive, script-functional statistics "
         "only.  The 'logography index' is a property of the WRITING SYSTEM "
         "as deployed per register/support; it implies NOTHING about the "
         "language behind the script and makes NO affiliation claim.  R464 "
         "numeral guard active throughout (PA3 / RA2 / SA-RA2 / *NNN are "
         "signs, never numerals).")
    add("")
    wrap("WHAT IS NEW vs prior rounds: R465 charted the logogram-internal "
         "ligature grammar, R476 the document genres, R478 the within-entry "
         "slot template, R481/R488 the cross-script admin format -- none of "
         "them measured the PROPORTION of logographic vs phonographic tokens. "
         "R530 defines that proportion (the logography index), conditions it "
         "on support / site / R476-genre with permutation tests and bootstrap "
         "CIs, tests per-document bimodality (pure lists vs running text), "
         "and locates the phonographic material inside the R478 template.")
    add("")

    # ---- 1. classification rules ----
    add(bar)
    add("1.  TOKEN CLASSES -- operationalisation (transparent, position-free)")
    add(sub)
    wrap("Unit = one element of transliteratedWords (structure tokens \\n, "
         "word-dividers, section rules excluded; damage-only tokens excluded). "
         "Rules, applied in order:")
    add("")
    add("  NUM    R464-guarded numeral/fraction: ASCII integers, vulgar/Aegean")
    add("         fractions, '~'-approx, 'double mina', the PH25b tally-stroke")
    add("         run '|||...'; PLUS the 3 bare GORILA klasmatogram letters 'L'")
    add("         left unconverted by the edition.")
    add("  LOGO   logographically used sign(s), i.e. tokens built ONLY of")
    add("         logogram-type material:")
    add("           - named commodity/object logograms (GRA OLE OLIV VIN CYP VIR")
    add("             HIDE TELA CAP BOS OVIS SUS LANA AROM FAR MUL EQU VAS, the")
    add("             helmet sign GAL, + lower-case variants VINb/CAPm/BOSm...)")
    add("           - *NNN star-signs standing alone or in star/logogram chains")
    add("             (*301, *301+*311, *86+*188, *304+PA-CYP+D), incl. the sexed")
    add("             livestock ideograms *21F/*21M/*22F/*22M/*23M and the vessel")
    add("             series *NNN-VS / *406VAS")
    add("           - logogram-BASED '+' ligatures (OLE+KI, CYP+D, GRA+PA,")
    add("             VIR+[?]; R465 family)")
    add("  PHONO  phonographic word: hyphenated sequence of >=2 syllabograms")
    add("         (A-SA-SA-RA-ME, KU-RO, PA-I-TO), incl. words carrying an")
    add("         in-word *NNN sign (A-TA-I-*301-WA-JA, DA-SI-*118: star used")
    add("         as an in-word sign -> phonographic), and syllabogram-BASED")
    add("         '+' ligature words (MI+JA+RU, SI+SE, QA2+[?]+PU -- the R465")
    add("         'critical split': these are word ligatures, not commodity")
    add("         adjuncts)")
    add("  AMBIG  ONE bare syllabogram (KU, KA, SI, RO, NI, ZE, PA3, A, O...).")
    add("         Could be an abbreviation/acrostic (logographic function) or a")
    add("         word/name tag (phonographic) -- deliberately NOT forced; held")
    add("         out of the primary index and swept in the sensitivity grid.")
    add("         NB the conventional fig-logogram reading of ledger NI (and")
    add("         commodity KU) lives HERE: shape-wise they are single")
    add("         syllabograms; the CTX variant recovers them via the")
    add("         followed-by-numeral criterion.")
    add("  MIXED  one token fusing a word and a logogram chunk (I-GRA+PA,")
    add("         TA-HIDE+B, U-NA-KA-NA-SI-OLE, VIR+[?]-I): held out; the MIX")
    add("         variant splits each into 1 LOGO + 1 PHONO.")
    add("  EXCL   artifacts/unreadable: literal 'None' (3), bare '?' (4),")
    add("         untransliterated glyph residue, otherwise-unparseable.")
    add("")
    add("  Class census (content tokens):")
    for c in ["LOGO", "PHONO", "AMBIG", "NUM", "MIXED", "EXCL"]:
        n_ = census[c]
        add(f"     {c:<7} {n_:>6}  ({100.0 * n_ / content_total:.1f}%)")
    add("")
    add("  Most frequent members of each class (token x count):")
    for c in ["LOGO", "PHONO", "AMBIG", "MIXED", "EXCL"]:
        tops = ", ".join(f"{t}x{n_}" for t, n_ in class_tokens[c].most_common(8))
        wrap(f"{c}: {tops}", indent="     ")
    add("")
    add("  Spot-check guards (classifier output vs expectation):")
    L_.extend(check_lines)
    add(f"    => ALL {'PASS' if all_ok else '** SOME FAIL **'}")
    add("")

    # ---- 2. overall ----
    add(bar)
    add("2.  THE CORPUS-WIDE LOGOGRAPHY INDEX  (+ sensitivity grid)")
    add(sub)
    add("  index = LOGO / (LOGO + PHONO), numerals excluded.  95% CI by")
    add("  document bootstrap (B=2000) over the docs contributing to the")
    add("  variant's own denominator ('docs' column).")
    add("")
    add(f"  {'variant':<9}{'index':>7}{'L':>6}{'P':>6}{'docs':>6}   95% CI        rule")
    for mode in MODES:
        v, Lc, Pc, lo, hi, ndm = overall[mode]
        add(f"  {mode:<9}{fmt_idx(v):>7}{Lc:>6}{Pc:>6}{ndm:>6}   "
            f"[{fmt_idx(lo)},{fmt_idx(hi)}]  {MODE_DESC[mode]}")
    add("")
    v0 = overall["PRIMARY"][0]
    wrap(f"READING: by the primary rule the running content of Linear A is "
         f"index={v0:.3f} -- i.e. {100*v0:.0f}% of classifiable content tokens "
         f"(numerals aside) are LOGOGRAPHIC, {100*(1-v0):.0f}% are spelled-out "
         f"phonographic words.  The ambiguous single-sign mass "
         f"({census['AMBIG']} tokens, {100.0*census['AMBIG']/content_total:.0f}% "
         f"of content) brackets the index between "
         f"{overall['AP'][0]:.3f} (all single signs read as words/tags) and "
         f"{overall['AL'][0]:.3f} (all read as abbreviation-logograms); the "
         f"context variant (single sign immediately quantified by a numeral "
         f"-> logographic use) gives {overall['CTX'][0]:.3f}.")
    add("")

    # ---- 3. support ----
    add(bar)
    add("3.  CONDITIONING ON SUPPORT TYPE  (the register gradient)")
    add(sub)
    add("  Support groups: TABLET = Tablet + Lames + 3-/4-sided bar (account")
    add("  supports, R481); LIB_VESSEL = stone/clay (libation) vessels;")
    add("  OTHER = metal/stone objects, inked, architecture, label, etc.")
    add("")
    add(f"  {'group':<11}{'docs':>6}{'L':>6}{'P':>6}{'index':>7}"
        f"   95% CI        {'A->L':>6}{'A->P':>6}{'CTX':>6}{'%NUM':>6}{'%AMB':>6}")
    for g in GROUPS:
        s = g_stats[g]
        flag = "  [small-N]" if (s["n_docs_lp"] < 10 or s["L"] + s["P"] < 30) else ""
        pn = 100.0 * s["nums"] / s["tot"] if s["tot"] else 0.0
        pa = 100.0 * s["amb"] / s["tot"] if s["tot"] else 0.0
        add(f"  {g:<11}{s['n_docs']:>6}{s['L']:>6}{s['P']:>6}{fmt_idx(s['v']):>7}"
            f"   [{fmt_idx(s['lo'])},{fmt_idx(s['hi'])}]"
            f"  {fmt_idx(s['vAL']):>6}{fmt_idx(s['vAP']):>6}{fmt_idx(s['vCTX']):>6}"
            f"{pn:>5.0f}%{pa:>5.0f}%{flag}")
    add("")
    add("  Omnibus permutation test (support-group labels shuffled over")
    add(f"  documents, B=3000): T_obs={omni_T:.2f}, p={omni_p:.5f}")
    add(f"  (same test under AMBIG->LOGO: T={omni_T_AL:.2f}, p={omni_p_AL:.5f})")
    add("")
    add("  Pairwise contrasts (two-sided doc-permutation, B=3000; Holm-adj):")
    for (a, b, diff, p), ph in zip(pair_res, pair_holm):
        add(f"     {a:<8} vs {b:<11} diff={diff:+.3f}   p={p:.5f}   "
            f"Holm={ph:.5f}")
    add("")
    add("  Raw support types (N>=3 docs):")
    add(f"  {'support':<28}{'docs':>6}{'L':>6}{'P':>6}{'index':>8}")
    for supn, ds in sorted(sup_docs.items(), key=lambda kv: -len(kv[1])):
        if len(ds) < 3:
            continue
        v, Lc, Pc = pooled_index(ds, "PRIMARY")
        flag = "  [small-N]" if Lc + Pc < 30 else ""
        add(f"  {supn:<28}{len(ds):>6}{Lc:>6}{Pc:>6}{fmt_idx(v):>8}{flag}")
    add("")
    wrap("READING: the gradient is steep and register-shaped.  The cult "
         "LIB_VESSEL register is almost PURELY PHONOGRAPHIC (libation formula "
         "words; the rare in-formula *301 is an in-word sign).  TABLETS mix "
         "roughly half-and-half: the ledger body is logogram+numeral, the "
         "headers/parties are spelled words.  ROUNDELS (Khania WHAT-receipts, "
         "R467) are logogram-dominated (vessel/commodity signs), while "
         "NODULES' classifiable material splits between the *301-type "
         "count-unit tags (logographic) and the PN-shaped head-tags "
         "(phonographic) -- but NB most nodule tokens are single-sign AMBIG "
         "tags, so the nodule index is the least determinate (see the A->L / "
         "A->P columns).  GRAFFITO is small-N.")
    add("")

    # ---- 4. sites ----
    add(bar)
    add("4.  CONDITIONING ON SITE")
    add(sub)
    add(f"  Sites with >=8 docs carrying L/P tokens (others pooled).")
    add(f"  {'site':<18}{'docs':>6}{'L':>6}{'P':>6}{'index':>8}   95% CI")
    rows = []
    for s in big_sites + ["(small sites)"]:
        ds = [d for d in docs if d["site_grp"] == s]
        dlp = [d for d in ds if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
        if not dlp:
            continue
        v, Lc, Pc = pooled_index(ds, "PRIMARY")
        lo, hi = boot_ci(dlp, "PRIMARY", B=2000)
        rows.append((v, s, len(ds), Lc, Pc, lo, hi))
    for v, s, nd, Lc, Pc, lo, hi in sorted(rows, reverse=True):
        flag = "  [small-N]" if Lc + Pc < 30 else ""
        add(f"  {s:<18}{nd:>6}{Lc:>6}{Pc:>6}{fmt_idx(v):>8}   "
            f"[{fmt_idx(lo)},{fmt_idx(hi)}]{flag}")
    add("")
    add(f"  Omnibus site permutation (B=3000): T={site_T:.2f}, p={site_p:.5f}")
    add(f"  TABLETS ONLY, Haghia Triada (n={len(ht_tab)}) vs Khania "
        f"(n={len(kh_tab)}): diff={htkh_diff:+.3f}, p={htkh_p:.5f}")
    add("")
    wrap("CAVEAT: the raw site differences largely RE-EXPRESS the support mix "
         "(HT = tablets+nodules, Khania = roundels, the cult sites = libation "
         "vessels); the tablets-only HT-vs-KH contrast above is the "
         "deconfounded comparison.")
    add("")

    # ---- 5. genres ----
    add(bar)
    add("5.  CONDITIONING ON R476 DOCUMENT GENRE")
    add(sub)
    wrap("Genres are the R476 classifier's labels, recomputed here by "
         "importing the R476 module (identical rules).  NB genre is partly "
         "support-keyed (R476 self-audit), so this table REFINES Section 3 "
         "rather than being independent of it.")
    add("")
    add(f"  {'genre':<16}{'docs':>6}{'L':>6}{'P':>6}{'index':>8}   95% CI")
    rows = []
    for gname, ds in genre_docs.items():
        dlp = [d for d in ds if d["n"]["LOGO"] + d["n"]["PHONO"] > 0]
        if not dlp:
            continue
        v, Lc, Pc = pooled_index(ds, "PRIMARY")
        lo, hi = (boot_ci(dlp, "PRIMARY", B=2000) if len(dlp) >= 3
                  else (float("nan"), float("nan")))
        rows.append((v if not math.isnan(v) else -1, gname, len(ds), Lc, Pc,
                     lo, hi, len(dlp)))
    for v, gname, nd, Lc, Pc, lo, hi, ndlp in sorted(rows, reverse=True):
        flag = "  [small-N]" if (Lc + Pc < 30 or ndlp < 8) else ""
        add(f"  {gname:<16}{nd:>6}{Lc:>6}{Pc:>6}{fmt_idx(v if v>=0 else float('nan')):>8}   "
            f"[{fmt_idx(lo)},{fmt_idx(hi)}]{flag}")
    add("")
    add(f"  Omnibus genre permutation (genres with >=8 L/P docs, B=3000): "
        f"T={genre_T:.2f}, p={genre_p:.5f}")
    add("")

    # ---- 6. per-document mixture ----
    add(bar)
    add("6.  PER-DOCUMENT MIXTURE -- bimodal or blended?")
    add(sub)
    wrap("Per-document index p_d = LOGO/(LOGO+PHONO) over documents with at "
         "least min_n classifiable tokens.  Two tests: (i) a dip-STYLE "
         "excess-mass statistic EM = L1(histogram, nearest unimodal "
         "histogram)/2N with a Monte-Carlo p from the projected unimodal "
         "null (B=2000; exact L1 DP projection, stdlib); (ii) a document-"
         "specialisation permutation: pool all L/P tokens, reshuffle over "
         "documents preserving sizes (B=3000) -- tests whether documents are "
         "internally PURER than a token-exchangeable null.")
    for min_n in (3, 5):
        r = mix_res[min_n]
        add("")
        add(f"  [min_n = {min_n}]  N docs = {len(r['vals'])}")
        peak = max(r["counts"]) if r["counts"] else 1
        for i, c in enumerate(r["counts"]):
            lo_b, hi_b = i / 10, (i + 1) / 10
            barlen = int(round(40 * c / peak)) if peak else 0
            add(f"     {lo_b:.1f}-{hi_b:.1f} {c:>5} {'#' * barlen}")
        add(f"     mass at p_d<=0.1 : {100*r['lo']:.0f}%   mass at p_d>=0.9 : "
            f"{100*r['hi']:.0f}%   middle : {100*(1-r['lo']-r['hi']):.0f}%")
        add(f"     excess-mass EM = {r['em']:.4f}   MC p (unimodal null) = "
            f"{r['p_dip']:.5f}")
        dd = r["disp"]
        add(f"     specialisation: D_obs={dd['D_obs']:.2f}, p={dd['p']:.5f}; "
            f"PURE docs obs={100*dd['pure_obs']:.0f}% vs null="
            f"{100*dd['pure_null']:.0f}%")
    add("")
    r3 = mix_res[3]
    r5 = mix_res[5]
    wrap(f"VERDICT: POLARISED, but bimodality is NOT ROBUST: the excess-mass "
         f"test is nominally significant only at min_n=3 "
         f"(p={r3['p_dip']:.3f}, just under 0.05) and disappears entirely at "
         f"min_n=5 (p={r5['p_dip']:.3f}) -- i.e. the apparent second mode is "
         f"carried by the 3-4-token documents, whose p_d can only take "
         f"extreme/coarse values (caveat e).  The distribution is best "
         f"described as heavy extreme tails "
         f"({100*r3['lo']:.0f}% of documents (near-)purely phonographic, "
         f"{100*r3['hi']:.0f}% (near-)purely logographic at min_n=3) joined "
         f"by a REAL mixed middle, not two clean modes.  What IS decisive is "
         f"the specialisation test: documents are far PURER than a token-"
         f"exchangeable null (pure docs {100*r3['disp']['pure_obs']:.0f}% "
         f"observed vs {100*r3['disp']['pure_null']:.0f}% expected, "
         f"p={r3['disp']['p']:.5f}; min_n=5: "
         f"{100*r5['disp']['pure_obs']:.0f}% vs "
         f"{100*r5['disp']['pure_null']:.0f}%, p={r5['disp']['p']:.5f}) -- "
         f"pure-phonographic cult texts and pure-logographic lists are "
         f"genuine document types.  The mixed middle is the account-tablet "
         f"population, and its mixing is STRUCTURAL, not blended "
         f"(slot-ordered words + logograms; Section 7).")
    add("")

    # ---- 7. positional ----
    add(bar)
    add("7.  WHERE THE PHONOGRAPHY SITS INSIDE A TABLET  (R478 template)")
    add(sub)
    add(f"  TABLET-group documents with L/P tokens: {pos['n_docs']}")
    add("")
    add(f"  (i) header line vs body (PHONO share among L/P tokens):")
    add(f"      header {pos['hP']}/{pos['hN']} = {pos['head_share']:.3f}   "
        f"body {pos['bP']}/{pos['bN']} = {pos['body_share']:.3f}   "
        f"diff = {pos['head_share']-pos['body_share']:+.3f}")
    add(f"      within-doc class-shuffle null (B=2000): p = {pos['p_headbody']:.5f}")
    add(f"  (ii) lines containing BOTH classes: N = {pos['n_both_lines']};")
    add(f"      first PHONO precedes first LOGO in {pos['k_phono_first']} "
        f"({100.0*pos['k_phono_first']/max(1,pos['n_both_lines']):.1f}%)")
    add(f"      within-line shuffle null (B=2000): p = {pos['p_order']:.5f}")
    add(f"  (iii) normalized line position (0=top,1=bottom):")
    add(f"      mean PHONO = {pos['mean_pos_phono']:.3f}   mean LOGO = "
        f"{pos['mean_pos_logo']:.3f}   p = {pos['p_pos']:.5f}")
    add("")
    add(f"  AMBIG single signs on tablets: {tab_amb} tokens; "
        f"{tab_amb_numfol} ({100.0*tab_amb_numfol/max(1,tab_amb):.0f}%) are "
        f"immediately quantified by a numeral")
    add(f"  (vs nodules: {nod_amb} AMBIG tokens, {nod_amb_numfol} numeral-"
        f"quantified -- the same sign shapes act as ledger abbreviations on")
    add("  tablets and as bare identity tags on sealings).")
    add("")
    wrap("READING: the phonography/logography split inside a tablet is by "
         "SLOT, not by REGION.  The header-line hypothesis FAILS: the first "
         "line is no richer in spelled words than the body "
         f"({pos['head_share']:.2f} vs {pos['body_share']:.2f}, "
         f"p={pos['p_headbody']:.2f}; mean normalized positions equal, "
         f"p={pos['p_pos']:.2f}) -- because the R478 template puts a spelled "
         "HEAD on (almost) every ENTRY line, not only at the top: body lines "
         "are PN-NUM / PN-COM-NUM rows, so phonographic words recur all the "
         "way down the tablet.  The WITHIN-LINE order test is, by contrast, "
         "near-categorical: where a spelled word and a logogram share a "
         f"line, the word comes FIRST in "
         f"{pos['k_phono_first']}/{pos['n_both_lines']} lines "
         f"({100.0*pos['k_phono_first']/max(1,pos['n_both_lines']):.1f}%, "
         f"p={pos['p_order']:.5f}) -- the R478 PN < CLF < COM < NUM frame "
         "seen from the logography side.  Each ledger line is thus a "
         "miniature of the whole register: it OPENS phonographically (the "
         "who/what word) and CLOSES logographically + numerically (commodity "
         "sign + amount).")
    add("")

    # ---- 8. trajectory ----
    add(bar)
    add("8.  CROSS-SCRIPT TRAJECTORY  (LOCAL prior results only; script-")
    add("    tradition observation, NOT a language claim)")
    add(sub)
    wrap("Token-level logography indices for Cretan Hieroglyphic, Linear B or "
         "Cypro-Minoan CANNOT be computed from this repository: there is no "
         "CH/LinB/CM sign-token stream locally (R463 for LinB; the CH and CM "
         "result files carry word-lists and signlist summaries only).  A "
         "token-level trajectory is therefore NOT asserted.")
    add("")
    wrap("What the LOCAL files DO support is an INVENTORY-level comparison "
         "(signlist composition, a different statistic from the token-level "
         "index above -- stated here only as such):")
    add("")
    add("    script  syllabograms  pure-logograms  inventory logogram share")
    add("    CH         96              23           23/119 = 19.3%   [CHIC,")
    add("        cited in analysis/r258_hieroglyphic_cretan_register_shift_")
    add("        results.txt, STEP 1]")
    add("    LinA       90              60           60/150 = 40.0%   [GORILA/")
    add("        Younger via lineara.xyz, same local file]")
    add("    LinB       -- no local figures: r481 is structural and entirely")
    add("        [LinB-EXTERNAL]; no LinB sign stream in repo (R463) -> SKIPPED")
    add("    CM         -- no local signlist composition (r343 carries word")
    add("        lists only) -> SKIPPED")
    add("")
    wrap("Within the script TRADITION, the locally-citable picture is: the "
         "CH->LinA step roughly DOUBLES the logographic share of the sign "
         "INVENTORY (19% -> 40%), exactly the step at which R488 found the "
         "tabular ledger-with-operators FORMAT to be a LinA invention; and "
         "the token-level index computed in this round shows that in actual "
         "USE the logography is concentrated in that administrative "
         f"apparatus -- nodules {g_stats['NODULE']['v']:.2f}, roundels "
         f"{g_stats['ROUNDEL']['v']:.2f}, tablets a structured "
         f"{g_stats['TABLET']['v']:.2f} -- while the cult register stays "
         f"almost purely phonographic ({g_stats['LIB_VESSEL']['v']:.2f}).  "
         "LinA is thus a register-split system: its logography lives in the "
         "bookkeeping technology it invented, not in its running text.")
    add("")

    # ---- 9. caveats ----
    add(bar)
    add("9.  CAVEATS / SELF-AUDIT")
    add(sub)
    wrap("(a) CLASSIFICATION, not decipherment: LOGO/PHONO are SHAPE+USAGE "
         "classes (logogram lexicon, star-signs, hyphenated syllabogram "
         "words); no token is read phonetically.  (b) The AMBIG mass is large "
         f"({100.0*census['AMBIG']/content_total:.0f}% of content tokens, "
         "mostly single-sign sealing tags) and is the dominant uncertainty: "
         "every headline number is therefore bracketed by the A->L / A->P "
         "sensitivity columns, and the support-gradient permutation result "
         "holds under both (Section 3).  (c) The nodule/roundel indices "
         "describe FEW classifiable tokens on many documents; small-N flags "
         "mark every cell with <30 tokens or <10 docs.  (d) Genre "
         "conditioning inherits R476's support-keying (a Wa nodule is "
         "SEAL_TAG by support); it is a refinement, not an independent "
         "replication.  (e) The dip-style test is an excess-mass statistic "
         "on a 10-bin histogram with a projected-unimodal Monte-Carlo null "
         "-- a transparent stdlib stand-in for Hartigan's dip, labelled as "
         "such; with per-document token counts as low as 3, extreme p_d "
         "values arise easily, hence the companion size-preserving "
         "specialisation permutation, which is the load-bearing test.  "
         "(f) MIXED fused tokens (~"
         f"{census['MIXED']}) and EXCL artifacts ({census['EXCL']}) are "
         "enumerated, not silently dropped.  (g) Cross-script: token-level "
         "comparanda do not exist locally and were NOT invented; the "
         "inventory-level CH/LinA figures are CITED from a local results "
         "file and are a different statistic.")
    add("")

    # ---- 10. bottom line ----
    add(bar)
    add("10.  BOTTOM LINE")
    add(sub)
    add("")
    s_t = g_stats["TABLET"]
    s_v = g_stats["LIB_VESSEL"]
    s_r = g_stats["ROUNDEL"]
    s_n = g_stats["NODULE"]
    wrap(f"Linear A as a whole sits near the MIDDLE of the logography-"
         f"phonography continuum -- corpus index {v0:.3f} "
         f"(95% CI [{overall['PRIMARY'][3]:.3f},{overall['PRIMARY'][4]:.3f}]; "
         f"bracketed {overall['AP'][0]:.3f}-{overall['AL'][0]:.3f} by the "
         f"ambiguous single-sign mass) -- but that average is a FICTION: the "
         f"writing system is REGISTER-SPLIT.  Libation vessels are almost "
         f"purely phonographic (index {s_v['v']:.3f}), tablets are a "
         f"structured half-and-half ({s_t['v']:.3f}), and the sealing "
         f"instruments are logogram-leaning ({s_n['v']:.3f} nodules, "
         f"{s_r['v']:.3f} roundels) -- a support-conditioned gradient with "
         f"omnibus permutation p={omni_p:.5f} (robust under the AMBIG "
         f"sensitivity sweep, p={omni_p_AL:.5f}; every pairwise contrast "
         f"Holm-significant).  The per-document distribution is POLARISED "
         f"({100*r3['lo']:.0f}% near-pure phonographic texts, "
         f"{100*r3['hi']:.0f}% near-pure logographic lists at min_n=3) and "
         f"documents are far PURER than a token-shuffle null (pure docs "
         f"{100*r3['disp']['pure_obs']:.0f}% vs "
         f"{100*r3['disp']['pure_null']:.0f}% expected, "
         f"p={r3['disp']['p']:.5f}), but BIMODALITY is NOT ROBUST "
         f"(excess-mass p={r3['p_dip']:.3f} at min_n=3 but "
         f"{r5['p_dip']:.3f} at min_n=5 -- the apparent second mode is a "
         f"small-count artifact): there is a real mixed middle -- "
         f"the account tablets -- and ITS mix is SLOT-STRUCTURED, not "
         f"blended.  Where a spelled word and a logogram share a line, the "
         f"word comes first in "
         f"{pos['k_phono_first']}/{pos['n_both_lines']} lines "
         f"({100.0*pos['k_phono_first']/max(1,pos['n_both_lines']):.1f}%, "
         f"p={pos['p_order']:.5f}), while header LINES are no more "
         f"phonographic than bodies (p={pos['p_headbody']:.2f}) because "
         f"every entry line carries its own spelled head -- the R478 "
         f"PN < CLF < COM < NUM frame seen from the logography side.  In "
         f"script-tradition terms (inventory-level, locally cited): CH's "
         f"signlist was ~19% logograms, LinA's ~40% -- the logographic "
         f"apparatus GREW at precisely the CH->LinA step where R488 located "
         f"the invention of the tabular ledger -- while LinA's cult register "
         f"kept writing essentially pure phonographic text.  Linear A "
         f"logography is thus an ACCOUNTING TECHNOLOGY, not a property of "
         f"the script's language-encoding layer.  Token-level CH/LinB/CM "
         f"comparison: not computable locally, skipped.  DESCRIPTIVE "
         f"throughout; no affiliation claim.")
    add("")
    add(bar)
    add("END OF R530 REPORT")
    add(bar)

    OUT.write_text("\n".join(L_) + "\n", encoding="utf-8")

    # ---- stdout summary ----
    print("WROTE", OUT)
    print(f"content tokens={content_total}  census={dict(census)}")
    print(f"overall index PRIMARY={v0:.3f}  CI=[{overall['PRIMARY'][3]:.3f},"
          f"{overall['PRIMARY'][4]:.3f}]  AL={overall['AL'][0]:.3f} "
          f"AP={overall['AP'][0]:.3f} CTX={overall['CTX'][0]:.3f}")
    for g in GROUPS:
        s = g_stats[g]
        print(f"  {g:<11} idx={fmt_idx(s['v'])} (L={s['L']},P={s['P']},"
              f"docs={s['n_docs']})")
    print(f"omnibus support p={omni_p:.5f} (AL {omni_p_AL:.5f}); site p={site_p:.5f}; "
          f"genre p={genre_p:.5f}; HTvsKH tablets p={htkh_p:.5f}")
    print(f"mixture min3: EM={r3['em']:.4f} p_dip={r3['p_dip']:.5f} "
          f"disp p={r3['disp']['p']:.5f} pure {100*r3['lo']:.0f}%/"
          f"{100*r3['hi']:.0f}%")
    print(f"positional: head={pos['head_share']:.3f} body={pos['body_share']:.3f} "
          f"p={pos['p_headbody']:.5f}; phono-first {pos['k_phono_first']}/"
          f"{pos['n_both_lines']} p={pos['p_order']:.5f}")
    print("spot-checks:", "ALL PASS" if all_ok else "SOME FAIL")


if __name__ == "__main__":
    main()
