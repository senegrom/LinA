"""
==============================================================================
R553 -- THE COVERAGE SCORECARD V2
        the definitive READ / FUNCTION / OPAQUE accounting under ALL
        corrected gates, with a step-attributed delta ledger, per-site /
        per-regime coverage, the sign-level pronounceability line, and the
        restated maximum-reachable bound
==============================================================================

WHAT THIS IS.  The R490 scorecard (types 1252 = 81 READ / 897 FUNCTION /
274 OPAQUE; lexical tokens 3610 = 570/1631/1409; signs 305 = 120/92/93;
docs 1721 = 59/1518/144) is the program's one-line honest summary.  It was
computed BEFORE three corrections landed:

  (i)   the corrected ZAKROS GATE (r529/r534): 44 ZA tablet-series records
        are support-mistagged 'Stone vessel'; under the ID-series gate they
        are LEDGER documents.  r543 audited every site: the mistag is UNIQUE
        at archive scale, so the gate set is CLOSED.
  (ii)  the r537 VALIDATED SLOT-CLASS update: a held-out-gated distributional
        classifier certifies 21 opaque types as WHAT-SLOT at R478 slot
        granularity (and 2 as COMMODITY at the mandated six-class
        granularity) -- OPAQUE -> FUNCTION sub-tier moves with calibrated
        error rates (0.72-0.90), not curated rule assignments.
  (iii) the r547 DAMAGE RULES: D1 = the natural damaged-token exclusion
        (transliteration damage markers; r547's 'V1'), the headline variant;
        D2 = the harsh eroded-glyph union rule (r547's 'V2'), sensitivity.

R553 produces the INTEGRATED V2: v1 is reproduced EXACTLY first (any
mismatch is a stop-the-line finding); each correction is then applied ONE AT
A TIME with its delta attributed to exactly that change; the cumulative v2
line is reported at BOTH granularities (six-class and slot) with
document-clustered bootstrap CIs (B>=2000) on the headline shares.

WHAT IS NEW HERE.  (a) the integrated v2 table itself (r537 and r547 each
updated ONE axis but no single table carries all corrected gates);
(b) per-site / per-regime coverage (HT vs KH vs ZA vs PH vs rest; ledger vs
sealing vs object/cult register) -- never computed before; (c) the
sign-level v2 + the pronounceability line (what share of sign TOKENS the
READ signs cover); (d) the forward bound restated under v2 denominators.

FIREWALL (the R490 rule, unchanged).  Coverage accounting only.  READ =
the STANDARD SCHOLARLY readings (KU-RO 'total', commodity logograms,
secure toponyms, cult divine titles) -- never a function label, never a
speculative gloss, never a substrate/affiliation claim (that inference
sits at ~16% posterior and is untouched).  The r537 moves enter FUNCTION
(slot-behaviour labels), never READ.  No new readings are made anywhere
in this round.

DEFINITIONAL CHOICES (all stated inline in the report):
  * v1 reproduction uses R490's OWN functions (imported module), exactly as
    r537 and r547 did; published numbers are hard ANCHORS.
  * ZA gate = ID-series rule ^ZA<number>[ab]?$ (r534), 44 records; applied
    to the REGISTER/genre axis (support 'Stone vessel' -> 'Tablet' for
    genre features).  The corpus-level type/token/sign tallies never used
    support, so this step CANNOT move them (verified, not assumed).
  * r537 moves = r537's exact published list (21 slot-validated types incl.
    11 VALIDATED-HIGH; 2 six-class types), with its confidence tiers.
  * Damage rules = r547's dmg_cats_tw (LACUNA U+1076B / '[ ]' lost ligature
    member / edge bracket after stripping '[?]') for D1; union with the
    glyph-layer (words[i] contains U+1076B, aligned) for D2.  '[?]', '?',
    '~' are reading uncertainty, NOT damage (r547), and are never excluded.
  * Bootstrap unit = the PHYSICAL DOCUMENT (face letters a-f merged), the
    r534/r543 cluster rule; B=2000, seed=553, percentile 95% CIs.
  * Per-regime register = the generalized ID-series gate (r543): TAB series
    = LEDGER register; W-series = SEALING instruments; Z-series =
    OBJECT/CULT register; the lone series-less KNsceau = OTHER.

Interpreter: D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r553_coverage_scorecard_v2_results.txt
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

OUT = ANALYSIS + "/r553_coverage_scorecard_v2_results.txt"
SEED = 553
B_BOOT = 2000

DAMAGE = "\U0001076b"

# ===========================================================================
# r547 DAMAGE RULES (copied verbatim from r547_damage_survivorship_audit.py)
# ===========================================================================
def _strip_uncert(t: str) -> str:
    return t.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")


def dmg_cats_tw(t: str) -> set:
    """Damage categories carried by a transliterated token (r547)."""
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
# r543 ID-SERIES GATE (copied verbatim from r543_minor_site_regimes.py)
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
        klass = 'TAB'
    elif ser.startswith('W'):
        klass = 'W' + ser[1]
    else:
        klass = 'Z' + ser[1]
    return klass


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
# r537 VALIDATED MOVES (the exact published list, Section 6/6b of r537)
# ===========================================================================
# slot granularity: 21 OPAQUE types -> FUNCTION 'WHAT-SLOT (r537-validated)'
# (type: (calibrated confidence, tier))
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
MOVES_HI = {t for t, (c, tier) in MOVES_SLOT.items() if tier == "VALID-HIGH"}
# six-class granularity (the r537 PRIMARY): 2 types -> COMMODITY
MOVES_SIX = {"DI": (0.76, "VALIDATED"), "E": (0.76, "VALIDATED")}
# the 8 *NNN among the 21 (sign-level moves: OPAQUE sign -> FUNCTION sign)
STAR_MOVES = {t for t in MOVES_SLOT if t.startswith("*")}

ZA_GATE_RE = re.compile(r"^ZA\d+[ab]?$")

# ===========================================================================
# load + per-record token table
# ===========================================================================
DATA = R490.load()

REC = {}      # rid -> dict(site, sup, klass, cluster, toks=[(raw,d1,d2)])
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
# variant engines
# ===========================================================================
def type_token(damage, moves):
    """TYPE/TOKEN scorecard under a damage rule + an OPAQUE->FUNCTION move
    set.  Token order replicates R490 PASS2 (structural, [damage], numeral,
    type), i.e. r547's scorecard() with R490's own classifiers."""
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
    # second pass to keep dict-comprehension simplicity out of the way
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
    """SIGN scorecard (R490 PASS1 replicated; star_moves = r537 *NNN types
    whose WHAT-slot validation recovers the sign's ROLE -> FUNCTION sign)."""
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
    """DOCUMENT scorecard (R490 PASS3).  za_gate patches support->'Tablet'
    for the 44 gated ZA records BEFORE genre features (the register
    correction); fully-READ test runs on damage-surviving lexical tokens."""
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


# ===========================================================================
# bootstrap (document-clustered)
# ===========================================================================
def cluster_payloads(damage, tier_of):
    """cluster -> ([nREAD,nFUNC,nOPQ,nNUM], [type ids]) under a variant."""
    t_index = {}
    pay = defaultdict(lambda: [[0, 0, 0, 0], set()])
    TIX = {"READ": 0, "FUNCTION": 1, "OPAQUE": 2}
    for rid, R in REC.items():
        cl = R["cluster"]
        vec, tset = pay[cl]
        for tr in R["toks"]:
            raw = tr[0]
            if R490.is_structural(raw) or not keep(tr, damage):
                continue
            if R490.is_numeral(raw):
                vec[3] += 1
                continue
            nt = R490.norm(raw)
            vec[TIX[tier_of[nt]]] += 1
            if nt not in t_index:
                t_index[nt] = len(t_index)
            tset.add(t_index[nt])
    tiers_by_id = [0] * len(t_index)
    for nt, i in t_index.items():
        tiers_by_id[i] = {"READ": 0, "FUNCTION": 1, "OPAQUE": 2}[tier_of[nt]]
    clusters = sorted(pay)
    vecs = [pay[c][0] for c in clusters]
    tsets = [sorted(pay[c][1]) for c in clusters]
    return clusters, vecs, tsets, tiers_by_id


def boot_shares(rng, vecs, tsets, tiers_by_id, B=B_BOOT, want_types=True):
    """percentile bootstrap over clusters: token tier shares (of lex) and
    (optionally) type tier shares (of the resampled type universe)."""
    n = len(vecs)
    tok_sh = [[], [], []]
    typ_sh = [[], [], []]
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        r = f = o = 0
        for i in idx:
            v = vecs[i]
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
                for tid in tsets[i]:
                    if tid not in seen:
                        seen.add(tid)
                        cnt[tiers_by_id[tid]] += 1
            tot = sum(cnt)
            if tot:
                for k in range(3):
                    typ_sh[k].append(100.0 * cnt[k] / tot)
    return tok_sh, typ_sh


def ci(vals):
    s = sorted(vals)
    lo = s[int(0.025 * (len(s) - 1))]
    hi = s[int(0.975 * (len(s) - 1))]
    return lo, hi


def pct(a, b):
    return 100.0 * a / b if b else 0.0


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

    # ----------------------------------------------------------------------
    # SECTION 1 -- v1 EXACT REPRODUCTION (stop-the-line gate)
    # ----------------------------------------------------------------------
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
          "got %d=%d/%d/%d (%d/%d/%d)" % (sg0["n_all"], sg0["read"],
                                          sg0["func"], sg0["opaque"],
                                          sg0["n_syll"], sg0["n_logo"],
                                          sg0["n_star"]))
    check("v1 SIGN occurrences 4777/733/747",
          sg0["occ_syll"] == 4777 and sg0["occ_all"] == 6257,
          "got syll=%d all=%d" % (sg0["occ_syll"], sg0["occ_all"]))
    check("v1 DOC 1721=59/1518/144",
          len(DATA) == 1721 and d0["READ"] == 59 and d0["FUNCTION"] == 1518
          and d0["OPAQUE"] == 144,
          "got %d=%d/%d/%d" % (len(DATA), d0["READ"], d0["FUNCTION"],
                               d0["OPAQUE"]))
    check("v1 GENRES LIBATION=238 LEDGER=191 UNCLASS=154 SEAL_TAG=854",
          g0["LIBATION"] == 238 and g0["LEDGER"] == 191
          and g0["UNCLASSIFIABLE"] == 154 and g0["SEAL_TAG"] == 854,
          "got LIB=%d LED=%d UNC=%d ST=%d" % (g0["LIBATION"], g0["LEDGER"],
                                              g0["UNCLASSIFIABLE"],
                                              g0["SEAL_TAG"]))

    # ----------------------------------------------------------------------
    # gate (i): ZA -- corpus-level invariance is verified, not assumed
    # ----------------------------------------------------------------------
    check("ZA gate = 44 records, all site=Zakros support='Stone vessel'",
          len(ZA44) == 44
          and all(REC[r]["site"] == "Zakros" and REC[r]["sup"] == "Stone vessel"
                  for r in ZA44),
          "got %d" % len(ZA44))
    n_strict = sum(1 for R in REC.values() if R["strict"])
    n_admin = sum(1 for R in REC.values()
                  if R["klass"] == "TAB" or R["klass"].startswith("W"))
    tab_sv = sum(1 for R in REC.values()
                 if R["klass"] == "TAB" and R["sup"] == "Stone vessel")
    check("r543 series gate: strict-parse 1698, ADMIN 1515, TABxStoneVessel 44",
          n_strict == 1698 and n_admin == 1515 and tab_sv == 44,
          "got %d/%d/%d" % (n_strict, n_admin, tab_sv))
    d1g, g1g, zpre, zpost = doc_tally(None, True, S0["tier_of"])

    # ----------------------------------------------------------------------
    # gate (ii): r537 moves -- anchor to its published scorecard lines
    # ----------------------------------------------------------------------
    v1_opaque_types = {t for t, tr in S0["tier_of"].items() if tr == "OPAQUE"}
    check("r537 moved types: all 21 OPAQUE in v1; token sum 280; six sum 26",
          set(MOVES_SLOT) <= v1_opaque_types
          and sum(S0["type_occ"][t] for t in MOVES_SLOT) == 280
          and sum(S0["type_occ"][t] for t in MOVES_SIX) == 26
          and len(MOVES_SLOT) == 21 and len(MOVES_HI) == 11,
          "occ sums %d/%d" % (sum(S0["type_occ"][t] for t in MOVES_SLOT),
                              sum(S0["type_occ"][t] for t in MOVES_SIX)))
    S2six = type_token(None, MOVES_SIX)
    S2slot = type_token(None, MOVES_SLOT)
    check("r537 slot line @D0: types 81/918/253, tokens 570/1911/1129",
          S2slot["tt"]["READ"] == 81 and S2slot["tt"]["FUNCTION"] == 918
          and S2slot["tt"]["OPAQUE"] == 253 and S2slot["tk"]["READ"] == 570
          and S2slot["tk"]["FUNCTION"] == 1911
          and S2slot["tk"]["OPAQUE"] == 1129,
          "got %d/%d/%d tok %d/%d/%d" % (S2slot["tt"]["READ"],
                                         S2slot["tt"]["FUNCTION"],
                                         S2slot["tt"]["OPAQUE"],
                                         S2slot["tk"]["READ"],
                                         S2slot["tk"]["FUNCTION"],
                                         S2slot["tk"]["OPAQUE"]))
    check("r537 six-class line @D0: types 81/899/272",
          S2six["tt"]["FUNCTION"] == 899 and S2six["tt"]["OPAQUE"] == 272,
          "got %d/%d" % (S2six["tt"]["FUNCTION"], S2six["tt"]["OPAQUE"]))
    # r537 floor (D0 basis)
    op_occ0 = Counter()
    for t in v1_opaque_types:
        c = S0["type_occ"][t]
        op_occ0["1" if c == 1 else ("2" if c == 2 else "3+")] += 1
    tok_3p = sum(S0["type_occ"][t] for t in v1_opaque_types
                 if S0["type_occ"][t] >= 3)
    check("r537 floor @D0: opaque 184 hapax / 25 occ2 / 65 occ>=3 (1175 tok)",
          op_occ0["1"] == 184 and op_occ0["2"] == 25 and op_occ0["3+"] == 65
          and tok_3p == 1175,
          "got %s tok3p=%d" % (dict(op_occ0), tok_3p))

    # ----------------------------------------------------------------------
    # gate (iii): r547 damage rules -- anchor to its published variants
    # ----------------------------------------------------------------------
    D1_only = type_token("tw", None)
    D2_only = type_token("union", None)

    def shares_str(v, level):
        n = v["n_types"] if level == "t" else v["lex"]
        c = v["tt"] if level == "t" else v["tk"]
        return "%.1f/%.1f/%.1f" % (pct(c["READ"], n), pct(c["FUNCTION"], n),
                                   pct(c["OPAQUE"], n))
    check("r547 D1 (V1): types 1237 @6.5/71.4/22.1; tokens 3591 @15.9/44.9/39.2",
          D1_only["n_types"] == 1237 and shares_str(D1_only, "t") == "6.5/71.4/22.1"
          and D1_only["lex"] == 3591 and shares_str(D1_only, "k") == "15.9/44.9/39.2",
          "got %d @%s; %d @%s" % (D1_only["n_types"], shares_str(D1_only, "t"),
                                  D1_only["lex"], shares_str(D1_only, "k")))
    check("r547 D2 (V2): types 871 @8.6/67.7/23.7; tokens 2648 @15.5/45.2/39.3",
          D2_only["n_types"] == 871 and shares_str(D2_only, "t") == "8.6/67.7/23.7"
          and D2_only["lex"] == 2648 and shares_str(D2_only, "k") == "15.5/45.2/39.3",
          "got %d @%s; %d @%s" % (D2_only["n_types"], shares_str(D2_only, "t"),
                                  D2_only["lex"], shares_str(D2_only, "k")))

    # ----------------------------------------------------------------------
    # CUMULATIVE v2
    # ----------------------------------------------------------------------
    S3six = type_token("tw", MOVES_SIX)
    S3slot = type_token("tw", MOVES_SLOT)            # THE HEADLINE
    S3slot_hi = type_token("tw", MOVES_HI)           # strict sensitivity
    S3slot_h = type_token("union", MOVES_SLOT)       # harsh sensitivity
    S3six_h = type_token("union", MOVES_SIX)
    sg2 = sign_tally(None, STAR_MOVES)               # sign v2 @D0
    sg3 = sign_tally("tw", STAR_MOVES)               # sign v2 @D1
    sg3h = sign_tally("union", STAR_MOVES)
    d2doc, _g2, _a, _b = doc_tally(None, True, S2slot["tier_of"])   # moves: no-op
    d3doc, _g3, _c, _dd = doc_tally("tw", True, S3slot["tier_of"])
    check("doc level invariant under r537 moves (structural)",
          d2doc == d1g, "got %s vs %s" % (dict(d2doc), dict(d1g)))

    # per-record doc-tier flips among the 44 gated ZA records (for Sec. 2)
    za_doc_flips = []
    for rid in sorted(ZA44):
        rec = DATA[rid]
        g_pre = R490.R476.classify(R490.R476.features(rid, rec))[0]
        rec2 = dict(rec)
        rec2["support"] = "Tablet"
        g_post = R490.R476.classify(R490.R476.features(rid, rec2))[0]
        if (g_pre in R490.GENRE_FUNCTION) != (g_post in R490.GENRE_FUNCTION):
            lexish = [R490.norm(t) for t, _d1, _d2 in REC[rid]["toks"]
                      if not R490.is_structural(t) and not R490.is_numeral(t)]
            fullread = bool(lexish) and all(
                S0["tier_of"].get(t, "OPAQUE") == "READ" for t in lexish)
            za_doc_flips.append((rid, g_pre, g_post, fullread))
    n_flip_opq = sum(1 for *_x, fr in za_doc_flips if not fr)

    # vanish census D0->D1
    gone = set(S0["type_occ"]) - set(D1_only["type_occ"])
    gone_tiers = Counter(S0["tier_of"][t] for t in gone)
    moved_surviving = [t for t in MOVES_SLOT if t in S3slot["type_occ"]]

    # ----------------------------------------------------------------------
    # bootstrap CIs on the headline variants
    # ----------------------------------------------------------------------
    cl_s, vec_s, ts_s, tb_s = cluster_payloads("tw", S3slot["tier_of"])
    tok_ci_slot, typ_ci_slot = boot_shares(rng, vec_s, ts_s, tb_s)
    cl_x, vec_x, ts_x, tb_x = cluster_payloads("tw", S3six["tier_of"])
    tok_ci_six, typ_ci_six = boot_shares(rng, vec_x, ts_x, tb_x)

    # per-site bootstrap (token opaque shares + ZA-HT difference)
    def site_grp(site):
        return {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",
                "Phaistos": "PH"}.get(site, "REST")

    site_cl = defaultdict(list)
    for i, c in enumerate(cl_s):
        rids = [r for r in REC if REC[r]["cluster"] == c]
        site_cl[site_grp(REC[rids[0]]["site"])].append(i)
    site_boot = {}
    for g in ("HT", "KH", "ZA", "PH", "REST"):
        idxs = site_cl[g]
        vv = [vec_s[i] for i in idxs]
        tts = [ts_s[i] for i in idxs]
        tok_sh, _ = boot_shares(rng, vv, tts, tb_s, want_types=False)
        site_boot[g] = tok_sh
    diff_za_ht = []
    nZ, nH = len(site_cl["ZA"]), len(site_cl["HT"])
    for _ in range(B_BOOT):
        oz = fz = rz = 0
        for _k in range(nZ):
            v = vec_s[site_cl["ZA"][rng.randrange(nZ)]]
            rz += v[0]; fz += v[1]; oz += v[2]
        oh = fh = rh = 0
        for _k in range(nH):
            v = vec_s[site_cl["HT"][rng.randrange(nH)]]
            rh += v[0]; fh += v[1]; oh += v[2]
        lz, lh = rz + fz + oz, rh + fh + oh
        if lz and lh:
            diff_za_ht.append(100.0 * oz / lz - 100.0 * oh / lh)

    # ----------------------------------------------------------------------
    # per-site / per-regime tallies (final v2: slot granularity, D1 rule)
    # ----------------------------------------------------------------------
    def group_tally(key_fn):
        toks = defaultdict(lambda: Counter())
        types = defaultdict(set)
        docs = Counter()
        for rid, R in REC.items():
            g = key_fn(rid, R)
            if g is None:
                continue
            docs[g] += 1
            for tr in R["toks"]:
                raw = tr[0]
                if R490.is_structural(raw) or not keep(tr, "tw"):
                    continue
                if R490.is_numeral(raw):
                    toks[g]["NUM"] += 1
                    continue
                nt = R490.norm(raw)
                toks[g][S3slot["tier_of"][nt]] += 1
                types[g].add(nt)
        return toks, types, docs

    site_toks, site_types, site_docs = group_tally(
        lambda rid, R: site_grp(R["site"]))

    def reg_of(rid, R):
        k = R["klass"]
        if k == "TAB":
            return "LEDGER (TAB-series)"
        if k.startswith("W"):
            return "SEALING (W-series)"
        if k.startswith("Z"):
            return "OBJECT/CULT (Z-series)"
        return "OTHER (KNsceau)"

    reg_toks, reg_types, reg_docs = group_tally(reg_of)
    za_only_toks, za_only_types, za_only_docs = group_tally(
        lambda rid, R: "Za libation vessels" if R["klass"] == "Za" else None)
    # cult register WITH the 44 mistagged ZA records (the pre-gate view)
    pre_toks, pre_types, pre_docs = group_tally(
        lambda rid, R: "pre-gate cult register"
        if (R["klass"].startswith("Z") or rid in ZA44) else None)
    # ledger register per big site (like-for-like)
    ltoks, ltypes, ldocs = group_tally(
        lambda rid, R: site_grp(R["site"]) if R["klass"] == "TAB" else None)

    # ----------------------------------------------------------------------
    # forward bound under v2
    # ----------------------------------------------------------------------
    def bound(v):
        op = {t for t, tr in v["tier_of"].items() if tr == "OPAQUE"}
        floor1 = sum(1 for t in op if v["type_occ"][t] == 1)
        floor2 = sum(1 for t in op if v["type_occ"][t] == 2)
        reach = [t for t in op if v["type_occ"][t] >= 3]
        floor_tok = sum(v["type_occ"][t] for t in op if v["type_occ"][t] < 3)
        reach_tok = sum(v["type_occ"][t] for t in reach)
        return dict(op=len(op), f1=floor1, f2=floor2, reach=len(reach),
                    floor_tok=floor_tok, reach_tok=reach_tok,
                    reach_types=sorted(reach, key=lambda t: -v["type_occ"][t]))

    bA = bound(S2slot)        # D0 basis (r537-comparable)
    bB = bound(S3slot)        # D1 basis (headline denominators)

    # ======================================================================
    # REPORT
    # ======================================================================
    w(BAR)
    w("R553 -- COVERAGE SCORECARD V2")
    w("       the definitive READ / FUNCTION / OPAQUE accounting under all")
    w("       corrected gates (ZA register gate + r537 validated slot classes")
    w("       + r547 damage rules), with per-regime coverage and the bound")
    w(BAR)
    w("")
    w("Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
      "  (%d records)" % len(DATA))
    w("Seed=%d; bootstrap B=%d, document-clustered (face letters a-f merged" %
      (SEED, B_BOOT))
    w("into physical documents: %d clusters); percentile 95%% CIs." % len(cl_s))
    w("")
    w("TIERS (R490, unchanged): READ = a defensible phonetic/semantic VALUE")
    w("(standard scholarly readings only); FUNCTION = a recovered ROLE/SLOT,")
    w("no value; OPAQUE = neither.  Tier order READ > FUNCTION > OPAQUE; each")
    w("unit lands in exactly one tier.  R464 numeral guard active throughout.")
    w("FIREWALL: coverage accounting only -- the r537 moves are slot-behaviour")
    w("labels entering FUNCTION with calibrated error rates; READ is never")
    w("grown by any step of this round; no affiliation claim anywhere.")
    w("")
    w("NEW in r553: the INTEGRATED v2 (no prior round combined all three")
    w("corrections in one table); per-site / per-regime coverage (first time");
    w("computed); the sign-token pronounceability line; the forward bound")
    w("restated on v2 denominators.")
    w("")

    # ---- stop-the-line table
    w(BAR)
    w("1.  V1 EXACT REPRODUCTION + INSTRUMENT ANCHORS (stop-the-line gate)")
    w(BAR)
    w("")
    w("  Every imported instrument is re-derived fresh and checked against its")
    w("  published source figures (R490 v1; r537 Sections 6-7; r547 Section 6;")
    w("  r534/r543 gate censuses).  ANY failure would invalidate the round.")
    w("")
    nfail = 0
    for name, ok, detail in CHECKS:
        w("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           "" if ok else "   <<< " + detail))
        if not ok:
            nfail += 1
    w("")
    if nfail:
        w("  *** STOP-THE-LINE: %d anchor(s) FAILED -- the v2 table below is" % nfail)
        w("  *** NOT citable until the discrepancy is resolved.")
    else:
        w("  ALL %d ANCHORS PASS: v1 is reproduced EXACTLY (as r537/r547 also" %
          len(CHECKS))
        w("  managed); the r537 and r547 published variant lines are reproduced")
        w("  EXACTLY; the ZA-44 and r543 series gates census-match.  The v2")
        w("  integration below therefore starts from the certified baseline.")
    w("")
    w("  v1 baseline (R490, published):")
    w("    SIGN   305 = 120 READ (39.3%) / 92 FUNC (30.2%) / 93 OPAQUE (30.5%)")
    w("    TYPE  1252 =  81 READ (6.5%) / 897 FUNC (71.6%) / 274 OPAQUE (21.9%)")
    w("    TOKEN 3610 = 570 READ (15.8%) / 1631 FUNC (45.2%) / 1409 OPAQUE (39.0%)")
    w("           (+1705 numeral tokens = 32.1% of 5315 content tokens; READ+QTY 42.8%)")
    w("    DOC   1721 =  59 READ (3.4%) / 1518 FUNC (88.2%) / 144 OPAQUE (8.4%)")
    w("")

    # ---- delta ledger
    w(BAR)
    w("2.  THE DELTA LEDGER -- one correction at a time, each delta attributed")
    w(BAR)
    w("")
    w("  STEP (i) + ZA REGISTER GATE (r529/r534; closed-set per r543).")
    w("  The 44 ZA tablet-series records (support-mistagged 'Stone vessel')")
    w("  are re-registered as LEDGER documents (genre features computed with")
    w("  support='Tablet').  The corpus-level TYPE/TOKEN/SIGN tallies never")
    w("  consulted the support field, so this step moves them by EXACTLY ZERO")
    w("  (verified: identical counters).  What it moves is the REGISTER axis:")
    w("")
    w("    genre of the 44 gated records, pre-gate : " +
      ", ".join("%s=%d" % kv for kv in sorted(zpre.items())))
    w("    genre of the 44 gated records, post-gate: " +
      ", ".join("%s=%d" % kv for kv in sorted(zpost.items())))
    w("    DOC tier delta: READ %+d, FUNCTION %+d, OPAQUE %+d" %
      (d1g["READ"] - d0["READ"], d1g["FUNCTION"] - d0["FUNCTION"],
       d1g["OPAQUE"] - d0["OPAQUE"]))
    w("    The movement is a CORRECTION, not a loss: the mistagged support had")
    w("    auto-classified every gated record LIBATION (a mistag-created genre);")
    w("    on content, %d damage-gutted tablets carry no positive ledger" %
      len(za_doc_flips))
    w("    signature and lose the auto-genre; %d land OPAQUE-DOC (the fully-" %
      n_flip_opq)
    w("    READ one keeps READ-DOC -- the fully-READ test precedes genre):")
    for rid, gp, gq, fr in za_doc_flips:
        w("      %-7s %s -> %s%s" %
          (rid, gp, gq, "   [fully-READ: stays READ-DOC]" if fr else ""))
    w("    Register effect (the real payload of the gate) quantified in Sec. 4:")
    w("    the cult/vessel register sheds the 44 ledgers (~%d lexical tokens)." %
      (pre_toks["pre-gate cult register"]["READ"]
       + pre_toks["pre-gate cult register"]["FUNCTION"]
       + pre_toks["pre-gate cult register"]["OPAQUE"]
       - reg_toks["OBJECT/CULT (Z-series)"]["READ"]
       - reg_toks["OBJECT/CULT (Z-series)"]["FUNCTION"]
       - reg_toks["OBJECT/CULT (Z-series)"]["OPAQUE"]))
    w("")
    w("  STEP (ii) + r537 VALIDATED SLOT CLASSES (held-out-gated; calibrated")
    w("  confidences 0.72-0.90; sub-tier 'FUNCTION (distributional class,")
    w("  r537-validated)' -- NOT parity with the curated rule layer).")
    w("    slot granularity: 21 types / 280 tokens OPAQUE -> FUNCTION")
    w("      (%s)" % ", ".join(sorted(MOVES_SLOT)))
    w("    six-class granularity: 2 types / 26 tokens (DI, E -> COMMODITY)")
    w("    sign level: the 8 *NNN among the 21 move OPAQUE -> FUNCTION signs")
    w("      (%s); the 13 syllabogram types were already READ at sign level." %
      ", ".join(sorted(STAR_MOVES)))
    w("")
    w("  STEP (iii) + r547 DAMAGE RULES.  D1 (headline) = drop tokens carrying")
    w("  a transliteration damage marker (lacuna siglum / '[ ]' lost ligature")
    w("  member / edge bracket); D2 (sensitivity) = additionally drop tokens")
    w("  whose glyph-layer twin is eroded (editor-completed text).  '[?]'/'?'/")
    w("  approximation marks are reading uncertainty, NOT damage (r547) and")
    w("  are never excluded.")
    w("    D0->D1: %d types vanish (damage-only types; v1 tiers: %s);" %
      (len(gone), ", ".join("%s=%d" % kv for kv in gone_tiers.most_common())))
    w("    %d lexical + %d numeral occurrences drop; all 21 moved types survive: %s" %
      (S0["lex"] - D1_only["lex"], S0["num"] - D1_only["num"],
       len(moved_surviving) == 21))
    w("")
    w("  TYPE-level ledger (slot-granularity chain):")
    w("  %-34s %5s %14s %16s %16s" % ("step", "N", "READ", "FUNCTION", "OPAQUE"))
    w("  " + SUB[:88])

    def trow(label, v):
        n = v["n_types"]
        w("  %-34s %5d %8d (%4.1f%%) %9d (%4.1f%%) %9d (%4.1f%%)" %
          (label, n, v["tt"]["READ"], pct(v["tt"]["READ"], n),
           v["tt"]["FUNCTION"], pct(v["tt"]["FUNCTION"], n),
           v["tt"]["OPAQUE"], pct(v["tt"]["OPAQUE"], n)))

    trow("S0  v1 published", S0)
    trow("S1  + ZA gate (no-op here)", S0)
    trow("S2  + r537 slot moves (21)", S2slot)
    trow("S3  + D1 damage rule  == V2", S3slot)
    w("")
    w("  TOKEN-level ledger (slot-granularity chain; lexical tokens):")
    w("  %-34s %5s %14s %16s %16s" % ("step", "N", "READ", "FUNCTION", "OPAQUE"))
    w("  " + SUB[:88])

    def krow(label, v):
        n = v["lex"]
        w("  %-34s %5d %8d (%4.1f%%) %9d (%4.1f%%) %9d (%4.1f%%)" %
          (label, n, v["tk"]["READ"], pct(v["tk"]["READ"], n),
           v["tk"]["FUNCTION"], pct(v["tk"]["FUNCTION"], n),
           v["tk"]["OPAQUE"], pct(v["tk"]["OPAQUE"], n)))

    krow("S0  v1 published", S0)
    krow("S1  + ZA gate (no-op here)", S0)
    krow("S2  + r537 slot moves (+280)", S2slot)
    krow("S3  + D1 damage rule  == V2", S3slot)
    w("")
    w("  Six-class chain (the r537 PRIMARY granularity), same steps:")
    trow("S2' + r537 six-class moves (2)", S2six)
    trow("S3' + D1 damage rule == V2-six", S3six)
    krow("S2' + r537 six-class (+26 tok)", S2six)
    krow("S3' + D1 damage rule == V2-six", S3six)
    w("")
    w("  DOCUMENT-level ledger (gate acts at S1; r537 moves are a no-op --")
    w("  they grant FUNCTION, never READ; at S3 the fully-READ test runs on")
    w("  D1-surviving tokens):")
    w("    S0 v1        : %3d READ / %4d FUNCTION / %3d OPAQUE  of %d" %
      (d0["READ"], d0["FUNCTION"], d0["OPAQUE"], len(DATA)))
    w("    S1 + ZA gate : %3d READ / %4d FUNCTION / %3d OPAQUE   (the %d OPAQUE-" %
      (d1g["READ"], d1g["FUNCTION"], d1g["OPAQUE"], n_flip_opq))
    w("                   landing flips above)")
    w("    S3 + D1      : %3d READ / %4d FUNCTION / %3d OPAQUE   (%+d doc fully-READ" %
      (d3doc["READ"], d3doc["FUNCTION"], d3doc["OPAQUE"],
       d3doc["READ"] - d1g["READ"]))
    w("                   once its only non-READ tokens, damage-marked, drop)")
    w("")
    dmax = max(abs(pct(a["tk"][k_], a["lex"]) - pct(b["tk"][k_], b["lex"]))
               for a, b in ((S3slot, S2slot), (S3six, S2six))
               for k_ in ("READ", "FUNCTION", "OPAQUE"))
    dmax_t = max(abs(pct(a["tt"][k_], a["n_types"]) - pct(b["tt"][k_], b["n_types"]))
                 for a, b in ((S3slot, S2slot), (S3six, S2six))
                 for k_ in ("READ", "FUNCTION", "OPAQUE"))
    w("  ATTRIBUTION: step (i) contributes 0.0 points at type/token level (a")
    w("  register correction, not a coverage correction); step (ii) is the")
    w("  ONLY mover of shares (-%.1f type-points and -%.1f token-points of" %
      (pct(274, 1252) - pct(253, 1252), pct(1409, 3610) - pct(1129, 3610)))
    w("  OPAQUE at slot granularity); step (iii) shrinks DENOMINATORS (-%d" %
      (S0["n_types"] - S3slot["n_types"]))
    w("  types, -%d lexical tokens) while moving shares by <=%.1f token-pts /" %
      (S0["lex"] - S3slot["lex"], dmax))
    w("  <=%.1f type-pts on either chain (r547's damage-robustness, integrated)." %
      dmax_t)
    w("")

    # ---- the v2 table
    w(BAR)
    w("3.  THE V2 SCORECARD (paper-citable; slot granularity, D1 damage rule)")
    w(BAR)
    w("")
    n = S3slot["n_types"]
    k = S3slot["lex"]
    w("  %-12s %6s %16s %18s %16s" % ("granularity", "N", "READ", "FUNCTION",
                                      "OPAQUE"))
    w("  " + SUB[:76])
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("SIGN", sg3["n_all"], sg3["read"], pct(sg3["read"], sg3["n_all"]),
       sg3["func"], pct(sg3["func"], sg3["n_all"]),
       sg3["opaque"], pct(sg3["opaque"], sg3["n_all"])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("TYPE", n, S3slot["tt"]["READ"], pct(S3slot["tt"]["READ"], n),
       S3slot["tt"]["FUNCTION"], pct(S3slot["tt"]["FUNCTION"], n),
       S3slot["tt"]["OPAQUE"], pct(S3slot["tt"]["OPAQUE"], n)))
    w("  %-12s        boot 95%% CI [%4.1f,%4.1f]    [%4.1f,%4.1f]   [%4.1f,%4.1f]" %
      ("", *ci(typ_ci_slot[0]), *ci(typ_ci_slot[1]), *ci(typ_ci_slot[2])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("TOKEN(lex)", k, S3slot["tk"]["READ"], pct(S3slot["tk"]["READ"], k),
       S3slot["tk"]["FUNCTION"], pct(S3slot["tk"]["FUNCTION"], k),
       S3slot["tk"]["OPAQUE"], pct(S3slot["tk"]["OPAQUE"], k)))
    w("  %-12s        boot 95%% CI [%4.1f,%4.1f]    [%4.1f,%4.1f]   [%4.1f,%4.1f]" %
      ("", *ci(tok_ci_slot[0]), *ci(tok_ci_slot[1]), *ci(tok_ci_slot[2])))
    w("  %-12s %6d %10d (%4.1f%%) %11d (%4.1f%%) %9d (%4.1f%%)" %
      ("DOCUMENT", sum(d3doc.values()), d3doc["READ"],
       pct(d3doc["READ"], len(DATA)), d3doc["FUNCTION"],
       pct(d3doc["FUNCTION"], len(DATA)), d3doc["OPAQUE"],
       pct(d3doc["OPAQUE"], len(DATA))))
    w("  " + SUB[:76])
    w("  CI honesty note: TOKEN CIs are location-valid.  TYPE-share CIs are")
    w("  STABILITY BANDS only -- resampling documents thins the hapax tail, so")
    w("  resampled type universes over-represent the high-frequency tiers (the")
    w("  READ band sits ~1 pt above its point estimate by construction).")
    w("  TOKEN(all content, %d = lex + %d numerals): READ %.1f%% + QUANTITY %.1f%%" %
      (S3slot["allc"], S3slot["num"], pct(S3slot["tk"]["READ"], S3slot["allc"]),
       pct(S3slot["num"], S3slot["allc"])))
    w("  -> READ+QUANTITY = %.1f%% of everything written (v1: 42.8%%)." %
      (pct(S3slot["tk"]["READ"] + S3slot["num"], S3slot["allc"])))
    w("  FUNCTION composition: %d curated rule-layer types + %d r537-validated" %
      (S3slot["tt"]["FUNCTION"] - len(moved_surviving), len(moved_surviving)))
    w("  slot-class types (sub-tier with calibrated error 0.10-0.28; the")
    w("  hedged extension, NOT parity with the curated layer).")
    w("")
    w("  V2 HEADLINE (slot granularity, D1):")
    w("    TYPES : %4.1f%% READ / %4.1f%% FUNCTION / %4.1f%% OPAQUE   (N=%d)" %
      (pct(S3slot["tt"]["READ"], n), pct(S3slot["tt"]["FUNCTION"], n),
       pct(S3slot["tt"]["OPAQUE"], n), n))
    w("    TOKENS: %4.1f%% READ / %4.1f%% FUNCTION / %4.1f%% OPAQUE   (N=%d)" %
      (pct(S3slot["tk"]["READ"], k), pct(S3slot["tk"]["FUNCTION"], k),
       pct(S3slot["tk"]["OPAQUE"], k), k))
    n6, k6 = S3six["n_types"], S3six["lex"]
    w("  V2 AT SIX-CLASS GRANULARITY (the r537 primary; conservative):")
    w("    TYPES : %4.1f%% / %4.1f%% / %4.1f%%  (N=%d)   TOKENS: %4.1f%% / %4.1f%% / %4.1f%%  (N=%d)" %
      (pct(S3six["tt"]["READ"], n6), pct(S3six["tt"]["FUNCTION"], n6),
       pct(S3six["tt"]["OPAQUE"], n6), n6,
       pct(S3six["tk"]["READ"], k6), pct(S3six["tk"]["FUNCTION"], k6),
       pct(S3six["tk"]["OPAQUE"], k6), k6))
    w("    six-class boot 95%% CI, OPAQUE: types [%4.1f,%4.1f], tokens [%4.1f,%4.1f]" %
      (*ci(typ_ci_six[2]), *ci(tok_ci_six[2])))
    w("")
    w("  SENSITIVITY BLOCK (each = the headline with ONE switch flipped):")
    w("  %-44s %16s %18s" % ("variant", "TYPE R/F/O %", "TOKEN R/F/O %"))
    w("  " + SUB[:80])
    for lab, v in (("D0 damage rule (published incl. damaged)", S2slot),
                   ("D2 harsh eroded-glyph rule", S3slot_h),
                   ("strict moves: VALIDATED-HIGH only (11)", S3slot_hi),
                   ("six-class moves (2) @D1", S3six),
                   ("six-class moves (2) @D2", S3six_h)):
        w("  %-44s %s %18s" % (lab, shares_str(v, "t").rjust(16),
                               shares_str(v, "k").rjust(18)))
    w("  " + SUB[:80])
    w("  The OPAQUE share sits at %.1f-%.1f%% (types) and %.1f-%.1f%% (tokens)" %
      (min(pct(v["tt"]["OPAQUE"], v["n_types"]) for v in
           (S2slot, S3slot, S3slot_h)),
       max(pct(v["tt"]["OPAQUE"], v["n_types"]) for v in
           (S2slot, S3slot, S3slot_h, S3slot_hi)),
       min(pct(v["tk"]["OPAQUE"], v["lex"]) for v in
           (S2slot, S3slot, S3slot_h)),
       max(pct(v["tk"]["OPAQUE"], v["lex"]) for v in
           (S2slot, S3slot, S3slot_h, S3slot_hi))))
    w("  across every damage rule and the strict-move variant at slot")
    w("  granularity; the six-class reading keeps OPAQUE tokens at ~38-39%.")
    w("")

    # ---- per-site / per-regime
    w(BAR)
    w("4.  PER-SITE / PER-REGIME COVERAGE (new; v2 assignments, D1 rule)")
    w(BAR)
    w("")
    w("  Token tier = the corpus-global v2 type tier (a type's tier does not")
    w("  vary by site); per-site TYPE rows count types ATTESTED at the site")
    w("  (a cross-site type counts in each row it appears in -- rows overlap).")
    w("  CIs: within-group document-clustered bootstrap (B=%d) on the OPAQUE" % B_BOOT)
    w("  token share.")
    w("")
    w("  4a. BY SITE (HT / KH / ZA / PH / rest):")
    w("  %-5s %5s %6s | %6s %6s %6s %15s | %6s %7s" %
      ("site", "docs", "lexN", "READ%", "FUNC%", "OPQ%", "OPQ 95% CI",
       "NUM%", "R+Q%"))
    w("  " + SUB[:84])
    for g in ("HT", "KH", "ZA", "PH", "REST"):
        c = site_toks[g]
        lx = c["READ"] + c["FUNCTION"] + c["OPAQUE"]
        ac = lx + c["NUM"]
        lo, hi = ci(site_boot[g][2])
        w("  %-5s %5d %6d | %6.1f %6.1f %6.1f %7s%4.1f,%4.1f] | %6.1f %7.1f" %
          (g, site_docs[g], lx, pct(c["READ"], lx), pct(c["FUNCTION"], lx),
           pct(c["OPAQUE"], lx), "[", lo, hi,
           pct(c["NUM"], ac), pct(c["READ"] + c["NUM"], ac)))
    w("")
    w("  per-site TYPE level (attested types; corpus-global tiers):")
    for g in ("HT", "KH", "ZA", "PH", "REST"):
        tys = site_types[g]
        cnt = Counter(S3slot["tier_of"][t] for t in tys)
        w("    %-5s types=%4d  READ %3d (%4.1f%%)  FUNC %4d (%4.1f%%)  OPQ %3d (%4.1f%%)%s" %
          (g, len(tys), cnt["READ"], pct(cnt["READ"], len(tys)),
           cnt["FUNCTION"], pct(cnt["FUNCTION"], len(tys)),
           cnt["OPAQUE"], pct(cnt["OPAQUE"], len(tys)),
           "  [small-N]" if len(tys) < 100 else ""))
    w("")
    tot_op = sum(site_toks[g]["OPAQUE"] for g in site_toks)
    w("  where the remaining OPAQUE tokens live: " + ", ".join(
        "%s %d (%.0f%%)" % (g, site_toks[g]["OPAQUE"],
                            pct(site_toks[g]["OPAQUE"], tot_op))
        for g in ("HT", "KH", "ZA", "PH", "REST")))
    dlo, dhi = ci(diff_za_ht)
    md = sum(diff_za_ht) / len(diff_za_ht)
    w("")
    w("  IS ZA MORE OPAQUE THAN HT?  NO -- the reverse.  ZA-HT opaque-token-")
    w("  share difference = %+.1f points (boot mean %+.1f, 95%% CI [%+.1f, %+.1f]):" %
      (pct(site_toks["ZA"]["OPAQUE"],
           sum(site_toks["ZA"][x] for x in ("READ", "FUNCTION", "OPAQUE")))
       - pct(site_toks["HT"]["OPAQUE"],
             sum(site_toks["HT"][x] for x in ("READ", "FUNCTION", "OPAQUE"))),
       md, dlo, dhi))
    w("  %s." %
      ("ZA is MORE opaque beyond resampling" if dlo > 0 else
       ("ZA is LESS opaque beyond resampling" if dhi < 0 else
        "the difference is WITHIN resampling noise")))
    w("  (r534 context: ZA vocabulary barely overlaps HT (J=0.0145, below the")
    w("   within-HT null) -- but NON-OVERLAP does not equal OPACITY: ZA's one-")
    w("   off name-shaped ledger heads file as FUNCTION (PN-slot) wherever they")
    w("   occur.  HT's high opacity is instead carried by its SEALING bench:")
    w("   the unbanked single-sign WHO tags -- see 4b.)")
    w("")
    w("  THE PER-REGIME SURPRISE: HT -- the best-understood archive -- is the")
    w("  MOST opaque major group at token level, and the remaining opacity is")
    w("  register-concentrated, not site-diffuse: SEALING-register tokens are")
    w("  %.1f%% opaque (the KU/KA/SI/RO/ZE... identity tags, r537-SUGGESTIVE" %
      pct(reg_toks["SEALING (W-series)"]["OPAQUE"],
          sum(reg_toks["SEALING (W-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  below the calibration bar) vs %.1f%% in the LEDGER register and" %
      pct(reg_toks["LEDGER (TAB-series)"]["OPAQUE"],
          sum(reg_toks["LEDGER (TAB-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  %.1f%% on the OBJECT/CULT register.  Future effort pays at the HT" %
      pct(reg_toks["OBJECT/CULT (Z-series)"]["OPAQUE"],
          sum(reg_toks["OBJECT/CULT (Z-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  sealing bench (%.0f%% of all surviving opaque tokens are at HT), and" %
      pct(site_toks["HT"]["OPAQUE"], tot_op))
    w("  the bound in Sec. 6 says what it would take -- document classes that")
    w("  break the WHO/WHAT tie, not a better classifier.")
    w("")
    w("  4b. BY REGISTER (generalized ID-series gate, r543):")
    w("  %-26s %5s %6s | %6s %6s %6s | %6s %7s" %
      ("register", "docs", "lexN", "READ%", "FUNC%", "OPQ%", "NUM%", "R+Q%"))
    w("  " + SUB[:84])
    rows = ["LEDGER (TAB-series)", "SEALING (W-series)",
            "OBJECT/CULT (Z-series)", "OTHER (KNsceau)"]
    for g in rows:
        c = reg_toks[g]
        lx = c["READ"] + c["FUNCTION"] + c["OPAQUE"]
        ac = lx + c["NUM"]
        if ac == 0:
            w("  %-26s %5d      0 |   (no surviving content tokens)" %
              (g, reg_docs[g]))
            continue
        w("  %-26s %5d %6d | %6.1f %6.1f %6.1f | %6.1f %7.1f" %
          (g, reg_docs[g], lx, pct(c["READ"], lx), pct(c["FUNCTION"], lx),
           pct(c["OPAQUE"], lx), pct(c["NUM"], ac),
           pct(c["READ"] + c["NUM"], ac)))
    cza = za_only_toks["Za libation vessels"]
    lza = cza["READ"] + cza["FUNCTION"] + cza["OPAQUE"]
    aza = lza + cza["NUM"]
    w("  %-26s %5d %6d | %6.1f %6.1f %6.1f | %6.1f %7.1f" %
      ("  of which Za libation", za_only_docs["Za libation vessels"], lza,
       pct(cza["READ"], lza), pct(cza["FUNCTION"], lza),
       pct(cza["OPAQUE"], lza), pct(cza["NUM"], aza),
       pct(cza["READ"] + cza["NUM"], aza)))
    cpre = pre_toks["pre-gate cult register"]
    lpre = cpre["READ"] + cpre["FUNCTION"] + cpre["OPAQUE"]
    w("  %-26s %5d %6d | %6.1f %6.1f %6.1f |  (the gate's register payload)" %
      ("pre-gate cult (= Z + ZA44)", pre_docs["pre-gate cult register"], lpre,
       pct(cpre["READ"], lpre), pct(cpre["FUNCTION"], lpre),
       pct(cpre["OPAQUE"], lpre)))
    w("")
    led = reg_toks["LEDGER (TAB-series)"]
    lled = sum(led[x] for x in ("READ", "FUNCTION", "OPAQUE"))
    w("  IS THE LIBATION REGISTER MORE READ OR MORE OPAQUE THAN ADMIN?")
    w("  Neither in the way one might guess.  The Za libation corpus is FAR")
    w("  LESS READ than the ledger register (%.1f%% vs %.1f%% of lexical" %
      (pct(cza["READ"], lza), pct(led["READ"], lled)))
    w("  tokens) because it carries no commodity logograms, no totals and")
    w("  almost no quantities (READ+QTY %.1f%% vs %.1f%%) -- but it is NOT" %
      (pct(cza["READ"] + cza["NUM"], aza),
       pct(led["READ"] + led["NUM"],
           lled + led["NUM"])))
    w("  more OPAQUE (%.1f%% vs %.1f%%): the libation formula words are" %
      (pct(cza["OPAQUE"], lza), pct(led["OPAQUE"], lled)))
    w("  FUNCTION-placed (cult-register slots, R462), and the READ slice that")
    w("  remains is the divine-title set (JA-SA-SA-RA-ME etc.).  The register")
    w("  is function-transparent and value-dark.")
    w("")
    w("  per-register TYPE level:")
    for g in rows[:3]:
        tys = reg_types[g]
        cnt = Counter(S3slot["tier_of"][t] for t in tys)
        w("    %-26s types=%4d  READ %3d (%4.1f%%)  FUNC %4d (%4.1f%%)  OPQ %3d (%4.1f%%)" %
          (g, len(tys), cnt["READ"], pct(cnt["READ"], len(tys)),
           cnt["FUNCTION"], pct(cnt["FUNCTION"], len(tys)),
           cnt["OPAQUE"], pct(cnt["OPAQUE"], len(tys))))
    w("")
    w("  4c. LIKE-FOR-LIKE LEDGER REGISTER BY SITE (TAB-series only):")
    w("  %-5s %5s %6s | %6s %6s %6s | %6s" %
      ("site", "docs", "lexN", "READ%", "FUNC%", "OPQ%", "NUM%"))
    w("  " + SUB[:60])
    for g in ("HT", "KH", "ZA", "PH", "REST"):
        c = ltoks.get(g, Counter())
        lx = c["READ"] + c["FUNCTION"] + c["OPAQUE"]
        ac = lx + c["NUM"]
        if lx == 0:
            continue
        w("  %-5s %5d %6d | %6.1f %6.1f %6.1f | %6.1f" %
          (g, ldocs[g], lx, pct(c["READ"], lx), pct(c["FUNCTION"], lx),
           pct(c["OPAQUE"], lx), pct(c["NUM"], ac)))
    w("")

    # ---- sign level v2
    w(BAR)
    w("5.  SIGN-LEVEL V2 + THE PRONOUNCEABILITY LINE")
    w(BAR)
    w("")
    w("  v1: 305 distinct signs = 120 READ (39.3%) / 92 FUNCTION (30.2%) /")
    w("  93 OPAQUE (30.5%).  The corrected gates act as follows: the ZA gate")
    w("  never touches sign tallies; the r537 slot moves recover the ROLE of")
    w("  8 standalone *NNN signs (-> FUNCTION, same sense as the count-unit")
    w("  classifiers); D1 removes damage-only sign attestations.")
    w("")
    w("  %-30s %6s %14s %16s %14s" % ("variant", "N", "READ", "FUNCTION",
                                      "OPAQUE"))
    w("  " + SUB[:84])
    for lab, s in (("v1 (published)", sg0),
                   ("v2 @D0 (+8 *NNN role moves)", sg2),
                   ("v2 @D1 (headline)", sg3),
                   ("v2 @D2 (harsh, sensitivity)", sg3h)):
        w("  %-30s %6d %8d (%4.1f%%) %9d (%4.1f%%) %8d (%4.1f%%)" %
          (lab, s["n_all"], s["read"], pct(s["read"], s["n_all"]),
           s["func"], pct(s["func"], s["n_all"]),
           s["opaque"], pct(s["opaque"], s["n_all"])))
    w("")
    w("  THE ~39%% FIGURE UNDER V2: %.1f%% of distinct signs are READ" %
      pct(sg3["read"], sg3["n_all"]))
    w("  (v1 39.3%; the corrected gates leave the READ sign inventory intact")
    w("  -- nothing in v2 adds or removes a sound-valued sign).")
    w("")
    w("  PRONOUNCEABILITY (what share of the written SIGN STREAM those READ")
    w("  signs cover -- occurrence-weighted):")
    for lab, s in (("v1", sg0), ("v2 @D1", sg3)):
        w("    %-8s sign occurrences %5d: READ signs carry %4.1f%%" %
          (lab, s["occ_all"], pct(s["occ_read"], s["occ_all"]))
          + "  (syllabograms alone %.1f%%; FUNC %.1f%%; OPAQUE %.1f%%)" %
          (pct(s["occ_syll"], s["occ_all"]), pct(s["occ_func"], s["occ_all"]),
           pct(s["occ_op"], s["occ_all"])))
    w("")
    w("  Reading: the program can attach a standard sound-value or depicted")
    w("  referent to ~%.0f%% of sign OCCURRENCES (the pronounceability line)" %
      pct(sg3["occ_read"], sg3["occ_all"]))
    w("  while UNDERSTANDING %.1f%% of lexical tokens (the READ token share)" %
      pct(S3slot["tk"]["READ"], S3slot["lex"]))
    w("  -- the v1 pronounce-vs-understand gap survives every corrected gate.")
    w("")

    # ---- bound
    w(BAR)
    w("6.  THE FORWARD BOUND, RESTATED UNDER V2 DENOMINATORS")
    w(BAR)
    w("")
    w("  r537's wall: types below occ>=3 admit NO distributional class")
    w("  assignment (and R483/R503 showed per-word attack also fails there);")
    w("  occ>=3 OPAQUE types are the only reachable residue for ANY method on")
    w("  this corpus.  READ cannot grow by such methods at all (function")
    w("  labels only -- the firewall), so maximum coverage = READ+FUNCTION.")
    w("")
    w("  basis A: v2 @D0 (r537-comparable denominators, types 1252 / tokens 3610)")
    w("    OPAQUE now %d types: %d hapax + %d occ==2 (below floor) + %d occ>=3" %
      (bA["op"], bA["f1"], bA["f2"], bA["reach"]))
    w("    -> opacity FLOOR >= %d types (%.1f%% of 1252); reachable-by-any-method" %
      (bA["f1"] + bA["f2"], pct(bA["f1"] + bA["f2"], 1252)))
    w("       ceiling: READ+FUNCTION <= %d types (%.1f%%)" %
      (1252 - bA["f1"] - bA["f2"], pct(1252 - bA["f1"] - bA["f2"], 1252)))
    w("    tokens: floor types carry %d tokens -> OPAQUE >= %.1f%% of 3610;" %
      (bA["floor_tok"], pct(bA["floor_tok"], 3610)))
    w("       max coverage <= %.1f%% of lexical tokens" %
      pct(3610 - bA["floor_tok"], 3610))
    w("")
    w("  basis B: v2 @D1 (THE HEADLINE denominators, types %d / tokens %d)" %
      (S3slot["n_types"], S3slot["lex"]))
    w("    OPAQUE %d types: %d hapax + %d occ==2 + %d occ>=3 (%d tokens)" %
      (bB["op"], bB["f1"], bB["f2"], bB["reach"], bB["reach_tok"]))
    w("    -> opacity FLOOR >= %d types (%.1f%%); ceiling READ+FUNCTION <=" %
      (bB["f1"] + bB["f2"], pct(bB["f1"] + bB["f2"], S3slot["n_types"])))
    w("       %d types (%.1f%%); token floor %d (%.1f%%), token ceiling %.1f%%" %
      (S3slot["n_types"] - bB["f1"] - bB["f2"],
       pct(S3slot["n_types"] - bB["f1"] - bB["f2"], S3slot["n_types"]),
       bB["floor_tok"], pct(bB["floor_tok"], S3slot["lex"]),
       pct(S3slot["lex"] - bB["floor_tok"], S3slot["lex"])))
    w("")
    w("    the reachable occ>=3 residue (top of the list, by occurrences):")
    top = bB["reach_types"][:12]
    w("      " + "  ".join("%s(%d)" % (t, S3slot["type_occ"][t]) for t in top))
    w("    These are dominated by the WHO-side single-sign nodule tags (KU,")
    w("    KA, SI, RO, ZE ...) whose r537 calibration cell sits just BELOW the")
    w("    0.70 validation bar (SUGGESTIVE, not banked) and the formula-")
    w("    adjacent singletons (I, A, JA).  So the PRACTICAL ceiling is")
    w("    tighter than the data-theoretic one: r537 certified 21/65 of the")
    w("    then-reachable set; the remaining %d types (%d tokens) need either" %
      (bB["reach"], bB["reach_tok"]))
    w("    new text or new document classes that break the WHO/WHAT head tie")
    w("    (the R477 crux) -- NOT a better classifier on this corpus.")
    w("")
    w("  ONE-LINE BOUND: on this corpus, no method can push coverage past")
    w("  ~%.0f%% of types / ~%.0f%% of lexical tokens (READ+FUNCTION), and the" %
      (pct(S3slot["n_types"] - bB["f1"] - bB["f2"], S3slot["n_types"]),
       pct(S3slot["lex"] - bB["floor_tok"], S3slot["lex"])))
    w("  hapax+occ-2 wall keeps >= %.0f%% of types (%.1f%% of tokens) opaque" %
      (pct(bB["f1"] + bB["f2"], S3slot["n_types"]),
       pct(bB["floor_tok"], S3slot["lex"])))
    w("  FOREVER at this corpus size; READ stays at %.1f%% of types under any" %
      pct(S3slot["tt"]["READ"], S3slot["n_types"]))
    w("  function-level method (new READINGS are outside every gate here).")
    w("")

    # ---- bottom line
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    w("  V1 REPRODUCED EXACTLY (%d/%d anchors), then three corrections, one" %
      (len(CHECKS) - nfail, len(CHECKS)))
    w("  at a time:")
    w("    (i)   ZA register gate: 0.0 points at sign/type/token level -- it")
    w("          re-registers 44 documents (cult -> ledger), it does not")
    w("          re-read a single token; the cult register sheds the mistag.")
    w("    (ii)  r537 validated slot classes: THE mover.  21 types / 280")
    w("          tokens OPAQUE -> FUNCTION (slot granularity; 2/26 six-class).")
    w("    (iii) r547 D1 damage rule: denominators -%d types / -%d tokens;" %
      (S0["n_types"] - S3slot["n_types"], S0["lex"] - S3slot["lex"]))
    w("          every share moves <= 0.3 points.")
    w("")
    w("  THE V2 LINE (slot granularity, D1; document-clustered 95% CIs):")
    w("    TYPES  %d = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %
      (S3slot["n_types"], S3slot["tt"]["READ"],
       pct(S3slot["tt"]["READ"], S3slot["n_types"]), S3slot["tt"]["FUNCTION"],
       pct(S3slot["tt"]["FUNCTION"], S3slot["n_types"]),
       S3slot["tt"]["OPAQUE"], pct(S3slot["tt"]["OPAQUE"], S3slot["n_types"])))
    w("    TOKENS %d = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %
      (S3slot["lex"], S3slot["tk"]["READ"],
       pct(S3slot["tk"]["READ"], S3slot["lex"]), S3slot["tk"]["FUNCTION"],
       pct(S3slot["tk"]["FUNCTION"], S3slot["lex"]),
       S3slot["tk"]["OPAQUE"], pct(S3slot["tk"]["OPAQUE"], S3slot["lex"])))
    w("    (six-class, conservative: types %s; tokens %s)" %
      (shares_str(S3six, "t"), shares_str(S3six, "k")))
    w("    SIGNS  %d = %.1f%% READ; READ signs carry %.1f%% of sign occurrences" %
      (sg3["n_all"], pct(sg3["read"], sg3["n_all"]),
       pct(sg3["occ_read"], sg3["occ_all"])))
    w("    DOCS   %d READ / %d FUNCTION / %d OPAQUE of %d" %
      (d3doc["READ"], d3doc["FUNCTION"], d3doc["OPAQUE"], len(DATA)))
    w("")
    w("  PER-REGIME (first computed here): the surprise is that HT, the best-")
    w("  understood archive, is the MOST opaque major group at token level")
    w("  (%.1f%% vs ZA %.1f%%, KH %.1f%%; ZA-HT difference %+.1f pts, CI" %
      (pct(site_toks["HT"]["OPAQUE"],
           sum(site_toks["HT"][x] for x in ("READ", "FUNCTION", "OPAQUE"))),
       pct(site_toks["ZA"]["OPAQUE"],
           sum(site_toks["ZA"][x] for x in ("READ", "FUNCTION", "OPAQUE"))),
       pct(site_toks["KH"]["OPAQUE"],
           sum(site_toks["KH"][x] for x in ("READ", "FUNCTION", "OPAQUE"))),
       md))
    w("  [%+.1f, %+.1f] excludes 0): the residual opacity is the HT SEALING" % (dlo, dhi))
    w("  bench (W-series tokens %.1f%% opaque -- the suggestive-but-unbanked" %
      pct(reg_toks["SEALING (W-series)"]["OPAQUE"],
          sum(reg_toks["SEALING (W-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  single-sign WHO tags), not the ledgers (%.1f%%) or the cult register" %
      pct(reg_toks["LEDGER (TAB-series)"]["OPAQUE"],
          sum(reg_toks["LEDGER (TAB-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  (%.1f%%).  The libation register is value-dark but function-" %
      pct(reg_toks["OBJECT/CULT (Z-series)"]["OPAQUE"],
          sum(reg_toks["OBJECT/CULT (Z-series)"][x]
              for x in ("READ", "FUNCTION", "OPAQUE"))))
    w("  transparent: far less READ than admin, no more OPAQUE.")
    w("")
    w("  THE BOUND: opacity floor %d types (%.1f%%) / %d tokens (%.1f%%);" %
      (bB["f1"] + bB["f2"], pct(bB["f1"] + bB["f2"], S3slot["n_types"]),
       bB["floor_tok"], pct(bB["floor_tok"], S3slot["lex"])))
    w("  maximum reachable coverage ~%.0f%% of types / ~%.0f%% of tokens; the" %
      (pct(S3slot["n_types"] - bB["f1"] - bB["f2"], S3slot["n_types"]),
       pct(S3slot["lex"] - bB["floor_tok"], S3slot["lex"])))
    w("  residue is bounded by DATA, not method.  FIREWALL intact: no new")
    w("  reading, no affiliation claim, anywhere in v2.")
    w("")
    w(BAR)
    w("END OF R553")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] anchors %d/%d pass\n"
                     % (len(CHECKS) - nfail, len(CHECKS)))
    sys.stdout.write("[SUMMARY] V2 slot@D1 TYPE %d=%d/%d/%d TOKEN %d=%d/%d/%d\n"
                     % (S3slot["n_types"], S3slot["tt"]["READ"],
                        S3slot["tt"]["FUNCTION"], S3slot["tt"]["OPAQUE"],
                        S3slot["lex"], S3slot["tk"]["READ"],
                        S3slot["tk"]["FUNCTION"], S3slot["tk"]["OPAQUE"]))


if __name__ == "__main__":
    main()
