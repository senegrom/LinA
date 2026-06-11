"""
==============================================================================
R559 -- THE FORMULAICITY INDEX
        how much of each Linear A register is FORMULA, and how much is
        open text?  Three nested register-level measures (F1 repeated
        n-grams / F2 repeated types / F3 known structures), null-
        calibrated, with the OPEN-AND-OPAQUE capstone residue.
==============================================================================

WHAT THIS IS.  The program has characterized the two rigid templates
(libation pericope r462 C=1.0; admin entry r478 C=0.992), the chancery
closed class (r477), the two-population lexicon (functional skeleton vs
open onomasticon, r531/r497) and the coverage scorecard v2 (r553).  What
was never computed is the complementary REGISTER-LEVEL measure: what share
of RUNNING TEXT is accounted for by repeated material (formulae, recurring
collocations, fixed frames) vs open one-off content -- the formulaicity
index standard in oral-formulaic and administrative-corpus studies.

WHAT IS NEW HERE.  (a) the three F-measures per register (never computed
in any prior round); (b) the F1 null calibration (token-shuffle nulls --
formulaicity must beat its null to mean anything); (c) the OPEN-TEXT
residue census (where the genuinely free text lives; PN-slot vs non-name);
(d) the OPEN-AND-OPAQUE capstone share (open residue x r553 v2 OPAQUE
tier) -- the single number bounding what reading Linear A could yield
beyond the ledger frame.  No prior round computed register formulaicity
or the open-and-opaque residue.

FIREWALL.  Corpus/register-structure claims only.  No phonetic reading is
made or used beyond the standard scholarly values already banked in R490;
no substrate/affiliation claim anywhere.

DEFINITIONAL CHOICES (all restated inline in the report):
  * Token universe (PRIMARY) = D1-surviving LEXICAL tokens, exactly the
    r553 v2 denominator (r547 damage rule D1: tokens carrying a lacuna
    siglum / '[ ]' lost-ligature / edge bracket are EXCLUDED and counted;
    '[?]'/'?' are reading uncertainty, NOT damage, and are kept).
    Numerals (R464-guarded) are excluded from the lexical denominators and
    reported as the QUANTITY share; an all-content table re-bases on
    lexical+numeral tokens.
  * Segments (n-gram adjacency): a maximal run of lexical tokens within
    one record, broken by line breaks '\\n', paragraph rules, lacunae /
    damaged tokens, and numerals.  The Aegean word-divider code points
    (U+10100..U+10102, U+1076D, U+1076E) are TRANSPARENT punctuation
    (entry-internal, per R478) and do not break adjacency.  Sensitivity
    variants: newline-transparent F1; numerals-as-literal-tokens F1.
  * F1 = share of tokens inside >=1 repeated n-gram (n>=2, contiguous
    normalized-type sequence) attested in >=2 distinct PHYSICAL documents
    (face letters a-f merged -- the r534/r543 cluster rule; document-
    EXTERNAL repetition only).
  * F2 = share of tokens whose type has corpus frequency >=3 (the r537/
    r553 occ>=3 floor convention; frequency over the D1 lexical universe).
  * F3 = share of tokens inside KNOWN structures: the r477 chancery
    operators (KU-RO, PO-TO-KU-RO, KI-RO, SA-RA2, A-DU, KU-RO-TU, TO-SO),
    the r478 entry-template closed slots (commodity logograms and ligature
    compounds, bare commodity logograms, *NNN count-units/classifiers,
    *NNN-VS object-class signs, commodity-slot words; numerals count as
    the NUM slot in the all-content basis only), and the r462 libation
    pericope slot fillers (R490 cult-register set + the r462 Section E
    variant lists), the latter counted ONLY on Z-series records (the r462
    register firewall: homophonous admin tokens never count as pericope).
    The open PN-slot fillers are deliberately NOT structure: the template
    POSITION is known but the filler is open -- that is exactly the
    open-text question.  Sensitivity F3+ adds the 21 r537 slot-validated
    types.  Sealing tags (I-RA2 etc.) are NOT in F3 by construction; their
    formulaicity is carried by F1/F2.
  * UNION = F1 OR F2 OR F3; OPEN RESIDUE = tokens in none of the three.
  * Registers by the r543 generalized ID-series gate: ADMIN = TAB-series
    (this implements the ZA ID-series gate: the 44 support-mistagged ZA
    stone-vessel records parse as TAB ledgers); SEALING = W-series;
    LIBATION = Za-series (stone libation vessels, the r462 carrier class);
    OTHER = remaining Z-series (clay/inked/metal graffiti+objects) + the
    lone series-less record.
  * CIs: percentile bootstrap over physical-document clusters, B=2000
    (status-FIXED composition bootstrap: coverage statuses computed once
    on the observed corpus); plus a status-RECOMPUTED F1 bootstrap
    (n-gram repetition re-evaluated per resample, distinct-original-
    cluster support rule) as sensitivity.
  * Nulls (F1): NULL-CORPUS = lexical token values shuffled across all
    lexical slots corpus-wide (preserves every document's length and
    segment skeleton); NULL-REGISTER = shuffle restricted within register
    (preserves each register's token mix -- the mandated document-level
    null; F2/F3 are exactly invariant under it, so F1 is the only
    collocation-sensitive measure and the only one needing this null).
    N_PERM=2000; one-sided p = P(F1_null >= F1_obs); we report
    EXCESS-OVER-NULL, not raw, as the headline.

Interpreter: D:/PyEnv/p14/Scripts/python.exe   (stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r559_formulaicity_index_results.txt
==============================================================================
"""
from __future__ import annotations

import io
import random
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ANALYSIS = "E:/OneDrive/Coding/LinA/analysis"
sys.path.insert(0, ANALYSIS)
import r490_decipherment_scorecard as R490              # noqa: E402

OUT = ANALYSIS + "/r559_formulaicity_index_results.txt"
SEED = 559
B_BOOT = 2000
N_PERM = 2000
DAMAGE = "\U0001076b"

# word-divider code points: TRANSPARENT for n-gram adjacency (entry-internal
# punctuation per R478); everything else structural BREAKS adjacency.
TRANSPARENT_SEP = {"\U00010101", "\U00010100", "\U00010102",
                   "\U0001076d", "\U0001076e", "·", "・"}

# ===========================================================================
# r547 DAMAGE RULE D1 (verbatim from r547/r553)
# ===========================================================================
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


# ===========================================================================
# r543 ID-SERIES GATE (verbatim from r543/r553) -- implements the ZA gate
# ===========================================================================
ID_RE = re.compile(
    r'^(?P<pre>[A-Z]+?(?:\(\?\))?)'
    r'(?P<series>W[a-z]|Z[a-z]|fr\.|tab\.)?'
    r'(?P<num>\d+)'
    r'(?P<face>[A-Za-z0-9.+]*)$')
TAB_SUPPORTS = {'Tablet', 'Lames (short thin tablet)', '3-sided bar',
                '4-sided bar'}


def parse_id(key):
    m = ID_RE.match(key)
    if not m:
        return None
    ser = m.group('series')
    if ser is None or ser in ('fr.', 'tab.'):
        return 'TAB'
    if ser.startswith('W'):
        return 'W' + ser[1]
    return 'Z' + ser[1]


def fallback_class(key, rec):
    mw = re.search(r'W([a-z])', key)
    mz = re.search(r'Z([a-z])', key)
    if mw and (not mz or mw.start() < mz.start()):
        return 'W' + mw.group(1)
    if mz:
        return 'Z' + mz.group(1)
    sup = rec.get('support') or '(none)'
    if any(ch.isdigit() for ch in key) and sup in TAB_SUPPORTS:
        return 'TAB'
    return 'OTHER'


# ===========================================================================
# r553 v2 instruments: the 21 r537 slot-validated moves (verbatim list)
# ===========================================================================
MOVES_SLOT = {
    "NI", "TE", "KI", "O", "DI", "RE", "TI", "E", "SU", "SE", "*904", "SA",
    "*131B", "*312", "*316", "PU", "*318", "*322", "*326", "*560", "TA2",
}

# r462 Section E pericope slot-filler VARIANTS not already in R490's
# FUNCTION_CULT_REGISTER / READ_CULT_VALUE sets (normalized forms).  Counted
# as structure ONLY on Z-series records (the r462 register firewall).
# Fragment folds (JA-SA + SA-RA-ME etc.) are deliberately NOT included:
# crediting damage fragments as structure would inflate F3.
R462_EXTRA = {
    "A-TA-I-*301-WA-E", "JA-TA-I-*301-U-JA",                       # S1 head
    "A-DI-KI-TE-TE", "I-DA-A", "JA-DI-KI-TE-TE-*307-PU2-RE",       # S2 topo
    "JA-DI-KI-TE-TE-DU-PU2-RE",
    "JA-SA-SA-RA-MA", "A-SA-SA-RA",                                # S3 deity
    "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI", "SE-KA-NA-SI",         # S4 unaka
    "U-NA-RU-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI", "U-NA-KA-NA-SI-OLE",
    "U-NA-KA",
    "I-PI",                                                        # S5 ipina
    "SI-RU",                                                       # S6 siru
}

REGS = ["ADMIN", "SEALING", "LIBATION", "OTHER"]
REG_IX = {r: i for i, r in enumerate(REGS)}


def register_of(klass: str) -> str:
    if klass == "TAB":
        return "ADMIN"
    if klass.startswith("W"):
        return "SEALING"
    if klass == "Za":
        return "LIBATION"
    return "OTHER"


def site_grp(site: str) -> str:
    return {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",
            "Phaistos": "PH"}.get(site, "REST")


# ===========================================================================
# corpus load + record table
# ===========================================================================
DATA = R490.load()

KLASS, REG, CLUST, SITE, SUP = {}, {}, {}, {}, {}
N_STRICT = 0
for rid, rec in DATA.items():
    k = parse_id(rid)
    if k is not None:
        N_STRICT += 1
    else:
        k = fallback_class(rid, rec)
    KLASS[rid] = k
    REG[rid] = register_of(k)
    CLUST[rid] = re.sub(r'(?<=\d)[a-f]$', '', rid)
    SITE[rid] = (rec.get("site") or "").strip() or "(none)"
    SUP[rid] = rec.get("support") or "(none)"

ALL_CLUSTERS = sorted({CLUST[r] for r in DATA})
CL_IX = {c: i for i, c in enumerate(ALL_CLUSTERS)}


# ===========================================================================
# stream builder
# ===========================================================================
def build(newline_breaks=True, numerals_as_tokens=False):
    """Walk every record; return the flat slot stream + segments.

    Returns dict with:
      types   : list[str]  normalized type per slot
      rid     : list[str]  record per slot
      isnum   : list[bool] slot is a numeral (only when numerals_as_tokens)
      segs    : list[(lo,hi,cl_ix,reg_ix)]  maximal adjacency runs (len>=1)
      numcnt  : Counter reg -> numeral tokens (D1-surviving, excluded slots)
      drop_lex/drop_num : damaged-token exclusion counts (r547 D1)
      rec_slots : rid -> list of slot ids (lexical only)
    """
    types, srid, isnum = [], [], []
    segs = []
    numcnt = Counter()
    drop_lex = drop_num = 0
    rec_slots = defaultdict(list)
    for rid, rec in DATA.items():
        tw = rec.get("transliteratedWords") or []
        cl = CL_IX[CLUST[rid]]
        rg = REG_IX[REG[rid]]
        cur_lo = None

        def flush():
            nonlocal cur_lo
            if cur_lo is not None:
                segs.append((cur_lo, len(types), cl, rg))
                cur_lo = None

        for t in tw:
            if not isinstance(t, str):
                flush()
                continue
            if R490.is_structural(t):
                s = t.strip()
                if s in TRANSPARENT_SEP:
                    continue                       # transparent divider
                if (not newline_breaks) and "\n" in t:
                    continue                       # sensitivity variant
                flush()
                continue
            if dmg_cats_tw(t):
                if R490.is_numeral(t):
                    drop_num += 1
                else:
                    drop_lex += 1
                flush()                            # a lacuna breaks adjacency
                continue
            if R490.is_numeral(t):
                numcnt[REG[rid]] += 1
                if numerals_as_tokens:
                    if cur_lo is None:
                        cur_lo = len(types)
                    types.append(R490.norm(t))
                    srid.append(rid)
                    isnum.append(True)
                else:
                    flush()                        # numerals break adjacency
                continue
            # lexical token
            if cur_lo is None:
                cur_lo = len(types)
            nt = R490.norm(t)
            types.append(nt)
            srid.append(rid)
            isnum.append(False)
            rec_slots[rid].append(len(types) - 1)
        flush()
    return dict(types=types, rid=srid, isnum=isnum, segs=segs,
                numcnt=numcnt, drop_lex=drop_lex, drop_num=drop_num,
                rec_slots=rec_slots)


# ===========================================================================
# n-gram census  (support counted over distinct physical-document clusters)
# ===========================================================================
MULTI = -1


def census(values, segs2):
    """values: list of int type-ids; segs2: segments with len>=2.
    Returns (sup, occs): sup[ng] = single cluster ix or MULTI;
    occs = list of (ng, lo, hi)."""
    sup = {}
    occs = []
    ap = occs.append
    g = sup.get
    for lo, hi, cl, rg in segs2:
        for n in range(2, hi - lo + 1):
            for i in range(lo, hi - n + 1):
                ng = tuple(values[i:i + n])
                ap((ng, i, i + n))
                p = g(ng, -2)
                if p == -2:
                    sup[ng] = cl
                elif p != cl and p != MULTI:
                    sup[ng] = MULTI
    return sup, occs


def cover_counts(values, segs2, regslot, nreg, nslots):
    """One-shot F1 token coverage per register for a value assignment."""
    sup, occs = census(values, segs2)
    cov = bytearray(nslots)
    cnt = [0] * nreg
    for ng, lo, hi in occs:
        if sup[ng] == MULTI:
            for j in range(lo, hi):
                if not cov[j]:
                    cov[j] = 1
                    cnt[regslot[j]] += 1
    return cnt, cov


def pctl(sorted_vals, q):
    if not sorted_vals:
        return float("nan")
    return sorted_vals[int(q * (len(sorted_vals) - 1))]


def ci(vals):
    s = sorted(vals)
    return pctl(s, 0.025), pctl(s, 0.975)


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def med_iqr(vals):
    s = sorted(vals)
    if not s:
        return float("nan"), float("nan"), float("nan")
    return pctl(s, 0.25), pctl(s, 0.5), pctl(s, 0.75)


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    buf = io.StringIO()

    def w(s=""):
        buf.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78
    CHECKS = []

    def check(name, ok, detail=""):
        CHECKS.append((name, ok, detail))

    # ----------------------------------------------------------------------
    # build primary stream + anchors
    # ----------------------------------------------------------------------
    P = build(newline_breaks=True, numerals_as_tokens=False)
    TY, RID = P["types"], P["rid"]
    NSLOT = len(TY)
    lexN = NSLOT
    numN = sum(P["numcnt"].values())

    regslot = [REG_IX[REG[r]] for r in RID]
    clslot = [CL_IX[CLUST[r]] for r in RID]
    Zslot = [KLASS[r].startswith("Z") for r in RID]
    siteslot = [site_grp(SITE[r]) for r in RID]

    type_occ = Counter(TY)
    type_docs = Counter()
    for rid, slots in P["rec_slots"].items():
        for t in {TY[i] for i in slots}:
            type_docs[t] += 1

    tier_raw, reason_of, tier_v2 = {}, {}, {}
    for t in type_occ:
        tr, rs = R490.type_tier(t, type_occ[t], type_docs[t])
        tier_raw[t] = tr
        reason_of[t] = rs
        tier_v2[t] = "FUNCTION" if (tr == "OPAQUE" and t in MOVES_SLOT) else tr

    tk = Counter()
    for t, c in type_occ.items():
        tk[tier_v2[t]] += c
    tt = Counter(tier_v2.values())

    # registers census
    reg_rec = Counter(REG[r] for r in DATA)
    reg_lex = Counter()
    for i in range(NSLOT):
        reg_lex[REGS[regslot[i]]] += 1

    n_admin_recs = sum(1 for r in DATA
                       if KLASS[r] == "TAB" or KLASS[r].startswith("W"))
    tab_sv = sum(1 for r in DATA
                 if KLASS[r] == "TAB" and SUP[r] == "Stone vessel")

    check("records 1721", len(DATA) == 1721, "got %d" % len(DATA))
    check("r543 gate: strict-parse 1698 / ADMIN-instr 1515 / TABxSV 44 (ZA gate)",
          N_STRICT == 1698 and n_admin_recs == 1515 and tab_sv == 44,
          "got %d/%d/%d" % (N_STRICT, n_admin_recs, tab_sv))
    check("clusters 1606", len(ALL_CLUSTERS) == 1606,
          "got %d" % len(ALL_CLUSTERS))
    check("D1 lexical tokens 3591 / types 1237 / numerals 1675",
          lexN == 3591 and len(type_occ) == 1237 and numN == 1675,
          "got %d/%d/%d" % (lexN, len(type_occ), numN))
    check("r547 D1 drops: 19 lexical + 30 numeral damaged tokens",
          P["drop_lex"] == 19 and P["drop_num"] == 30,
          "got %d/%d" % (P["drop_lex"], P["drop_num"]))
    check("r553 v2 token line 570/1893/1128 (slot granularity, D1)",
          tk["READ"] == 570 and tk["FUNCTION"] == 1893 and tk["OPAQUE"] == 1128,
          "got %d/%d/%d" % (tk["READ"], tk["FUNCTION"], tk["OPAQUE"]))
    check("r553 v2 type line 81/904/252",
          tt["READ"] == 81 and tt["FUNCTION"] == 904 and tt["OPAQUE"] == 252,
          "got %d/%d/%d" % (tt["READ"], tt["FUNCTION"], tt["OPAQUE"]))
    check("register census ADMIN 459rec/2155lex, SEALING 1056/1064, "
          "LIBATION 59/158, OTHER 147/214",
          reg_rec["ADMIN"] == 459 and reg_lex["ADMIN"] == 2155
          and reg_rec["SEALING"] == 1056 and reg_lex["SEALING"] == 1064
          and reg_rec["LIBATION"] == 59 and reg_lex["LIBATION"] == 158
          and reg_rec["OTHER"] == 147 and reg_lex["OTHER"] == 214,
          "got %s rec / %s lex" % (dict(reg_rec), dict(reg_lex)))
    floor_tok = sum(c for t, c in type_occ.items()
                    if tier_v2[t] == "OPAQUE" and c < 3)
    reach_tok = sum(c for t, c in type_occ.items()
                    if tier_v2[t] == "OPAQUE" and c >= 3)
    check("r553 opacity split: floor(occ<3) 233 tok + reachable(occ>=3) 895 tok",
          floor_tok == 233 and reach_tok == 895,
          "got %d/%d" % (floor_tok, reach_tok))

    # ----------------------------------------------------------------------
    # F-measure statuses (observed)
    # ----------------------------------------------------------------------
    STRUCT_ANY = ("chancery control-word", "commodity/object logogram",
                  "bare commodity logogram", "chancery operator",
                  "*NNN count-unit", "*NNN-VS", "logogram slot",
                  "commodity slot")
    STRUCT_CULT = ("cult divine-title", "cult-register formula")

    def is_struct(t, isZ):
        rs = reason_of[t]
        if rs.startswith(STRUCT_ANY):
            return True
        if isZ and (rs.startswith(STRUCT_CULT) or t in R462_EXTRA):
            return True
        return False

    pn_of = {t: reason_of[t].startswith("personal-name")
             for t in type_occ}

    f2 = [1 if type_occ[TY[i]] >= 3 else 0 for i in range(NSLOT)]
    f3 = [1 if is_struct(TY[i], Zslot[i]) else 0 for i in range(NSLOT)]
    f3p = [1 if (f3[i] or TY[i] in MOVES_SLOT) else 0 for i in range(NSLOT)]

    # int-ize types for n-gram speed
    tid = {}
    VAL = []
    for t in TY:
        ix = tid.get(t)
        if ix is None:
            ix = tid[t] = len(tid)
        VAL.append(ix)
    SEGS2 = [s for s in P["segs"] if s[1] - s[0] >= 2]

    sup_obs, occs_obs = census(VAL, SEGS2)
    f1cnt_obs, cov_obs = cover_counts(VAL, SEGS2, regslot, len(REGS), NSLOT)
    f1 = [1 if cov_obs[i] else 0 for i in range(NSLOT)]

    uni = [1 if (f1[i] or f2[i] or f3[i]) else 0 for i in range(NSLOT)]
    res = [0 if uni[i] else 1 for i in range(NSLOT)]
    oo = [1 if (res[i] and tier_v2[TY[i]] == "OPAQUE") else 0
          for i in range(NSLOT)]

    # n-gram inventory stats
    supset = defaultdict(set)
    ng_occ = Counter()
    ng_reg = defaultdict(Counter)
    for ng, lo, hi in occs_obs:
        supset[ng].add(clslot[lo])
        ng_occ[ng] += 1
        ng_reg[ng][REGS[regslot[lo]]] += 1
    repeated = {ng for ng, s in supset.items() if len(s) >= 2}
    inv_tid = {v: k for k, v in tid.items()}

    def ng_str(ng):
        return " ".join(inv_tid[x] for x in ng)

    # per-register/site/support tallies
    def tally(keyslot):
        d = defaultdict(lambda: [0] * 7)   # n,f1,f2,f3,uni,res,oo
        for i in range(NSLOT):
            v = d[keyslot[i]]
            v[0] += 1
            v[1] += f1[i]
            v[2] += f2[i]
            v[3] += f3[i]
            v[4] += uni[i]
            v[5] += res[i]
            v[6] += oo[i]
        return d

    by_reg = tally([REGS[r] for r in regslot])
    by_site = tally(siteslot)
    by_sup = tally([SUP[r] for r in RID])

    # ----------------------------------------------------------------------
    # sensitivity F1 variants
    # ----------------------------------------------------------------------
    def variant_f1(newline_breaks, numerals_as_tokens):
        V = build(newline_breaks=newline_breaks,
                  numerals_as_tokens=numerals_as_tokens)
        vt = V["types"]
        vtid, vval = {}, []
        for t in vt:
            ix = vtid.get(t)
            if ix is None:
                ix = vtid[t] = len(vtid)
            vval.append(ix)
        vregslot = [REG_IX[REG[r]] for r in V["rid"]]
        vclslot = [CL_IX[CLUST[r]] for r in V["rid"]]
        vsegs2 = [s for s in V["segs"] if s[1] - s[0] >= 2]
        cnt, _cov = cover_counts(vval, vsegs2, vregslot, len(REGS), len(vt))
        den = Counter()
        for r in vregslot:
            den[REGS[r]] += 1
        vsup, voccs = census(vval, vsegs2)
        vss = defaultdict(set)
        for ng, lo, hi in voccs:
            vss[ng].add(vclslot[lo])
        n_rep = sum(1 for s in vss.values() if len(s) >= 2)
        return cnt, den, len(vt), n_rep

    f1_nl, den_nl, n_nl, rep_nl = variant_f1(False, False)
    f1_numlit, den_numlit, n_numlit, rep_numlit = variant_f1(True, True)

    # ----------------------------------------------------------------------
    # status-FIXED document bootstrap (primary CIs)
    # ----------------------------------------------------------------------
    rngb = random.Random(SEED * 1000 + 1)
    cells = defaultdict(lambda: defaultdict(lambda: [0] * 7))
    for i in range(NSLOT):
        v = cells[clslot[i]][regslot[i]]
        v[0] += 1
        v[1] += f1[i]
        v[2] += f2[i]
        v[3] += f3[i]
        v[4] += uni[i]
        v[5] += res[i]
        v[6] += oo[i]
    NC = len(ALL_CLUSTERS)
    cell_list = {c: list(d.items()) for c, d in cells.items()}

    # boot[reg][measure] = list of shares ; measures 1..6 of vector
    boot = [[[] for _ in range(7)] for _ in range(len(REGS) + 1)]  # +CORPUS
    diffs = defaultdict(list)
    for _ in range(B_BOOT):
        acc = [[0] * 7 for _ in range(len(REGS))]
        for _k in range(NC):
            c = rngb.randrange(NC)
            for rg, v in cell_list.get(c, ()):
                a = acc[rg]
                for j in range(7):
                    a[j] += v[j]
        tot = [sum(acc[r][j] for r in range(len(REGS))) for j in range(7)]
        for r in range(len(REGS)):
            n = acc[r][0]
            if n:
                for j in range(1, 7):
                    boot[r][j].append(100.0 * acc[r][j] / n)
        if tot[0]:
            for j in range(1, 7):
                boot[len(REGS)][j].append(100.0 * tot[j] / tot[0])
        aA, aS, aL, aO = acc
        if aL[0] and aA[0]:
            diffs["LIB-ADM F1"].append(100.0 * aL[1] / aL[0] - 100.0 * aA[1] / aA[0])
            diffs["LIB-ADM F3"].append(100.0 * aL[3] / aL[0] - 100.0 * aA[3] / aA[0])
            diffs["LIB-ADM UNION"].append(100.0 * aL[4] / aL[0] - 100.0 * aA[4] / aA[0])
        if aS[0] and aA[0]:
            diffs["SEAL-ADM F2"].append(100.0 * aS[2] / aS[0] - 100.0 * aA[2] / aA[0])
            diffs["SEAL-ADM UNION"].append(100.0 * aS[4] / aS[0] - 100.0 * aA[4] / aA[0])
        if aO[0] and aA[0]:
            diffs["OTH-ADM UNION"].append(100.0 * aO[4] / aO[0] - 100.0 * aA[4] / aA[0])
            diffs["OTH-ADM RESIDUE"].append(100.0 * aO[5] / aO[0] - 100.0 * aA[5] / aA[0])

    # ----------------------------------------------------------------------
    # status-RECOMPUTED F1 bootstrap (sensitivity)
    # ----------------------------------------------------------------------
    rngr = random.Random(SEED * 1000 + 2)
    cand_ix = {}
    cand_sup = []
    for ng in repeated:
        cand_ix[ng] = len(cand_sup)
        cand_sup.append(tuple(supset[ng]))
    clocc = defaultdict(list)
    seen_occ = set()
    for ng, lo, hi in occs_obs:
        gid = cand_ix.get(ng)
        if gid is not None:
            key = (gid, lo, hi)
            if key not in seen_occ:
                seen_occ.add(key)
                clocc[clslot[lo]].append((gid, lo, hi))
    cl_slots = defaultdict(list)
    for i in range(NSLOT):
        cl_slots[clslot[i]].append(i)

    reboot = [[] for _ in range(len(REGS) + 1)]
    for _ in range(B_BOOT):
        drawn = [rngr.randrange(NC) for _ in range(NC)]
        mult = Counter(drawn)
        present = set(mult)
        active = bytearray(len(cand_sup))
        for gid, sups in enumerate(cand_sup):
            c = 0
            for s in sups:
                if s in present:
                    c += 1
                    if c >= 2:
                        active[gid] = 1
                        break
        cov = bytearray(NSLOT)
        for cl in present:
            for gid, lo, hi in clocc.get(cl, ()):
                if active[gid]:
                    for j in range(lo, hi):
                        cov[j] = 1
        num = [0] * len(REGS)
        den = [0] * len(REGS)
        for cl, m in mult.items():
            for s in cl_slots.get(cl, ()):
                r = regslot[s]
                den[r] += m
                if cov[s]:
                    num[r] += m
        for r in range(len(REGS)):
            if den[r]:
                reboot[r].append(100.0 * num[r] / den[r])
        td, tn = sum(den), sum(num)
        if td:
            reboot[len(REGS)].append(100.0 * tn / td)

    # ----------------------------------------------------------------------
    # NULLS for F1
    # ----------------------------------------------------------------------
    reg_slots_grp = defaultdict(list)
    for i in range(NSLOT):
        reg_slots_grp[regslot[i]].append(i)
    f1_obs_sh = [pct(f1cnt_obs[r], reg_lex[REGS[r]]) for r in range(len(REGS))]
    f1_obs_corp = pct(sum(f1cnt_obs), lexN)

    def run_null(mode, seed):
        rng = random.Random(seed)
        sums = [0.0] * (len(REGS) + 1)
        sqs = [0.0] * (len(REGS) + 1)
        ge = [0] * (len(REGS) + 1)
        base = VAL
        for _ in range(N_PERM):
            vals = base[:]
            if mode == "corpus":
                rng.shuffle(vals)
            else:
                for grp in reg_slots_grp.values():
                    sub = [vals[i] for i in grp]
                    rng.shuffle(sub)
                    for i, v_ in zip(grp, sub):
                        vals[i] = v_
            cnt, _ = cover_counts(vals, SEGS2, regslot, len(REGS), NSLOT)
            for r in range(len(REGS)):
                sh = pct(cnt[r], reg_lex[REGS[r]])
                sums[r] += sh
                sqs[r] += sh * sh
                if sh >= f1_obs_sh[r] - 1e-12:
                    ge[r] += 1
            shc = pct(sum(cnt), lexN)
            sums[-1] += shc
            sqs[-1] += shc * shc
            if shc >= f1_obs_corp - 1e-12:
                ge[-1] += 1
        out = []
        for r in range(len(REGS) + 1):
            m = sums[r] / N_PERM
            var = max(0.0, sqs[r] / N_PERM - m * m)
            out.append((m, var ** 0.5, (1 + ge[r]) / (N_PERM + 1.0)))
        return out

    nullT = run_null("corpus", SEED * 1000 + 3)
    nullR = run_null("register", SEED * 1000 + 4)

    # ----------------------------------------------------------------------
    # residue analyses
    # ----------------------------------------------------------------------
    relpos = {}
    for rid, slots in P["rec_slots"].items():
        n = len(slots)
        for j, i in enumerate(slots):
            relpos[i] = (j / (n - 1)) if n > 1 else 0.5
    third = [0 if relpos[i] < 1 / 3 else (1 if relpos[i] < 2 / 3 else 2)
             for i in range(NSLOT)]

    pos_all = [0, 0, 0]
    pos_res = [0, 0, 0]
    pos_res_admin = [0, 0, 0]
    pos_all_admin = [0, 0, 0]
    for i in range(NSLOT):
        pos_all[third[i]] += 1
        if res[i]:
            pos_res[third[i]] += 1
        if regslot[i] == REG_IX["ADMIN"]:
            pos_all_admin[third[i]] += 1
            if res[i]:
                pos_res_admin[third[i]] += 1

    res_kind = Counter()
    for i in range(NSLOT):
        if not res[i]:
            continue
        t = TY[i]
        if pn_of[t]:
            res_kind["PN-slot (name-shaped)"] += 1
        elif tier_v2[t] == "OPAQUE":
            res_kind["OPAQUE (open-and-opaque)"] += 1
        elif tier_v2[t] == "READ":
            res_kind["READ (one-off read token)"] += 1
        else:
            res_kind["FUNCTION-other"] += 1
    res_tot = sum(res_kind.values())

    res_site = defaultdict(lambda: [0, 0])
    for i in range(NSLOT):
        res_site[siteslot[i]][0] += 1
        if res[i]:
            res_site[siteslot[i]][1] += 1

    # top documents by NON-NAME open residue
    doc_nn = Counter()
    doc_lex = Counter()
    for i in range(NSLOT):
        doc_lex[RID[i]] += 1
        if res[i] and not pn_of[TY[i]]:
            doc_nn[RID[i]] += 1
    top_docs = doc_nn.most_common(15)

    # per-doc UNION coverage distribution (docs >= 5 lexical tokens)
    doc_uni = defaultdict(list)
    for rid, slots in P["rec_slots"].items():
        if len(slots) >= 5:
            sh = 100.0 * sum(uni[i] for i in slots) / len(slots)
            doc_uni[REG[rid]].append(sh)

    # capstone
    n_f1 = sum(f1)
    n_f2 = sum(f2)
    n_f3 = sum(f3)
    n_uni = sum(uni)
    n_res = sum(res)
    n_oo = sum(oo)
    n_pnres = res_kind["PN-slot (name-shaped)"]
    n_nnres = n_res - n_pnres
    allN = lexN + numN
    floor_f1cov = sum(1 for i in range(NSLOT)
                      if tier_v2[TY[i]] == "OPAQUE" and type_occ[TY[i]] < 3
                      and f1[i])

    # ======================================================================
    # REPORT
    # ======================================================================
    w(BAR)
    w("R559 -- THE FORMULAICITY INDEX")
    w("       how much of each register is FORMULA (repeated n-grams /")
    w("       repeated types / known structures), how much is OPEN text,")
    w("       and the OPEN-AND-OPAQUE capstone residue")
    w(BAR)
    w("")
    w("Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
      "  (%d records)" % len(DATA))
    w("Seed=%d; bootstraps B=%d (document-clustered, %d physical documents);"
      % (SEED, B_BOOT, NC))
    w("permutation nulls N=%d; percentile 95%% CIs." % N_PERM)
    w("")
    w("NEW in r559: no prior round computed register-level formulaicity")
    w("(F1/F2/F3), the open-text residue census, or the open-and-opaque")
    w("share.  r462/r478 measured template RIGIDITY (order consistency C);")
    w("r531/r497 measured the lexicon's two populations; r553 measured")
    w("READ/FUNCTION/OPAQUE coverage.  This round measures how much of the")
    w("RUNNING TEXT is pre-composed material at all -- the complementary")
    w("register-level statistic -- and crosses it with the v2 tiers.")
    w("")
    w("FIREWALL: corpus/register-structure claims only.  No new reading,")
    w("no affiliation claim.  R464 numeral guard active; r547 D1 damage")
    w("rule active (damaged tokens EXCLUDED: %d lexical + %d numeral"
      % (P["drop_lex"], P["drop_num"]))
    w("occurrences dropped corpus-wide; '[?]' uncertainty marks kept).")
    w("ZA ID-series gate active: the 44 mistagged ZA stone-vessel records")
    w("parse as TAB-series and sit in the ADMIN register throughout.")
    w("")
    w(BAR)
    w("0.  DEFINITIONS  (all choices stated; sensitivity variants in Sec. 3c)")
    w(SUB)
    w("")
    w("  Token universe (primary) = D1-surviving LEXICAL tokens = the r553")
    w("  v2 denominator (N=%d; numerals N=%d are the QUANTITY share," % (lexN, numN))
    w("  excluded from lexical denominators; all-content basis = %d)." % allN)
    w("  Segment = maximal run of lexical tokens within one record, broken")
    w("  by '\\n' line breaks, paragraph rules, lacunae/damaged tokens and")
    w("  numerals; the Aegean word-divider code points are TRANSPARENT.")
    w("")
    w("  F1 (repeated n-grams)   = share of tokens inside >=1 contiguous")
    w("      n-gram (n>=2, exact normalized-type sequence) attested in >=2")
    w("      distinct PHYSICAL documents (faces merged; document-EXTERNAL")
    w("      repetition only -- within-document echo does NOT count).")
    w("  F2 (repeated types)     = share of tokens with corpus frequency")
    w("      >=3 (the r537/r553 occ>=3 floor convention).")
    w("  F3 (known structures)   = share of tokens that are r477 chancery")
    w("      operators, r478 closed template slots (commodity logograms,")
    w("      *NNN count-units/classifiers, *NNN-VS object-class, commodity-")
    w("      slot words; numerals = NUM slot in the all-content basis), or")
    w("      r462 pericope slot fillers (Z-series records only -- the r462")
    w("      register firewall).  The open PN-slot fillers are deliberately")
    w("      NOT structure: the slot is known, the filler is open text.")
    w("  UNION = F1|F2|F3.   OPEN RESIDUE = tokens in none of the three")
    w("      (no repeated n-gram, frequency <3, no known structure).")
    w("")
    w("  Registers (r543 ID-series gate): ADMIN=TAB-series; SEALING=W-;")
    w("  LIBATION=Za-series; OTHER=remaining Z-series + series-less.")
    w("")

    w(BAR)
    w("1.  INSTRUMENT ANCHORS (stop-the-line gate)")
    w(SUB)
    w("")
    nfail = 0
    for name, ok, detail in CHECKS:
        w("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           "" if ok else "   <<< " + detail))
        if not ok:
            nfail += 1
    w("")
    if nfail:
        w("  *** STOP-THE-LINE: %d anchor(s) FAILED -- results below are NOT" % nfail)
        w("  *** citable until the discrepancy is resolved.")
    else:
        w("  ALL %d ANCHORS PASS: the universe, damage drops, ZA gate," % len(CHECKS))
        w("  register census, v2 tier line and opacity floor reproduce the")
        w("  r543/r547/r553 published figures exactly.")
    w("")

    # audit examples
    w("  Audit example segmentations (lexical segments; '|' = adjacency")
    w("  break by line/rule/lacuna/numeral; dividers transparent):")
    for ex in ("IOZa2", "HT13", "HTWa1006"):
        if ex not in P["rec_slots"] and ex not in DATA:
            continue
        segs_ex = [s for s in P["segs"]
                   if s[1] > s[0] and RID[s[0]] == ex]
        parts = [" ".join(TY[i] for i in range(lo, hi))
                 for lo, hi, _c, _r in segs_ex]
        w("    %-9s %s" % (ex, "  |  ".join(parts) if parts else "(no lexical tokens)"))
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("2.  THE REPEATED-MATERIAL INVENTORY (observed)")
    w(SUB)
    w("")
    w("  segments (len>=2): %d   n-gram occurrences: %d   distinct n-grams: %d"
      % (len(SEGS2), len(occs_obs), len(supset)))
    n_xreg = sum(1 for ng in repeated if len(ng_reg[ng]) >= 2)
    w("  REPEATED n-grams (>=2 physical documents): %d   (cross-register: %d)"
      % (len(repeated), n_xreg))
    w("")
    w("  Top repeated n-grams by document support (docs | occ | register):")
    top_ng = sorted(repeated, key=lambda g: (-len(supset[g]), -ng_occ[g]))
    for ng in top_ng[:14]:
        regs = ",".join("%s:%d" % (k[:4], v)
                        for k, v in ng_reg[ng].most_common())
        w("    %2d docs %3d occ  [%s]  %s"
          % (len(supset[ng]), ng_occ[ng], regs, ng_str(ng)))
    w("")
    for rname in REGS:
        rng_top = [g for g in top_ng if ng_reg[g].get(rname)]
        if not rng_top:
            w("  %s: no repeated n-grams." % rname)
            continue
        w("  %s top repeated n-grams:" % rname)
        for ng in rng_top[:5]:
            w("    %2d docs %3d occ  %s" % (len(supset[ng]), ng_occ[ng],
                                            ng_str(ng)))
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("3.  THE FORMULAICITY TABLE  (per register; document-bootstrap CIs)")
    w(SUB)
    w("")
    w("  3a. PRIMARY (lexical tokens, D1; status-fixed bootstrap B=%d):" % B_BOOT)
    w("")
    hdr = ("  register   lexN | " +
           "F1 ngram [95%CI]      F2 type>=3 [95%CI]    F3 structure [95%CI]")
    w(hdr)
    w("  " + SUB[:74])
    rows = REGS + ["CORPUS"]
    for r, name in enumerate(rows):
        if name == "CORPUS":
            n = lexN
            v = [lexN, n_f1, n_f2, n_f3, n_uni, n_res, n_oo]
        else:
            v = by_reg[name]
            n = v[0]
        b = boot[r]
        c1 = ci(b[1]) if b[1] else (float("nan"),) * 2
        c2 = ci(b[2]) if b[2] else (float("nan"),) * 2
        c3 = ci(b[3]) if b[3] else (float("nan"),) * 2
        w("  %-9s %5d | %5.1f [%4.1f,%4.1f]     %5.1f [%4.1f,%4.1f]     %5.1f [%4.1f,%4.1f]"
          % (name, n, pct(v[1], n), c1[0], c1[1],
             pct(v[2], n), c2[0], c2[1], pct(v[3], n), c3[0], c3[1]))
    w("")
    w("  register   lexN | UNION F1|F2|F3 [CI]    OPEN residue [CI]     open&opaque [CI]")
    w("  " + SUB[:74])
    for r, name in enumerate(rows):
        if name == "CORPUS":
            n = lexN
            v = [lexN, n_f1, n_f2, n_f3, n_uni, n_res, n_oo]
        else:
            v = by_reg[name]
            n = v[0]
        b = boot[r]
        c4 = ci(b[4]) if b[4] else (float("nan"),) * 2
        c5 = ci(b[5]) if b[5] else (float("nan"),) * 2
        c6 = ci(b[6]) if b[6] else (float("nan"),) * 2
        w("  %-9s %5d | %5.1f [%4.1f,%4.1f]     %5.1f [%4.1f,%4.1f]     %5.1f [%4.1f,%4.1f]"
          % (name, n, pct(v[4], n), c4[0], c4[1],
             pct(v[5], n), c5[0], c5[1], pct(v[6], n), c6[0], c6[1]))
    w("")
    w("  Reading: F2 and F3 are CENSUS measures (which words / which closed")
    w("  slots); F1 is the only COLLOCATIONAL measure (which sequences) --")
    w("  its null calibration is Section 4.  CI honesty: status-fixed")
    w("  bootstrap = composition uncertainty given the observed corpus-wide")
    w("  statuses; the status-recomputed F1 sensitivity is in 3c.")
    w("")
    w("  3b. ALL-CONTENT basis (lexical + numerals; numerals = NUM slot of")
    w("      the r478 template -> structure; they join F3 and UNION):")
    w("")
    w("  register   allN  numerals | F1     F2     F3+NUM   UNION   residue")
    w("  " + SUB[:74])
    for name in REGS + ["CORPUS"]:
        if name == "CORPUS":
            v = [lexN, n_f1, n_f2, n_f3, n_uni, n_res, n_oo]
            nm = numN
        else:
            v = by_reg[name]
            nm = P["numcnt"].get(name, 0)
        an = v[0] + nm
        w("  %-9s %5d %8d | %5.1f  %5.1f  %6.1f  %6.1f  %7.1f"
          % (name, an, nm, pct(v[1], an), pct(v[2], an),
             pct(v[3] + nm, an), pct(v[4] + nm, an), pct(v[5], an)))
    w("")
    w("  3c. SENSITIVITY VARIANTS:")
    w("")
    w("  F1 newline-TRANSPARENT (n-grams may span line breaks; lexN same;")
    w("    %d repeated n-grams vs %d primary):" % (rep_nl, len(repeated)))
    w("    " + "  ".join("%s %.1f%%" % (nm, pct(f1_nl[REG_IX[nm]], den_nl[nm]))
                         for nm in REGS)
      + "  CORPUS %.1f%%" % pct(sum(f1_nl), n_nl))
    w("  F1 numerals-as-LITERAL-tokens (exact numeral must repeat; basis=")
    w("    lex+num %d; %d repeated n-grams):" % (n_numlit, rep_numlit))
    w("    " + "  ".join("%s %.1f%%" % (nm, pct(f1_numlit[REG_IX[nm]],
                                                den_numlit[nm]))
                         for nm in REGS)
      + "  CORPUS %.1f%%" % pct(sum(f1_numlit), n_numlit))
    f3p_reg = defaultdict(lambda: [0, 0])
    for i in range(NSLOT):
        f3p_reg[REGS[regslot[i]]][0] += 1
        f3p_reg[REGS[regslot[i]]][1] += f3p[i]
    w("  F3+ (adds the 21 r537 slot-validated types -- the hedged extension):")
    w("    " + "  ".join("%s %.1f%%" % (nm, pct(f3p_reg[nm][1], f3p_reg[nm][0]))
                         for nm in REGS)
      + "  CORPUS %.1f%%" % pct(sum(v[1] for v in f3p_reg.values()), lexN))
    w("  F1 status-RECOMPUTED bootstrap (repetition re-evaluated per")
    w("  resample; distinct-original-document support; 95% CI):")
    for r, name in enumerate(REGS + ["CORPUS"]):
        b = sorted(reboot[r])
        if b:
            w("    %-9s obs %5.1f%%  CI [%4.1f, %4.1f]"
              % (name, f1_obs_sh[r] if name != "CORPUS" else f1_obs_corp,
                 pctl(b, 0.025), pctl(b, 0.975)))
    w("")
    w("  3d. BY SITE (lexical basis, observed shares):")
    w("  site   lexN |   F1     F2     F3   UNION  residue")
    w("  " + SUB[:52])
    for s in ("HT", "KH", "ZA", "PH", "REST"):
        v = by_site[s]
        n = v[0]
        w("  %-5s %5d | %5.1f  %5.1f  %5.1f  %5.1f  %6.1f"
          % (s, n, pct(v[1], n), pct(v[2], n), pct(v[3], n),
             pct(v[4], n), pct(v[5], n)))
    w("")
    w("  3e. BY SUPPORT (top by lexN; observed shares):")
    w("  support                        lexN |   F1     F2     F3   UNION  residue")
    w("  " + SUB[:74])
    for s, v in sorted(by_sup.items(), key=lambda kv: -kv[1][0])[:8]:
        n = v[0]
        w("  %-28s %6d | %5.1f  %5.1f  %5.1f  %5.1f  %6.1f"
          % (s[:28], n, pct(v[1], n), pct(v[2], n), pct(v[3], n),
             pct(v[4], n), pct(v[5], n)))
    w("")
    w("  3f. PER-DOCUMENT distribution of UNION coverage (docs with >=5")
    w("      lexical tokens; median [IQR] across documents):")
    for name in REGS:
        if doc_uni[name]:
            q1, q2, q3 = med_iqr(doc_uni[name])
            w("    %-9s %4d docs   median %5.1f%%   IQR [%5.1f, %5.1f]"
              % (name, len(doc_uni[name]), q2, q1, q3))
        else:
            w("    %-9s (no docs with >=5 lexical tokens)" % name)
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("4.  NULL CALIBRATION OF F1  (formulaicity must beat its null)")
    w(SUB)
    w("")
    w("  NULL-CORPUS: lexical token values shuffled across ALL lexical slots")
    w("  (document lengths + segment skeletons preserved; register lexicons")
    w("  mixed).  NULL-REGISTER: shuffle restricted WITHIN register (each")
    w("  register keeps its own token mix -- the sharper null; F2/F3 are")
    w("  exactly invariant under it, by construction: the per-register token")
    w("  MULTISET is unchanged).  N=%d shuffles each; one-sided p." % N_PERM)
    w("")
    w("  register    F1 obs | null-REGISTER mean+-sd   excess      p    | null-CORPUS mean+-sd    excess      p")
    w("  " + SUB[:74])
    for r, name in enumerate(REGS + ["CORPUS"]):
        obs = f1_obs_sh[r] if name != "CORPUS" else f1_obs_corp
        mR, sR, pR = nullR[r]
        mT, sT, pT = nullT[r]
        w("  %-9s %6.1f%% | %6.1f +- %4.1f      %+6.1f  %7.4f | %6.1f +- %4.1f      %+6.1f  %7.4f"
          % (name, obs, mR, sR, obs - mR, pR, mT, sT, obs - mT, pT))
    w("")
    w("  Reading: the EXCESS over the WITHIN-REGISTER null is the real")
    w("  collocational formula content (the null is what each register's")
    w("  own token mix + document lengths would manufacture by chance).")
    w("  ADMIN (%+.1f pts, p=%.4f) and LIBATION (%+.1f pts, p=%.4f) beat it;"
      % (f1_obs_sh[0] - nullR[0][0], nullR[0][2],
         f1_obs_sh[2] - nullR[2][0], nullR[2][2]))
    w("  SEALING sits AT its null (%+.1f pts, p=%.2f): tag repetition is"
      % (f1_obs_sh[1] - nullR[1][0], nullR[1][2]))
    w("  TYPE-level, not sequence-level; OTHER has no repetition at all.")
    w("  The CORPUS-wide null is higher than the within-register null for")
    w("  ADMIN/LIBATION because corpus mixing floods every long segment")
    w("  with the high-frequency single-sign (sealing-tag) types and")
    w("  manufactures chance bigrams -- LIBATION's observed F1 even sits")
    w("  below that null.  The within-register column is the meaningful")
    w("  calibration and is the one cited below.")
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("5.  CROSS-REGISTER GAPS  (bootstrap difference CIs, B=%d)" % B_BOOT)
    w(SUB)
    w("")
    for k in ("LIB-ADM F1", "LIB-ADM F3", "LIB-ADM UNION", "SEAL-ADM F2",
              "SEAL-ADM UNION", "OTH-ADM UNION", "OTH-ADM RESIDUE"):
        d = diffs[k]
        if not d:
            continue
        lo, hi = ci(d)
        mean = sum(d) / len(d)
        verdict = "EXCLUDES 0" if (lo > 0 or hi < 0) else "includes 0 (NULL)"
        w("  %-16s d = %+6.1f pts   95%% CI [%+6.1f, %+6.1f]   %s"
          % (k, mean, lo, hi, verdict))
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("6.  THE OPEN-TEXT RESIDUE  (no repeated n-gram, freq<3, no structure)")
    w(SUB)
    w("")
    w("  Open residue: %d tokens = %.1f%% of lexical tokens (%.1f%% of all"
      % (n_res, pct(n_res, lexN), pct(n_res, allN)))
    w("  content tokens incl. numerals).")
    w("")
    w("  6a. WHAT the residue is (token counts):")
    for k, v in res_kind.most_common():
        w("    %-28s %5d  (%.1f%% of residue)" % (k, v, pct(v, res_tot)))
    w("    -> PN-slot share %.1f%%: the open text is mostly the expected"
      % pct(n_pnres, res_tot))
    w("       onomasticon; the NON-NAME open residue is %d tokens (%.1f%%"
      % (n_nnres, pct(n_nnres, lexN)))
    w("       of lexical tokens).")
    w("")
    w("  6b. WHERE it lives -- by register (share of register that is open):")
    for name in REGS:
        v = by_reg[name]
        w("    %-9s residue %4d/%4d = %5.1f%%   (share of all residue: %.1f%%)"
          % (name, v[5], v[0], pct(v[5], v[0]), pct(v[5], n_res)))
    w("")
    w("      by site:")
    for s in ("HT", "KH", "ZA", "PH", "REST"):
        a, rr = res_site[s][0], res_site[s][1]
        w("    %-5s residue %4d/%4d = %5.1f%%   (share of all residue: %.1f%%)"
          % (s, rr, a, pct(rr, a), pct(rr, n_res)))
    w("")
    w("      by document position (relative token position thirds):")
    w("        third      all-tok   residue   residue-rate")
    lab = ("initial", "medial", "final")
    for j in range(3):
        w("        %-8s %8d %9d %12.1f%%"
          % (lab[j], pos_all[j], pos_res[j], pct(pos_res[j], pos_all[j])))
    w("      ADMIN only:")
    for j in range(3):
        w("        %-8s %8d %9d %12.1f%%"
          % (lab[j], pos_all_admin[j], pos_res_admin[j],
             pct(pos_res_admin[j], pos_all_admin[j])))
    w("")
    w("  6c. The most 'compositional' documents (top by NON-NAME open-")
    w("      residue tokens; * marks the non-name residue tokens):")
    w("      id          reg      site            nn-res/lex  text")
    for rid, c in top_docs:
        slots = P["rec_slots"][rid]
        toks = []
        for i in slots[:14]:
            mark = "*" if (res[i] and not pn_of[TY[i]]) else ""
            toks.append(TY[i] + mark)
        more = " ..." if len(slots) > 14 else ""
        w("      %-11s %-8s %-15s %3d/%-4d  %s%s"
          % (rid, REG[rid], SITE[rid][:15], c, doc_lex[rid],
             " ".join(toks), more))
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("7.  THE COMPOSITION CEILING  (capstone; crosses r553 v2)")
    w(SUB)
    w("")
    w("  Decomposition of EVERYTHING WRITTEN (all %d content tokens, D1):" % allN)
    parts = [
        ("numerals (QUANTITY; NUM slot)", numN),
        ("known structure (F3, lexical)", n_f3),
        ("repeated material beyond F3 (F1|F2 not F3)", n_uni - n_f3),
        ("open residue, PN-slot (onomasticon)", n_pnres),
        ("open residue, READ/FUNCTION-other", n_nnres - n_oo),
        ("open residue, OPAQUE  << the open-and-opaque core", n_oo),
    ]
    tot_chk = 0
    for lbl, v in parts:
        tot_chk += v
        w("    %-46s %5d  %5.1f%%" % (lbl, v, pct(v, allN)))
    w("    %-46s %5d  %5.1f%%" % ("(sum check)", tot_chk, pct(tot_chk, allN)))
    w("")
    w("  THE CAPSTONE NUMBER -- OPEN AND OPAQUE:")
    w("    %d tokens (%d types) are simultaneously OPEN (no repeated n-gram,"
      % (n_oo, len({TY[i] for i in range(NSLOT) if oo[i]})))
    w("    freq<3, no known structure) and OPAQUE (r553 v2 tier).")
    w("    = %.1f%% of lexical tokens   = %.1f%% of everything written."
      % (pct(n_oo, lexN), pct(n_oo, allN)))
    oo_ci = ci(boot[len(REGS)][6]) if boot[len(REGS)][6] else (0, 0)
    w("    document-bootstrap 95%% CI on the lexical share: [%.1f, %.1f]"
      % oo_ci)
    w("")
    w("  Consistency with the r553 forward bound: the v2 opacity floor")
    w("  (OPAQUE types below occ-3) carries %d tokens; of these, %d sit"
      % (floor_tok, floor_f1cov))
    w("  inside repeated n-grams (a verbatim-repeated entry line), leaving")
    w("  %d -- exactly the open-and-opaque set (opaque ^ freq<3 ^ no n-gram"
      % n_oo)
    w("  ^ no slot).")
    w("  The occ>=3 OPAQUE mass (%d tokens -- the KU/KA/SI/RO sealing tags)"
      % reach_tok)
    w("  is REPEATED (F2), i.e. formulaic-but-opaque: reachable in principle")
    w("  by document-class methods (r553's bound), NOT open text.")
    w("")
    w("  -> The flip side: %.1f%% of everything written is formula + names +"
      % (100.0 - pct(n_nnres, allN)))
    w("     numbers (numerals, known structure, repeated material, PN-slot")
    w("     one-offs); the residue where genuinely NEW linguistic content")
    w("     could hide is %.1f%% of the written corpus (%.1f%% if the open"
      % (pct(n_oo, allN), pct(n_nnres, allN)))
    w("     READ/FUNCTION-other one-offs are included).  Together with the")
    w("     r553 bound (max reachable coverage ~94% of lexical tokens),")
    w("     this is the program's composition ceiling: 'reading Linear A'")
    w("     beyond the ledger frame has at most this much corpus to read.")
    w("")

    # ----------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(SUB)
    f1A = pct(by_reg["ADMIN"][1], by_reg["ADMIN"][0])
    f1L = pct(by_reg["LIBATION"][1], by_reg["LIBATION"][0])
    f1S = pct(by_reg["SEALING"][1], by_reg["SEALING"][0])
    uA = pct(by_reg["ADMIN"][4], by_reg["ADMIN"][0])
    uL = pct(by_reg["LIBATION"][4], by_reg["LIBATION"][0])
    uS = pct(by_reg["SEALING"][4], by_reg["SEALING"][0])
    uO = pct(by_reg["OTHER"][4], by_reg["OTHER"][0])
    f1L_nl = pct(f1_nl[REG_IX["LIBATION"]], den_nl["LIBATION"])
    w("")
    w("  Formulaicity (UNION of repeated n-grams / repeated types / known")
    w("  structures) by register: SEALING %.1f%% > ADMIN %.1f%% ~ LIBATION"
      % (uS, uA))
    w("  %.1f%% > OTHER %.1f%% of lexical tokens (SEAL-ADM %+.1f pts and"
      % (uL, uO, sum(diffs["SEAL-ADM UNION"]) / len(diffs["SEAL-ADM UNION"])))
    w("  OTH-ADM %+.1f pts EXCLUDE 0; the LIB-ADM gap does NOT resolve at"
      % (sum(diffs["OTH-ADM UNION"]) / len(diffs["OTH-ADM UNION"])))
    w("  N=158).  The measures separate the registers MECHANISTICALLY:")
    w("  admin formulaicity is SLOT-carried (F3 %.1f%%; %.1f%% once numerals"
      % (pct(by_reg["ADMIN"][3], by_reg["ADMIN"][0]),
         pct(by_reg["ADMIN"][3] + P["numcnt"].get("ADMIN", 0),
             by_reg["ADMIN"][0] + P["numcnt"].get("ADMIN", 0))))
    w("  join the NUM slot); sealing formulaicity is TYPE-carried (F2 %.1f%%:"
      % pct(by_reg["SEALING"][2], by_reg["SEALING"][0]))
    w("  tags repeat, they do not collocate -- sealing F1 sits AT its null);")
    w("  libation is the only register whose COLLOCATIONAL F1 clearly beats")
    w("  its within-register null (%.1f%%, excess %+.1f pts, p=%.3f; %.1f%%"
      % (f1L, f1L - nullR[2][0], nullR[2][2], f1L_nl))
    w("  when n-grams may span line breaks), and its C=1.0 pericope (r462)")
    w("  otherwise surfaces as F3=%.1f%% because realizations are abbreviated"
      % pct(by_reg["LIBATION"][3], by_reg["LIBATION"][0]))
    w("  and variant-filled, not verbatim-repeated.  ADMIN's F1 excess")
    w("  (%+.1f pts, p=%.4f) is the SA-RA2+commodity / TE+commodity frame."
      % (f1A - nullR[0][0], nullR[0][2]))
    w("  The open residue (%.1f%% of lexical tokens) is %.1f%% PN-slot"
      % (pct(n_res, lexN), pct(n_pnres, res_tot)))
    w("  one-offs -- the open onomasticon of r497/r531 -- position-diffuse")
    w("  within admin documents (Sec. 6b); the non-name open residue")
    w("  concentrates on a few *NNN-heavy HT/TY/ZA/PH tablets (Sec. 6c).")
    w("  Its OPAQUE core -- the only")
    w("  place genuinely new linguistic content could hide -- is %d tokens"
      % n_oo)
    w("  = %.1f%% of lexical tokens = %.1f%% of everything written, and"
      % (pct(n_oo, lexN), pct(n_oo, allN)))
    w("  %.1f%% of everything written is formula + names + numbers."
      % (100.0 - pct(n_nnres, allN)))
    w("")
    w(BAR)
    w("END OF R559")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    print("written:", OUT)


if __name__ == "__main__":
    main()
