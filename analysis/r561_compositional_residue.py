"""
==============================================================================
R561 -- THE COMPOSITIONAL RESIDUE
        a close structural reading of the open-and-opaque residue: the 228
        tokens (204 types) = 6.3% of lexical tokens = 4.3% of everything
        written that r559 isolated as the only material that is neither
        formula, nor name-slot, nor number, nor already understood.
==============================================================================

WHAT THIS IS.  r559 computed the formulaicity index and localized the
OPEN-AND-OPAQUE residue (open = no repeated n-gram, corpus freq < 3, no
known structure; opaque = r553 v2 OPAQUE tier).  Its non-name superset
(237 open-residue non-name tokens = the 228 OO + 7 READ one-offs + 2
FUNCTION-other) concentrates on a few *NNN-heavy documents (TY2, HT31,
HT97a, ZA6a, ZA15a, PE2, PH3a ...).  This round gives that population the
program's last close reading:
  (a) the residue reproduced EXACTLY from the r559 pipeline (anchor-gated)
      and printed token-by-document -- the reference map;
  (b) a CLOSE READING of the seven flagged documents: full text with line
      structure, every token classified under the v2 rules, genre /
      register / site / damage tier, and the positional role of every
      residue token (entry head? adjunct? header? isolated?);
  (c) a TYPOLOGY of the 204 residue types into structural kinds (bare
      *NNN / *NNN-compounds / single syllabograms / other), crossed with
      the banked-sign inventory (near-misses of r537's validated classes)
      and the register boundary (sealing sole-tags);
  (d) a reachability assessment per type: data-bounded vs context-rich-
      but-unread, connected to the r553 occ>=3 floor and the r537
      calibration bar -- WITHOUT proposing any reading;
  (e) the verdict: how much of the 4.3% is classification edge-dust /
      data-bounded unknowns / genuinely context-rich unread material, and
      the top-10 context-rich unread types as the program's final target
      list (types named, no meanings proposed).

WHAT IS NEW.  r559 defined the residue and printed only its aggregate
kinds and a 15-document teaser; the residue was never close-read as a
population.  r537 attacked the occ>=3 OPAQUE types -- the residue here is
occ<3 BY CONSTRUCTION, exactly the population r537 flagged OUT-OF-REACH;
its morphological/positional typology is computed here for the first
time.  r452/r483 deep-dived recurring multi-sign opaque words (>=2 docs,
mostly name-shaped -> PN anchors), not this tail.  r505 banked the
*4NN-VS vessel CLASS on HT31 but never treated HT31's other sign family.
The per-document close readings, the typology, the data-bounded vs
context-rich split and the final target list are all new.

FIREWALL.  Structural claims only.  No phonetic reading is proposed or
used beyond the standard banked values (R490); the target list names
TYPES and their structural dossiers, never meanings.  No affiliation
claim anywhere.

DEFINITIONAL CHOICES (all restated inline):
  * Pipeline = r559 verbatim: r547 D1 damage rule (damaged tokens
    excluded; '[?]' kept), r543 ID-series register gate (ZA-44 -> ADMIN),
    R464 numeral guard, F1/F2/F3 statuses, OPEN RESIDUE = no F1|F2|F3,
    OO = residue & v2-OPAQUE.  All r559 published figures are anchors.
  * MORPH KINDS over normalized types: STAR1 = single *NNN sign (with or
    without a trailing letter sub-index); SYL1 = single AB syllabogram
    used as a word; CPD-STAR = hyphenated form with >=1 *NNN unit (the
    mixed lexemes); CPD-ODD = hyphenated, no *NNN, but failed the PN
    shape (a non-AB unit); OTHER1 = other single units.
  * BANKED star bases = R490.FUNCTION_STAR (count-units/classifiers)
    + the 8 *NNN of the r537 validated moves, sub-index folded
    (*309B -> *309).  A residue type is a NEAR-MISS of the banked system
    if a unit's folded base is banked (morphological near-miss); it is a
    FREQUENCY near-miss of r537 if occ==2 on 2 documents (one attestation
    short of the occ>=3 / ndocs>=2 candidacy bar).
  * POSITION CLASSES per token (precedence order): SEAL-TAG (sole lexical
    token of a W-series instrument); HEAD+NUM (line-initial lexical,
    numeral follows on the line); HEAD+NUMnl (line-initial, next content
    item -- crossing the line break, no lacuna/damage between -- is a
    numeral); HEADER (line-1-initial, unquantified, multi-line doc);
    HEAD-BARE (line-initial, unquantified); ADJ+NUM (non-initial, numeral
    follows); ADJUNCT (non-initial, no numeral).
  * EDGE-DUST (classification edge, not a new unknown): (E1) STAR1 whose
    folded base is banked -- a sub-index/standalone variant of a sign
    whose class is already banked; (E2) types ALL of whose residue tokens
    are sole tags on W-series instruments -- the r464/r556 tag-slot
    system is characterized at document level, and r559 deliberately did
    not count sealing tags as structure (F3), so these are the sealing
    analogue of PN-slot one-offs; (E3) numeral-artifact: every non-
    punctuation char of the type is an Aegean number/fraction glyph (a
    quantity kept lexical only by the strict R464 comma guard; r556
    parsed the one such token as a quantity).  Formula-edge (sign-
    sequence prefix/suffix of a banked multi-sign type) is FLAGGED but
    never counted as edge-dust (fragments-to-formulae would skirt a
    reading).
  * CONTEXT-RICH (non-edge types): >=1 occurrence in a host document
    with >=4 surviving lexical tokens AND inside a structured frame
    (numeral-adjacent strict or loose; OR same-line adjacent to a READ /
    F3-structure token; OR member of a within-document paradigm: >=3
    same-document tokens sharing the type's folded *NNN base, or the
    line is a [sole-head + numeral] entry in a document with >=3 such
    entries).  DATA-BOUNDED = the rest.  V-mate flag: the paradigm
    includes a banked/validated head (e.g. PH3a's *560).
  * The one inferential claim (ADMIN residue tokens occupy the quantified
    entry-head slot beyond chance) gets a within-document permutation
    null, N=2000: OO marks shuffled across each host document's own
    lexical slots (doc counts preserved); one-sided p both directions.

Interpreter: D:/PyEnv/p14/Scripts/python.exe   (stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r561_compositional_residue_results.txt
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

try:
    import r476_document_genre_typology as R476          # noqa: E402
    HAVE_R476 = True
except Exception:
    HAVE_R476 = False

OUT = ANALYSIS + "/r561_compositional_residue_results.txt"
SEED = 561
N_PERM = 2000
DAMAGE = "\U0001076b"

TRANSPARENT_SEP = {"\U00010101", "\U00010100", "\U00010102",
                   "\U0001076d", "\U0001076e", "·", "・"}

CLOSE_DOCS = ["TY2", "HT31", "HT97a", "ZA6a", "ZA15a", "PE2", "PH3a"]

# r559 published per-document NON-NAME open-residue counts (Section 6c).
R559_DOC_NN = {
    "TY2": (10, 14), "HT31": (5, 11), "HT97a": (3, 15), "HT98a": (3, 7),
    "HT115a": (3, 12), "HT119": (3, 10), "PE2": (3, 6), "PH3a": (3, 7),
    "ZA6a": (3, 12), "ZA15a": (3, 11), "HT8b": (2, 6), "HT23a": (2, 15),
    "HT26a": (2, 5), "HT26b": (2, 7), "HT27a": (2, 16),
}

# ===========================================================================
# r547 DAMAGE RULE D1 (verbatim from r547/r553/r559)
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
# r543 ID-SERIES GATE (verbatim from r543/r553/r559) -- implements ZA gate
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
# r553/r559 instruments: the 21 r537 slot-validated moves; r462 extras
# ===========================================================================
MOVES_SLOT = {
    "NI", "TE", "KI", "O", "DI", "RE", "TI", "E", "SU", "SE", "*904", "SA",
    "*131B", "*312", "*316", "PU", "*318", "*322", "*326", "*560", "TA2",
}
R462_EXTRA = {
    "A-TA-I-*301-WA-E", "JA-TA-I-*301-U-JA",
    "A-DI-KI-TE-TE", "I-DA-A", "JA-DI-KI-TE-TE-*307-PU2-RE",
    "JA-DI-KI-TE-TE-DU-PU2-RE",
    "JA-SA-SA-RA-MA", "A-SA-SA-RA",
    "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI", "SE-KA-NA-SI",
    "U-NA-RU-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI", "U-NA-KA-NA-SI-OLE",
    "U-NA-KA",
    "I-PI",
    "SI-RU",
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

# the ZA-44 gated records (TAB-series, support mistagged 'Stone vessel')
ZA44 = {r for r in DATA
        if KLASS[r] == "TAB" and SUP[r] == "Stone vessel"
        and SITE[r] == "Zakros"}


# ===========================================================================
# stream builder (verbatim from r559)
# ===========================================================================
def build(newline_breaks=True, numerals_as_tokens=False):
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
                    continue
                if (not newline_breaks) and "\n" in t:
                    continue
                flush()
                continue
            if dmg_cats_tw(t):
                if R490.is_numeral(t):
                    drop_num += 1
                else:
                    drop_lex += 1
                flush()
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
                    flush()
                continue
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
# n-gram census (verbatim from r559)
# ===========================================================================
MULTI = -1


def census(values, segs2):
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


def pct(a, b):
    return 100.0 * a / b if b else 0.0


# ===========================================================================
# raw walk (line structure + adjacency; this round's addition)
# ===========================================================================
def raw_walk(rid, rec):
    """Items: (kind, raw, norm, line, d2); kind in LEX NUM DMG-LEX DMG-NUM
    DIV NL RULE LACR (standalone lacuna rule)."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    items = []
    line = 1
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        d2 = (aligned and isinstance(wd[i], str) and DAMAGE in wd[i])
        if R490.is_structural(t):
            s = t.strip()
            if s in TRANSPARENT_SEP:
                items.append(["DIV", t, s, line, False])
            elif "\n" in t:
                items.append(["NL", t, "\\n", line, False])
                line += t.count("\n")
            elif s and all(c == DAMAGE for c in s):
                items.append(["LACR", t, "[lacuna]", line, True])
            else:
                items.append(["RULE", t, s or "(rule)", line, False])
            continue
        if dmg_cats_tw(t):
            kind = "DMG-NUM" if R490.is_numeral(t) else "DMG-LEX"
            items.append([kind, t, R490.norm(t), line, True])
            continue
        if R490.is_numeral(t):
            items.append(["NUM", t, R490.norm(t), line, d2])
        else:
            items.append(["LEX", t, R490.norm(t), line, d2])
    return items


CONTENT = {"LEX", "NUM", "DMG-LEX", "DMG-NUM"}
BLOCKERS = {"DMG-LEX", "DMG-NUM", "LACR", "RULE"}

STAR_RE = re.compile(r"^\*(\d+)([A-Z]?)$")


def star_base(u):
    m = STAR_RE.match(u)
    return ("*" + m.group(1)) if m else None


def units_of(t):
    return [u for u in t.split("-") if u]


def fold_base(u):
    b = star_base(u)
    return b if b else u


# banked star bases: R490 FUNCTION_STAR + the 8 r537-validated *NNN, folded
BANKED_STAR_BASES = {fold_base(x) for x in R490.FUNCTION_STAR}
VALID_STAR_BASES = {fold_base(x) for x in MOVES_SLOT if x.startswith("*")}
BANKED_ALL_BASES = BANKED_STAR_BASES | VALID_STAR_BASES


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
    # r559 pipeline reproduction
    # ----------------------------------------------------------------------
    P = build()
    TY, RID = P["types"], P["rid"]
    NSLOT = len(TY)
    lexN = NSLOT
    numN = sum(P["numcnt"].values())
    allN = lexN + numN

    regslot = [REG_IX[REG[r]] for r in RID]
    clslot = [CL_IX[CLUST[r]] for r in RID]
    Zslot = [KLASS[r].startswith("Z") for r in RID]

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

    pn_of = {t: reason_of[t].startswith("personal-name") for t in type_occ}

    f2 = [1 if type_occ[TY[i]] >= 3 else 0 for i in range(NSLOT)]
    f3 = [1 if is_struct(TY[i], Zslot[i]) else 0 for i in range(NSLOT)]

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

    supset = defaultdict(set)
    for ng, lo, hi in occs_obs:
        supset[ng].add(clslot[lo])
    repeated = {ng for ng, s in supset.items() if len(s) >= 2}

    uni = [1 if (f1[i] or f2[i] or f3[i]) else 0 for i in range(NSLOT)]
    res = [0 if uni[i] else 1 for i in range(NSLOT)]
    oo = [1 if (res[i] and tier_v2[TY[i]] == "OPAQUE") else 0
          for i in range(NSLOT)]
    nn = [1 if (res[i] and not pn_of[TY[i]]) else 0 for i in range(NSLOT)]

    n_res = sum(res)
    n_oo = sum(oo)
    n_nn = sum(nn)
    oo_types = sorted({TY[i] for i in range(NSLOT) if oo[i]})
    res_kind = Counter()
    for i in range(NSLOT):
        if not res[i]:
            continue
        t = TY[i]
        if pn_of[t]:
            res_kind["PN"] += 1
        elif tier_v2[t] == "OPAQUE":
            res_kind["OO"] += 1
        elif tier_v2[t] == "READ":
            res_kind["READ"] += 1
        else:
            res_kind["FU"] += 1

    doc_nn = Counter()
    doc_oo = Counter()
    doc_lex = Counter()
    for i in range(NSLOT):
        doc_lex[RID[i]] += 1
        if nn[i]:
            doc_nn[RID[i]] += 1
        if oo[i]:
            doc_oo[RID[i]] += 1

    floor_tok = sum(c for t, c in type_occ.items()
                    if tier_v2[t] == "OPAQUE" and c < 3)
    reach_tok = sum(c for t, c in type_occ.items()
                    if tier_v2[t] == "OPAQUE" and c >= 3)
    res_by_reg = Counter()
    oo_by_reg = Counter()
    for i in range(NSLOT):
        if res[i]:
            res_by_reg[REGS[regslot[i]]] += 1
        if oo[i]:
            oo_by_reg[REGS[regslot[i]]] += 1

    # ----------------------------------------------------------------------
    # anchors (stop-the-line)
    # ----------------------------------------------------------------------
    reg_rec = Counter(REG[r] for r in DATA)
    reg_lex = Counter()
    for i in range(NSLOT):
        reg_lex[REGS[regslot[i]]] += 1
    n_admin_recs = sum(1 for r in DATA
                       if KLASS[r] == "TAB" or KLASS[r].startswith("W"))

    check("records 1721", len(DATA) == 1721, "got %d" % len(DATA))
    check("r543 gate: strict 1698 / ADMIN-instr 1515 / ZA44 = 44",
          N_STRICT == 1698 and n_admin_recs == 1515 and len(ZA44) == 44,
          "got %d/%d/%d" % (N_STRICT, n_admin_recs, len(ZA44)))
    check("D1 lexical 3591 / types 1237 / numerals 1675",
          lexN == 3591 and len(type_occ) == 1237 and numN == 1675,
          "got %d/%d/%d" % (lexN, len(type_occ), numN))
    check("r547 D1 drops 19 lex + 30 num",
          P["drop_lex"] == 19 and P["drop_num"] == 30,
          "got %d/%d" % (P["drop_lex"], P["drop_num"]))
    check("r553 v2 token line 570/1893/1128",
          tk["READ"] == 570 and tk["FUNCTION"] == 1893 and tk["OPAQUE"] == 1128,
          "got %d/%d/%d" % (tk["READ"], tk["FUNCTION"], tk["OPAQUE"]))
    check("r553 v2 type line 81/904/252",
          tt["READ"] == 81 and tt["FUNCTION"] == 904 and tt["OPAQUE"] == 252,
          "got %d/%d/%d" % (tt["READ"], tt["FUNCTION"], tt["OPAQUE"]))
    check("register census 459/2155, 1056/1064, 59/158, 147/214",
          reg_rec["ADMIN"] == 459 and reg_lex["ADMIN"] == 2155
          and reg_rec["SEALING"] == 1056 and reg_lex["SEALING"] == 1064
          and reg_rec["LIBATION"] == 59 and reg_lex["LIBATION"] == 158
          and reg_rec["OTHER"] == 147 and reg_lex["OTHER"] == 214,
          "got %s / %s" % (dict(reg_rec), dict(reg_lex)))
    check("r559 repeated n-grams 11", len(repeated) == 11,
          "got %d" % len(repeated))
    check("r559 open residue 938 tokens", n_res == 938, "got %d" % n_res)
    check("r559 residue kinds PN 701 / OO 228 / READ 7 / FU 2",
          res_kind["PN"] == 701 and res_kind["OO"] == 228
          and res_kind["READ"] == 7 and res_kind["FU"] == 2,
          "got %s" % dict(res_kind))
    check("r559 OO = 228 tokens / 204 types; non-name residue 237",
          n_oo == 228 and len(oo_types) == 204 and n_nn == 237,
          "got %d/%d/%d" % (n_oo, len(oo_types), n_nn))
    check("r553 opacity floor split 233 / 895",
          floor_tok == 233 and reach_tok == 895,
          "got %d/%d" % (floor_tok, reach_tok))
    check("r559 residue by register 697/58/60/123",
          res_by_reg["ADMIN"] == 697 and res_by_reg["SEALING"] == 58
          and res_by_reg["LIBATION"] == 60 and res_by_reg["OTHER"] == 123,
          "got %s" % dict(res_by_reg))
    nn_ok = all(doc_nn.get(d, 0) == c and doc_lex.get(d, 0) == n
                for d, (c, n) in R559_DOC_NN.items())
    ge3 = {d for d, c in doc_nn.items() if c >= 3}
    check("r559 Sec.6c doc map reproduced (15 docs; >=3 set is the 10)",
          nn_ok and ge3 == {d for d, (c, _n) in R559_DOC_NN.items() if c >= 3},
          "mismatch in doc map")

    # ----------------------------------------------------------------------
    # raw walks + slot positional table
    # ----------------------------------------------------------------------
    ITEMS = {rid: raw_walk(rid, rec) for rid, rec in DATA.items()}

    # map LEX items -> slot ids; verify identity with rec_slots
    slot_of_item = {}
    map_ok = True
    for rid, items in ITEMS.items():
        k = 0
        slots = P["rec_slots"].get(rid, [])
        for j, it in enumerate(items):
            if it[0] == "LEX":
                if k >= len(slots) or TY[slots[k]] != it[2]:
                    map_ok = False
                else:
                    slot_of_item[(rid, j)] = slots[k]
                k += 1
        if k != len(slots):
            map_ok = False
    check("raw-walk lexical stream == r559 slot stream (every record)",
          map_ok, "raw walk mismatch")

    # per-slot positional features
    s_line = [0] * NSLOT
    s_first = [0] * NSLOT          # first lexical token on its line
    s_solelex = [0] * NSLOT        # only lexical token on its line
    s_numf = [0] * NSLOT           # numeral follows on same line (strict)
    s_numfl = [0] * NSLOT          # numeral is next content item (loose)
    s_numval = [""] * NSLOT        # the following numeral's value
    s_prevlex = [None] * NSLOT     # previous same-line lexical slot
    s_nextlex = [None] * NSLOT     # next same-line lexical slot
    s_d2 = [0] * NSLOT
    doc_nlines = {}
    doc_listlines = Counter()      # doc -> count of [sole-head + NUM] lines
    is_listline_slot = [0] * NSLOT
    doc_base_cnt = defaultdict(Counter)  # doc -> folded star base -> n tokens
    doc_listheads = defaultdict(list)    # doc -> head slots of list lines

    for rid, items in ITEMS.items():
        nl = max((it[3] for it in items), default=1)
        doc_nlines[rid] = nl
        # group content items by line
        bylines = defaultdict(list)
        for j, it in enumerate(items):
            if it[0] in CONTENT or it[0] in ("LACR",):
                bylines[it[3]].append(j)
        for ln, idxs in bylines.items():
            lex_idxs = [j for j in idxs if items[j][0] == "LEX"]
            for pos, j in enumerate(idxs):
                it = items[j]
                if it[0] != "LEX":
                    continue
                s = slot_of_item[(rid, j)]
                s_line[s] = ln
                s_d2[s] = 1 if it[4] else 0
                if lex_idxs and j == lex_idxs[0] and idxs[0] == j:
                    s_first[s] = 1
                elif lex_idxs and j == lex_idxs[0]:
                    # line starts with numeral/damage, token still first lex
                    s_first[s] = 1
                s_solelex[s] = 1 if len(lex_idxs) == 1 else 0
                # strict numeral-follow within line
                if pos + 1 < len(idxs):
                    nxt = items[idxs[pos + 1]]
                    if nxt[0] == "NUM":
                        s_numf[s] = 1
                        s_numval[s] = nxt[2]
                    if nxt[0] == "LEX":
                        s_nextlex[s] = slot_of_item[(rid, idxs[pos + 1])]
                if pos > 0:
                    prv = items[idxs[pos - 1]]
                    if prv[0] == "LEX":
                        s_prevlex[s] = slot_of_item[(rid, idxs[pos - 1])]
            # list-line detection: exactly one lexical + >=1 NUM after it
            if len(lex_idxs) == 1:
                jhead = lex_idxs[0]
                after = [j for j in idxs if j > jhead]
                if after and all(items[j][0] == "NUM" for j in after) and after:
                    doc_listlines[rid] += 1
                    s = slot_of_item[(rid, jhead)]
                    is_listline_slot[s] = 1
                    doc_listheads[rid].append(s)
        # loose numeral-follow: scan forward across NL, block on damage/rules
        for j, it in enumerate(items):
            if it[0] != "LEX":
                continue
            s = slot_of_item[(rid, j)]
            for j2 in range(j + 1, len(items)):
                k2 = items[j2][0]
                if k2 in ("DIV", "NL"):
                    continue
                if k2 in BLOCKERS:
                    break
                if k2 == "NUM":
                    s_numfl[s] = 1
                    if not s_numval[s]:
                        s_numval[s] = items[j2][2]
                break
        # star-base census per doc
        for s in P["rec_slots"].get(rid, []):
            for u in units_of(TY[s]):
                b = star_base(u)
                if b:
                    doc_base_cnt[rid][b] += 1

    # ----------------------------------------------------------------------
    # genre (R476) for hosting docs; ZA-44 gate patch
    # ----------------------------------------------------------------------
    GENRE = {}

    def genre_of(rid):
        if rid in GENRE:
            return GENRE[rid]
        g = "(r476 unavailable)"
        if HAVE_R476:
            rec = DATA[rid]
            if rid in ZA44:
                rec = dict(rec)
                rec["support"] = "Tablet"
            try:
                f = R476.features(rid, rec)
                g, _mix, _r = R476.classify(f)
            except Exception:
                g = "(genre error)"
        GENRE[rid] = g
        return g

    # ----------------------------------------------------------------------
    # position classes for residue tokens
    # ----------------------------------------------------------------------
    def pos_class(s):
        rid = RID[s]
        if REGS[regslot[s]] == "SEALING" and doc_lex[rid] == 1:
            return "SEAL-TAG"
        if s_first[s] and s_numf[s]:
            return "HEAD+NUM"
        if s_first[s] and s_numfl[s]:
            return "HEAD+NUMnl"
        if s_first[s] and s_line[s] == 1 and doc_nlines.get(rid, 1) > 1:
            return "HEADER"
        if s_first[s]:
            return "HEAD-BARE"
        if s_numf[s]:
            return "ADJ+NUM"
        return "ADJUNCT"

    def struct_adj(s):
        for nb in (s_prevlex[s], s_nextlex[s]):
            if nb is None:
                continue
            if f3[nb] or tier_v2[TY[nb]] == "READ":
                return True
        return False

    def paradigm_flags(s):
        """(shared-base paradigm >=3, list-paradigm member, V-mate)."""
        rid = RID[s]
        t = TY[s]
        shared = False
        vmate = False
        for u in units_of(t):
            b = star_base(u)
            if b and doc_base_cnt[rid][b] >= 3:
                shared = True
                if b in BANKED_ALL_BASES:
                    vmate = True
        listm = bool(is_listline_slot[s] and doc_listlines[rid] >= 3)
        if listm:
            for hs in doc_listheads[rid]:
                if hs == s:
                    continue
                th = TY[hs]
                if f3[hs] or tier_v2[th] == "READ" or th in MOVES_SLOT:
                    vmate = True
                    break
        return shared, listm, vmate

    # ----------------------------------------------------------------------
    # type-level dossiers for the 204 OO types
    # ----------------------------------------------------------------------
    slots_of_type = defaultdict(list)
    for i in range(NSLOT):
        slots_of_type[TY[i]].append(i)

    # W-series sole-tag type inventory (register-boundary twin check)
    W_SOLE = set()
    for rid, slots in P["rec_slots"].items():
        if KLASS[rid].startswith("W") and len(slots) == 1:
            W_SOLE.add(TY[slots[0]])

    # ligature-member twin: folded bases occurring inside '+'-types
    LIG_BASES = set()
    for t in type_occ:
        if "+" in t:
            for piece in re.split(r"[+\-]", t.replace("'", "")):
                b = star_base(piece)
                if b:
                    LIG_BASES.add(b)

    # banked multi-sign forms for the formula-edge flag
    BANKED_MULTI = [units_of(x) for x in
                    (set(R490.READ_TYPES) | set(R490.FUNCTION_CHANCERY)
                     | set(R490.FUNCTION_CULT_REGISTER) | R462_EXTRA)
                    if len(units_of(x)) >= 3]

    def formula_edge(t):
        us = units_of(t)
        if len(us) < 2:
            return False
        for bm in BANKED_MULTI:
            if len(bm) > len(us) and (bm[:len(us)] == us
                                      or bm[-len(us):] == us):
                return True
        return False

    def numeral_artifact(t):
        body = [c for c in t if c not in ",.;:'- "]
        return bool(body) and all(
            0x10100 <= ord(c) <= 0x1013F or 0x10740 <= ord(c) <= 0x1077F
            for c in body)

    TYPEINFO = {}
    for t in oo_types:
        us = units_of(t)
        stars = [u for u in us if u.startswith("*")]
        if len(us) == 1:
            if stars:
                morph = "STAR1"
            elif us[0] in R490.AB_SYLL:
                morph = "SYL1"
            else:
                morph = "OTHER1"
        elif stars:
            morph = "CPD-STAR"
        else:
            morph = "CPD-ODD"
        bases = [star_base(u) for u in us if star_base(u)]
        banked_units = [b for b in bases if b in BANKED_ALL_BASES]
        valid_units = [b for b in bases if b in VALID_STAR_BASES]
        head_b = star_base(us[0]) if us else None
        sl = slots_of_type[t]
        rsl = [i for i in sl if oo[i]]
        regs = sorted({REGS[regslot[i]] for i in sl})
        sites = sorted({site_grp(SITE[RID[i]]) for i in sl})
        docs = sorted({RID[i] for i in sl})
        anyN = any(s_numf[i] for i in sl)
        anyL = any(s_numfl[i] for i in sl)
        anyS = any(struct_adj(i) for i in sl)
        shared = listm = vmate = False
        for i in sl:
            sh, lm, vm = paradigm_flags(i)
            shared = shared or sh
            listm = listm or lm
            vmate = vmate or vm
        maxhost = max(doc_lex[RID[i]] for i in sl)
        seal_only = all(pos_class(i) == "SEAL-TAG" for i in rsl) and rsl
        edge = None
        if seal_only:
            edge = "E2-seal-tag"
        elif numeral_artifact(t):
            edge = "E3-num-artifact"
        elif morph == "STAR1" and head_b in BANKED_ALL_BASES:
            edge = "E1-banked-variant"
        frame = anyN or anyL or anyS or shared or listm
        if edge:
            verdict = "EDGE"
        elif maxhost >= 4 and frame:
            verdict = "RICH"
        else:
            verdict = "BOUND"
        score = (2.0 * anyN + (1.0 if (anyL and not anyN) else 0.0)
                 + 1.0 * anyS + 1.0 * (shared or listm) + 1.0 * vmate
                 + (type_occ[t] - 1) + 0.5 * (type_docs[t] - 1)
                 + min(maxhost, 16) / 16.0)
        TYPEINFO[t] = dict(
            morph=morph, units=us, bases=bases, banked=banked_units,
            valid=valid_units, slots=sl, res_slots=rsl, regs=regs,
            sites=sites, docs=docs, anyN=anyN, anyL=anyL, anyS=anyS,
            shared=shared, listm=listm, vmate=vmate, maxhost=maxhost,
            edge=edge, verdict=verdict, score=score,
            wtwin=(t in W_SOLE), lig=any(b in LIG_BASES for b in bases),
            fedge=formula_edge(t),
            freq_nearmiss=(type_occ[t] == 2 and type_docs[t] == 2),
        )

    # ----------------------------------------------------------------------
    # the ADMIN position null (N_PERM within-document shuffles)
    # ----------------------------------------------------------------------
    rng = random.Random(SEED * 1000 + 7)
    adm_oo = [i for i in range(NSLOT) if oo[i] and REGS[regslot[i]] == "ADMIN"]
    host_docs = sorted({RID[i] for i in adm_oo})
    obs_numf = sum(s_numf[i] or s_numfl[i] for i in adm_oo)
    obs_head = sum(s_first[i] for i in adm_oo)
    nulls_numf, nulls_head = [], []
    doc_pool = {rid: P["rec_slots"][rid] for rid in host_docs}
    doc_k = {rid: sum(1 for i in P["rec_slots"][rid] if oo[i])
             for rid in host_docs}
    for _ in range(N_PERM):
        tn = th = 0
        for rid in host_docs:
            pool = doc_pool[rid]
            k = doc_k[rid]
            pick = rng.sample(pool, k) if k < len(pool) else pool
            for i in pick:
                tn += 1 if (s_numf[i] or s_numfl[i]) else 0
                th += s_first[i]
        nulls_numf.append(tn)
        nulls_head.append(th)

    def null_stats(obs, nulls):
        m = sum(nulls) / len(nulls)
        var = sum((x - m) ** 2 for x in nulls) / len(nulls)
        p_hi = (1 + sum(1 for x in nulls if x >= obs)) / (len(nulls) + 1.0)
        p_lo = (1 + sum(1 for x in nulls if x <= obs)) / (len(nulls) + 1.0)
        return m, var ** 0.5, p_hi, p_lo

    # ======================================================================
    # REPORT
    # ======================================================================
    w(BAR)
    w("R561 -- THE COMPOSITIONAL RESIDUE")
    w("       a close structural reading of the open-and-opaque residue:")
    w("       the 4.3% of everything written where genuinely new linguistic")
    w("       content could hide (r559's capstone population)")
    w(BAR)
    w("")
    w("Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
      "  (%d records)" % len(DATA))
    w("Seed=%d; permutation null N=%d (within-document shuffles); this is"
      % (SEED, N_PERM))
    w("otherwise a census/close-reading round: precision and completeness")
    w("over statistics; everything is printed.")
    w("")
    w("NEW in r561: r559 defined the residue but never close-read it as a")
    w("population (it printed aggregate kinds and a 15-document teaser).")
    w("r537 attacked the occ>=3 OPAQUE types; this residue is occ<3 BY")
    w("CONSTRUCTION -- the population r537 flagged OUT-OF-REACH, never")
    w("typologized.  r452/r483 deep-dived recurring multi-sign opaque words")
    w("(name-shaped, PN anchors), not this tail.  r505 banked HT31's")
    w("*4NN-VS vessel CLASS but not its other sign family.  The per-document")
    w("close readings, the structural typology, the data-bounded vs")
    w("context-rich split, and the final target list are all new.")
    w("")
    w("FIREWALL: structural claims only.  NO reading is proposed anywhere;")
    w("the target list names types and structural dossiers, never meanings.")
    w("R464 numeral guard, r547 D1 damage rule, ZA ID-series gate active")
    w("throughout (the r559 pipeline verbatim, anchor-gated below).")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("0.  DEFINITIONS (the choices, restated)")
    w(SUB)
    w("")
    w("  Residue (r559): OPEN = no repeated cross-document n-gram (F1), type")
    w("  frequency <3 (F2), no known structure (F3: r477 operators, r478")
    w("  closed slots, r462 pericope fillers on Z-series); OO = open AND")
    w("  v2-OPAQUE.  Non-name residue = open residue that is not a PN-slot")
    w("  one-off (it adds the rare READ one-offs + FUNCTION-other tokens).")
    w("  MORPH KINDS: STAR1 = single *NNN sign; SYL1 = single syllabogram")
    w("  as a word; CPD-STAR = hyphenated lexeme with >=1 *NNN unit; CPD-ODD")
    w("  = hyphenated, no *NNN, failed PN shape; OTHER1 = other singles.")
    w("  BANKED bases = R490.FUNCTION_STAR + r537's 8 validated *NNN, sub-")
    w("  index folded (*309B->*309).  POSITION CLASSES (precedence):")
    w("  SEAL-TAG > HEAD+NUM > HEAD+NUMnl (numeral on next line, nothing")
    w("  lost between) > HEADER > HEAD-BARE > ADJ+NUM > ADJUNCT.")
    w("  EDGE-DUST: E1 = STAR1 standalone/sub-index variant of a banked")
    w("  sign; E2 = all residue tokens are sole W-series tags (the tag-slot")
    w("  system is characterized at document level; r559 deliberately kept")
    w("  tags out of F3, so these are the sealing analogue of PN-slot")
    w("  one-offs); E3 = numeral-artifact (all non-punctuation chars are")
    w("  Aegean number/fraction glyphs -- a quantity kept lexical only by")
    w("  the strict R464 comma guard).  CONTEXT-RICH (non-edge): >=1")
    w("  occurrence in a host doc")
    w("  with >=4 lexical tokens AND in a structured frame (numeral-adjacent")
    w("  strict/loose, OR same-line adjacent to READ/F3 structure, OR in a")
    w("  within-document paradigm: shared folded *NNN base >=3 tokens, or a")
    w("  [sole-head+NUM] line in a doc with >=3 such lines).  DATA-BOUNDED =")
    w("  the rest.  V-mate: the paradigm includes a banked/validated head.")
    w("  Formula-edge (prefix/suffix of a banked >=3-sign form) is FLAGGED")
    w("  only -- folding fragments into formulae would skirt a reading.")
    w("")

    # ------------------------------------------------------------------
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
        w("  *** STOP-THE-LINE: %d anchor(s) FAILED -- results below are NOT"
          % nfail)
        w("  *** citable until the discrepancy is resolved.")
    else:
        w("  ALL %d ANCHORS PASS: the r559 residue is reproduced EXACTLY"
          % len(CHECKS))
        w("  (938 open tokens; 228 OO tokens / 204 types; 237 non-name; the")
        w("  Sec.6c document map), on the certified r543/r547/r553 universe.")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("2.  (a) THE RESIDUE, TOKEN BY DOCUMENT  (reference deliverable)")
    w(SUB)
    w("")
    host_all = sorted({RID[i] for i in range(NSLOT) if nn[i]},
                      key=lambda r: (-doc_nn[r], r))
    w("  Non-name open residue: %d tokens (OO %d + READ %d + FUNCTION-other"
      % (n_nn, n_oo, res_kind["READ"]))
    w("  %d) on %d documents.  PN-slot residue (the open onomasticon, for"
      % (res_kind["FU"], len(host_all)))
    w("  context only): %d tokens.  Token marks: [OO] open-and-opaque;"
      % res_kind["PN"])
    w("  [RD] READ one-off; [FU] FUNCTION-other one-off.  Morph in braces.")
    w("")
    w("  doc         reg      site  genre          nn/lex  tokens")
    w("  " + SUB[:74])
    for rid in host_all:
        toks = []
        for i in P["rec_slots"][rid]:
            if not nn[i]:
                continue
            t = TY[i]
            if oo[i]:
                mk = "OO"
                morph = TYPEINFO[t]["morph"]
            elif tier_v2[t] == "READ":
                mk = "RD"
                morph = "read"
            else:
                mk = "FU"
                morph = "func"
            toks.append("%s[%s]{%s,%s}" % (t, mk, morph, pos_class(i)))
        w("  %-11s %-8s %-5s %-14s %2d/%-4d %s"
          % (rid, REG[rid], site_grp(SITE[rid]), genre_of(rid)[:14],
             doc_nn[rid], doc_lex[rid], " ".join(toks)))
    w("")
    w("  The 9 non-OO non-name residue tokens in full (READ/FUNCTION types")
    w("  that are nonetheless OPEN -- rare valued words outside any frame):")
    for i in range(NSLOT):
        if nn[i] and not oo[i]:
            t = TY[i]
            w("    %-18s %-4s on %-8s (%s; %s)  occ=%d  reason: %s"
              % (t, "READ" if tier_v2[t] == "READ" else "FUNC", RID[i],
                 REG[RID[i]], site_grp(SITE[RID[i]]), type_occ[t],
                 reason_of[t][:46]))
    w("")
    w("  OO tokens by register: " + "  ".join(
        "%s %d" % (rg, oo_by_reg[rg]) for rg in REGS))
    w("  OO tokens by site    : " + "  ".join(
        "%s %d" % (sg, sum(1 for i in range(NSLOT)
                           if oo[i] and site_grp(SITE[RID[i]]) == sg))
        for sg in ("HT", "KH", "ZA", "PH", "REST")))
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("3.  (b) CLOSE READINGS -- the seven flagged documents")
    w(SUB)

    def tier_label(t, is_oo_slot):
        tier = tier_v2[t]
        rs = reason_of[t]
        if tier == "READ":
            if rs.startswith("secure toponym"):
                return "READ-toponym"
            if rs.startswith("chancery"):
                return "READ-total"
            if rs.startswith("cult"):
                return "READ-cult"
            return "READ-commodity"
        if tier == "FUNCTION":
            if rs.startswith("personal-name"):
                return "NAME-SLOT"
            if tier_raw[t] == "OPAQUE":
                return "FUNC-slot(r537)"
            if rs.startswith("chancery"):
                return "FUNC-operator"
            if rs.startswith("cult"):
                return "FUNC-cult-formula"
            if rs.startswith("*NNN-VS"):
                return "FUNC-vessel-class"
            if rs.startswith("*NNN"):
                return "FUNC-classifier"
            if rs.startswith("logogram"):
                return "FUNC-logogram"
            if rs.startswith("commodity"):
                return "FUNC-commodity"
            return "FUNCTION"
        return "OPAQUE-open" if is_oo_slot else "OPAQUE-cov"

    # brief prior-work cross-references (documented in the cited rounds)
    PRIOR_NOTE = {
        "TY2": "no prior round treated TY2; its *309 head sign is a banked "
               "count-unit (R440/R464 family; R490.FUNCTION_STAR).",
        "HT31": "r505 SUPPORTED the *4NN-VS series as counted VESSEL types "
                "(class-level); HT31's *815 family was never treated.",
        "HT97a": "people ledger (VIR+KA); r537 validated DI/KI as WHAT-slot "
                 "sigla; PA-I-TO is a READ toponym (R466).",
        "ZA6a": "ZA-44 gated record (r529/r534/r543): support mistagged "
                "'Stone vessel', parses TAB -> ADMIN ledger.",
        "ZA15a": "ZA-44 gated record; r534 noted ZA vocabulary barely "
                 "overlaps HT (J=0.0145).",
        "PE2": "Petras: the r556 quantified micro-docket node (PE Ws/Wy are "
               "the only W types whose every record is quantified).",
        "PH3a": "PH fraction list; *560 (a co-head here) is one of r537's "
                "21 validated WHAT-slot types.",
    }

    for rid in CLOSE_DOCS:
        rec = DATA[rid]
        items = ITEMS[rid]
        slots = P["rec_slots"][rid]
        n_lac = sum(1 for it in items if it[0] == "LACR")
        n_d1l = sum(1 for it in items if it[0] == "DMG-LEX")
        n_d1n = sum(1 for it in items if it[0] == "DMG-NUM")
        n_d2 = sum(1 for i in slots if s_d2[i])
        n_unc = sum(1 for it in items if "[?]" in it[1])
        if n_d1l + n_d1n > 0:
            dtier = "DAMAGED (D1 drops present)"
        elif n_lac or n_d2:
            dtier = "MARGINAL (lacunae/eroded glyphs, no D1 content loss)"
        else:
            dtier = "CLEAN"
        tcounts = Counter(tier_label(TY[i], oo[i]) for i in slots)
        scribe = (rec.get("scribe") or "").strip() or "(none)"
        ctx = (rec.get("context") or "").strip() or "(none)"
        w("")
        w("  " + "=" * 74)
        w("  %s   %s | %s-series -> %s | support: %s%s"
          % (rid, SITE[rid], KLASS[rid], REG[rid], SUP[rid],
             " [ZA-44 gate: mistagged, parses ADMIN]" if rid in ZA44 else ""))
        w("  scribe: %s | context: %s | genre (R476%s): %s"
          % (scribe, ctx, ", support gated" if rid in ZA44 else "",
             genre_of(rid)))
        w("  damage (r547): standalone lacunae %d; D1-dropped %d lex / %d "
          "num; glyph-eroded (D2) %d; '[?]' kept %d -> tier: %s"
          % (n_lac, n_d1l, n_d1n, n_d2, n_unc, dtier))
        w("  lexical %d (%s) | numerals %d | residue: nn %d (OO %d) + PN %d"
          % (doc_lex[rid],
             ", ".join("%s %d" % (k, v) for k, v in tcounts.most_common()),
             sum(1 for it in items if it[0] == "NUM"),
             doc_nn[rid], doc_oo[rid],
             sum(1 for i in slots if res[i] and pn_of[TY[i]])))
        w("  prior-work note: %s" % PRIOR_NOTE[rid])
        w("")
        w("    ln  token               class              flags / detail")
        w("    " + SUB[:70])
        for j, it in enumerate(items):
            kind, raw, nm, ln, d2 = it
            if kind == "DIV":
                continue
            if kind == "NL":
                continue
            if kind == "LACR":
                w("    L%02d %-19s %-18s %s" % (ln, "[lacuna]", "DAMAGE-rule",
                                                "text lost here"))
                continue
            if kind == "RULE":
                w("    L%02d %-19s %-18s" % (ln, nm, "rule/sep"))
                continue
            if kind == "NUM":
                w("    L%02d %-19s %-18s value %s%s"
                  % (ln, nm, "NUMERAL", nm, "  [glyph-eroded]" if d2 else ""))
                continue
            if kind in ("DMG-LEX", "DMG-NUM"):
                w("    L%02d %-19s %-18s D1-EXCLUDED (%s)"
                  % (ln, nm, "DAMAGED-" + kind[4:],
                     ",".join(sorted(dmg_cats_tw(raw)))))
                continue
            s = slot_of_item[(rid, j)]
            t = TY[s]
            lab = tier_label(t, oo[s])
            fl = []
            if f1[s]:
                fl.append("F1")
            if f2[s]:
                fl.append("F2(occ%d)" % type_occ[t])
            if f3[s]:
                fl.append("F3")
            if res[s]:
                fl.append("OPEN-RES")
            if oo[s]:
                fl.append("OO")
            detail = []
            if oo[s]:
                ti = TYPEINFO[t]
                ub = []
                for u in units_of(t):
                    b = star_base(u)
                    if b is None:
                        ub.append(u)
                    elif b in VALID_STAR_BASES:
                        ub.append(u + "<r537-validated-base>")
                    elif b in BANKED_STAR_BASES:
                        ub.append(u + "<banked-base>")
                    else:
                        ub.append(u + "<unbanked>")
                detail.append("%s[%s]" % (ti["morph"], " ".join(ub)))
            detail.append(pos_class(s) if res[s] else "")
            if s_numval[s] and (s_numf[s] or s_numfl[s]):
                detail.append("->num %s%s"
                              % (s_numval[s],
                                 "" if s_numf[s] else " (next line)"))
            if d2:
                detail.append("[glyph-eroded]")
            w("    L%02d %-19s %-18s %s%s"
              % (ln, t[:19], lab, ",".join(fl) or "-",
                 ("  " + " ".join(x for x in detail if x)) if any(detail)
                 else ""))
        # structural summary
        heads = doc_listheads.get(rid, [])
        nshape = doc_listlines.get(rid, 0)
        respos = Counter(pos_class(i) for i in slots if nn[i])
        bigbase = [b for b, c in doc_base_cnt[rid].most_common(3) if c >= 3]
        w("")
        w("    STRUCTURE: %d lines; %d of shape [sole head + NUM]%s."
          % (doc_nlines.get(rid, 1), nshape,
             "; dominant *NNN base(s): " + ", ".join(
                 "%s x%d" % (b, doc_base_cnt[rid][b]) for b in bigbase)
             if bigbase else ""))
        w("    residue positions: %s"
          % ("  ".join("%s x%d" % (k, v) for k, v in respos.most_common())
             or "(none)"))
        share_q = (sum(1 for i in slots if nn[i]
                       and (s_numf[i] or s_numfl[i]))
                   / max(1, doc_nn[rid]))
        if doc_nn[rid]:
            if share_q >= 0.7:
                w("    reading: the residue here IS the quantified entry-head"
                  " column --")
                w("    the slots are template-known (WHAT/WHO heads of counted"
                  " entries);")
                w("    only the head VALUES are unread.")
            elif respos.get("ADJUNCT", 0) + respos.get("ADJ+NUM", 0) \
                    >= max(1, doc_nn[rid]) * 0.6:
                w("    reading: the residue here rides ADJUNCT slots beside"
                  " known heads.")
            else:
                w("    reading: mixed positions -- see per-token rows.")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("4.  (c) THE RESIDUE TYPOLOGY  (204 OO types / 228 tokens)")
    w(SUB)
    w("")
    morph_t = Counter(TYPEINFO[t]["morph"] for t in oo_types)
    morph_k = Counter()
    for t in oo_types:
        morph_k[TYPEINFO[t]["morph"]] += sum(1 for i in slots_of_type[t]
                                             if oo[i])
    w("  4a. MORPHOLOGICAL CENSUS (types / OO tokens):")
    for m, lbl in (("CPD-STAR", "mixed lexeme with >=1 *NNN unit"),
                   ("STAR1", "bare single *NNN sign"),
                   ("SYL1", "single syllabogram used as a word"),
                   ("CPD-ODD", "hyphenated, no *NNN, failed PN shape"),
                   ("OTHER1", "other single unit")):
        w("    %-9s %3d types / %3d tokens   %s"
          % (m, morph_t.get(m, 0), morph_k.get(m, 0), lbl))
    w("    %-9s %3d types / %3d tokens" % ("TOTAL", sum(morph_t.values()),
                                           sum(morph_k.values())))
    w("")
    odd = [t for t in oo_types
           if TYPEINFO[t]["morph"] in ("CPD-ODD", "OTHER1")]
    if odd:
        w("    the CPD-ODD / OTHER1 tail in full (transliteration-edge")
        w("    forms; each explained):")
        for t in odd:
            ti = TYPEINFO[t]
            notes = []
            if numeral_artifact(t):
                notes.append("Aegean number glyphs + editorial comma "
                             "(= a quantity; R464 guard keeps it lexical)")
            if any(0x10100 <= ord(c) <= 0x1013F for c in t) \
                    and not numeral_artifact(t):
                notes.append("contains an Aegean number glyph as a UNIT "
                             "(sign-vs-numeral encoding quirk)")
            if any(0xE0000 <= ord(c) <= 0xFFFFF for c in t):
                notes.append("contains a private-use glyph (uncatalogued "
                             "sign; cf. RA-*164-TI on HT19)")
            if not notes:
                notes.append("single sign glyph outside the AB ASCII "
                             "inventory")
            w("      %-14s on %-18s %s"
              % (t, ",".join(ti["docs"]), "; ".join(notes)))
        w("")
    n_bank_unit = sum(1 for t in oo_types if TYPEINFO[t]["banked"])
    n_valid_unit = sum(1 for t in oo_types if TYPEINFO[t]["valid"])
    n_star_types = sum(1 for t in oo_types
                       if TYPEINFO[t]["morph"] in ("STAR1", "CPD-STAR"))
    n_freq_nm = sum(1 for t in oo_types if TYPEINFO[t]["freq_nearmiss"])
    n_lig = sum(1 for t in oo_types if TYPEINFO[t]["lig"])
    n_fedge = sum(1 for t in oo_types if TYPEINFO[t]["fedge"])
    n_wtwin = sum(1 for t in oo_types if TYPEINFO[t]["wtwin"])
    w("  4b. NEAR-MISSES OF THE BANKED/VALIDATED SYSTEM:")
    w("    *NNN-bearing types (STAR1+CPD-STAR)         : %3d of 204"
      % n_star_types)
    w("    ... with >=1 BANKED folded base on board    : %3d"
      % n_bank_unit)
    w("      (morphological near-miss: the sign's class is banked --")
    w("       R490.FUNCTION_STAR count-units/classifiers -- but the v2")
    w("       rules rightly do not extend a head's class to a compound)")
    w("    ... with an r537-VALIDATED base on board    : %3d" % n_valid_unit)
    w("    frequency near-miss of the r537 bar         : %3d"
      % n_freq_nm)
    w("      (occ==2 on 2 documents: ONE attestation short of the occ>=3 /")
    w("       ndocs>=2 candidacy floor -- the calibration bar itself was")
    w("       0.70 held-out precision, unreachable below that floor)")
    w("    base also occurs as a ligature member       : %3d" % n_lig)
    w("    sealing sole-tag twin (type is a W tag too) : %3d" % n_wtwin)
    w("    formula-edge flag (prefix/suffix of banked) : %3d  [flag only]"
      % n_fedge)
    cross_reg = [t for t in oo_types if TYPEINFO[t]["wtwin"]
                 and TYPEINFO[t]["edge"] != "E2-seal-tag"]
    if cross_reg:
        w("    W-twins that are NOT pure sole-tag types (cross-register:")
        w("    the same type heads a tablet entry AND tags an instrument):")
        for t in cross_reg:
            w("      %-14s docs %s" % (t, ",".join(TYPEINFO[t]["docs"])))
    w("")
    w("  4c. POSITION CENSUS over the 228 OO tokens:")
    pos_cnt = Counter(pos_class(i) for i in range(NSLOT) if oo[i])
    for k, v in pos_cnt.most_common():
        w("    %-12s %4d  (%.1f%%)" % (k, v, pct(v, n_oo)))
    w("    by register: " + "  ".join("%s %d" % (rg, oo_by_reg[rg])
                                      for rg in REGS))
    w("")
    two_tok = [t for t in oo_types
               if sum(1 for i in slots_of_type[t] if oo[i]) >= 2]
    w("  4d. TYPES CONTRIBUTING >=2 RESIDUE TOKENS (%d types -- the only"
      % len(two_tok))
    w("      residue types with any internal replication):")
    for t in sorted(two_tok, key=lambda x: (-type_occ[x], x)):
        ti = TYPEINFO[t]
        w("    %-18s occ=%d docs=%s  morph=%s  pos=%s"
          % (t, type_occ[t], ",".join(ti["docs"]), ti["morph"],
             "/".join(sorted({pos_class(i) for i in ti["res_slots"]}))))
    w("")
    w("  4e. WHAT THE KINDS MEAN (the typology verdict):")
    w("    (i)  *NNN material is the core: %d/204 types (%d/228 tokens)."
      % (n_star_types, sum(morph_k[m] for m in ("STAR1", "CPD-STAR"))))
    w("         %d types are morphological near-misses (banked base, opaque"
      % n_bank_unit)
    w("         compound/variant); ALL 204 sit below the r537/r553 occ>=3")
    w("         floor by construction (residue = freq<3), so none could")
    w("         have been certified by any distributional method.")
    w("    (ii) the true lexical-unknown core -- multi-sign lexemes in")
    w("         non-name slots -- is the CPD-STAR set: %d types/%d tokens,"
      % (morph_t.get("CPD-STAR", 0), morph_k.get("CPD-STAR", 0)))
    w("         words containing >=1 sign with no banked value (we cannot")
    w("         even fully pronounce them; r553's pronounceability gap).")
    w("    (iii) boundary artifacts: E1 banked-base STAR1 variants +")
    w("         E2 sealing sole-tags (Sec. 5 counts them), plus the SYL1")
    w("         singles whose sealing twins carry the same sign as a tag.")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("5.  (d) REACHABILITY -- data-bounded vs context-rich  (+ the null)")
    w(SUB)
    w("")
    w("  The r553 forward bound: types below occ>=3 admit NO distributional")
    w("  class assignment (r537's wall; R483/R503 showed per-word attack")
    w("  also fails there).  EVERY residue type has occ<=2 by construction,")
    w("  so every one is data-bounded FOR DISTRIBUTIONAL METHODS.  The")
    w("  question this section answers is different: for which types does")
    w("  the LOCAL DOCUMENT FRAME already fix the structural slot, leaving")
    w("  only the VALUE unread (context-rich) -- vs types where even the")
    w("  slot is unrecoverable (data-bounded simpliciter)?")
    w("")
    m0, s0, p0h, p0l = null_stats(obs_numf, nulls_numf)
    m1, s1, p1h, p1l = null_stats(obs_head, nulls_head)
    nadm = len(adm_oo)
    w("  5a. THE POSITION NULL (the round's one inferential claim).")
    w("      ADMIN OO tokens n=%d on %d host documents; null = OO marks"
      % (nadm, len(host_docs)))
    w("      shuffled within each host document's own lexical slots")
    w("      (doc counts preserved), N=%d." % N_PERM)
    w("      numeral-adjacent (strict|loose): obs %d (%.1f%%)  null %.1f"
      % (obs_numf, pct(obs_numf, nadm), m0))
    w("      +- %.1f  p(>=obs)=%.4f  p(<=obs)=%.4f" % (s0, p0h, p0l))
    w("      line-initial (head slot)       : obs %d (%.1f%%)  null %.1f"
      % (obs_head, pct(obs_head, nadm), m1))
    w("      +- %.1f  p(>=obs)=%.4f  p(<=obs)=%.4f" % (s1, p1h, p1l))
    n_headbare = sum(1 for i in adm_oo if s_first[i]
                     and not (s_numf[i] or s_numfl[i]))
    w("      -> joint reading of the two tests:")
    if p1h <= 0.05:
        w("         (1) the residue CONCENTRATES in the line-initial HEAD")
        w("             slot beyond within-document chance (p=%.4f) -- it"
          % p1h)
        w("             is an entry/section-HEAD population, not running")
        w("             text;")
    elif p1l <= 0.05:
        w("         (1) the residue AVOIDS the line-initial head slot")
        w("             (p=%.4f);" % p1l)
    else:
        w("         (1) line-initial placement is at within-document")
        w("             chance (p_hi=%.2f / p_lo=%.2f);" % (p1h, p1l))
    if p0l <= 0.05:
        w("         (2) it is slightly LESS numeral-adjacent than its")
        w("             documents' baseline (p=%.4f): %d of the %d ADMIN"
          % (p0l, n_headbare, nadm))
        w("             residue tokens are UNQUANTIFIED heads -- section")
        w("             heads / labels above the counted lines, the other")
        w("             open slot of the r478 template.")
    elif p0h <= 0.05:
        w("         (2) it is MORE numeral-adjacent than its documents'")
        w("             baseline (p=%.4f): the counted entry-head column."
          % p0h)
    else:
        w("         (2) numeral adjacency is at within-document chance")
        w("             (p_hi=%.2f / p_lo=%.2f)." % (p0h, p0l))
    w("")
    vt = Counter(TYPEINFO[t]["verdict"] for t in oo_types)
    vk = Counter()
    for t in oo_types:
        vk[TYPEINFO[t]["verdict"]] += sum(1 for i in slots_of_type[t]
                                          if oo[i])
    w("  5b. THE PER-TYPE TABLE (all 204; sorted RICH > BOUND > EDGE, then")
    w("      score desc).  occ/doc = corpus occurrences/documents; frame")
    w("      flags: N numeral-adjacent (strict), L loose, S structure-")
    w("      adjacent, P paradigm, V banked/validated paradigm-mate, W")
    w("      sealing-tag twin, G ligature-member base, X formula-edge,")
    w("      2 freq-near-miss (occ2/2docs); host = max host-doc lexN.")
    w("")
    w("  type                occ/dc reg       morph     flags        host"
      "  verdict  docs")
    w("  " + SUB[:76])
    order = {"RICH": 0, "BOUND": 1, "EDGE": 2}
    for t in sorted(oo_types, key=lambda x: (order[TYPEINFO[x]["verdict"]],
                                             -TYPEINFO[x]["score"], x)):
        ti = TYPEINFO[t]
        fl = ""
        fl += "N" if ti["anyN"] else "."
        fl += "L" if ti["anyL"] else "."
        fl += "S" if ti["anyS"] else "."
        fl += "P" if (ti["shared"] or ti["listm"]) else "."
        fl += "V" if ti["vmate"] else "."
        fl += "W" if ti["wtwin"] else "."
        fl += "G" if ti["lig"] else "."
        fl += "X" if ti["fedge"] else "."
        fl += "2" if ti["freq_nearmiss"] else "."
        vd = ti["verdict"] if not ti["edge"] else ti["edge"]
        w("  %-19s %d/%d   %-9s %-9s %-12s %3d   %-7s %s"
          % (t[:19], type_occ[t], type_docs[t],
             "/".join(r[:4] for r in ti["regs"]),
             ti["morph"], fl, ti["maxhost"], vd[:12],
             ",".join(ti["docs"])[:24]))
    w("")
    w("  5c. TALLY:  types: RICH %d / BOUND %d / EDGE %d (of 204)"
      % (vt.get("RICH", 0), vt.get("BOUND", 0), vt.get("EDGE", 0)))
    w("              tokens: RICH %d / BOUND %d / EDGE %d (of 228)"
      % (vk.get("RICH", 0), vk.get("BOUND", 0), vk.get("EDGE", 0)))
    w("")
    w("  5d. WHAT IT WOULD TAKE, per bucket:")
    w("    EDGE-DUST: nothing -- the opacity is a class-definition edge.")
    w("      E1 variants resolve if one accepts sub-index folding into the")
    w("      banked sign classes (a definitional choice, not new evidence);")
    w("      E2 sole-tags are open fillers of the characterized W tag slot")
    w("      (r464/r556) -- the same epistemic status as PN-slot one-offs;")
    w("      E3 is a quantity the strict numeral guard left lexical.")
    w("    CONTEXT-RICH: the SLOT is already fixed by the local frame (the")
    w("      close readings of Sec. 3 show which); the VALUE needs evidence")
    w("      this corpus cannot supply at occ<=2 -- new attestations (the")
    w("      r553 occ>=3 floor), or external/biscriptal evidence outside")
    w("      every gate of this program.  These are the corpus's best")
    w("      remaining targets BECAUSE the slot is known: any future")
    w("      attestation lands in a pre-built frame.")
    w("    DATA-BOUNDED: both slot and value are unrecoverable here --")
    w("      scrap/fragment hosts, no numeral, no structure adjacency.")
    w("      Only new text changes their status.")
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("6.  (e) VERDICT + THE FINAL TARGET LIST")
    w(SUB)
    w("")
    tok_edge = vk.get("EDGE", 0)
    tok_rich = vk.get("RICH", 0)
    tok_bound = vk.get("BOUND", 0)
    w("  THE 4.3%% DECOMPOSED (228 OO tokens = %.1f%% of lexical / %.1f%% of"
      % (pct(n_oo, lexN), pct(n_oo, allN)))
    w("  everything written):")
    w("    (i)   classification edge-dust   %3d tokens  %4.1f%% of OO"
      "  = %.2f%% of all content" % (tok_edge, pct(tok_edge, n_oo),
                                     pct(tok_edge, allN)))
    w("    (ii)  data-bounded unknowns      %3d tokens  %4.1f%% of OO"
      "  = %.2f%% of all content" % (tok_bound, pct(tok_bound, n_oo),
                                     pct(tok_bound, allN)))
    w("    (iii) context-rich unread        %3d tokens  %4.1f%% of OO"
      "  = %.2f%% of all content" % (tok_rich, pct(tok_rich, n_oo),
                                     pct(tok_rich, allN)))
    w("    (types: edge %d / bounded %d / rich %d of 204)"
      % (vt.get("EDGE", 0), vt.get("BOUND", 0), vt.get("RICH", 0)))
    w("")
    rich = [t for t in oo_types if TYPEINFO[t]["verdict"] == "RICH"]
    rich.sort(key=lambda x: (-TYPEINFO[x]["score"], x))
    w("  THE TOP-10 CONTEXT-RICH UNREAD TYPES (the program's final target")
    w("  list; ranked by frame richness -- quantified slot, structure")
    w("  adjacency, paradigm, validated mates, occurrences, document")
    w("  spread, host size).  FIREWALL: dossiers name types and slots,")
    w("  never meanings.")
    w("")
    for rank, t in enumerate(rich[:10], 1):
        ti = TYPEINFO[t]
        w("  %2d. %-18s occ=%d on %s  (%s; %s)  morph %s"
          % (rank, t, type_occ[t], ",".join(ti["docs"]),
             "/".join(ti["regs"]), "/".join(ti["sites"]), ti["morph"]))
        ub = []
        for u in ti["units"]:
            b = star_base(u)
            if b is None:
                ub.append(u)
            elif b in VALID_STAR_BASES:
                ub.append(u + "<r537-validated base>")
            elif b in BANKED_STAR_BASES:
                ub.append(u + "<banked base>")
            else:
                ub.append(u + "<unbanked>")
        w("      units: %s" % "  ".join(ub))
        for i in ti["slots"]:
            rid = RID[i]
            lntxt = " ".join(it[2] for it in ITEMS[rid]
                             if it[3] == s_line[i]
                             and it[0] in ("LEX", "NUM"))
            w("      %s L%02d [%s]: %s%s"
              % (rid, s_line[i], pos_class(i), lntxt[:52],
                 ("  -> num " + s_numval[i]) if s_numval[i] else ""))
            cohead = []
            if is_listline_slot[i] and doc_listlines[rid] >= 3:
                for hs in doc_listheads[rid][:6]:
                    if hs != i and (f3[hs] or tier_v2[TY[hs]] == "READ"
                                    or TY[hs] in MOVES_SLOT):
                        cohead.append(TY[hs])
            if cohead:
                w("      list-doc with banked/validated co-heads: %s"
                  % ", ".join(sorted(set(cohead))[:5]))
        what = []
        if ti["anyN"] or ti["anyL"]:
            what.append("counted/measured entry head (slot known)")
        if ti["anyS"]:
            what.append("adjacent to READ/structure")
        if ti["shared"]:
            what.append("member of a same-document *NNN-base paradigm")
        if ti["listm"]:
            what.append("entry of a >=3-line list template")
        w("      status: %s; value unread; below the occ>=3 floor -> needs"
          % ("; ".join(what)))
        w("      new attestations (or evidence outside this corpus).")
    w("")
    w("  Targets 11..%d (remaining context-rich types, score order):"
      % len(rich))
    w("    " + ", ".join(rich[10:]))
    w("")

    # ------------------------------------------------------------------
    w(BAR)
    w("BOTTOM LINE")
    w(SUB)
    w("")
    cpd = morph_t.get("CPD-STAR", 0)
    cpdk = morph_k.get("CPD-STAR", 0)
    w("  The 4.3% residue close-read: 228 open-and-opaque tokens (204")
    w("  types) decompose MORPHOLOGICALLY into %d mixed *NNN lexemes (%d"
      % (cpd, cpdk))
    w("  tokens), %d bare *NNN signs (%d tokens), %d single-syllabogram"
      % (morph_t.get("STAR1", 0), morph_k.get("STAR1", 0),
         morph_t.get("SYL1", 0)))
    w("  words (%d tokens) and %d others; %d/204 are morphological near-"
      % (morph_k.get("SYL1", 0),
         morph_t.get("CPD-ODD", 0) + morph_t.get("OTHER1", 0), n_bank_unit))
    w("  misses carrying a banked *NNN base, and %d are one attestation"
      % n_freq_nm)
    w("  short of the r537 candidacy floor.  POSITIONALLY the ADMIN core")
    w("  is a HEAD-slot population: line-initial %.1f%% vs %.1f%% within-"
      % (pct(obs_head, nadm), pct(m1, nadm)))
    w("  document null (p=%.4f), while numeral adjacency sits slightly"
      % p1h)
    w("  BELOW its documents' baseline (%.1f%% vs %.1f%%, p=%.4f): the"
      % (pct(obs_numf, nadm), pct(m0, nadm), p0l))
    w("  residue is not free text but the OPEN FILLER of the template's")
    w("  head slots -- counted entry heads plus unquantified section")
    w("  heads/labels.  TY2 is the extreme case (10/14 tokens, a single-")
    w("  base *309-family paradigm ledger), HT31's *815 family is its")
    w("  vessel-tablet twin, PH3a lists fraction-bearing *55N/*56N heads")
    w("  beside the r537-validated *560, PE2 measures six fraction")
    w("  dockets, ZA6a/ZA15a head quantified ZA ledger lines.")
    w("  VERDICT: %.1f%% of the OO mass is classification edge-dust (%d"
      % (pct(tok_edge, n_oo), tok_edge))
    w("  tokens: banked-sign variants, sole sealing tags, a numeral")
    w("  artifact), %.1f%% is data-" % pct(tok_bound, n_oo))
    w("  bounded (%d tokens: scraps, no frame), and %.1f%% (%d tokens, %d"
      % (tok_bound, pct(tok_rich, n_oo), tok_rich, vt.get("RICH", 0)))
    w("  types) is genuinely context-rich-but-unread -- slots known, values")
    w("  not, all below the occ>=3 floor: ~%.1f%% of everything written is"
      % pct(tok_rich, allN))
    w("  the corpus's real remaining reading frontier, and the top-10 list")
    w("  above is the program's final target list (types, not meanings).")
    w("")
    w(BAR)
    w("END OF R561")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    print("written:", OUT)


if __name__ == "__main__":
    main()
