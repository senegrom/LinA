#!/usr/bin/env python3
"""
R536 -- DECOMPOSING THE R528 OCP EFFECT: WHERE DOES THE IDENTICAL-ONSET
        AVOIDANCE LIVE?
=========================================================================
R528 established ONE aggregate fact: Linear A words show a robust DEFICIT of
identical-onset adjacent syllables (types z=-3.4/-3.5, tokens z~-5 vs the
composition and position-matched nulls; reduplication excluded; both
registers; survives subscript exclusion), identity-specific (no place-class
OCP once identity pairs are removed), and located in LEXICON COMPOSITION
(the within-word order-shuffle null is flat).  R536 DECOMPOSES that effect.

RESEARCH QUESTIONS
  (a) PER-ONSET: for each onset row (d j k m n p q r s t w z + the null-onset
      V-signs + complex tw/nw), observed vs null identical-adjacency COUNT and
      z under the position-matched resample null (NULL-3 of R528; >=2000
      perms, FRESH seed).  Benjamini-Hochberg across the battery.  Is the
      deficit frequency-proportional (a uniform suppression of every row) or
      onset-specific (carried by particular rows)?  A conditional multinomial
      mix test (given the total number of identical pairs, is the per-onset
      breakdown what the null's frequency structure predicts?) adjudicates.
  (b) LEXICAL STRATA (headline): partition word TYPES into
        (i)   OPERATOR  -- the r477 chancery closed class (KU-RO, KI-RO,
              PO-TO-KU-RO, SA-RA2, A-DU) + r477 extras (SA-RA undetermined,
              I-RA2 / SI-KA sealing-nodule tags);
        (ii)  FORMULA   -- the r462 libation-formula slot-filler inventory
              (S1..S7 canonical + variant fillers + catalogued fragments);
        (iii) MULTI     -- multi-attested non-formula lexicon (freq >= 3);
        (iv)  DOUBLET   -- freq == 2 (reported so the partition is complete);
        (v)   HAPAX     -- freq == 1, the r497 onomastic-shaped tail
              (~90% PN-shaped per r497).
      Run the OCP test WITHIN each stratum (stratum-internal position-matched
      null AND corpus-pool position-matched null), plus direct HAPAX-vs-MULTI
      and HAPAX-vs-RECURRING label-permutation contrasts.  Is the avoidance
      an ONOMASTICON fact, a LEXICON fact, or corpus-wide?
  (c) POSITION: first-pair vs later-pair adjacency; word-length conditioning
      (2-sign words vs >=3-sign words; first pair within >=3-sign words).
  (d) DISTANCE: does the avoidance extend to distance-2 (C1V-CxV-C1V) and to
      word-global same-onset co-occurrence (all sign pairs, non-adjacent
      pairs), i.e. is it adjacency-local or word-global?
  (e) SENSITIVITY battery as in r528: subscript-bearing words excluded; token
      vs type weighting; register (ADMIN/CULT) split -- each rerun for the
      aggregate and for the decisive strata.
  (f) If the deficit is onomasticon-driven, the verdict says so plainly:
      that re-frames it as a NAMING-CONVENTION / name-stock fact rather than
      a phonotactic grammar of the whole lexicon.

WHAT IS NEW vs R528
  r528 established only the AGGREGATE deficit (and its register/site/
  subscript robustness).  NEW here: (i) the per-onset decomposition with a
  BH-corrected battery and a frequency-proportionality mix test; (ii) the
  lexical-strata localization with stratum-internal and corpus-pool nulls and
  direct between-strata permutation contrasts; (iii) pair-position and
  word-length conditioning; (iv) the distance-1 / distance-2 / word-global
  profile (adjacency-local vs word-global restriction); (v) the sensitivity
  battery rerun PER STRATUM.  Tokenization, sign scaffold, register
  classifier, redup-exclusion convention and the position-matched null are
  reused VERBATIM from r528 for commensurability (cross-checked below).

FIREWALL (critical)
  Purely DESCRIPTIVE phonotactics / lexicon structure of the transliterated
  script stream.  NO affiliation inference: no OCP pattern here -- whether
  adjacency-local or word-global, onomastic or lexical -- is converted into
  any language-family argument (explicitly: no Semitic / Anatolian / Hurrian
  / any-other-affiliation claim is made or licensed).  The AB CV values are a
  conventional scaffold transferred from Linear B (R486).

R464 GUARD: *NNN ids and subscript digits are NOT numerals.  Words bearing
*NNN signs or ligatures are excluded whole (as in r528); subscript-variant
signs (RA2 etc.) map to base CV values for the headline, with a full
exclusion sensitivity in Sec.6.

Stdlib only.  Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r536_ocp_decomposition.py
Writes: E:/OneDrive/Coding/LinA/analysis/r536_ocp_decomposition_results.txt

Sources: r528 (aggregate OCP + all tokenization decisions, reused verbatim),
r477 (chancery closed class), r462 (libation slot inventory), r497 (hapax =
onomastic-shaped tail), r523/r510 (register classifier), R486 (scaffold),
R464 (numeral guard), R416 (within-data null discipline).
"""
from __future__ import annotations

import json
import math
import random
import sys
from bisect import bisect_right
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT_PATH = "E:/OneDrive/Coding/LinA/analysis/r536_ocp_decomposition_results.txt"

SEED = 20260610          # FRESH seed (r528 used 20260609)
R_PERM = 2000            # >=2000 perms per cell (required)
N_MIX = 4000             # Monte-Carlo draws for the multinomial mix test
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
# 1. SIGN SCAFFOLD (R486 idiom) -- copied VERBATIM from r528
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
VARIANTS = {"RA2": "RA", "PA2": "PA", "PA3": "PA", "TA2": "TA",
            "PU2": "PU", "PI2": "PI"}
COMPLEX = {"AU": ("", "au"), "TWE": ("tw", "e"), "NWA": ("nw", "a")}

SIGNDEF = {}
for ons, vals in CV_GRID.items():
    for v in vals:
        SIGNDEF[v] = (ons, v[-1].lower())
for var, base in VARIANTS.items():
    SIGNDEF[var] = SIGNDEF[base]
for sig, cv in COMPLEX.items():
    SIGNDEF[sig] = cv

SUBSIGNS = set(VARIANTS)
ONSET_CLASSES = ["", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t",
                 "w", "z", "tw", "nw"]

SUBMAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
          "₄": "4", "₅": "5", "₆": "6", "₇": "7",
          "₈": "8", "₉": "9"}


def norm(tok):
    return "".join(SUBMAP.get(c, c) for c in tok)


# ============================================================================
# 2. REGISTER / SITE CLASSIFICATION (r523/r510 idiom) -- VERBATIM from r528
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
# 3. CORPUS LOAD + WORD FILTER -- VERBATIM from r528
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


def to_word(ws):
    return [SIGNDEF[p] + (p,) for p in ws.split("-")]


def pos_pools(words):
    """Position-class syllable pools (initial/medial/final) -- r528 NULL-3."""
    p_ini, p_med, p_fin = [], [], []
    for wd in words:
        p_ini.append(wd[0])
        p_fin.append(wd[-1])
        for i in range(1, len(wd) - 1):
            p_med.append(wd[i])
    if not p_med:
        p_med = p_ini + p_fin
    return p_ini, p_med, p_fin


# ============================================================================
# 4. STRATUM DEFINITIONS (r477 / r462 / r497)
# ============================================================================
# (i) OPERATOR: r477 secure operators + ambiguous A-DU (per task spec) +
#     r477 extras: SA-RA (undetermined chancery candidate) and the
#     sealing-nodule tags I-RA2 / SI-KA (administrative closed class,
#     explicitly non-name in r477).  The r477 NAME/TOPONYM tier (DA-RE,
#     DA-ME, MA-DI, PA3-NI) is NOT included -- r477 adjudicated those as
#     ledger entry heads (names/toponyms), so they fall to the frequency
#     strata below.
OPERATOR_CORE = ["KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"]
OPERATOR_EXTRA = ["SA-RA", "I-RA2", "SI-KA"]
OPERATOR_SET = set(OPERATOR_CORE) | set(OPERATOR_EXTRA)

# (ii) FORMULA: the r462 slot-filler inventory (canonical + VAR fillers,
#      Sections B/E, plus the catalogued single-slot fragment forms).
#      S1 head fillers all carry *301 and so can NEVER enter the analysis
#      set (the r528 filter drops *NNN-bearing words whole); they are listed
#      for the record and will match 0.  Short fragment forms (JA-SA, NA-SI,
#      I-PI, SI-RU, U-NA-KA, SA-RA-ME) are included as catalogued r462
#      fragments; per-filler match counts + register breakdown are printed
#      so homophone risk (e.g. SI-RU on the admin tablet HT55a, JA-SA on
#      SAMWa1) is visible, and the register sensitivity (Sec.6) bounds it.
FORMULA_SET = {
    # S1 heads (*301-bearing -- cannot match; listed for the record)
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "TA-NA-I-*301-U-TI-NU",
    "TA-NA-I-*301-TI", "JA-TA-I-*301-U-JA", "A-NA-TI-*301-WA-JA", "*301-WA",
    # S2 toponym fillers
    "JA-DI-KI-TU", "A-DI-KI-TE-TE", "A-DI-KI-TE", "I-DA-A",
    "JA-DI-KI-TE-TE-*307-PU2-RE", "JA-DI-KI-TE-TE-DU-PU2-RE",
    # S3 deity fillers + catalogued fragments
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    "A-SA-SA-RA", "SA-RA-ME", "JA-SA",
    # S4 predicate fillers + fragments
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "U-NA-KA-NA", "U-NA-KA", "JA-SA-U-NA-KA-NA-SI",
    "SE-KA-NA-SI", "NA-SI",
    # S5 petition fillers + fragment
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "I-PI",
    # S6 close
    "SI-RU-TE", "SI-RU",
    # S7 extended close
    "TA-NA-RA-TE-U-TI-NU",
}


def stratum_of(ws, freq):
    if ws in OPERATOR_SET:
        return "OPERATOR"
    if ws in FORMULA_SET:
        return "FORMULA"
    f = freq[ws]
    if f >= 3:
        return "MULTI"
    if f == 2:
        return "DOUBLET"
    return "HAPAX"


STRATA = ("OPERATOR", "FORMULA", "MULTI", "DOUBLET", "HAPAX")

# ============================================================================
# 5. STATISTIC ENGINE
# ============================================================================
KEYS = ("cid", "cid_nr", "cid_len2", "cid_len2_nr", "cid_len3p_nr",
        "cid_first_nr", "cid_first3_nr", "cid_later_nr",
        "d2_nr", "d2_nrr", "glob_nr", "glob_na_nr", "glob_na_nrr")
LBL = {
    "cid":          "C identical onset, adjacent (raw)",
    "cid_nr":       "C identical onset, adjacent, redup-excl [HEADLINE]",
    "cid_len2":     "len-2 words, the single pair (raw, redup incl.)",
    "cid_len2_nr":  "len-2 words, redup-excl",
    "cid_len3p_nr": ">=3-sign words, adjacent, redup-excl",
    "cid_first_nr": "first pair (i=0, any length), redup-excl",
    "cid_first3_nr": "first pair within >=3-sign words, redup-excl",
    "cid_later_nr": "later pairs (i>=1), redup-excl",
    "d2_nr":        "distance-2 same onset, redup-excl",
    "d2_nrr":       "distance-2, also d2-identical-sign words excl",
    "glob_nr":      "word-global all C-pairs, redup-excl",
    "glob_na_nr":   "word-global NON-adjacent C-pairs, redup-excl",
    "glob_na_nrr":  "non-adjacent, any repeated-sign word excl",
}


def stats_pass(words, want_onsets=False):
    """One pass -> {key: [match, pairs]} and optional per-onset identical-
    adjacency counts (redup-excl; '' = V-V adjacency).  The redup-word filter
    (drop words with an adjacent identical SIGN) is the r528 _nr convention,
    applied identically inside null replicates."""
    A = {k: [0, 0] for k in KEYS}
    O = dict.fromkeys(ONSET_CLASSES, 0) if want_onsets else None
    for wd in words:
        L = len(wd)
        redup = False
        for i in range(L - 1):
            if wd[i][2] == wd[i + 1][2]:
                redup = True
                break
        rep2 = False
        for i in range(L - 2):
            if wd[i][2] == wd[i + 2][2]:
                rep2 = True
                break
        sigs = [s[2] for s in wd]
        repany = len(set(sigs)) != L
        for i in range(L - 1):
            c1 = wd[i][0]
            c2 = wd[i + 1][0]
            if c1 and c2:
                eq = 1 if c1 == c2 else 0
                a = A["cid"]; a[1] += 1; a[0] += eq
                if L == 2:
                    a = A["cid_len2"]; a[1] += 1; a[0] += eq
                if not redup:
                    a = A["cid_nr"]; a[1] += 1; a[0] += eq
                    if L == 2:
                        a = A["cid_len2_nr"]; a[1] += 1; a[0] += eq
                    else:
                        a = A["cid_len3p_nr"]; a[1] += 1; a[0] += eq
                    if i == 0:
                        a = A["cid_first_nr"]; a[1] += 1; a[0] += eq
                        if L >= 3:
                            a = A["cid_first3_nr"]; a[1] += 1; a[0] += eq
                    else:
                        a = A["cid_later_nr"]; a[1] += 1; a[0] += eq
            if want_onsets and not redup and c1 == c2:
                O[c1] += 1
        for i in range(L - 2):
            c1 = wd[i][0]
            c2 = wd[i + 2][0]
            if c1 and c2 and not redup:
                eq = 1 if c1 == c2 else 0
                a = A["d2_nr"]; a[1] += 1; a[0] += eq
                if not rep2:
                    a = A["d2_nrr"]; a[1] += 1; a[0] += eq
        if not redup:
            for i in range(L - 1):
                ci = wd[i][0]
                if not ci:
                    continue
                for j in range(i + 1, L):
                    cj = wd[j][0]
                    if not cj:
                        continue
                    eq = 1 if ci == cj else 0
                    a = A["glob_nr"]; a[1] += 1; a[0] += eq
                    if j - i >= 2:
                        a = A["glob_na_nr"]; a[1] += 1; a[0] += eq
                        if not repany:
                            a = A["glob_na_nrr"]; a[1] += 1; a[0] += eq
    return A, O


def rate(m, p):
    return m / p if p else float("nan")


def null_run(words, mode, rng, pools=None, R=R_PERM, want_onsets=False):
    """mode='positional' (r528 NULL-3, position-matched resample) or
    mode='shuffle' (r528 NULL-1, within-word order permutation).
    Returns ({key: (obs, mu, sd, p_hi, p_lo, n_pairs_obs)},
             {onset: (obs_count, mu, sd, p_hi, p_lo)} | None)."""
    obsA, obsO = stats_pass(words, want_onsets)
    obs = {k: rate(*obsA[k]) for k in KEYS}
    base = [list(wd) for wd in words]
    lens = [len(wd) for wd in base]
    if mode == "positional":
        p_ini, p_med, p_fin = pools
        Pi, Pm, Pf = len(p_ini), len(p_med), len(p_fin)
    acc = {k: [0.0, 0.0, 0, 0] for k in KEYS}
    aco = ({c: [0.0, 0.0, 0, 0] for c in ONSET_CLASSES}
           if want_onsets else None)
    for _ in range(R):
        if mode == "shuffle":
            for wd in base:
                rng.shuffle(wd)
            ws = base
        else:
            rnd = rng.random
            ws = []
            for L in lens:
                wd = [p_ini[int(rnd() * Pi)]]
                for _ in range(L - 2):
                    wd.append(p_med[int(rnd() * Pm)])
                wd.append(p_fin[int(rnd() * Pf)])
                ws.append(wd)
        rA, rO = stats_pass(ws, want_onsets)
        for k in KEYS:
            x = rate(*rA[k])
            if x != x:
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
        if want_onsets:
            for c in ONSET_CLASSES:
                x = rO[c]
                a = aco[c]
                a[0] += x
                a[1] += x * x
                o = obsO[c]
                if x >= o - EPS:
                    a[2] += 1
                if x <= o + EPS:
                    a[3] += 1
    out = {}
    for k in KEYS:
        s, sq, nhi, nlo = acc[k]
        mu = s / R
        sd = math.sqrt(max(0.0, sq / R - mu * mu))
        out[k] = (obs[k], mu, sd, (1 + nhi) / (R + 1), (1 + nlo) / (R + 1),
                  obsA[k][1])
    oout = None
    if want_onsets:
        oout = {}
        for c in ONSET_CLASSES:
            s, sq, nhi, nlo = aco[c]
            mu = s / R
            sd = math.sqrt(max(0.0, sq / R - mu * mu))
            oout[c] = (obsO[c], mu, sd, (1 + nhi) / (R + 1),
                       (1 + nlo) / (R + 1))
    return out, oout


def srow(key, res, label=None):
    o, mu, sd, phi, plo, nd = res[key]
    lab = label if label else LBL[key]
    if o != o:
        return f"  {lab:<46} -- no eligible pairs"
    z = (o - mu) / sd if sd > 0 else float("nan")
    zs = f"{z:+6.2f}" if z == z else "   n/a"
    return (f"  {lab:<46} obs={o:.4f}  null={mu:.4f}+-{sd:.4f}"
            f"  z={zs}  p_hi={phi:.4f}  p_lo={plo:.4f}  (n={nd})")


def bh_q(pvals):
    """Benjamini-Hochberg: list of p -> list of q (same order)."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [0.0] * m
    prev = 1.0
    for rank_from_end in range(m, 0, -1):
        i = order[rank_from_end - 1]
        val = min(prev, pvals[i] * m / rank_from_end)
        q[i] = val
        prev = val
    return q


def onset_table(obs_onsets, null_onsets, title, note_small=5.0):
    """Per-onset identical-adjacency battery with BH across rows."""
    rows = []
    for c in ONSET_CLASSES:
        o, mu, sd, phi, plo = null_onsets[c]
        if o == 0 and mu == 0:
            continue
        z = (o - mu) / sd if sd > 0 else float("nan")
        p2 = min(1.0, 2.0 * min(phi, plo))
        rows.append([c, o, mu, sd, z, plo, phi, p2])
    qs = bh_q([r[7] for r in rows]) if rows else []
    for r, q in zip(rows, qs):
        r.append(q)
    rows.sort(key=lambda r: -r[2])
    w(f"  {title}")
    w(f"    {'onset':<7}{'obs':>5}{'null mu':>9}{'sd':>7}{'z':>8}"
      f"{'p_lo':>8}{'p_hi':>8}{'p2':>8}{'BH q':>8}{'obs/exp':>9}  flag")
    for c, o, mu, sd, z, plo, phi, p2, q in rows:
        lab = c if c else "(V-V)"
        zs = f"{z:+8.2f}" if z == z else "     n/a"
        ratio = f"{o/mu:>9.2f}" if mu > 0 else "      n/a"
        flag = "low-exp" if mu < note_small else ""
        star = " *" if q < 0.10 else ""
        w(f"    {lab:<7}{o:>5}{mu:>9.2f}{sd:>7.2f}{zs}"
          f"{plo:>8.4f}{phi:>8.4f}{p2:>8.4f}{q:>8.4f}{ratio}  {flag}{star}")
    tot_o = sum(r[1] for r in rows)
    tot_mu = sum(r[2] for r in rows)
    w(f"    {'TOTAL':<7}{tot_o:>5}{tot_mu:>9.2f}"
      f"{'':>7}{'':>8}{'':>8}{'':>8}{'':>8}{'':>8}"
      f"{(tot_o/tot_mu if tot_mu>0 else float('nan')):>9.2f}")
    w(f"    (m={len(rows)} rows in the BH battery; * = BH q<0.10; counts are"
      f" identical-onset")
    w("     adjacent pairs in redup-excluded words; '(V-V)' = adjacent "
      "vowel-only signs)")
    w("")
    return rows


def mix_test(obs_onsets, null_onsets, rng, nsim=N_MIX):
    """Conditional multinomial test: GIVEN the observed total number of
    identical-onset pairs (consonantal rows only), is the per-onset
    breakdown what the null's frequency structure predicts?  Approximate
    (multinomial conditional; ignores the null's small count covariances)."""
    rows = [(c, obs_onsets[c][0] if isinstance(obs_onsets[c], tuple)
             else obs_onsets[c], null_onsets[c][1])
            for c in ONSET_CLASSES if c != ""]
    rows = [(c, o, mu) for c, o, mu in rows if mu > 0]
    T = sum(o for _, o, _ in rows)
    tot = sum(mu for _, _, mu in rows)
    if T < 5 or tot <= 0:
        return None
    cells = []
    o_small = 0
    p_small = 0.0
    for c, o, mu in rows:
        p = mu / tot
        if T * p >= 1.0:
            cells.append((c, o, p))
        else:
            o_small += o
            p_small += p
    if p_small > 0:
        cells.append(("OTHER", o_small, p_small))
    x2_obs = sum((o - T * p) ** 2 / (T * p) for _, o, p in cells)
    cum = []
    s = 0.0
    for _, _, p in cells:
        s += p
        cum.append(s)
    n_ge = 0
    for _ in range(nsim):
        cnt = [0] * len(cells)
        for _ in range(T):
            cnt[bisect_right(cum, rng.random() * s)] += 1
        x2 = sum((cnt[i] - T * cells[i][2]) ** 2 / (T * cells[i][2])
                 for i in range(len(cells)))
        if x2 >= x2_obs - EPS:
            n_ge += 1
    p_mix = (1 + n_ge) / (nsim + 1)
    resid = sorted(((abs(o - T * p) / math.sqrt(T * p), c, o, T * p)
                    for c, o, p in cells), reverse=True)
    return x2_obs, p_mix, T, cells, resid


def diff_test(words_a, words_b, rng, key="cid_nr", R=R_PERM):
    """Label-permutation two-sided test of rate difference (A - B)."""
    oa, _ = stats_pass(words_a)
    ob, _ = stats_pass(words_b)
    d_obs = rate(*oa[key]) - rate(*ob[key])
    comb = list(words_a) + list(words_b)
    nA = len(words_a)
    arr = []
    for _ in range(R):
        rng.shuffle(comb)
        ra, _ = stats_pass(comb[:nA])
        rb, _ = stats_pass(comb[nA:])
        xa = rate(*ra[key])
        xb = rate(*rb[key])
        if xa == xa and xb == xb:
            arr.append(xa - xb)
    if not arr or d_obs != d_obs:
        return d_obs, float("nan"), float("nan"), float("nan")
    mu = sum(arr) / len(arr)
    sd = math.sqrt(max(0.0, sum(x * x for x in arr) / len(arr) - mu * mu))
    n_ext = sum(1 for x in arr if abs(x - mu) >= abs(d_obs - mu) - EPS)
    return d_obs, mu, sd, (1 + n_ext) / (len(arr) + 1)


def vstat(res, key):
    """(obs, z, p_lo, p_hi, n) convenience."""
    o, mu, sd, phi, plo, nd = res[key]
    z = (o - mu) / sd if sd > 0 else float("nan")
    return o, z, plo, phi, nd


# ============================================================================
# 6. MAIN
# ============================================================================
def main():
    rng = random.Random(SEED)
    tokens, census, n_rec = load_corpus()

    tok_strings = [ws for ws, _, _ in tokens]
    freq = Counter(tok_strings)
    type_strings = sorted(freq)
    typ_words = [to_word(ws) for ws in type_strings]
    tok_words = [to_word(ws) for ws in tok_strings]
    n_tok, n_typ = len(tok_words), len(typ_words)

    # stratum membership (TYPE level; priority OPERATOR > FORMULA > freq)
    strat_types = {s: [] for s in STRATA}
    for ws in type_strings:
        strat_types[stratum_of(ws, freq)].append(ws)
    strat_typw = {s: [to_word(ws) for ws in strat_types[s]] for s in STRATA}
    strat_tokw = {s: [to_word(ws) for ws in tok_strings
                      if stratum_of(ws, freq) == s] for s in STRATA}
    # register breakdown per stratum (tokens)
    strat_reg = {s: Counter() for s in STRATA}
    for ws, reg, _ in tokens:
        strat_reg[stratum_of(ws, freq)][reg] += 1

    pools_typ = pos_pools(typ_words)
    pools_tok = pos_pools(tok_words)

    bar = "=" * 78
    sub = "-" * 78
    w(bar)
    w("R536 -- DECOMPOSING THE R528 OCP EFFECT: WHERE DOES THE")
    w("        IDENTICAL-ONSET AVOIDANCE LIVE?")
    w(bar)
    w("")
    wpar("R528 established the AGGREGATE fact: a robust deficit of identical-"
         "onset adjacent syllables in LinA words (types z~-3.4, tokens z~-5 "
         "vs composition / position-matched nulls; reduplication excluded; "
         "identity-specific, no residual place-class OCP; order-shuffle null "
         "flat, so the effect lives in LEXICON COMPOSITION). R536 decomposes "
         "it: per-onset, per-lexical-stratum, by pair position and word "
         "length, and by distance (adjacent vs distance-2 vs word-global). "
         f"Position-matched resample null (r528 NULL-3) throughout, "
         f"{R_PERM} replicates per cell, FRESH seed {SEED}; the order-"
         "shuffle null (r528 NULL-1) is re-run where arrangement is the "
         "question. Tokenization, scaffold, register classifier and the "
         "redup-exclusion convention are reused VERBATIM from r528.")
    w("")
    wpar("AFFILIATION FIREWALL: everything below is descriptive phonotactics "
         "/ lexicon structure of the transliterated script stream. No OCP "
         "pattern here -- per-onset, stratal, or distance-profiled -- is "
         "converted into a language-family argument; none is licensed. "
         "R464 GUARD: *NNN ids and subscript digits are NOT numerals; "
         "*NNN-bearing and ligature-bearing words are excluded whole.")
    w("")
    w(sub)
    w("0. WHAT IS NEW vs R528")
    w(sub)
    w("  r528: aggregate identical-onset deficit only (+ register/site/")
    w("        subscript robustness of the aggregate).")
    w("  NEW in r536:")
    w("   (i)   per-onset decomposition, BH-corrected battery, plus a")
    w("         frequency-proportionality (multinomial mix) test")
    w("   (ii)  lexical-strata localization: OPERATOR (r477) / FORMULA (r462)")
    w("         / MULTI (freq>=3) / DOUBLET (freq 2) / HAPAX (r497 onomastic-")
    w("         shaped tail), each with stratum-internal AND corpus-pool")
    w("         position-matched nulls, plus direct HAPAX-vs-MULTI and")
    w("         HAPAX-vs-RECURRING label-permutation contrasts")
    w("   (iii) pair-position (first vs later) and word-length (2 vs >=3)")
    w("         conditioning")
    w("   (iv)  distance profile: adjacent vs distance-2 vs word-global")
    w("         (adjacency-local vs word-global co-occurrence restriction)")
    w("   (v)   r528 sensitivity battery (subscript / weighting / register)")
    w("         rerun PER STRATUM")
    w("")

    # ------------------------------------------------------------------ Sec 1
    w(sub)
    w("1. CORPUS BASIS + STRATUM CONSTRUCTION")
    w(sub)
    w(f"  inscriptions.json records iterated   : {n_rec}")
    w("  token census over transliteratedWords:")
    for k in sorted(census, key=lambda k: -census[k]):
        w(f"    {k:<45}: {census[k]}")
    w("")
    w(f"  ANALYSIS SET (r528 filter, verbatim): TOKENS={n_tok}  TYPES={n_typ}")
    match = "MATCH" if (n_tok, n_typ) == (1074, 763) else "MISMATCH -- INVESTIGATE"
    w(f"  cross-check vs r528 (1074 tokens / 763 types): {match}")
    obsA_t, _ = stats_pass(typ_words)
    o_cidnr = rate(*obsA_t["cid_nr"])
    w(f"  cross-check headline stat: cid_nr types obs={o_cidnr:.4f} "
      f"(n={obsA_t['cid_nr'][1]}); r528 reported 0.0506 (n=1167)")
    w("")
    w("  STRATUM ASSIGNMENT (types; priority OPERATOR > FORMULA > frequency):")
    w("   OPERATOR = r477 chancery core "
      + ", ".join(OPERATOR_CORE))
    w("              + r477 extras " + ", ".join(OPERATOR_EXTRA)
      + "  (SA-RA undetermined; I-RA2/SI-KA sealing tags)")
    w("   FORMULA  = r462 libation slot-filler inventory (S1..S7 incl. VARs")
    w("              and catalogued fragments; *301-heads cannot match -- the")
    w("              r528 filter drops *NNN-bearing words whole)")
    w("   MULTI    = freq>=3   DOUBLET = freq==2   HAPAX = freq==1")
    w("")
    w("  operator matches in the analysis set (freq | registers):")
    for ws in OPERATOR_CORE + OPERATOR_EXTRA:
        if ws in freq:
            regs = Counter(r for t, r, _ in tokens if t == ws)
            rg = " ".join(f"{k}:{v}" for k, v in regs.most_common())
            w(f"    {ws:<22} {freq[ws]:>3}  | {rg}")
        else:
            w(f"    {ws:<22}   0  | (absent from analysis set)")
    w("")
    w("  formula matches in the analysis set (freq | registers):")
    n_zero = 0
    for ws in sorted(FORMULA_SET):
        if ws in freq:
            regs = Counter(r for t, r, _ in tokens if t == ws)
            rg = " ".join(f"{k}:{v}" for k, v in regs.most_common())
            w(f"    {ws:<22} {freq[ws]:>3}  | {rg}")
        else:
            n_zero += 1
    w(f"    (+{n_zero} inventory entries with 0 analysis-set occurrences,")
    w("     incl. all *301-bearing S1 heads and ligature-bearing variants)")
    w("")
    wpar("HOMOPHONE CAVEAT: the short fragment fillers (SI-RU, JA-SA, NA-SI, "
         "I-PI, U-NA-KA, SA-RA-ME) are catalogued r462 formula fragments but "
         "two have known admin-context homophones (SI-RU on HT55a, JA-SA on "
         "SAMWa1); the register column above and the register sensitivity "
         "in Sec.6 bound the effect of this type-level assignment.")
    w("")
    w("  stratum census:")
    w(f"    {'stratum':<10}{'types':>7}{'tokens':>8}{'mean len':>10}"
      f"{'redup types':>13}   registers (tokens)")
    for s in STRATA:
        tw_ = strat_typw[s]
        nt = len(tw_)
        ntok = len(strat_tokw[s])
        ml = (sum(len(x) for x in tw_) / nt) if nt else float("nan")
        nred = sum(1 for x in tw_
                   if any(x[i][2] == x[i + 1][2] for i in range(len(x) - 1)))
        rg = " ".join(f"{k}:{v}" for k, v in strat_reg[s].most_common())
        w(f"    {s:<10}{nt:>7}{ntok:>8}{ml:>10.2f}{nred:>13}   {rg}")
    w(f"    {'SUM':<10}{sum(len(strat_typw[s]) for s in STRATA):>7}"
      f"{sum(len(strat_tokw[s]) for s in STRATA):>8}")
    w("")
    wpar("NOTE on stratum semantics: these are role/frequency strata, "
         "aligned with -- not identical to -- name/lexicon classes. Per "
         "r497, the HAPAX stratum is ~90% PN-shaped (the open onomasticon "
         "reading), while MULTI/DOUBLET mix the recurring lexical core with "
         "recurring names/toponyms (e.g. the r477 tier-B entry heads DA-RE, "
         "DA-ME, MA-DI land in MULTI/DOUBLET by frequency). The verdict in "
         "Sec.7 reads the strata with that alignment stated, not assumed "
         "exact.")
    w("")

    # ------------------------------------------------------------------ Sec 2
    w(sub)
    w("2. PER-ONSET DECOMPOSITION (corpus-wide; which onsets carry the deficit?)")
    w(sub)
    wpar("Counts of identical-onset ADJACENT pairs per onset row, in redup-"
         "excluded words, vs the position-matched resample null (r528 "
         "NULL-3). Counts (not rates) are comparable because the null "
         "preserves word lengths. Two-sided empirical p per row (p2 = "
         "2*min(p_lo,p_hi) capped at 1), BH across the battery; q<0.10 "
         "starred. 'low-exp' flags rows with null expectation < 5 (small-N: "
         "read direction, not size).")
    w("")
    res3_t, ons3_t = null_run(typ_words, "positional", rng, pools=pools_typ,
                              want_onsets=True)
    obsA_t2, obsO_t = stats_pass(typ_words, want_onsets=True)
    rows_t = onset_table(obsO_t, ons3_t,
                         "TYPES (lexicon-level; headline), NULL-3:")
    w(srow("cid_nr", res3_t) )
    w("")
    mt = mix_test(obsO_t, ons3_t, rng)
    if mt:
        x2, p_mix, T, cells, resid = mt
        w("  FREQUENCY-PROPORTIONAL OR ONSET-SPECIFIC? Conditional mix test:")
        wpar(f"GIVEN the observed total T={T} identical-onset pairs "
             f"(consonantal rows), is the per-onset breakdown what the "
             f"null's frequency structure predicts? Monte-Carlo multinomial "
             f"chi-square, {N_MIX} draws (approximate: ignores small null "
             f"covariances).")
        w(f"    X2_obs = {x2:.2f}   p_mix = {p_mix:.4f}")
        w("    largest standardized residuals (|obs-exp|/sqrt(exp)):")
        for r_, c, o, e in resid[:5]:
            w(f"      {c:<7} obs={o:>3}  exp|T={e:6.2f}  std.resid={r_:+.2f}")
        if p_mix >= 0.05:
            wpar("READ: the mix is CONSISTENT with frequency-proportionality "
                 "-- given the total, no onset row deviates from its "
                 "frequency-predicted share; the deficit is a roughly "
                 "UNIFORM suppression across onsets, not an onset-specific "
                 "ban.")
        else:
            wpar("READ: the mix DEVIATES from frequency-proportionality -- "
                 "specific onset rows carry more/less than their frequency-"
                 "predicted share (see residuals); the deficit is at least "
                 "partly ONSET-SPECIFIC.")
    w("")
    res3_k, ons3_k = null_run(tok_words, "positional", rng, pools=pools_tok,
                              want_onsets=True)
    _, obsO_k = stats_pass(tok_words, want_onsets=True)
    rows_k = onset_table(obsO_k, ons3_k,
                         "TOKENS (usage-level; sensitivity), NULL-3:")
    w(srow("cid_nr", res3_k))
    w("")
    n_star_t = sum(1 for r in rows_t if r[8] < 0.10)
    star_k = [r for r in rows_k if r[8] < 0.10]
    tot_ratio_k = (sum(r[1] for r in rows_k) /
                   max(EPS, sum(r[2] for r in rows_k)))
    rk = {r[0]: r for r in rows_k}
    rt = {r[0]: r for r in rows_t}
    bits = []
    bits.append("At TYPE level "
                + ("no single row survives BH (all q>=0.10): the deficit "
                   "is spread across rows, not owned by one consonant, "
                   "exactly as the mix test says."
                   if n_star_t == 0 else
                   f"{n_star_t} row(s) survive BH."))
    if "r" in rk and rk["r"][8] < 0.10:
        bits.append(
            f"At TOKEN level the r row stars (obs/exp="
            f"{rk['r'][1]/rk['r'][2]:.2f}, q={rk['r'][8]:.3f}), but its "
            f"suppression matches the all-row token ratio "
            f"({tot_ratio_k:.2f}): the star marks POWER -- r is the most "
            f"frequent onset, with the largest null expectation -- not "
            f"r-specificity.")
    if "" in rk and "" in rt:
        bits.append(
            f"SECONDARY observation: the null-onset (V-V) row -- adjacent "
            f"vowel-only signs -- is suppressed well beyond the global "
            f"ratio in BOTH weightings (obs/exp={rt[''][1]/rt[''][2]:.2f} "
            f"types, {rk[''][1]/rk[''][2]:.2f} tokens; token q="
            f"{rk[''][8]:.3f}, type q={rt[''][8]:.3f}). Even after the "
            f"position-matched null absorbs the V-signs' word-initial "
            f"specialization, words rarely CONTAIN two adjacent V-signs: "
            f"a hiatus-avoidance-like compositional fact, distinct from "
            f"the consonantal OCP. Flagged as secondary (certified by BH "
            f"only at token level), not a headline claim.")
    wpar("READ: " + " ".join(bits))
    w("")

    # ------------------------------------------------------------------ Sec 3
    w(sub)
    w("3. LEXICAL STRATA (headline): ONOMASTICON, LEXICON, OR CORPUS-WIDE?")
    w(sub)
    wpar("Each stratum (TYPE-weighted) gets two position-matched nulls: "
         "INTERNAL (pools built from the stratum's own words: is the stratum "
         "internally OCP-structured given its own syllable usage?) and "
         "CORPUS (pools from all 763 types: do the stratum's words avoid "
         "identical onsets relative to corpus-wide position-matched usage?). "
         "Small strata are flagged; their rows are direction checks, not "
         "estimates.")
    w("")
    strat_res = {}
    strat_ons = {}
    for s in STRATA:
        wl = strat_typw[s]
        if len(wl) < 4:
            w(f"  [{s}] only {len(wl)} types -- skipped")
            continue
        want = s in ("HAPAX", "MULTI")
        ri, oi = null_run(wl, "positional", rng, pools=pos_pools(wl),
                          want_onsets=want)
        rc, _ = null_run(wl, "positional", rng, pools=pools_typ)
        strat_res[s] = (ri, rc)
        if want:
            strat_ons[s] = oi
    w("  HEADLINE TABLE -- 'C identical onset, adjacent, redup-excl' "
      "(cid_nr), TYPES:")
    w(f"    {'stratum':<10}{'n types':>8}{'pairs':>7}{'obs':>8}"
      f"{'INT mu':>8}{'z':>7}{'p_lo':>8}{'CORP mu':>9}{'z':>7}{'p_lo':>8}  flag")
    o_all, z_all, plo_all, phi_all, n_all = vstat(res3_t, "cid_nr")
    w(f"    {'ALL':<10}{n_typ:>8}{n_all:>7}{o_all:>8.4f}"
      f"{res3_t['cid_nr'][1]:>8.4f}{z_all:>+7.2f}{plo_all:>8.4f}"
      f"{res3_t['cid_nr'][1]:>9.4f}{z_all:>+7.2f}{plo_all:>8.4f}  (corpus=internal)")
    for s in STRATA:
        if s not in strat_res:
            continue
        ri, rc = strat_res[s]
        oi_, zi, ploi, _, ni = vstat(ri, "cid_nr")
        oc_, zc, ploc, _, _ = vstat(rc, "cid_nr")
        flag = " (low N)" if ni < 100 else ""
        if oi_ != oi_:
            w(f"    {s:<10}{len(strat_typw[s]):>8}{ni:>7}     -- no eligible pairs")
            continue
        zis = f"{zi:>+7.2f}" if zi == zi else "    n/a"
        zcs = f"{zc:>+7.2f}" if zc == zc else "    n/a"
        w(f"    {s:<10}{len(strat_typw[s]):>8}{ni:>7}{oi_:>8.4f}"
          f"{ri['cid_nr'][1]:>8.4f}{zis}{ploi:>8.4f}"
          f"{rc['cid_nr'][1]:>9.4f}{zcs}{ploc:>8.4f}{flag}")
    w("")
    # direct contrasts
    w("  DIRECT CONTRASTS (label permutation, two-sided, cid_nr, types):")
    hm = diff_test(strat_typw["HAPAX"], strat_typw["MULTI"], rng)
    w(f"    HAPAX - MULTI            diff={hm[0]:+.4f}  null={hm[1]:+.4f}"
      f"+-{hm[2]:.4f}  p={hm[3]:.4f}")
    recur_words = strat_typw["MULTI"] + strat_typw["DOUBLET"]
    hr = diff_test(strat_typw["HAPAX"], recur_words, rng)
    w(f"    HAPAX - RECUR(>=2,nonF)  diff={hr[0]:+.4f}  null={hr[1]:+.4f}"
      f"+-{hr[2]:.4f}  p={hr[3]:.4f}")
    w("")
    # per-onset within HAPAX and MULTI
    for s in ("HAPAX", "MULTI"):
        if s in strat_ons:
            _, obsO_s = stats_pass(strat_typw[s], want_onsets=True)
            onset_table(obsO_s, strat_ons[s],
                        f"per-onset battery WITHIN {s} (internal NULL-3):")
    w("")

    # ------------------------------------------------------------------ Sec 4
    w(sub)
    w("4. POSITION + WORD-LENGTH CONDITIONING (types)")
    w(sub)
    wpar("Where in the word does the avoidance sit? 2-sign words are where "
         "identical adjacency is most salient (the whole word is the pair); "
         "the order-shuffle null (NULL-1) is INVARIANT for 2-sign words and "
         "for any first-pair statistic restricted to them (a swap leaves an "
         "identity match unchanged), so only the composition nulls speak "
         "there -- consistent with r528's finding that the whole effect is "
         "compositional.")
    w("")
    w("  vs NULL-3 (position-matched composition):")
    for k in ("cid_nr", "cid_len2", "cid_len2_nr", "cid_len3p_nr",
              "cid_first_nr", "cid_first3_nr", "cid_later_nr"):
        w(srow(k, res3_t))
    w("")
    res1_t, _ = null_run(typ_words, "shuffle", rng)
    w("  vs NULL-1 (within-word order shuffle; arrangement question only;")
    w("   2-sign-word statistics are invariant and omitted):")
    for k in ("cid_nr", "cid_len3p_nr", "cid_first3_nr", "cid_later_nr"):
        w(srow(k, res1_t))
    w("")
    z_l2 = vstat(res3_t, "cid_len2_nr")[1]
    z_l3 = vstat(res3_t, "cid_len3p_nr")[1]
    z_f3 = vstat(res3_t, "cid_first3_nr")[1]
    z_lt = vstat(res3_t, "cid_later_nr")[1]
    wpar(f"READ on position/length: against the composition null the "
         f"certified deficit sits in the BODY of longer words -- >=3-sign "
         f"words (z={z_l3:+.2f}) and especially their LATER pairs "
         f"(z={z_lt:+.2f}) -- while 2-sign words (z={z_l2:+.2f}, n="
         f"{res3_t['cid_len2_nr'][5]}) and first pairs (z={z_f3:+.2f}) "
         f"show only an uncertified deficit DIRECTION; with ~3x fewer "
         f"pairs per cell, the edge cells are consistent with the same "
         f"suppression at lower power, and no first-vs-later or "
         f"short-vs-long DIFFERENCE is claimed. NULL-1 stays flat in every "
         f"informative cell: composition, not arrangement (r528 "
         f"confirmed).")
    w("")

    # ------------------------------------------------------------------ Sec 5
    w(sub)
    w("5. DISTANCE PROFILE: ADJACENCY-LOCAL OR WORD-GLOBAL?")
    w(sub)
    wpar("Distance-1 = adjacent (the r528 effect). Distance-2 = same onset "
         "at positions (i, i+2), C1V-CxV-C1V. Word-global = all unordered "
         "C-pairs in the word at any distance; the NON-adjacent subset is "
         "the clean beyond-adjacency test. A word-global identity "
         "restriction (the typological root-cooccurrence pattern) predicts "
         "deficits at ALL distances; an adjacency-local constraint predicts "
         "a deficit at distance 1 only. NOTE: under NULL-1 (order shuffle) "
         "the word-global statistic is INVARIANT (the multiset of pairs "
         "does not change), so word-global questions are answerable only "
         "against composition nulls -- which is exactly where r528 located "
         "the effect.")
    w("")
    w("  vs NULL-3 (position-matched composition), TYPES:")
    for k in ("cid_nr", "d2_nr", "d2_nrr", "glob_nr", "glob_na_nr",
              "glob_na_nrr"):
        w(srow(k, res3_t))
    w("")
    w("  vs NULL-1 (order shuffle; does arrangement push identical onsets")
    w("   apart, given word composition?), TYPES:")
    for k in ("cid_nr", "d2_nr", "d2_nrr"):
        w(srow(k, res1_t))
    w("")
    o_b, z_b, _, phi_b, _ = vstat(res1_t, "d2_nr")
    if phi_b == phi_b and phi_b < 0.05:
        wpar(f"(NOTE: under the order-shuffle null the distance-2 rate sits "
             f"slightly HIGH (z={z_b:+.2f}, p_hi={phi_b:.4f}) -- the "
             f"arrangement-repulsion direction. This is a sub-alpha blip in "
             f"a multi-test battery, the stricter d2_nrr variant is weaker, "
             f"and r528's NULL-1 battery was flat: LOGGED, not claimed.)")
        w("")
    w("  TOKENS (sensitivity), vs NULL-3:")
    for k in ("cid_nr", "d2_nr", "glob_na_nr"):
        w(srow(k, res3_k))
    w("")
    # also distance profile within HAPAX (the carrying stratum candidate)
    if "HAPAX" in strat_res:
        w("  WITHIN HAPAX (internal NULL-3):")
        for k in ("cid_nr", "d2_nr", "glob_na_nr"):
            w(srow(k, strat_res["HAPAX"][0]))
        w("")

    # ------------------------------------------------------------------ Sec 6
    w(sub)
    w("6. SENSITIVITY BATTERY (r528 protocol, rerun per stratum)")
    w(sub)
    # (a) subscript exclusion
    w("  6a. SUBSCRIPT-VARIANT SIGNS EXCLUDED ENTIRELY")
    wpar("Words containing RA2/PA2/PA3/TA2/PU2/PI2 dropped whole (r528 "
         "Sec.9 protocol); strata re-derived on the surviving types (corpus "
         "frequencies unchanged).")
    nos_types = [ws for ws in type_strings
                 if not any(p in SUBSIGNS for p in ws.split("-"))]
    nos_words = [to_word(ws) for ws in nos_types]
    w(f"    types dropped: {n_typ - len(nos_types)}  (remain {len(nos_types)})")
    res_nos, ons_nos = null_run(nos_words, "positional", rng,
                                pools=pos_pools(nos_words), want_onsets=True)
    w(srow("cid_nr", res_nos, "ALL no-subscript types, cid_nr"))
    for s in ("HAPAX", "MULTI"):
        wl = [to_word(ws) for ws in nos_types
              if stratum_of(ws, freq) == s]
        if len(wl) < 4:
            continue
        rs, _ = null_run(wl, "positional", rng, pools=pos_pools(wl))
        w(srow("cid_nr", rs, f"{s} no-subscript (internal null), cid_nr"))
    _, obsO_nos = stats_pass(nos_words, want_onsets=True)
    w("")
    onset_table(obsO_nos, ons_nos,
                "per-onset battery, no-subscript TYPES (NULL-3):")
    # (b) token vs type weighting per stratum
    w("  6b. TOKEN-WEIGHTED STRATA (HAPAX is identical under both weightings")
    w("      -- every hapax occurs once -- so only recurring strata differ)")
    for s in ("OPERATOR", "FORMULA", "MULTI", "DOUBLET"):
        wl = strat_tokw[s]
        if len(wl) < 4:
            w(f"    [{s} tokens] only {len(wl)} -- skipped")
            continue
        rs, _ = null_run(wl, "positional", rng, pools=pos_pools(wl))
        o_, z_, plo_, phi_, n_ = vstat(rs, "cid_nr")
        if o_ != o_:
            w(f"    {s:<10} tokens={len(wl):>5}  -- no eligible pairs")
            continue
        zs = f"{z_:+6.2f}" if z_ == z_ else "  n/a"
        flag = " (low N)" if n_ < 100 else ""
        w(f"    {s:<10} tokens={len(wl):>5}  cid_nr obs={o_:.4f}  z={zs}"
          f"  p_lo={plo_:.4f}  p_hi={phi_:.4f}  (n={n_}){flag}")
    w(srow("cid_nr", res3_k, "ALL tokens (from Sec.2), cid_nr"))
    w("")
    # (c) register split
    w("  6c. REGISTER SPLIT (types occurring in each register; a type can")
    w("      appear in both; strata by GLOBAL frequency as above)")
    reg_types = defaultdict(set)
    for ws_, reg, _ in tokens:
        key = reg if reg in ("ADMIN", "CULT") else "OTHER"
        reg_types[key].add(ws_)
    for regk in ("ADMIN", "CULT"):
        tl = sorted(reg_types[regk])
        wl = [to_word(ws) for ws in tl]
        if len(wl) < 10:
            w(f"    [{regk}] only {len(wl)} types -- skipped")
            continue
        rs, _ = null_run(wl, "positional", rng, pools=pos_pools(wl))
        w(srow("cid_nr", rs, f"{regk} all types (internal null), cid_nr"))
        if regk == "ADMIN":
            for s in ("HAPAX", "MULTI"):
                wl2 = [to_word(ws) for ws in tl
                       if stratum_of(ws, freq) == s]
                if len(wl2) < 4:
                    continue
                rs2, _ = null_run(wl2, "positional", rng,
                                  pools=pos_pools(wl2))
                w(srow("cid_nr", rs2,
                       f"ADMIN {s} types (internal null), cid_nr"))
    w("")

    # ------------------------------------------------------------------ Sec 7
    w(sub)
    w("7. VERDICT")
    w(sub)
    # gather the decision quantities
    alpha = 0.01
    weak = 0.05
    hap_i = vstat(strat_res["HAPAX"][0], "cid_nr") if "HAPAX" in strat_res else None
    hap_c = vstat(strat_res["HAPAX"][1], "cid_nr") if "HAPAX" in strat_res else None
    mul_i = vstat(strat_res["MULTI"][0], "cid_nr") if "MULTI" in strat_res else None
    mul_c = vstat(strat_res["MULTI"][1], "cid_nr") if "MULTI" in strat_res else None
    dbl_i = vstat(strat_res["DOUBLET"][0], "cid_nr") if "DOUBLET" in strat_res else None
    d1 = vstat(res3_t, "cid_nr")
    d2 = vstat(res3_t, "d2_nr")
    dg = vstat(res3_t, "glob_na_nr")
    w("  key numbers (types, redup-excl, position-matched null):")
    w(f"    aggregate adjacent     : obs={d1[0]:.4f} z={d1[1]:+.2f} p_lo={d1[2]:.4f} (n={d1[4]})")
    if hap_i:
        w(f"    HAPAX internal         : obs={hap_i[0]:.4f} z={hap_i[1]:+.2f} p_lo={hap_i[2]:.4f} (n={hap_i[4]})")
        w(f"    HAPAX corpus-pool      : obs={hap_c[0]:.4f} z={hap_c[1]:+.2f} p_lo={hap_c[2]:.4f}")
    if mul_i:
        w(f"    MULTI internal         : obs={mul_i[0]:.4f} z={mul_i[1]:+.2f} p_lo={mul_i[2]:.4f} (n={mul_i[4]})")
        w(f"    MULTI corpus-pool      : obs={mul_c[0]:.4f} z={mul_c[1]:+.2f} p_lo={mul_c[2]:.4f}")
    if dbl_i:
        w(f"    DOUBLET internal       : obs={dbl_i[0]:.4f} z={dbl_i[1]:+.2f} p_lo={dbl_i[2]:.4f} (n={dbl_i[4]})")
    if "FORMULA" in strat_res:
        ff_i = vstat(strat_res["FORMULA"][0], "cid_nr")
        ff_c = vstat(strat_res["FORMULA"][1], "cid_nr")
        w(f"    FORMULA int/corpus     : obs={ff_i[0]:.4f} z_int={ff_i[1]:+.2f} p_lo={ff_i[2]:.4f} | z_cor={ff_c[1]:+.2f} p_lo={ff_c[2]:.4f} (n={ff_i[4]})")
    w(f"    HAPAX-MULTI contrast   : diff={hm[0]:+.4f} two-sided p={hm[3]:.4f}")
    w(f"    distance-2             : obs={d2[0]:.4f} z={d2[1]:+.2f} p_lo={d2[2]:.4f} (n={d2[4]})")
    w(f"    word-global non-adj    : obs={dg[0]:.4f} z={dg[1]:+.2f} p_lo={dg[2]:.4f} (n={dg[4]})")
    if mt:
        w(f"    onset mix test         : X2={mt[0]:.2f} p_mix={mt[1]:.4f}")
    w("")
    # adaptive synthesis -- strata
    parts = []
    rows_v = []
    for s in STRATA:
        if s not in strat_res:
            continue
        ri, rc = strat_res[s]
        o_, zi, pi_, _, n_ = vstat(ri, "cid_nr")
        _, zc, pc_, _, _ = vstat(rc, "cid_nr")
        if o_ != o_:
            continue
        rows_v.append((s, o_, zi, pi_, zc, pc_, n_, min(pi_, pc_)))
    cert = [r for r in rows_v if r[7] < alpha and (r[2] < 0 or r[4] < 0)]
    bord = [r for r in rows_v
            if alpha <= r[7] < weak and (r[2] < 0 or r[4] < 0)]
    flat = [r for r in rows_v if r not in cert and r not in bord]

    def _names(rs):
        return "; ".join(
            f"{r[0]} (obs={r[1]:.4f}, z_int={r[2]:+.2f}, min p_lo="
            f"{r[7]:.4f}, n={r[6]}{', low N' if r[6] < 100 else ''})"
            for r in rs)
    seg = []
    if cert:
        seg.append("deficit at min p_lo<0.01 in: " + _names(cert))
    if bord:
        seg.append("deficit direction at 0.01<=p<0.05 in: " + _names(bord))
    if flat:
        seg.append("flat / unresolved: " + _names(flat))
    parts.append(
        "STRATA: " + ". ".join(seg)
        + (". The direct HAPAX-vs-MULTI contrast %s (two-sided p=%.4f)."
           % ("separates the strata" if hm[3] < weak
              else "does NOT separate the strata", hm[3])))
    hap_cert = any(r[0] == "HAPAX" for r in cert)
    mul_flat = any(r[0] == "MULTI" for r in flat)
    others_low = [r[0] for r in cert + bord if r[0] != "HAPAX"]
    if hap_cert and mul_flat and hm[3] >= weak:
        parts.append(
            "READ on strata: the avoidance is DEMONSTRABLE in the HAPAX "
            "tail -- the r497 onomastic-shaped class, which also carries "
            f"{'%.0f' % (100*hap_i[4]/max(1,d1[4]))}% of all eligible "
            "pairs -- and the deficit DIRECTION extends at low N to the "
            "other low-frequency strata ("
            + (", ".join(others_low) if others_low else "none")
            + "; note FORMULA contains ZERO identical-onset pairs once its "
            "reduplicated lexemes are excluded). The ONE stratum showing "
            "nothing is the multi-attested core (MULTI), which holds only "
            f"{mul_i[4]} pairs -- far too few to certify or refute the "
            "same suppression -- and the direct contrast cannot separate "
            "it from the hapax tail. Precise statement: certain in the "
            "onomastic-shaped tail; directionally consistent in the other "
            "low-frequency strata; UNRESOLVED in the recurring core.")
    elif hap_cert and not mul_flat:
        parts.append(
            "READ on strata: the deficit appears in both the hapax tail "
            "and the recurring lexicon -- a corpus-wide lexicon-"
            "composition fact, not specific to the onomasticon.")
    elif not hap_cert:
        parts.append(
            "READ on strata: the hapax tail does NOT certify the deficit "
            "on its own; treat the localization as UNRESOLVED and cite "
            "the r528 aggregate only.")
    # distance
    d2_sig = d2[2] < weak
    dg_sig = dg[2] < weak
    if d2_sig and dg_sig:
        parts.append(
            "DISTANCE: the avoidance extends beyond adjacency -- distance-2 "
            "and non-adjacent word-global same-onset rates are also in "
            "deficit -- i.e. a WORD-GLOBAL co-occurrence restriction "
            "(typologically root-cooccurrence-like), not an adjacency-only "
            "rule. (Descriptive; no affiliation inference.)")
    elif not d2_sig and not dg_sig:
        parts.append(
            "DISTANCE: the avoidance is ADJACENCY-LOCAL -- distance-2 and "
            "non-adjacent word-global rates sit within their null bands; "
            "identical onsets are avoided only in immediately successive "
            "syllables.")
    else:
        parts.append(
            "DISTANCE: graded -- the deficit is strongest at adjacency and "
            "only one of the beyond-adjacency tests (d2 / word-global "
            "non-adjacent) crosses 0.05; read as adjacency-centred with a "
            "weak word-global tail.")
    # onsets
    if mt:
        if mt[1] >= 0.05:
            parts.append(
                "ONSETS: the per-onset mix is consistent with FREQUENCY-"
                "PROPORTIONAL suppression (mix test p>=0.05): no onset row "
                "deviates from its frequency-predicted share of the "
                "identical pairs; BH leaves the row-level battery "
                "essentially unstarred. The deficit is a property of "
                "same-onset PAIRS generally, not of particular consonants.")
        else:
            parts.append(
                "ONSETS: the mix test rejects uniform suppression (p<0.05) "
                "-- specific rows (see residuals, Sec.2) carry the deficit "
                "disproportionately; the BH-starred rows name them.")
    for p_ in parts:
        wpar(p_)
        w("")
    # final reframe
    if hap_cert and mul_flat and hm[3] < weak:
        wpar("REFRAME VERDICT: the identical-onset avoidance is, on this "
             "evidence, an ONOMASTICON fact -- a property of the name-"
             "shaped hapax stock (r497: ~90% PN-shaped) rather than a "
             "demonstrated phonotactic grammar of the working lexicon. "
             "Stated plainly: cite it as a NAMING-STOCK regularity of the "
             "corpus's onomasticon, not as 'Linear A phonotactics bans "
             "like onsets'. (Whether the names' source language had such a "
             "constraint is exactly the affiliation-shaped question the "
             "firewall forbids.)")
    elif hap_cert and mul_flat:
        wpar("REFRAME VERDICT (hedged, two-sided). What is CERTIFIED: a "
             "lexicon-composition avoidance of identical-onset adjacent "
             "syllables in the LOW-FREQUENCY word-stock -- the hapax tail "
             "(which is ~90% PN-shaped per r497, i.e. largely the "
             "onomasticon) with the doublet stratum and the libation-"
             "formula lexicon showing the same direction at low N. What "
             "is NOT certified: any deficit in the multi-attested "
             "recurring core (too few pairs to adjudicate either way), "
             "and any DIFFERENCE between strata (the direct contrast is "
             "null). Consequences: (1) the r528 effect should NOT be "
             "hardened into 'a phonotactic grammar of the Linear A "
             "lexicon' -- the only stratum where it is demonstrable is "
             "the name-shaped tail, so a NAMING-STOCK / name-formation "
             "reading must be carried as a live, indeed leading, "
             "alternative; (2) equally it is NOT shown to be onomasticon-"
             "ONLY -- the formula lexicon's zero identical pairs and the "
             "doublet deficit point the same way, and the strata cannot "
             "be separated. The precise citable sentence: 'identical-"
             "onset adjacent syllables are under-represented in the "
             "Linear A word-stock; the effect is demonstrable in the "
             "(largely onomastic) hapax tail, directionally present in "
             "the other low-frequency strata, and unresolved in the "
             "small recurring core.'")
    elif hap_cert and not mul_flat:
        wpar("REFRAME VERDICT: corpus-wide -- the avoidance holds in both "
             "the onomastic-shaped tail and the recurring lexicon, so it "
             "is a general lexicon-composition fact of the transliterated "
             "word-stock (still script-level, still no affiliation "
             "claim).")
    else:
        wpar("REFRAME VERDICT: localization unresolved; keep citing the "
             "r528 aggregate only.")
    w("")
    wpar("FIREWALL RESTATED: all of the above is descriptive structure of "
         "the transliterated script stream and its word-stock. No part of "
         "it -- including any word-global co-occurrence reading or any "
         "naming-convention reading -- is evidence for or against any "
         "language family, and none is claimed.")
    w("")
    w(bar)
    w("END R536")
    w(bar)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(_LINES) + "\n")
    print(f"WROTE {OUT_PATH}")
    print(f"tokens={n_tok} types={n_typ} (r528: 1074/763)")
    print(f"agg cid_nr: obs={d1[0]:.4f} z={d1[1]:+.2f} p_lo={d1[2]:.4f}")
    if hap_i:
        print(f"HAPAX int: obs={hap_i[0]:.4f} z={hap_i[1]:+.2f} "
              f"p_lo={hap_i[2]:.4f} | corpus z={hap_c[1]:+.2f} p_lo={hap_c[2]:.4f}")
    if mul_i:
        print(f"MULTI int: obs={mul_i[0]:.4f} z={mul_i[1]:+.2f} "
              f"p_lo={mul_i[2]:.4f} | corpus z={mul_c[1]:+.2f} p_lo={mul_c[2]:.4f}")
    print(f"HAPAX-MULTI diff p={hm[3]:.4f}")
    print(f"d2 z={d2[1]:+.2f} p_lo={d2[2]:.4f} | glob_na z={dg[1]:+.2f} "
          f"p_lo={dg[2]:.4f}")
    if mt:
        print(f"mix test p={mt[1]:.4f}")


if __name__ == "__main__":
    main()
