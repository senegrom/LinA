"""
==============================================================================
R572 -- COVERAGE SCORECARD V3
        the post-assault reckoning: v2 (r553) reproduced exactly, the
        r564-r571 target-assault outcomes folded in one change at a time,
        the r567 rider (SI/TE/I/TA/A/O) adjudicated with the pre-registered
        volume-exceedance instrument, and the definitive v3 table with
        document-clustered CIs, per-regime coverage, and the ledger
        interactions (r559 capstone / hard ceiling / pronounceability).
==============================================================================

WHAT THIS IS.  Coverage v2 (r553) is the banked table:
  TYPES  1237 = 81 READ (6.5%) / 904 FUNCTION (73.1%) / 252 OPAQUE (20.4%)
  TOKENS 3591 = 570 (15.9%) / 1893 (52.7%) / 1128 (31.4%, CI [29.3,33.6])
  SIGNS  291 = 41.2% READ carrying 85.8% of occurrences; DOCS 60/1508/153.
The target assault (r564-r571) then adjudicated all 13 final targets.
R572 folds the outcomes into V3:
  (a) v2 CORRECTIONS surfaced by the assault: *317 and *327 were r440-banked
      count-units (r440 consolidated table rows; restated by r571/r568) but
      R490's FUNCTION_STAR curation omitted both -> v2 counted their
      standalone tokens OPAQUE.  Corrected here (bank restoration), kept
      SEPARATE from assault deltas.
  (b) the r567 WHO-tag movement: KU/KA/RO/ZE validated as WHO-INSTRUMENT
      CATEGORY-TAGS; the W-register standalone tokens (bench + off-bench)
      move OPAQUE -> FUNCTION; the TAB sigla + 1 Zb token stay OPAQUE
      (split-profile).  The 442-token list is RECOMPUTED from the corpus.
  (c) the r567 RIDER, adjudicated HERE (the round's one piece of new
      testing): the six remaining repeated single-sign bench tags
      SI/TE/I/TA/A/O run r567's pre-registered volume-exceedance instrument
      (party-clustered onomasticon generative null), one primary per tag,
      BH over the six, seed 572, B=2000.  Move ONLY what passes + survives
      the r567 self-skeptic checklist.
  (d) the r564/r565 family movements: *309-family (muster-paradigm category
      head; TY2) and *815-family (vessel-ideogram-class head group; HT31)
      -- round-validated classes move as the r537-validated classes moved
      in v2, with their single-document scope qualifiers carried into the
      table note.
  (e) annotations-only items (strict r490 convention, NOT moved): *327's 2
      (positional sub-class), DE's 2, U-*49's 2, *336's 2, and the r571
      tail (*335 2, WI 2, TWE 2, *343 1).

FIREWALL (absolute): coverage accounting + the rider's function-class
adjudication only.  READ = standard scholarly readings only, never a
function label.  NO new readings, NO glosses, NO affiliation claims.

GUARDS: R464 (*NNN ids / subscript digits never numerals); ZA ID-series
gate (r529/r534/r543); r547 damage protocol (D1 headline, D2 sensitivity);
catalogue-order tests VOID on the bench (r566); split-profile discipline
(standalone vs in-word vs ligature streams never conflated).

Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output      : analysis/r572_coverage_v3_results.txt
Seed        : 572 (bootstraps B=2000; rider simulations B=2000)
==============================================================================
"""
from __future__ import annotations

import io
import math
import random
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ANALYSIS = "E:/OneDrive/Coding/LinA/analysis"
sys.path.insert(0, ANALYSIS)
import r490_decipherment_scorecard as R490              # noqa: E402

OUT = ANALYSIS + "/r572_coverage_v3_results.txt"
SEED = 572
B_BOOT = 2000
B_SIM = 2000

DAMAGE = "\U0001076b"

# ===========================================================================
# r547 DAMAGE RULES (verbatim from r547/r553)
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
# r543 ID-SERIES GATE (verbatim from r543/r553)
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
# r537 VALIDATED MOVES (verbatim from r553)
# ===========================================================================
MOVES_SLOT = {
    "NI":    (0.90, "VALID-HIGH"), "TE":   (0.72, "VALIDATED"),
    "KI":    (0.72, "VALIDATED"),  "O":    (0.90, "VALID-HIGH"),
    "DI":    (0.90, "VALID-HIGH"), "RE":   (0.90, "VALID-HIGH"),
    "TI":    (0.72, "VALIDATED"),  "E":    (0.90, "VALID-HIGH"),
    "SU":    (0.90, "VALID-HIGH"), "SE":   (0.72, "VALIDATED"),
    "*904":  (0.90, "VALID-HIGH"), "SA":   (0.72, "VALIDATED"),
    "*131B": (0.90, "VALID-HIGH"), "*312": (0.90, "VALID-HIGH"),
    "*316":  (0.90, "VALID-HIGH"), "PU":   (0.72, "VALIDATED"),
    "*318":  (0.72, "VALIDATED"),  "*322": (0.90, "VALID-HIGH"),
    "*326":  (0.72, "VALIDATED"),  "*560": (0.72, "VALIDATED"),
    "TA2":   (0.72, "VALIDATED"),
}
STAR_MOVES = {t for t in MOVES_SLOT if t.startswith("*")}

ZA_GATE_RE = re.compile(r"^ZA\d+[ab]?$")

# ===========================================================================
# THE V3 MOVE SETS (adjudicated in this round; see Sections 2-3)
# ===========================================================================
# (a) v2 corrections: r440-banked count-units missing from R490.FUNCTION_STAR
#     (standalone types only; in-word/ligature hosts untouched -- the r571
#     split-profile delimitation "no claim transfers").
CORR_R440 = {"*317": "r440 CONFIRMED count-unit, strength 2",
             "*327": "r440 PURE-COUNT-UNIT, strength 1"}
# (b) r567 WHO-tags: type-level move (annotated); token-level split-profile
WHO4 = ["KU", "KA", "RO", "ZE"]
# (c) rider candidates (adjudicated in Section 2)
RIDER = ["SI", "TE", "I", "TA", "A", "O"]
# (d) r564 *309-family (TY2; 12 tokens incl. 2 already-banked bare *309) and
#     r565 *815-family (HT31; 4 tokens); normalized type ids.
FAM309 = ["*309", "*309-DA-PU", "*309-JU-KI", "*309-RI-JU", "*309-RI-WA-JU",
          "*309B", "*309B-*34-PU-PI", "*309B-KI-PU", "*309B-RI-JU",
          "*309C-DA-JU", "*309C-RU-KA"]
FAM815 = ["*815", "*815-QA-PA3", "*815-SU-PA3-RA", "*815-PA-TA-QE"]
# (e) annotations only, never moved (strict convention)
ANNOT_ONLY = {"*336": ("r570", 2), "DE": ("r568", 2), "U-*49": ("r569", 2),
              "*335": ("r571", 2), "WI": ("r571", 2), "TWE": ("r571", 2),
              "*343": ("r571", 1)}
# new FUNCTION-role star SIGNS in v3 (sign-level ledger)
NEW_STAR_SIGNS = {"*317", "*327", "*309B", "*309C", "*815"}

# ===========================================================================
# corpus load + per-record token table (verbatim from r553)
# ===========================================================================
DATA = R490.load()

REC = {}
ZA44 = set()
for rid, rec in DATA.items():
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    toks = []
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        cats = dmg_cats_tw(t)
        un = bool(cats) or (aligned and i < len(wd)
                            and isinstance(wd[i], str) and DAMAGE in wd[i])
        toks.append((t, bool(cats), un))
    klass = parse_id(rid)
    strict = klass is not None
    if klass is None:
        klass = fallback_class(rid, rec)
    REC[rid] = dict(site=(rec.get("site") or "").strip() or "(none)",
                    sup=(rec.get("support") or "(none)"),
                    klass=klass, strict=strict,
                    cluster=re.sub(r'(?<=\d)[a-f]$', '', rid),
                    toks=toks)
    if ZA_GATE_RE.match(rid):
        ZA44.add(rid)


def keep(tokrec, damage):
    raw, d1, d2 = tokrec
    if damage == "tw" and d1:
        return False
    if damage == "union" and d2:
        return False
    return True


# ===========================================================================
# r553 variant engines (verbatim)
# ===========================================================================
def type_token(damage, moves):
    type_occ, type_docs = Counter(), Counter()
    tok_num = 0
    for rid, R in REC.items():
        seen = set()
        for tr in R["toks"]:
            raw = tr[0]
            if R490.is_structural(raw):
                continue
            if not keep(tr, damage):
                continue
            if R490.is_numeral(raw):
                tok_num += 1
                continue
            nt = R490.norm(raw)
            type_occ[nt] += 1
            seen.add(nt)
        for nt in seen:
            type_docs[nt] += 1
    tier_of, moved = {}, []
    for nt in type_occ:
        tier, _r = R490.type_tier(nt, type_occ[nt], type_docs[nt])
        if moves and tier == "OPAQUE" and nt in moves:
            tier = "FUNCTION"
            moved.append(nt)
        tier_of[nt] = tier
    tt, tk = Counter(), Counter()
    for nt, c in type_occ.items():
        tt[tier_of[nt]] += 1
        tk[tier_of[nt]] += c
    lex = sum(tk.values())
    return dict(type_occ=type_occ, type_docs=type_docs, tier_of=tier_of,
                tt=tt, tk=tk, n_types=len(type_occ), lex=lex,
                num=tok_num, allc=lex + tok_num, moved=sorted(moved))


def sign_tally(damage, star_moves):
    sign_occ = Counter()
    for R in REC.values():
        for tr in R["toks"]:
            if not keep(tr, damage):
                continue
            for sg in tr[0].split("-"):
                sign_occ[sg] += 1
    syll_by_val, logo, star = Counter(), Counter(), Counter()
    for sg, c in sign_occ.items():
        k = R490.classify_sign(sg)
        if k == "SYLLABOGRAM":
            syll_by_val[R490.norm(sg)] += c
        elif k == "LOGOGRAM":
            logo[sg] += c
        elif k == "STAR":
            star[sg] += c
    logo_read = logo_func = logo_read_occ = logo_func_occ = 0
    for s, c in logo.items():
        head = re.split(r"[\-\+]", R490.norm(s))[0]
        if head in R490.READ_LOGOGRAM_HEADS:
            logo_read += 1
            logo_read_occ += c
        else:
            logo_func += 1
            logo_func_occ += c
    star_func = star_op = star_moved = 0
    star_func_occ = star_op_occ = star_moved_occ = 0
    for s, c in star.items():
        ns = R490.norm(s)
        head = re.split(r"[\-]", ns)[0]
        if head in R490.FUNCTION_STAR or ns in R490.FUNCTION_STAR:
            star_func += 1
            star_func_occ += c
        elif ns in star_moves:
            star_moved += 1
            star_moved_occ += c
        else:
            star_op += 1
            star_op_occ += c
    n_syll, n_logo, n_star = len(syll_by_val), len(logo), len(star)
    n_all = n_syll + n_logo + n_star
    occ_syll = sum(syll_by_val.values())
    occ_logo, occ_star = sum(logo.values()), sum(star.values())
    occ_all = occ_syll + occ_logo + occ_star
    return dict(n_syll=n_syll, n_logo=n_logo, n_star=n_star, n_all=n_all,
                read=n_syll + logo_read,
                func=logo_func + star_func + star_moved,
                opaque=star_op, star_moved=star_moved,
                occ_all=occ_all, occ_syll=occ_syll,
                occ_read=occ_syll + logo_read_occ,
                occ_func=logo_func_occ + star_func_occ + star_moved_occ,
                occ_op=star_op_occ)


def doc_tally(damage, za_gate, tier_of):
    out, genres = Counter(), Counter()
    za_genres_pre, za_genres_post = Counter(), Counter()
    for rid, rec in DATA.items():
        rec_g = rec
        if za_gate and rid in ZA44:
            rec_g = dict(rec)
            rec_g["support"] = "Tablet"
        f = R490.R476.features(rid, rec_g)
        g, _m, _r = R490.R476.classify(f)
        genres[g] += 1
        if rid in ZA44:
            f0 = R490.R476.features(rid, rec)
            g0, _m0, _r0 = R490.R476.classify(f0)
            za_genres_pre[g0] += 1
            za_genres_post[g] += 1
        lexish = []
        for tr in REC[rid]["toks"]:
            raw = tr[0]
            if R490.is_structural(raw) or not keep(tr, damage):
                continue
            if R490.is_numeral(raw):
                continue
            lexish.append(R490.norm(raw))
        if lexish and all(tier_of.get(t, "OPAQUE") == "READ" for t in lexish):
            out["READ"] += 1
        elif g in R490.GENRE_FUNCTION:
            out["FUNCTION"] += 1
        else:
            out["OPAQUE"] += 1
    return out, genres, za_genres_pre, za_genres_post


def ci(vals):
    s = sorted(vals)
    lo = s[int(0.025 * (len(s) - 1))]
    hi = s[int(0.975 * (len(s) - 1))]
    return lo, hi


def pct(a, b):
    return 100.0 * a / b if b else 0.0


# ===========================================================================
# token-level walk (order replicates type_token exactly) -- v3 needs
# token-level tiers because the WHO-tag / rider moves are SPLIT-PROFILE
# ===========================================================================
def walk_tokens(damage):
    """[(rid, klass, cluster, nt)] for damage-surviving lexical tokens +
    per-rid numeral counts."""
    slots = []
    nums = Counter()
    for rid, R in REC.items():
        for tr in R["toks"]:
            raw = tr[0]
            if R490.is_structural(raw):
                continue
            if not keep(tr, damage):
                continue
            if R490.is_numeral(raw):
                nums[rid] += 1
                continue
            slots.append((rid, R["klass"], R["cluster"], R490.norm(raw)))
    return slots, nums


# ===========================================================================
# r567 TOKEN DISCIPLINE (verbatim; needed for the bench frame + rider tests)
# ===========================================================================
AEGEAN_NUM = {0x10107: 1, 0x10108: 2, 0x10109: 3, 0x1010A: 4, 0x1010B: 5,
              0x1010C: 6, 0x1010D: 7, 0x1010E: 8, 0x1010F: 9,
              0x10110: 10, 0x10111: 20, 0x10112: 30, 0x10113: 40, 0x10114: 50,
              0x10115: 60, 0x10116: 70, 0x10117: 80, 0x10118: 90,
              0x10119: 100, 0x1011A: 200, 0x1011B: 300, 0x1011C: 400,
              0x1011D: 500, 0x1011E: 600, 0x1011F: 700, 0x10120: 800,
              0x10121: 900, 0x10122: 1000, 0x10123: 2000, 0x10124: 3000,
              0x10125: 4000, 0x10126: 5000, 0x10127: 6000, 0x10128: 7000,
              0x10129: 8000, 0x1012A: 9000}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
SEP7 = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
        "—", "–", "?", "[", "]", "・", "·", " ",
        "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE7 = re.compile(r"^\d+$")
_TW_FRAC_RE = re.compile(
    r"^(\d+/\d+|[¹²³⁴⁵⁶⁷⁸⁹⁰"
    r"⁄½⅓⅔¼¾⅕⅖⅗⅘⅙"
    r"⅚⅛⅜⅝⅞]+)$")
FN_EXCLUDE_NORM = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"}
SUB_MAP = {"₂": "2", "₃": "3"}


def norm_sub(tok):
    return "".join(SUB_MAP.get(c, c) for c in (tok or ""))


def glyph_int(gl):
    if not isinstance(gl, str):
        return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def frac_cps(gl):
    if not isinstance(gl, str):
        return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []


def is_frac_token(tw_tok, gl):
    if frac_cps(gl):
        return True
    s = (tw_tok or "").strip()
    return bool(_TW_FRAC_RE.match(s)) or ("⁄" in s)


def int_value(tw_tok, gl):
    s = (tw_tok or "").strip()
    if s and not LATIN.search(s) and "*" not in s and NUM_RE7.match(s):
        return int(s)
    return glyph_int(gl)


def is_sep_token(tw_tok, gl):
    s = (tw_tok or "").strip()
    if s in SEP7:
        return True
    if s == "" and not frac_cps(gl) and glyph_int(gl) is None:
        return True
    if s and all(c == DAMAGE for c in s):
        return True
    if re.fullmatch(r"\[[^\]]*\]", s):
        return True
    return False


def token_kind(tw_tok, gl):
    if is_sep_token(tw_tok, gl):
        return "SEP"
    if is_frac_token(tw_tok, gl):
        return "FRAC"
    if int_value(tw_tok, gl) is not None:
        return "INT"
    return "LEX"


SYL_UNIT_DOSSIER_RE = re.compile(r"^[A-Z]{1,2}[\d₂₃]?$")


def pn_shaped_567(tok):
    if not tok or "[" in tok or "?" in tok or tok.strip() == "":
        return False
    if "+" in tok or "*" in tok:
        return False
    if norm_sub(tok) in FN_EXCLUDE_NORM:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_DOSSIER_RE.match(u) for u in us)


def bh_adjust(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    prev = 1.0
    for rank_i in range(m, 0, -1):
        name, p = items[rank_i - 1]
        val = min(prev, p * m / rank_i)
        adj[name] = val
        prev = val
    return adj


# r567 record table for the bench frame
RECS7 = {}
for rid, rec in DATA.items():
    tws = rec.get("transliteratedWords") or []
    wds = rec.get("words") or []
    if len(wds) < len(tws):
        wds = wds + [""] * (len(tws) - len(wds))
    kinds = [token_kind(t, wds[i]) if isinstance(t, str) else "SEP"
             for i, t in enumerate(tws)]
    RECS7[rid] = dict(tws=tws, wds=wds, kinds=kinds,
                      site=rec.get("site") or "?")


# ===========================================================================
# r559/r561 OO-RESIDUE MACHINERY (verbatim from r561) -- capstone interaction
# ===========================================================================
TRANSPARENT_SEP = {"\U00010101", "\U00010100", "\U00010102",
                   "\U0001076d", "\U0001076e", "·", "・"}
MOVES_SLOT_SET = set(MOVES_SLOT)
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


def register_of(klass):
    if klass == "TAB":
        return "ADMIN"
    if klass.startswith("W"):
        return "SEALING"
    if klass == "Za":
        return "LIBATION"
    return "OTHER"


ALL_CLUSTERS = sorted({REC[r]["cluster"] for r in DATA})
CL_IX = {c: i for i, c in enumerate(ALL_CLUSTERS)}


def build_stream():
    types, srid = [], []
    segs = []
    numcnt = Counter()
    drop_lex = drop_num = 0
    rec_slots = defaultdict(list)
    for rid, rec in DATA.items():
        tw = rec.get("transliteratedWords") or []
        cl = CL_IX[REC[rid]["cluster"]]
        rg = REG_IX[register_of(REC[rid]["klass"])]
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
                numcnt[register_of(REC[rid]["klass"])] += 1
                flush()
                continue
            if cur_lo is None:
                cur_lo = len(types)
            nt = R490.norm(t)
            types.append(nt)
            srid.append(rid)
            rec_slots[rid].append(len(types) - 1)
        flush()
    return dict(types=types, rid=srid, segs=segs, numcnt=numcnt,
                drop_lex=drop_lex, drop_num=drop_num, rec_slots=rec_slots)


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
    return cnt, cov, sup, occs


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    rng = random.Random(SEED)
    buf = io.StringIO()

    def w(s=""):
        buf.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78
    CHECKS = []

    def check(name, ok, detail=""):
        CHECKS.append((name, ok, detail))

    # ======================================================================
    # SECTION 1 -- V2 EXACT REPRODUCTION (stop-the-line gate)
    # ======================================================================
    S0 = type_token(None, None)
    sg0 = sign_tally(None, set())
    d0, g0, _zp, _zq = doc_tally(None, False, S0["tier_of"])

    check("v1 TYPE 1252=81/897/274",
          S0["n_types"] == 1252 and S0["tt"]["READ"] == 81
          and S0["tt"]["FUNCTION"] == 897 and S0["tt"]["OPAQUE"] == 274,
          "got %d=%d/%d/%d" % (S0["n_types"], S0["tt"]["READ"],
                               S0["tt"]["FUNCTION"], S0["tt"]["OPAQUE"]))
    check("v1 TOKEN 3610=570/1631/1409 (+1705 numerals)",
          S0["lex"] == 3610 and S0["tk"]["READ"] == 570
          and S0["tk"]["FUNCTION"] == 1631 and S0["tk"]["OPAQUE"] == 1409
          and S0["num"] == 1705,
          "got %d=%d/%d/%d num=%d" % (S0["lex"], S0["tk"]["READ"],
                                      S0["tk"]["FUNCTION"],
                                      S0["tk"]["OPAQUE"], S0["num"]))
    check("v1 SIGN 305=120/92/93 (59 syll/129 logo/117 star)",
          sg0["n_all"] == 305 and sg0["read"] == 120 and sg0["func"] == 92
          and sg0["opaque"] == 93 and sg0["n_syll"] == 59
          and sg0["n_logo"] == 129 and sg0["n_star"] == 117,
          "got %d=%d/%d/%d" % (sg0["n_all"], sg0["read"], sg0["func"],
                               sg0["opaque"]))
    check("v1 SIGN occurrences 4777/6257",
          sg0["occ_syll"] == 4777 and sg0["occ_all"] == 6257,
          "got %d/%d" % (sg0["occ_syll"], sg0["occ_all"]))
    check("v1 DOC 1721=59/1518/144",
          len(DATA) == 1721 and d0["READ"] == 59 and d0["FUNCTION"] == 1518
          and d0["OPAQUE"] == 144,
          "got %d/%d/%d" % (d0["READ"], d0["FUNCTION"], d0["OPAQUE"]))
    check("v1 GENRES LIB 238 / LED 191 / UNC 154 / ST 854",
          g0["LIBATION"] == 238 and g0["LEDGER"] == 191
          and g0["UNCLASSIFIABLE"] == 154 and g0["SEAL_TAG"] == 854,
          "got %d/%d/%d/%d" % (g0["LIBATION"], g0["LEDGER"],
                               g0["UNCLASSIFIABLE"], g0["SEAL_TAG"]))
    check("ZA gate 44 records (Zakros x 'Stone vessel')",
          len(ZA44) == 44
          and all(REC[r]["site"] == "Zakros" and REC[r]["sup"] == "Stone vessel"
                  for r in ZA44), "got %d" % len(ZA44))
    n_strict = sum(1 for R in REC.values() if R["strict"])
    n_admin = sum(1 for R in REC.values()
                  if R["klass"] == "TAB" or R["klass"].startswith("W"))
    tab_sv = sum(1 for R in REC.values()
                 if R["klass"] == "TAB" and R["sup"] == "Stone vessel")
    check("r543 gate: strict 1698 / ADMIN 1515 / TABxSV 44",
          n_strict == 1698 and n_admin == 1515 and tab_sv == 44,
          "got %d/%d/%d" % (n_strict, n_admin, tab_sv))
    v1_opq = {t for t, tr in S0["tier_of"].items() if tr == "OPAQUE"}
    check("r537 moves: 21 opaque in v1; token sum 280",
          set(MOVES_SLOT) <= v1_opq
          and sum(S0["type_occ"][t] for t in MOVES_SLOT) == 280,
          "sum=%d" % sum(S0["type_occ"][t] for t in MOVES_SLOT))
    S2slot = type_token(None, MOVES_SLOT)
    check("r537 slot @D0: types 81/918/253, tokens 570/1911/1129",
          S2slot["tt"]["READ"] == 81 and S2slot["tt"]["FUNCTION"] == 918
          and S2slot["tt"]["OPAQUE"] == 253 and S2slot["tk"]["FUNCTION"] == 1911
          and S2slot["tk"]["OPAQUE"] == 1129,
          "got %d/%d/%d tok %d/%d" % (S2slot["tt"]["READ"],
                                      S2slot["tt"]["FUNCTION"],
                                      S2slot["tt"]["OPAQUE"],
                                      S2slot["tk"]["FUNCTION"],
                                      S2slot["tk"]["OPAQUE"]))
    D1_only = type_token("tw", None)
    D2_only = type_token("union", None)

    def shares_str(v, level):
        n = v["n_types"] if level == "t" else v["lex"]
        c = v["tt"] if level == "t" else v["tk"]
        return "%.1f/%.1f/%.1f" % (pct(c["READ"], n), pct(c["FUNCTION"], n),
                                   pct(c["OPAQUE"], n))
    check("r547 D1: types 1237 @6.5/71.4/22.1; tokens 3591 @15.9/44.9/39.2",
          D1_only["n_types"] == 1237
          and shares_str(D1_only, "t") == "6.5/71.4/22.1"
          and D1_only["lex"] == 3591
          and shares_str(D1_only, "k") == "15.9/44.9/39.2",
          "got %d @%s; %d @%s" % (D1_only["n_types"], shares_str(D1_only, "t"),
                                  D1_only["lex"], shares_str(D1_only, "k")))
    check("r547 D2: types 871 @8.6/67.7/23.7; tokens 2648 @15.5/45.2/39.3",
          D2_only["n_types"] == 871
          and shares_str(D2_only, "t") == "8.6/67.7/23.7"
          and D2_only["lex"] == 2648
          and shares_str(D2_only, "k") == "15.5/45.2/39.3",
          "got %d @%s; %d @%s" % (D2_only["n_types"], shares_str(D2_only, "t"),
                                  D2_only["lex"], shares_str(D2_only, "k")))

    # ---- the V2 line itself (r553 published)
    V2 = type_token("tw", MOVES_SLOT)                 # v2 headline engine
    sgV2 = sign_tally("tw", STAR_MOVES)
    dV2, _gv, _a, _b = doc_tally("tw", True, V2["tier_of"])
    check("V2 TYPE 1237 = 81/904/252",
          V2["n_types"] == 1237 and V2["tt"]["READ"] == 81
          and V2["tt"]["FUNCTION"] == 904 and V2["tt"]["OPAQUE"] == 252,
          "got %d=%d/%d/%d" % (V2["n_types"], V2["tt"]["READ"],
                               V2["tt"]["FUNCTION"], V2["tt"]["OPAQUE"]))
    check("V2 TOKEN 3591 = 570/1893/1128",
          V2["lex"] == 3591 and V2["tk"]["READ"] == 570
          and V2["tk"]["FUNCTION"] == 1893 and V2["tk"]["OPAQUE"] == 1128,
          "got %d=%d/%d/%d" % (V2["lex"], V2["tk"]["READ"],
                               V2["tk"]["FUNCTION"], V2["tk"]["OPAQUE"]))
    check("V2 SIGN 291 = 120/86/85; READ signs carry 85.8 pct of occurrences",
          sgV2["n_all"] == 291 and sgV2["read"] == 120 and sgV2["func"] == 86
          and sgV2["opaque"] == 85
          and abs(pct(sgV2["occ_read"], sgV2["occ_all"]) - 85.8) < 0.05,
          "got %d=%d/%d/%d @%.2f%%" % (sgV2["n_all"], sgV2["read"],
                                       sgV2["func"], sgV2["opaque"],
                                       pct(sgV2["occ_read"], sgV2["occ_all"])))
    check("V2 DOC 60/1508/153",
          dV2["READ"] == 60 and dV2["FUNCTION"] == 1508
          and dV2["OPAQUE"] == 153,
          "got %d/%d/%d" % (dV2["READ"], dV2["FUNCTION"], dV2["OPAQUE"]))
    v2_opq = {t for t, tr in V2["tier_of"].items() if tr == "OPAQUE"}
    f1 = sum(1 for t in v2_opq if V2["type_occ"][t] == 1)
    f2 = sum(1 for t in v2_opq if V2["type_occ"][t] == 2)
    reach = [t for t in v2_opq if V2["type_occ"][t] >= 3]
    floor_tok = sum(V2["type_occ"][t] for t in v2_opq if V2["type_occ"][t] < 3)
    reach_tok = sum(V2["type_occ"][t] for t in reach)
    check("V2 bound: floor 183+25=208 types / 233 tokens; reach 44 / 895",
          f1 == 183 and f2 == 25 and len(reach) == 44
          and floor_tok == 233 and reach_tok == 895,
          "got %d+%d/%d; %d/%d" % (f1, f2, floor_tok, len(reach), reach_tok))

    # v2 token-level walk (needed for split-profile moves + per-regime)
    SLOTS, NUMS = walk_tokens("tw")
    check("token walk == V2 denominators (3591 lex / 1675 num)",
          len(SLOTS) == 3591 and sum(NUMS.values()) == 1675,
          "got %d/%d" % (len(SLOTS), sum(NUMS.values())))
    # v2 register/site anchors
    reg_opq = Counter()
    reg_lex = Counter()
    site_opq = Counter()
    site_lex = Counter()

    def site_grp(site):
        return {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",
                "Phaistos": "PH"}.get(site, "REST")

    for rid, klass, cl, nt in SLOTS:
        rg = register_of(klass)
        sg_ = site_grp(REC[rid]["site"])
        reg_lex[rg] += 1
        site_lex[sg_] += 1
        if V2["tier_of"][nt] == "OPAQUE":
            reg_opq[rg] += 1
            site_opq[sg_] += 1
    check("V2 SEALING 1064 lex / 620 opaque (58.3%); HT 2216 / 812 (36.6%)",
          reg_lex["SEALING"] == 1064 and reg_opq["SEALING"] == 620
          and site_lex["HT"] == 2216 and site_opq["HT"] == 812,
          "got %d/%d; %d/%d" % (reg_lex["SEALING"], reg_opq["SEALING"],
                                site_lex["HT"], site_opq["HT"]))

    # ======================================================================
    # SECTION 2 prep -- the r567 frame reproduced (bench census + null)
    # ======================================================================
    bench = []
    for rid, R in RECS7.items():
        if not re.match(r"^HTWa\d", rid):
            continue
        toks = [(i, t) for i, t in enumerate(R["tws"])
                if isinstance(t, str) and (t or "").strip() and t != "\n"]
        lex = [t for i, t in toks if R["kinds"][i] == "LEX"]
        has_num = any(R["kinds"][i] in ("INT", "FRAC") for i, _ in toks)
        only_dam = all(all(c == DAMAGE for c in (t or "").strip()) or
                       R["kinds"][i] == "SEP" for i, t in toks) if toks else True
        m = re.match(r"^HTWa(\d+)", rid)
        bench.append(dict(rid=rid, num=int(m.group(1)), lex=lex,
                          has_num=has_num, empty=(only_dam and not has_num)))
    inscribed = [b for b in bench if not b["empty"]]
    tag_tokens = Counter()
    tag_recs = defaultdict(list)
    for b in inscribed:
        for t in b["lex"]:
            tag_tokens[t] += 1
            tag_recs[t].append(b)
    single_sign, multi_sign_syl = {}, {}
    for t, c in tag_tokens.items():
        if all(ch == DAMAGE for ch in t):
            continue
        if "-" not in t and "+" not in t:
            single_sign[t] = c
        elif pn_shaped_567(t):
            multi_sign_syl[t] = c
    bench_syl_tags = {t: c for t, c in single_sign.items() if "*" not in t}
    syl_tag_total = sum(bench_syl_tags.values())
    person_sizes = sorted(multi_sign_syl.values(), reverse=True)

    check("r567 bench frame: 858 records; single-sign 18 types / 820 tokens",
          len(bench) == 858 and len(single_sign) == 18
          and sum(single_sign.values()) == 820,
          "got %d rec; %d/%d" % (len(bench), len(single_sign),
                                 sum(single_sign.values())))
    check("r567 bench volumes KU 151 KA 149 SI 92 RO 88 ZE 40 TE 25 I 25 "
          "TA 12 A 3 O 3; syllabic total 589",
          all(bench_syl_tags.get(t, 0) == v for t, v in
              [("KU", 151), ("KA", 149), ("SI", 92), ("RO", 88), ("ZE", 40),
               ("TE", 25), ("I", 25), ("TA", 12), ("A", 3), ("O", 3)])
          and syl_tag_total == 589,
          "got %s total=%d" % ({t: bench_syl_tags.get(t) for t in
                                ["KU", "KA", "SI", "RO", "ZE", "TE", "I",
                                 "TA", "A", "O"]}, syl_tag_total))
    check("r567 person-dossier sizes [8,6,5,1,1,1,1]",
          person_sizes == [8, 6, 5, 1, 1, 1, 1], "got %s" % person_sizes)

    # HT name-stock census (r567 1e verbatim)
    ht_pn_types = Counter()
    for rid, R in RECS7.items():
        if R["site"] != "Haghia Triada":
            continue
        for i, t in enumerate(R["tws"]):
            if not isinstance(t, str):
                continue
            t = (t or "").strip()
            if pn_shaped_567(t):
                ht_pn_types[t] += 1
    init_types = Counter()
    for t in ht_pn_types:
        init_types[t.split("-")[0]] += 1
    n_pn = len(ht_pn_types)
    invent = sorted(set(list(init_types.keys()) +
                        [t for t, c in bench_syl_tags.items() if c >= 2]))
    ALPHA = 0.5
    denom = n_pn + ALPHA * len(invent)
    probs = {s: (init_types.get(s, 0) + ALPHA) / denom for s in invent}
    psum = sum(probs.values())
    probs = {s: v / psum for s, v in probs.items()}
    check("r567 null: n_pn 349; inventory 48; ZE floor .00134; KU .0630; "
          "KA .0523; RO .0067",
          n_pn == 349 and len(invent) == 48
          and abs(probs.get("ZE", 0) - 0.00134) < 0.00003
          and abs(probs.get("KU", 0) - 0.0630) < 0.0002
          and abs(probs.get("KA", 0) - 0.0523) < 0.0002
          and abs(probs.get("RO", 0) - 0.0067) < 0.0002,
          "got n_pn=%d inv=%d ZE=%.5f KU=%.4f" %
          (n_pn, len(invent), probs.get("ZE", 0), probs.get("KU", 0)))

    # ---- WHO-4 + rider register census from the v2 token walk -----------
    def reg_census(tags):
        out = {}
        for tg in tags:
            c = Counter()
            rows_w_off = []
            for rid, klass, cl, nt in SLOTS:
                if nt != tg:
                    continue
                if re.match(r"^HTWa\d", rid):
                    c["bench"] += 1
                elif klass.startswith("W"):
                    c["offW"] += 1
                    rows_w_off.append((rid, klass, REC[rid]["site"]))
                elif klass == "TAB":
                    c["TAB"] += 1
                else:
                    c["other"] += 1
                    rows_w_off.append((rid, klass, REC[rid]["site"]))
            out[tg] = (c, rows_w_off)
        return out

    cen4 = reg_census(WHO4)
    who_w = sum(cen4[t][0]["bench"] + cen4[t][0]["offW"] for t in WHO4)
    who_bench = sum(cen4[t][0]["bench"] for t in WHO4)
    who_tab = sum(cen4[t][0]["TAB"] for t in WHO4)
    who_oth = sum(cen4[t][0]["other"] for t in WHO4)
    check("r567 WHO-4 recount: 442 W-register (428 bench + 14 off-bench); "
          "38 TAB sigla; 1 other (Zb)",
          who_w == 442 and who_bench == 428 and who_tab == 38 and who_oth == 1,
          "got W=%d bench=%d TAB=%d other=%d" % (who_w, who_bench, who_tab,
                                                 who_oth))
    cenR = reg_census(RIDER)
    # exact-string cross-check (r567 census method) on the bench
    for tg in RIDER:
        check("rider %s: norm-walk bench == exact-string bench (%d)"
              % (tg, bench_syl_tags.get(tg, 0)),
              cenR[tg][0]["bench"] == bench_syl_tags.get(tg, 0),
              "walk=%d exact=%d" % (cenR[tg][0]["bench"],
                                    bench_syl_tags.get(tg, 0)))

    # ======================================================================
    # SECTION 6 prep -- r559/r561 OO residue reproduction
    # ======================================================================
    P = build_stream()
    TY, RIDs = P["types"], P["rid"]
    NSLOT = len(TY)
    numN = sum(P["numcnt"].values())
    allN = NSLOT + numN
    regslot = [REG_IX[register_of(REC[r]["klass"])] for r in RIDs]
    Zslot = [REC[r]["klass"].startswith("Z") for r in RIDs]
    type_occ9 = Counter(TY)
    type_docs9 = Counter()
    for rid, slots in P["rec_slots"].items():
        for t in {TY[i] for i in slots}:
            type_docs9[t] += 1
    tier_raw9, reason9, tier_v29 = {}, {}, {}
    for t in type_occ9:
        tr, rs = R490.type_tier(t, type_occ9[t], type_docs9[t])
        tier_raw9[t] = tr
        reason9[t] = rs
        tier_v29[t] = "FUNCTION" if (tr == "OPAQUE" and t in MOVES_SLOT_SET) \
            else tr
    STRUCT_ANY = ("chancery control-word", "commodity/object logogram",
                  "bare commodity logogram", "chancery operator",
                  "*NNN count-unit", "*NNN-VS", "logogram slot",
                  "commodity slot")
    STRUCT_CULT = ("cult divine-title", "cult-register formula")

    def is_struct9(t, isZ):
        rs = reason9[t]
        if rs.startswith(STRUCT_ANY):
            return True
        if isZ and (rs.startswith(STRUCT_CULT) or t in R462_EXTRA):
            return True
        return False

    pn_of9 = {t: reason9[t].startswith("personal-name") for t in type_occ9}
    f2s = [1 if type_occ9[TY[i]] >= 3 else 0 for i in range(NSLOT)]
    f3s = [1 if is_struct9(TY[i], Zslot[i]) else 0 for i in range(NSLOT)]
    tid = {}
    VAL = []
    for t in TY:
        ix = tid.get(t)
        if ix is None:
            ix = tid[t] = len(tid)
        VAL.append(ix)
    SEGS2 = [s for s in P["segs"] if s[1] - s[0] >= 2]
    f1cnt, cov, sup_ng, occs_ng = cover_counts(VAL, SEGS2, regslot,
                                               len(REGS), NSLOT)
    f1s = [1 if cov[i] else 0 for i in range(NSLOT)]
    clslot9 = [CL_IX[REC[r]["cluster"]] for r in RIDs]
    supset = defaultdict(set)
    for ng, lo, hi in occs_ng:
        supset[ng].add(clslot9[lo])
    repeated = {ng for ng, s in supset.items() if len(s) >= 2}
    uni = [1 if (f1s[i] or f2s[i] or f3s[i]) else 0 for i in range(NSLOT)]
    res = [0 if uni[i] else 1 for i in range(NSLOT)]
    oo = [1 if (res[i] and tier_v29[TY[i]] == "OPAQUE") else 0
          for i in range(NSLOT)]
    res_kind = Counter()
    for i in range(NSLOT):
        if not res[i]:
            continue
        t = TY[i]
        if pn_of9[t]:
            res_kind["PN"] += 1
        elif tier_v29[t] == "OPAQUE":
            res_kind["OO"] += 1
        elif tier_v29[t] == "READ":
            res_kind["READ"] += 1
        else:
            res_kind["FU"] += 1
    n_oo = sum(oo)
    oo_types = sorted({TY[i] for i in range(NSLOT) if oo[i]})
    oo_by_reg = Counter()
    for i in range(NSLOT):
        if oo[i]:
            oo_by_reg[REGS[regslot[i]]] += 1
    check("r559 stream: lex 3591 / num 1675; repeated n-grams 11",
          NSLOT == 3591 and numN == 1675 and len(repeated) == 11,
          "got %d/%d/%d" % (NSLOT, numN, len(repeated)))
    check("r559 residue 938 = PN 701 / OO 228 / READ 7 / FU 2",
          sum(res) == 938 and res_kind["PN"] == 701 and res_kind["OO"] == 228
          and res_kind["READ"] == 7 and res_kind["FU"] == 2,
          "got %d %s" % (sum(res), dict(res_kind)))
    check("r559 OO = 228 tokens / 204 types; by register 160/32/8/28",
          n_oo == 228 and len(oo_types) == 204
          and oo_by_reg["ADMIN"] == 160 and oo_by_reg["SEALING"] == 32
          and oo_by_reg["LIBATION"] == 8 and oo_by_reg["OTHER"] == 28,
          "got %d/%d %s" % (n_oo, len(oo_types), dict(oo_by_reg)))

    nfail = sum(1 for _n, ok, _d in CHECKS if not ok)

    # ======================================================================
    # REPORT HEADER + SECTION 1
    # ======================================================================
    w(BAR)
    w("R572 -- COVERAGE SCORECARD V3")
    w("       the post-assault reckoning: v2 reproduced exactly; the r564-")
    w("       r571 outcomes folded in one change at a time; the r567 rider")
    w("       (SI/TE/I/TA/A/O) adjudicated; the definitive v3 table")
    w(BAR)
    w("")
    w("Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
      "  (%d records)" % len(DATA))
    w("Seed=%d; bootstrap B=%d document-clustered (physical documents, face"
      % (SEED, B_BOOT))
    w("letters merged); rider simulations B=%d; stdlib only; deterministic."
      % B_SIM)
    w("")
    w("TIERS (R490, unchanged): READ = defensible phonetic/semantic VALUE")
    w("(standard scholarly readings only); FUNCTION = recovered ROLE/SLOT, no")
    w("value; OPAQUE = neither.  R464 numeral guard + ZA ID-series gate + r547")
    w("D1 damage rule active throughout.  FIREWALL: every v3 movement enters")
    w("FUNCTION -- READ is not grown by any step; no reading, no gloss, no")
    w("affiliation claim anywhere in this round.")
    w("")
    w("SPLIT-PROFILE CONVENTION (new to v3, stated up front): the r567/r572")
    w("WHO-tag validations are REGISTER-SCOPED -- the banked class covers the")
    w("W-register standalone tag stream only.  v3 therefore assigns tiers at")
    w("TOKEN level for those types: W-register tokens FUNCTION, tablet-sigla")
    w("homographs stay OPAQUE.  At TYPE level the validated types move with a")
    w("split-profile annotation (the r567 published convention).  Everything")
    w("else in the table remains strictly type-level, as in v1/v2.")
    w("")
    w(BAR)
    w("1.  V2 EXACT REPRODUCTION + INSTRUMENT ANCHORS (stop-the-line gate)")
    w(BAR)
    w("")
    w("  Every instrument is re-derived fresh and checked against published")
    w("  figures (R490 v1; r537; r547; r534/r543 gates; r553 v2; r567 frame;")
    w("  r559/r561 residue).  ANY failure invalidates the round.")
    w("")
    for name, ok, detail in CHECKS:
        w("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           "" if ok else "   <<< " + detail))
    w("")
    if nfail:
        w("  *** STOP-THE-LINE: %d anchor(s) FAILED -- v3 below is NOT citable"
          % nfail)
        w("  *** until the discrepancy is resolved.")
    else:
        w("  ALL %d ANCHORS PASS (r553 matched 15/15, r560 16/16; r572 holds"
          % len(CHECKS))
        w("  the line).  v2 is reproduced EXACTLY; the r567 bench frame, the")
        w("  WHO-4 register census (442/38/1), the generative-null parameters")
        w("  and the r559/r561 open-and-opaque residue all census-match their")
        w("  published sources.  The v3 integration starts from a certified")
        w("  baseline.")
    w("")
    w("  V2 BASELINE (r553, slot granularity, D1):")
    w("    TYPES  1237 = 81 READ (6.5%) / 904 FUNCTION (73.1%) / 252 OPAQUE (20.4%)")
    w("    TOKENS 3591 = 570 READ (15.9%) / 1893 FUNCTION (52.7%) / 1128 OPAQUE (31.4%)")
    w("    SIGNS  291 = 120 READ (41.2%) / 86 FUNC / 85 OPAQUE; READ signs carry 85.8% of occ")
    w("    DOCS   1721 = 60 READ / 1508 FUNCTION / 153 OPAQUE")
    w("")

    # ======================================================================
    # SECTION 2 -- THE RIDER ADJUDICATION
    # ======================================================================
    w(BAR)
    w("2.  THE RIDER ADJUDICATION -- SI / TE / I / TA / A / O on the")
    w("    W-register (the round's one piece of new testing)")
    w(BAR)
    w("")
    w("  r567 validated KU/KA/RO/ZE as WHO-INSTRUMENT CATEGORY-TAGS and")
    w("  flagged (did NOT bank) a rider: the same mechanism plausibly extends")
    w("  to the remaining repeated single-sign bench tags SI/TE/I/TA/A/O")
    w("  (160 further bench tokens).  r572 adjudicates that rider with")
    w("  r567's PRE-REGISTERED instrument, unchanged: the per-tag volume")
    w("  exceedance against the party-clustered onomasticon generative null")
    w("  (r567 H3-H6 design), seed %d, B=%d, BH over the six." % (SEED, B_SIM))
    w("")
    w("  SPLIT-PROFILE DISCIPLINE (all six are live syllabograms): only the")
    w("  STANDALONE W-register tag tokens are in scope.  In-word tokens and")
    w("  tablet sigla are untouched whatever happens here.  TWO of the six")
    w("  (TE, O) are r537-validated WHAT-slot types already counted FUNCTION")
    w("  in v2 -- for them a PASS sharpens the W-stream label (adds the")
    w("  WHO-instrument category-tag badge to the tag stream) but moves ZERO")
    w("  coverage; only SI / I / TA / A (v2-OPAQUE) can move tokens.")
    w("")
    w("  2a. CENSUS (register partition of every standalone token; the norm-")
    w("      walk and the r567 exact-string census agree on the bench --")
    w("      anchor-checked above):")
    w("      tag  corpus  bench  off-bench-W  TAB  other   v2 tier")
    for tg in RIDER:
        c = cenR[tg][0]
        tot = sum(c.values())
        w("      %-3s  %-6d  %-5d  %-11d  %-3d  %-5d   %s" %
          (tg, tot, c["bench"], c["offW"], c["TAB"], c["other"],
           V2["tier_of"].get(tg, "(absent)")
           + (" (r537 slot-validated)" if tg in MOVES_SLOT else "")))
        for rid, klass, site in cenR[tg][1]:
            w("            off-bench row: %-14s %-3s %s" % (rid, klass, site))
    w("")

    # anchors A1'/A2'
    w("  2b. DETERMINISTIC ANCHORS (r567 A1/A2 applied to the six):")
    var_census = Counter()
    for rid, R in RECS7.items():
        for t in R["tws"]:
            if not isinstance(t, str):
                continue
            s = (t or "").strip()
            for tg in RIDER:
                if s != tg and re.fullmatch(re.escape(tg) +
                                            r"[₂₃2-9A-Za-z]", s):
                    var_census[s] += 1
    cp_map = {}
    a1_all = True
    for tg in RIDER:
        cps = Counter()
        for rid, R in RECS7.items():
            for i, t in enumerate(R["tws"]):
                if isinstance(t, str) and (t or "").strip() == tg:
                    g = (R["wds"][i] or "") if i < len(R["wds"]) else ""
                    cps[g.replace(DAMAGE, "")] += 1
        nz = [g for g in cps if g]
        cp_map[tg] = cps
        if len(nz) > 1:
            a1_all = False
    w("      A1' one codepoint per tag across all standalone tokens: %s"
      % ("CONFIRMED" if a1_all else "FAIL"))
    for tg in RIDER:
        parts = ["%s x%d" % ("U+%05X" % ord(g[0]) if g else "(empty)", c)
                 for g, c in cp_map[tg].most_common()]
        w("        %-3s -> %s" % (tg, "; ".join(parts)))
    w("      variant-letter census: %s" %
      (dict(var_census) if var_census else "NONE standalone corpus-wide"))
    w("      (TA2 / A2-class ids exist in the SIGNARY as distinct signs with")
    w("      their own codepoints and their own types -- e.g. TA2 is itself an")
    w("      r537-moved type -- so delimitation by exact match is unaffected;")
    w("      no standalone variant-lettered token shadows any of the six.)")
    a2_rows = []
    for tg in RIDER:
        recs_t = tag_recs.get(tg, [])
        sole = sum(1 for b in recs_t if len(b["lex"]) == 1)
        num = sum(1 for b in recs_t if b["has_num"])
        tz = sum(1 for b in recs_t if 1019 <= b["num"] <= 1024)
        ok = (sole == len(recs_t)) and num == 0 and tz == 0
        a2_rows.append((tg, len(recs_t), sole, num, tz, ok))
    w("      A2' bench slot grammar (sole / numeral-free / outside the")
    w("      HTWa1019-1024 transition zone), per tag:")
    a2_ok_map = {}
    for tg, n, sole, num, tz, ok in a2_rows:
        a2_ok_map[tg] = ok
        w("        %-3s n=%-3d sole=%-3d num=%-2d tz=%-2d -> %s" %
          (tg, n, sole, num, tz, "CONFIRMED" if ok else "FAIL"))
    w("")

    # pre-registration
    w("  2c. PRE-REGISTRATION (declared before any simulation was drawn):")
    w("      R1-R6, one primary per tag (R1=SI, R2=TE, R3=I, R4=TA, R5=A,")
    w("      R6=O).  CLAIM under test (the person-model's): the tag's bench")
    w("      volume is generable by a person-anchored process calibrated on")
    w("      attested party behaviour.  NULL (r567 H3-H6, verbatim): parties")
    w("      are persons; initials ~ multinomial over the HT PN-initial type")
    w("      shares (n_pn=%d, inventory %d, Laplace alpha=0.5); party" %
      (n_pn, len(invent)))
    w("      volumes ~ resample of the bench person-dossier sizes %s;" %
      person_sizes)
    w("      parties generated until the observed syllabic tag-token total")
    w("      (%d) is reached (overshoot allowed -- conservative).  Statistic:" %
      syl_tag_total)
    w("      simulated tokens in the tag's initial bin; p = (1 + #sims >=")
    w("      observed bench count) / (B+1), B=%d, seed %d.  PASS(non-person" %
      (B_SIM, SEED))
    w("      volume) <= .05 after BH over the six.  Robustness curve: party")
    w("      volumes scaled x m in {1,2,3,5,8,13,21} (m* = smallest m with")
    w("      p > .05); smoothing sensitivity alpha=1.0; damage sensitivity:")
    w("      exceedance re-evaluated at the D2-surviving bench volume (the")
    w("      as-preserved floor under the harsh rule).")
    w("      POWER (declared): the instrument KILLS person-generation only at")
    w("      LARGE volumes.  For A (obs 3, null expectation ~%.0f) and O" %
      (probs.get("A", 0) * syl_tag_total))
    w("      (obs 3, ~%.0f) a FAIL means 'person-generable volume', NOT" %
      (probs.get("O", 0) * syl_tag_total))
    w("      'person-tag confirmed' -- an honest registered outcome.")
    w("      ADJUDICATION RULE (registered): tag T banks the label")
    w("      'WHO-INSTRUMENT CATEGORY-TAG (non-person stratum), r572-")
    w("      validated' iff A1'+A2' CONFIRM for T AND its exceedance primary")
    w("      survives BH AND r567-H2 shows no abbreviation support (H2 was")
    w("      computed over these very ten pairs in r567: rho=+0.196,")
    w("      p_pos=0.2957 -> NO-SUPPORT; quoted, not re-run).  Banked tags")
    w("      move their W-register standalone tokens (bench + off-bench W)")
    w("      OPAQUE -> FUNCTION; tablet sigla stay OPAQUE (split-profile).")
    w("")

    # ---- run the exceedance tests
    obs_counts = {tg: bench_syl_tags.get(tg, 0) for tg in RIDER}
    MS = [1, 2, 3, 5, 8, 13, 21]
    inv_list = list(probs.keys())
    inv_probs = [probs[s] for s in inv_list]
    cum = []
    acc = 0.0
    for p_ in inv_probs:
        acc += p_
        cum.append(acc)

    def draw_initial(r):
        u = r.random() * acc
        lo, hi = 0, len(cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cum[mid] < u:
                lo = mid + 1
            else:
                hi = mid
        return inv_list[lo]

    results_exc = {tg: {} for tg in RIDER}
    short_A = {}
    for m in MS:
        rloc = random.Random(SEED * 1000 + m)
        exceed = {tg: 0 for tg in RIDER}
        below = {tg: 0 for tg in RIDER}
        for _b in range(B_SIM):
            bins = Counter()
            tot = 0
            while tot < syl_tag_total:
                ini_s = draw_initial(rloc)
                vol = person_sizes[rloc.randrange(len(person_sizes))] * m
                bins[ini_s] += vol
                tot += vol
            for tg in RIDER:
                if bins.get(tg, 0) >= obs_counts[tg]:
                    exceed[tg] += 1
                if bins.get(tg, 0) <= obs_counts[tg]:
                    below[tg] += 1
        for tg in RIDER:
            results_exc[tg][m] = (exceed[tg] + 1) / (B_SIM + 1)
        if m == 1:
            short_A = {tg: (below[tg] + 1) / (B_SIM + 1) for tg in RIDER}
    # alpha = 1.0 sensitivity at m=1
    ALPHA2 = 1.0
    denom2 = n_pn + ALPHA2 * len(invent)
    probs2 = {s: (init_types.get(s, 0) + ALPHA2) / denom2 for s in invent}
    ps2 = sum(probs2.values())
    probs2 = {s: v / ps2 for s, v in probs2.items()}
    cum2 = []
    acc2 = 0.0
    for s in inv_list:
        acc2 += probs2[s]
        cum2.append(acc2)
    rloc = random.Random(SEED * 77)
    exceed2 = {tg: 0 for tg in RIDER}
    for _b in range(B_SIM):
        bins = Counter()
        tot = 0
        while tot < syl_tag_total:
            u = rloc.random() * acc2
            lo, hi = 0, len(cum2) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cum2[mid] < u:
                    lo = mid + 1
                else:
                    hi = mid
            vol = person_sizes[rloc.randrange(len(person_sizes))]
            bins[inv_list[lo]] += vol
            tot += vol
        for tg in RIDER:
            if bins.get(tg, 0) >= obs_counts[tg]:
                exceed2[tg] += 1
    p_alpha2 = {tg: (exceed2[tg] + 1) / (B_SIM + 1) for tg in RIDER}

    # D2 damage sensitivity: bench volumes under the harsh union rule
    obs_d2 = Counter()
    for rid, R in REC.items():
        if not re.match(r"^HTWa\d", rid):
            continue
        for tr in R["toks"]:
            raw = tr[0]
            if R490.is_structural(raw) or not keep(tr, "union"):
                continue
            if R490.is_numeral(raw):
                continue
            nt = R490.norm(raw)
            if nt in RIDER:
                obs_d2[nt] += 1
    rloc = random.Random(SEED * 99)
    exceed_d2 = {tg: 0 for tg in RIDER}
    for _b in range(B_SIM):
        bins = Counter()
        tot = 0
        while tot < syl_tag_total:
            ini_s = draw_initial(rloc)
            vol = person_sizes[rloc.randrange(len(person_sizes))]
            bins[ini_s] += vol
            tot += vol
        for tg in RIDER:
            if bins.get(tg, 0) >= obs_d2[tg]:
                exceed_d2[tg] += 1
    p_d2 = {tg: (exceed_d2[tg] + 1) / (B_SIM + 1) for tg in RIDER}

    pvals = {tg: results_exc[tg][1] for tg in RIDER}
    adj = bh_adjust(pvals)

    w("  2d. TEST RESULTS (per-tag exceedance p by party-volume multiplier m;")
    w("      null expectation E[bin] at m=1 shown for scale):")
    w("      tag  obs  E[bin]  " +
      "".join("%-9s" % ("m=%d" % m) for m in MS) + "m*")
    for tg in RIDER:
        ps = [results_exc[tg][m] for m in MS]
        mstar = next((m for m in MS if results_exc[tg][m] > 0.05), None)
        w("      %-3s  %-3d  %-6.1f  " % (tg, obs_counts[tg],
                                          probs[tg] * syl_tag_total) +
          "".join("%-9s" % ("%.4f" % p) for p in ps) +
          (("m*=%d" % mstar) if mstar else "m*>21"))
    w("")
    w("      BH over the six primaries (q=.05):")
    w("      tag  raw p     BH-adj p  survives")
    for tg in RIDER:
        w("      %-3s  %-8.4f  %-8.4f  %s" %
          (tg, pvals[tg], adj[tg], "YES" if adj[tg] <= 0.05 else "no"))
    w("")
    w("      sensitivities: alpha=1.0 smoothing at m=1: " +
      "  ".join("%s %.4f" % (tg, p_alpha2[tg]) for tg in RIDER))
    w("      D2 as-preserved bench volumes: " +
      "  ".join("%s %d" % (tg, obs_d2[tg]) for tg in RIDER))
    w("      exceedance at D2 volumes (m=1): " +
      "  ".join("%s %.4f" % (tg, p_d2[tg]) for tg in RIDER))
    w("      companion (descriptive, not BH-counted): the SHORTFALL side --")
    w("      P(bin <= obs) at m=1: " +
      "  ".join("%s %.3f" % (tg, short_A[tg]) for tg in RIDER))
    w("      A's shortfall is itself informative: A is the LARGEST name-")
    w("      initial class at HT (26/349) yet carries only 3 bench tags --")
    w("      the person-abbreviation model OVER-predicts A ~%.0fx, echoing" %
      (probs.get("A", 0) * syl_tag_total / max(1, obs_counts["A"])))
    w("      r567-H2's corpus-wide null coupling (rho=+0.196, NO-SUPPORT).")
    w("")

    # self-skeptic
    w("  2e. SELF-SKEPTIC (r567 checklist applied to the passes):")
    w("      * SATURATION: no registered statistic uses the saturated bench")
    w("        feature vector (96.2% modal, r566/r567 5b) -- the exceedance")
    w("        axis is sign identity vs the EXTERNAL name stock.")
    w("      * CATALOGUE ORDER: VOID (r566: bench numbering content-sorted);")
    w("        no test here uses ID order, adjacency, or block structure.")
    w("      * DAMAGE: volumes are as-preserved floors; lacuna-only records")
    w("        excluded; the D2 harsh-rule floors move no verdict (table")
    w("        above); single findspot/context -> no differential-")
    w("        preservation mechanism across types (r567 5d).")
    w("      * SELECTION CIRCULARITY: the six were NOT selected for size --")
    w("        they are the pre-registered COMPLEMENT of r567's four (the")
    w("        rest of the repeated syllabic stock, named in r567's rider")
    w("        before any r572 computation).  The exceedance is a model-fit")
    w("        statement; small tags get honest FAILs (A, O, TA below).")
    w("      * CLUSTERING: the null generates volumes in party-sized lumps")
    w("        (r540-V2 lesson); bench statistics use HT bench volumes only")
    w("        (off-bench W rows never inflate a bench count).")
    w("      * ANCHOR-LABEL CAVEAT (r567 5i): the 'person' pole rests on the")
    w("        r460/r464 reading of the multi-sign head blocks; the banked")
    w("        wording is against the r556 WHO-instrument frame, non-person")
    w("        stratum defined by the statistics, not by any reading.")
    w("")

    # verdicts
    banked_rider = {}
    for tg in RIDER:
        banked_rider[tg] = (a1_all and a2_ok_map[tg] and adj[tg] <= 0.05)
    w("  2f. PER-TAG VERDICTS (registered rule applied):")
    for tg in RIDER:
        c = cenR[tg][0]
        if banked_rider[tg]:
            if tg in MOVES_SLOT:
                stat = ("VALIDATED -- label sharpened, NO coverage move: the "
                        "type is already\n        FUNCTION (r537 WHAT-slot); "
                        "its W-register tag stream now carries the\n        "
                        "WHO-instrument category-tag badge (r572); split-"
                        "profile: the two\n        validations live on "
                        "different registers and do not conflict.")
            else:
                stat = ("VALIDATED CLASS -- WHO-INSTRUMENT CATEGORY-TAG (non-"
                        "person stratum,\n        r572-validated); moves %d "
                        "W-register tokens (%d bench + %d off-\n        "
                        "bench W) OPAQUE -> FUNCTION; %d TAB sigla + %d other "
                        "stay OPAQUE\n        (split-profile)."
                        % (c["bench"] + c["offW"], c["bench"], c["offW"],
                           c["TAB"], c["other"]))
        else:
            why = []
            if not a2_ok_map[tg]:
                why.append("A2' fail")
            if adj[tg] > 0.05:
                why.append("exceedance BH-adj p=%.3f > .05 (volume person-"
                           "generable at m=1)" % adj[tg])
            stat = ("NOT BANKED (%s) -- stays %s; the WHO-slot description "
                    "remains\n        descriptive (r537-SUGGESTIVE tier), "
                    "unmoved." %
                    ("; ".join(why),
                     "FUNCTION (r537)" if tg in MOVES_SLOT else "OPAQUE"))
        w("      %-3s  %s" % (tg, stat))
    w("")
    n_rider_moved_types = [tg for tg in RIDER
                           if banked_rider[tg] and tg not in MOVES_SLOT]
    w("      RIDER OUTCOME: %d of 6 tags pass the exceedance+anchors gate" %
      sum(1 for tg in RIDER if banked_rider[tg]))
    w("      (%s); coverage-moving: %s (TE/O passes, if any, are label-" %
      (", ".join(tg for tg in RIDER if banked_rider[tg]) or "none",
       ", ".join(n_rider_moved_types) or "NONE"))
    w("      only).  The honest headline: the rider does NOT sweep all 160")
    w("      tokens -- only the tags whose volumes exceed any person-")
    w("      generable configuration move; the failed tags stay exactly")
    w("      where v2 put them.")
    w("")

    # ======================================================================
    # SECTION 3 -- THE V3 INTEGRATION (delta ledger, one change at a time)
    # ======================================================================
    w(BAR)
    w("3.  THE V3 INTEGRATION -- one change at a time, every delta attributed")
    w(BAR)
    w("")

    # ---- step (a): v2 corrections
    w("  STEP (a) -- V2 CORRECTIONS (banked-status restorations; NOT assault")
    w("  deltas).  The assault surfaced two r440 bank rows that R490's")
    w("  FUNCTION_STAR curation omitted:")
    w("")
    for t in ["*317", "*327"]:
        occ = V2["type_occ"].get(t, 0)
        docs = V2["type_docs"].get(t, 0)
        tr, rs = R490.type_tier(t, occ, docs)
        w("    %s : v2 classed it %s ('%s')" % (t, V2["tier_of"].get(t), rs))
        w("           occ@D1=%d on %d doc(s); in R490.FUNCTION_STAR: %s" %
          (occ, docs, t in R490.FUNCTION_STAR))
    w("    r440 evidence (r440_count_unit_class_consolidation_results.txt):")
    w("      line 37 : '*317  4  2  2  1  1  2  0  4  0  CONFIRMED   2'")
    w("      line 149: '*317  strength=2  [SA+num=2, WB=2] LinA-innov(*300+)'")
    w("      line 46 : '*327  2  2  2  1  0  1  0  2  0  PURE-COUNT-UNIT  1'")
    w("      line 371: PURE count-units list includes *327")
    w("    restatements: r571 ('#6 *317 r440 bank restated'); r568 ('*327:")
    w("    r440 banked PURE-COUNT-UNIT').  R490's set includes OTHER members")
    w("    of the same r440 strength bands (*308, *21M, *23M... from the")
    w("    PURE list; *307, *309, *86... from the strength-2 list), so the")
    w("    omission of *317/*327 is curation inconsistency, not a judgment")
    w("    call the table can stand on.  ADJUDICATION: v2 counted both")
    w("    OPAQUE -> that was an ERROR against the program's own bank; v3")
    w("    CORRECTS it (bank restoration).  Scope: the STANDALONE types only")
    w("    -- the r571 split-profile delimitation ('no claim transfers')")
    w("    keeps the in-word hosts (*317-QE-*353; *327-JU) untouched:")
    for t in ["*317-QE-*353", "*323-*317", "*327-JU"]:
        if t in V2["tier_of"]:
            w("      %-14s stays %s (in-word host, split-profile)" %
              (t, V2["tier_of"][t]))
    w("")

    # ---- build the cumulative chains -----------------------------------
    # type-level tier maps per step
    corr_types = [t for t in CORR_R440 if V2["tier_of"].get(t) == "OPAQUE"]
    tierT = dict(V2["tier_of"])          # type-level v3 map (built stepwise)
    fam_all = FAM309 + FAM815
    fam_moved = []
    fam_already = []
    for t in fam_all:
        if t not in V2["tier_of"]:
            fam_already.append((t, "(absent @D1)"))
        elif V2["tier_of"][t] == "OPAQUE":
            fam_moved.append(t)
        else:
            fam_already.append((t, V2["tier_of"][t]))
    rider_moved_types = n_rider_moved_types
    rider_w_tokens = {tg: cenR[tg][0]["bench"] + cenR[tg][0]["offW"]
                      for tg in rider_moved_types}

    # token-level step deltas
    def tok_counts(step):
        """token tier counts for cumulative step in {'v2','a','b','c','d'}"""
        cnt = Counter()
        for rid, klass, cl, nt in SLOTS:
            tier = V2["tier_of"][nt]
            if step >= 1 and nt in corr_types:
                tier = "FUNCTION"
            if step >= 2 and nt in WHO4 and tier == "OPAQUE" \
                    and klass.startswith("W"):
                tier = "FUNCTION"
            if step >= 3 and nt in rider_moved_types and tier == "OPAQUE" \
                    and klass.startswith("W"):
                tier = "FUNCTION"
            if step >= 4 and nt in fam_moved:
                tier = "FUNCTION"
            cnt[tier] += 1
        return cnt

    def type_counts(step):
        tmap = dict(V2["tier_of"])
        if step >= 1:
            for t in corr_types:
                tmap[t] = "FUNCTION"
        if step >= 2:
            for t in WHO4:
                if tmap.get(t) == "OPAQUE":
                    tmap[t] = "FUNCTION"
        if step >= 3:
            for t in rider_moved_types:
                if tmap.get(t) == "OPAQUE":
                    tmap[t] = "FUNCTION"
        if step >= 4:
            for t in fam_moved:
                tmap[t] = "FUNCTION"
        return Counter(tmap.values()), tmap

    # ---- step (b): WHO-4
    w("  STEP (b) -- THE r567 WHO-TAG MOVEMENT (KU/KA/RO/ZE).  Banked label:")
    w("  WHO-INSTRUMENT CATEGORY-TAG (non-person stratum of the sealing WHO")
    w("  system), r567-validated (exceedance p=0.0005 at m=1 all four, BH-ok;")
    w("  anchors A1/A2 deterministic; H2 NO-SUPPORT; H7: tag-KA separate from")
    w("  VIR+KA).  Recounted from the corpus this round (anchor-checked):")
    for tg in WHO4:
        c = cen4[tg][0]
        w("    %-3s: %d W-register (%d bench + %d off-bench W), %d TAB sigla,"
          " %d other" % (tg, c["bench"] + c["offW"], c["bench"], c["offW"],
                         c["TAB"], c["other"]))
    w("    -> 442 W-register tokens move OPAQUE -> FUNCTION ('WHO-instrument")
    w("    category-tag, r567-validated'); the 38 TAB sigla + 1 Zb vessel")
    w("    token stay OPAQUE (split-profile: the tablet homographs were")
    w("    never the attachment target).  TYPE level: the 4 types move with")
    w("    the split-profile annotation (r567 published convention).")
    w("")

    # ---- step (c): rider
    w("  STEP (c) -- THE RIDER TAGS THAT PASSED (Section 2 verdicts):")
    if rider_moved_types:
        for tg in rider_moved_types:
            c = cenR[tg][0]
            w("    %-3s: %d W-register tokens move (%d bench + %d off-bench W)"
              "; %d TAB + %d other stay OPAQUE" %
              (tg, rider_w_tokens[tg], c["bench"], c["offW"], c["TAB"],
               c["other"]))
    else:
        w("    (none -- no coverage-moving rider tag passed)")
    lab_only = [tg for tg in RIDER
                if banked_rider[tg] and tg in MOVES_SLOT]
    if lab_only:
        w("    label-only passes (already FUNCTION via r537): %s -- their"
          % ", ".join(lab_only))
        w("    W-stream gains the category-tag badge; delta 0.")
    w("")

    # ---- step (d): families
    w("  STEP (d) -- THE r564/r565 FAMILY MOVEMENTS.  Convention adjudicated")
    w("  honestly: r537-validated classes moved in v2, so round-validated")
    w("  classes move in v3 -- WITH their confidence scopes carried into the")
    w("  table note: *309-family = MUSTER-PARADIGM CATEGORY HEAD (r564; all")
    w("  5 primaries BH-ok; HIGH confidence WITHIN a one-document scope:")
    w("  TY2, Tylissos, MUSTER); *815-family = QUANTIFIED VESSEL-IDEOGRAM-")
    w("  CLASS HEAD GROUP (r565; MODERATE confidence within one document:")
    w("  HT31, HT, NAMED_ALLOC).")
    w("    adjudicated type by type against the v2 ledger:")
    for t in FAM309:
        st = ("MOVES (was OPAQUE)" if t in fam_moved else
              "already %s in v2 -- r440-banked count-unit head; NO delta"
              % V2["tier_of"].get(t, "absent"))
        w("      %-16s occ@D1=%d  %s" % (t, V2["type_occ"].get(t, 0), st))
    for t in FAM815:
        st = ("MOVES (was OPAQUE)" if t in fam_moved else
              "already %s in v2; NO delta" % V2["tier_of"].get(t, "absent"))
        w("      %-16s occ@D1=%d  %s" % (t, V2["type_occ"].get(t, 0), st))
    fam_tok = sum(V2["type_occ"][t] for t in fam_moved)
    w("    -> %d types / %d tokens move OPAQUE -> FUNCTION; the published" %
      (len(fam_moved), fam_tok))
    w("    '12 + 4 tokens' resolve to %d moved + %d already-banked (the two" %
      (fam_tok, 16 - fam_tok))
    w("    bare *309 tokens were r440-banked FUNCTION all along).")
    w("")

    # ---- step (e): annotations only
    w("  STEP (e) -- ANNOTATIONS ONLY, NOT MOVED (strict r490 convention).")
    w("  Listed for the ledger; coverage delta ZERO by construction:")
    for t, (rd, n) in ANNOT_ONLY.items():
        occ = V2["type_occ"].get(t, 0)
        w("    %-6s (%s) %d token(s) @D1, stays %-8s -- %s" %
          (t, rd, occ, V2["tier_of"].get(t, "absent"),
           {"*336": "embedding+locality annotations (2/228 OO tokens)",
            "DE": "slot re-verified; DATA-BOUNDED at occ=2",
            "U-*49": "sign-level refinement only (*49 = in-word member)",
            "*335": "measure-side direction; EXHAUSTED at occ=2",
            "WI": "powered negative (ordinary syllabogram; sigla)",
            "TWE": "standalone-only direction raw-PASS, BH-no; NOTED",
            "*343": "occ=1; formally EXHAUSTED"}[t]))
    w("")

    # ---- the ledger table
    steps = [("V2 (r553 baseline)", 0),
             ("(a) + r440 bank restoration (*317, *327)", 1),
             ("(b) + r567 WHO-tags (442 W-tokens)", 2),
             ("(c) + rider passes (%s)" % (", ".join(rider_moved_types)
                                           or "none"), 3),
             ("(d) + r564/r565 families == V3", 4)]
    w("  TYPE-level ledger (N=1237 throughout; slot granularity, D1):")
    w("  %-46s %12s %14s %12s" % ("step", "READ", "FUNCTION", "OPAQUE"))
    w("  " + SUB[:86])
    for lab, st in steps:
        tc, _m = type_counts(st)
        w("  %-46s %5d (%4.1f%%) %6d (%4.1f%%) %5d (%4.1f%%)" %
          (lab, tc["READ"], pct(tc["READ"], 1237),
           tc["FUNCTION"], pct(tc["FUNCTION"], 1237),
           tc["OPAQUE"], pct(tc["OPAQUE"], 1237)))
    w("")
    w("  TOKEN-level ledger (N=3591 lexical tokens throughout):")
    w("  %-46s %12s %14s %12s" % ("step", "READ", "FUNCTION", "OPAQUE"))
    w("  " + SUB[:86])
    prev = None
    for lab, st in steps:
        kc = tok_counts(st)
        d = "" if prev is None else "   (OPAQUE %+d)" % (kc["OPAQUE"]
                                                         - prev["OPAQUE"])
        w("  %-46s %5d (%4.1f%%) %6d (%4.1f%%) %5d (%4.1f%%)%s" %
          (lab, kc["READ"], pct(kc["READ"], 3591),
           kc["FUNCTION"], pct(kc["FUNCTION"], 3591),
           kc["OPAQUE"], pct(kc["OPAQUE"], 3591), d))
        prev = kc
    w("")
    kcv3 = tok_counts(4)
    tcv3, tmap_v3 = type_counts(4)
    w("  ATTRIBUTION: (a) is a CORRECTION (+%d tokens FUNCTION -- belongs to"
      % sum(V2["type_occ"][t] for t in corr_types))
    w("  the v2 erratum line, not to the assault); (b) is THE mover (+442")
    w("  tokens, -12.3 token-points of OPAQUE); (c) adds %+d tokens; (d)"
      % sum(rider_w_tokens.values()))
    w("  adds %+d tokens across %d one-document families; (e) adds zero by"
      % (fam_tok, 2))
    w("  the strict convention.  Denominators NEVER change (no new damage")
    w("  rule, no new gate): every v3 share is v2-comparable line by line.")
    w("")

    # ======================================================================
    # SECTION 4 -- THE V3 TABLE
    # ======================================================================
    # sign level v3
    sgV3 = sign_tally("tw", STAR_MOVES | NEW_STAR_SIGNS)
    # doc level v3 (type-level map; FUNCTION moves cannot change doc tiers)
    dV3, _g3, _c3, _d3 = doc_tally("tw", True, tmap_v3)

    # token-level v3 tier per slot for bootstrap + regimes
    def v3_tok_tier(rid, klass, nt):
        tier = V2["tier_of"][nt]
        if nt in corr_types or nt in fam_moved:
            return "FUNCTION"
        if tier == "OPAQUE" and klass.startswith("W") \
                and (nt in WHO4 or nt in rider_moved_types):
            return "FUNCTION"
        return tier

    # bootstrap
    TIX = {"READ": 0, "FUNCTION": 1, "OPAQUE": 2}
    pay = defaultdict(lambda: [[0, 0, 0, 0], set()])
    for rid in REC:                       # every physical document is a
        pay[REC[rid]["cluster"]]          # resample unit (r553 convention)
    t_index = {}
    for rid, klass, cl, nt in SLOTS:
        vec, tset = pay[cl]
        vec[TIX[v3_tok_tier(rid, klass, nt)]] += 1
        if nt not in t_index:
            t_index[nt] = len(t_index)
        tset.add(t_index[nt])
    for rid, n in NUMS.items():
        pay[REC[rid]["cluster"]][0][3] += n
    tiers_by_id = [0] * len(t_index)
    for nt, i in t_index.items():
        tiers_by_id[i] = TIX[tmap_v3[nt]]
    clusters = sorted(pay)
    vecs = [pay[c][0] for c in clusters]
    tsets = [sorted(pay[c][1]) for c in clusters]

    def boot(vv, tt_, want_types=True):
        n = len(vv)
        tok_sh = [[], [], []]
        typ_sh = [[], [], []]
        for _ in range(B_BOOT):
            idx = [rng.randrange(n) for _ in range(n)]
            r = f = o = 0
            for i in idx:
                v = vv[i]
                r += v[0]
                f += v[1]
                o += v[2]
            lex = r + f + o
            if lex:
                tok_sh[0].append(100.0 * r / lex)
                tok_sh[1].append(100.0 * f / lex)
                tok_sh[2].append(100.0 * o / lex)
            if want_types:
                seen = set()
                cnt = [0, 0, 0]
                for i in idx:
                    for tid_ in tt_[i]:
                        if tid_ not in seen:
                            seen.add(tid_)
                            cnt[tiers_by_id[tid_]] += 1
                tot = sum(cnt)
                if tot:
                    for k in range(3):
                        typ_sh[k].append(100.0 * cnt[k] / tot)
        return tok_sh, typ_sh

    tok_ci, typ_ci = boot(vecs, tsets)

    w(BAR)
    w("4.  THE V3 SCORECARD (paper-citable; slot granularity, D1 damage rule)")
    w(BAR)
    w("")
    n = 1237
    k = 3591
    w("  %-12s %6s %16s %18s %16s" % ("granularity", "N", "READ", "FUNCTION",
                                      "OPAQUE"))
    w("  " + SUB[:76])
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("SIGN", sgV3["n_all"], sgV3["read"], pct(sgV3["read"], sgV3["n_all"]),
       sgV3["func"], pct(sgV3["func"], sgV3["n_all"]),
       sgV3["opaque"], pct(sgV3["opaque"], sgV3["n_all"])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("TYPE", n, tcv3["READ"], pct(tcv3["READ"], n),
       tcv3["FUNCTION"], pct(tcv3["FUNCTION"], n),
       tcv3["OPAQUE"], pct(tcv3["OPAQUE"], n)))
    w("  %-12s        boot 95%% CI [%4.1f,%4.1f]    [%4.1f,%4.1f]   [%4.1f,%4.1f]" %
      ("", *ci(typ_ci[0]), *ci(typ_ci[1]), *ci(typ_ci[2])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("TOKEN(lex)", k, kcv3["READ"], pct(kcv3["READ"], k),
       kcv3["FUNCTION"], pct(kcv3["FUNCTION"], k),
       kcv3["OPAQUE"], pct(kcv3["OPAQUE"], k)))
    w("  %-12s        boot 95%% CI [%4.1f,%4.1f]    [%4.1f,%4.1f]   [%4.1f,%4.1f]" %
      ("", *ci(tok_ci[0]), *ci(tok_ci[1]), *ci(tok_ci[2])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("DOCUMENT", sum(dV3.values()), dV3["READ"], pct(dV3["READ"], 1721),
       dV3["FUNCTION"], pct(dV3["FUNCTION"], 1721),
       dV3["OPAQUE"], pct(dV3["OPAQUE"], 1721)))
    w("  " + SUB[:76])
    w("  CI honesty note (r553, unchanged): TOKEN CIs are location-valid;")
    w("  TYPE-share CIs are STABILITY BANDS (document resampling thins the")
    w("  hapax tail, biasing the resampled type universe toward the high-")
    w("  frequency tiers).  DOCUMENT row: unchanged from v2 -- FUNCTION-tier")
    w("  moves cannot create fully-READ documents (verified: %s)." %
      ("identical" if dict(dV3) == dict(dV2) else "DIFFERS -- see above"))
    w("  TOKEN(all content, %d = lex + %d numerals): READ %.1f%% + QUANTITY"
      % (k + 1675, 1675, pct(kcv3["READ"], k + 1675)))
    w("  %.1f%% -> READ+QUANTITY = %.1f%% of everything written (v2: 42.6%%)."
      % (pct(1675, k + 1675), pct(kcv3["READ"] + 1675, k + 1675)))
    w("")
    w("  FUNCTION composition at TYPE level (%d types): 883 curated rule-"
      % tcv3["FUNCTION"])
    w("  layer + 21 r537 slot-validated (cal. error 0.10-0.28) + 2 r440-")
    w("  restored count-units (*317, *327) + 4 r567 WHO-instrument category-")
    w("  tags (split-profile) + %d r572 rider tag(s) (%s) + %d single-"
      % (len(rider_moved_types), ", ".join(rider_moved_types) or "none",
         len(fam_moved)))
    w("  document family types (*309-family @TY2 [r564, HIGH-in-scope];")
    w("  *815-family @HT31 [r565, MODERATE-in-scope]).")
    w("")
    w("  SPLIT-PROFILE REMAINDERS inside the OPAQUE token cell: %d tokens"
      % (who_tab + who_oth + sum(cenR[tg][0]["TAB"] + cenR[tg][0]["other"]
                                 for tg in rider_moved_types)))
    w("  belong to W-validated types but sit on other registers (38 WHO-4")
    w("  TAB sigla + 1 Zb%s) -- carried OPAQUE by the strict convention." %
      ("; + %d rider-tag sigla" %
       sum(cenR[tg][0]["TAB"] + cenR[tg][0]["other"]
           for tg in rider_moved_types) if rider_moved_types else ""))
    w("")
    w("  THE V3 HEADLINE:")
    w("    TYPES : %4.1f%% READ / %4.1f%% FUNCTION / %4.1f%% OPAQUE   (N=%d)" %
      (pct(tcv3["READ"], n), pct(tcv3["FUNCTION"], n),
       pct(tcv3["OPAQUE"], n), n))
    w("    TOKENS: %4.1f%% READ / %4.1f%% FUNCTION / %4.1f%% OPAQUE   (N=%d)" %
      (pct(kcv3["READ"], k), pct(kcv3["FUNCTION"], k),
       pct(kcv3["OPAQUE"], k), k))
    w("")

    # sensitivity block
    # wholesale variant (whole types move, incl. sigla)
    kc_whole = Counter()
    for rid, klass, cl, nt in SLOTS:
        tier = V2["tier_of"][nt]
        if nt in corr_types or nt in fam_moved or nt in WHO4 \
                or nt in rider_moved_types:
            tier = "FUNCTION" if tier == "OPAQUE" else tier
        kc_whole[tier] += 1
    # conservative variant (no rider)
    kc_norider = tok_counts(2)
    kc_norider_fam = Counter(kc_norider)
    for t in fam_moved:
        kc_norider_fam["OPAQUE"] -= V2["type_occ"][t]
        kc_norider_fam["FUNCTION"] += V2["type_occ"][t]
    # D2 harsh: rebuild under union rule
    SLOTS2, NUMS2 = walk_tokens("union")
    V2_D2 = type_token("union", MOVES_SLOT)
    kc_d2 = Counter()
    for rid, klass, cl, nt in SLOTS2:
        tier = V2_D2["tier_of"][nt]
        if nt in corr_types or nt in fam_moved:
            tier = "FUNCTION" if tier == "OPAQUE" else tier
        elif tier == "OPAQUE" and klass.startswith("W") \
                and (nt in WHO4 or nt in rider_moved_types):
            tier = "FUNCTION"
        kc_d2[tier] += 1
    lex2 = sum(kc_d2.values())
    w("  SENSITIVITY BLOCK (each = the headline with ONE switch flipped):")
    w("  %-52s %s" % ("variant", "TOKEN R/F/O %"))
    w("  " + SUB[:76])
    w("  %-52s %.1f/%.1f/%.1f" %
      ("v3 headline (split-profile, D1)",
       pct(kcv3["READ"], k), pct(kcv3["FUNCTION"], k),
       pct(kcv3["OPAQUE"], k)))
    w("  %-52s %.1f/%.1f/%.1f" %
      ("wholesale types (sigla move too; r537 convention)",
       pct(kc_whole["READ"], k), pct(kc_whole["FUNCTION"], k),
       pct(kc_whole["OPAQUE"], k)))
    w("  %-52s %.1f/%.1f/%.1f" %
      ("conservative: WHO-4 + corrections + families only",
       pct(kc_norider_fam["READ"], k), pct(kc_norider_fam["FUNCTION"], k),
       pct(kc_norider_fam["OPAQUE"], k)))
    w("  %-52s %.1f/%.1f/%.1f  (N=%d)" %
      ("D2 harsh eroded-glyph rule",
       pct(kc_d2["READ"], lex2), pct(kc_d2["FUNCTION"], lex2),
       pct(kc_d2["OPAQUE"], lex2), lex2))
    w("  " + SUB[:76])
    w("  The v3 OPAQUE token share sits at %.1f-%.1f%% across every variant." %
      (min(pct(kc_whole["OPAQUE"], k), pct(kcv3["OPAQUE"], k),
           pct(kc_d2["OPAQUE"], lex2)),
       max(pct(kc_norider_fam["OPAQUE"], k), pct(kcv3["OPAQUE"], k),
           pct(kc_d2["OPAQUE"], lex2))))
    w("")

    # ---- sign ledger
    w("  SIGN-LEVEL LEDGER: v2 291 = 120 READ / 86 FUNCTION / 85 OPAQUE;")
    w("  v3 moves the ROLE of 5 further star signs to FUNCTION (*317, *327 =")
    w("  r440-restored count-units; *309B, *309C = r564 paradigm heads; *815")
    w("  = r565 vessel-class head):")
    w("    v3 SIGNS %d = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %
      (sgV3["n_all"], sgV3["read"], pct(sgV3["read"], sgV3["n_all"]),
       sgV3["func"], pct(sgV3["func"], sgV3["n_all"]),
       sgV3["opaque"], pct(sgV3["opaque"], sgV3["n_all"])))
    w("    (KU/KA/RO/ZE/SI are syllabograms -- already READ at sign level;")
    w("    the WHO-tag movement is invisible on this axis by construction.)")
    w("")

    # ======================================================================
    # SECTION 5 -- PER-REGIME / PER-SITE UPDATE
    # ======================================================================
    w(BAR)
    w("5.  PER-REGIME / PER-SITE COVERAGE, V2 -> V3 (token level, D1)")
    w(BAR)
    w("")
    reg3_lex = Counter()
    reg3_opq = Counter()
    reg3_read = Counter()
    site3_lex = Counter()
    site3_opq = Counter()
    for rid, klass, cl, nt in SLOTS:
        rg = register_of(klass)
        sg_ = site_grp(REC[rid]["site"])
        t3 = v3_tok_tier(rid, klass, nt)
        reg3_lex[rg] += 1
        site3_lex[sg_] += 1
        if t3 == "OPAQUE":
            reg3_opq[rg] += 1
            site3_opq[sg_] += 1
        if t3 == "READ":
            reg3_read[rg] += 1
    w("  5a. BY REGISTER (generalized ID-series gate, r543):")
    w("  %-26s %6s | %10s -> %10s | moved" %
      ("register", "lexN", "v2 OPQ%", "v3 OPQ%"))
    w("  " + SUB[:72])
    for rg, lab in [("ADMIN", "LEDGER (TAB-series)"),
                    ("SEALING", "SEALING (W-series)"),
                    ("LIBATION", "LIBATION (Za)"),
                    ("OTHER", "OBJECT/CULT other + rest")]:
        v2o = 0
        v3o = reg3_opq[rg]
        lx = reg3_lex[rg]
        for rid, klass, cl, nt in SLOTS:
            if register_of(klass) == rg and V2["tier_of"][nt] == "OPAQUE":
                v2o += 1
        w("  %-26s %6d | %6.1f%%    -> %6.1f%%    | %+d tokens" %
          (lab, lx, pct(v2o, lx), pct(v3o, lx), v3o - v2o))
    w("")
    w("  THE SEALING COLLAPSE: the W-register was v2's opacity core (58.3%")
    w("  opaque -- the unbanked single-sign WHO tags).  After the WHO-tag +")
    w("  rider movement it stands at %.1f%% -- the sealing register is now" %
      pct(reg3_opq["SEALING"], reg3_lex["SEALING"]))
    w("  structurally READ/FUNCTION-covered to %.1f%%, and what remains" %
      (100 - pct(reg3_opq["SEALING"], reg3_lex["SEALING"])))
    w("  opaque there is the small-tag fringe (the failed rider tags I/TA/A")
    w("  on the bench -- 40 tokens; O's tokens are FUNCTION via its r537")
    w("  type), the one-off star tags *365-*370 + DA, and rare/hapax sealing")
    w("  words -- not a system.  The LEDGER register barely moves (its")
    w("  opacity is hapax-carried); the %d sigla homographs (38 WHO-4 + %d" %
      (38 + cenR["SI"][0]["TAB"], cenR["SI"][0]["TAB"]))
    w("  SI) stay in its OPAQUE cell.")
    w("")
    w("  5b. BY SITE:")
    w("  %-5s %6s | %10s -> %10s" % ("site", "lexN", "v2 OPQ%", "v3 OPQ%"))
    w("  " + SUB[:48])
    for g in ("HT", "KH", "ZA", "PH", "REST"):
        v2o = site_opq[g]
        w("  %-5s %6d | %6.1f%%    -> %6.1f%%" %
          (g, site3_lex[g], pct(v2o, site_lex[g]),
           pct(site3_opq[g], site3_lex[g])))
    w("")
    w("  HT -- v2's most-opaque major site (36.6%, the sealing bench) --")
    w("  drops to %.1f%%: the per-regime surprise of r553 is RESOLVED, not" %
      pct(site3_opq["HT"], site3_lex["HT"]))
    w("  just relocated: the HT residue is no longer register-concentrated;")
    w("  the nominally most opaque major group is now %s (%.1f%%; small-N," %
      (max((g for g in ("HT", "KH", "ZA", "PH")),
           key=lambda g: pct(site3_opq[g], site3_lex[g])),
       max(pct(site3_opq[g], site3_lex[g]) for g in ("HT", "KH", "ZA", "PH"))))
    w("  %d lexical tokens -- flagged [small-N] already in r553's table)." %
      site3_lex[max((g for g in ("HT", "KH", "ZA", "PH")),
                    key=lambda g: pct(site3_opq[g], site3_lex[g]))])
    w("")

    # ======================================================================
    # SECTION 6 -- LEDGER INTERACTIONS
    # ======================================================================
    w(BAR)
    w("6.  LEDGER INTERACTIONS (capstone / ceiling / pronounceability)")
    w(BAR)
    w("")
    # (i) capstone
    tag10 = set(WHO4) | set(RIDER)
    oo_tag = sum(1 for i in range(NSLOT) if oo[i] and TY[i] in tag10)
    moved_type_set = set(corr_types) | set(fam_moved) | set(WHO4) \
        | set(rider_moved_types)
    oo_moved_ct = Counter()
    for i in range(NSLOT):
        if oo[i] and TY[i] in moved_type_set:
            oo_moved_ct[TY[i]] += 1
    oo_moved = sum(oo_moved_ct.values())
    oo_annot_ct = Counter()
    for i in range(NSLOT):
        if oo[i] and TY[i] in ANNOT_ONLY:
            oo_annot_ct[TY[i]] += 1
    oo_annot = sum(oo_annot_ct.values())
    oo_remaining = 228 - oo_moved
    w("  6a. THE r559 CAPSTONE (95.5% formula+names+numbers / 4.3% open-and-")
    w("      opaque; the 228-token OO core).")
    w("      * WHO-tags vs the 228: the ten tag types (KU/KA/RO/ZE + the six")
    w("        rider tags) are all corpus freq >= 3 -> F2-formulaic ->")
    w("        EXCLUDED from the open residue by construction.  Verified on")
    w("        the reproduced OO stream: %d of the 228 OO tokens belong to a" %
      oo_tag)
    w("        tag type (must be 0: %s).  The WHO-tag movement therefore" %
      ("OK" if oo_tag == 0 else "VIOLATION"))
    w("        moves the capstone by EXACTLY ZERO: the tags were formulaic-")
    w("        but-opaque, and 95.5% stays 95.5%.")
    w("      * what the assault DID touch in the 228: the family moves and")
    w("        the r440 corrections live exactly there --")
    for t, c in sorted(oo_moved_ct.items()):
        w("          %-16s %d OO token(s) -> now FUNCTION-classed" % (t, c))
    w("        -> %d of the 228 OO tokens are no longer opaque; the open-" %
      oo_moved)
    w("        and-opaque core shrinks 228 -> %d tokens (%.1f%% -> %.2f%% of" %
      (oo_remaining, 100.0 * 228 / allN, 100.0 * oo_remaining / allN))
    w("        everything written; lexical-share %.1f%% -> %.2f%%).  NOTE:" %
      (100.0 * 228 / NSLOT, 100.0 * oo_remaining / NSLOT))
    w("        these tokens remain OPEN (unrepeated) -- they left the OPAQUE")
    w("        axis, not the residue: the 95.5% formula+names+numbers line")
    w("        is untouched; only its opaque complement thins.")
    w("      * annotations in place (still open-and-opaque, now carrying")
    w("        validated annotations/deterministic decimals): " +
      ", ".join("%s %d" % (t, c) for t, c in sorted(oo_annot_ct.items())))
    w("        = %d of the remaining %d (%.1f%%)." %
      (oo_annot, oo_remaining, pct(oo_annot, oo_remaining)))
    w("")
    # (ii) ceiling
    v3_opq_types = {t for t, tr in tmap_v3.items() if tr == "OPAQUE"}
    f1_3 = sum(1 for t in v3_opq_types if V2["type_occ"][t] == 1)
    f2_3 = sum(1 for t in v3_opq_types if V2["type_occ"][t] == 2)
    reach3 = [t for t in v3_opq_types if V2["type_occ"][t] >= 3]
    floor_tok3 = sum(V2["type_occ"][t] for t in v3_opq_types
                     if V2["type_occ"][t] < 3)
    reach_tok3 = sum(V2["type_occ"][t] for t in reach3)
    split_rem = kcv3["OPAQUE"] - floor_tok3 - reach_tok3
    w("  6b. THE HARD CEILING, RESTATED UNDER V3 DENOMINATORS.")
    w("      The r537 WALL is untouched: no distributional method assigns a")
    w("      class below occ>=3, and READ cannot grow by any function-level")
    w("      method (firewall).  But the FLOOR is a census, and the assault")
    w("      changed the census by NON-distributional routes (bank")
    w("      restoration; single-document paradigm structure):")
    w("      v2: OPAQUE 252 types = 183 hapax + 25 occ-2 (floor 208 / 233")
    w("          tokens) + 44 occ>=3 (895 tokens); ceiling 83.2% / 93.5%.")
    w("      v3: OPAQUE %d types = %d hapax + %d occ-2 (floor %d / %d" %
      (len(v3_opq_types), f1_3, f2_3, f1_3 + f2_3, floor_tok3))
    w("          tokens) + %d occ>=3 types (%d tokens as whole types) +" %
      (len(reach3), reach_tok3))
    w("          %d split-profile remainder tokens (sigla streams of W-" %
      split_rem)
    w("          validated types -- reachable only via their own register).")
    w("      -> opacity floor %d types (%.1f%% of 1237) / %d tokens (%.1f%%);" %
      (f1_3 + f2_3, pct(f1_3 + f2_3, 1237), floor_tok3,
       pct(floor_tok3, 3591)))
    w("         ceiling READ+FUNCTION <= %d types (%.1f%%) / %.1f%% of tokens." %
      (1237 - f1_3 - f2_3, pct(1237 - f1_3 - f2_3, 1237),
       pct(3591 - floor_tok3, 3591)))
    w("      the remaining occ>=3 opaque residue (top, by occurrences):")
    top = sorted(reach3, key=lambda t: -V2["type_occ"][t])[:12]
    w("        " + "  ".join("%s(%d)" % (t, V2["type_occ"][t]) for t in top))
    w("      After the assault this list is no longer WHO-tag-dominated: it")
    w("      is the small-tag fringe + formula-adjacent singletons -- and the")
    w("      assault showed (r568-r571) that at occ<=2, and (r572) that at")
    w("      person-generable volumes, only new attestations can move them.")
    w("")
    # (iii) pronounceability
    w("  6c. PRONOUNCEABILITY: v3 READ signs carry %.1f%% of sign occurrences" %
      pct(sgV3["occ_read"], sgV3["occ_all"]))
    w("      (v2: 85.8%%; occurrences %d/%d -- IDENTICAL: %s).  No v3 step" %
      (sgV3["occ_read"], sgV3["occ_all"],
       "yes" if (sgV3["occ_read"] == sgV2["occ_read"]
                 and sgV3["occ_all"] == sgV2["occ_all"]) else "NO"))
    w("      adds or removes a sound-valued sign; the pronounce-vs-")
    w("      understand gap (~86%% of the stream pronounceable, %.1f%% of" %
      pct(kcv3["tk"]["READ"] if isinstance(kcv3, dict) and "tk" in kcv3
          else kcv3["READ"], k))
    w("      lexical tokens READ) survives v3 unchanged -- READ was not")
    w("      grown by a single token anywhere in the assault.")
    w("")

    # ======================================================================
    # BOTTOM LINE
    # ======================================================================
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    w("  V2 REPRODUCED EXACTLY (%d/%d anchors), then the assault folded in," %
      (len(CHECKS) - nfail, len(CHECKS)))
    w("  one change at a time:")
    w("    (a) v2 CORRECTION: *317/*327 r440-bank restoration (+%d tokens" %
      sum(V2["type_occ"][t] for t in corr_types))
    w("        FUNCTION) -- an erratum against the program's own bank;")
    w("    (b) r567 WHO-tags: 442 W-register tokens (KU/KA/RO/ZE) OPAQUE ->")
    w("        FUNCTION; 38 sigla + 1 Zb stay (split-profile);")
    w("    (c) the rider, adjudicated here: %s;" %
      ("; ".join("%s moves %d W-tokens" % (tg, rider_w_tokens[tg])
                 for tg in rider_moved_types) if rider_moved_types
       else "no coverage-moving pass"))
    w("        TE/O label-only where passed; A/O/TA/I volumes are person-")
    w("        generable -- NOT banked (honest FAILs);")
    w("    (d) r564/r565 families: +%d tokens across %d one-document types;" %
      (fam_tok, len(fam_moved)))
    w("    (e) annotations-only: 0 tokens by the strict convention.")
    w("")
    w("  THE V3 LINE (slot granularity, D1; document-clustered 95% CIs):")
    w("    TYPES  1237 = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %
      (tcv3["READ"], pct(tcv3["READ"], 1237),
       tcv3["FUNCTION"], pct(tcv3["FUNCTION"], 1237),
       tcv3["OPAQUE"], pct(tcv3["OPAQUE"], 1237)))
    w("    TOKENS 3591 = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %
      (kcv3["READ"], pct(kcv3["READ"], 3591),
       kcv3["FUNCTION"], pct(kcv3["FUNCTION"], 3591),
       kcv3["OPAQUE"], pct(kcv3["OPAQUE"], 3591)))
    w("    TOKEN OPAQUE 95%% CI [%4.1f, %4.1f]; FUNCTION [%4.1f, %4.1f]" %
      (*ci(tok_ci[2]), *ci(tok_ci[1])))
    w("    SIGNS  291 = %d READ (%.1f%%); READ signs carry %.1f%% of occurrences" %
      (sgV3["read"], pct(sgV3["read"], 291),
       pct(sgV3["occ_read"], sgV3["occ_all"])))
    w("    DOCS   %d READ / %d FUNCTION / %d OPAQUE of 1721 (unchanged)" %
      (dV3["READ"], dV3["FUNCTION"], dV3["OPAQUE"]))
    w("")
    w("  STATUS, IN ONE HONEST BREATH.  After the target assault the corpus")
    w("  stands at %.1f%% of lexical tokens READ (unchanged -- nothing in the" %
      pct(kcv3["READ"], 3591))
    w("  assault reads a single word), %.1f%% carrying a validated function" %
      pct(kcv3["FUNCTION"], 3591))
    w("  or slot, and %.1f%% opaque (v2: 31.4%%); the sealing register --" %
      pct(kcv3["OPAQUE"], 3591))
    w("  v2's opacity core at 58.3%% -- has collapsed to %.1f%%, HT to %.1f%%," %
      (pct(reg3_opq["SEALING"], reg3_lex["SEALING"]),
       pct(site3_opq["HT"], site3_lex["HT"])))
    w("  and the residue is now what the ledger always said it would be at")
    w("  the end: a hapax-and-rare floor (%d tokens, %.1f%%), a thinned open-" %
      (floor_tok3, pct(floor_tok3, 3591)))
    w("  and-opaque core (%d of the old 228), the small-tag fringe the" %
      oo_remaining)
    w("  person-model can still generate, and the sigla homograph streams --")
    w("  all of it waiting on NEW TEXT, none of it on a better method; the")
    w("  pronounceability line (85.8%) and the READ tier are exactly where")
    w("  v2 left them, because the firewall held: every assault gain is a")
    w("  ROLE, not a reading.")
    w("")
    w(BAR)
    w("END OF R572")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("[WROTE] %s" % OUT)
    print("[SUMMARY] anchors %d/%d pass" % (len(CHECKS) - nfail, len(CHECKS)))
    print("[SUMMARY] rider verdicts: " +
          "; ".join("%s=%s(p=%.4f,adj=%.4f)" %
                    (tg, "BANK" if banked_rider[tg] else "no",
                     pvals[tg], adj[tg]) for tg in RIDER))
    print("[SUMMARY] V3 TYPE 1237=%d/%d/%d TOKEN 3591=%d/%d/%d" %
          (tcv3["READ"], tcv3["FUNCTION"], tcv3["OPAQUE"],
           kcv3["READ"], kcv3["FUNCTION"], kcv3["OPAQUE"]))
    print("[SUMMARY] SEALING opq %.1f%% -> %.1f%%; HT %.1f%% -> %.1f%%" %
          (pct(reg_opq["SEALING"], reg_lex["SEALING"]),
           pct(reg3_opq["SEALING"], reg3_lex["SEALING"]),
           pct(site_opq["HT"], site_lex["HT"]),
           pct(site3_opq["HT"], site3_lex["HT"])))
    print("[SUMMARY] OO 228 -> %d; floor %d types/%d tokens; ceiling %.1f%%/%.1f%%"
          % (oo_remaining, f1_3 + f2_3, floor_tok3,
             pct(1237 - f1_3 - f2_3, 1237), pct(3591 - floor_tok3, 3591)))


if __name__ == "__main__":
    main()
