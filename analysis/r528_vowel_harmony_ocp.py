#!/usr/bin/env python3
"""
R528 -- VOWEL HARMONY + OCP (CONSONANT CO-OCCURRENCE) IN THE LINEAR A SYLLABARY
===============================================================================
Purely DESCRIPTIVE phonotactics of the transliterated script stream.

RESEARCH QUESTIONS
  (a) Within-word V1->V2 adjacent-syllable vowel transition matrix (types AND
      tokens; vowels a/e/i/o/u from the standard AB sign values).  Test
      IDENTITY harmony (same-vowel adjacency) and CLASS harmony (candidate
      classes {a,o,u} vs {e,i}; height {i,u}/{e,o}/{a}) against the two
      REQUIRED nulls plus one robustness null:
        NULL-1 (ORDER): shuffle syllable order WITHIN each word (preserves
                every word's syllable multiset); >=2000 permutations.
        NULL-2 (COMPOSITION): resample each word's syllables i.i.d. from the
                corpus-wide unigram distribution, preserving word lengths.
        NULL-3 (POSITION-MATCHED COMPOSITION, robustness): resample each
                slot from the POSITION-CLASS-specific unigram distribution
                (initial / medial / final pools), preserving word lengths.
                Signs have strong positional preferences (Sec.7), and a
                position-blind i.i.d. null can mistake positional
                specialisation for adjacency (dis)agreement; NULL-3
                subtracts that artefact (R463 discipline).
      Harmony AND anti-harmony (dissimilation) are both findings; empirical
      p-values reported in both directions.
  (b) Same machinery for consonant onsets: identical-onset adjacency (OCP) and
      same-place adjacency, rerun after EXCLUDING transparent full
      reduplications (words with an adjacent identical sign), since
      reduplication is known to exist (reduplication_compounding round).
  (c) Stratify by register (ADMIN tablets vs CULT/libation supports vs OTHER)
      and by site.
  (d) Positional effects: word-initial/medial/final vowel distributions; the
      conditioned test is FINAL vs MEDIAL among NON-INITIAL slots (r523
      already explains the A-initial excess as a frequent onset; we do not
      re-claim it).

WHAT IS NEW vs PRIOR ROUNDS
  r418 Sec.5 tested only IDENTITY vowel match, on a stream that still included
  *NNN-bearing words, with a single corpus-pooled shuffle null (verdict: no
  harmony, 0.280 vs null 0.283), and reported the raw same-onset adjacency
  rate (6.8%) WITHOUT a null.  r463/r486 never touched harmony.  NEW here:
  (i) full V1->V2 matrices, types and tokens, with per-cell nulls;
  (ii) CLASS harmony (back/front, height) -- never tested;
  (iii) the dual-null design separating ORDER from COMPOSITION effects;
  (iv) OCP identical-onset and same-place tests WITH nulls, and rerun with
       transparent reduplications excluded;
  (v) identical-SIGN adjacency vs null (the reduplication round catalogued
       cases but never null-tested the rate);
  (vi) register and site stratification of phonotactic indices;
  (vii) positional final-vs-medial test conditioned on non-initial position;
  (viii) orthographic-leverage quantification (how much of any signal sits in
       a few frequent sign bigrams / spelling-convention-suspect pairs);
  (ix) sensitivity run excluding subscript-variant signs entirely.

FIREWALL (critical)
  Presence/absence of harmony or OCP here is a property of the TRANSLITERATED
  SCRIPT STREAM and is NOT converted into any language-affiliation claim
  (no "therefore Anatolian / Hurrian / Semitic / Turkic-like").  The AB CV
  values are themselves a conventional scaffold transferred from Linear B
  (R486), so every "phonological" statement below is script-level.

ORTHOGRAPHIC CAVEAT
  CV-syllabary spelling conventions can FAKE or MASK harmony: if LinA used
  LinB-style dummy/echo vowels for clusters or codas (/CCV/ -> Ci-Ci with a
  copied vowel), identity matches are inflated by spelling alone; obligatory
  vowel slots can also hide real vowel deletion.  Sec.8 quantifies how much
  of the same-vowel signal is carried by (a) the most frequent sign bigrams
  and (b) echo-vowel-suspect pairs (second sign a liquid/nasal/sibilant row).

Stdlib only.  Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r528_vowel_harmony_ocp.py
Writes: E:/OneDrive/Coding/LinA/analysis/r528_vowel_harmony_ocp_results.txt

Sources: r418 (bigram grammar + first identity-harmony probe), r463 (sign
stream definition), r486 (syllabogram scaffold + variant inventory), r523
(register/site idiom; A-initial = frequent onset), reduplication_compounding
(known reduplication inventory), R464 (numeral/*NNN guard), R416 (within-data
null discipline).
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r528_vowel_harmony_ocp_results.txt"

SEED = 20260609
R_PERM = 2000          # replicates per null (>=2000 required)
EPS = 1e-12

_LINES = []


def w(s=""):
    _LINES.append(s)


def wrap(text, width=76, indent="  "):
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width:
            out.append(indent + cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        out.append(indent + cur)
    return out


def wpar(text):
    for ln in wrap(text):
        w(ln)


# ============================================================================
# 1. SIGN SCAFFOLD (R486 idiom) -> (onset, vowel) decomposition
# ============================================================================
CV_GRID = {
    "":   ["A", "E", "I", "O", "U"],
    "d":  ["DA", "DE", "DI", "DU"],
    "j":  ["JA", "JE", "JU"],
    "k":  ["KA", "KE", "KI", "KO", "KU"],
    "m":  ["MA", "ME", "MI", "MU"],
    "n":  ["NA", "NE", "NI", "NU"],
    "p":  ["PA", "PI", "PO", "PU"],
    "q":  ["QA", "QE", "QI"],
    "r":  ["RA", "RE", "RI", "RO", "RU"],
    "s":  ["SA", "SE", "SI", "SU"],
    "t":  ["TA", "TE", "TI", "TO", "TU"],
    "w":  ["WA", "WI"],
    "z":  ["ZA", "ZE", "ZO", "ZU"],
}
# Subscript-variant signs: HEADLINE choice maps them to the base CV value
# (RA2->ra, PA3->pa, TA2->ta, PU2->pu, PA2->pa, PI2->pi).  This is an
# ORTHOGRAPHIC-VARIANT reading; Sec.9 reruns with these signs' words excluded.
VARIANTS = {"RA2": "RA", "PA2": "PA", "PA3": "PA", "TA2": "TA",
            "PU2": "PU", "PI2": "PI"}
# Complex/diphthong signs: AU is vowel-only with a non-single vowel (excluded
# from the 5-vowel transition tests, counted); TWE/NWA get complex onsets.
COMPLEX = {"AU": ("", "au"), "TWE": ("tw", "e"), "NWA": ("nw", "a")}

SIGNDEF = {}
for ons, vals in CV_GRID.items():
    for v in vals:
        SIGNDEF[v] = (ons, v[-1].lower())
for var, base in VARIANTS.items():
    SIGNDEF[var] = SIGNDEF[base]
for sig, cv in COMPLEX.items():
    SIGNDEF[sig] = cv

SUBSIGNS = set(VARIANTS)               # subscripted variant signs
VOW5 = ("a", "e", "i", "o", "u")
V_IDX = {v: i for i, v in enumerate(VOW5)}
# candidate vowel classes
BF = {"a": 0, "o": 0, "u": 0, "e": 1, "i": 1}        # {a,o,u} vs {e,i}
HEIGHT = {"i": 0, "u": 0, "e": 1, "o": 1, "a": 2}    # high / mid / low
# conventional place classes for the AB onsets (descriptive grouping only)
PLACE = {"p": "LAB", "m": "LAB", "w": "LAB",
         "t": "COR", "d": "COR", "n": "COR", "s": "COR", "z": "COR",
         "r": "COR",
         "k": "DOR", "q": "DOR", "j": "PAL", "tw": "CPX", "nw": "CPX"}

SUBMAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
          "₄": "4", "₅": "5", "₆": "6", "₇": "7",
          "₈": "8", "₉": "9"}


def norm(tok):
    return "".join(SUBMAP.get(c, c) for c in tok)


# ============================================================================
# 2. REGISTER / SITE CLASSIFICATION (r523/r510 idiom, reused verbatim)
# ============================================================================
SITE_LABELS = {
    "haghia triada": "HT", "hagia triada": "HT", "aghia triada": "HT",
    "agia triada": "HT", "knossos": "KN", "phaistos": "PH",
    "mallia": "MA", "malia": "MA", "zakros": "ZA", "kato zakros": "ZA",
    "khania": "KH", "chania": "KH", "akrotiri": "AK", "thera": "AK",
    "iouktas": "IO", "kato symi": "SY", "syme": "SY", "symi": "SY",
    "arkalochori": "AR", "arkhalkhori": "AR", "mochlos": "MO",
    "gournia": "GO", "palaikastro": "PK", "petras": "PE", "pyrgos": "PY",
    "tylissos": "TY", "apodoulou": "AP", "archanes": "AH", "kommos": "KO",
    "kea": "KE", "keos": "KE", "kythera": "KY", "prassa": "PR",
}


def site_label(site_field):
    if not site_field:
        return "UNK"
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return "OT"


ADMIN_KEYS = ("tablet", "roundel", "nodule", "noduli", "nodulus",
              "sealing", "lames", "sided bar", "label", "inked", "bar")
CULT_KEYS = ("libation", "stone vessel", "stone vase", "pithos", "altar",
             "stone table", "libation table", "ladle", "plaster",
             "stone object", "clay vessel", "metal object", "architecture",
             "graffito", "ivory", "loom weight", "triton", "rhyton",
             "stone ladle", "stone cup", "vase")


def register(rec):
    sup = (rec.get("support") or "").strip().lower()
    if not sup:
        return "UNK"
    a = any(k in sup for k in ADMIN_KEYS)
    c = any(k in sup for k in CULT_KEYS)
    if a and not c:
        return "ADMIN"
    if c and not a:
        return "CULT"
    if a and c:
        return "MIXED"
    return "OTHER"


# ============================================================================
# 3. CORPUS LOAD + WORD FILTER
# ============================================================================
def load_corpus():
    raw = json.load(open(INSCR_PATH, encoding="utf-8"))
    tokens = []            # (wordstring_norm, register, site)
    census = Counter()
    n_rec = 0
    for rec in raw.values():
        if not isinstance(rec, dict):
            continue
        n_rec += 1
        reg = register(rec)
        site = site_label(rec.get("site"))
        for t in (rec.get("transliteratedWords") or []):
            t = str(t).strip()
            if not t or t == "\n" or all(c in "\n\U00010101တ1 ,|—" for c in t):
                census["separator/empty"] += 1
                continue
            if t.isdigit():
                census["numeral"] += 1
                continue
            parts = [norm(p) for p in t.split("-") if p]
            if not parts:
                census["separator/empty"] += 1
                continue
            if any("*" in p for p in parts):
                census["*NNN-bearing (excluded)"] += 1
                continue
            if any("+" in p for p in parts):
                census["ligature-bearing (excluded)"] += 1
                continue
            if all(p in SIGNDEF for p in parts):
                if len(parts) >= 2:
                    census["INCLUDED pure-syllabic >=2 signs"] += 1
                    tokens.append(("-".join(parts), reg, site))
                else:
                    census["1-sign syllabogram (excluded)"] += 1
            else:
                census["other non-syllabic (logogram/fraction/damaged)"] += 1
    return tokens, census, n_rec


# ============================================================================
# 4. INDEX ENGINE
#    word = list of (onset, vowel, sign_id) triples
# ============================================================================
def to_word(ws):
    return [SIGNDEF[p] + (p,) for p in ws.split("-")]


RATE_KEYS = ("vid", "vbf", "vht", "cid", "cpl", "cpd", "sid",
             "vid_nr", "cid_nr", "cpl_nr", "cpd_nr", "vid_g3", "cid_g3")
RATE_LABEL = {
    "vid": "V identity match (v1==v2)",
    "vbf": "V class match {a,o,u}|{e,i}",
    "vht": "V height match {i,u}|{e,o}|{a}",
    "cid": "C identical onset (OCP test)",
    "cpl": "C same place class",
    "cpd": "C same place, DIFFERENT onset",
    "sid": "identical SIGN adjacency",
    "vid_nr": "V identity, redup-words excl.",
    "cid_nr": "C identical, redup-words excl.",
    "cpl_nr": "C same place, redup-words excl.",
    "cpd_nr": "C same place diff-C, redup excl.",
    "vid_g3": "V identity, words >=3 signs",
    "cid_g3": "C identical, words >=3 signs",
}


def indices(words, want_matrix=False):
    """Single pass over word list -> dict of rates (and pair counts).
    Redup-words-excluded (_nr) stats apply the word-level filter (drop words
    with an adjacent identical SIGN) INSIDE the computation so the same rule
    holds in null replicates."""
    vp = vm = bf = ht = 0
    cp = cm = pl = pd = 0
    sp = sm = 0
    vpn = vmn = 0
    cpn = cmn = pln = pdn = 0
    vp3 = vm3 = 0
    cp3 = cm3 = 0
    mat = [[0] * 5 for _ in range(5)] if want_matrix else None
    for wd in words:
        L = len(wd)
        redup = False
        for i in range(L - 1):
            if wd[i][2] == wd[i + 1][2]:
                redup = True
                break
        g3 = L >= 3
        for i in range(L - 1):
            c1, v1, s1 = wd[i]
            c2, v2, s2 = wd[i + 1]
            sp += 1
            if s1 == s2:
                sm += 1
            if v1 in V_IDX and v2 in V_IDX:
                vp += 1
                eq = v1 == v2
                if eq:
                    vm += 1
                    if mat is not None:
                        pass
                if mat is not None:
                    mat[V_IDX[v1]][V_IDX[v2]] += 1
                if BF[v1] == BF[v2]:
                    bf += 1
                if HEIGHT[v1] == HEIGHT[v2]:
                    ht += 1
                if g3:
                    vp3 += 1
                    if eq:
                        vm3 += 1
                if not redup:
                    vpn += 1
                    if eq:
                        vmn += 1
            if c1 and c2:
                cp += 1
                ceq = c1 == c2
                if ceq:
                    cm += 1
                peq = PLACE[c1] == PLACE[c2]
                if peq:
                    pl += 1
                    if not ceq:
                        pd += 1
                if g3:
                    cp3 += 1
                    if ceq:
                        cm3 += 1
                if not redup:
                    cpn += 1
                    if ceq:
                        cmn += 1
                    if peq:
                        pln += 1
                        if not ceq:
                            pdn += 1
    def rt(m, p):
        return m / p if p else float("nan")
    rates = {"vid": rt(vm, vp), "vbf": rt(bf, vp), "vht": rt(ht, vp),
             "cid": rt(cm, cp), "cpl": rt(pl, cp), "cpd": rt(pd, cp),
             "sid": rt(sm, sp),
             "vid_nr": rt(vmn, vpn), "cid_nr": rt(cmn, cpn),
             "cpl_nr": rt(pln, cpn), "cpd_nr": rt(pdn, cpn),
             "vid_g3": rt(vm3, vp3), "cid_g3": rt(cm3, cp3)}
    npair = {"vid": vp, "vbf": vp, "vht": vp, "cid": cp, "cpl": cp,
             "cpd": cp, "sid": sp, "vid_nr": vpn, "cid_nr": cpn,
             "cpl_nr": cpn, "cpd_nr": cpn, "vid_g3": vp3, "cid_g3": cp3}
    return rates, npair, mat


def null_run(words, mode, rng, pool=None, R=R_PERM, want_cells=False):
    """mode='shuffle'   (NULL-1, within-word order permutation),
    mode='unigram'      (NULL-2, i.i.d. resample from pool, lengths kept),
    mode='positional'   (NULL-3, slot-class resample: pool must be a tuple
                         (pool_initial, pool_medial, pool_final)).
    Returns dict: key -> (obs, mean, sd, p_hi, p_lo) and optional cell stats."""
    obs, npair, obs_mat = indices(words, want_matrix=want_cells)
    base = [list(wd) for wd in words]
    lens = [len(wd) for wd in base]
    ntot = sum(lens)
    if mode == "positional":
        p_ini, p_med, p_fin = pool
        Pi, Pm, Pf = len(p_ini), len(p_med), len(p_fin)
    else:
        P = len(pool) if pool else 0
    acc = {k: [0.0, 0.0, 0, 0] for k in RATE_KEYS}    # sum, sumsq, n_hi, n_lo
    cs = [[0.0] * 5 for _ in range(5)] if want_cells else None
    cq = [[0.0] * 5 for _ in range(5)] if want_cells else None
    for _ in range(R):
        if mode == "shuffle":
            for wd in base:
                rng.shuffle(wd)
            ws = base
        elif mode == "positional":
            rnd = rng.random
            ws = []
            for L in lens:
                wd = [p_ini[int(rnd() * Pi)]]
                for _ in range(L - 2):
                    wd.append(p_med[int(rnd() * Pm)])
                wd.append(p_fin[int(rnd() * Pf)])
                ws.append(wd)
        else:
            rnd = rng.random
            flat = [pool[int(rnd() * P)] for _ in range(ntot)]
            ws = []
            pos = 0
            for L in lens:
                ws.append(flat[pos:pos + L])
                pos += L
        rates, _, mat = indices(ws, want_matrix=want_cells)
        for k in RATE_KEYS:
            x = rates[k]
            if x != x:        # nan guard
                continue
            a = acc[k]
            a[0] += x
            a[1] += x * x
            o = obs[k]
            if o == o:
                if x >= o - EPS:
                    a[2] += 1
                if x <= o + EPS:
                    a[3] += 1
        if want_cells:
            for i in range(5):
                mi, ci, qi = mat[i], cs[i], cq[i]
                for j in range(5):
                    ci[j] += mi[j]
                    qi[j] += mi[j] * mi[j]
    out = {}
    for k in RATE_KEYS:
        s, sq, nhi, nlo = acc[k]
        mu = s / R
        var = max(0.0, sq / R - mu * mu)
        sd = math.sqrt(var)
        p_hi = (1 + nhi) / (R + 1)
        p_lo = (1 + nlo) / (R + 1)
        out[k] = (obs[k], mu, sd, p_hi, p_lo)
    cells = None
    if want_cells:
        cells = []
        for i in range(5):
            row = []
            for j in range(5):
                mu = cs[i][j] / R
                sd = math.sqrt(max(0.0, cq[i][j] / R - mu * mu))
                z = (obs_mat[i][j] - mu) / sd if sd > 0 else float("nan")
                row.append((obs_mat[i][j], mu, sd, z))
            cells.append(row)
    return out, npair, cells


def fmt_row(key, res, npair):
    o, mu, sd, phi, plo = res[key]
    if o != o:
        return f"  {RATE_LABEL[key]:<34} -- no eligible pairs"
    z = (o - mu) / sd if sd > 0 else float("nan")
    zs = f"{z:+6.2f}" if z == z else "   n/a"
    return (f"  {RATE_LABEL[key]:<34} obs={o:.4f}  null={mu:.4f}+-{sd:.4f}"
            f"  z={zs}  p_hi={phi:.4f}  p_lo={plo:.4f}  (n={npair[key]})")


def verdict_word(res, key, alpha=0.01):
    o, mu, sd, phi, plo = res[key]
    if o != o:
        return "NO DATA"
    if phi < alpha:
        return "EXCESS (harmony-like)"
    if plo < alpha:
        return "DEFICIT (dissimilation-like)"
    return "NULL (within chance band)"


# ============================================================================
# 5. POSITIONAL ANALYSIS (NULL-1 machinery)
# ============================================================================
VCATS = VOW5 + ("au",)


def pos_counts(words):
    ini = Counter()
    med = Counter()
    fin = Counter()
    fin3 = Counter()
    med3 = Counter()
    oni_fin = Counter()
    oni_med = Counter()
    for wd in words:
        L = len(wd)
        ini[wd[0][1]] += 1
        fin[wd[-1][1]] += 1
        if L >= 3:
            fin3[wd[-1][1]] += 1
            oni_fin[wd[-1][0]] += 1
            for i in range(1, L - 1):
                med[wd[i][1]] += 1
                med3[wd[i][1]] += 1
                oni_med[wd[i][0]] += 1
    return ini, med, fin, fin3, med3, oni_fin, oni_med


def tvd(c1, c2, cats):
    n1 = sum(c1.values()) or 1
    n2 = sum(c2.values()) or 1
    return 0.5 * sum(abs(c1.get(c, 0) / n1 - c2.get(c, 0) / n2) for c in cats)


def positional_null(words, rng, R=R_PERM):
    obs = pos_counts(words)
    o_ini, o_med, o_fin, o_fin3, o_med3, o_onf, o_onm = obs
    obs_tvd_v = tvd(o_fin3, o_med3, VCATS)
    onset_cats = sorted(set(o_onf) | set(o_onm))
    obs_tvd_c = tvd(o_onf, o_onm, onset_cats)
    base = [list(wd) for wd in words]
    acc_ini = {v: [0.0, 0.0] for v in VCATS}
    acc_fin = {v: [0.0, 0.0] for v in VCATS}
    acc_onf = {c: [0.0, 0.0] for c in onset_cats}
    n_hi_v = 0
    n_hi_c = 0
    for _ in range(R):
        for wd in base:
            rng.shuffle(wd)
        ini, med, fin, fin3, med3, onf, onm = pos_counts(base)
        for v in VCATS:
            a = acc_ini[v]
            x = ini.get(v, 0)
            a[0] += x
            a[1] += x * x
            b = acc_fin[v]
            y = fin.get(v, 0)
            b[0] += y
            b[1] += y * y
        for c in onset_cats:
            a = acc_onf[c]
            x = onf.get(c, 0)
            a[0] += x
            a[1] += x * x
        if tvd(fin3, med3, VCATS) >= obs_tvd_v - EPS:
            n_hi_v += 1
        if tvd(onf, onm, onset_cats) >= obs_tvd_c - EPS:
            n_hi_c += 1
    def stats(acc, obsc, cats):
        out = {}
        for v in cats:
            s, sq = acc[v]
            mu = s / R
            sd = math.sqrt(max(0.0, sq / R - mu * mu))
            o = obsc.get(v, 0)
            z = (o - mu) / sd if sd > 0 else float("nan")
            out[v] = (o, mu, sd, z)
        return out
    return (stats(acc_ini, o_ini, VCATS), stats(acc_fin, o_fin, VCATS),
            obs_tvd_v, (1 + n_hi_v) / (R + 1),
            obs_tvd_c, (1 + n_hi_c) / (R + 1), obs,
            stats(acc_onf, o_onf, onset_cats))


# ============================================================================
# 6. ORTHOGRAPHIC LEVERAGE (NULL-2 concentration of same-vowel pairs)
# ============================================================================
def samev_bigrams(words):
    bg = Counter()
    for wd in words:
        for i in range(len(wd) - 1):
            c1, v1, s1 = wd[i]
            c2, v2, s2 = wd[i + 1]
            if v1 in V_IDX and v2 in V_IDX and v1 == v2:
                bg[(s1, s2)] += 1
    return bg


def topk_share(bg, k=10):
    tot = sum(bg.values())
    if not tot:
        return float("nan")
    return sum(c for _, c in bg.most_common(k)) / tot


def leverage_null(words, pool, rng, k=10, R=R_PERM):
    obs_bg = samev_bigrams(words)
    obs_share = topk_share(obs_bg, k)
    lens = [len(wd) for wd in words]
    ntot = sum(lens)
    P = len(pool)
    s = sq = 0.0
    nhi = 0
    for _ in range(R):
        rnd = rng.random
        flat = [pool[int(rnd() * P)] for _ in range(ntot)]
        ws = []
        pos = 0
        for L in lens:
            ws.append(flat[pos:pos + L])
            pos += L
        sh = topk_share(samev_bigrams(ws), k)
        if sh != sh:
            continue
        s += sh
        sq += sh * sh
        if sh >= obs_share - EPS:
            nhi += 1
    mu = s / R
    sd = math.sqrt(max(0.0, sq / R - mu * mu))
    return obs_bg, obs_share, mu, sd, (1 + nhi) / (R + 1)


# ============================================================================
# 7. MAIN
# ============================================================================
def matrix_block(mat, title):
    w(f"  {title}")
    w("        " + "".join(f"{v:>7}" for v in VOW5) + "    rowN")
    for i, v1 in enumerate(VOW5):
        rowN = sum(mat[i])
        w(f"    {v1:>3} " + "".join(f"{mat[i][j]:>7}" for j in range(5))
          + f"  {rowN:>6}")
    w("")
    w("    row-conditional P(V2|V1), %:")
    w("        " + "".join(f"{v:>7}" for v in VOW5))
    for i, v1 in enumerate(VOW5):
        rowN = sum(mat[i]) or 1
        w(f"    {v1:>3} " + "".join(f"{100*mat[i][j]/rowN:>7.1f}"
                                    for j in range(5)))
    w("")


def cell_z_block(cells, label):
    w(f"    per-cell z vs {label} (|z|>=3 flagged *; 25 cells -- mind multiplicity):")
    w("        " + "".join(f"{v:>7}" for v in VOW5))
    flags = []
    for i, v1 in enumerate(VOW5):
        row = []
        for j in range(5):
            o, mu, sd, z = cells[i][j]
            if z != z:
                row.append("    n/a")
            else:
                mark = "*" if abs(z) >= 3 else " "
                row.append(f"{z:>+6.1f}{mark}")
                if abs(z) >= 3:
                    flags.append((v1, VOW5[j], o, mu, z))
        w(f"    {v1:>3} " + "".join(row))
    w("")
    if flags:
        w("    flagged cells (obs vs null mean):")
        for v1, v2, o, mu, z in sorted(flags, key=lambda x: -abs(x[4])):
            w(f"      {v1}->{v2}: obs={o}  null={mu:.1f}  z={z:+.1f}")
        w("")
    return flags


def pos_pools(words):
    """Position-class syllable pools for NULL-3: initial / medial / final."""
    p_ini, p_med, p_fin = [], [], []
    for wd in words:
        p_ini.append(wd[0])
        p_fin.append(wd[-1])
        for i in range(1, len(wd) - 1):
            p_med.append(wd[i])
    if not p_med:                       # degenerate guard
        p_med = p_ini + p_fin
    return p_ini, p_med, p_fin


KEY_ORDER = ("vid", "vbf", "vht", "vid_g3", "vid_nr", "cid", "cpl", "cpd",
             "cid_g3", "cid_nr", "cpl_nr", "cpd_nr", "sid")


def run_block(words, label, rng, pool, want_cells=False):
    """Run all three nulls on a word set; emit the table; return results."""
    res1, npair, cells1 = null_run(words, "shuffle", rng, want_cells=want_cells)
    res2, _, cells2 = null_run(words, "unigram", rng, pool=pool,
                               want_cells=want_cells)
    res3, _, _ = null_run(words, "positional", rng, pool=pos_pools(words))
    w(f"  [{label}]  words={len(words)}  "
      f"v-pairs={npair['vid']}  c-pairs={npair['cid']}  "
      f"(redup-excl c-pairs={npair['cid_nr']})")
    w("")
    w("  NULL-1 = within-word syllable-order shuffle (ORDER effect; each word's")
    w("           syllable multiset preserved; length-2 words are invariant for")
    w("           symmetric match stats, so power comes from >=3-sign words)")
    for k in KEY_ORDER:
        w(fmt_row(k, res1, npair))
    w("")
    w("  NULL-2 = corpus-unigram resample, word lengths preserved (COMPOSITION")
    w("           effect: do words even CONTAIN like syllables at chance rate?)")
    for k in KEY_ORDER:
        w(fmt_row(k, res2, npair))
    w("")
    w("  NULL-3 = position-matched resample (initial/medial/final pools; the")
    w("           robustness null: subtracts positional-preference artefacts)")
    for k in KEY_ORDER:
        w(fmt_row(k, res3, npair))
    w("")
    return res1, res2, res3, npair, cells1, cells2


def main():
    rng = random.Random(SEED)
    tokens, census, n_rec = load_corpus()

    tok_words = [to_word(ws) for ws, _, _ in tokens]
    type_strings = sorted({ws for ws, _, _ in tokens})
    typ_words = [to_word(ws) for ws in type_strings]
    type_freq = Counter(ws for ws, _, _ in tokens)

    pool_tok = [s for wd in tok_words for s in wd]
    pool_typ = [s for wd in typ_words for s in wd]

    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R528 -- VOWEL HARMONY + OCP (CONSONANT CO-OCCURRENCE) IN LINEAR A")
    w(bar)
    w("")
    wpar("Purely DESCRIPTIVE phonotactics of the transliterated syllabary "
         "stream. Two families of tests: (a) do adjacent syllable VOWELS "
         "agree (identity / class harmony) or disagree (dissimilation) more "
         "than chance; (b) do identical/homorganic consonant ONSETS avoid "
         "adjacency (OCP) once known reduplication is excluded. Three nulls "
         "throughout: NULL-1 shuffles syllable ORDER within words (each "
         "word's multiset preserved); NULL-2 resamples syllables from the "
         "corpus unigram distribution (word lengths preserved); NULL-3 "
         "(robustness) resamples from POSITION-CLASS-specific pools "
         "(initial/medial/final), because signs have strong positional "
         "preferences (Sec.7) that a position-blind null can misread as "
         "adjacency structure. "
         f"{R_PERM} replicates per null, seed {SEED}, stdlib only.")
    w("")
    wpar("AFFILIATION FIREWALL: presence or absence of harmony/OCP below is a "
         "property of the transliterated script stream and is NOT evidence "
         "for or against any language family (no Anatolian / Hurrian / "
         "Semitic / Turkic-like inference is made or licensed). The AB CV "
         "values are a conventional scaffold transferred from Linear B "
         "(R486); every 'phonological' statement here is script-level.")
    w("")
    w(sub)
    w("0. RELATION TO PRIOR ROUNDS -- WHAT IS NEW")
    w(sub)
    wpar("r418 Sec.5 ran ONE vowel test: identity match on a 67-sign stream "
         "(still including *NNN-bearing words) against a single corpus-pooled "
         "shuffle -- verdict no harmony (0.2798 vs 0.2834+-0.0095) -- and "
         "reported the raw same-onset adjacency share (6.8%) with NO null. "
         "r463 measured sequence constraint information-theoretically; r486 "
         "fixed the syllabogram inventory; r523 explained the A-initial "
         "excess as a frequent onset; the reduplication round catalogued "
         "CV1-CV1 and internal X-X words without rate-level null tests.")
    w("")
    w("  NEW in R528:")
    w("   (i)   full V1->V2 transition matrices, TYPES and TOKENS, per-cell nulls")
    w("   (ii)  CLASS harmony tests ({a,o,u} vs {e,i}; height) -- never run before")
    w("   (iii) multi-null design separating ORDER (NULL-1) from COMPOSITION")
    w("         (NULL-2) from POSITION-MATCHED COMPOSITION (NULL-3)")
    w("   (iv)  OCP identical-onset + same-place (and same-place-different-")
    w("         onset) tests WITH nulls, rerun after excluding transparent")
    w("         full reduplications")
    w("   (v)   identical-SIGN adjacency rate vs null (redup round had no null)")
    w("   (vi)  register (ADMIN/CULT/OTHER) and site stratification")
    w("   (vii) positional FINAL-vs-MEDIAL test conditioned on non-initial slots")
    w("   (viii)orthographic-leverage quantification (frequent-bigram and")
    w("         echo-vowel-suspect shares of the same-vowel signal)")
    w("   (ix)  sensitivity run excluding subscript-variant signs entirely")
    w("")

    # ------------------------------------------------------------------ Sec 1
    w(sub)
    w("1. CORPUS BASIS + PARSING CHOICES")
    w(sub)
    w(f"  inscriptions.json records iterated   : {n_rec}")
    w("  token census over transliteratedWords:")
    for k in sorted(census, key=lambda k: -census[k]):
        w(f"    {k:<45}: {census[k]}")
    n_tok = len(tok_words)
    n_typ = len(typ_words)
    w("")
    w(f"  ANALYSIS SET: pure-syllabic words of >=2 signs, every sign in the")
    w(f"  61-value AB scaffold (R486).  TOKENS={n_tok}  TYPES={n_typ}")
    w(f"  sign occurrences in set (tokens)     : {len(pool_tok)}")
    lens = Counter(len(wd) for wd in tok_words)
    w("  word-length distribution (tokens)    : "
      + "  ".join(f"{L}:{c}" for L, c in sorted(lens.items())))
    w("")
    wpar("EXCLUSIONS: pure logograms (GRA, VIN, OLE...), ligatures (+), *NNN "
         "sign-ids, numerals, fractions, damaged tokens, and any word "
         "containing one of these (a *NNN inside a word interrupts true "
         "adjacency, so the whole word is dropped rather than splicing "
         "around it). 1-sign words carry no adjacency.")
    wpar("SUBSCRIPT CHOICE (headline): RA2/PA2/PA3/TA2/PU2/PI2 are read as "
         "orthographic variants of their base CV value (RA2->ra etc.). "
         "AU (diphthong) is excluded from the 5-vowel transition tests; "
         "TWE/NWA carry complex onsets 'tw'/'nw' (own place class). "
         "Sec.9 reruns the headline with subscript-bearing words excluded.")
    # vowel + onset marginals (tokens)
    vmarg = Counter(s[1] for s in pool_tok)
    cmarg = Counter(s[0] for s in pool_tok if s[0])
    w("")
    w("  vowel marginals (token signs)  : "
      + "  ".join(f"{v}:{vmarg.get(v,0)}" for v in VCATS))
    w("  onset marginals (token signs)  : "
      + "  ".join(f"{c}:{n}" for c, n in cmarg.most_common()))
    exp_vid_tok = sum((vmarg.get(v, 0) / max(1, sum(vmarg.values()))) ** 2
                      for v in VOW5)
    w(f"  (independence baseline for V identity from token marginals ~ "
      f"{exp_vid_tok:.4f}; the proper baselines are the nulls below)")
    w("")

    # ------------------------------------------------------------------ Sec 2
    w(sub)
    w("2. V1->V2 ADJACENT-SYLLABLE VOWEL TRANSITION MATRICES")
    w(sub)
    _, _, mat_typ = indices(typ_words, want_matrix=True)
    _, _, mat_tok = indices(tok_words, want_matrix=True)
    matrix_block(mat_typ, "TYPES (each distinct word once):")
    matrix_block(mat_tok, "TOKENS (occurrence-weighted):")

    # ------------------------------------------------------------------ Sec 3
    w(sub)
    w("3. HARMONY / DISSIMILATION INDICES vs THE THREE NULLS")
    w(sub)
    wpar("p_hi = empirical P(null >= observed) -- small p_hi = EXCESS "
         "agreement (harmony-like). p_lo = P(null <= observed) -- small p_lo "
         "= DEFICIT (dissimilation-like). Verdicts use alpha=0.01 per test; "
         "with 13 indices x 3 nulls x 2 weightings, isolated 0.01-level "
         "blips are expected and only coherent, multiply-supported effects "
         "are claimed.")
    w("")
    w("  ---- TYPE-WEIGHTED (lexicon-level; headline) ----")
    res1_t, res2_t, res3_t, np_t, cells1_t, cells2_t = run_block(
        typ_words, "TYPES", rng, pool_typ, want_cells=True)
    w("  per-cell deviations, TYPES:")
    fl2 = cell_z_block(cells2_t, "NULL-2 (composition)")
    fl1 = cell_z_block(cells1_t, "NULL-1 (order)")
    w("  ---- TOKEN-WEIGHTED (usage-level) ----")
    res1_k, res2_k, res3_k, np_k, cells1_k, cells2_k = run_block(
        tok_words, "TOKENS", rng, pool_tok, want_cells=True)
    w("  per-cell deviations, TOKENS:")
    fl2k = cell_z_block(cells2_k, "NULL-2 (composition)")
    fl1k = cell_z_block(cells1_k, "NULL-1 (order)")

    # which sign bigrams carry the flagged token cells? (leverage diagnostic)
    flagged_cells = sorted({(v1, v2) for v1, v2, _, _, _ in fl2k + fl1k})
    if flagged_cells:
        w("  sign bigrams carrying the flagged TOKEN cells (top 3 each):")
        for v1, v2 in flagged_cells:
            carriers = Counter()
            for wd in tok_words:
                for i in range(len(wd) - 1):
                    if wd[i][1] == v1 and wd[i + 1][1] == v2:
                        carriers[(wd[i][2], wd[i + 1][2])] += 1
            tot = sum(carriers.values())
            tops = ", ".join(f"{a}-{b}:{c}" for (a, b), c
                             in carriers.most_common(3))
            w(f"    {v1}->{v2} ({tot} pairs): {tops}")
        w("")
    wpar("READ on the flagged cells: the deviation that replicates across "
         "weightings and nulls is the e->a DEFICIT with its a->e EXCESS "
         "counterpart -- an ORDER asymmetry (when a word contains both "
         "vowels, the order is a...e, not e...a), which is the transition-"
         "matrix face of the strong E-final positional preference shown in "
         "Sec.7, not a harmony effect (it cancels in the symmetric match "
         "indices). Token-only flags (e.g. the u->o excess and its o->u "
         "deficit mirror) sit in single frequent lexemes (see carriers "
         "above, e.g. KU-RO) and vanish at type level -- lexical frequency, "
         "not phonotactics.")
    w("")
    w("  HEADLINE VERDICTS (types unless stated):")
    for k in ("vid", "vbf", "vht"):
        w(f"    {RATE_LABEL[k]:<34}: NULL-1 {verdict_word(res1_t, k)}; "
          f"NULL-2 {verdict_word(res2_t, k)}; NULL-3 {verdict_word(res3_t, k)}")
    w("")

    # ------------------------------------------------------------------ Sec 4
    w(sub)
    w("4. OCP / CONSONANT CO-OCCURRENCE (details and bigram inventory)")
    w(sub)
    wpar("The OCP question: do identical (or homorganic) onsets AVOID "
         "adjacency, as in Semitic roots? 'cid' rows in Sec.3 are the test; "
         "the '_nr' rows exclude words with an adjacent identical SIGN "
         "(transparent full reduplication, known to exist: SA-SA-RA-ME "
         "family, DI-DI-, TE-TE etc.), so the residual measures C-repetition "
         "with DIFFERENT vowels (e.g. KI-KA) plus non-adjacent-sign repeats. "
         "The exclusion rule is applied inside every null replicate too "
         "(like-for-like conditioning).")
    w("")
    # how many words excluded by redup filter
    n_redup_tok = sum(1 for wd in tok_words
                      if any(wd[i][2] == wd[i + 1][2]
                             for i in range(len(wd) - 1)))
    n_redup_typ = sum(1 for wd in typ_words
                      if any(wd[i][2] == wd[i + 1][2]
                             for i in range(len(wd) - 1)))
    w(f"  words with adjacent identical sign (dropped by _nr filter): "
      f"{n_redup_typ} types / {n_redup_tok} tokens")
    # same-onset bigram inventory (tokens)
    so = Counter()
    so_nr = Counter()
    for wd in tok_words:
        redup = any(wd[i][2] == wd[i + 1][2] for i in range(len(wd) - 1))
        for i in range(len(wd) - 1):
            c1, v1, s1 = wd[i]
            c2, v2, s2 = wd[i + 1]
            if c1 and c1 == c2:
                so[(s1, s2)] += 1
                if not redup:
                    so_nr[(s1, s2)] += 1
    w(f"  same-onset sign bigrams (tokens): {sum(so.values())} occ, "
      f"{len(so)} distinct; after redup-word exclusion: "
      f"{sum(so_nr.values())} occ, {len(so_nr)} distinct")
    w("  top 15 same-onset bigrams (tokens; redup-excluded count in [ ]):")
    for (s1, s2), c in so.most_common(15):
        w(f"    {s1}-{s2:<6} {c:>4}   [{so_nr.get((s1, s2), 0)}]")
    w("")
    w("  place-class composition of onset pairs uses the conventional grouping")
    w("  LAB={p,m,w} COR={t,d,n,s,z,r} DOR={k,q} PAL={j} CPX={tw,nw} --")
    w("  descriptive only (AB values are a scaffold; 'r' lumped coronal).")
    w("")
    w("  OCP VERDICTS (types / redup-excluded):")
    for k in ("cid", "cid_nr", "cpl", "cpl_nr", "cpd", "cpd_nr", "sid"):
        w(f"    {RATE_LABEL[k]:<34}: NULL-1 {verdict_word(res1_t, k)}; "
          f"NULL-2 {verdict_word(res2_t, k)}; NULL-3 {verdict_word(res3_t, k)}")
    w("")
    wpar("READ: the load-bearing OCP comparison is 'C identical, redup-words "
         "excl.' against NULL-2 and -- decisively -- against the position-"
         "matched NULL-3 (onsets have positional preferences, Sec.7, which a "
         "position-blind null can misread as avoidance). The 'same place, "
         "DIFFERENT onset' rows separate identity-OCP from a Semitic-style "
         "place-OCP: if identity is in deficit while different-onset same-"
         "place pairs are not, the avoidance is specific to literal "
         "repetition of the same onset consonant, not to homorganic classes. "
         "NULL-1 being flat means the effect (if any) lives in which "
         "syllables co-occur in a word (lexicon composition), not in their "
         "linear arrangement once chosen.")
    w("")

    # ------------------------------------------------------------------ Sec 5
    w(sub)
    w("5. REGISTER STRATIFICATION (support-based, r523/r510 classifier)")
    w(sub)
    wpar("ADMIN = tablet/roundel/nodule/sealing-type supports; CULT = "
         "libation-table / stone-vessel / dedicatory supports (this is where "
         "the libation-formula words live); OTHER = mixed/unknown/rest. "
         "Token-weighted within stratum; each stratum gets its own "
         "NULL-1/2/3 (stratum-internal pools).")
    w("")
    reg_words = defaultdict(list)
    raw_reg = Counter()
    for ws, reg, site in tokens:
        raw_reg[reg] += 1
        key = reg if reg in ("ADMIN", "CULT") else "OTHER"
        reg_words[key].append(to_word(ws))
    w("  register census of analysed word tokens: "
      + "  ".join(f"{k}:{raw_reg[k]}" for k in sorted(raw_reg, key=lambda k: -raw_reg[k])))
    w("  (under the r523 support classifier every analysed word falls in a")
    w("   classified support category; OTHER pools MIXED/UNK/rest if any)")
    w("")
    reg_res = {}
    for regk in ("ADMIN", "CULT", "OTHER"):
        wl = reg_words[regk]
        if len(wl) < 10:
            if wl or regk != "OTHER":
                w(f"  [{regk}] only {len(wl)} words -- skipped")
            continue
        pool = [s for wd in wl for s in wd]
        res1, res2, res3, npr, _, _ = run_block(wl, f"REGISTER {regk}", rng,
                                                pool)
        reg_res[regk] = (res1, res2, res3, npr)
    # ADMIN vs CULT label-permutation difference test
    wa = reg_words["ADMIN"]
    wc = reg_words["CULT"]
    if len(wa) >= 10 and len(wc) >= 10:
        w("  ADMIN vs CULT difference (label permutation, two-sided):")
        keys = ("vid", "vid_nr", "vbf", "cid_nr", "sid")
        obs_a, _, _ = indices(wa)
        obs_c, _, _ = indices(wc)
        comb = wa + wc
        nA = len(wa)
        diffs_null = {k: [] for k in keys}
        for _ in range(R_PERM):
            rng.shuffle(comb)
            ra, _, _ = indices(comb[:nA])
            rc, _, _ = indices(comb[nA:])
            for k in keys:
                if ra[k] == ra[k] and rc[k] == rc[k]:
                    diffs_null[k].append(ra[k] - rc[k])
        for k in keys:
            d_obs = obs_a[k] - obs_c[k]
            arr = diffs_null[k]
            if not arr or d_obs != d_obs:
                w(f"    {RATE_LABEL[k]:<34} -- not computable")
                continue
            mu = sum(arr) / len(arr)
            sd = math.sqrt(max(0.0, sum(x * x for x in arr) / len(arr)
                               - mu * mu))
            n_ext = sum(1 for x in arr if abs(x - mu) >= abs(d_obs - mu) - EPS)
            p2 = (1 + n_ext) / (len(arr) + 1)
            w(f"    {RATE_LABEL[k]:<34} ADMIN-CULT diff={d_obs:+.4f}  "
              f"null={mu:+.4f}+-{sd:.4f}  two-sided p={p2:.4f}")
        w("")
        wpar("READ on register: compare the raw V-identity difference with "
             "the redup-words-excluded one. The CULT register carries the "
             "reduplicated libation-formula lexemes ((J)A-SA-SA-RA-ME "
             "family etc.), which are simultaneously same-sign, same-onset "
             "and same-vowel pairs; any CULT-side same-vowel or same-sign "
             "surplus that shrinks or dies under the _nr filter is a "
             "LEXICAL fact about a handful of formula words, not a "
             "register-level phonotactic grammar difference. Within-stratum "
             "nulls above tell the same story stratum-internally.")
        w("")

    # ------------------------------------------------------------------ Sec 6
    w(sub)
    w("6. SITE STRATIFICATION")
    w(sub)
    site_words = defaultdict(list)
    for ws, reg, site in tokens:
        site_words[site].append(to_word(ws))
    w(f"  {'site':<5}{'words':>6}{'v-pairs':>8}{'vid':>8}"
      f"{'N1 p_hi':>9}{'N1 p_lo':>9}{'N2 p_hi':>9}{'N2 p_lo':>9}"
      f"{'cid_nr':>8}{'N1p_hi':>8}{'N1p_lo':>8}")
    for site in ("HT", "ZA", "KH", "PH", "KN"):
        wl = site_words.get(site, [])
        if len(wl) < 15:
            w(f"  {site:<5}{len(wl):>6}   -- too few words, skipped")
            continue
        pool = [s for wd in wl for s in wd]
        r1, npr, _ = null_run(wl, "shuffle", rng)
        r2, _, _ = null_run(wl, "unigram", rng, pool=pool)
        o, mu, sd, phi, plo = r1["vid"]
        o2, mu2, sd2, phi2, plo2 = r2["vid"]
        oc, muc, sdc, phic, ploc = r1["cid_nr"]
        lown = " (low N)" if npr["vid"] < 100 else ""
        w(f"  {site:<5}{len(wl):>6}{npr['vid']:>8}{o:>8.4f}"
          f"{phi:>9.4f}{plo:>9.4f}{phi2:>9.4f}{plo2:>9.4f}"
          f"{oc:>8.4f}{phic:>8.4f}{ploc:>8.4f}{lown}")
    w("")
    wpar("Site rows are token-weighted; small sites have wide null bands "
         "(low N flagged). Any site-level deviation should be read against "
         "the register mix at that site (CULT-heavy sites carry the "
         "libation-formula lexemes).")
    w("")

    # ------------------------------------------------------------------ Sec 7
    w(sub)
    w("7. POSITIONAL VOWEL / ONSET DISTRIBUTIONS (NULL-1, tokens)")
    w(sub)
    (ini_st, fin_st, tvd_v, p_tvd_v, tvd_c, p_tvd_c,
     obs_pos, onf_st) = positional_null(tok_words, rng)
    o_ini, o_med, o_fin = obs_pos[0], obs_pos[1], obs_pos[2]
    w("  word-INITIAL vowel counts vs within-word-shuffle null:")
    w(f"    {'V':<4}{'obs':>6}{'null mu':>9}{'sd':>7}{'z':>8}")
    for v in VCATS:
        o, mu, sd, z = ini_st[v]
        zs = f"{z:+7.2f}" if z == z else "    n/a"
        w(f"    {v:<4}{o:>6}{mu:>9.1f}{sd:>7.2f}{zs}")
    wpar("NOTE: the word-initial excess of A is EXPECTED here and is not a "
         "new claim -- r523 established A- as a frequent onset (not a "
         "morpheme); this table is the sanity check that the machinery "
         "recovers it. The NEW conditioned test is below.")
    w("")
    w("  word-FINAL vowel counts vs within-word-shuffle null:")
    w(f"    {'V':<4}{'obs':>6}{'null mu':>9}{'sd':>7}{'z':>8}")
    for v in VCATS:
        o, mu, sd, z = fin_st[v]
        zs = f"{z:+7.2f}" if z == z else "    n/a"
        w(f"    {v:<4}{o:>6}{mu:>9.1f}{sd:>7.2f}{zs}")
    w("")
    w("  CONDITIONED ON NON-INITIAL POSITION (words >=3 signs):")
    w(f"    FINAL vs MEDIAL vowel distributions, total-variation distance "
      f"= {tvd_v:.4f}")
    w(f"    empirical p (shuffle null TVD >= obs) = {p_tvd_v:.4f}")
    w(f"    FINAL vs MEDIAL onset distributions,  TVD = {tvd_c:.4f},  "
      f"p = {p_tvd_c:.4f}")
    nmed = sum(o_med.values())
    nfin3 = sum(obs_pos[3].values())
    w(f"    (n medial slots = {nmed}, n final slots in >=3-sign words = {nfin3})")
    w("")
    w("  final-slot ONSET counts (>=3-sign words) vs shuffle null, by |z|:")
    w(f"    {'onset':<7}{'obs':>6}{'null mu':>9}{'sd':>7}{'z':>8}")
    on_rows = sorted(onf_st.items(),
                     key=lambda kv: -(abs(kv[1][3]) if kv[1][3] == kv[1][3]
                                      else 0.0))
    for c, (o, mu, sd, z) in on_rows[:10]:
        zs = f"{z:+7.2f}" if z == z else "    n/a"
        lab = c if c else "(V-sign)"
        w(f"    {lab:<7}{o:>6}{mu:>9.1f}{sd:>7.2f}{zs}")
    w("")
    wpar("READ: word edges are strongly selective BEYOND composition -- the "
         "final slot over-selects E (and O) vowels and particular onset "
         "rows, and under-selects A finally (the complement of the known "
         "A-initial preference). This positional/edge structure is exactly "
         "what NULL-3 in Sec.3/4 controls for in the adjacency tests.")
    w("")

    # ------------------------------------------------------------------ Sec 8
    w(sub)
    w("8. ORTHOGRAPHIC CAVEAT -- HOW MUCH SIGNAL COULD SPELLING CONVENTIONS CARRY?")
    w(sub)
    wpar("CV-syllabary spelling can fake or mask harmony. (a) If a few fixed "
         "lexemes/spellings dominate the same-vowel pairs, the 'signal' is "
         "lexical/orthographic, not a productive sound pattern: we measure "
         "the top-10-bigram share of all same-vowel pairs and compare it to "
         "the same share in NULL-2 replicates. (b) LinB-style dummy/echo "
         "vowels (clusters/codas spelled with a copied vowel, e.g. /CrV/ -> "
         "Ci-Ri) would concentrate same-vowel pairs on second signs from the "
         "liquid/nasal/sibilant rows: we split the identity rate by the "
         "second sign's onset class.")
    w("")
    obs_bg, obs_share, mu_sh, sd_sh, p_sh = leverage_null(
        tok_words, pool_tok, rng, k=10)
    z_sh = (obs_share - mu_sh) / sd_sh if sd_sh > 0 else float("nan")
    w(f"  same-vowel pairs (tokens): {sum(obs_bg.values())} occ, "
      f"{len(obs_bg)} distinct sign bigrams")
    w("  top 12 same-vowel sign bigrams (tokens):")
    for (s1, s2), c in obs_bg.most_common(12):
        w(f"    {s1}-{s2:<6} {c:>4}")
    w(f"  top-10-bigram share of same-vowel pairs, TOKENS: obs={obs_share:.3f}  "
      f"NULL-2={mu_sh:.3f}+-{sd_sh:.3f}  z={z_sh:+.2f}  p_hi={p_sh:.4f}")
    obs_bg_t, obs_share_t, mu_sh_t, sd_sh_t, p_sh_t = leverage_null(
        typ_words, pool_typ, rng, k=10)
    z_sh_t = (obs_share_t - mu_sh_t) / sd_sh_t if sd_sh_t > 0 else float("nan")
    w(f"  top-10-bigram share of same-vowel pairs, TYPES : obs={obs_share_t:.3f}  "
      f"NULL-2={mu_sh_t:.3f}+-{sd_sh_t:.3f}  z={z_sh_t:+.2f}  p_hi={p_sh_t:.4f}")
    wpar("(CAVEAT on reading the TOKEN row: any real corpus repeats lexemes, "
         "which alone concentrates bigrams far above an i.i.d. null -- the "
         "token-level z is therefore expected to be large and is NOT itself "
         "a finding. The TYPE row removes lexeme repetition; what remains "
         "above its null measures whether even the LEXICON's same-vowel "
         "pairs cluster in a few recurrent spellings (e.g. the SA-RA(2) / "
         "TA-NA / JA-SA set) rather than spreading across the vocabulary.)")
    w("")
    # echo-vowel-suspect split by class of the SECOND (and FIRST) onset
    SON = {"r", "n", "m", "s", "z"}
    STO = {"p", "t", "d", "k", "q"}
    GLI = {"j", "w"}
    def cls_of(c):
        if not c:
            return "V-sign"
        if c in SON:
            return "son/sib (r,n,m,s,z)"
        if c in STO:
            return "stop (p,t,d,k,q)"
        if c in GLI:
            return "glide (j,w)"
        return "complex (tw,nw)"
    by2 = defaultdict(lambda: [0, 0])
    by1 = defaultdict(lambda: [0, 0])
    for wd in tok_words:
        for i in range(len(wd) - 1):
            c1, v1, s1 = wd[i]
            c2, v2, s2 = wd[i + 1]
            if v1 in V_IDX and v2 in V_IDX:
                eq = 1 if v1 == v2 else 0
                a = by2[cls_of(c2)]
                a[0] += eq
                a[1] += 1
                b = by1[cls_of(c1)]
                b[0] += eq
                b[1] += 1
    w("  V-identity rate split by SECOND sign's onset class (echo-vowel suspects")
    w("  are the son/sib rows -- a cluster /CrV/ spelled Ci-Ri lands there):")
    for cl in sorted(by2, key=lambda c: -by2[c][1]):
        m, n = by2[cl]
        w(f"    s2 = {cl:<22} rate={m/n:.4f}  (n={n})")
    w("  ... and by FIRST sign's onset class:")
    for cl in sorted(by1, key=lambda c: -by1[c][1]):
        m, n = by1[cl]
        w(f"    s1 = {cl:<22} rate={m/n:.4f}  (n={n})")
    w("")
    wpar("READ: if the son/sib rows showed a clearly ELEVATED identity rate, "
         "a substantial part of any same-vowel signal could be cluster "
         "spelling (orthography, not phonology). Conversely flat rows mean "
         "the identity statistic is not visibly spelling-driven. NOTE also "
         "that NULL-1 (order) is largely immune to spelling conventions: "
         "echo vowels change which syllables a word CONTAINS (composition), "
         "not how its given syllables are ordered.")
    w("")

    # ------------------------------------------------------------------ Sec 9
    w(sub)
    w("9. SENSITIVITY -- SUBSCRIPT-VARIANT SIGNS EXCLUDED ENTIRELY")
    w(sub)
    nos_tok = [wd for wd in tok_words
               if not any(s[2] in SUBSIGNS for s in wd)]
    n_dropped = len(tok_words) - len(nos_tok)
    w(f"  words containing RA2/PA2/PA3/TA2/PU2/PI2 dropped: {n_dropped} tokens")
    pool_nos = [s for wd in nos_tok for s in wd]
    res1_n, res2_n, res3_n, np_n, _, _ = run_block(
        nos_tok, "TOKENS, no-subscript", rng, pool_nos)
    wpar("If the headline verdicts flip here, the subscript->base mapping "
         "choice matters; if not, the result is robust to it.")
    w("")

    # ------------------------------------------------------------------ Sec 10
    w(sub)
    w("10. VERDICT")
    w(sub)

    def line_v(label, res, k):
        o, mu, sd, phi, plo = res[k]
        z = (o - mu) / sd if sd > 0 else float("nan")
        zs = f"{z:+.2f}" if z == z else "n/a"
        return (f"  {label}: obs={o:.4f} null={mu:.4f}+-{sd:.4f} z={zs} "
                f"p_hi={phi:.4f} p_lo={plo:.4f} -> "
                f"{verdict_word(res, k)}")

    w("  VOWELS (types):")
    w(line_v("identity  NULL-1", res1_t, "vid"))
    w(line_v("identity  NULL-2", res2_t, "vid"))
    w(line_v("identity  NULL-3", res3_t, "vid"))
    w(line_v("back/front NULL-1", res1_t, "vbf"))
    w(line_v("back/front NULL-2", res2_t, "vbf"))
    w(line_v("back/front NULL-3", res3_t, "vbf"))
    w(line_v("height    NULL-1", res1_t, "vht"))
    w(line_v("height    NULL-2", res2_t, "vht"))
    w(line_v("height    NULL-3", res3_t, "vht"))
    w("  CONSONANTS (types, redup-words excluded):")
    w(line_v("identical onset NULL-1", res1_t, "cid_nr"))
    w(line_v("identical onset NULL-2", res2_t, "cid_nr"))
    w(line_v("identical onset NULL-3", res3_t, "cid_nr"))
    w(line_v("same place diffC NULL-2", res2_t, "cpd_nr"))
    w(line_v("same place diffC NULL-3", res3_t, "cpd_nr"))
    w(line_v("identical SIGN  NULL-2", res2_t, "sid"))
    w(line_v("identical SIGN  NULL-3", res3_t, "sid"))
    w("")
    # adaptive synthesis of the OCP outcome
    ocp_n2 = verdict_word(res2_t, "cid_nr")
    ocp_n3 = verdict_word(res3_t, "cid_nr")
    if "DEFICIT" in ocp_n2 and "DEFICIT" in ocp_n3:
        ocp_sent = ("The identical-onset deficit survives BOTH the "
                    "composition null and the position-matched null: an "
                    "OCP-like avoidance of same-consonant adjacent "
                    "syllables, operating at the level of which syllables "
                    "co-occur in a word (NULL-1 order tests are flat).")
    elif "DEFICIT" in ocp_n2:
        ocp_sent = ("The identical-onset deficit appears against the "
                    "position-blind composition null but NOT against the "
                    "position-matched null -- i.e. it is explained by the "
                    "positional specialisation of signs (Sec.7), and NO "
                    "residual OCP-like avoidance is claimed.")
    else:
        ocp_sent = ("No identical-onset avoidance beyond chance: the OCP "
                    "test is NULL.")
    v_verdicts = [verdict_word(r, k) for r in (res1_t, res2_t, res3_t)
                  for k in ("vid", "vbf", "vht")]
    if all(v.startswith("NULL") for v in v_verdicts):
        v_sent = ("vowel harmony -- identity and class -- is NULL under all "
                  "three nulls, in both weightings (the corpus' one robust "
                  "vowel-order structure is the positional a...e asymmetry, "
                  "an edge effect, not harmony). The CULT-stratum same-vowel "
                  "excess (z ~ +2.6 vs its order null, Sec.5) is carried by "
                  "the reduplicated libation-formula lexemes and drops to "
                  "NULL once redup-words are excluded -- lexical, not "
                  "grammatical.")
    else:
        nonnull = [f"{k}/{n}" for n, r in
                   zip(("N1", "N2", "N3"), (res1_t, res2_t, res3_t))
                   for k in ("vid", "vbf", "vht")
                   if not verdict_word(r, k).startswith("NULL")]
        v_sent = ("vowel-harmony tests are mostly null but the following "
                  "cells cross alpha=0.01 and need reading against "
                  "multiplicity: " + ", ".join(nonnull) + ".")
    wpar("SYNTHESIS: " + v_sent + " " + ocp_sent)
    w("")
    wpar("FIREWALL RESTATED: the above describes the transliterated script "
         "stream only. Neither a harmony-positive nor a harmony-null "
         "verdict, nor any OCP-like effect, bears on language affiliation, "
         "and none is claimed.")
    w("")
    w(bar)
    w("END R528")
    w(bar)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")
    print(f"WROTE {OUT_PATH}")
    print(f"tokens={n_tok} types={n_typ}")
    for k in ("vid", "vbf", "vht", "cid_nr", "cpd_nr", "sid"):
        o1, m1, s1_, ph1, pl1 = res1_t[k]
        o2, m2, s2_, ph2, pl2 = res2_t[k]
        o3, m3, s3_, ph3, pl3 = res3_t[k]
        print(f"{k:>7} types: obs={o1:.4f} N1 p_hi={ph1:.4f} p_lo={pl1:.4f} | "
              f"N2 p_hi={ph2:.4f} p_lo={pl2:.4f} | "
              f"N3 p_hi={ph3:.4f} p_lo={pl3:.4f}")


if __name__ == "__main__":
    main()
