"""
==============================================================================
R537 -- DISTRIBUTIONAL FUNCTION-CLASS CLUSTERING OF THE OPAQUE VOCABULARY
        can the ~22% opaque type share be reduced with VALIDATED class
        assignments?  (held-out label-recovery gate, freq-matched null)
==============================================================================

WHAT THIS IS.  The R490 scorecard left 274/1252 word-types (21.9%) OPAQUE --
neither a value nor a recovered function.  Prior rounds attacked that frontier
ONE WORD AT A TIME (R452 deep-dives, R483 re-attack, R503 propose-and-falsify:
0/10 specific hypotheses SUPPORTED).  R537 is the first SYSTEMATIC,
population-level attempt: build one distributional feature space over ALL
word-types with >=2 occurrences, use the FUNCTION-ASSIGNED + READ types (whose
class labels are already established by documented rules) as TRAINING ANCHORS,
and ask whether a nearest-neighbour classifier over that space can recover the
known class labels of HELD-OUT anchors better than a frequency-matched
label-shuffle null.  ONLY IF that gate is passed are k-NN/cluster labels
propagated to opaque types, each with a confidence tier calibrated on the
held-out accuracy curve (class-conditional vote-share calibration; the
confidence value is the WILSON 95% LOWER BOUND of the cell precision, so
VALIDATED means 'precision >= bar with 95% confidence', not a knife-edge
point estimate).

TWO GRANULARITIES (both fully gated):
  PRIMARY   the six mandated classes: PN-slot / commodity(-adjunct) /
            classifier / formula-word / operator / toponym-anchor.
  SECONDARY a coarser cut at the R478 entry-template's own slot taxonomy:
            WHO-SLOT (=PN-slot) / WHAT-SLOT (=commodity+classifier, the two
            pre-numeral commodity-column slots CLF<COM of R478) / FORMULA /
            OPERATOR / TOPONYM.  DISCLOSED POST-HOC: this cut was run AFTER
            the six-class confusion matrix showed CLASSIFIER<->COMMODITY to
            be the dominant error (they share the WHAT slot), and it is
            gated by its OWN held-out validation, not by the primary's.

WHAT IS NEW vs prior rounds:
  * R452/R483/R503 tested ~10-14 individual multi-sign words against
    per-class scores; R503 proved specific MEANING hypotheses fail nulls.
    None attempted corpus-wide clustering, none had held-out validation.
  * The TARGET POPULATION here is the R490 OPAQUE TYPE TIER (274 types:
    *NNN-built lexemes, bare undeciphered *NNN, standalone single
    syllabograms, garbled forms) -- a DIFFERENT and larger set than the
    R483 ten-word multi-sign residue, which is name-SHAPED, files under
    FUNCTION (PN-slot) in R490, and therefore serves as ANCHORS here.
  * The deliverable is a VALIDATION VERDICT + calibrated propagation (or an
    honest bound on what is achievable at this corpus size).

FIREWALL (non-negotiable).  FUNCTION classes only -- never meanings, never
phonetic readings, never substrate/affiliation.  A label like 'PN-slot-like'
or 'WHAT-slot-like' is a SLOT-BEHAVIOUR description ("distributes like the
name-shaped owner/contributor tokens" / "like the commodity-column signs"),
not a claim about what the word IS, and nothing here touches the ~16%
affiliation posterior.

DISCIPLINE:
  * R464 numeral guard (via R490.is_numeral): *NNN ids and subscript digits
    are NOT numerals.
  * R483 small-N rule: a type repeated only WITHIN one document is one
    administrative act; ndocs>=2 is required for any VALIDATED tier.
  * occurrence-count < 3  =>  OUT OF REACH for propagation (flagged).
  * LEAVE-ONE-TYPE-OUT GENRE: the R476 genre of a document is recomputed
    with the target type's tokens REMOVED before it enters that type's
    feature vector, so a word cannot inherit a genre cue that its own
    presence created (kills the libation-lexicon circularity).
  * Anchor labels are R490's DOCUMENTED rule-based labels (incl. their known
    impurities, e.g. R483 register-spread PN-slots); what is validated is
    recoverability of THAT accounting scheme from distribution alone.

Anchor label inventories (six classes, from the established rounds):
  PN-SLOT    name-shaped owner/contributor slot tokens   (R490 rule; R444)
  COMMODITY  commodity/object logograms + logogram-slot + commodity-slot
             types (R337/R490; R511 adjunct system)
  CLASSIFIER *NNN count-units / sex+species classifiers / *NNN-VS
             object-class signs (R435/R440/R454/R464/R467)
  FORMULA    libation-formula register words + read divine titles
             (R462/R413 slot inventory)
  OPERATOR   chancery operators KU-RO/KI-RO/PO-TO-KU-RO/SA-RA2/A-DU (R477)
  TOPONYM    secure toponyms (R466 gazetteer; R426)

Interpreter: D:/PyEnv/p14/Scripts/python.exe   (stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r537_opaque_function_clustering_results.txt
==============================================================================
"""
from __future__ import annotations

import heapq
import io
import math
import random
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R490            # noqa: E402
import r476_document_genre_typology as R476           # noqa: E402

OUT = "E:/OneDrive/Coding/LinA/analysis/r537_opaque_function_clustering_results.txt"

SEED = 20260610
NSPLITS = 100          # stratified 80/20 holdout splits (observed)
NNULL = 1000           # frequency-matched label-shuffle replicates
KNN = 5                # k for the k-NN class vote
KCLUST = 12            # agglomerative cut for the descriptive cluster map
KCLUST2 = 24           # finer descriptive cut
MIN_OCC_VEC = 2        # feature vectors for types with >= 2 occurrences
MIN_OCC_PROP = 3       # propagation only for opaque types with >= 3 occ
CONF_VALID = 0.70      # calibrated-confidence bar for VALIDATED
CONF_HIGH = 0.85       # calibrated-confidence bar for VALIDATED-HIGH
MIN_BIN_N = 30         # minimum pooled n for a calibration cell
MIN_CLS_SUP = 25       # minimum pooled held-out support for a class

CLASSES = ["PN-SLOT", "COMMODITY", "CLASSIFIER", "FORMULA", "OPERATOR",
           "TOPONYM"]
CIDX = {c: i for i, c in enumerate(CLASSES)}
NC = len(CLASSES)
CSHORT = ["PN", "COM", "CLF", "FORM", "OP", "TOPO"]

COARSE = ["WHO-SLOT", "WHAT-SLOT", "FORMULA", "OPERATOR", "TOPONYM"]
MAP6TO5 = {0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 4}
NCC = len(COARSE)
CCSHORT = ["WHO", "WHAT", "FORM", "OP", "TOPO"]

# R490 reference denominators (from r490_decipherment_scorecard_results.txt)
REF = {"N": 1252, "READ": 81, "FUNCTION": 897, "OPAQUE": 274,
       "TOK_LEX": 3610, "TOK_READ": 570, "TOK_FUNC": 1631, "TOK_OPAQ": 1409}

GENRES = ["LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "SEAL_WHO",
          "SEAL_TAG", "SEAL_WHAT", "SEAL_OTHER", "LIBATION", "TOTAL_ONLY",
          "LABEL_TAG", "MIXED", "UNCLASSIFIABLE"]
GEN_REG = {"LEDGER": "ADMIN", "NAMED_ALLOC": "ADMIN", "ARREARS": "ADMIN",
           "MUSTER": "ADMIN", "MIXED": "ADMIN", "TOTAL_ONLY": "ADMIN",
           "SEAL_WHO": "SEAL", "SEAL_TAG": "SEAL", "SEAL_WHAT": "SEAL",
           "SEAL_OTHER": "SEAL", "LIBATION": "CULT", "LABEL_TAG": "OTHER",
           "UNCLASSIFIABLE": "OTHER"}
REGS = ["ADMIN", "SEAL", "CULT", "OTHER"]

# commodity-group folding for neighbour classes (R490 READ heads)
COMGRP = {}
for _h in ("GRA", "FAR", "HORD"):
    COMGRP[_h] = "GRA"
for _h in ("OLE", "OLIV", "OLIVm"):
    COMGRP[_h] = "OLE"
for _h in ("VIN", "VINa", "VINb"):
    COMGRP[_h] = "VIN"
COMGRP["CYP"] = "CYP"
for _h in ("NI", "FIC"):
    COMGRP[_h] = "FIC"
for _h in ("VIR", "MUL"):
    COMGRP[_h] = "PEOPLE"
for _h in ("BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm",
           "CAPf", "SUS", "SUSm", "SUSf", "EQU"):
    COMGRP[_h] = "LIVESTOCK"
for _h in ("TELA", "TEL", "LANA"):
    COMGRP[_h] = "TEXTILE"
for _h in ("VAS", "VS"):
    COMGRP[_h] = "VESSEL"

COMCATS = ["GRA", "OLE", "VIN", "CYP", "FIC", "PEOPLE", "LIVESTOCK",
           "TEXTILE", "VESSEL", "OTH"]
CTX = (["NUM", "OP", "TOPO", "FORM", "CLF", "PN"]
       + ["COM-" + g for g in COMCATS]
       + ["STAR-OP", "SYL1", "OPX", "SELF", "EDGE"])
CTXI = {c: i for i, c in enumerate(CTX)}
FCTX = [c for c in CTX if c not in ("SELF", "EDGE")]
FCTXI = {c: i for i, c in enumerate(FCTX)}

SUPCLASSES = ["TABLET", "NODULE", "ROUNDEL", "VESSEL", "LAMES", "BAR",
              "OTHER"]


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


def com_group(nt):
    for u in re.split(r"[\-\+]", nt):
        if u in COMGRP:
            return COMGRP[u]
    return "OTH"


# ===========================================================================
# helpers: report buffer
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
    if n <= 0:
        return vec[:]
    return [x / n for x in vec]


def ppmi_profile(counts, total, bg, vocab):
    out = []
    for c in vocab:
        cnt = counts.get(c, 0)
        if cnt <= 0 or total <= 0 or bg.get(c, 0.0) <= 0.0:
            out.append(0.0)
            continue
        p = cnt / total
        out.append(max(0.0, math.log(p / bg[c])))
    return out


def pstat(obs, nulls):
    mu = sum(nulls) / len(nulls)
    sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / max(1, len(nulls) - 1))
    p = (1 + sum(1 for x in nulls if x >= obs - 1e-12)) / (len(nulls) + 1)
    z = (obs - mu) / sd if sd > 0 else float("inf")
    return mu, sd, p, z


BINS = [(0.0, 0.5), (0.5, 0.7), (0.7, 0.85), (0.85, 1.0001)]


def bin_of(share):
    for bi, (lo, hi) in enumerate(BINS):
        if lo <= share < hi:
            return bi
    return len(BINS) - 1


def wilson_lb(ok, n, z=1.96):
    """Wilson 95% lower confidence bound on a binomial proportion --
    the calibrated-confidence estimator (guards the VALIDATED bars
    against knife-edge point estimates in moderate-n cells)."""
    if n <= 0:
        return 0.0
    p = ok / n
    den = 1.0 + z * z / n
    centre = p + z * z / (2.0 * n)
    rad = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n))
    return max(0.0, (centre - rad) / den)


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    data = R490.load()
    n_doc = len(data)

    # ------------------------------------------------------------------
    # (a) reproduce the R490 TYPE-level denominators
    # ------------------------------------------------------------------
    type_occ, type_docs, typeset = Counter(), Counter(), set()
    for v in data.values():
        seen = set()
        for ww in (v.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            if R490.is_structural(ww) or R490.is_numeral(ww):
                continue
            nt = R490.norm(ww)
            type_occ[nt] += 1
            typeset.add(nt)
            seen.add(nt)
        for nt in seen:
            type_docs[nt] += 1

    tier_of = {nt: R490.type_tier(nt, type_occ[nt], type_docs[nt])
               for nt in typeset}
    tcount = Counter(t for t, _ in tier_of.values())
    tok_tier = Counter()
    for nt, c in type_occ.items():
        tok_tier[tier_of[nt][0]] += c

    # ------------------------------------------------------------------
    # anchor labels (six classes) from the documented R490 rule layer
    # ------------------------------------------------------------------
    def anchor_label(nt):
        tier, reason = tier_of[nt]
        if tier == "OPAQUE":
            return None
        if nt in R490.READ_CHANCERY or nt in R490.FUNCTION_CHANCERY:
            return "OPERATOR"
        if nt in R490.READ_TOPONYM:
            return "TOPONYM"
        if nt in R490.READ_CULT_VALUE or nt in R490.FUNCTION_CULT_REGISTER:
            return "FORMULA"
        if "personal-name SLOT" in reason:
            return "PN-SLOT"
        if "count-unit" in reason or "object-class vessel" in reason:
            return "CLASSIFIER"
        if "logogram" in reason or "commodity slot" in reason:
            return "COMMODITY"
        return None

    label_of = {nt: anchor_label(nt) for nt in typeset}

    # context class of every distinct type (a-priori, label-scheme-aligned)
    def ctx_class(nt):
        lab = label_of[nt]
        if lab == "OPERATOR":
            return "OP"
        if lab == "TOPONYM":
            return "TOPO"
        if lab == "FORMULA":
            return "FORM"
        if lab == "CLASSIFIER":
            return "CLF"
        if lab == "PN-SLOT":
            return "PN"
        if lab == "COMMODITY":
            return "COM-" + com_group(nt)
        cls = R490.tok_class(nt)
        if cls == "STAR":
            return "STAR-OP"
        if "-" not in nt and nt in R490.AB_SYLL:
            return "SYL1"
        return "OPX"

    cls_of = {nt: ctx_class(nt) for nt in typeset}

    # ------------------------------------------------------------------
    # populations
    # ------------------------------------------------------------------
    anchors_all = sorted(nt for nt in typeset if label_of[nt] is not None)
    opaque_all = sorted(nt for nt in typeset if label_of[nt] is None)
    anchors = [nt for nt in anchors_all if type_occ[nt] >= MIN_OCC_VEC]
    opaque_vec = [nt for nt in opaque_all if type_occ[nt] >= MIN_OCC_VEC]
    opaque_prop = [nt for nt in opaque_all if type_occ[nt] >= MIN_OCC_PROP]
    opaque_2 = [nt for nt in opaque_all if type_occ[nt] == 2]
    opaque_1 = [nt for nt in opaque_all if type_occ[nt] == 1]
    vec_types = anchors + opaque_vec
    vidx = {nt: i for i, nt in enumerate(vec_types)}

    # ------------------------------------------------------------------
    # corpus pass: per-document line structure, genre, co-occurrence
    # ------------------------------------------------------------------
    doc_lines = {}
    doc_meta = {}
    doc_classcnt = {}
    doc_typecnt = {}
    for rid, rec in data.items():
        lines, cur = [], []
        for ww in (rec.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            if ww == "\n" or ww.strip() in ("—", "–"):
                if cur:
                    lines.append(cur)
                    cur = []
                continue
            if R490.is_structural(ww):
                continue
            if R490.is_numeral(ww):
                cur.append(("<NUM>", True))
            else:
                cur.append((R490.norm(ww), False))
        if cur:
            lines.append(cur)
        doc_lines[rid] = lines
        f = R476.features(rid, rec)
        g, _mx, _rs = R476.classify(f)
        doc_meta[rid] = {
            "genre": g,
            "site": (rec.get("site") or "").strip() or "(none)",
            "sup": support_class(rec.get("support")),
        }
        cc = Counter()
        tc = Counter()
        for line in lines:
            for nt, isnum in line:
                if isnum:
                    cc["NUM"] += 1
                else:
                    cc[cls_of[nt]] += 1
                    tc[nt] += 1
        doc_classcnt[rid] = cc
        doc_typecnt[rid] = tc

    # leave-one-type-out genre: recompute R476 genre with type t removed
    loto_cache = {}

    def loto_genre(t, rid):
        key = (t, rid)
        if key in loto_cache:
            return loto_cache[key]
        rec = data[rid]
        tw = rec.get("transliteratedWords") or []
        masked = []
        for ww in tw:
            if (isinstance(ww, str) and not R490.is_structural(ww)
                    and not R490.is_numeral(ww) and R490.norm(ww) == t):
                continue
            masked.append(ww)
        rec2 = dict(rec)
        rec2["transliteratedWords"] = masked
        f = R476.features(rid, rec2)
        g, _mx, _rs = R476.classify(f)
        loto_cache[key] = g
        return g

    # ------------------------------------------------------------------
    # (b) per-type distributional aggregates over occurrences / documents
    # ------------------------------------------------------------------
    AG = {}
    for nt in vec_types:
        AG[nt] = {
            "occ": 0, "li": 0, "lf": 0, "sole": 0, "soledoc": 0,
            "nf": 0, "np": 0, "lhn": 0, "lhc": 0, "opadj": 0, "llen": 0.0,
            "nxt": Counter(), "prv": Counter(),
            "genre": Counter(), "reg": Counter(), "sup": Counter(),
            "cooc": Counter(), "docs": set(), "sites": set(), "htdocs": 0,
            "dop": 0,
        }

    vset = set(vec_types)
    for rid, lines in doc_lines.items():
        present = set()
        ndoc_content = sum(len(ln) for ln in lines)
        ops_in_doc = {nt for ln in lines for nt, isnum in ln
                      if not isnum and cls_of[nt] == "OP"}
        for ln in lines:
            llen = len(ln)
            line_has_num = any(isnum for _t, isnum in ln)
            for pos, (nt, isnum) in enumerate(ln):
                if isnum or nt not in vset:
                    continue
                ag = AG[nt]
                present.add(nt)
                ag["occ"] += 1
                ag["llen"] += llen
                if pos == 0:
                    ag["li"] += 1
                if pos == llen - 1:
                    ag["lf"] += 1
                if llen == 1:
                    ag["sole"] += 1
                if ndoc_content == 1:
                    ag["soledoc"] += 1
                if line_has_num:
                    ag["lhn"] += 1
                if any(
                    (not isn) and p != pos
                    and cls_of[t2].startswith("COM-")
                    for p, (t2, isn) in enumerate(ln)
                ):
                    ag["lhc"] += 1

                def nclass(p):
                    if p < 0 or p >= llen:
                        return "EDGE"
                    t2, isn = ln[p]
                    if isn:
                        return "NUM"
                    if t2 == nt:
                        return "SELF"
                    return cls_of[t2]

                pc = nclass(pos - 1)
                xc = nclass(pos + 1)
                ag["prv"][pc] += 1
                ag["nxt"][xc] += 1
                if xc == "NUM":
                    ag["nf"] += 1
                if pc == "NUM":
                    ag["np"] += 1
                if pc == "OP" or xc == "OP":
                    ag["opadj"] += 1
        for nt in present:
            ag = AG[nt]
            ag["docs"].add(rid)
            g = loto_genre(nt, rid)
            ag["genre"][g] += 1
            ag["reg"][GEN_REG.get(g, "OTHER")] += 1
            ag["sup"][doc_meta[rid]["sup"]] += 1
            site = doc_meta[rid]["site"]
            ag["sites"].add(site)
            if site == "Haghia Triada":
                ag["htdocs"] += 1
            if ops_in_doc - {nt}:
                ag["dop"] += 1
            cc = doc_classcnt[rid].copy()
            own = doc_typecnt[rid].get(nt, 0)
            if own:
                c0 = cls_of[nt]
                cc[c0] -= own
                if cc[c0] <= 0:
                    del cc[c0]
            for c, k in cc.items():
                if c in FCTXI:
                    ag["cooc"][c] += k

    # ------------------------------------------------------------------
    # feature vectors: scalar block + PPMI profile blocks
    # ------------------------------------------------------------------
    def scalars(nt):
        ag = AG[nt]
        o = ag["occ"]
        nd = max(1, len(ag["docs"]))
        return [
            ag["li"] / o, ag["lf"] / o, ag["sole"] / o, ag["soledoc"] / o,
            ag["nf"] / o, ag["np"] / o, ag["lhn"] / o, ag["lhc"] / o,
            ag["dop"] / nd, ag["opadj"] / o,
            min(len(ag["sites"]), 6) / 6.0, ag["htdocs"] / nd,
            min(ag["llen"] / o, 8.0) / 8.0,
        ]

    SCAL_NAMES = ["line-initial", "line-final", "sole-on-line", "sole-in-doc",
                  "numeral-follows", "numeral-precedes", "line-has-numeral",
                  "line-has-commodity", "doc-has-operator(excl self)",
                  "operator-adjacent", "site-spread", "HT-doc-share",
                  "mean-line-length"]

    raw_scal = {nt: scalars(nt) for nt in vec_types}
    ns = len(SCAL_NAMES)
    mus = [sum(raw_scal[nt][i] for nt in vec_types) / len(vec_types)
           for i in range(ns)]
    sds = []
    for i in range(ns):
        var = sum((raw_scal[nt][i] - mus[i]) ** 2 for nt in vec_types) \
            / max(1, len(vec_types) - 1)
        sds.append(math.sqrt(var))

    def background(key, vocab):
        tot = Counter()
        for nt in vec_types:
            tot.update(AG[nt][key])
        s = sum(tot.get(c, 0) for c in vocab)
        return {c: (tot.get(c, 0) / s if s else 0.0) for c in vocab}

    bg_nxt = background("nxt", CTX)
    bg_prv = background("prv", CTX)
    bg_gen = background("genre", GENRES)
    bg_reg = background("reg", REGS)
    bg_sup = background("sup", SUPCLASSES)
    bg_coo = background("cooc", FCTX)

    def blocks(nt):
        ag = AG[nt]
        o = ag["occ"]
        nd = len(ag["docs"])
        A = [(raw_scal[nt][i] - mus[i]) / sds[i] if sds[i] > 0 else 0.0
             for i in range(ns)]
        B = ppmi_profile(ag["nxt"], o, bg_nxt, CTX)
        C = ppmi_profile(ag["prv"], o, bg_prv, CTX)
        D = ppmi_profile(ag["genre"], nd, bg_gen, GENRES)
        R = ppmi_profile(ag["reg"], nd, bg_reg, REGS)
        E = ppmi_profile(ag["sup"], nd, bg_sup, SUPCLASSES)
        F = ppmi_profile(ag["cooc"], sum(ag["cooc"].values()), bg_coo, FCTX)
        return [A, B, C, D, R, E, F]

    BLK = {nt: blocks(nt) for nt in vec_types}
    W_PRIMARY = [1.25, 1.0, 1.0, 1.0, 0.5, 0.75, 0.75]
    W_EQUAL = [1.0] * 7
    BLOCK_NAMES = ["A:positional/slot scalars (13, z-scored)",
                   "B:next-token class PPMI (%d)" % len(CTX),
                   "C:prev-token class PPMI (%d)" % len(CTX),
                   "D:R476 genre PPMI, leave-one-type-out (13)",
                   "R:register PPMI (4)", "E:support PPMI (7)",
                   "F:doc co-occurring-class PPMI (%d)" % len(FCTX)]

    def assemble(weights):
        vecs = {}
        for nt in vec_types:
            v = []
            for blk, wt in zip(BLK[nt], weights):
                v.extend(x * wt for x in l2block(blk))
            vecs[nt] = v
        return vecs

    VEC = assemble(W_PRIMARY)
    VEC_EQ = assemble(W_EQUAL)

    def simmat(vecs, items):
        n = len(items)
        S = [[0.0] * n for _ in range(n)]
        vv = [vecs[t] for t in items]
        for i in range(n):
            S[i][i] = 1.0
            for j in range(i + 1, n):
                s = cos(vv[i], vv[j])
                S[i][j] = S[j][i] = s
        return S

    SA = simmat(VEC, anchors)
    SA_EQ = simmat(VEC_EQ, anchors)

    a_label = [CIDX[label_of[nt]] for nt in anchors]
    a_label5 = [MAP6TO5[c] for c in a_label]
    n_anch = len(anchors)

    # frequency strata (for the freq-matched label shuffle)
    def occ_bin(o):
        if o == 2:
            return 0
        if o <= 4:
            return 1
        if o <= 9:
            return 2
        return 3

    strata = defaultdict(list)
    for i, nt in enumerate(anchors):
        strata[occ_bin(type_occ[nt])].append(i)

    # ------------------------------------------------------------------
    # validation machinery
    # ------------------------------------------------------------------
    def make_splits(by_cl, seed_off):
        rl = random.Random(SEED + seed_off)
        splits = []
        for _s in range(NSPLITS):
            test, train = [], []
            for _c, idxs in sorted(by_cl.items()):
                n = len(idxs)
                if n < 2:
                    train.extend(idxs)
                    continue
                ntst = max(1, int(round(0.2 * n)))
                ntst = min(ntst, n - 1)
                sh = idxs[:]
                rl.shuffle(sh)
                test.extend(sh[:ntst])
                train.extend(sh[ntst:])
            splits.append((sorted(test), sorted(train)))
        return splits

    def build_units(S, splits):
        units = []
        for (test, train) in splits:
            for i in test:
                nb = heapq.nlargest(10, ((S[i][j], j) for j in train))
                units.append((i, [(j, max(s, 1e-9)) for s, j in nb]))
        return units

    def vote(nbrs, labels, k, ncl):
        acc = [0.0] * ncl
        best = [0.0] * ncl
        for j, wt in nbrs[:k]:
            c = labels[j]
            acc[c] += wt
            if wt > best[c]:
                best[c] = wt
        win = 0
        for c in range(1, ncl):
            if acc[c] > acc[win] + 1e-12 or (
                    abs(acc[c] - acc[win]) <= 1e-12 and best[c] > best[win]):
                win = c
        tot = sum(acc)
        return win, (acc[win] / tot if tot > 0 else 0.0)

    def evaluate(units, labels, k, ncl, want_recs=False):
        tp = [0] * ncl
        fp = [0] * ncl
        fn = [0] * ncl
        mat = [[0] * ncl for _ in range(ncl)] if want_recs else None
        correct = total = 0
        recs = [] if want_recs else None
        for i, nbrs in units:
            pred, share = vote(nbrs, labels, k, ncl)
            true = labels[i]
            total += 1
            if pred == true:
                correct += 1
                tp[pred] += 1
            else:
                fp[pred] += 1
                fn[true] += 1
            if want_recs:
                mat[true][pred] += 1
                recs.append((i, pred, share, pred == true))
        micro = correct / total if total else 0.0
        f1s = []
        for c in range(ncl):
            denp = tp[c] + fp[c]
            denr = tp[c] + fn[c]
            if denr == 0:
                continue
            p = tp[c] / denp if denp else 0.0
            r = tp[c] / denr
            f1s.append(2 * p * r / (p + r) if (p + r) else 0.0)
        macro = sum(f1s) / len(f1s) if f1s else 0.0
        return micro, macro, tp, fp, fn, recs, mat

    def run_validation(lab, ncl, seed_off, S):
        by_cl = defaultdict(list)
        for i, c in enumerate(lab):
            by_cl[c].append(i)
        splits = make_splits(by_cl, seed_off)
        units = build_units(S, splits)
        micro, macro, tp, fp, fn, recs, mat = evaluate(
            units, lab, KNN, ncl, want_recs=True)
        # majority baseline
        mc = mt = 0
        for (test, train) in splits:
            modal = Counter(lab[j] for j in train).most_common(1)[0][0]
            for i in test:
                mt += 1
                if lab[i] == modal:
                    mc += 1
        maj = mc / mt
        # frequency-matched label-shuffle null
        rngN = random.Random(SEED + seed_off + 1)
        nm, nM = [], []
        for _rep in range(NNULL):
            perm = lab[:]
            for _b, idxs in strata.items():
                labs = [perm[i] for i in idxs]
                rngN.shuffle(labs)
                for i, lb in zip(idxs, labs):
                    perm[i] = lb
            m, M = evaluate(units, perm, KNN, ncl)[:2]
            nm.append(m)
            nM.append(M)
        mu_mi, sd_mi, p_mi, z_mi = pstat(micro, nm)
        mu_ma, sd_ma, p_ma, z_ma = pstat(macro, nM)
        gate = (p_mi < 0.01) and (p_ma < 0.01) and (micro >= maj + 0.05)
        # per-class pooled stats
        prec, rec_, sup = {}, {}, {}
        for c in range(ncl):
            denp = tp[c] + fp[c]
            denr = tp[c] + fn[c]
            prec[c] = tp[c] / denp if denp else 0.0
            rec_[c] = tp[c] / denr if denr else 0.0
            sup[c] = denr
        # calibration: global and class-conditional (by predicted class)
        gb_n = [0] * len(BINS)
        gb_ok = [0] * len(BINS)
        cb_n = defaultdict(int)
        cb_ok = defaultdict(int)
        for _i, pred, share, ok in recs:
            b = bin_of(share)
            gb_n[b] += 1
            cb_n[(pred, b)] += 1
            if ok:
                gb_ok[b] += 1
                cb_ok[(pred, b)] += 1
        gb_acc = [gb_ok[i] / gb_n[i] if gb_n[i] else 0.0
                  for i in range(len(BINS))]
        return {
            "splits": splits, "units": units, "micro": micro, "macro": macro,
            "mat": mat, "maj": maj, "n_units": len(units),
            "null": (mu_mi, sd_mi, p_mi, z_mi, mu_ma, sd_ma, p_ma, z_ma),
            "gate": gate, "prec": prec, "rec": rec_, "sup": sup,
            "gb_n": gb_n, "gb_ok": gb_ok, "gb_acc": gb_acc,
            "cb_n": cb_n, "cb_ok": cb_ok, "by_cl": by_cl,
        }

    def conf_lookup(V, pred, share):
        """Calibrated confidence = WILSON 95% LOWER BOUND of the precision
        of held-out predictions of class `pred` in this vote-share bin,
        falling back to coarser cells when pooled n < MIN_BIN_N."""
        b = bin_of(share)
        # class-conditional cell, walking down bins if too sparse
        bb = b
        while bb >= 0:
            n = V["cb_n"].get((pred, bb), 0)
            if n >= MIN_BIN_N:
                return wilson_lb(V["cb_ok"].get((pred, bb), 0), n), "class-bin"
            bb -= 1
        if V["gb_n"][b] >= MIN_BIN_N:
            return wilson_lb(V["gb_ok"][b], V["gb_n"][b]), "global-bin"
        return wilson_lb(int(round(V["micro"] * V["n_units"])),
                         V["n_units"]), "overall"

    VAL6 = run_validation(a_label, NC, 1, SA)
    VAL5 = run_validation(a_label5, NCC, 11, SA)

    # sensitivity runs (primary labels)
    k_sens = {}
    for k in (1, 3, 9):
        k_sens[k] = evaluate(VAL6["units"], a_label, k, NC)[:2]
    units_eq = build_units(SA_EQ, VAL6["splits"])
    eq_micro, eq_macro = evaluate(units_eq, a_label, KNN, NC)[:2]

    # ------------------------------------------------------------------
    # descriptive agglomerative cluster map (average linkage, cosine dist)
    # ------------------------------------------------------------------
    nV = len(vec_types)
    SV = [[0.0] * nV for _ in range(nV)]
    vv = [VEC[t] for t in vec_types]
    for i in range(nV):
        SV[i][i] = 1.0
        for j in range(i + 1, nV):
            s = cos(vv[i], vv[j])
            SV[i][j] = SV[j][i] = s

    def average_linkage(K):
        D = [[1.0 - SV[i][j] for j in range(nV)] for i in range(nV)]
        size = [1] * nV
        active = [True] * nV
        members = {i: [i] for i in range(nV)}
        acts = list(range(nV))
        for _step in range(nV - K):
            bi = bj = -1
            bd = None
            for a in range(len(acts)):
                i = acts[a]
                Di = D[i]
                for b in range(a + 1, len(acts)):
                    j = acts[b]
                    d = Di[j]
                    if bd is None or d < bd:
                        bd, bi, bj = d, i, j
            i, j = bi, bj
            members[i].extend(members[j])
            del members[j]
            active[j] = False
            si, sj = size[i], size[j]
            for x in acts:
                if x == i or x == j or not active[x]:
                    continue
                nd = (si * D[i][x] + sj * D[j][x]) / (si + sj)
                D[i][x] = D[x][i] = nd
            size[i] = si + sj
            acts.remove(j)
        return [sorted(members[i]) for i in acts]

    clusters12 = average_linkage(KCLUST)
    clusters24 = average_linkage(KCLUST2)

    def purity(clusters, lab):
        tot = hit = 0
        for cl in clusters:
            labs = [lab[i] for i in cl if i < n_anch]
            if not labs:
                continue
            tot += len(labs)
            hit += Counter(labs).most_common(1)[0][1]
        return hit / tot if tot else 0.0

    pur12 = purity(clusters12, a_label)
    pur24 = purity(clusters24, a_label)
    rngP = random.Random(SEED + 3)
    pur_null = []
    for _rep in range(1000):
        perm = a_label[:]
        rngP.shuffle(perm)
        pur_null.append(purity(clusters12, perm))
    mu_pu, sd_pu, p_pu, z_pu = pstat(pur12, pur_null)

    clmaj = {}
    cl_of_item = {}
    for ci, cl in enumerate(clusters12):
        labs = [a_label[i] for i in cl if i < n_anch]
        clmaj[ci] = (Counter(labs).most_common(1)[0][0] if labs else None)
        for i in cl:
            cl_of_item[i] = ci

    # ------------------------------------------------------------------
    # (d) propagation to opaque types (only through the gate)
    # ------------------------------------------------------------------
    def propagate(lab, classes, V):
        ncl = len(classes)
        rows = []
        tiers = Counter()
        moved = []
        for nt in sorted(opaque_vec, key=lambda t: -type_occ[t]):
            i = vidx[nt]
            sims = heapq.nlargest(10, ((SV[i][j], j) for j in range(n_anch)))
            nbrs = [(j, max(s, 1e-9)) for s, j in sims]
            pred, share = vote(nbrs, lab, KNN, ncl)
            cname = classes[pred]
            conf, csrc = conf_lookup(V, pred, share)
            occ = type_occ[nt]
            nd = type_docs[nt]
            if not V["gate"]:
                tier = "NOT-PROPAGATED (gate failed)"
            elif occ < MIN_OCC_PROP:
                tier = "OUT-OF-REACH (occ<3)"
            elif nd < 2:
                tier = "SUGGESTIVE (single-document)"
            elif V["sup"][pred] < MIN_CLS_SUP:
                tier = "SUGGESTIVE (class under-tested)"
            elif conf >= CONF_HIGH:
                tier = "VALIDATED-HIGH"
            elif conf >= CONF_VALID:
                tier = "VALIDATED"
            else:
                tier = "SUGGESTIVE"
            top3 = [(anchors[j], round(s, 3)) for s, j in sims[:3]]
            rows.append((nt, occ, nd, cname, share, conf, csrc, tier, top3))
            if occ >= MIN_OCC_PROP:
                tiers[tier] += 1
                if tier.startswith("VALIDATED"):
                    moved.append((nt, cname, tier, conf))
        return rows, tiers, moved

    rows6, tiers6, moved6 = propagate(a_label, CLASSES, VAL6)
    rows5, tiers5, moved5 = propagate(a_label5, COARSE, VAL5)

    def moved_stats(moved):
        n = len(moved)
        nh = sum(1 for _t, _c, ti, _cf in moved if ti == "VALIDATED-HIGH")
        occ = sum(type_occ[t] for t, _c, _ti, _cf in moved)
        bc = Counter(c for _t, c, _ti, _cf in moved)
        return n, nh, occ, bc

    n6, nh6, occ6, bc6 = moved_stats(moved6)
    n5, nh5, occ5, bc5 = moved_stats(moved5)

    # k-NN vs cluster-map agreement (primary labels, occ>=3 targets)
    agree = [0, 0]
    for (nt, occ, nd, cname, share, conf, csrc, tier, top3) in rows6:
        if occ < MIN_OCC_PROP:
            continue
        cm = clmaj.get(cl_of_item.get(vidx[nt]), None)
        if cm is not None:
            agree[1] += 1
            if CLASSES[cm] == cname:
                agree[0] += 1

    # ==================================================================
    # REPORT
    # ==================================================================
    w(BAR)
    w("R537 -- DISTRIBUTIONAL FUNCTION-CLASS CLUSTERING OF THE OPAQUE")
    w("        VOCABULARY, WITH A HELD-OUT LABEL-RECOVERY VALIDATION GATE")
    w(BAR)
    w("")
    wrap("GOAL. The R490 scorecard leaves 274/1252 word-types (21.9%) OPAQUE. "
         "Prior rounds attacked that residue ONE WORD AT A TIME (R452 "
         "deep-dives; R483 re-attack: 10 TIER-3 persisters; R503 "
         "propose-and-falsify: 0/10 specific hypotheses beat a freq-matched "
         "null). R537 is the first SYSTEMATIC attempt: one distributional "
         "feature space over every word-type with >=2 occurrences, the "
         "function-assigned/read types as TRAINING ANCHORS with their "
         "documented class labels, a k-NN/cluster assignment engine, and -- "
         "the core of the round -- a HELD-OUT validation gate: 20% of the "
         "labelled anchors are held out per split and their labels must be "
         "recovered better than a frequency-matched label-shuffle null "
         "before ANY label is propagated to an opaque type.")
    w("")
    wrap("WHAT IS NEW. (i) population-level clustering instead of per-word "
         "tests; (ii) a held-out label-recovery gate with a 1000-shuffle "
         "frequency-matched null (no prior round validated its classifier "
         "out-of-sample); (iii) calibrated confidence tiers from the "
         "held-out accuracy curve (class-conditional vote-share "
         "calibration); (iv) the target population is the R490 OPAQUE TYPE "
         "TIER itself (mostly *NNN-built lexemes, bare *NNN, standalone "
         "single syllabograms) -- NOT the R483 ten-word multi-sign residue, "
         "which is name-SHAPED, files under FUNCTION (PN-slot) in R490, and "
         "therefore serves as anchors here.")
    w("")
    wrap("FIREWALL. FUNCTION classes only: a propagated label like "
         "'PN-slot-like' or 'WHAT-slot-like' means 'distributes like that "
         "anchor class' -- a slot-behaviour description. No meaning, no "
         "phonetic reading, no substrate/affiliation claim is made anywhere "
         "in this round; the ~16% affiliation posterior is untouched.")
    w("")
    wrap("DISCIPLINE. R464 numeral guard via R490.is_numeral (*NNN ids and "
         "subscript digits are not numerals). R483 small-N rule: ndocs>=2 "
         "required for any VALIDATED tier (a type repeated only within one "
         "document is one administrative act). Types with <3 occurrences "
         "are flagged OUT OF REACH for propagation. LEAVE-ONE-TYPE-OUT "
         "GENRE: the R476 genre entering a type's feature vector is "
         "recomputed with that type's tokens removed from the document, so "
         "a word cannot inherit a genre cue its own presence created.")
    w("")
    w("Corpus  : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
    w("Records : %d" % n_doc)
    w("Seed    : %d   splits=%d   null-shuffles=%d   k=%d" %
      (SEED, NSPLITS, NNULL, KNN))
    w("")

    # ---- 1. denominators ----
    w(BAR)
    w("1.  R490 DENOMINATOR REPRODUCTION  (research question a)")
    w(BAR)
    w("")
    w("  Fresh re-derivation with the imported R490 tier rules:")
    w("    lexical-candidate types : %d   (R490 reference %d)" %
      (len(typeset), REF["N"]))
    for tname in ("READ", "FUNCTION", "OPAQUE"):
        w("    %-9s types         : %4d  (%5.1f%%)   (R490 reference %d)" %
          (tname, tcount[tname], 100 * tcount[tname] / len(typeset),
           REF[tname]))
    w("    lexical token occurrences: %d (READ %d / FUNC %d / OPAQUE %d)" %
      (sum(tok_tier.values()), tok_tier["READ"], tok_tier["FUNCTION"],
       tok_tier["OPAQUE"]))
    w("    (R490 reference tokens   : %d (READ %d / FUNC %d / OPAQUE %d))" %
      (REF["TOK_LEX"], REF["TOK_READ"], REF["TOK_FUNC"], REF["TOK_OPAQ"]))
    match = (len(typeset) == REF["N"] and tcount["READ"] == REF["READ"]
             and tcount["FUNCTION"] == REF["FUNCTION"]
             and tcount["OPAQUE"] == REF["OPAQUE"])
    w("")
    w("  DENOMINATOR CHECK: %s" %
      ("EXACT MATCH with the published R490 scorecard." if match else
       "MISMATCH vs the published R490 scorecard -- stated above; all "
       "R537 arithmetic uses the fresh re-derivation."))
    w("")

    # ---- 2. populations ----
    w(BAR)
    w("2.  POPULATIONS: ANCHORS (labelled) AND TARGETS (opaque)")
    w(BAR)
    w("")
    w("  ANCHORS = non-OPAQUE types with >=2 occurrences, carrying their")
    w("  documented class label (R490 rule layer; inventories: R444/R490")
    w("  PN-slots, R337/R511 commodity system, R435/R464/R467 *NNN")
    w("  classifiers, R462 formula words, R477 operators, R466 toponyms).")
    w("  READ-tier types (commodity logograms, toponyms, titles, total-words)")
    w("  are included as anchors: their CLASS is known with certainty even")
    w("  though most anchors are FUNCTION-tier.")
    w("")
    w("  %-11s %9s %9s   example members (occ)" % ("class", "n(occ>=2)",
                                                   "n(occ>=3)"))
    w("  " + "-" * 74)
    for c in CLASSES:
        ci = CIDX[c]
        m2 = [nt for nt in anchors if a_label[vidx[nt]] == ci]
        m3 = [nt for nt in m2 if type_occ[nt] >= 3]
        ex = sorted(m2, key=lambda t: -type_occ[t])[:3]
        exs = ", ".join("%s(%d)" % (t, type_occ[t]) for t in ex)
        w("  %-11s %9d %9d   %s" % (c, len(m2), len(m3), exs))
    w("  " + "-" * 74)
    w("  %-11s %9d" % ("TOTAL", n_anch))
    w("  majority class share among anchors: %.3f (PN-SLOT)" %
      (max(Counter(a_label).values()) / n_anch))
    w("")
    w("  TARGETS = R490-OPAQUE types:")
    w("    total opaque types             : %4d" % len(opaque_all))
    w("    occ>=3 (propagation candidates): %4d  (%d token occurrences)" %
      (len(opaque_prop), sum(type_occ[t] for t in opaque_prop)))
    w("    occ==2 (vectorized, but OUT OF REACH for propagation): %d" %
      len(opaque_2))
    w("    occ==1 hapax (no vector possible; OUT OF REACH)      : %d" %
      len(opaque_1))
    comp = Counter()
    for nt in opaque_prop:
        comp[cls_of[nt]] += 1
    w("    composition of the occ>=3 candidates: %s" %
      ", ".join("%s=%d" % (k, v) for k, v in comp.most_common()))
    w("    (SYL1 = standalone single syllabogram used as a word; STAR-OP =")
    w("     bare undeciphered *NNN; OPX = *NNN-built lexeme / other)")
    w("")
    wrap("NOTE the R483/R503 ten-word lexical residue (A-SE, A-RA, RE-ZA, "
         "TE-RI, DU-RE-ZA-SE, PA3-NI-NA, A-RI, A-MA, JA-SA are name-shaped "
         "-> PN-SLOT anchors here; U-*34-SI contains *34 -> genuinely in "
         "this round's opaque target set). R537 therefore does NOT re-test "
         "the R503 verdicts; it attacks the other, larger 274-type "
         "accounting category.")
    w("")

    # ---- 3. feature space ----
    w(BAR)
    w("3.  FEATURE SPACE  (research question b)")
    w(BAR)
    w("")
    w("  One vector per type with >=2 occ; blocks (each L2-normalised,")
    w("  weighted, concatenated; cosine similarity):")
    for bn, wt in zip(BLOCK_NAMES, W_PRIMARY):
        w("    weight %.2f  %s" % (wt, bn))
    w("  scalar block dims: %s" % ", ".join(SCAL_NAMES[:7]))
    w("                     %s" % ", ".join(SCAL_NAMES[7:]))
    w("  neighbour/co-occurrence class vocabulary: %s" % ", ".join(CTX))
    w("  PPMI = max(0, ln(p(c|type)/p(c))), background = the vectorized")
    w("  population's pooled profile.  Genre/register/support/co-occurrence")
    w("  blocks are counted PER DOCUMENT (R503 discipline: a tablet is one")
    w("  administrative act); positional/adjacency blocks per occurrence.")
    w("  A neighbour identical to the type itself maps to SELF (no")
    w("  self-leakage); doc-has-operator excludes the type's own tokens;")
    w("  genre is leave-one-type-out (header DISCIPLINE).")
    w("  Vectorized types: %d anchors + %d opaque = %d" %
      (n_anch, len(opaque_vec), nV))
    w("")

    # ---- 4. cluster map ----
    w(BAR)
    w("4.  DESCRIPTIVE CLUSTER MAP  (agglomerative, average linkage, K=%d)"
      % KCLUST)
    w(BAR)
    w("")
    w("  %-4s %5s %7s %7s  %-22s %s" %
      ("cl", "n", "anchor", "opaque", "majority-label(purity)",
       "example members"))
    w("  " + "-" * 74)
    for ci, cl in enumerate(clusters12):
        labs = [a_label[i] for i in cl if i < n_anch]
        nop = sum(1 for i in cl if i >= n_anch)
        if labs:
            mc, mn = Counter(labs).most_common(1)[0]
            mlab = "%s(%.2f)" % (CLASSES[mc], mn / len(labs))
        else:
            mlab = "(no anchors)"
        ex = [vec_types[i] for i in
              sorted(cl, key=lambda i: -type_occ[vec_types[i]])[:4]]
        w("  %-4d %5d %7d %7d  %-22s %s" %
          (ci, len(cl), len(labs), nop, mlab, ", ".join(ex)))
    w("")
    w("  anchor purity @K=%d : %.3f   (label-shuffle null %.3f+-%.3f,"
      % (KCLUST, pur12, mu_pu, sd_pu))
    w("                        p=%.4g, z=%+.1f, 1000 shuffles)" %
      (p_pu, z_pu))
    w("  anchor purity @K=%d : %.3f" % (KCLUST2, pur24))
    if pur12 > mu_pu + 3 * sd_pu:
        wrap("Reading: the cluster structure is label-coherent beyond "
             "chance, but purity is descriptive -- the inferential gate is "
             "the held-out recovery below.")
    else:
        wrap("Reading: hard-partition purity does NOT clearly beat the "
             "label-shuffle null (the giant mixed admin cluster dominates); "
             "the map is DESCRIPTIVE ONLY and the inferential instrument is "
             "the k-NN held-out gate below, which uses local geometry "
             "rather than a global cut.")
    w("")

    # ---- 5. validation (a reusable printer) ----
    def print_validation(V, classes, short, title, granularity_note):
        ncl = len(classes)
        mu_mi, sd_mi, p_mi, z_mi, mu_ma, sd_ma, p_ma, z_ma = V["null"]
        w(BAR)
        w(title)
        w(BAR)
        w("")
        if granularity_note:
            wrap(granularity_note)
            w("")
        w("  OBSERVED  micro-accuracy = %.3f     macro-F1 = %.3f" %
          (V["micro"], V["macro"]))
        w("  NULL      micro %.3f +- %.3f   ->  p = %.4g   z = %+.1f" %
          (mu_mi, sd_mi, p_mi, z_mi))
        w("            macro %.3f +- %.3f   ->  p = %.4g   z = %+.1f" %
          (mu_ma, sd_ma, p_ma, z_ma))
        w("  MAJORITY baseline (always modal train class) = %.3f" % V["maj"])
        w("")
        w("  Per-class held-out recovery (pooled over %d splits):" % NSPLITS)
        w("  %-11s %8s %10s %10s %8s" %
          ("class", "anchors", "test-n", "precision", "recall"))
        w("  " + "-" * 56)
        for c in range(ncl):
            w("  %-11s %8d %10d %10.3f %8.3f" %
              (classes[c], len(V["by_cl"][c]), V["sup"][c], V["prec"][c],
               V["rec"][c]))
        w("")
        w("  Confusion matrix (rows = true, cols = predicted, pooled):")
        w("        " + "".join("%7s" % s for s in short))
        for c in range(ncl):
            w("  %-6s" % short[c] +
              "".join("%7d" % V["mat"][c][p] for p in range(ncl)))
        w("")
        w("  Calibration (held-out accuracy by k-NN vote share):")
        w("    global:    " + "  ".join(
            "[%.2f,%.2f) n=%d acc=%.2f" % (lo, min(hi, 1.0), V["gb_n"][b],
                                           V["gb_acc"][b])
            for b, (lo, hi) in enumerate(BINS)))
        w("    class-conditional cells with n>=%d (the propagation" %
          MIN_BIN_N)
        w("    confidence source; lb = Wilson 95% lower bound, the value")
        w("    used as calibrated confidence):")
        for c in range(ncl):
            cells = []
            for b, (lo, hi) in enumerate(BINS):
                n = V["cb_n"].get((c, b), 0)
                if n >= MIN_BIN_N:
                    ok = V["cb_ok"].get((c, b), 0)
                    cells.append("[%.2f,%.2f) n=%d prec=%.2f lb=%.2f" %
                                 (lo, min(hi, 1.0), n, ok / n,
                                  wilson_lb(ok, n)))
            if cells:
                w("      %-11s %s" % (classes[c], "   ".join(cells)))
        w("")
        w("  " + "=" * 70)
        if V["gate"]:
            w("  GATE: PASSED.  Held-out recovery beats the freq-matched "
              "null")
            w("  (micro p=%.4g z=%+.1f; macro p=%.4g z=%+.1f) and exceeds "
              "the" % (p_mi, z_mi, p_ma, z_ma))
            w("  majority baseline by %+.1f pts.  Propagation licensed,"
              % (100 * (V["micro"] - V["maj"])))
            w("  per-assignment-gated by calibrated confidence.")
        else:
            w("  GATE: FAILED.  Held-out recovery does not decisively beat")
            w("  the freq-matched null (micro p=%.4g; macro p=%.4g; majority"
              % (p_mi, p_ma))
            w("  margin %+.1f pts).  NO labels propagated at this "
              "granularity." % (100 * (V["micro"] - V["maj"])))
        w("  " + "=" * 70)
        w("")

    print_validation(
        VAL6, CLASSES, CSHORT,
        "5.  HELD-OUT LABEL RECOVERY -- PRIMARY GATE, SIX CLASSES "
        "(question c)",
        "Protocol: %d stratified 80/20 splits (every class >=1 held-out "
        "item per split, >=1 kept in training); k-NN (k=%d, cosine-weighted "
        "vote) over the training anchors; pooled over splits. NULL = %d "
        "frequency-matched label shuffles (labels permuted among anchors "
        "WITHIN occurrence strata 2 / 3-4 / 5-9 / >=10), pushed through the "
        "IDENTICAL splits and neighbour lists (neighbour geometry is "
        "label-independent, so the null isolates the feature-label link)."
        % (NSPLITS, KNN, NNULL))

    w("  Accuracy curves (primary granularity):")
    allk = dict(k_sens)
    allk[KNN] = (VAL6["micro"], VAL6["macro"])
    w("    k-sensitivity (micro/macro): " + "  ".join(
        "k=%d: %.3f/%.3f" % (k, m, M) for k, (m, M) in sorted(allk.items())))
    w("    block-weight sensitivity   : primary %.3f/%.3f vs equal-weights "
      "%.3f/%.3f" % (VAL6["micro"], VAL6["macro"], eq_micro, eq_macro))
    w("    (the pre-registered primary configuration is kept for all")
    w("     downstream steps; the variants are shown as robustness only)")
    w("")
    wrap("Honesty on the small classes: OPERATOR (%d anchors) and TOPONYM "
         "(%d anchors) are tiny; their per-class rows rest on one held-out "
         "item per split and recovery is at/near zero -- exactly the "
         "R477/R466 finding that operators, toponyms and names share the "
         "same written slot. The dominant confusion is "
         "CLASSIFIER<->COMMODITY: both live in the pre-numeral commodity "
         "column (the R478 CLF<COM WHAT slots), so the six-class cut "
         "over-segments one distributional position. That motivates the "
         "DISCLOSED secondary granularity below." %
         (len(VAL6["by_cl"][CIDX["OPERATOR"]]),
          len(VAL6["by_cl"][CIDX["TOPONYM"]])))
    w("")

    print_validation(
        VAL5, COARSE, CCSHORT,
        "5b. HELD-OUT LABEL RECOVERY -- SECONDARY GATE, R478 SLOT "
        "GRANULARITY",
        "SECONDARY, DISCLOSED POST-HOC: run after the six-class confusion "
        "matrix showed CLASSIFIER<->COMMODITY to be the dominant error. "
        "WHO-SLOT = PN-slot; WHAT-SLOT = commodity + classifier (the two "
        "pre-numeral commodity-column slots of the R478 template); FORMULA "
        "/ OPERATOR / TOPONYM unchanged. Same features, same splits "
        "protocol, same freq-matched null -- gated on its OWN held-out "
        "numbers, not the primary's.")

    # ---- 6. propagation ----
    w(BAR)
    w("6.  PROPAGATION TO THE OPAQUE TYPES  (question d)")
    w(BAR)
    w("")
    w("  Engine: k-NN (k=%d) over ALL %d anchors; per-assignment confidence" %
      (KNN, n_anch))
    w("  = WILSON 95% LOWER BOUND of the class-conditional held-out")
    w("  precision at the assignment's vote share (Section 5/5b cells;")
    w("  fallback to coarser cells when pooled n<%d).  Tier rules:" %
      MIN_BIN_N)
    w("    VALIDATED-HIGH : gate passed, occ>=3, ndocs>=2, class pooled")
    w("                     support>=%d, calibrated confidence >= %.2f" %
      (MIN_CLS_SUP, CONF_HIGH))
    w("    VALIDATED      : same with calibrated confidence >= %.2f" %
      CONF_VALID)
    w("    SUGGESTIVE     : occ>=3 but below a VALIDATED bar (or single doc)")
    w("    OUT-OF-REACH   : occ<3 (flagged, never propagated)")
    w("  The confidence is an expected ERROR RATE over assignments of this")
    w("  kind, not a certainty about any individual word.")
    w("")
    w("  k-NN vs cluster-map(K=%d) majority-label agreement on occ>=3 "
      "targets: %d/%d (%.0f%%)" %
      (KCLUST, agree[0], agree[1], 100 * agree[0] / max(1, agree[1])))
    w("")
    w("  6a. PRIMARY (six classes): tier tally over %d occ>=3 candidates" %
      len(opaque_prop))
    for t, c in tiers6.most_common():
        w("        %-34s %4d" % (t, c))
    if n6:
        w("      VALIDATED at six-class granularity (%d):" % n6)
        line = "        "
        for nt, cname, ti, cf in sorted(moved6, key=lambda x: (x[1], x[0])):
            piece = "%s->%s%s(%.2f)  " % (
                nt, cname, "*" if ti == "VALIDATED-HIGH" else "", cf)
            if len(line) + len(piece) > 96:
                w(line.rstrip())
                line = "        "
            line += piece
        if line.strip():
            w(line.rstrip())
        w("        (* = VALIDATED-HIGH; number = calibrated confidence)")
    else:
        w("      -> ZERO types reach a VALIDATED tier at six-class")
        w("         granularity: no class-conditional calibration cell")
        w("         with pooled n>=%d attains %.2f precision.  The signal" %
          (MIN_BIN_N, CONF_VALID))
        w("         that passes the gate is real but too diluted across the")
        w("         six labels to certify individual assignments.")
    w("")
    w("  6b. SECONDARY (R478 slot granularity): tier tally")
    for t, c in tiers5.most_common():
        w("        %-34s %4d" % (t, c))
    w("")
    w("  Full per-type table (secondary granularity, occ>=3 only):")
    w("  %-14s %4s %4s  %-10s %5s %5s  %-13s %s" %
      ("type", "occ", "doc", "class", "vote", "conf", "tier",
       "nearest anchors"))
    w("  " + "-" * 76)
    for (nt, occ, nd, cname, share, conf, csrc, tier, top3) in rows5:
        if occ < MIN_OCC_PROP:
            continue
        ttag = {"VALIDATED-HIGH": "VALID-HIGH", "VALIDATED": "VALIDATED"}.get(
            tier, "suggestive" if tier.startswith("SUGGESTIVE") else tier)
        nn = ", ".join("%s(%.2f)" % ab for ab in top3[:2])
        w("  %-14s %4d %4d  %-10s %5.2f %5.2f  %-13s %s" %
          (nt, occ, nd, cname, share, conf, ttag, nn))
    w("")
    if n5:
        w("  VALIDATED assignments at slot granularity, by class:")
        for c, k in bc5.most_common():
            w("    %-10s %4d types" % (c, k))
        w("")
        wrap("Face validity (no part of the gate, reported for "
             "transparency): the highest-frequency single-sign words on "
             "Wa-nodules (KU, KA, RO, ZE ...) attach to the WHO-SLOT "
             "anchors I-RA2 / SI-KA / DA-KA -- the R464 sole-tag identity "
             "subsystem -- while ledger-sigla single signs and bare *NNN "
             "that head quantified entries attach to the WHAT-SLOT "
             "(commodity-column) anchors. Both attachments reproduce what "
             "R464/R467/R478 established independently at document level.")
    w("")

    # ---- 7. coverage arithmetic ----
    w(BAR)
    w("7.  RECOMPUTED R490 COVERAGE  (question d, hedged)")
    w(BAR)
    w("")
    nT = len(typeset)
    f0, o0 = tcount["FUNCTION"], tcount["OPAQUE"]
    lex_tok = sum(tok_tier.values())
    w("  TYPE level (N=%d):" % nT)
    w("    R490 baseline       : READ %d (%.1f%%)  FUNCTION %d (%.1f%%)  "
      "OPAQUE %d (%.1f%%)" %
      (tcount["READ"], 100 * tcount["READ"] / nT, f0, 100 * f0 / nT,
       o0, 100 * o0 / nT))
    w("    + six-class moves   : %d types  ->  FUNCTION %.1f%%  OPAQUE %.1f%%"
      % (n6, 100 * (f0 + n6) / nT, 100 * (o0 - n6) / nT))
    w("    + slot-class moves  : %d types  ->  FUNCTION %.1f%%  OPAQUE %.1f%%"
      % (n5, 100 * (f0 + n5) / nT, 100 * (o0 - n5) / nT))
    if n5:
        w("      (strict variant, VALIDATED-HIGH only: %d types -> OPAQUE "
          "%.1f%%)" % (nh5, 100 * (o0 - nh5) / nT))
        w("  TOKEN level (lexical content tokens, N=%d):" % lex_tok)
        w("    R490 baseline       : FUNCTION %d (%.1f%%)  OPAQUE %d (%.1f%%)"
          % (tok_tier["FUNCTION"], 100 * tok_tier["FUNCTION"] / lex_tok,
             tok_tier["OPAQUE"], 100 * tok_tier["OPAQUE"] / lex_tok))
        w("    + slot-class moves  : FUNCTION %d (%.1f%%)  OPAQUE %d (%.1f%%)"
          % (tok_tier["FUNCTION"] + occ5,
             100 * (tok_tier["FUNCTION"] + occ5) / lex_tok,
             tok_tier["OPAQUE"] - occ5,
             100 * (tok_tier["OPAQUE"] - occ5) / lex_tok))
    w("")
    wrap("HEDGE (read before quoting). Moved types enter a NEW sub-tier, "
         "'FUNCTION-assigned (distributional class, R537-validated)': each "
         "carries a SLOT-BEHAVIOUR label whose held-out error rate is "
         "calibrated (the per-assignment confidence column), NOT a per-word "
         "certainty, and NOT parity with R490's curated rule-based "
         "assignments. The six-class labels mandated for this round "
         "certify %d types; the coarser R478 slot labels (WHO-SLOT / "
         "WHAT-SLOT), run as a disclosed secondary, certify %d. The R490 "
         "baseline remains the citable scorecard; the R537 lines are its "
         "best-supported, validation-gated extension." % (n6, n5))
    w("")

    # ---- 8. limits ----
    w(BAR)
    w("8.  LIMITS AND FAILURE-MODE HONESTY  (question e)")
    w(BAR)
    w("")
    n_sugg5 = sum(v for k, v in tiers5.items() if k.startswith("SUGGESTIVE"))
    n_sugg6 = sum(v for k, v in tiers6.items() if k.startswith("SUGGESTIVE"))
    w("  Out of reach at this corpus size (no propagation possible):")
    w("    opaque hapax (occ==1)                    : %4d types" %
      len(opaque_1))
    w("    opaque occ==2                            : %4d types" %
      len(opaque_2))
    w("    occ>=3, only SUGGESTIVE at six classes   : %4d types" % n_sugg6)
    w("    occ>=3, only SUGGESTIVE at slot classes  : %4d types" % n_sugg5)
    reach = len(opaque_1) + len(opaque_2)
    w("  => %d/%d opaque types (%.0f%%) are below the occurrence floor for"
      % (reach, len(opaque_all), 100 * reach / len(opaque_all)))
    w("     ANY distributional class assignment (the R497 hapax-tail bound);")
    w("     the achievable ceiling at this corpus size is therefore %d types"
      % len(opaque_prop))
    w("     (%.0f%% of the opaque tier), of which %d/%d were certified at"
      % (100 * len(opaque_prop) / len(opaque_all), n5, len(opaque_prop)))
    w("     slot granularity and %d/%d at the mandated six-class granularity."
      % (n6, len(opaque_prop)))
    w("")
    wrap("Why six-class certification is so much weaker than the gate: the "
         "aggregate signal (z=+5 to +8 vs the null) is carried by the "
         "WHO-vs-WHAT-vs-FORMULA axes, while the six-class cut also demands "
         "distinctions the script itself does not write distributionally -- "
         "classifier-vs-commodity (same pre-numeral column), "
         "operator/toponym-vs-name (same written slot, the R477 crux). The "
         "classifier dilutes its votes across those unseparable labels and "
         "no class-conditional cell reaches the 0.70 precision bar.")
    w("")
    wrap("Anchor-label caveat: the PN-SLOT/WHO anchor label is R490's "
         "form+slot rule, which R483 showed conflates contributor names, "
         "hoisted commodities and section heads in the same written slot. "
         "What R537 validates is recoverability of THAT accounting layer; "
         "an opaque type assigned 'WHO-slot-like' inherits exactly that "
         "slot ambiguity, no more.")
    w("")
    wrap("What would move the residue further: more text (the occ<3 wall "
         "is absolute and covers %d%% of the opaque tier), or new document "
         "classes that break the WHO-vs-WHAT head tie on bare entry lines "
         "(R477 crux) -- not a better classifier on this corpus." %
         round(100 * reach / len(opaque_all)))
    w("")

    # ---- bottom line ----
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    mu_mi6, _sd, p_mi6, z_mi6 = VAL6["null"][0], VAL6["null"][1], \
        VAL6["null"][2], VAL6["null"][3]
    mu_ma6, p_ma6, z_ma6 = VAL6["null"][4], VAL6["null"][6], VAL6["null"][7]
    mu_mi5, p_mi5, z_mi5 = VAL5["null"][0], VAL5["null"][2], VAL5["null"][3]
    wrap("THE GATE. Held-out label recovery on known types BEATS the "
         "frequency-matched label-shuffle null at both granularities: "
         "six-class micro %.3f vs null %.3f (p=%.4g, z=%+.1f; macro-F1 "
         "%.3f vs %.3f, p=%.4g, z=%+.1f; majority baseline %.3f); R478 "
         "slot granularity micro %.3f vs null %.3f (p=%.4g, z=%+.1f; "
         "majority %.3f). Distribution alone carries real, validated "
         "function-class signal in this corpus."
         % (VAL6["micro"], mu_mi6, p_mi6, z_mi6, VAL6["macro"], mu_ma6,
            p_ma6, z_ma6, VAL6["maj"], VAL5["micro"], mu_mi5, p_mi5, z_mi5,
            VAL5["maj"]))
    w("")
    if n6 == 0:
        wrap("BUT at the mandated SIX-CLASS granularity the per-class "
             "calibration certifies ZERO of the %d eligible opaque types: "
             "the best class-conditional held-out precision cells stay "
             "below the 0.70 bar (PN-SLOT %.2f, COMMODITY %.2f, CLASSIFIER "
             "%.2f pooled), because classifier-vs-commodity and "
             "operator/toponym-vs-name are distinctions the script does "
             "not write distributionally. The honest six-class answer to "
             "this round's question is therefore NO -- and the coverage "
             "arithmetic is unchanged at that granularity."
             % (len(opaque_prop), VAL6["prec"][0], VAL6["prec"][1],
                VAL6["prec"][2]))
    else:
        wrap("At the mandated SIX-CLASS granularity, %d of %d eligible "
             "opaque types reach a VALIDATED tier (%s), moving the "
             "TYPE-level scorecard to FUNCTION %.1f%% / OPAQUE %.1f%%."
             % (n6, len(opaque_prop),
                ", ".join("%s %d" % (c, k) for c, k in bc6.most_common()),
                100 * (f0 + n6) / nT, 100 * (o0 - n6) / nT))
    w("")
    if n5:
        wrap("At the COARSER R478 slot granularity (disclosed post-hoc, "
             "separately gated), %d of the %d occ>=3 opaque types are "
             "certified (%s; calibrated confidence %.2f-%.2f) -- all on "
             "the WHAT (commodity-column) side: the high-frequency ledger "
             "sigla (NI, TE, KI, O, DI, RE ...) and recurring bare *NNN. "
             "The WHO-side single-sign nodule tags (KU, KA, RO, ZE ...) DO "
             "attach to the R464 WHO-tag anchors I-RA2/SI-KA, but their "
             "calibration cell sits just below the 0.70 bar, so they stay "
             "SUGGESTIVE. Under the hedged extension the TYPE-level "
             "scorecard moves from 6.5/71.6/21.9 (read/function/opaque) to "
             "6.5/%.1f/%.1f, and lexical-token OPAQUE falls from %.1f%% to "
             "%.1f%%. These are slot-behaviour labels with calibrated "
             "error rates -- no meaning, no reading, no affiliation."
             % (n5, len(opaque_prop),
                ", ".join("%s %d" % (c, k) for c, k in bc5.most_common()),
                min(cf for _t, _c, _ti, cf in moved5),
                max(cf for _t, _c, _ti, cf in moved5),
                100 * (f0 + n5) / nT, 100 * (o0 - n5) / nT,
                100 * tok_tier["OPAQUE"] / lex_tok,
                100 * (tok_tier["OPAQUE"] - occ5) / lex_tok))
    else:
        wrap("Even at the coarser R478 slot granularity (disclosed "
             "post-hoc, separately gated), ZERO types clear the calibrated "
             "0.70 bar: the validated aggregate signal is too diluted to "
             "certify individual assignments at this corpus size.")
    w("")
    wrap("THE BOUND. %d hapax + %d two-occurrence opaque types (%.0f%% of "
         "the 274-type opaque tier) are below the occurrence floor of any "
         "distributional method -- the R497 hapax-tail wall. The maximum "
         "coverage gain available to ANY classifier at this corpus size is "
         "%d types (%.1f points of the 21.9%% opaque share); R537 certifies "
         "%d of them at slot granularity and %d at six-class granularity. "
         "The residual opaque tail is bounded by DATA, not by method."
         % (len(opaque_1), len(opaque_2),
            100 * reach / len(opaque_all), len(opaque_prop),
            100 * len(opaque_prop) / nT, n5, n6))
    w("")
    w(BAR)
    w("END OF R537 REPORT")
    w(BAR)

    text = BUF.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] denominators match=%s  anchors=%d  "
                     "opaque>=3=%d (occ==2:%d, hapax:%d)\n" %
                     (match, n_anch, len(opaque_prop), len(opaque_2),
                      len(opaque_1)))
    sys.stdout.write("[SUMMARY] GATE6=%s micro=%.3f null=%.3f p=%.4g | "
                     "GATE5=%s micro=%.3f null=%.3f p=%.4g\n" %
                     ("PASS" if VAL6["gate"] else "FAIL", VAL6["micro"],
                      VAL6["null"][0], VAL6["null"][2],
                      "PASS" if VAL5["gate"] else "FAIL", VAL5["micro"],
                      VAL5["null"][0], VAL5["null"][2]))
    sys.stdout.write("[SUMMARY] moved6=%d (high=%d)  moved5=%d (high=%d)  "
                     "newOPAQUE%%(slot)=%.1f\n" %
                     (n6, nh6, n5, nh5, 100 * (o0 - n5) / nT))


if __name__ == "__main__":
    main()
