"""
R540 -- ZIPF'S LAW OF ABBREVIATION AND FREQUENCY-FORM ECONOMY
             (quantitative-linguistics part 2; companion to R531)
=================================================================

PURPOSE.  R531 fitted Zipf-Mandelbrot (s=0.88), Heaps (beta~0.88),
Menzerath-Altmann (word-level null) and burstiness, typing the corpus as a
names+commodities ledger.  It did NOT test the remaining classic law --
ZIPF'S LAW OF ABBREVIATION (more frequent words are SHORTER; among the most
robust cross-linguistic regularities, holding even in ledger corpora for the
functional stratum) -- nor any sign-level frequency-form economy.  R540 adds:

  (a) LAW OF ABBREVIATION at word level: Spearman rho of word-type length
      (in signs) vs token frequency (Spearman is invariant under the log
      transform of frequency), permutation p (>=5000 shuffles of lengths
      over types), DOCUMENT-bootstrap CI (B=1000, the R531 machinery),
      stratified: full corpus / admin-tablet register / libation register /
      multi-attested non-formula lexicon (>=3 occ) / operator+formula
      FUNCTIONAL stratum vs PN-shaped residual.  EXPECTATION CHECK: in a
      name-dominated corpus the aggregate correlation can be absent (or an
      artifact of single-sign tags) while the FUNCTIONAL stratum still shows
      it -- the stratified contrast is the finding either way.
  (b) TOKEN-LEVEL abbreviation: token-weighted vs type mean word length
      (compression of usage), permutation + bootstrap.
  (c) SIGN-LEVEL economy: are high-frequency SIGNS concentrated in short
      words?  Sign frequency vs mean length of words containing it, with a
      null that permutes signs over the lexicon's sign slots PRESERVING
      word lengths and type frequencies (the structural artifact is thus
      inside the null), B=2000.
  (d) REPETITION COMPRESSION in situ: are repeated mentions of a word
      within one document ever shortened (dropped signs)?  Census of
      truncation (sign-prefix / sign-suffix) pairs co-occurring in a
      document vs a token-across-document shuffle null; plus the converse
      exact-repeat census.  AND the SEALING-TAG-INITIAL test: do the
      single-sign sealing tags (R530's 21% AMBIG mass) match the INITIAL
      signs of full words attested at the SAME SITE at better-than-chance
      rates?  Propose-and-test (>=2000 perms; run at 5000): a null verdict
      is fully reportable.  Class-level only -- never a reading of any
      specific tag.
  (e) SYNTHESIS with R531's two-population picture (thin functional
      skeleton vs open onomasticon).

WHAT IS NEW.  No prior round measured frequency-vs-length (law of
abbreviation) at word or sign level, usage compression, in-situ truncation,
or the abbreviation hypothesis for sealing tags as a testable claim
(R530 only classified the single-sign mass as AMBIG; R460 profiled nodule
tag behaviour without testing initial-correspondence).

EPISTEMIC DISCIPLINE (post-audit firewall).
  * Corpus/register-level claims only; NO affiliation / language-family
    claim; no phonetic reading of any token.
  * The sealing-tag-initial result is a CLASS-LEVEL practice claim about
    the tag population; it licenses no reading of any individual tag.
  * Permutation/bootstrap everywhere a comparison is made; percentile CIs;
    small-N flagged; fixed seed.
  * R464 guard (inherited verbatim from the R531 tokenizer): '*NNN' ids are
    undeciphered SIGNS (logograms standalone, syllabograms word-interior)
    and subscript digits (RA2, PA3) are sign-variant indices -- NEITHER is
    numeral material.  Numerals/fractions/logograms are excluded from all
    word-type analyses (syllabic words only).

DATA. E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter: Python 3, STDLIB ONLY.
Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r540_zipf_abbreviation_economy.py
Out: analysis/r540_zipf_abbreviation_economy_results.txt
"""

from __future__ import annotations

import sys

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r531_quantling_laws as R531  # verbatim tokenizer + helpers (mandated reuse)

import io
import json
import math
import random
import time
from collections import Counter, defaultdict

# stdout is already wrapped utf-8/errors=replace by the r531 import's
# module-level TextIOWrapper; re-wrapping the same buffer would orphan that
# wrapper, whose GC __del__ closes the shared buffer (I/O on closed file).

SEED = 540
random.seed(SEED)  # re-seed AFTER the r531 import (which seeds 531 at import)

B_PERM = 5000      # length-over-type shuffles, (a)+(b)   [task: >=5000]
B_BOOT = 1000      # document bootstrap replicates        [R531 convention]
B_SIGN = 2000      # sign-slot shuffles, (c)              [task: >=2000]
B_INSITU = 2000    # token-across-document shuffles, (d1)
B_TAG = 5000       # tag site-assignment shuffles, (d2)   [task: >=2000]

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r540_zipf_abbreviation_economy_results.txt"

OPERATORS = R531.OPERATORS          # KU-RO KI-RO PO-TO-KU-RO SA-RA2 A-DU
RELIGIOUS = R531.RELIGIOUS          # 5 libation-formula words
SEALING_TAGS = R531.SEALING_TAGS    # I-RA2 SI-KA
CLOSED_ALL = R531.CLOSED_ALL
FUNC10 = OPERATORS | RELIGIOUS      # operator+formula functional stratum
FUNC12 = CLOSED_ALL                 # + the 2 multi-sign sealing tags

pct = R531.pct
mean_sd = R531.mean_sd

LEN_CAP = 10   # exclude the >=10-sign run-together outliers (R463/R531 flag)

_LINES: list[str] = []
_T0 = time.time()


def w(s: str = "") -> None:
    _LINES.append(s)


def log(s: str) -> None:
    print(f"[{time.time()-_T0:7.1f}s] {s}", flush=True)


def wwrap(text: str, indent: str = "  ") -> None:
    line = indent
    for tok in text.split():
        if len(line) + len(tok) + 1 > 76:
            w(line)
            line = indent + tok
        else:
            line += ("" if line == indent else " ") + tok
    if line.strip():
        w(line)


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def fmt(x, spec="+.3f", na="   n/a"):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return na
    return format(x, spec)


# ===========================================================================
# 1. LOAD (R531 tokenizer, verbatim via import; order-preserving streams)
# ===========================================================================
def load_docs_full():
    with open(INSCR_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    docs = []
    class_counts = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        stream = []  # ordered content tokens (cls, token)
        for word in tw:
            s = str(word).strip()
            cls = R531.classify_word(s)
            class_counts[cls] += 1
            if cls == "SYL":
                stream.append(("SYL", "-".join(R531.word_to_signs(s))))
            elif cls in ("LOGO", "NUM", "RAW", "OTHER"):
                stream.append((cls, s))
        docs.append({
            "tid": tid,
            "support": str(rec.get("support") or "").strip(),
            "site": str(rec.get("site") or "").strip(),
            "stream": stream,
            "syl": [t for c, t in stream if c == "SYL"],
        })
    return docs, class_counts


_SIGNS_CACHE: dict[str, tuple] = {}


def signs_of(t: str) -> tuple:
    tup = _SIGNS_CACHE.get(t)
    if tup is None:
        tup = tuple(t.split("-"))
        _SIGNS_CACHE[t] = tup
    return tup


def tlen(t: str) -> int:
    return len(signs_of(t))


# ===========================================================================
# 2. STATS HELPERS
# ===========================================================================
def avg_ranks(vals):
    n = len(vals)
    idx = sorted(range(n), key=vals.__getitem__)
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        vi = vals[idx[i]]
        while j + 1 < n and vals[idx[j + 1]] == vi:
            j += 1
        r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[idx[k]] = r
        i = j + 1
    return ranks


def spearman(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    rx = avg_ranks(xs)
    ry = avg_ranks(ys)
    m = (n + 1) / 2.0
    sxx = sum((a - m) ** 2 for a in rx)
    syy = sum((b - m) ** 2 for b in ry)
    if sxx <= 0 or syy <= 0:
        return None
    sxy = sum((a - m) * (b - m) for a, b in zip(rx, ry))
    return sxy / math.sqrt(sxx * syy)


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx = mean(xs)
    my = mean(ys)
    sxx = sum((a - mx) ** 2 for a in xs)
    syy = sum((b - my) ** 2 for b in ys)
    if sxx <= 0 or syy <= 0:
        return None
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    return sxy / math.sqrt(sxx * syy)


# ===========================================================================
# 3. STRATA
# ===========================================================================
def table_from_counter(cnt, multi_only=False, min_f=1, include=None,
                       exclude=None):
    """(lengths, freqs) over types in a frequency Counter, LEN_CAP applied."""
    Ls, Fs = [], []
    for t, c in cnt.items():
        L = tlen(t)
        if L >= LEN_CAP:
            continue
        if multi_only and L < 2:
            continue
        if c < min_f:
            continue
        if include is not None and t not in include:
            continue
        if exclude is not None and t in exclude:
            continue
        Ls.append(float(L))
        Fs.append(float(c))
    return Ls, Fs


def abbrev_perm(Ls, Fs, B):
    """Observed Spearman rho(L,f) + permutation p (shuffle lengths over
    types): two-sided and one-sided (abbreviation predicts rho<0).  The same
    shuffles also test the usage-compression delta = typeMean - tokenMean
    (one-sided: delta>=obs) for section (b)."""
    n = len(Ls)
    if n < 3:
        return None
    rl = avg_ranks(Ls)
    rf = avg_ranks(Fs)
    m = (n + 1) / 2.0
    rlc = [a - m for a in rl]
    rfc = [b - m for b in rf]
    sxx = sum(a * a for a in rlc)
    syy = sum(b * b for b in rfc)
    if sxx <= 0 or syy <= 0:
        return None
    norm = math.sqrt(sxx * syy)
    rho_obs = sum(a * b for a, b in zip(rlc, rfc)) / norm
    W = float(sum(Fs))
    type_mean = mean(Ls)
    tok_mean = sum(l * f for l, f in zip(Ls, Fs)) / W
    delta_obs = type_mean - tok_mean
    pair = list(zip(rlc, Ls))
    c_abs = 1
    c_neg = 1
    c_dge = 1
    for _ in range(B):
        random.shuffle(pair)
        s_r = 0.0
        s_t = 0.0
        for (a, l), f, b in zip(pair, Fs, rfc):
            s_r += a * b
            s_t += l * f
        rho_p = s_r / norm
        if abs(rho_p) >= abs(rho_obs) - 1e-12:
            c_abs += 1
        if rho_p <= rho_obs + 1e-12:
            c_neg += 1
        if (type_mean - s_t / W) >= delta_obs - 1e-12:
            c_dge += 1
    r_pear = pearson(Ls, [math.log10(f) for f in Fs])
    return {
        "V": n, "N": int(W), "rho": rho_obs,
        "p_two": c_abs / (B + 1), "p_neg": c_neg / (B + 1),
        "pearson_logf": r_pear,
        "type_mean": type_mean, "tok_mean": tok_mean,
        "delta": delta_obs, "p_delta": c_dge / (B + 1),
    }


def boot_strata(universe, specs, B, label, pair_keys=None):
    """Document bootstrap (R531 machinery): resample docs with replacement,
    rebuild the type-frequency table, recompute rho and delta per stratum.
    pair_keys=(kA,kB) additionally records per-replicate rho differences."""
    res = {k: {"rho": [], "delta": []} for k, _ in specs}
    fails = Counter()
    diffs = []
    M = len(universe)
    for b in range(B):
        cnt = Counter()
        for _ in range(M):
            for t in universe[random.randrange(M)]:
                cnt[t] += 1
        rep = {}
        for k, kw in specs:
            Ls, Fs = table_from_counter(cnt, **kw)
            r = spearman(Ls, Fs)
            if r is None or len(Ls) < 5:
                fails[k] += 1
                rep[k] = None
                continue
            W = sum(Fs)
            d = mean(Ls) - sum(l * f for l, f in zip(Ls, Fs)) / W
            res[k]["rho"].append(r)
            res[k]["delta"].append(d)
            rep[k] = r
        if pair_keys:
            a, bk = pair_keys
            if rep.get(a) is not None and rep.get(bk) is not None:
                diffs.append(rep[a] - rep[bk])
        if (b + 1) % 250 == 0:
            log(f"  doc-bootstrap[{label}] {b+1}/{B}")
    return res, fails, diffs


# ===========================================================================
# 4. SIGN-LEVEL ECONOMY (c)
# ===========================================================================
def sign_tables(lex):
    """lex: list of (signs_tuple, type_freq).  Returns per-sign vectors:
    token-weighted frequency F and mean token word-length M; type-slot
    frequency Ft and mean type word-length Mt."""
    F = defaultdict(float)
    FL = defaultdict(float)
    Ft = defaultdict(int)
    FtL = defaultdict(float)
    for signs, f in lex:
        L = float(len(signs))
        for s in signs:
            F[s] += f
            FL[s] += f * L
            Ft[s] += 1
            FtL[s] += L
    sigs = sorted(F)
    Fv = [F[s] for s in sigs]
    Mv = [FL[s] / F[s] for s in sigs]
    Ftv = [float(Ft[s]) for s in sigs]
    Mtv = [FtL[s] / Ft[s] for s in sigs]
    return sigs, Fv, Mv, Ftv, Mtv


def sign_econ(lex, B, label):
    """Null: shuffle the pooled multiset of sign occurrences over the
    lexicon's sign slots, preserving every word length and type frequency.
    One-sided economy p = P(rho_null <= rho_obs); the null distribution is
    reported because it is NOT centred on zero (structural coupling)."""
    sigs, Fv, Mv, Ftv, Mtv = sign_tables(lex)
    rho_tok = spearman(Fv, Mv)
    rho_typ = spearman(Ftv, Mtv)
    pool = [s for signs, _ in lex for s in signs]
    shapes = [(len(signs), f) for signs, f in lex]
    nt, ny = [], []
    c_t_le = 1
    c_y_le = 1
    for b in range(B):
        random.shuffle(pool)
        i = 0
        newlex = []
        for L, f in shapes:
            newlex.append((tuple(pool[i:i + L]), f))
            i += L
        _, Fp, Mp, Ftp, Mtp = sign_tables(newlex)
        rt = spearman(Fp, Mp)
        ry = spearman(Ftp, Mtp)
        if rt is None or ry is None:
            continue
        nt.append(rt)
        ny.append(ry)
        if rt <= rho_tok + 1e-12:
            c_t_le += 1
        if ry <= rho_typ + 1e-12:
            c_y_le += 1
        if (b + 1) % 500 == 0:
            log(f"  sign-null[{label}] {b+1}/{B}")
    return {
        "n_signs": len(sigs),
        "rho_tok": rho_tok, "null_tok": nt, "p_tok": c_t_le / (len(nt) + 1),
        "rho_typ": rho_typ, "null_typ": ny, "p_typ": c_y_le / (len(ny) + 1),
    }


# ===========================================================================
# 5. IN-SITU TRUNCATION (d1)
# ===========================================================================
def count_pref_suf(distinct_types):
    """Count (full, short) sign-prefix and sign-suffix pairs among distinct
    types (LEN_CAP-filtered), bucketed by first/last sign for speed."""
    pref = 0
    suf = 0
    by_first = defaultdict(list)
    by_last = defaultdict(list)
    for t in distinct_types:
        s = signs_of(t)
        if len(s) >= LEN_CAP:
            continue
        by_first[s[0]].append(s)
        by_last[s[-1]].append(s)
    for bucket in by_first.values():
        if len(bucket) < 2:
            continue
        for a in bucket:
            la = len(a)
            for b in bucket:
                lb = len(b)
                if lb < la and a[:lb] == b:
                    pref += 1
    for bucket in by_last.values():
        if len(bucket) < 2:
            continue
        for a in bucket:
            la = len(a)
            for b in bucket:
                lb = len(b)
                if lb < la and a[la - lb:] == b:
                    suf += 1
    return pref, suf


# ===========================================================================
# 6. SEALING-TAG-INITIAL TEST (d2)
# ===========================================================================
def tag_test(units, type_sites_map, B, baseline, min_site_types=5):
    """units: list of (sign, site) tag units.  For each unit: x = share of
    multi-sign types attested at that site whose INITIAL sign is the tag's
    sign; y = baseline share ('loo' = over types attested at OTHER sites;
    'corpus' = over all types).  T = mean(x - y).  Null: shuffle the signs
    over the units' site slots (B perms).  Also tracks coverage C = share of
    units whose sign initiates >=1 same-site type."""
    site_types = defaultdict(set)
    for t, ss in type_sites_map.items():
        for q in ss:
            site_types[q].add(t)
    elig = {q for q in {u[1] for u in units}
            if len(site_types.get(q, ())) >= min_site_types}
    use = [(s, q) for s, q in units if q in elig]
    dropped = len(units) - len(use)
    if len(use) < 10:
        return {"skip": f"only {len(use)} usable units"}
    usites = sorted({q for _, q in use})
    usigns = sorted({s for s, _ in use})
    xtab = {}
    ytab = {}
    for q in usites:
        ts = site_types[q]
        ini = Counter(signs_of(t)[0] for t in ts)
        for s in usigns:
            xtab[(q, s)] = ini.get(s, 0) / len(ts)
        if baseline == "loo":
            loo = [t for t, ss in type_sites_map.items() if ss - {q}]
            ini2 = Counter(signs_of(t)[0] for t in loo)
            for s in usigns:
                ytab[(q, s)] = (ini2.get(s, 0) / len(loo)) if loo else 0.0
    if baseline == "corpus":
        allt = list(type_sites_map)
        ini2 = Counter(signs_of(t)[0] for t in allt)
        for q in usites:
            for s in usigns:
                ytab[(q, s)] = ini2.get(s, 0) / len(allt)
    nu = len(use)
    T_obs = sum(xtab[(q, s)] - ytab[(q, s)] for s, q in use) / nu
    C_obs = sum(1 for s, q in use if xtab[(q, s)] > 0) / nu
    slots = [q for _, q in use]
    sgs = [s for s, _ in use]
    c_ge = 1
    c_le = 1
    cc_ge = 1
    nulls = []
    for _ in range(B):
        random.shuffle(sgs)
        tt = 0.0
        cv = 0
        for s, q in zip(sgs, slots):
            tt += xtab[(q, s)] - ytab[(q, s)]
            if xtab[(q, s)] > 0:
                cv += 1
        tt /= nu
        nulls.append(tt)
        if tt >= T_obs - 1e-15:
            c_ge += 1
        if tt <= T_obs + 1e-15:
            c_le += 1
        if cv / nu >= C_obs - 1e-15:
            cc_ge += 1
    return {
        "T": T_obs, "p_ge": c_ge / (B + 1), "p_le": c_le / (B + 1),
        "null_mean": mean(nulls), "null_lo": pct(nulls, 2.5),
        "null_hi": pct(nulls, 97.5),
        "C": C_obs, "pC_ge": cc_ge / (B + 1),
        "n_units": nu, "n_sites": len(usites), "n_signs": len(usigns),
        "dropped": dropped, "degenerate": len(usites) < 2,
    }


# ===========================================================================
# 7. MAIN
# ===========================================================================
def main():
    docs, class_counts = load_docs_full()
    log("corpus loaded")

    full_docs = [d for d in docs if d["syl"]]
    tab_docs = [d for d in full_docs if d["support"] == "Tablet"]
    lib_docs = [d for d in full_docs if d["support"] == "Stone vessel"]

    full_syl = [d["syl"] for d in full_docs]
    tab_syl = [d["syl"] for d in tab_docs]
    lib_syl = [d["syl"] for d in lib_docs]

    cnt_full = Counter(t for d in full_syl for t in d)
    cnt_tab = Counter(t for d in tab_syl for t in d)
    cnt_lib = Counter(t for d in lib_syl for t in d)

    # ---------------- header --------------------------------------------
    w("=" * 78)
    w("R540 -- ZIPF'S LAW OF ABBREVIATION AND FREQUENCY-FORM ECONOMY")
    w("        (quantitative-linguistics part 2; companion to R531)")
    w("=" * 78)
    w("")
    wwrap("NEW vs prior rounds: R531 fitted Zipf-Mandelbrot/Heaps/"
          "Menzerath-Altmann/burstiness but never frequency-vs-length; R463 "
          "was entropy-based; R530 classified the single-sign mass as "
          "AMBIG (abbreviation OR word tag) without testing it; R460 "
          "profiled nodule tag behaviour without an initial-correspondence "
          "test. R540 adds (a) the law of abbreviation with register and "
          "functional stratification, (b) token-level usage compression, "
          "(c) sign-level frequency-form economy under a length-preserving "
          "slot-shuffle null, (d) an in-situ repetition-compression census "
          "and the propose-and-test of the ABBREVIATION hypothesis for "
          "single-sign sealing tags (tag sign = initial of locally attested "
          "full words?), and (e) a synthesis with R531's two-population "
          "reading.")
    w("")
    wwrap("FIREWALL: corpus/register-level claims only; no affiliation "
          "claim; no phonetic reading. The sealing-tag result is a "
          "CLASS-LEVEL practice claim about the tag population as a whole "
          "and licenses no reading of any specific tag.")
    w("")
    w(f"Seed={SEED}; B_perm={B_PERM} (a,b), B_boot={B_BOOT} (docs), "
      f"B_sign={B_SIGN} (c), B_insitu={B_INSITU} (d1), B_tag={B_TAG} (d2).")
    w("")

    # ---------------- section 0 ------------------------------------------
    w("-" * 78)
    w("0. TOKENIZATION + POPULATIONS  (R531 tokenizer imported verbatim)")
    w("-" * 78)
    w("  Word classes over all transliteratedWords tokens:")
    for k in ("SYL", "LOGO", "NUM", "RAW", "OTHER", "SEP"):
        w(f"    {k:<6s}: {class_counts.get(k, 0):>6d}")
    ok = (class_counts.get("SYL") == 2396 and class_counts.get("LOGO") == 1199
          and class_counts.get("NUM") == 1690)
    w(f"  R531/R463 cross-check (SYL=2396, LOGO=1199, NUM=1690): "
      f"{'EXACT MATCH' if ok else '*** MISMATCH -- check parser ***'}")
    w("")
    n_1sign = sum(1 for t in cnt_full if tlen(t) == 1)
    n_1sign_tok = sum(c for t, c in cnt_full.items() if tlen(t) == 1)
    ncap = sum(1 for t in cnt_full if tlen(t) >= LEN_CAP)
    w(f"  Syllabic universe: {len(full_docs)} documents, "
      f"{sum(cnt_full.values())} tokens, {len(cnt_full)} types.")
    w(f"  Single-sign types: {n_1sign} ({n_1sign_tok} tokens) -- the R530")
    w("  AMBIG stratum (abbreviation-or-tag); they are kept in the full")
    w("  strata and removed in the multi-sign sensitivities, because if the")
    w("  abbreviation reading is right they ARE the abbreviation practice,")
    w("  and if the tag reading is right they are not words at all.")
    w(f"  Run-together >= {LEN_CAP}-sign editorial outliers excluded "
      f"throughout: {ncap} types (R463/R531 flag).")
    w(f"  Registers: ADMIN = support 'Tablet' ({len(tab_docs)} docs, "
      f"{sum(cnt_tab.values())} tokens); LIBATION = support 'Stone vessel' "
      f"({len(lib_docs)} docs, {sum(cnt_lib.values())} tokens).")
    w("")
    w("  FUNCTIONAL stratum (R477 closed classes, corpus frequency/length):")
    for t in sorted(FUNC12, key=lambda t: (-cnt_full.get(t, 0), t)):
        cls = ("OPERATOR" if t in OPERATORS else
               "RELIGIOUS" if t in RELIGIOUS else "SEALING-TAG")
        w(f"    {t:<22s} L={tlen(t)}  f={cnt_full.get(t, 0):>3d}  {cls}")
    w("  S5 = operators + libation-formula words (10 types; the task's")
    w("  'operator+formula' stratum); S5b adds the 2 multi-sign sealing")
    w("  tags (12 = R531's CLOSED_ALL).  A-DU is operator/toponym-AMBIGUOUS")
    w("  per R477 and is retained with that flag.")
    w("")

    # ---------------- (a) strata observed + perms -------------------------
    strata = [
        ("S1  FULL corpus (all syllabic types)", cnt_full, dict(), "full"),
        ("S1m FULL, multi-sign types only", cnt_full,
         dict(multi_only=True), "full"),
        ("S2  ADMIN register (tablets)", cnt_tab, dict(), "tab"),
        ("S2m ADMIN, multi-sign only", cnt_tab, dict(multi_only=True), "tab"),
        ("S3  LIBATION register (stone vessels)", cnt_lib, dict(), "lib"),
        ("S3m LIBATION, multi-sign only", cnt_lib,
         dict(multi_only=True), "lib"),
        ("S4  MULTI-ATTESTED non-formula (f>=3, closed out)", cnt_full,
         dict(min_f=3, exclude=CLOSED_ALL), "full"),
        ("S4m MULTI-ATTESTED non-formula, multi-sign", cnt_full,
         dict(min_f=3, exclude=CLOSED_ALL, multi_only=True), "full"),
        ("S5  FUNCTIONAL: operators+formula (10 types)", cnt_full,
         dict(include=FUNC10), "full"),
        ("S5b FUNCTIONAL + sealing tags (12 types)", cnt_full,
         dict(include=FUNC12), "full"),
        ("S6  PN-shaped residual (multi-sign, closed out)", cnt_full,
         dict(multi_only=True, exclude=CLOSED_ALL), "full"),
    ]
    obs = {}
    for nm, cnt, kw, _u in strata:
        Ls, Fs = table_from_counter(cnt, **kw)
        obs[nm] = abbrev_perm(Ls, Fs, B_PERM)
        log(f"observed+perm done: {nm}")

    # ---------------- (a) document bootstrap ------------------------------
    key_of = {nm: nm.split()[0] for nm, _c, _k, _u in strata}
    full_specs = [(key_of[nm], kw) for nm, _c, kw, u in strata if u == "full"]
    tab_specs = [(key_of[nm], kw) for nm, _c, kw, u in strata if u == "tab"]
    lib_specs = [(key_of[nm], kw) for nm, _c, kw, u in strata if u == "lib"]

    log("document bootstrap (full universe) ...")
    boot_full, fails_full, diffs_56 = boot_strata(
        full_syl, full_specs, B_BOOT, "full", pair_keys=("S5", "S6"))
    log("document bootstrap (tablet universe) ...")
    boot_tab, fails_tab, _ = boot_strata(tab_syl, tab_specs, B_BOOT, "tab")
    log("document bootstrap (libation universe) ...")
    boot_lib, fails_lib, _ = boot_strata(lib_syl, lib_specs, B_BOOT, "lib")
    boot_all = {}
    boot_all.update(boot_full)
    boot_all.update(boot_tab)
    boot_all.update(boot_lib)
    fails_all = fails_full + fails_tab + fails_lib

    w("-" * 78)
    w("1. (a) THE LAW OF ABBREVIATION AT WORD LEVEL")
    w("-" * 78)
    wwrap("Per stratum: Spearman rho between type length (signs) and token "
          "frequency over word types (rank-based, hence identical on log "
          "frequency; Pearson r on log10 f shown as a side stat). "
          f"Permutation p from {B_PERM} shuffles of lengths over types "
          "(p_2 two-sided; p_neg one-sided for the abbreviation direction "
          "rho<0). 95% CI from the R531 document bootstrap "
          f"(B={B_BOOT}; resample documents with replacement, rebuild the "
          "type table, recompute rho). Registers are bootstrapped over "
          "their own document universes; S1/S4/S5/S6 share joint draws.")
    w("")
    w("    stratum                                              V     N     rho    p_2     p_neg   r(logf)  boot 95% CI")
    for nm, _c, _k, _u in strata:
        o = obs[nm]
        k = key_of[nm]
        if o is None:
            w(f"    {nm:<50s} (not computable)")
            continue
        bs = boot_all.get(k, {}).get("rho", [])
        ci = (f"[{pct(bs, 2.5):+.3f},{pct(bs, 97.5):+.3f}]" if bs
              else "[   n/a   ]")
        nfail = fails_all.get(k, 0)
        flag = ""
        if o["V"] < 30:
            flag += " [small-N]"
        if nfail:
            flag += f" [{nfail} boot reps failed]"
        w(f"    {nm:<50s} {o['V']:>4d} {o['N']:>5d}  {o['rho']:+.3f}  "
          f"{o['p_two']:.4f}  {o['p_neg']:.4f}  {fmt(o['pearson_logf'])}   "
          f"{ci}{flag}")
    w("")

    # frequency-band descriptive table
    w("  MEAN TYPE LENGTH BY FREQUENCY BAND (descriptive):")
    bands = [(1, 1, "f=1"), (2, 2, "f=2"), (3, 4, "f=3-4"), (5, 9, "f=5-9"),
             (10, 49, "f=10-49"), (50, 10**9, "f>=50")]

    def bandrow(cnt, multi_only, label):
        Ls, Fs = table_from_counter(cnt, multi_only=multi_only)
        out = [label]
        for lo, hi, _lab in bands:
            sub = [l for l, f in zip(Ls, Fs) if lo <= f <= hi]
            out.append(f"{mean(sub):5.2f}({len(sub):>3d})" if sub
                       else "   --     ")
        return out

    hdr = ["stratum"] + [lab for _l, _h, lab in bands]
    w("    " + f"{hdr[0]:<26s}" + "".join(f"{h:>12s}" for h in hdr[1:]))
    for row in (bandrow(cnt_full, False, "S1  full"),
                bandrow(cnt_full, True, "S1m multi-sign"),
                bandrow(cnt_tab, True, "S2m tablets multi-sign"),
                bandrow(cnt_full, True, "S6~ residual+closed")):
        w("    " + f"{row[0]:<26s}" + "".join(f"{c:>12s}" for c in row[1:]))
    w("    (cells: mean length in signs (#types); S6~ row = all multi-sign")
    w("     types -- the closed classes shift only the f>=5 cells)")
    w("")

    # contrast S5 vs S6
    o5 = obs["S5  FUNCTIONAL: operators+formula (10 types)"]
    o6 = obs["S6  PN-shaped residual (multi-sign, closed out)"]
    w("  FUNCTIONAL vs PN-RESIDUAL CONTRAST (joint document draws):")
    if o5 and o6 and diffs_56:
        d0 = o5["rho"] - o6["rho"]
        lo, hi = pct(diffs_56, 2.5), pct(diffs_56, 97.5)
        sig = "EXCLUDES 0" if (lo > 0 or hi < 0) else "includes 0 (NULL)"
        w(f"    rho(S5) - rho(S6) = {o5['rho']:+.3f} - ({o6['rho']:+.3f}) "
          f"= {d0:+.3f}   boot CI [{lo:+.3f},{hi:+.3f}]  {sig}")
        w(f"    ({len(diffs_56)}/{B_BOOT} replicates had both strata "
          f"computable; S5 has only 10 types -- small-N)")
    w("")
    wwrap("EXPECTATION CHECK (stated in advance): in a name-dominated "
          "ledger corpus the aggregate correlation can be absent or "
          "tag-driven while the FUNCTIONAL stratum still shows the law; "
          "the stratified contrast is the finding either way. Read S1 "
          "against S1m (the single-sign tag mass), S5/S5b against S6 (the "
          "functional skeleton against the open onomasticon), and the "
          "registers against each other.")
    w("")

    # ---------------- (b) usage compression -------------------------------
    w("-" * 78)
    w("2. (b) TOKEN-LEVEL ABBREVIATION -- COMPRESSION OF USAGE")
    w("-" * 78)
    wwrap("Mean word length over TYPES vs over TOKENS (token-weighted). "
          "delta = typeMean - tokenMean > 0 means running usage is shorter "
          "than the lexicon: frequent words are short. One-sided "
          "permutation p from the same length-over-type shuffles; 95% CI "
          "from the document bootstrap.")
    w("")
    w("    stratum                                            meanL(type) meanL(token)  delta    p(perm)  boot 95% CI")
    for nm, _c, _k, _u in strata:
        o = obs[nm]
        k = key_of[nm]
        if o is None:
            continue
        bs = boot_all.get(k, {}).get("delta", [])
        ci = (f"[{pct(bs, 2.5):+.3f},{pct(bs, 97.5):+.3f}]" if bs
              else "[   n/a   ]")
        flag = " [small-N]" if o["V"] < 30 else ""
        w(f"    {nm:<50s} {o['type_mean']:7.3f}     {o['tok_mean']:7.3f}   "
          f"{o['delta']:+.3f}   {o['p_delta']:.4f}  {ci}{flag}")
    w("")

    # ---------------- (c) sign-level economy ------------------------------
    w("-" * 78)
    w("3. (c) SIGN-LEVEL FREQUENCY-FORM ECONOMY")
    w("-" * 78)
    wwrap("Are high-frequency SIGNS concentrated in short words? For each "
          "sign: F = its token frequency (sum of type frequency x "
          "within-type multiplicity) and M = token-weighted mean length of "
          "the words containing it; type-level variant uses type counts "
          "and unweighted type lengths. NULL: shuffle the pooled multiset "
          "of sign occurrences over the lexicon's sign slots, preserving "
          "every word length and every type frequency -- the structural "
          "coupling between sign frequency and word length is thus INSIDE "
          "the null, which is therefore not centred on zero. One-sided "
          "economy p = P(rho_null <= rho_obs).")
    w("")
    lex_all = [(signs_of(t), float(c)) for t, c in cnt_full.items()
               if tlen(t) < LEN_CAP]
    lex_ms = [(sg, c) for sg, c in lex_all if len(sg) >= 2]
    res_sign = {}
    for label, lex in (("ALL types (single-sign tags included)", lex_all),
                       ("MULTI-SIGN types only", lex_ms)):
        log(f"sign economy null: {label}")
        res_sign[label] = sign_econ(lex, B_SIGN, label)
    for label, r in res_sign.items():
        w(f"  LEXICON = {label}:")
        w(f"    signs = {r['n_signs']}")
        for tag, rho, nulls, p in (
                ("token-weighted", r["rho_tok"], r["null_tok"], r["p_tok"]),
                ("type-level    ", r["rho_typ"], r["null_typ"], r["p_typ"])):
            nm_, lo_, hi_ = mean(nulls), pct(nulls, 2.5), pct(nulls, 97.5)
            verdict = ("ECONOMY (below null)" if p <= 0.05 else
                       "no excess economy (within null)")
            w(f"    {tag}: rho_obs = {rho:+.3f}   null mean {nm_:+.3f} "
              f"[{lo_:+.3f},{hi_:+.3f}]   p_econ = {p:.4f}   -> {verdict}")
        w("")
    # descriptive top signs
    sigs, Fv, Mv, _Ftv, _Mtv = sign_tables(lex_all)
    order = sorted(range(len(sigs)), key=lambda i: -Fv[i])[:12]
    Ls_all, Fs_all = table_from_counter(cnt_full)
    gm = sum(l * f for l, f in zip(Ls_all, Fs_all)) / sum(Fs_all)
    w(f"  Top signs by token frequency (corpus mean token word-length = "
      f"{gm:.3f} signs):")
    w("    sign     F(tokens)  mean word-length M")
    for i in order:
        w(f"    {sigs[i]:<8s} {Fv[i]:>8.0f}  {Mv[i]:>8.3f}")
    w("")

    # ---------------- (d1) in-situ truncation -----------------------------
    w("-" * 78)
    w("4. (d1) REPETITION COMPRESSION IN SITU -- truncation pairs within "
      "documents")
    w("-" * 78)
    wwrap("If scribes abbreviated repeated mentions, a document should "
          "carry a full word AND a shorter word that is its sign-PREFIX "
          "(dropped final signs), the short form following the full one. "
          "Census of all within-document prefix pairs (suffix pairs as a "
          "directionality control), against a null that shuffles all "
          "syllabic tokens across documents preserving document lengths "
          f"(B={B_INSITU}). The converse practice -- repeating the word IN "
          "FULL -- is censused for comparison.")
    w("")
    pair_rows = []
    obs_pref = 0
    obs_suf = 0
    ordered_pref = 0
    for d in full_docs:
        seq = d["syl"]
        if len(seq) < 2:
            continue
        distinct = [t for t in set(seq) if tlen(t) < LEN_CAP]
        if len(distinct) < 2:
            continue
        firstpos = {}
        for i, t in enumerate(seq):
            firstpos.setdefault(t, i)
        # numeral adjacency per occurrence (from the full content stream)
        stream = d["stream"]
        nxt_num = {}
        for si, (cls, tok) in enumerate(stream):
            if cls != "SYL":
                continue
            nx = stream[si + 1][0] if si + 1 < len(stream) else None
            if nx == "NUM":
                nxt_num[tok] = True
        for a in distinct:
            sa = signs_of(a)
            for b in distinct:
                if a == b:
                    continue
                sb = signs_of(b)
                if len(sb) < len(sa):
                    if sa[:len(sb)] == sb:
                        obs_pref += 1
                        is_ord = firstpos[a] < firstpos[b]
                        if is_ord:
                            ordered_pref += 1
                        pair_rows.append(
                            (d["tid"], d["support"], d["site"], a, b,
                             "full-then-short" if is_ord else
                             "short-then-full",
                             "short+NUM" if nxt_num.get(b) else ""))
                    if sa[len(sa) - len(sb):] == sb:
                        obs_suf += 1
    # null
    sizes = [len(s) for s in full_syl]
    all_toks = [t for s in full_syl for t in s]
    null_pref = []
    null_suf = []
    ge_p = 1
    le_p = 1
    ge_s = 1
    le_s = 1
    for b in range(B_INSITU):
        random.shuffle(all_toks)
        i = 0
        tp = 0
        ts = 0
        for L in sizes:
            seg = all_toks[i:i + L]
            i += L
            if L >= 2:
                ds = set(seg)
                if len(ds) >= 2:
                    p_, s_ = count_pref_suf(ds)
                    tp += p_
                    ts += s_
        null_pref.append(tp)
        null_suf.append(ts)
        if tp >= obs_pref:
            ge_p += 1
        if tp <= obs_pref:
            le_p += 1
        if ts >= obs_suf:
            ge_s += 1
        if ts <= obs_suf:
            le_s += 1
        if (b + 1) % 500 == 0:
            log(f"  in-situ null {b+1}/{B_INSITU}")
    w(f"  Observed within-document truncation pairs: PREFIX = {obs_pref} "
      f"(of which full-then-short in reading order: {ordered_pref}); "
      f"SUFFIX = {obs_suf}.")
    w(f"  Token-shuffle null: PREFIX mean {mean(null_pref):.1f} "
      f"[{pct(null_pref, 2.5):.0f},{pct(null_pref, 97.5):.0f}]  "
      f"p(obs>=null)={ge_p/(B_INSITU+1):.4f}  "
      f"p(obs<=null)={le_p/(B_INSITU+1):.4f}")
    w(f"                      SUFFIX mean {mean(null_suf):.1f} "
      f"[{pct(null_suf, 2.5):.0f},{pct(null_suf, 97.5):.0f}]  "
      f"p(obs>=null)={ge_s/(B_INSITU+1):.4f}  "
      f"p(obs<=null)={le_s/(B_INSITU+1):.4f}")
    w("")
    if pair_rows:
        w("  CANDIDATE CASES (all of them; descriptive, class-level; damage/")
        w("  editorial segmentation can create spurious pairs):")
        w("    doc          support       site            full word          short form   order             note")
        for tid, sup, site, a, b, orde, note in sorted(pair_rows):
            w(f"    {tid:<12s} {sup:<13s} {site:<15s} {a:<18s} {b:<12s} "
              f"{orde:<17s} {note}")
    else:
        w("  CANDIDATE CASES: none found.")
    w("")
    # exact-repeat census
    rep_pairs = 0
    rep_tokens = 0
    rep_by_sup = Counter()
    for d in full_docs:
        cc = Counter(d["syl"])
        for t, c in cc.items():
            if c >= 2 and tlen(t) < LEN_CAP:
                rep_pairs += 1
                rep_tokens += c - 1
                rep_by_sup[d["support"] or "?"] += 1
    w(f"  CONVERSE PRACTICE -- exact repetition in full: {rep_pairs} "
      f"(document,type) cases with >=2 identical mentions "
      f"({rep_tokens} extra mentions), by support: "
      f"{dict(rep_by_sup.most_common(5))}.")
    w("")

    # ---------------- (d2) sealing-tag-initial test ------------------------
    w("-" * 78)
    w("5. (d2) THE SEALING-TAG-INITIAL TEST  (propose-and-test)")
    w("-" * 78)
    wwrap("HYPOTHESIS UNDER TEST: the single-sign sealing tags are "
          "ABBREVIATIONS -- initials -- of full words in local use "
          "(names/words attested at the same site). R530 left this mass "
          "deliberately AMBIG (1126 single-sign tokens = 21% of content; "
          "on nodules 599 with only 1 numeral-quantified, i.e. bare "
          "identity tags, vs tablets where 52% are quantified ledger "
          "abbreviations); R460 showed the multi-sign Wa tags behave as "
          "seal identities. TEST: for each single-sign tag token on a "
          "sealing support (Nodule/Roundel/Sealing), x = share of "
          "multi-sign syllabic types attested at the SAME SITE whose "
          "initial sign is the tag's sign; y = baseline share (PRIMARY: "
          "leave-one-site-out, i.e. over types attested at OTHER sites; "
          "V0 = plain corpus share, the literal task spec). T = mean(x-y). "
          "NULL: shuffle the tag signs over the tags' site slots "
          f"(B={B_TAG}); one-sided p_ge for better-than-chance matching. "
          "Coverage C = share of tags whose sign begins >=1 same-site "
          "type. CLASS-LEVEL only.")
    w("")
    SEAL_SUPPORTS = {"Nodule", "Roundel", "Sealing"}
    tags_all = []
    for d in docs:
        if d["support"] not in SEAL_SUPPORTS:
            continue
        for t in d["syl"]:
            if tlen(t) == 1:
                tags_all.append((t, d["site"], d["support"]))
    tag_site_cnt = Counter(q for _s, q, _u in tags_all)
    tag_sign_cnt = Counter(s for s, _q, _u in tags_all)
    w(f"  TAG CENSUS: {len(tags_all)} single-sign syllabic tokens on "
      f"sealing supports; {len(tag_sign_cnt)} distinct signs; "
      f"{len(tag_site_cnt)} sites.")
    w("    tags by site   : " + ", ".join(
        f"{q or '?'} {c}" for q, c in tag_site_cnt.most_common()))
    w("    top tag signs  : " + ", ".join(
        f"{s} {c}" for s, c in tag_sign_cnt.most_common(12)))
    w("")
    # word universes
    type_sites = defaultdict(set)
    type_sites_tab = defaultdict(set)
    for d in docs:
        for t in set(d["syl"]):
            if 2 <= tlen(t) < LEN_CAP:
                type_sites[t].add(d["site"])
                if d["support"] == "Tablet":
                    type_sites_tab[t].add(d["site"])
    w(f"  WORD UNIVERSE: {len(type_sites)} multi-sign syllabic types "
      f"(any support); tablet-attested subset: {len(type_sites_tab)} types.")
    w("")
    units_tok = [(s, q) for s, q, _u in tags_all]
    units_nod = [(s, q) for s, q, u in tags_all if u == "Nodule"]
    units_typ = sorted({(s, q) for s, q in units_tok})
    units_noHT = [(s, q) for s, q in units_tok if q != "Haghia Triada"]
    variants = [
        ("PRIMARY  token units, all-support universe, LOO baseline",
         units_tok, type_sites, "loo"),
        ("V0 literal spec: corpus baseline (else as PRIMARY)",
         units_tok, type_sites, "corpus"),
        ("V2 (sign,site) units once each, LOO",
         units_typ, type_sites, "loo"),
        ("V3 tablet-attested word universe, LOO",
         units_tok, type_sites_tab, "loo"),
        ("V4 nodule-support tags only, LOO",
         units_nod, type_sites, "loo"),
        ("V5 tags outside Haghia Triada only, LOO",
         units_noHT, type_sites, "loo"),
    ]
    res_tag = {}
    for label, units, uni, basel in variants:
        log(f"tag test: {label}")
        res_tag[label] = tag_test(units, uni, B_TAG, basel)
    w("    variant                                                   units sites  T=mean(x-y)  null mean [95%]          p_ge     p_le    coverage C (p_ge)")
    for label, _u, _un, _b in variants:
        r = res_tag[label]
        if "skip" in r:
            w(f"    {label:<57s} SKIPPED: {r['skip']}")
            continue
        flag = " [DEGENERATE: 1 site -> no contrast]" if r["degenerate"] else ""
        if r["dropped"]:
            flag += f" [{r['dropped']} tags at small sites dropped]"
        w(f"    {label:<57s} {r['n_units']:>5d} {r['n_sites']:>4d}   "
          f"{r['T']:+8.4f}   {r['null_mean']:+8.4f} "
          f"[{r['null_lo']:+.4f},{r['null_hi']:+.4f}]  {r['p_ge']:.4f}  "
          f"{r['p_le']:.4f}   {r['C']:.3f} ({r['pC_ge']:.4f}){flag}")
    w("")
    # per-sign descriptive rows (PRIMARY setting)
    site_types_map = defaultdict(set)
    for t, ss in type_sites.items():
        for q in ss:
            site_types_map[q].add(t)
    w("  PER-SIGN DESCRIPTIVE ROWS (PRIMARY setting; top tag signs):")
    w("    sign   #tags  #sites   mean x(same-site)   mean y(LOO)   lift")
    for s, c in tag_sign_cnt.most_common(12):
        rows = [(s2, q) for s2, q in units_tok if s2 == s
                and len(site_types_map.get(q, ())) >= 5]
        if not rows:
            continue
        xs = []
        ys = []
        for _s2, q in rows:
            ts = site_types_map[q]
            xs.append(sum(1 for t in ts if signs_of(t)[0] == s) / len(ts))
            loo = [t for t, ss in type_sites.items() if ss - {q}]
            ys.append(sum(1 for t in loo if signs_of(t)[0] == s) / len(loo))
        w(f"    {s:<6s} {len(rows):>5d} {len(set(q for _x, q in rows)):>6d}"
          f"   {mean(xs):>10.4f}        {mean(ys):>10.4f}  {mean(xs)-mean(ys):+8.4f}")
    w("")
    prim = res_tag[variants[0][0]]
    if "skip" not in prim:
        if prim["degenerate"]:
            verdict = ("UNPOWERED: effectively a single site carries the "
                       "tags; the permutation has no site contrast.")
        elif prim["p_ge"] <= 0.05 and all(
                ("skip" in r) or r["degenerate"] or r["p_ge"] <= 0.10
                for r in res_tag.values()):
            verdict = ("POSITIVE (class-level): sealing-tag signs match "
                       "local word initials beyond chance -- consistent "
                       "with an initial-abbreviation practice.")
        elif prim["p_ge"] <= 0.05:
            verdict = ("WEAK/UNSTABLE: primary p<=0.05 but not robust "
                       "across variants; treat as unproven.")
        else:
            verdict = ("NULL: tag signs do NOT match local word initials "
                       "beyond chance at this granularity -- the "
                       "initial-abbreviation hypothesis for sealing tags "
                       "gains no support (fully reportable propose-and-test "
                       "null; locality coarser than 'site', e.g. a single "
                       "archive's internal code, remains untested).")
        w(f"  VERDICT (d2): {verdict}")
        wwrap("Caveats: tag tokens cluster by scribe/series (R460: "
              "dedicated hands write runs of one tag), so token-level "
              "units overstate independence -- V2 (one unit per sign-site "
              "pair) is the conservative reading. Site is the finest "
              "locality available corpus-wide; HT dominance limits the "
              "contrast (V5 isolates non-HT tags). No individual tag is "
              "read.")
    w("")

    # ---------------- (e) synthesis ---------------------------------------
    w("=" * 78)
    w("6. (e) SYNTHESIS WITH R531 -- does abbreviation reinforce the "
      "two-population picture?")
    w("=" * 78)
    w("")
    o1 = obs["S1  FULL corpus (all syllabic types)"]
    o1m = obs["S1m FULL, multi-sign types only"]
    o2 = obs["S2  ADMIN register (tablets)"]
    o2m = obs["S2m ADMIN, multi-sign only"]
    o3 = obs["S3  LIBATION register (stone vessels)"]
    o4 = obs["S4  MULTI-ATTESTED non-formula (f>=3, closed out)"]
    o5b = obs["S5b FUNCTIONAL + sealing tags (12 types)"]
    rs_all = res_sign["ALL types (single-sign tags included)"]
    rs_ms = res_sign["MULTI-SIGN types only"]

    w("  SIDE BY SIDE (point estimates; tests in the sections):")
    w(f"   * Word-level abbreviation rho: full {fmt(o1['rho'] if o1 else None)}"
      f" -> multi-sign {fmt(o1m['rho'] if o1m else None)}; tablets "
      f"{fmt(o2['rho'] if o2 else None)} -> {fmt(o2m['rho'] if o2m else None)};"
      f" libation {fmt(o3['rho'] if o3 else None)};")
    w(f"     multi-attested {fmt(o4['rho'] if o4 else None)}; functional "
      f"{fmt(o5['rho'] if o5 else None)} (+tags {fmt(o5b['rho'] if o5b else None)});"
      f" PN residual {fmt(o6['rho'] if o6 else None)}.")
    w(f"   * Usage compression delta (type-token mean length): full "
      f"{fmt(o1['delta'] if o1 else None)}; functional "
      f"{fmt(o5['delta'] if o5 else None)}; residual "
      f"{fmt(o6['delta'] if o6 else None)}.")
    w(f"   * Sign economy p_econ: all-lexicon token-level {rs_all['p_tok']:.4f};"
      f" multi-sign token-level {rs_ms['p_tok']:.4f}.")
    if "skip" not in prim:
        w(f"   * Sealing-tag-initial: T={prim['T']:+.4f}, p_ge={prim['p_ge']:.4f}"
          f" ({prim['n_units']} tags, {prim['n_sites']} sites).")
    w(f"   * In-situ truncation: {obs_pref} prefix pairs vs null "
      f"{mean(null_pref):.1f}; exact full repeats {rep_pairs}.")
    w("")
    wwrap("READ AGAINST R531: R531 typed the corpus as a thin, evenly "
          "dispersed functional skeleton (operators/formula) carrying an "
          "open, bursty onomasticon (Heaps beta~0.88, ZM s=0.88, hapax "
          "~80%). The law of abbreviation is the economy-side probe of the "
          "same split: a functional stratum under heavy reuse should have "
          "been compressed (short, frequent), while an open inventory of "
          "one-off names has no frequency gradient for length to track -- "
          "its types are nearly all hapax, so no abbreviation pressure is "
          "even measurable. Whatever the stratified table shows, the "
          "DESCRIPTIVE layer above quantifies exactly where in the "
          "lexicon frequency buys shortness, and the (d2) test asks "
          "whether the writing system's most radical shortening device -- "
          "the single-sign tag -- is lexically anchored (initials) or a "
          "non-lexical identity code.")
    w("")

    # ---------------- bottom line -----------------------------------------
    w("=" * 78)
    w("7. BOTTOM LINE")
    w("=" * 78)
    parts = []
    if o1 and o1m:
        parts.append(
            f"On {o1['N']} syllabic tokens ({o1['V']} types) the corpus shows "
            f"a word-level frequency-length correlation of rho={o1['rho']:+.2f} "
            f"(perm p_neg={o1['p_neg']:.4f}); with the single-sign tag mass "
            f"removed (multi-sign types only) it is rho={o1m['rho']:+.2f} "
            f"(p_neg={o1m['p_neg']:.4f}).")
    if o5 and o6:
        parts.append(
            f"The functional stratum (operators+formula, 10 types, small-N) "
            f"gives rho={o5['rho']:+.2f} (p_neg={o5['p_neg']:.4f}) against "
            f"rho={o6['rho']:+.2f} (p_neg={o6['p_neg']:.4f}) for the "
            f"PN-shaped residual.")
    parts.append(
        f"Usage compression: token-weighted mean word length "
        f"{o1['tok_mean']:.2f} vs type mean {o1['type_mean']:.2f} signs "
        f"(delta={o1['delta']:+.2f}, p={o1['p_delta']:.4f}).")
    parts.append(
        f"Sign-level economy beyond the length-preserving null: "
        f"all-lexicon p_econ={rs_all['p_tok']:.4f}, multi-sign "
        f"p_econ={rs_ms['p_tok']:.4f}.")
    parts.append(
        f"In-situ truncation of repeated mentions: {obs_pref} candidate "
        f"prefix pairs corpus-wide (null {mean(null_pref):.1f}); repeated "
        f"mentions are instead written in full ({rep_pairs} exact-repeat "
        f"cases).")
    if "skip" not in prim:
        parts.append(
            f"Sealing-tag-initial propose-and-test: T={prim['T']:+.4f} "
            f"(null {prim['null_mean']:+.4f}), p_ge={prim['p_ge']:.4f} -- "
            + ("a class-level POSITIVE." if prim['p_ge'] <= 0.05 and not
               prim['degenerate'] else "a reportable NULL/unpowered result.")
        )
    parts.append(
        "All claims are corpus/register-level; the tag result is "
        "class-level practice, no individual tag is read; no affiliation "
        "claim.")
    wwrap(" ".join(parts))
    w("")
    w("=" * 78)
    w("END R540")
    w("=" * 78)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")
    log(f"results written to {OUT_PATH}")


if __name__ == "__main__":
    main()
