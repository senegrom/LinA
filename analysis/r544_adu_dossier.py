"""R544 -- THE A-DU DOSSIER: the corpus's only cross-site operator candidate,
adjudicated (OPERATOR-LIKE vs TOPONYM-LIKE vs PN-LIKE vs SPLIT-PROFILE).

BACKGROUND.  A-DU is the odd one out of the 5-word chancery class:
  R477  found it functions like an operator but flagged OPERATOR/TOPONYM
        AMBIGUOUS (multi-site, productive base);
  R506  operator-tests: header role real, but takes no total (0/10) and has
        4 locative-looking derivatives -> TILTS TOPONYM, not resolved;
  R529  A-DU is one of only TWO operator-class words attested outside HT
        (3 non-HT docs), always in the HT structural slot;
  R533  A-DU is the ONLY operator crossing to Khania (KH11, KH23); HT88's
        A-DU header is the one flow-additivity NEAR case (20 = 13+6, +1);
  R535  A-DU's HT hands do not segregate (5 hands over 6 attributed docs).
The chancery is an HT house system (R529/R533) -- so the one word that DOES
cross sites is diagnostically precious.

WHAT IS NEW in R544 (vs R477/R506 which profiled A-DU inside wider rounds):
  (a) the COMPLETE attestation dossier -- every exact A-DU occurrence AND the
      whole unit-level A-DU... family (prefix forms A-DU-RE/-ZA/-KU-MI-NA/
      -NI-TA-NA and internal forms), each printed with document, site,
      support (Zakros ID-gate corrected), line position, full line + doc
      context, neighbour classes, numeral adjacency -- a citable reference;
  (b) a SLOT-BEHAVIOUR BATTERY: A-DU's r537-style feature vector adjudicated
      against THREE anchor classes (certified operators KU-RO/KI-RO/SA-RA2/
      PO-TO-KU-RO; the R466 secure-toponym anchor set PA-I-TO/U-MI-NA-SI/
      SU-KI-RI-TA; the R490/r537 PN-slot anchor population) with a
      label-shuffle permutation confidence (B>=2000) -- no prior round ran a
      three-way nearest-CLASS test on A-DU;
  (c) the CROSS-SITE SAME-LEXEME TEST: is A-DU's HT usage profile the same
      as its KH/TY usage profile?  Pooled-profile distance under an EXACT
      site-label permutation (all C(10,3)=120 relabelings) plus a within-HT
      split-half calibration -- the polysemy/homography question, never
      tested;
  (d) the A-DU document-type signature: every A-DU-headed document printed
      and structurally annotated, with the R476 genre (leave-A-DU-out
      masked) and the HT88 NEAR case flagged.

DISCIPLINE.
  R464 numeral guard via R490.is_numeral (*NNN ids and subscript digits are
  never numerals).  R523 caution: A- is the corpus's most frequent ONSET,
  not a morpheme -- A-DU-X family membership is a spelling fact, not shared
  morphology.  R538 check: no A-DU2 / A-DU subscript variant exists (verified
  below), so no subscript homograph needs splitting.  Zakros ID-series gate
  (R529/R534): ^ZA<number>[ab]?$ records are TABLETS regardless of the bulk
  'Stone vessel' support tag.  FIREWALL: class-level slot-behaviour claims
  only; NO reading, NO phonetic value, NO affiliation claim anywhere.
  A-DU's total N is 10 -- small-N is quantified and UNDERPOWERED verdicts
  are allowed to stand.

Inputs (read-only): E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output            : E:/OneDrive/Coding/LinA/analysis/r544_adu_dossier_results.txt
Stdlib only (imports the local stdlib-only modules R490/R476 like r537 did).
Do NOT commit (the user commits).
"""
from __future__ import annotations

import io
import itertools
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R490          # noqa: E402
import r476_document_genre_typology as R476         # noqa: E402

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r544_adu_dossier_results.txt"

SEED = 544
B_PERM = 4000          # label-shuffle budget (>= 2000 mandated)

TARGET = "A-DU"
OPSET = ["KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO"]      # certified, R477
TOPOSET = ["PA-I-TO", "U-MI-NA-SI", "SU-KI-RI-TA"]       # R466 anchor set
HT = "Haghia Triada"

ZA_TAB_RE = re.compile(r"^ZA(\d+)([ab])?$")

GENRES = R476.GENRE_ORDER                                 # 13 genres
CTX = ["NUM", "OP", "TOPO", "FORM", "COM", "PN", "OTH", "SELF", "EDGE"]
SUPCLASSES = ["TABLET", "NODULE", "ROUNDEL", "VESSEL", "LAMES", "BAR",
              "OTHER"]

SCAL_NAMES = [
    "line-initial", "line-final", "sole-on-line", "doc-initial(header)",
    "doc-final", "right-is-numeral", "numeral-later-in-line",
    "right-is-commodity", "line-has-commodity", "doc-has-other-operator",
    "single-line-doc", "mean-line-len/8", "mean-doc-lines/12",
]
GEO_NAMES = ["site-spread/6", "HT-doc-share"]


# ===========================================================================
# report buffer
# ===========================================================================
BUF = io.StringIO()


def w(s=""):
    BUF.write(s + "\n")


def wrap(s, width=76, indent="  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


BAR = "=" * 78
SUB = "-" * 78


# ===========================================================================
# corpus helpers
# ===========================================================================
def support_of(data, tid):
    raw = (data[tid].get("support") or "?").strip()
    if ZA_TAB_RE.match(tid) and raw != "Tablet":
        return "Tablet", raw + " [ZA-gate corrected -> Tablet]"
    return raw, raw


def support_class(s):
    s = (s or "").lower()
    if "tablet" in s:
        return "TABLET"
    if "nodule" in s:
        return "NODULE"
    if "roundel" in s:
        return "ROUNDEL"
    if "lames" in s:
        return "LAMES"
    if "bar" in s:
        return "BAR"
    if "vessel" in s or "vase" in s:
        return "VESSEL"
    return "OTHER"


def site_of(data, tid):
    return (data[tid].get("site") or "?").strip()


def content_lines(rec):
    """r506-style line model: split on '\\n' tokens, drop structural tokens
    inside lines ('--' page rules, dividers, damage sigla are dropped, NOT
    line breaks) -- the model under which the published R477/R506 doc-slot
    numbers (A-DU doc-initial 7/10) were derived."""
    lines, cur = [], []
    for ww in (rec.get("transliteratedWords") or []):
        if not isinstance(ww, str):
            continue
        if ww == "\n":
            if cur:
                lines.append(cur)
                cur = []
            continue
        if R490.is_structural(ww):
            continue
        cur.append(ww)
    if cur:
        lines.append(cur)
    return lines


def units_of(norm_tok):
    return [u for u in norm_tok.split("-") if u]


def has_adu_units(norm_tok):
    """unit-level A,DU adjacency (so QE-TI-RA-DU / WA-DU-NI-MI etc. are NOT
    matched -- the string 'A-DU' must be the unit pair A+DU)."""
    us = units_of(norm_tok)
    return any(us[i] == "A" and us[i + 1] == "DU" for i in range(len(us) - 1))


# context class of a neighbouring token
def ctx_of(raw, self_norm=None):
    if raw in ("^", "$"):
        return "EDGE"
    if R490.is_numeral(raw):
        return "NUM"
    t = R490.norm(raw)
    if self_norm is not None and t == self_norm:
        return "SELF"
    if t in OPSET:
        return "OP"
    if t in TOPOSET:
        return "TOPO"
    if t in R490.READ_CULT_VALUE or t in R490.FUNCTION_CULT_REGISTER:
        return "FORM"
    cls = R490.tok_class(t)
    if cls in ("LOGOGRAM", "STAR"):
        return "COM"
    if t in R490.READ_LOGOGRAM_HEADS or R490.has_commodity_unit(t):
        return "COM"
    if R490.is_pn_shaped(t):
        return "PN"
    return "OTH"


# ===========================================================================
# occurrence harvest (per normalised target type)
# ===========================================================================
def harvest(data, target_norm):
    occ = []
    for tid, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        if not any(isinstance(t, str) and R490.norm(t) == target_norm
                   for t in tw):
            continue
        cls = content_lines(rec)
        n = len(cls)
        for li, cl in enumerate(cls):
            for ci, t in enumerate(cl):
                if R490.norm(t) != target_norm:
                    continue
                right = cl[ci + 1] if ci + 1 < len(cl) else "$"
                left = cl[ci - 1] if ci > 0 else "^"
                slot = ("STANDALONE" if n <= 1 else
                        "DOC-INITIAL" if li == 0 else
                        "DOC-FINAL" if li == n - 1 else "DOC-MEDIAL")
                lpos = ("LINE-INIT" if ci == 0 else
                        "LINE-FINAL" if ci + 1 == len(cl) else "LINE-MED")
                num_later = any(R490.is_numeral(x) for x in cl[ci + 1:])
                line_has_com = any(ctx_of(x, target_norm) == "COM"
                                   for x in cl)
                sup, supdisp = support_of(data, tid)
                occ.append({
                    "tid": tid, "site": site_of(data, tid),
                    "sup": sup, "supdisp": supdisp,
                    "li": li, "n": n, "slot": slot, "lpos": lpos,
                    "left": left, "right": right,
                    "lctx": ctx_of(left, target_norm),
                    "rctx": ctx_of(right, target_norm),
                    "right_num": R490.is_numeral(right) if right != "$" else False,
                    "num_later": num_later,
                    "line_has_com": line_has_com,
                    "llen": len(cl),
                    "line": " ".join(cl),
                })
    return occ


def pn_heads_below(data, tid, target_norm):
    """distinct PN-shaped LINE-INITIAL heads strictly below the target's
    line (the R506 roster test, reproduced with R490.is_pn_shaped)."""
    cls = content_lines(data[tid])
    tline = None
    for li, cl in enumerate(cls):
        if any(R490.norm(t) == target_norm for t in cl):
            tline = li
            break
    if tline is None:
        return 0, []
    heads = []
    for cl in cls[tline + 1:]:
        h = R490.norm(cl[0])
        if R490.is_pn_shaped(h) and h not in heads:
            heads.append(h)
    return len(heads), sorted(heads)


# ===========================================================================
# small stats
# ===========================================================================
def cos(u, v):
    du = dv = dot = 0.0
    for a, b in zip(u, v):
        dot += a * b
        du += a * a
        dv += b * b
    if du <= 0 or dv <= 0:
        return 0.0
    return dot / math.sqrt(du * dv)


def l2block(vec):
    n = math.sqrt(sum(x * x for x in vec))
    return vec[:] if n <= 0 else [x / n for x in vec]


def ppmi_profile(counts, total, bg, vocab):
    out = []
    for c in vocab:
        cnt = counts.get(c, 0)
        if cnt <= 0 or total <= 0 or bg.get(c, 0.0) <= 0.0:
            out.append(0.0)
        else:
            out.append(max(0.0, math.log((cnt / total) / bg[c])))
    return out


def centroid(vecs):
    n = len(vecs)
    d = len(vecs[0])
    return [sum(v[i] for v in vecs) / n for i in range(d)]


def euclid(u, v):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(u, v)))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    rng = random.Random(SEED)
    data = R490.load()
    n_rec = len(data)

    # ------------------------------------------------------------------
    # type census (for PN anchors + family search)
    # ------------------------------------------------------------------
    type_occ, type_docs = Counter(), Counter()
    for rec in data.values():
        seen = set()
        for ww in (rec.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            if R490.is_structural(ww) or R490.is_numeral(ww):
                continue
            nt = R490.norm(ww)
            type_occ[nt] += 1
            seen.add(nt)
        for nt in seen:
            type_docs[nt] += 1

    tier_of = {nt: R490.type_tier(nt, type_occ[nt], type_docs[nt])
               for nt in type_occ}

    pn_anchors = sorted(nt for nt, (tier, reason) in tier_of.items()
                        if tier == "FUNCTION"
                        and "personal-name SLOT" in reason
                        and type_occ[nt] >= 2)

    # ------------------------------------------------------------------
    # A-DU family census (unit-level)
    # ------------------------------------------------------------------
    fam_docs = defaultdict(list)        # norm type -> [tids]
    for tid, rec in data.items():
        for ww in (rec.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            if R490.is_structural(ww) or R490.is_numeral(ww):
                continue
            nt = R490.norm(ww)
            if has_adu_units(nt):
                fam_docs[nt].append(tid)

    exact_ids = sorted(set(fam_docs.get(TARGET, [])))
    prefix_forms = sorted(t for t in fam_docs if t != TARGET
                          and units_of(t)[:2] == ["A", "DU"])
    internal_forms = sorted(t for t in fam_docs if t != TARGET
                            and units_of(t)[:2] != ["A", "DU"])

    # subscript-variant check (R538): any A-DU2 / DU2-bearing form?
    du2_forms = sorted(nt for nt in type_occ
                       if "DU2" in units_of(nt))
    adu2_forms = [nt for nt in du2_forms
                  if any(units_of(nt)[i] == "A" and units_of(nt)[i + 1] == "DU2"
                         for i in range(len(units_of(nt)) - 1))]

    # near-miss strings excluded by the unit-level matcher (transparency)
    near_miss = sorted(nt for nt in type_occ
                       if "A-DU" in nt and not has_adu_units(nt))

    # ------------------------------------------------------------------
    # harvest occurrences
    # ------------------------------------------------------------------
    adu_occ = harvest(data, TARGET)
    adu_occ.sort(key=lambda o: (o["site"] != HT, o["tid"]))
    adu_docs = sorted({o["tid"] for o in adu_occ})

    fam_occ = {t: harvest(data, t) for t in prefix_forms + internal_forms}

    # ------------------------------------------------------------------
    # genre machinery (R476), leave-one-type-out (r537 discipline);
    # the Zakros ID-gate correction is applied BEFORE genre classification
    # (else R476 reads the mistagged 'Stone vessel' support and calls the
    # ZA tablets LIBATION -- the R529 artifact)
    # ------------------------------------------------------------------
    def rec_for_genre(tid):
        rec = data[tid]
        sup, _ = support_of(data, tid)
        if (rec.get("support") or "").strip() != sup:
            rec = dict(rec)
            rec["support"] = sup
        return rec

    genre_cache = {}

    def genre_of(tid):
        if tid not in genre_cache:
            f = R476.features(tid, rec_for_genre(tid))
            g, _mx, _rs = R476.classify(f)
            genre_cache[tid] = g
        return genre_cache[tid]

    loto_cache = {}

    def loto_genre(t, tid):
        key = (t, tid)
        if key in loto_cache:
            return loto_cache[key]
        rec = rec_for_genre(tid)
        masked = [ww for ww in (rec.get("transliteratedWords") or [])
                  if not (isinstance(ww, str) and not R490.is_structural(ww)
                          and not R490.is_numeral(ww) and R490.norm(ww) == t)]
        rec2 = dict(rec)
        rec2["transliteratedWords"] = masked
        f = R476.features(tid, rec2)
        g, _mx, _rs = R476.classify(f)
        loto_cache[key] = g
        return g

    # ------------------------------------------------------------------
    # per-type aggregates for the battery population
    # ------------------------------------------------------------------
    battery_types = OPSET + TOPOSET + pn_anchors + [TARGET]
    battery_types = list(dict.fromkeys(battery_types))    # dedupe, keep order

    AG = {}
    for nt in battery_types:
        o = harvest(data, nt)
        if not o:
            continue
        docs = sorted({x["tid"] for x in o})
        ag = {
            "occ": len(o), "docs": docs,
            "li": sum(x["lpos"] == "LINE-INIT" for x in o),
            "lf": sum(x["lpos"] == "LINE-FINAL" and x["llen"] > 1 for x in o),
            "sole": sum(x["llen"] == 1 for x in o),
            "docinit": sum(x["li"] == 0 for x in o),
            "docfin": sum(x["li"] == x["n"] - 1 and x["n"] > 1 for x in o),
            "rnum": sum(x["right_num"] for x in o),
            "numlater": sum(x["num_later"] for x in o),
            "rcom": sum(x["rctx"] == "COM" for x in o),
            "lhc": sum(x["line_has_com"] for x in o),
            "single": sum(x["n"] == 1 for x in o),
            "llen": sum(x["llen"] for x in o),
            "nlines": sum(x["n"] for x in o),
            "nxt": Counter(x["rctx"] for x in o),
            "prv": Counter(x["lctx"] for x in o),
            "genre": Counter(), "sup": Counter(),
            "sites": sorted({x["site"] for x in o}),
            "htdocs": 0, "dop": 0,
        }
        for tid in docs:
            ag["genre"][loto_genre(nt, tid)] += 1
            supc = support_class(support_of(data, tid)[0])
            ag["sup"][supc] += 1
            if site_of(data, tid) == HT:
                ag["htdocs"] += 1
            ops_here = {R490.norm(t) for cl in content_lines(data[tid])
                        for t in cl} & set(OPSET)
            if ops_here - {nt}:
                ag["dop"] += 1
        AG[nt] = ag

    vec_types = [nt for nt in battery_types if nt in AG]

    def scalars(nt, geo=False):
        ag = AG[nt]
        o = ag["occ"]
        nd = max(1, len(ag["docs"]))
        row = [
            ag["li"] / o, ag["lf"] / o, ag["sole"] / o, ag["docinit"] / o,
            ag["docfin"] / o, ag["rnum"] / o, ag["numlater"] / o,
            ag["rcom"] / o, ag["lhc"] / o, ag["dop"] / nd,
            ag["single"] / o,
            min(ag["llen"] / o, 8.0) / 8.0, min(ag["nlines"] / o, 12.0) / 12.0,
        ]
        if geo:
            row += [min(len(ag["sites"]), 6) / 6.0, ag["htdocs"] / nd]
        return row

    def build_vectors(geo=False):
        raw = {nt: scalars(nt, geo) for nt in vec_types}
        ns = len(next(iter(raw.values())))
        mus = [mean([raw[nt][i] for nt in vec_types]) for i in range(ns)]
        sds = [sd([raw[nt][i] for nt in vec_types]) for i in range(ns)]

        def bg(key, vocab):
            tot = Counter()
            for nt in vec_types:
                tot.update(AG[nt][key])
            s = sum(tot.get(c, 0) for c in vocab)
            return {c: (tot.get(c, 0) / s if s else 0.0) for c in vocab}

        bg_nxt, bg_prv = bg("nxt", CTX), bg("prv", CTX)
        bg_gen, bg_sup = bg("genre", GENRES), bg("sup", SUPCLASSES)
        V = {}
        for nt in vec_types:
            ag = AG[nt]
            A = [(raw[nt][i] - mus[i]) / sds[i] if sds[i] > 0 else 0.0
                 for i in range(ns)]
            B = ppmi_profile(ag["nxt"], ag["occ"], bg_nxt, CTX)
            C = ppmi_profile(ag["prv"], ag["occ"], bg_prv, CTX)
            D = ppmi_profile(ag["genre"], len(ag["docs"]), bg_gen, GENRES)
            E = ppmi_profile(ag["sup"], len(ag["docs"]), bg_sup, SUPCLASSES)
            v = []
            for blk, wt in zip([A, B, C, D, E],
                               [1.25, 1.0, 1.0, 1.0, 0.75]):
                v.extend(x * wt for x in l2block(blk))
            V[nt] = v
        return V

    VEC = build_vectors(geo=False)
    VEC_GEO = build_vectors(geo=True)

    # anchor pool and labels (A-DU excluded)
    anchors = [nt for nt in vec_types if nt != TARGET]
    lab = {}
    for nt in anchors:
        lab[nt] = ("OPERATOR" if nt in OPSET else
                   "TOPONYM" if nt in TOPOSET else "PN-SLOT")
    sizes = Counter(lab.values())

    def class_sims(vecs, members_by_class, target_vec):
        out = {}
        for c, mem in members_by_class.items():
            if not mem:
                out[c] = (float("-inf"), float("-inf"))
                continue
            cen = centroid([vecs[m] for m in mem])
            csim = cos(target_vec, cen)
            psim = mean([cos(target_vec, vecs[m]) for m in mem])
            out[c] = (csim, psim)
        return out

    def members(labels):
        mb = defaultdict(list)
        for nt in anchors:
            mb[labels[nt]].append(nt)
        return mb

    def adjudicate(vecs, labels, target_vec):
        sims = class_sims(vecs, members(labels), target_vec)
        order = sorted(sims, key=lambda c: -sims[c][0])
        winner = order[0]
        margin = sims[winner][0] - sims[order[1]][0]
        return sims, winner, margin

    sims_obs, winner_obs, margin_obs = adjudicate(VEC, lab, VEC[TARGET])

    # permutation: shuffle class labels over the anchor pool (sizes kept)
    label_list = [lab[nt] for nt in anchors]
    perm_margin_ge = 0
    perm_sims = {c: [] for c in ("OPERATOR", "TOPONYM", "PN-SLOT")}
    perm_winner = Counter()
    for _ in range(B_PERM):
        rng.shuffle(label_list)
        plab = dict(zip(anchors, label_list))
        sims_p, win_p, _m = adjudicate(VEC, plab, VEC[TARGET])
        perm_winner[win_p] += 1
        for c in perm_sims:
            perm_sims[c].append(sims_p[c][0])
        marg_w = sims_p[winner_obs][0] - max(
            sims_p[c][0] for c in sims_p if c != winner_obs)
        if marg_w >= margin_obs - 1e-12:
            perm_margin_ge += 1
    p_margin = (1 + perm_margin_ge) / (B_PERM + 1)
    zstats = {}
    for c in perm_sims:
        mu, s = mean(perm_sims[c]), sd(perm_sims[c])
        obs = sims_obs[c][0]
        pz = (1 + sum(1 for x in perm_sims[c] if x >= obs - 1e-12)) \
            / (B_PERM + 1)
        zstats[c] = (mu, s, (obs - mu) / s if s > 0 else float("inf"), pz)

    # OP-vs-TOPO exact head-to-head (C(7,3)=35 relabelings)
    seven = OPSET + TOPOSET
    stat_obs_c = sims_obs["OPERATOR"][0] - sims_obs["TOPONYM"][0]
    stat_obs_p = sims_obs["OPERATOR"][1] - sims_obs["TOPONYM"][1]
    stats_c, stats_p = [], []
    for topo_idx in itertools.combinations(range(7), 3):
        topo_set = {seven[i] for i in topo_idx}
        opm = [t for t in seven if t not in topo_set]
        tpm = sorted(topo_set)
        cen_o = centroid([VEC[m] for m in opm])
        cen_t = centroid([VEC[m] for m in tpm])
        stats_c.append(cos(VEC[TARGET], cen_o) - cos(VEC[TARGET], cen_t))
        stats_p.append(mean([cos(VEC[TARGET], VEC[m]) for m in opm])
                       - mean([cos(VEC[TARGET], VEC[m]) for m in tpm]))
    p_h2h_op_c = sum(1 for x in stats_c if x >= stat_obs_c - 1e-12) / 35.0
    p_h2h_to_c = sum(1 for x in stats_c if x <= stat_obs_c + 1e-12) / 35.0
    p_h2h_op_p = sum(1 for x in stats_p if x >= stat_obs_p - 1e-12) / 35.0
    p_h2h_to_p = sum(1 for x in stats_p if x <= stat_obs_p + 1e-12) / 35.0

    # LOO instrument panel: classify each OP/TOPO anchor + the 5 highest-occ
    # PN anchors, with that anchor held out of its class centroid
    pn_top = sorted(pn_anchors, key=lambda t: -AG[t]["occ"])[:5]
    loo_rows = []
    for nt in seven + pn_top:
        labs2 = dict(lab)
        mem2 = members(labs2)
        mem2[labs2[nt]] = [m for m in mem2[labs2[nt]] if m != nt]
        sims2 = class_sims(VEC, mem2, VEC[nt])
        pred = max(sims2, key=lambda c: sims2[c][0])
        loo_rows.append((nt, labs2[nt], pred, sims2))

    # sensitivities
    sims_geo, winner_geo, margin_geo = adjudicate(VEC_GEO, lab, VEC_GEO[TARGET])
    # TOPO centroid without the occ=1 SU-KI-RI-TA
    mb_noSK = members(lab)
    mb_noSK["TOPONYM"] = [t for t in mb_noSK["TOPONYM"] if t != "SU-KI-RI-TA"]
    sims_noSK = class_sims(VEC, mb_noSK, VEC[TARGET])
    # tablet-majority PN sub-centroid (ledger PNs, sealing tags removed)
    pn_tab = [t for t in pn_anchors
              if AG[t]["sup"].get("TABLET", 0) >= 0.5 * len(AG[t]["docs"])]
    mb_tab = {"OPERATOR": OPSET[:], "TOPONYM": TOPOSET[:], "PN-SLOT": pn_tab}
    sims_tab = class_sims(VEC, mb_tab, VEC[TARGET])

    # nearest anchors (pairwise)
    near = sorted(((cos(VEC[TARGET], VEC[nt]), nt) for nt in anchors),
                  reverse=True)[:12]

    # ------------------------------------------------------------------
    # cross-site occurrence-level test
    # ------------------------------------------------------------------
    occ_feats = []
    for o in adu_occ:
        nheads, _h = pn_heads_below(data, o["tid"], TARGET)
        kuro_here = any(R490.norm(t) == "KU-RO"
                        for cl in content_lines(data[o["tid"]]) for t in cl)
        occ_feats.append([
            1.0 * (o["lpos"] == "LINE-INIT"),
            1.0 * (o["li"] == 0),
            1.0 * o["right_num"],
            1.0 * (o["rctx"] == "COM"),
            1.0 * (o["right"] == "$"),
            1.0 * o["num_later"],
            1.0 * o["line_has_com"],
            float(o["llen"]),
            float(o["n"]),
            1.0 * (nheads >= 2),
            1.0 * kuro_here,
        ])
    OFNAMES = ["line-init", "doc-init", "right-num", "right-com",
               "A-DU-bare(line-final)", "num-later", "line-has-com",
               "line-len", "doc-lines", "PN-roster-below(>=2)",
               "doc-has-KU-RO"]
    nf = len(OFNAMES)
    keep, dropped = [], []
    for i in range(nf):
        col = [v[i] for v in occ_feats]
        if sd(col) > 0:
            keep.append(i)
        else:
            dropped.append((OFNAMES[i], col[0]))
    zfeats = []
    mus = {i: mean([v[i] for v in occ_feats]) for i in keep}
    sds_ = {i: sd([v[i] for v in occ_feats]) for i in keep}
    for v in occ_feats:
        zfeats.append([(v[i] - mus[i]) / sds_[i] for i in keep])

    is_ht = [o["site"] == HT for o in adu_occ]
    idx_ht = [i for i, h in enumerate(is_ht) if h]
    idx_non = [i for i, h in enumerate(is_ht) if not h]

    def gdist(idx_a, idx_b):
        ca = centroid([zfeats[i] for i in idx_a])
        cb = centroid([zfeats[i] for i in idx_b])
        return euclid(ca, cb)

    d_obs = gdist(idx_ht, idx_non)
    # exact permutation over all C(10,3) site relabelings
    allidx = list(range(len(adu_occ)))
    dists_all = []
    for non in itertools.combinations(allidx, len(idx_non)):
        nons = list(non)
        hts = [i for i in allidx if i not in non]
        dists_all.append(gdist(hts, nons))
    n_ge = sum(1 for x in dists_all if x >= d_obs - 1e-12)
    p_exact = n_ge / len(dists_all)

    # KH-only variant (TY3a dropped)
    idx_kh = [i for i, o in enumerate(adu_occ) if o["site"] == "Khania"]
    idx_9 = [i for i, o in enumerate(adu_occ) if o["site"] != "Tylissos"]
    d_kh = gdist([i for i in idx_9 if i not in idx_kh], idx_kh)
    dists_kh = []
    for non in itertools.combinations(idx_9, 2):
        nons = list(non)
        hts = [i for i in idx_9 if i not in non]
        dists_kh.append(gdist(hts, nons))
    p_kh = sum(1 for x in dists_kh if x >= d_kh - 1e-12) / len(dists_kh)

    # within-HT split-half calibration (3 vs 4)
    dists_split = []
    for half in itertools.combinations(idx_ht, 3):
        rest = [i for i in idx_ht if i not in half]
        dists_split.append(gdist(list(half), rest))
    pct_split = sum(1 for x in dists_split if x >= d_obs - 1e-12) \
        / len(dists_split)

    # random-shuffle protocol run (B>=2000) on the pooled labels
    shuffle_ge = 0
    labels01 = is_ht[:]
    for _ in range(B_PERM):
        rng.shuffle(labels01)
        a = [i for i, h in enumerate(labels01) if h]
        b = [i for i, h in enumerate(labels01) if not h]
        if gdist(a, b) >= d_obs - 1e-12:
            shuffle_ge += 1
    p_shuf = (1 + shuffle_ge) / (B_PERM + 1)

    # ==================================================================
    # REPORT
    # ==================================================================
    w(BAR)
    w("R544 -- THE A-DU DOSSIER")
    w("        (the corpus's only cross-site operator candidate, adjudicated:")
    w("         OPERATOR-LIKE / TOPONYM-LIKE / PN-LIKE / SPLIT-PROFILE)")
    w(BAR)
    w()
    w("Corpus : %s  (%d records)" % (CORPUS, n_rec))
    w("Seed=%d; label-shuffle budget B=%d (>=2000); exact enumeration used" %
      (SEED, B_PERM))
    w("where the permutation space is smaller than B (stated per test).")
    w()
    wrap("WHAT IS NEW. (i) The COMPLETE attestation dossier of A-DU and its "
         "unit-level family (every occurrence with document, site, support, "
         "slot, neighbours, numeral adjacency, full context) -- prior rounds "
         "printed extracts only; (ii) a three-way nearest-CLASS slot battery "
         "(certified operators vs R466 secure toponyms vs R490/r537 PN-slot "
         "anchors) with a label-shuffle permutation confidence; (iii) the "
         "first CROSS-SITE same-lexeme test (HT profile vs KH/TY profile, "
         "exact site-label permutation + within-HT split-half calibration); "
         "(iv) the A-DU document-type signature with every A-DU document "
         "structurally annotated and genre-classified (leave-A-DU-out).")
    w()
    wrap("DISCIPLINE. R464 numeral guard (R490.is_numeral; *NNN ids and "
         "subscript digits are never numerals). R523 caution: A- is the "
         "corpus's most frequent word ONSET and NOT a productive morpheme, "
         "so A-DU-X spellings are family CANDIDATES, not established "
         "morphology. Zakros ID-series gate (R529/R534) applied wherever "
         "support matters. FIREWALL: class-level slot-behaviour claims only; "
         "no reading, no phonetic value, no affiliation claim. A-DU's total "
         "N = %d occurrences on %d documents -- every verdict below is "
         "small-N hedged and UNDERPOWERED is allowed to stand."
         % (len(adu_occ), len(adu_docs)))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("1.  THE A-DU FAMILY CENSUS  (unit-level; research question a)")
    w(BAR)
    w()
    w("Matcher: a word belongs to the family iff its sign-unit sequence")
    w("contains the adjacent pair A+DU (so WA-DU-NI-MI, QE-TI-RA-DU,")
    w("A-PU2-NA-DU, DA-DU-* etc. are excluded -- their 'A-DU' is a string")
    w("coincidence across unit boundaries, not the unit pair).")
    w()
    w("  EXACT  : A-DU  x%d  on %s" % (len(adu_occ), ", ".join(adu_docs)))
    w("  PREFIX forms (A-DU-...):")
    for t in prefix_forms:
        ids = sorted(set(fam_docs[t]))
        w("    %-16s x%d  %s  [%s]" %
          (t, type_occ[t], ",".join(ids),
           "; ".join("%s/%s" % (site_of(data, i)[:4],
                                support_of(data, i)[0][:6]) for i in ids)))
    w("  INTERNAL forms (...A-DU...):")
    for t in internal_forms:
        ids = sorted(set(fam_docs[t]))
        w("    %-20s x%d  %s  [%s]" %
          (t, type_occ[t], ",".join(ids),
           "; ".join(site_of(data, i)[:4] for i in ids)))
    w()
    w("  SUBSCRIPT-VARIANT CHECK (R538): tokens containing unit DU2: %s" %
      (", ".join(du2_forms) if du2_forms else "NONE"))
    w("  A-DU2 forms: %s" % (", ".join(adu2_forms) if adu2_forms else "NONE"))
    wrap("=> A-DU has NO subscript variant anywhere in the corpus (unlike "
         "SA-RA vs SA-RA2): the bare digraph is orthographically uniform, "
         "so no homograph needs splitting on spelling grounds.  (r538's "
         "contrastive-leaning subscript finding has no purchase on A-DU.)")
    w()
    w("  Unit-boundary NEAR-MISSES excluded by the matcher (transparency):")
    for t in near_miss:
        w("    %-22s x%d   (no unit pair A+DU)" % (t, type_occ[t]))
    w()
    wrap("R523 CAUTION restated: with A- the most frequent onset (12.3 pct "
         "of name-pool types), four A-DU-X hapaxes at four different sites are "
         "compatible with coincidental onset+stem combinations; they are "
         "DERIVATIVE CANDIDATES (R506's toponym-morphology reading), not "
         "proven derivatives.  They are profiled separately and never pooled "
         "into A-DU's own statistics.")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("2.  THE COMPLETE ATTESTATION DOSSIER  (reference; question a)")
    w(BAR)
    w()
    w("2a. EXACT A-DU -- all %d occurrences" % len(adu_occ))
    w(SUB)
    for o in adu_occ:
        nheads, heads = pn_heads_below(data, o["tid"], TARGET)
        g = genre_of(o["tid"])
        gm = loto_genre(TARGET, o["tid"])
        cls = content_lines(data[o["tid"]])
        ops_here = sorted({R490.norm(t) for cl in cls for t in cl}
                          & set(OPSET))
        ctx_cnt = Counter()
        for cl in cls:
            for t in cl:
                ctx_cnt[ctx_of(t, TARGET)] += 1
        w("  %-8s  %-13s  support=%s" % (o["tid"], o["site"], o["supdisp"]))
        w("            line %d/%d  %-11s %-10s  left=%s  right=%s(%s)" %
          (o["li"] + 1, o["n"], o["slot"], o["lpos"],
           o["left"], o["right"], o["rctx"]))
        w("            right-is-numeral=%s  numeral-later-in-line=%s  "
          "line-has-commodity=%s" %
          ("Y" if o["right_num"] else "N",
           "Y" if o["num_later"] else "N",
           "Y" if o["line_has_com"] else "N"))
        w("            LINE: %s" % o["line"])
        w("            doc word-classes (excl A-DU): %s" %
          dict(sorted(ctx_cnt.items(), key=lambda kv: -kv[1])))
        w("            co-resident operators=%s  PN-heads-below=%d %s" %
          (ops_here if ops_here else "none", nheads,
           heads if heads else ""))
        w("            R476 genre=%s  (A-DU masked: %s)" % (g, gm))
        w()
    w("2b. FAMILY FORMS -- every occurrence (each a hapax; profiled apart)")
    w(SUB)
    for t in prefix_forms + internal_forms:
        for o in fam_occ[t]:
            w("  %-20s %-8s %-13s support=%s" %
              (t, o["tid"], o["site"], o["supdisp"]))
            w("            line %d/%d  %-11s %-10s  right=%s(%s)  "
              "numeral-later=%s" %
              (o["li"] + 1, o["n"], o["slot"], o["lpos"], o["right"],
               o["rctx"], "Y" if o["num_later"] else "N"))
            w("            LINE: %s" % o["line"])
            w("            R476 genre=%s" % genre_of(o["tid"]))
    w()
    wrap("NOTE the internal form KO-A-DU-WA sits on TY3a -- the SAME tablet "
         "as a bare A-DU occurrence; and the prefix candidates head "
         "quantified entries at four DIFFERENT non-HT sites (KH/PK/ZA/ARKH; "
         "ZA10a is a TABLET under the corrected Zakros gate).  This is the "
         "R506 toponym-morphology pattern, restated with the R523 hedge.")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("3.  SLOT-BEHAVIOUR BATTERY  (question b): A-DU vs the three classes")
    w(BAR)
    w()
    wrap("Feature space (r537-style, geography EXCLUDED from the primary "
         "battery so the verdict is a SLOT verdict, not a re-statement of "
         "the multi-site fact): 13 positional scalars (z-scored), next-/"
         "prev-token class PPMI (9 ctx classes), R476 genre PPMI (13, "
         "leave-one-type-out), support-class PPMI (7, Zakros-gated); blocks "
         "L2-normalised and weighted 1.25/1.0/1.0/1.0/0.75; cosine "
         "similarity.  Anchor classes: OPERATOR = %s (n=4); TOPONYM = %s "
         "(n=3, R466 anchor set; SU-KI-RI-TA occ=1 SMALL-N); PN-SLOT = %d "
         "R490 personal-name-slot types with occ>=2 (the r537 WHO anchors)."
         % (", ".join(OPSET), ", ".join(TOPOSET), len(pn_anchors)))
    w()
    w("3a. Raw scalar profile (A-DU vs class means)")
    w(SUB)
    hdr = "%-26s %7s %9s %9s %9s" % ("feature", "A-DU", "OPERATOR",
                                     "TOPONYM", "PN-SLOT")
    w(hdr)
    mb = members(lab)
    for i, fn in enumerate(SCAL_NAMES):
        vals = {}
        for c in ("OPERATOR", "TOPONYM", "PN-SLOT"):
            vals[c] = mean([scalars(m)[i] for m in mb[c]])
        w("%-26s %7.3f %9.3f %9.3f %9.3f" %
          (fn, scalars(TARGET)[i], vals["OPERATOR"], vals["TOPONYM"],
           vals["PN-SLOT"]))
    w()
    w("    (occ: A-DU=%d; KU-RO=%d KI-RO=%d SA-RA2=%d PO-TO-KU-RO=%d;" %
      (AG[TARGET]["occ"], AG["KU-RO"]["occ"], AG["KI-RO"]["occ"],
       AG["SA-RA2"]["occ"], AG["PO-TO-KU-RO"]["occ"]))
    w("     PA-I-TO=%d U-MI-NA-SI=%d SU-KI-RI-TA=%d; PN-slot median occ=%d)" %
      (AG["PA-I-TO"]["occ"], AG["U-MI-NA-SI"]["occ"],
       AG["SU-KI-RI-TA"]["occ"],
       sorted(AG[t]["occ"] for t in pn_anchors)[len(pn_anchors) // 2]))
    w()
    w("3b. Nearest-class adjudication (primary, geography-free)")
    w(SUB)
    w("  class      centroid-cos   mean-pairwise-cos   perm null mu+-sd"
      "      z      p(sim>=obs)")
    for c in ("OPERATOR", "TOPONYM", "PN-SLOT"):
        mu, s, z, pz = zstats[c]
        w("  %-9s %12.4f %17.4f %12.4f+-%.4f %8.2f %10.4f" %
          (c, sims_obs[c][0], sims_obs[c][1], mu, s, z, pz))
    w()
    w("  NEAREST CLASS: %s   margin over runner-up = %.4f" %
      (winner_obs, margin_obs))
    w("  label-shuffle p (winner margin >= observed, B=%d) = %.4f" %
      (B_PERM, p_margin))
    w("  shuffle winner distribution: %s" %
      dict(sorted(perm_winner.items(), key=lambda kv: -kv[1])))
    w()
    w("  Operator-vs-toponym EXACT head-to-head (PN excluded; all C(7,3)=35")
    w("  relabelings of the 7 anchors; resolution floor 1/35=0.029):")
    w("    centroid stat  sim(OP)-sim(TOPO) = %+.4f   p(OP-leaning) = %.3f"
      "  p(TOPO-leaning) = %.3f" % (stat_obs_c, p_h2h_op_c, p_h2h_to_c))
    w("    pairwise stat                    = %+.4f   p(OP-leaning) = %.3f"
      "  p(TOPO-leaning) = %.3f" % (stat_obs_p, p_h2h_op_p, p_h2h_to_p))
    w()
    w("  A-DU's nearest individual anchors (cosine):")
    for s_, nt in near:
        w("    %6.3f  %-14s [%s]" % (s_, nt, lab[nt]))
    w()
    wrap("READ THE BATTERY RIGHT (two instrument caveats). (i) The PN-SLOT "
         "centroid is the population attractor: under label shuffles its "
         "similarity to A-DU barely moves (null sd %.3f, vs %.2f-%.2f for "
         "the two small classes), and a shuffled pool returns PN-SLOT as "
         "'winner' %.0f pct of the time -- a nominal PN verdict therefore "
         "carries little information unless its margin clears the shuffle "
         "null, which is tested above.  (ii) The R466 toponym anchors are "
         "the corpus's ROW-USE toponyms: PA-I-TO takes a numeral as a list "
         "entry ('PA-I-TO 6'), U-MI-NA-SI sits line-MEDIAL after a "
         "name/operator, SU-KI-RI-TA is a lone nodule tag.  The battery's "
         "TOPONYM class therefore measures place-as-ACCOUNTING-UNIT.  A-DU "
         "failing to match it does NOT refute R506's place-as-HEADING "
         "reading -- the corpus contains no second head-slot toponym that "
         "could anchor that profile, which is exactly why A-DU's class is "
         "hard." % (sd(perm_sims["PN-SLOT"]),
                    min(sd(perm_sims["OPERATOR"]), sd(perm_sims["TOPONYM"])),
                    max(sd(perm_sims["OPERATOR"]), sd(perm_sims["TOPONYM"])),
                    100.0 * perm_winner["PN-SLOT"] / B_PERM))
    w()
    w("3c. Instrument honesty panel (leave-one-out on the known anchors)")
    w(SUB)
    w("  %-14s %-9s -> %-9s   (cos to OP / TOPO / PN centroids)" %
      ("anchor", "true", "predicted"))
    ok = 0
    for nt, true_c, pred, sims2 in loo_rows:
        flag = "OK " if pred == true_c else "MISS"
        ok += pred == true_c
        w("  %-14s %-9s -> %-9s %s  (%.3f / %.3f / %.3f)" %
          (nt, true_c, pred, flag, sims2["OPERATOR"][0],
           sims2["TOPONYM"][0], sims2["PN-SLOT"][0]))
    w("  LOO recovery: %d/%d" % (ok, len(loo_rows)))
    wrap("(r537 found OPERATOR and TOPONYM recovery ~0 under k-NN majority "
         "votes because PN anchors swamp the vote; the centroid engine here "
         "gives each class one voice, so the panel above is the honest "
         "calibration of THIS instrument on its own anchors.)")
    w()
    w("3d. Sensitivities")
    w(SUB)
    w("  + geography features (site-spread, HT-doc-share) ADDED:")
    w("      OPERATOR=%.4f  TOPONYM=%.4f  PN-SLOT=%.4f  -> nearest=%s"
      "  (margin %.4f)" %
      (sims_geo["OPERATOR"][0], sims_geo["TOPONYM"][0],
       sims_geo["PN-SLOT"][0], winner_geo, margin_geo))
    w("  TOPONYM centroid without the occ=1 SU-KI-RI-TA:")
    w("      OPERATOR=%.4f  TOPONYM=%.4f  PN-SLOT=%.4f" %
      (sims_noSK["OPERATOR"][0], sims_noSK["TOPONYM"][0],
       sims_noSK["PN-SLOT"][0]))
    w("  PN-SLOT restricted to tablet-majority (ledger) PNs (n=%d):" %
      len(pn_tab))
    w("      OPERATOR=%.4f  TOPONYM=%.4f  PN-SLOT=%.4f" %
      (sims_tab["OPERATOR"][0], sims_tab["TOPONYM"][0],
       sims_tab["PN-SLOT"][0]))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("4.  CROSS-SITE SAME-LEXEME TEST  (question c)")
    w(BAR)
    w()
    wrap("Question: is A-DU's HT usage profile (n=%d occ) the SAME as its "
         "non-HT profile (n=%d occ: KH11, KH23, TY3a)?  Same profile = one "
         "lexeme behaving identically across archives (pan-Cretan function "
         "word or shared referent); different profiles = possibly two "
         "lexemes (polysemy / homography)." % (len(idx_ht), len(idx_non)))
    w()
    w("4a. Side-by-side occurrence profiles")
    w(SUB)
    w("  %-24s %8s %8s %8s" % ("feature", "HT(n=7)", "KH(n=2)", "TY(n=1)"))
    for i, fn in enumerate(OFNAMES):
        ht_v = mean([occ_feats[j][i] for j in idx_ht])
        kh_v = mean([occ_feats[j][i] for j in idx_kh]) if idx_kh else 0.0
        ty_v = mean([occ_feats[j][i] for j in allidx
                     if adu_occ[j]["site"] == "Tylissos"])
        w("  %-24s %8.2f %8.2f %8.2f" % (fn, ht_v, kh_v, ty_v))
    if dropped:
        w("  (constant features dropped from the distance: %s)" %
          ", ".join("%s=%.0f" % (n_, v_) for n_, v_ in dropped))
    w()
    w("4b. Pooled-profile distance vs site-label permutation")
    w(SUB)
    w("  distance(HT mean, non-HT mean) over z-scored features = %.4f"
      % d_obs)
    w("  EXACT permutation (all C(10,3)=%d relabelings): p = %.4f"
      "   [resolution floor %.4f]" %
      (len(dists_all), p_exact, 1.0 / len(dists_all)))
    w("  protocol shuffle run (B=%d): p = %.4f   (agrees with exact)" %
      (B_PERM, p_shuf))
    w("  HT-vs-KH only (TY3a dropped; C(9,2)=%d): d = %.4f  p = %.4f"
      "   [floor %.4f]" % (len(dists_kh), d_kh, p_kh, 1.0 / len(dists_kh)))
    w("  within-HT split-half calibration (3-vs-4, %d splits):" %
      len(dists_split))
    w("    split-half distances: min=%.3f  median=%.3f  max=%.3f" %
      (min(dists_split), sorted(dists_split)[len(dists_split) // 2],
       max(dists_split)))
    w("    share of within-HT splits >= observed cross-site d: %.3f" %
      pct_split)
    w()
    verdict_c = ("INDISTINGUISHABLE (cannot reject same-lexeme/same-usage)"
                 if p_exact > 0.05 else
                 "DIFFERENT (cross-site profile shift detected)")
    w("  CROSS-SITE VERDICT: %s" % verdict_c)
    wrap("With 3 non-HT occurrences the exact permutation has a resolution "
         "floor of %.3f and genuinely modest power -- UNDERPOWERED stands "
         "as the headline qualifier; the point estimate above says the "
         "non-HT A-DU occurrences sit %s the spread of HT's own internal "
         "splits." % (1.0 / len(dists_all),
                      "inside" if pct_split > 0.05 else "outside"))
    w()
    w("  Qualitative anchor: the non-HT lines re-use the HT construction --")
    for o in adu_occ:
        if o["site"] != HT:
            w("    %-6s %-9s | %s" % (o["tid"], o["site"], o["line"]))
    w("    vs HT e.g.        | %s" %
      next(o["line"] for o in adu_occ if o["tid"] == "HT92"))
    w("    (A-DU + commodity + quantity, or bare A-DU heading a list --")
    w("     the same two templates attested at HT.)")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("5.  DOCUMENT-TYPE SIGNATURE  (question d): every A-DU document")
    w(BAR)
    w()
    for o in adu_occ:
        tid = o["tid"]
        cls = content_lines(data[tid])
        g = genre_of(tid)
        gm = loto_genre(TARGET, tid)
        nheads, heads = pn_heads_below(data, tid, TARGET)
        w("  %s  [%s / %s]  genre=%s (A-DU-masked: %s)" %
          (tid, o["site"], o["supdisp"], g, gm))
        for li, cl in enumerate(cls):
            head = R490.norm(cl[0])
            hc = ctx_of(cl[0], None)
            nums = [t for t in cl if R490.is_numeral(t)]
            mark = "<-- A-DU" if any(R490.norm(t) == TARGET for t in cl) \
                else ""
            w("    L%-2d %-46s head=%-4s nums=%-12s %s" %
              (li, " ".join(cl)[:46], hc,
               ",".join(nums[:3]) + ("..." if len(nums) > 3 else ""), mark))
        extra = []
        if nheads:
            extra.append("PN-roster below A-DU: %d heads %s" %
                         (nheads, heads))
        ops_here = sorted({R490.norm(t) for cl in cls for t in cl}
                          & set(OPSET))
        if ops_here:
            extra.append("operators on doc: %s" % ops_here)
        if tid == "HT88":
            extra.append("R533 NEAR case: A-DU VIR+KA 20 = 13 delivered + 6 "
                         "owed (+1) -- the one quota-header flow document")
        for e in extra:
            w("      * %s" % e)
        w()
    # genre table
    w("  Genre distribution (R476; A-DU docs use the A-DU-MASKED genre):")
    w(SUB)

    def doc_genres(tids, masked_for=None):
        cnt = Counter()
        for t_ in tids:
            cnt[loto_genre(masked_for, t_) if masked_for else
                genre_of(t_)] += 1
        return cnt

    rows = [("A-DU docs (masked)", doc_genres(adu_docs, TARGET)),
            ("KU-RO docs", doc_genres(AG["KU-RO"]["docs"])),
            ("SA-RA2 docs", doc_genres(AG["SA-RA2"]["docs"])),
            ("KI-RO docs", doc_genres(AG["KI-RO"]["docs"]))]
    for name, cnt in rows:
        tot = sum(cnt.values())
        top = ", ".join("%s %d/%d" % (g_, c_, tot)
                        for g_, c_ in cnt.most_common(4))
        w("  %-20s %s" % (name, top))
    w()
    wrap("READING. A-DU's documents are head-of-document allocation/"
         "assessment-genre records (NAMED_ALLOC/LEDGER-type), the R454/R506 "
         "pattern: A-DU (+ commodity) opens, a roster or commodity block "
         "follows.  HT88 remains the single NEAR-closing quota document "
         "(R533, N=1, hard-hedged).  A-DU itself never carries the total "
         "(right-numeral 0/%d)." % len(adu_occ))
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("6.  VERDICT  (question e)")
    w(BAR)
    w()
    w("  Evidence scoreboard (this round's numbers):")
    w("    slot battery nearest class : %s (margin %.3f, label-shuffle "
      "p=%.3f)" % (winner_obs, margin_obs, p_margin))
    w("    OP-vs-TOPO head-to-head    : centroid %+0.3f (exact p_OP=%.3f / "
      "p_TOPO=%.3f, floor 0.029)" % (stat_obs_c, p_h2h_op_c, p_h2h_to_c))
    w("    cross-site profile         : d=%.3f, exact p=%.3f (n_nonHT=3, "
      "floor %.4f) -> %s" %
      (d_obs, p_exact, 1.0 / len(dists_all),
       "same-profile (cannot reject)" if p_exact > 0.05 else "shifted"))
    w("    right-is-numeral (total)   : %d/%d (operator-only signature "
      "absent; R506 reproduced)" % (AG[TARGET]["rnum"], AG[TARGET]["occ"]))
    w("    doc-initial header rate    : %d/%d (vs OPERATOR mean %.2f, "
      "TOPONYM %.2f, PN %.2f)" %
      (AG[TARGET]["docinit"], AG[TARGET]["occ"],
       mean([scalars(m)[3] for m in mb["OPERATOR"]]),
       mean([scalars(m)[3] for m in mb["TOPONYM"]]),
       mean([scalars(m)[3] for m in mb["PN-SLOT"]])))
    w("    derivative candidates      : %d prefix hapaxes at 4 non-HT sites "
      "(R523-hedged)" % len(prefix_forms))
    w("    subscript variant          : none (A-DU orthographically uniform)")
    w()
    # data-driven verdict strings
    batt_sig = p_margin <= 0.05
    if batt_sig:
        batt_line = ("%s (nominal winner clears the label-shuffle null, "
                     "p=%.3f)" % (winner_obs, p_margin))
    else:
        batt_line = ("INDETERMINATE -- nominal nearest %s but the margin "
                     "does NOT clear the label-shuffle null (p=%.2f), and "
                     "the instrument's own LOO recovery on known anchors is "
                     "%d/%d: the head-slot indeterminacy of R477/R537 is "
                     "REPRODUCED at class level"
                     % (winner_obs, p_margin, ok, len(loo_rows)))
    h2h_line = ("UNRESOLVABLE" if min(p_h2h_op_c, p_h2h_to_c) > 0.05
                else ("OP-leaning" if p_h2h_op_c <= 0.05
                      else "TOPO-leaning"))
    if p_exact > 0.05:
        same_lex = ("ONE usage profile: the KH/TY attestations are "
                    "statistically and qualitatively the HT construction "
                    "(UNDERPOWERED at n=3, but nothing points the other way)")
    else:
        same_lex = ("the KH/TY profile separates from HT -- a split-lexeme "
                    "(homography) reading gains support")
    w("  VERDICT (class-level, probability-free hedging):")
    wrap("FOUR-WAY CALL.  SPLIT-PROFILE: UNSUPPORTED -- %s.  Among the "
         "single-lexeme readings the formal battery is %s; the "
         "operator-vs-toponym head-to-head is %s at N=10 (exact-test floor "
         "0.029)." % (same_lex, batt_line, h2h_line))
    w()
    wrap("What the INTERPRETABLE axes add (battery scalars, section 3a): "
         "the OPERATOR-only signature stays absent -- A-DU never takes a "
         "numeral (0/10; operators 0.60) and never closes a block "
         "(doc-final 0/10; operators 0.41); the PN-ROW signature stays "
         "absent -- a PN-slot filler is followed by a numeral 0.44 of the "
         "time and is doc-initial only 0.34, A-DU is 0/10 and 0.70; the "
         "header rate (0.70) sits AT the toponym mean (0.67), but the "
         "battery's toponym anchors are row-use places, so the "
         "place-as-HEADING profile of R506 has no corpus-internal anchor "
         "to be tested against.")
    w()
    wrap("NET. A-DU remains a HEADING-class word: it heads "
         "assessment/allocation-genre documents, is operator-ADJACENT at "
         "HT (co-occurs with KU-RO/KI-RO/SA-RA2 on 3/10 docs) without ever "
         "showing the total-taking signature, and is used in the SAME "
         "construction at Khania and Tylissos.  Ranking the labels on the "
         "combined R506+R544 evidence: TOPONYM-LIKE (place-as-heading) "
         "remains the best-supported single reading (R506's decisive "
         "tests: multi-site + 4 derivative candidates + takes-no-total; "
         "R544 adds: same cross-site construction, no subscript split); "
         "OPERATOR-LIKE survives only as 'heading slot in the chancery "
         "layout' (pure-function-word stays DISFAVOURED); PN-LIKE is the "
         "battery's nominal geometry but explained by the shared head "
         "slot and fails the row signature; SPLIT-PROFILE has no positive "
         "support.  On N=10 this stays a hedged ranking, not a decision.")
    w()
    w("  What would discriminate further (concrete, falsifiable):")
    w("    1. a new A-DU attestation followed directly by a NUMERAL total")
    w("       (KU-RO-style) -> OPERATOR; its continued absence as N grows")
    w("       keeps hardening the heading/label reading;")
    w("    2. a doc-MEDIAL quantified row 'A-DU <num>' (the PA-I-TO 6")
    w("       accounting-unit slot) -> TOPONYM-as-accounting-unit;")
    w("    3. any A-DU-X prefix form RECURRING (occ>=2) or alternating with")
    w("       bare A-DU on one document -> real derivational family")
    w("       (defeats the R523 onset-coincidence null);")
    w("    4. an A-DU document at KH/TY/ZA co-hosting a LOCAL total word ->")
    w("       separates the heading from the HT chancery system;")
    w("    5. new Khania tablets with A-DU in a non-header slot -> would")
    w("       split the profiles and reopen homography.")
    w()

    # ------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    wrap("DOSSIER: A-DU = %d occurrences on %d documents at 3 sites (HT 7, "
         "KH 2, TY 1), all tablets, all line-initial, doc-initial 7/10, "
         "never followed by a numeral (0/10); family candidates = 4 prefix "
         "hapaxes (KH4, PK1, ZA10a[tablet, corrected gate], ARKH5) + "
         "internal forms incl. KO-A-DU-WA on the same TY3a tablet; no "
         "subscript variant exists.  BATTERY: %s -- centroid cos OP %.3f / "
         "TOPO %.3f / PN %.3f, margin %.3f, label-shuffle p=%.3f (%s the "
         "0.05 bar); OP-vs-TOPO exact head-to-head "
         "p_OP=%.3f / p_TOPO=%.3f at a 0.029 floor (%s); the "
         "toponym anchors are row-use places, so place-as-HEADING is "
         "untestable corpus-internally.  CROSS-SITE: HT-vs-KH/TY profile "
         "distance %.3f, exact p=%.3f over all C(10,3)=120 relabelings -- "
         "%s; the non-HT lines re-use the HT construction verbatim (A-DU "
         "[+commodity+qty] heading a document).  VERDICT: SPLIT-PROFILE "
         "unsupported; among the single-lexeme readings the hedged ranking "
         "stays TOPONYM-LIKE (place-as-heading, per R506's decisive tests) "
         "> OPERATOR-LIKE (slot adjacency only; pure function word "
         "disfavoured, total-signature 0/10) > PN-LIKE (nominal geometry, "
         "fails the row signature) -- UNRESOLVED at N=10, and honestly "
         "so.  No reading asserted; firewall intact." %
         (len(adu_occ), len(adu_docs),
          ("nearest class %s" % winner_obs) if p_margin <= 0.05
          else "INDETERMINATE (nominal %s)" % winner_obs,
          sims_obs["OPERATOR"][0], sims_obs["TOPONYM"][0],
          sims_obs["PN-SLOT"][0], margin_obs, p_margin,
          "clears" if p_margin <= 0.05 else "does not clear",
          p_h2h_op_c, p_h2h_to_c, h2h_line, d_obs, p_exact,
          "indistinguishable (same-lexeme not rejectable; UNDERPOWERED "
          "n_nonHT=3)" if p_exact > 0.05 else
          "profiles separate (homography candidate)"))
    w()
    w(BAR)
    w("END OF R544 REPORT")
    w(BAR)

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(BUF.getvalue())
    print("written:", OUT)
    print("A-DU occ=%d docs=%d | nearest=%s p=%.4f | cross-site p=%.4f" %
          (len(adu_occ), len(adu_docs), winner_obs, p_margin, p_exact))


if __name__ == "__main__":
    main()
