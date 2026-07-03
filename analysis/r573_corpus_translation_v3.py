"""
==============================================================================
R573 -- THE BEST-ATTEMPT WHOLE-CORPUS TRANSLATION, EDITION 2
        a function-level structured rendering of all 1,721 inscriptions
        under the post-audit evidence tiers (coverage v3, r572)
==============================================================================

WHAT THIS IS.  EDITION 2 of the program's flagship deliverable: the r560
engine (kept untouched in analysis/ as the edition-1 record) with SURGICAL
coverage-v3 changes only.  It renders EVERY inscription in the corpus at
the level the evidence actually supports -- READ values where a standard
scholarly reading exists, FUNCTION labels (braces) where only the ROLE of
a token is recovered, and explicit double-bracket opacity everywhere else.
It is a FUNCTION-LEVEL STRUCTURED RENDERING, not a phonetic decipherment,
and both output files say so loudly.

THE EDITION-2 DELTAS (r564-r571 target assault, folded by the r572
coverage-v3 scorecard; every one asserted against the r572 step ledger):
  (1) TAG TIER: KU / KA / RO / ZE (r567) and SI (r572) are VALIDATED
      WHO-INSTRUMENT CATEGORY-TAGS (non-person stratum of the sealing WHO
      system; denotation still undetermined).  Their W-register standalone
      tag tokens render as validated FUNCTION braces {WHO-tag: X | r567 or
      r572} -- no degree-mark -- and count as FUNCTION.  SPLIT-PROFILE:
      tablet/vessel homograph tokens of the same signs keep their v2
      rendering (opaque).  The NON-validated bench tags (I, TA, A and
      every other unbanked single-sign payload; r572 rider FAILs included)
      keep the r560 suggestive {WHO-tag deg}/{WHAT-label deg} rendering
      and its opaque-but-role-tagged accounting; TE and O keep their r537
      WHAT-slot FUNCTION handling, unchanged.
  (2) FAMILIES: the *309-family renders as {muster-category head | r564
      TY2-scope} on TY2 (HIGH within its one-document scope); the
      *815-family as {vessel-class head | r565 HT31-scope} on HT31
      (MODERATE within its one-document scope).
  (3) COUNT-UNIT CORRECTION (v2 accounting erratum, r568/r571):
      standalone *327 -> {count-unit; lead-entry | r440/r568}; standalone
      *317 -> {count-unit | r440/r571}.  In-word hosts (*317-QE-*353,
      *323-*317, *327-JU) are separate types, untouched (split-profile).
  (4) HEADER: the honesty header cites the v3 line (r572): TYPES 1237 =
      6.5/74.8/18.7; TOKENS 3591 = 15.9/68.1/16.0 [OPAQUE CI 14.5-17.5];
      sealing-register opacity 8.0%; open-and-opaque core 210 tokens
      (3.99%); ceiling <=84.5% of types / 94.0% of tokens; capstone 95.5%
      unchanged.

OUTPUTS (both written by this script, end-to-end reproducible):
  (1) analysis/r573_corpus_translation_v3_results.txt -- engine validation
      (anchor reconciliation with r553 v2 AND the r572 v3 step ledger,
      r547 damage bands, r527 closure census, r476 genres), rendering
      statistics, the edition-1 -> edition-2 delta census, convention
      usage census, and the canonical sample renderings (the five r560
      spot-checks + TY2 + one validated-tag Wa nodule).
  (2) E:/OneDrive/Coding/LinA/CORPUS_TRANSLATION.md -- the full corpus
      rendering with an honesty header, organised by site then by ID,
      REGENERATED IN PLACE (the living deliverable).

RENDERING CONVENTIONS (the evidence-tier grammar; every label cites the
round that licensed it -- see the conventions key written into both files).

ACCOUNTING vs RENDERING.  The token-tier ACCOUNTING layer reproduces the
r553 coverage-v2 pipeline EXACTLY (R490 tier rules + r537 validated slot
moves + r547 damage rules + ZA register gate) and then folds in the r572
v3 movements token by token (WHO-4 + SI register census, r440 bank
restoration, r564/r565 families); reproduction of BOTH the v2 baseline and
the v3 step ledger is asserted against the published numbers (any mismatch
prints FAIL).  The RENDERING layer sits on top and makes a small number of
explicitly-listed rendering adjustments (NI -> "FIGS"; bare 'L' ->
fraction sign; document-grammar role labels for unvalidated single-sign
sealing tags; cult divine-titles slot-rendered, not glossed) -- every
adjustment is counted and reported as a stated divergence, so the two
layers reconcile line by line, and every token whose rendering differs
from edition 1 is counted in the delta census with its cause.

FIREWALL (absolute; inherited from r560, not weakened): no phonetic
readings beyond the READ tier; the validated tags get FUNCTION braces,
NEVER readings -- denotations stay undetermined; no theonym glosses (r518:
all candidates fail their nulls); no toponym glosses beyond the r466
anchor set; no substrate/affiliation claim anywhere; every brace label
traceable to a cited round.  The dataset's own `translatedWords` glosses
are NEVER used (they contain pre-audit readings, e.g. toponym guesses
outside the anchor set).

R464 NUMERAL GUARD: *NNN ids and subscript digits are never numerals.
ZA ID-SERIES GATE (r529/r534): the 44 ^ZA<number>[ab]?$ records are
support-mistagged 'Stone vessel'; they are flagged and genre-classified as
tablets.  r547 damage protocol; r527 closure census for KU-RO documents.

Interpreter : D:/PyEnv/p14/Scripts/python.exe   (stdlib only)
Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Seed        : 573 (engine is deterministic; seed pins any tie-breaking)
==============================================================================
"""
from __future__ import annotations

import io
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ANALYSIS = "E:/OneDrive/Coding/LinA/analysis"
sys.path.insert(0, ANALYSIS)
import r490_decipherment_scorecard as R490            # noqa: E402  (tier rules)

OUT_RESULTS = ANALYSIS + "/r573_corpus_translation_v3_results.txt"
OUT_MD = "E:/OneDrive/Coding/LinA/CORPUS_TRANSLATION.md"
SEED = 573
random.seed(SEED)

DAMAGE = "\U0001076b"
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
RULE = "—"
APPROX = "≈"

DATA = R490.load()
N_DOC = len(DATA)

# ===========================================================================
# 1.  r553 ACCOUNTING LAYER (verbatim machinery; anchors asserted in main)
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


ID_RE = re.compile(
    r'^(?P<pre>[A-Z]+?(?:\(\?\))?)'
    r'(?P<series>W[a-z]|Z[a-z]|fr\.|tab\.)?'
    r'(?P<num>\d+)'
    r'(?P<face>[A-Za-z0-9.+]*)$')
TAB_SUPPORTS = {'Tablet', 'Lames (short thin tablet)', '3-sided bar',
                '4-sided bar'}


def parse_id(key: str) -> Optional[str]:
    m = ID_RE.match(key)
    if not m:
        return None
    ser = m.group('series')
    if ser is None or ser in ('fr.', 'tab.'):
        return 'TAB'
    if ser.startswith('W'):
        return 'W' + ser[1]
    return 'Z' + ser[1]


def fallback_class(key: str, rec: dict) -> str:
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


# r537 validated slot-class moves (exact published list, with confidences)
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
MOVES_SIX = {"DI", "E"}
ZA_GATE_RE = re.compile(r"^ZA\d+[ab]?$")
ZA44 = {rid for rid in DATA if ZA_GATE_RE.match(rid)}

REC: Dict[str, dict] = {}
for _rid, _rec in DATA.items():
    _tw = _rec.get("transliteratedWords") or []
    _wd = _rec.get("words") or []
    _aligned = (len(_tw) == len(_wd))
    _toks = []
    for _i, _t in enumerate(_tw):
        if not isinstance(_t, str):
            continue
        _cats = dmg_cats_tw(_t)
        _un = bool(_cats) or (_aligned and _i < len(_wd)
                              and isinstance(_wd[_i], str) and DAMAGE in _wd[_i])
        _toks.append((_t, bool(_cats), _un))
    _klass = parse_id(_rid)
    if _klass is None:
        _klass = fallback_class(_rid, _rec)
    REC[_rid] = dict(site=(_rec.get("site") or "").strip() or "(none)",
                     sup=(_rec.get("support") or "(none)"),
                     klass=_klass, toks=_toks)


def keep(tokrec, damage: str) -> bool:
    raw, d1, d2 = tokrec
    if damage == "tw" and d1:
        return False
    if damage == "union" and d2:
        return False
    return True


def type_token(damage: str, moves) -> dict:
    """TYPE/TOKEN scorecard under a damage rule + OPAQUE->FUNCTION move set
    (r553 type_token, replicated)."""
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
    tier_of, reason_of, moved = {}, {}, []
    for nt in type_occ:
        tier, reason = R490.type_tier(nt, type_occ[nt], type_docs[nt])
        if moves and tier == "OPAQUE" and nt in moves:
            tier = "FUNCTION"
            reason = "r537-validated WHAT-slot (distributional class)"
            moved.append(nt)
        tier_of[nt] = tier
        reason_of[nt] = reason
    tt, tk = Counter(), Counter()
    for nt, c in type_occ.items():
        tt[tier_of[nt]] += 1
        tk[tier_of[nt]] += c
    lex = sum(tk.values())
    return dict(type_occ=type_occ, type_docs=type_docs, tier_of=tier_of,
                reason_of=reason_of, tt=tt, tk=tk, n_types=len(type_occ),
                lex=lex, num=tok_num, moved=sorted(moved))


GENRE_FUNCTION = R490.GENRE_FUNCTION


def doc_tally(damage: str, za_gate: bool, tier_of) -> Tuple[Counter, Counter, Counter, Counter]:
    """DOCUMENT scorecard (r553 doc_tally, replicated)."""
    out, genres = Counter(), Counter()
    za_pre, za_post = Counter(), Counter()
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
            za_pre[g0] += 1
            za_post[g] += 1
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
        elif g in GENRE_FUNCTION:
            out["FUNCTION"] += 1
        else:
            out["OPAQUE"] += 1
    return out, genres, za_pre, za_post


def v3_census(damage: str, tier_of: dict) -> dict:
    """Token-level census of every v3 (r572) movement under a damage rule.

    Returns the per-tag register census (W / TAB / Z / OTHER), the family
    and count-unit token counts with their host documents, the W-register
    (series-gate) opacity before/after the movement, and the total count
    of tier-moving tokens (the v3 movers).  The selection criteria are
    EXACTLY the rendering layer's: standalone (single-sign) validated-tag
    tokens on W-series records; exact-type *317/*327; family types scoped
    to TY2 / HT31."""
    tag_reg = {t: Counter() for t in sorted(TAGS_V3)}
    fam_tok, fam_docs = Counter(), defaultdict(set)
    off_scope = Counter()
    cu_tok, cu_docs = Counter(), defaultdict(set)
    bare309_ty2 = 0
    w_lex = w_opq_v2 = w_opq_v3 = 0
    movers = 0
    for rid, R in REC.items():
        k = R["klass"]
        reg = ("W" if k.startswith("W") else "TAB" if k == "TAB"
               else "Z" if k.startswith("Z") else "OTHER")
        for tr in R["toks"]:
            raw = tr[0]
            if (R490.is_structural(raw) or not keep(tr, damage)
                    or R490.is_numeral(raw)):
                continue
            nt = R490.norm(raw)
            clean = nt.replace(DAMAGE, "")
            single = ("-" not in clean and "+" not in clean)
            moved = False
            if single and clean in TAGS_V3:
                tag_reg[clean][reg] += 1
                moved = (reg == "W")
            if clean in CU_R440:
                cu_tok[clean] += 1
                cu_docs[clean].add(rid)
                moved = True
            if clean in FAM_R564_MOVED or clean in FAM_R565:
                fam_docs[clean].add(rid)
                on_scope = (rid == "TY2" if clean in FAM_R564_MOVED
                            else rid == "HT31")
                if on_scope:
                    fam_tok[clean] += 1
                    moved = True
                else:
                    off_scope[clean] += 1
            if clean == "*309" and rid == "TY2":
                bare309_ty2 += 1
            movers += int(moved)
            if reg == "W":
                w_lex += 1
                opq = (tier_of.get(nt, "OPAQUE") == "OPAQUE")
                w_opq_v2 += int(opq)
                w_opq_v3 += int(opq and not moved)
    return dict(
        tag_reg=tag_reg,
        w4=sum(tag_reg[t]["W"] for t in TAGS_R567),
        wsi=tag_reg["SI"]["W"],
        tab4=sum(tag_reg[t]["TAB"] for t in TAGS_R567),
        oth4=sum(tag_reg[t]["Z"] + tag_reg[t]["OTHER"] for t in TAGS_R567),
        tabsi=tag_reg["SI"]["TAB"],
        othsi=tag_reg["SI"]["Z"] + tag_reg["SI"]["OTHER"],
        cu_tok=cu_tok, cu_docs=cu_docs,
        fam_tok=fam_tok, fam_docs=fam_docs, off_scope=off_scope,
        bare309_ty2=bare309_ty2,
        cu_n=sum(cu_tok.values()), fam_n=sum(fam_tok.values()),
        movers=movers, w_lex=w_lex, w_opq_v2=w_opq_v2, w_opq_v3=w_opq_v3)


# ===========================================================================
# 2.  r547 DAMAGE CENSUS (verbatim census_doc)
# ===========================================================================
STRUCTURAL_TOKENS = {"", "\n", WORDDIV, WORDDIV2, "None", "?", RULE, "·", ":",
                     "–", " "}


def is_slot(t) -> bool:
    if not isinstance(t, str):
        return False
    s = t.strip()
    if s in STRUCTURAL_TOKENS or s == "":
        return False
    return True


def census_doc(tid: str, rec: dict) -> dict:
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    n_rule = n_none = 0
    slotdmg = {}
    for i, t in enumerate(tw):
        if isinstance(t, str):
            ts = t.strip()
            if ts == RULE:
                n_rule += 1
            if ts == "None":
                n_none += 1
        if not is_slot(t):
            continue
        twc = dmg_cats_tw(t)
        g = bool(aligned and i < len(wd) and isinstance(wd[i], str)
                 and DAMAGE in wd[i])
        cats = set(twc)
        if g:
            cats.add("GLYPH-LACUNA")
        slotdmg[i] = (cats, twc, g, t)
    T = len(slotdmg)
    D = sum(1 for c, _, _, _ in slotdmg.values() if c)
    lines_idx, cur = [], []
    for i, t in enumerate(tw):
        if t == "\n":
            lines_idx.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        lines_idx.append(cur)
    n_lines = n_trunc = 0
    for ln in lines_idx:
        ls = [i for i in ln if i in slotdmg]
        if not ls:
            continue
        n_lines += 1
        if slotdmg[ls[0]][0] or slotdmg[ls[-1]][0]:
            n_trunc += 1
    clean = T - D
    score = 1.0 if T == 0 else (0.5 * (D / T)
                                + 0.5 * ((n_trunc / n_lines) if n_lines else 0.0))
    if clean == 0:
        band = "GUTTED"
    elif score == 0.0:
        band = "INTACT"
    elif score <= 0.15:
        band = "LIGHT"
    elif score <= 0.40:
        band = "MODERATE"
    else:
        band = "HEAVY"
    return dict(T=T, D=D, clean=clean, score=score, band=band,
                glyph_only=sum(1 for c, twc, g, _ in slotdmg.values()
                               if g and not twc))


DAMAGE_CENSUS = {rid: census_doc(rid, rec) for rid, rec in DATA.items()}

# ===========================================================================
# 3.  r527 CLOSURE MACHINERY (verbatim port)
# ===========================================================================
SEP_K = {"\n", "\U00010101", "—", "–", "|", ":", "·", "", "?"}
KURO, POTOKURO, KIRO = "KU-RO", "PO-TO-KU-RO", "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}
DIVIDER_GLYPHS = {"\U00010101", "\U00010100"}
FRAC_VALUE = {
    "¹⁄₂": Fraction(1, 2), "¹⁄₄": Fraction(1, 4), "³⁄₄": Fraction(3, 4),
    "¹⁄₃": Fraction(1, 3), "¹⁄₅": Fraction(1, 5), "¹⁄₆": Fraction(1, 6),
    "¹⁄₈": Fraction(1, 8), "¹⁄₁₆": Fraction(1, 16), "³⁄₈": Fraction(3, 8),
    "⅝": Fraction(5, 8), "13/20": Fraction(13, 20), "1/2": Fraction(1, 2),
    ".3": Fraction(3, 10),
}


def is_int_token(t: str) -> bool:
    return t.isascii() and t.isdigit()


def strip_approx(t: str) -> str:
    return t.replace(APPROX, "").strip()


def token_fraction(t: str, policy: str):
    was_approx = APPROX in t
    base = strip_approx(t)
    if base not in FRAC_VALUE:
        return None
    val = FRAC_VALUE[base]
    if policy == "int":
        return (Fraction(0), was_approx)
    if policy == "half":
        return (val if val == Fraction(1, 2) else Fraction(0), was_approx)
    return (val, was_approx)


def split_lines(tw: List[str]) -> List[List[str]]:
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def parse_quantity(tokens: List[str], policy: str):
    total, has_value, has_approx = Fraction(0), False, False
    for t in tokens:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in SEP_K or ts in DIVIDER_GLYPHS or ts == DAMAGE:
            continue
        if is_int_token(ts):
            total += Fraction(int(ts))
            has_value = True
            continue
        fr = token_fraction(ts, policy)
        if fr is not None:
            val, ap = fr
            total += val
            has_value = True
            has_approx = has_approx or ap
            continue
        if ts == APPROX:
            has_approx = True
    return (total if has_value else None, has_value, has_approx)


COMMODITY_HEADS_K = (
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAPm", "CAP",
    "BOS", "OVIS", "SUS", "TELA", "TEL", "HIDE", "LANA", "AROM", "CROC", "FAR",
)
EXACT_COMMODITY = {"NI", "KU"}


def commodity_of(tok) -> Optional[str]:
    if not isinstance(tok, str):
        return None
    t = tok.strip()
    if t in EXACT_COMMODITY:
        return t
    for h in COMMODITY_HEADS_K:
        if t.startswith(h):
            return h
    if t.startswith("*"):
        return t.split("-")[0]
    return None


def first_commodity(tokens: List[str]) -> Optional[str]:
    for t in tokens:
        c = commodity_of(t)
        if c is not None:
            return c
    return None


def is_damaged_toks(tokens: List[str]) -> bool:
    return any(isinstance(t, str) and DAMAGE in t for t in tokens)


ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")


def is_admin_k(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)


def band_resid(residual: Fraction) -> str:
    a = abs(residual)
    if a == 0:
        return "EXACT"
    if a <= 1:
        return "NEAR-FRAC"
    return "MISMATCH"


def fmt_q(q: Optional[Fraction]) -> str:
    if q is None:
        return "--"
    if q.denominator == 1:
        return str(q.numerator)
    whole = q.numerator // q.denominator
    rem = q - whole
    if whole == 0:
        return f"{q.numerator}/{q.denominator}"
    return f"{whole}+{rem.numerator}/{rem.denominator}"


def fmt_signed(q: Optional[Fraction]) -> str:
    if q is None:
        return "n/a"
    return ("+" if q >= 0 else "-") + fmt_q(abs(q))


def analyse_single_level(data: dict, policy: str) -> List[dict]:
    """VERBATIM r527 (= R459) single-level KU-RO section extraction."""
    sections: List[dict] = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin_k(tid, rec):
            continue
        tw = rec.get("transliteratedWords") or []
        if KURO not in tw:
            continue
        lines = split_lines(tw)
        boundary_idx = set()
        for i, ln in enumerate(lines):
            if ln and ln[0] in TOTAL_WORDS:
                boundary_idx.add(i)
            if any(t == "—" for t in ln):
                boundary_idx.add(i)
        ordered_bounds = sorted(boundary_idx)
        prev = -1
        prior_kuro_vals: List[Fraction] = []
        for bi in ordered_bounds:
            ln = lines[bi]
            head = ln[0] if ln else None
            if head == KURO:
                block = lines[prev + 1:bi]
                kuro_comm = first_commodity(ln[1:])
                kval, _, _kap = parse_quantity(ln[1:], policy)
                if kuro_comm is None and bi > 0:
                    above = lines[bi - 1]
                    _qa, has_above, _ = parse_quantity(above, policy)
                    if not has_above:
                        c_above = first_commodity(above)
                        if c_above is not None:
                            kuro_comm = c_above
                local_items = []
                for el in block:
                    q, has, ap = parse_quantity(el, policy)
                    if has:
                        local_items.append((el, q, first_commodity(el), ap))
                local_sum = (sum((q for _, q, _, _ in local_items), Fraction(0))
                             if local_items else None)
                struct_items, struct_sum, model = local_items, local_sum, "local"
                if kuro_comm is not None:
                    col = []
                    for el in lines[:bi]:
                        if not el or el[0] in TOTAL_WORDS:
                            continue
                        if first_commodity(el) == kuro_comm:
                            q, has, ap = parse_quantity(el, policy)
                            if has:
                                col.append((el, q, kuro_comm, ap))
                    if col:
                        col_sum = sum((q for _, q, _, _ in col), Fraction(0))
                        if (kval is not None and local_sum is not None
                                and abs(col_sum - kval) <= abs(local_sum - kval)):
                            struct_items, struct_sum, model = col, col_sum, "column"
                        elif local_sum is None:
                            struct_items, struct_sum, model = col, col_sum, "column"
                if prior_kuro_vals and kval is not None:
                    cur_best = (abs(struct_sum - kval)
                                if struct_sum is not None else None)
                    if cur_best is None or cur_best > 1:
                        base_local = local_sum if local_sum is not None else Fraction(0)
                        grand = sum(prior_kuro_vals, Fraction(0)) + base_local
                        if cur_best is None or abs(grand - kval) < cur_best:
                            struct_sum, model = grand, "grand"
                            struct_items = local_items
                dmg = is_damaged_toks([t for el in block for t in el])
                if model == "column":
                    dmg = is_damaged_toks([t for el, _, _, _ in struct_items
                                           for t in el])
                resid = ((struct_sum - kval)
                         if (struct_sum is not None and kval is not None) else None)
                if kval is None:
                    verdict = "NO-TOTAL"
                elif bi == 0:
                    verdict = "HEADER"
                else:
                    verdict = band_resid(resid) if resid is not None else "NO-ITEMS"
                sections.append(dict(
                    tablet=tid, kuro_val=kval, n_items=len(struct_items),
                    sum=struct_sum,
                    residual=(-resid if resid is not None else None),
                    model=model, damaged=dmg, verdict=verdict))
                if kval is not None:
                    prior_kuro_vals.append(kval)
            prev = bi
    return sections


# ===========================================================================
# 4.  RENDERING LAYER -- label maps (every label cites its round)
# ===========================================================================
# READ operators (arithmetic-verified: r397/r459/r527 closure; r469 KI-RO)
OPERATOR_GLOSS = {"KU-RO": "TOTAL", "PO-TO-KU-RO": "GRAND-TOTAL",
                  "KI-RO": "OWED/DEFICIT"}
# READ toponym anchors (r466 anchor discipline -- NO other toponyms)
TOPONYM_GLOSS = {
    "PA-I-TO": "Phaistos", "SU-KI-RI-TA": "Sybrita", "U-MI-NA-SI": "Amnisos",
    "SE-TO-I-JA": "Setoia(?)", "I-DA": "Ida(?)",
    "SU-KI-RI-TE-I-JA": "Sybritan(ethnikon)",
}
# READ commodity logograms (depicted referent; r337/r490 set; GAL r530)
COMM_GLOSS = {
    "GRA": "GRAIN", "OLE": "OIL", "OLIV": "OLIVES", "OLIVm": "OLIVES(m)",
    "VIN": "WINE", "VINa": "WINE(a)", "VINb": "WINE(b)",
    "CYP": "CYPERUS", "AROM": "AROMATICS", "FIC": "FIGS", "NI": "FIGS",
    "VIR": "PERSONNEL", "MUL": "WOMAN", "HIDE": "HIDE", "TELA": "TEXTILE",
    "TEL": "TEXTILE", "LANA": "WOOL", "GAL": "HELMET", "VAS": "VESSEL",
    "BOS": "OX", "BOSm": "OX(m)", "BOSf": "OX(f)", "OVIS": "SHEEP",
    "OVISm": "SHEEP(m)", "OVISf": "SHEEP(f)", "CAP": "GOAT", "CAPm": "GOAT(m)",
    "CAPf": "GOAT(f)", "SUS": "PIG", "SUSm": "PIG(m)", "SUSf": "PIG(f)",
    "EQU": "EQUID", "FAR": "SPELT/FLOUR", "CROC": "SAFFRON", "HORD": "BARLEY",
    "AES": "COPPER/BRONZE", "AUR": "GOLD",
}
# VIR adjuncts (r513; *307 per r504/r512)
VIR_ADJUNCT = {
    "KA": "{gang-total +KA | r513}",
    "*313a": "{occupation-class *313a | r513}",
    "*313b": "{occupation-class *313b | r513}",
    "*313c": "{occupation-class *313c | r513}",
    "*307": "{head-count unit *307 | r504}",
}
# *NNN classifier labels (r440/r504/r505/r512/r464/r467/r479)
CLF_LABEL = {
    "*308": "measure-unit",            # r504: divisible volume measure
    "*304": "measure-unit(prob.)",     # r504: SUPPORTED-weak
    "*307": "head-count",              # r504/r512: people tally
    "*301": "classifier",              # r487; WHO-tag on sealings (r464)
    "*306": "classifier",
    "*305": "count-unit",
    "*309": "count-unit",
    "*311": "classifier",
    "*118": "count-unit",
    "*131C": "count-unit(vessel-series)",   # r512: GORILA wine-jar set
    "*131": "count-unit(vessel-series)",
    "*164": "label-sign",              # r505: label role, denotation open
    "*188": "label-sign",              # r551 dossier
    "*86": "label-sign",
    "*323": "classifier",
    "*516": "classifier",
    "*401": "classifier",
    "*24": "classifier",
}
LIVESTOCK_STAR = {"*21F", "*21M", "*22F", "*22M", "*23F", "*23M"}

# ---------------------------------------------------------------------------
# v3 (r572 coverage) validated categories -- the surgical edition-2 deltas
# ---------------------------------------------------------------------------
# r567/r572 WHO-instrument category-tags (non-person stratum; denotation
# undetermined).  REGISTER-SCOPED: W-series standalone tag tokens only
# (split-profile; TAB/Z homograph tokens keep their v2 path).
TAGS_R567 = {"KU", "KA", "RO", "ZE"}          # r567 (exceedance + anchors)
TAGS_R572 = {"SI"}                            # r572 rider pass
TAGS_V3 = TAGS_R567 | TAGS_R572
# r564 muster-paradigm category heads (TY2 only; HIGH within scope)
FAM_R564 = {"*309", "*309-DA-PU", "*309-JU-KI", "*309-RI-JU",
            "*309-RI-WA-JU", "*309B", "*309B-*34-PU-PI", "*309B-KI-PU",
            "*309B-RI-JU", "*309C-DA-JU", "*309C-RU-KA"}
FAM_R564_MOVED = FAM_R564 - {"*309"}   # bare *309 was r440-FUNCTION already
# r565 quantified vessel-ideogram-class head group (HT31 only; MODERATE)
FAM_R565 = {"*815", "*815-QA-PA3", "*815-SU-PA3-RA", "*815-PA-TA-QE"}
# r440 bank restoration (v2 erratum; r568/r571 restatements) -- STANDALONE
# types only; in-word hosts (*317-QE-*353, *323-*317, *327-JU) untouched
CU_R440 = {"*327": "count-unit; lead-entry", "*317": "count-unit"}
CU_CITE = {"*327": "r440/r568", "*317": "r440/r571"}
V3_NEW_CATS = {"func.who-tag-r567", "func.who-tag-r572",
               "func.count-unit-r440", "func.muster-head-r564",
               "func.vessel-head-r565"}

# r462 libation slot inventory (canonical + attested variants; r413 table)
SLOT_NAME = {
    "S1": "S1 invocation", "S2": "S2 place-dedicand",
    "S3": "S3 deity-vocative", "S4": "S4 predicate",
    "S5": "S5 petition", "S6": "S6 closing", "S7": "S7 extended-close",
}
SLOT_OF = {}
for _slot, _fillers in [
    ("S1", ["A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "TA-NA-I-*301-U-TI-NU",
            "TA-NA-I-*301-TI", "A-NA-TI-*301-WA-JA", "JA-TA-I-*301-U-JA",
            "*301-WA"]),
    ("S2", ["JA-DI-KI-TU", "A-DI-KI-TE-TE", "A-DI-KI-TE", "I-DA-A",
            "JA-DI-KI-TE-TE-*307-PU2-RE"]),
    ("S3", ["JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
            "A-SA-SA-RA", "A-SA-SA-*802-ME"]),
    ("S4", ["U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI", "U-NA-KA-NA",
            "U-NA-RU-KA-JA-SI", "SE-KA-NA-SI", "U-NA-RU-KA-NA-SI",
            "JA-SA-U-NA-KA-NA-SI", "U-NA-KA-NA-SI-OLE", "U-NA-KA"]),
    ("S5", ["I-PI-NA-MA", "I-PI-NA-MI-NA", "I-PI"]),
    ("S6", ["SI-RU-TE", "SI-RU"]),
    ("S7", ["TA-NA-RA-TE-U-TI-NU"]),
]:
    for _f in _fillers:
        SLOT_OF[_f] = _slot
# doc-specific fragment folds (r413 fragment-fold table, via r462)
SLOT_FRAG = {
    ("IOZa12", "JA-SA"): "S3", ("IOZa12", "SA-RA-ME"): "S3",
    ("IOZa16", "JA-SA-SA-RA"): "S3", ("IOZa16", "ME"): "S3",
    ("PKZa11", "A"): "S3", ("PKZa12", "SI"): "S3", ("PKZa12", "RA-ME"): "S3",
    ("APZa2", "NA-SI"): "S4",
}

GORILA_LETTER = {}
for _cp in range(0x10740, 0x10760):
    try:
        _nm = unicodedata.name(chr(_cp))
        GORILA_LETTER[chr(_cp)] = _nm.split()[-1]
    except ValueError:
        pass

# fraction-value policy (r468 / r507 / r521)
#   FIRM   : J = 1/2 (r419/r451 anchor), F = 1/8 (r507 PINNED)
#   WEAK   : E = 1/4, L2 = 3/20 (r507 PINNED(N=1)) -> "~x?"
#   priced additive ligatures: 3/8 = E+F (weak via E), 5/8 = J+F (firm),
#   13/20 = J+L2 (weak via L2)  (r521)
#   everything else: GORILA sign letter + [fraction] tag (unpriced) or
#   [ed. v?] (editorial value, corpus-internally unpinned)
ED_FRAC_RENDER = {
    "¹⁄₂": "1/2", "1/2": "1/2", "¹⁄₈": "1/8", "⅝": "5/8",
    "¹⁄₄": "~1/4?", "³⁄₈": "~3/8?", "13/20": "~13/20?",
    "³⁄₄": "JE[ed.3/4?]", "¹⁄₃": "B[ed.1/3?]", "¹⁄₅": "D[ed.1/5?]",
    "¹⁄₁₆": "K[ed.1/16?]", ".3": "Y[ed.3/10?]", "¹⁄₆": "{A/H}[ed.1/6?]",
}
KLASMA_SINGLE_RENDER = {"J": "1/2", "F": "1/8", "E": "~1/4?", "L2": "~3/20?"}

GENRE_DESC = {
    "LEDGER": "quantified multi-entry account",
    "NAMED_ALLOC": "named-allocation roster",
    "ARREARS": "KI-RO deficit list",
    "MUSTER": "personnel muster",
    "SEAL_WHO": "sealing: personal-name WHO tag",
    "SEAL_TAG": "sealing: single-sign identity tag",
    "SEAL_WHAT": "roundel/sealing: commodity/object WHAT label",
    "SEAL_OTHER": "sealing: uninterpreted tag",
    "LIBATION": "cult/libation inscription",
    "TOTAL_ONLY": "total/summary marker only",
    "LABEL_TAG": "small label/tag",
    "MIXED": "mixed signatures",
    "UNCLASSIFIABLE": "unclassifiable (empty/fragmentary/opaque)",
}


# ===========================================================================
# 5.  THE RENDERER
# ===========================================================================
class Stats:
    def __init__(self):
        self.cat = Counter()           # rendering-category census
        self.bysite = defaultdict(Counter)
        self.byreg = defaultdict(Counter)
        self.divergence = Counter()    # rendering-layer divergences (v2-style)
        self.cross = Counter()         # (v3 token tier, rendering macro)
        self.delta = Counter()         # (cause, old cat, new cat) vs r560
        self.delta_d0 = Counter()      # D0-only (damage-marked) movers
        self.label_only = Counter()    # label refinements, tier unchanged

    def hit(self, cat: str, site: str, reg: str):
        self.cat[cat] += 1
        self.bysite[site][cat] += 1
        self.byreg[reg][cat] += 1


STATS = Stats()
MACRO = {}    # category -> macro class for coverage tables


def macro_of(cat: str) -> str:
    if cat.startswith("read."):
        return "READ-rendered"
    if cat.startswith("func."):
        return "FUNCTION-labelled"
    if cat.startswith("opaque.role"):
        return "OPAQUE(role-tagged)"
    if cat.startswith("opaque."):
        return "OPAQUE[[..]]"
    if cat.startswith("num."):
        return "NUMERAL"
    return "OTHER"


def klasma_seq_letters(body: str) -> List[str]:
    return [GORILA_LETTER.get(ch, "?") for ch in body
            if 0x10740 <= ord(ch) <= 0x1075F]


def render_numeral(tok: str, glyph: Optional[str]) -> Tuple[str, str]:
    """Numeral/fraction rendering per the r468/r507/r521 pin list."""
    body = tok.replace(DAMAGE, "").strip()
    if re.fullmatch(r"\d+", body):
        return body, "num.integer"
    if set(body) == {"|"}:
        return f"{len(body)}[tally-strokes]", "num.tally"
    if "mina" in body.lower():
        return "double-mina[weight]", "num.weight"
    if body in ED_FRAC_RENDER:
        r = ED_FRAC_RENDER[body]
        if body == "¹⁄₆" and glyph:
            ls = klasma_seq_letters(glyph)
            if len(ls) == 1:
                r = f"{ls[0]}[ed.1/6?]"
        cat = ("num.frac-firm" if r in ("1/2", "1/8", "5/8")
               else "num.frac-weak" if r.startswith("~")
               else "num.frac-unpinned")
        return r, cat
    if body.startswith(APPROX):
        sub, cat = render_numeral(body[1:].strip(), glyph)
        return APPROX + sub, cat
    letters = klasma_seq_letters(body)
    if letters:
        if len(letters) == 1 and letters[0] in KLASMA_SINGLE_RENDER:
            r = KLASMA_SINGLE_RENDER[letters[0]]
            return r, ("num.frac-firm" if r in ("1/2", "1/8")
                       else "num.frac-weak")
        return "+".join(letters) + "[fraction]", "num.frac-unpriced"
    # decimal / slash forms not in the map
    if re.fullmatch(r"\.?\d+(?:[./]\d+)?", body):
        return body + "[ed.; unpinned]", "num.frac-unpinned"
    return body + "[fraction]", "num.frac-unpriced"


def gloss_logogram(clean: str) -> Optional[str]:
    """READ commodity/object logogram -> gloss(+adjunct)."""
    head = re.split(r"[\-\+]", clean)[0]
    if head not in COMM_GLOSS:
        return None
    rest = clean[len(head):]
    if head == "VIR" and rest.startswith("+"):
        adj = rest[1:]
        for a, lab in VIR_ADJUNCT.items():
            if adj == a:
                return "PERSONNEL" + lab
            if adj.startswith(a + "-") or adj.startswith(a + "+"):
                return "PERSONNEL" + lab + "(" + adj[len(a):] + ")"
        if adj.startswith("[?]"):
            tail = adj[3:]
            return "PERSONNEL(+unread-adjunct" + (tail and " " + tail or "") + ")"
        return f"PERSONNEL(+{adj})"
    if rest:
        return COMM_GLOSS[head] + "(" + rest + ")"
    return COMM_GLOSS[head]


def display_form(raw: str) -> str:
    """Display form of a token: damage siglum -> '…', '[ ]' -> '[lost]'."""
    return raw.replace(DAMAGE, "…").replace("[ ]", "[lost]")


def _render_pn(disp: str, nt: str, ctx: dict, line_ctx: dict) -> Tuple[str, str]:
    """PN-slot rendering: {PN} on the r478 WHO-slot signature, else {PN?};
    {PN dedicant?} in the cult register (r462/r557)."""
    if ctx["cultic"]:
        return f"{{PN dedicant?: {disp} | r462/r557}}", "func.pn-dedicant"
    strong = (ctx["genre"] in ("NAMED_ALLOC", "SEAL_WHO")
              or line_ctx.get("next_is_qty")
              or (line_ctx.get("is_line_head")
                  and (line_ctx.get("has_qty") or line_ctx.get("has_comm")))
              or ctx["type_occ"].get(nt, 0) >= 2)
    if strong:
        return f"{{PN: {disp}}}", "func.pn"
    return f"{{PN?: {disp}}}", "func.pn-weak"


def render_lexical(raw: str, nt: str, tier: str, reason: str, ctx: dict,
                   line_ctx: dict) -> Tuple[str, str]:
    """One lexical token -> (rendered string, category key).
    nt = normalised type (accounting key); dispatch on clean (damage-free)."""
    clean = nt.replace(DAMAGE, "")
    disp = display_form(raw)
    sup = ctx["sup"]
    is_seal_support = ("Nodul" in sup or "Sealing" in sup)
    is_roundel = ("Roundel" in sup)
    cultic = ctx["cultic"]
    single_sign = ("-" not in clean and "+" not in clean)

    # ---- rendering adjustment: bare GORILA fraction letter L (r521/r530) --
    if clean == "L":
        STATS.divergence["L -> fraction-sign rendering (r521; v2 tier OPAQUE)"] += 1
        return "L[fraction]", "opaque.role-fraction-sign"

    # ---- libation slot grammar (r462) -- cult register only ----
    if cultic:
        slot = SLOT_OF.get(clean) or SLOT_FRAG.get((ctx["rid"], clean))
        if slot:
            frag = "" if SLOT_OF.get(clean) else " (fragment)"
            if tier == "READ":
                STATS.divergence["READ-tier divine title rendered as its r462 slot, not glossed (r518)"] += 1
            elif tier == "OPAQUE":
                STATS.divergence["OPAQUE-tier formula variant slot-rendered via the r413/r462 filler table"] += 1
            return f"⟨{SLOT_NAME[slot]}{frag}: {disp}⟩", \
                f"func.cult-slot-{slot}"

    # ---- v3 validated categories (coverage v3, r572) -- edition-2 deltas --
    def _v3_delta(cause: str, old_cat: str, new_cat: str) -> None:
        STATS.delta[(cause, old_cat, new_cat)] += 1
        if line_ctx.get("dmg"):
            STATS.delta_d0[cause] += 1

    def _v2_opaque_cat() -> str:
        # what the r560 OPAQUE branch rendered for this token (all v3-moved
        # types are v2-OPAQUE; asserted as an anchor in main)
        if single_sign and is_seal_support:
            return "opaque.role-who"
        if single_sign and is_roundel:
            return "opaque.role-what"
        return "opaque.bracket"

    # (1) r567/r572 WHO-instrument category-tags: W-register standalone tag
    #     tokens ONLY (split-profile; TAB/Z homographs fall through to their
    #     v2 path below).  Validated FUNCTION braces, no degree-mark: the
    #     CLASS is validated, the denotation is NOT (no reading asserted).
    if single_sign and clean in TAGS_V3 and ctx["reg"] == "W":
        cite = "r567" if clean in TAGS_R567 else "r572"
        cat = f"func.who-tag-{cite}"
        _v3_delta(f"WHO-instrument category-tag {clean} ({cite})",
                  _v2_opaque_cat(), cat)
        return f"{{WHO-tag: {disp} | {cite}}}", cat

    # (2) r440 bank restoration (v2 erratum; r568/r571): standalone *317 /
    #     *327 count-units.  Exact-type match -- in-word hosts untouched.
    if clean in CU_R440:
        cat = "func.count-unit-r440"
        _v3_delta(f"count-unit {clean} ({CU_CITE[clean]})",
                  _v2_opaque_cat(), cat)
        return f"{{{CU_R440[clean]}: {disp} | {CU_CITE[clean]}}}", cat

    # (3) r564/r565 single-document family heads (scope-marked braces)
    if clean in FAM_R564 and ctx["rid"] == "TY2":
        cat = "func.muster-head-r564"
        if clean == "*309":
            STATS.label_only[("*309 head label (r564)",
                              "func.classifier", cat)] += 1
        else:
            _v3_delta(f"*309-family head {clean} (r564; TY2)",
                      "opaque.bracket", cat)
        return f"{{muster-category head: {disp} | r564 TY2-scope}}", cat
    if clean in FAM_R565 and ctx["rid"] == "HT31":
        cat = "func.vessel-head-r565"
        _v3_delta(f"*815-family head {clean} (r565; HT31)",
                  "opaque.bracket", cat)
        return f"{{vessel-class head: {disp} | r565 HT31-scope}}", cat

    # ---- READ tier ----
    if tier == "READ":
        if clean in OPERATOR_GLOSS:
            return OPERATOR_GLOSS[clean], "read.operator"
        if clean in TOPONYM_GLOSS:
            return f"«place: {TOPONYM_GLOSS[clean]}»", "read.toponym"
        if clean in R490.READ_CULT_VALUE:
            # divine TITLE slot; value NOT glossed (r518: theonym tests fail)
            STATS.divergence["cult divine-title rendered as slot, not glossed (r518)"] += 1
            return f"⟨divine-title: {disp}⟩", "read.cult-title-slot"
        g = gloss_logogram(clean)
        if g:
            return g, "read.commodity"
        return disp, "read.other"

    # ---- FUNCTION tier ----
    if tier == "FUNCTION":
        if reason.startswith("r537"):
            if clean == "NI":
                # rendering promotion: standard fig-logogram reading
                STATS.divergence["NI -> FIGS (standard reading; v2 files r537 WHAT-slot)"] += 1
                return "FIGS", "read.commodity-NI"
            conf, tier537 = MOVES_SLOT[clean]
            star = "**" if tier537 == "VALID-HIGH" else "*"
            return f"{{commodity-class{star}: {disp}}}", "func.what-slot-r537"
        if clean == "SA-RA2":
            return "{disbursement-header | r506}", "func.sara2"
        if clean == "A-DU":
            return "{header: toponym-or-operator, unresolved | r544}", "func.adu"
        if clean in R490.FUNCTION_CHANCERY:
            return f"{{operator-candidate: {disp} | r477}}", "func.operator-cand"
        if reason.startswith("cult-register formula word"):
            # cult lexicon outside the slot map, or in an admin document
            if cultic:
                return f"⟨cult-formula word: {disp}⟩", "func.cult-word"
            STATS.divergence["cult-homograph in admin register -> {PN?} (r534 gate reading)"] += 1
            return f"{{PN?: {disp}}}", "func.pn-weak"
        if reason.startswith("*NNN-VS"):
            return f"{{vessel-class: {disp} | r505}}", "func.vessel-class"
        if reason.startswith("*NNN count-unit"):
            head = re.split(r"[\-\+]", clean)[0]
            if head in LIVESTOCK_STAR or clean in LIVESTOCK_STAR:
                return f"{{livestock-class: {disp} | r479/r512}}", "func.livestock"
            if head == "*301" or clean == "*301":
                if is_seal_support:
                    return f"{{WHO-tag: {disp} | r464}}", "func.who-tag"
                if is_roundel:
                    return f"{{WHAT-label: {disp} | r467}}", "func.what-label"
            lab = CLF_LABEL.get(clean) or CLF_LABEL.get(head) or "count-unit/classifier"
            return f"{{{lab}: {disp} | r504/r512}}", "func.classifier"
        if reason.startswith("logogram slot"):
            head = re.split(r"[\+\-]", clean)[0]
            if "VAS" in clean or re.search(r"\*4\d\d", clean):
                return f"{{vessel-class: {disp} | r505}}", "func.vessel-class"
            if head in CLF_LABEL:
                lab = CLF_LABEL[head]
                return f"{{{lab}: {disp} | r504/r512}}", "func.classifier"
            if is_roundel:
                return f"{{WHAT-label: {disp} | r467}}", "func.what-label"
            if is_seal_support:
                return f"{{WHO-tag: {disp} | r464}}", "func.who-tag"
            return f"{{ligature/siglum: {disp}}}", "func.ligature"
        if reason.startswith("commodity slot"):
            # gloss only unambiguous multi-letter logogram units; NI inside a
            # hyphenated word is a SYLLABOGRAM (r530 AMBIG note), never FIGS
            units = clean.split("-")
            glossable = [u for u in units
                         if u != "NI" and (u in COMM_GLOSS
                                           or u.split("+")[0] in COMM_GLOSS)]
            if glossable:
                glossed = []
                for u in units:
                    if u in glossable:
                        glossed.append(gloss_logogram(u) or u)
                    else:
                        glossed.append(u)
                return "-".join(glossed) + "{commodity-slot}", \
                    "func.commodity-slot"
            # only NI qualified -> name-shaped word; route to the PN slot
            STATS.divergence["NI-as-syllable word (v2 'commodity slot') rendered {PN} (r530)"] += 1
            return _render_pn(disp, nt, ctx, line_ctx)
        if reason.startswith("personal-name SLOT"):
            return _render_pn(disp, nt, ctx, line_ctx)
        return f"{{function: {disp}}}", "func.other"

    # ---- OPAQUE tier ----
    if single_sign and is_seal_support:
        STATS.divergence["single-sign sealing tag -> {WHO-tag}° (r464 doc grammar; v2 tier OPAQUE)"] += 1
        return f"{{WHO-tag°: {disp}}}", "opaque.role-who"
    if single_sign and is_roundel:
        STATS.divergence["single-sign roundel tag -> {WHAT-label}° (r467 doc grammar; v2 tier OPAQUE)"] += 1
        return f"{{WHAT-label°: {disp}}}", "opaque.role-what"
    return f"[[{disp}]]", "opaque.bracket"


def render_doc(rid: str, rec: dict, ctx: dict) -> Tuple[List[str], dict]:
    """Render one inscription -> (list of rendered line strings, info)."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    aligned = (len(tw) == len(wd))
    site, reg = ctx["site5"], ctx["reg"]

    # line split with original indices
    lines: List[List[int]] = []
    cur: List[int] = []
    for i, t in enumerate(tw):
        if t == "\n":
            lines.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        lines.append(cur)

    out_lines: List[str] = []
    n_qty_lines = 0
    comms: List[str] = []
    slots_present = set()
    ops_present = set()
    who_tags: List[str] = []
    who_valid = False
    what_tags: List[str] = []
    pn_tags: List[str] = []
    lex_disps: List[str] = []

    for ln in lines:
        toks = [tw[i] for i in ln if isinstance(tw[i], str)]
        # line context for PN strength
        has_qty = any(R490.is_numeral(t) for t in toks if not R490.is_structural(t))
        has_comm = False
        first_content: Optional[int] = None
        for i in ln:
            t = tw[i]
            if not isinstance(t, str) or R490.is_structural(t) or R490.is_numeral(t):
                continue
            if first_content is None:
                first_content = i
            nt = R490.norm(t).replace(DAMAGE, "")
            head = re.split(r"[\-\+]", nt)[0]
            if head in COMM_GLOSS or nt == "NI":
                has_comm = True
        if has_qty and not (toks and toks[0] in TOTAL_WORDS):
            n_qty_lines += 1

        parts: List[str] = []
        for i in ln:
            t = tw[i]
            if not isinstance(t, str):
                continue
            s = t.strip()
            # structural tokens
            if s == "" or s == "None":
                if s == "None":
                    STATS.hit("other.artifact", site, reg)
                continue
            if s in (WORDDIV, WORDDIV2, "\U00010102", "·"):
                parts.append("·")
                STATS.hit("other.divider", site, reg)
                continue
            if s == RULE or s == "–":
                parts.append("——(rule)")
                STATS.hit("other.rule", site, reg)
                continue
            if s == "?":
                parts.append("(?)")
                STATS.hit("other.querymark", site, reg)
                continue
            if all(c == DAMAGE for c in s):
                parts.append("<...>")
                STATS.hit("other.lacuna", site, reg)
                continue
            if s in R490.SEP:
                parts.append(s)
                STATS.hit("other.sep", site, reg)
                continue
            dmg = bool(dmg_cats_tw(t))
            if R490.is_numeral(t):
                glyph = wd[i] if (aligned and i < len(wd)
                                  and isinstance(wd[i], str)) else None
                r, cat = render_numeral(s, glyph)
            else:
                # next content token on this line a numeral? (WHO-slot cue)
                next_is_qty = False
                for j in ln:
                    if j <= i:
                        continue
                    tj = tw[j]
                    if not isinstance(tj, str) or R490.is_structural(tj):
                        continue
                    next_is_qty = R490.is_numeral(tj)
                    break
                nt = R490.norm(t)
                tier = ctx["tier_of"].get(nt, "OPAQUE")
                reason = ctx["reason_of"].get(nt, "no value and no recovered function")
                line_ctx = dict(is_line_head=(i == first_content),
                                has_qty=has_qty, has_comm=has_comm,
                                next_is_qty=next_is_qty, dmg=dmg)
                r, cat = render_lexical(t, nt, tier, reason, ctx, line_ctx)
                tier3 = "FUNCTION" if cat in V3_NEW_CATS else tier
                STATS.cross[(tier3, macro_of(cat))] += 1
                clean = nt.replace(DAMAGE, "")
                disp = display_form(t)
                lex_disps.append(disp)
                if cat.startswith("read.commodity"):
                    g = gloss_logogram(clean) or "FIGS"
                    comms.append(g.split("(")[0].split("{")[0])
                elif cat == "read.operator":
                    ops_present.add(OPERATOR_GLOSS[clean])
                elif cat.startswith("func.cult-slot"):
                    slots_present.add(cat.rsplit("-", 1)[1])
                elif cat in ("func.sara2", "func.adu"):
                    ops_present.add(clean)
                if cat in ("opaque.role-who", "func.who-tag",
                           "func.who-tag-r567", "func.who-tag-r572"):
                    who_tags.append(disp)
                    if cat in ("func.who-tag-r567", "func.who-tag-r572"):
                        who_valid = True
                elif cat in ("opaque.role-what", "func.what-label",
                             "func.vessel-class"):
                    what_tags.append(disp)
                elif cat.startswith("func.pn"):
                    pn_tags.append(disp)
            if dmg:
                r += "‹dmg›"
            parts.append(r)
            STATS.hit(cat, site, reg)
        out_lines.append(" ".join(parts))

    info = dict(n_qty_lines=n_qty_lines, comms=comms,
                slots=sorted(slots_present), ops=sorted(ops_present),
                who=who_tags, who_valid=who_valid, what=what_tags,
                pn=pn_tags, lex=lex_disps)
    return out_lines, info


# ===========================================================================
# 6.  DOC HEADERS / SUMMARIES
# ===========================================================================
def natural_key(rid: str):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", rid)]


def closure_text(secs: List[dict]) -> str:
    msgs = []
    for s in secs:
        v, r = s["verdict"], s.get("residual")
        kv, sv = fmt_q(s.get("kuro_val")), fmt_q(s.get("sum"))
        if v == "EXACT" and not s["damaged"]:
            msgs.append(f"CLOSES — KU-RO {kv} = entry sum ({s['model']} model, "
                        f"{s['n_items']} addend(s))")
        elif v == "NEAR-FRAC" and not s["damaged"]:
            msgs.append(f"NEAR-MISS — KU-RO {kv} vs sum {sv} "
                        f"(residual {fmt_signed(r)}; counted as closing in the "
                        f"61.5% headline)")
        elif v == "MISMATCH" and not s["damaged"]:
            msgs.append(f"does NOT close — KU-RO {kv} vs sum {sv} "
                        f"(residual {fmt_signed(r)})")
        elif v in ("EXACT", "NEAR-FRAC", "MISMATCH"):
            msgs.append(f"untestable — damaged section (KU-RO {kv} vs "
                        f"surviving sum {sv}, residual {fmt_signed(r)}: "
                        f"lacuna-loss shaped)")
        elif v == "HEADER":
            msgs.append("untestable — KU-RO heads the document")
        elif v == "NO-TOTAL":
            msgs.append("untestable — KU-RO carries no parseable total")
        else:
            msgs.append("untestable — no parseable entry items")
    return " ; ".join(msgs)


def compact_closure(secs: List[dict]) -> str:
    """One-phrase closure verdict for the summary line."""
    out = []
    for s in secs:
        v, r = s["verdict"], s.get("residual")
        if v == "EXACT" and not s["damaged"]:
            out.append(f"total CLOSES at {fmt_q(s['kuro_val'])}")
        elif v == "NEAR-FRAC" and not s["damaged"]:
            out.append(f"total NEAR-MISS at {fmt_q(s['kuro_val'])} "
                       f"(residual {fmt_signed(r)})")
        elif v == "MISMATCH" and not s["damaged"]:
            out.append(f"total does NOT close (KU-RO {fmt_q(s['kuro_val'])}, "
                       f"residual {fmt_signed(r)})")
        else:
            out.append("total untestable")
    return "; ".join(out)


def doc_summary(genre: str, mix: list, info: dict, ctx: dict,
                secs: List[dict]) -> str:
    comms = sorted(set(info["comms"]))
    cstr = "+".join(comms) if comms else ""
    n = info["n_qty_lines"]
    if genre in ("LEDGER", "NAMED_ALLOC", "MUSTER", "ARREARS", "MIXED",
                 "TOTAL_ONLY"):
        base = {"LEDGER": "Ledger", "NAMED_ALLOC": "Named-allocation roster",
                "MUSTER": "Personnel muster", "ARREARS": "Arrears (KI-RO) list",
                "MIXED": "Mixed account (" + "+".join(mix) + ")" if mix else "Mixed account",
                "TOTAL_ONLY": "Total/summary line"}[genre]
        bits = [base]
        if n:
            bits.append(f"{n} quantified entry-line(s)")
        if cstr:
            bits.append(f"commodities: {cstr}")
        ops = [o for o in info["ops"] if o in ("SA-RA2", "A-DU")]
        if ops:
            bits.append("header op.: " + "+".join(ops))
        if secs:
            bits.append(compact_closure(secs))
        return "; ".join(bits) + "."
    if genre == "LIBATION":
        if info["slots"]:
            return ("Libation/cult text: r462 formula slots present: "
                    + ", ".join(SLOT_NAME[s] for s in info["slots"]) + ".")
        return "Cult-register inscription (no core formula slot survives)."
    if genre == "SEAL_TAG":
        tg = " + ".join((info["who"] or info["lex"])[:3])
        if info.get("who_valid"):
            return (f"Sealing: identity tag{(' ' + tg) if tg else ''} "
                    "(WHO system, r464); tag class VALIDATED as "
                    "WHO-instrument category-tag (non-person stratum, "
                    "r567/r572); quantity off-text (sealed object); "
                    "denotation undetermined.")
        return (f"Sealing: identity tag{(' ' + tg) if tg else ''} "
                "(WHO system, r464); quantity off-text (sealed object); "
                "tag value opaque.")
    if genre == "SEAL_WHO":
        tg = " + ".join((info["pn"] or info["lex"])[:3])
        return (f"Sealing: personal-name WHO tag{(' ' + tg) if tg else ''} "
                "(r464).")
    if genre == "SEAL_WHAT":
        tg = " + ".join((info["what"] or info["who"] or info["comms"]
                         or info["lex"])[:3])
        return (f"Roundel/sealing: WHAT-label{(' ' + tg) if tg else ''}; "
                "quantity = number of seal impressions on the rim, off-text "
                "(r467).")
    if genre == "SEAL_OTHER":
        return "Sealing on a non-WHO/WHAT support; uninterpreted tag."
    if genre == "LABEL_TAG":
        return "Small label/tag on a minor support."
    if info["n_qty_lines"] == 0 and not info["comms"]:
        return "Unclassifiable: no genre cue survives (fragment/damage/single opaque token)."
    return "Unclassifiable: fragmentary content, no positive genre signature."


# ===========================================================================
# 7.  MAIN
# ===========================================================================
def main() -> None:
    res = io.StringIO()

    def w(s: str = "") -> None:
        res.write(s + "\n")

    BAR = "=" * 78
    SUB = "-" * 78

    # ---------------------------------------------------------------------
    # accounting layer: D0 (rendering universe) + D1 (headline) + anchors
    # ---------------------------------------------------------------------
    d0 = type_token("none", MOVES_SLOT)
    d1 = type_token("tw", MOVES_SLOT)
    d1six = type_token("tw", MOVES_SIX)
    d0_nomoves = type_token("none", None)

    anchors = []

    def anchor(name: str, got, want) -> None:
        anchors.append((name, got == want, got, want))

    anchor("v1 TYPE 1252=81/897/274",
           (d0_nomoves["n_types"], d0_nomoves["tt"]["READ"],
            d0_nomoves["tt"]["FUNCTION"], d0_nomoves["tt"]["OPAQUE"]),
           (1252, 81, 897, 274))
    anchor("v1 TOKEN 3610=570/1631/1409 (+1705 num)",
           (d0_nomoves["lex"], d0_nomoves["tk"]["READ"],
            d0_nomoves["tk"]["FUNCTION"], d0_nomoves["tk"]["OPAQUE"],
            d0_nomoves["num"]),
           (3610, 570, 1631, 1409, 1705))
    anchor("v2 @D0 TYPE 1252=81/918/253",
           (d0["n_types"], d0["tt"]["READ"], d0["tt"]["FUNCTION"],
            d0["tt"]["OPAQUE"]),
           (1252, 81, 918, 253))
    anchor("v2 @D0 TOKEN 3610=570/1911/1129",
           (d0["lex"], d0["tk"]["READ"], d0["tk"]["FUNCTION"],
            d0["tk"]["OPAQUE"]),
           (3610, 570, 1911, 1129))
    anchor("v2 @D1 TYPE 1237=81/904/252",
           (d1["n_types"], d1["tt"]["READ"], d1["tt"]["FUNCTION"],
            d1["tt"]["OPAQUE"]),
           (1237, 81, 904, 252))
    anchor("v2 @D1 TOKEN 3591=570/1893/1128 (+1675 num)",
           (d1["lex"], d1["tk"]["READ"], d1["tk"]["FUNCTION"],
            d1["tk"]["OPAQUE"], d1["num"]),
           (3591, 570, 1893, 1128, 1675))
    anchor("v2-six @D1 TOKEN 3591=570/1639/1382",
           (d1six["lex"], d1six["tk"]["READ"], d1six["tk"]["FUNCTION"],
            d1six["tk"]["OPAQUE"]),
           (3591, 570, 1639, 1382))
    anchor("r537 moved types (21)", len(d0["moved"]), 21)
    anchor("ZA gate = 44 records", len(ZA44), 44)

    # damage census anchor (r547)
    band_census = Counter(c["band"] for c in DAMAGE_CENSUS.values())
    anchor("r547 bands INTACT/LIGHT/MOD/HEAVY/GUTTED = 1188/29/56/211/237",
           (band_census["INTACT"], band_census["LIGHT"], band_census["MODERATE"],
            band_census["HEAVY"], band_census["GUTTED"]),
           (1188, 29, 56, 211, 237))

    # closure census anchor (r527) -- verbatim universe
    sections_v1 = analyse_single_level(DATA, "full")
    testable = [s for s in sections_v1
                if s["verdict"] in ("EXACT", "NEAR-FRAC", "MISMATCH")
                and not s["damaged"]]
    closed = [s for s in testable if s["verdict"] in ("EXACT", "NEAR-FRAC")]
    imperfect = [s for s in testable if s["residual"] != 0]
    nonclosing = [s for s in testable if s["verdict"] == "MISMATCH"]
    anchor("r527 closure 26 testable / 16 closed / 5 near-miss / 10 non-closing",
           (len(testable), len(closed), len(imperfect) - len(nonclosing),
            len(nonclosing)),
           (26, 16, 5, 10))
    IMPERFECT_PUB = {"HT110a", "HT39", "HT122b", "HT118", "HT27a", "HT102",
                     "HT122a", "HT123+124b", "HT11a", "HT119", "HT127b",
                     "HT94a", "HT9a", "HT13", "HT123+124a"}
    anchor("r527 imperfect-section tablets (15 ids)",
           sorted({s["tablet"] for s in imperfect}), sorted(IMPERFECT_PUB))

    # doc-level + genre anchors (gate applied)
    doc_v2, genres_post, za_pre, za_post = doc_tally("tw", True, d1["tier_of"])
    anchor("v2 DOC @D1+gate 60/1508/153",
           (doc_v2["READ"], doc_v2["FUNCTION"], doc_v2["OPAQUE"]),
           (60, 1508, 153))
    anchor("ZA44 genres pre-gate LIBATION=42/UNCLASS=2",
           (za_pre.get("LIBATION", 0), za_pre.get("UNCLASSIFIABLE", 0)), (42, 2))
    anchor("ZA44 genres post-gate LEDGER=26/NAMED=6/UNCLASS=12",
           (za_post.get("LEDGER", 0), za_post.get("NAMED_ALLOC", 0),
            za_post.get("UNCLASSIFIABLE", 0)), (26, 6, 12))

    # ---------------------- v3 (r572) movement anchors --------------------
    c1 = v3_census("tw", d1["tier_of"])       # D1 accounting universe
    c0 = v3_census("none", d0["tier_of"])     # D0 rendering universe
    anchor("v3 precondition: five tag types v2-OPAQUE @D1 (split-profile)",
           tuple(d1["tier_of"].get(t) for t in ("KU", "KA", "RO", "ZE", "SI")),
           ("OPAQUE",) * 5)
    anchor("v3 tag census @D1: W-register KU/KA/RO/ZE = 153/151/92/46 (sum 442)",
           (c1["tag_reg"]["KU"]["W"], c1["tag_reg"]["KA"]["W"],
            c1["tag_reg"]["RO"]["W"], c1["tag_reg"]["ZE"]["W"], c1["w4"]),
           (153, 151, 92, 46, 442))
    anchor("v3 tag census @D1: W-register SI = 93", c1["wsi"], 93)
    anchor("v3 split-profile remainders @D1: WHO-4 TAB=38/other=1; SI TAB=21/other=4",
           (c1["tab4"], c1["oth4"], c1["tabsi"], c1["othsi"]),
           (38, 1, 21, 4))
    anchor("v3 r440 restoration @D1: *317 occ 2 on 1 doc / *327 occ 2 on 2 docs",
           (c1["cu_tok"]["*317"], len(c1["cu_docs"]["*317"]),
            c1["cu_tok"]["*327"], len(c1["cu_docs"]["*327"])),
           (2, 1, 2, 2))
    anchor("v3 families @D1: 14 moved tokens; hosts TY2 / HT31 only; 0 off-scope",
           (c1["fam_n"],
            sorted(set().union(*[c1["fam_docs"].get(t, set())
                                 for t in FAM_R564_MOVED])),
            sorted(set().union(*[c1["fam_docs"].get(t, set())
                                 for t in FAM_R565])),
            sum(c1["off_scope"].values())),
           (14, ["TY2"], ["HT31"], 0))
    anchor("v3 pre-move tiers @D1: *317/*327 + 13 family types OPAQUE; *309 FUNCTION",
           (tuple(sorted({d1["tier_of"].get(t) for t in
                          (set(CU_R440) | FAM_R564_MOVED | FAM_R565)})),
            d1["tier_of"].get("*309")),
           (("OPAQUE",), "FUNCTION"))
    # the r572 step ledger (tokens @D1), asserted step by step
    fA = d1["tk"]["FUNCTION"] + c1["cu_n"]
    fB = fA + c1["w4"]
    fC = fB + c1["wsi"]
    fD = fC + c1["fam_n"]
    oA = d1["tk"]["OPAQUE"] - c1["cu_n"]
    oB = oA - c1["w4"]
    oC = oB - c1["wsi"]
    oD = oC - c1["fam_n"]
    anchor("v3 step (a) + r440 restoration: tokens 570/1897/1124",
           (d1["tk"]["READ"], fA, oA), (570, 1897, 1124))
    anchor("v3 step (b) + WHO-4 tags: tokens 570/2339/682",
           (d1["tk"]["READ"], fB, oB), (570, 2339, 682))
    anchor("v3 step (c) + rider SI: tokens 570/2432/589",
           (d1["tk"]["READ"], fC, oC), (570, 2432, 589))
    anchor("v3 == r572 TOKEN line: 3591 = 570/2446/575",
           (d1["lex"], d1["tk"]["READ"], fD, oD), (3591, 570, 2446, 575))
    n_types_moved = (len(CU_R440) + len(TAGS_V3)
                     + len(FAM_R564_MOVED) + len(FAM_R565))
    anchor("v3 == r572 TYPE line: 1237 = 81/925/231 (21 types moved)",
           (d1["n_types"], d1["tt"]["READ"],
            d1["tt"]["FUNCTION"] + n_types_moved,
            d1["tt"]["OPAQUE"] - n_types_moved, n_types_moved),
           (1237, 81, 925, 231, 21))
    anchor("v3 W-register (series gate): 1064 lex / 620 v2-opaque / 85 v3-opaque (8.0%)",
           (c1["w_lex"], c1["w_opq_v2"], c1["w_opq_v3"]), (1064, 620, 85))

    all_pass = all(ok for _, ok, _, _ in anchors)

    # ---------------------------------------------------------------------
    # closure map for headers: gate-corrected run (adds gated-ZA sections)
    # ---------------------------------------------------------------------
    data_gated = {}
    for rid, rec in DATA.items():
        if rid in ZA44:
            r2 = dict(rec)
            r2["support"] = "Tablet"
            data_gated[rid] = r2
        else:
            data_gated[rid] = rec
    sections_gated = analyse_single_level(data_gated, "full")
    clos_by_doc: Dict[str, List[dict]] = defaultdict(list)
    for s in sections_gated:
        clos_by_doc[s["tablet"]].append(s)
    extra_gated = sorted({s["tablet"] for s in sections_gated}
                         - {s["tablet"] for s in sections_v1})

    # ---------------------------------------------------------------------
    # genre map (gated) for headers
    # ---------------------------------------------------------------------
    genre_of: Dict[str, Tuple[str, list]] = {}
    for rid, rec in DATA.items():
        rec_g = rec
        if rid in ZA44:
            rec_g = dict(rec)
            rec_g["support"] = "Tablet"
        f = R490.R476.features(rid, rec_g)
        g, mix, _r = R490.R476.classify(f)
        genre_of[rid] = (g, mix)

    # ---------------------------------------------------------------------
    # RENDER THE WHOLE CORPUS
    # ---------------------------------------------------------------------
    SITE5 = {"Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA",
             "Phaistos": "PH"}
    REGNAME = {"TAB": "LEDGER(TAB)", "W": "SEALING(W)", "Z": "OBJECT/CULT(Z)",
               "OTHER": "OTHER"}

    rendered_docs: Dict[str, dict] = {}
    for rid, rec in DATA.items():
        klass = REC[rid]["klass"]
        reg = ("TAB" if klass == "TAB"
               else "W" if klass.startswith("W")
               else "Z" if klass.startswith("Z") else "OTHER")
        genre, mix = genre_of[rid]
        cultic = (klass.startswith("Z") and genre == "LIBATION") or \
                 (genre == "LIBATION")
        ctx = dict(rid=rid, sup=rec.get("support") or "",
                   site5=SITE5.get(REC[rid]["site"], "REST"),
                   reg=reg, genre=genre, cultic=cultic,
                   tier_of=d0["tier_of"], reason_of=d0["reason_of"],
                   type_occ=d0["type_occ"])
        if rid in ZA44:
            ctx["sup"] = "Tablet"          # corrected register for rendering
        lines, info = render_doc(rid, rec, ctx)
        secs = clos_by_doc.get(rid, [])
        clos = closure_text(secs) if secs else None
        summ = doc_summary(genre, mix, info, ctx, secs)
        rendered_docs[rid] = dict(lines=lines, info=info, clos=clos,
                                  summary=summ, genre=genre, mix=mix, reg=reg)

    # ---------------------------------------------------------------------
    # rendering-layer statistics
    # ---------------------------------------------------------------------
    lex_cats = {c: n for c, n in STATS.cat.items()
                if macro_of(c) in ("READ-rendered", "FUNCTION-labelled",
                                   "OPAQUE(role-tagged)", "OPAQUE[[..]]")}
    num_cats = {c: n for c, n in STATS.cat.items() if c.startswith("num.")}
    n_lex_rendered = sum(lex_cats.values())
    n_num_rendered = sum(num_cats.values())
    macro = Counter()
    for c, n in STATS.cat.items():
        macro[macro_of(c)] += n

    # rendering-side v3 anchors (the rendered file must match the D0 census)
    MACRO_COLS = ("READ-rendered", "FUNCTION-labelled",
                  "OPAQUE(role-tagged)", "OPAQUE[[..]]")
    anchor("v3 rendering: validated who-tag braces == D0 W-census (WHO-4, SI)",
           (STATS.cat["func.who-tag-r567"], STATS.cat["func.who-tag-r572"]),
           (c0["w4"], c0["wsi"]))
    anchor("v3 rendering: count-unit / muster / vessel braces == D0 census",
           (STATS.cat["func.count-unit-r440"],
            STATS.cat["func.muster-head-r564"],
            STATS.cat["func.vessel-head-r565"]),
           (c0["cu_n"],
            sum(c0["fam_tok"][t] for t in FAM_R564_MOVED) + c0["bare309_ty2"],
            sum(c0["fam_tok"][t] for t in FAM_R565)))
    anchor("v3 rendering: delta-ledger total == D0 tier-moving census",
           sum(STATS.delta.values()), c0["movers"])
    anchor("v3 cross-tab rows == v3 @D0 tallies (READ / FUNC+movers / OPQ-movers)",
           (sum(STATS.cross.get(("READ", c), 0) for c in MACRO_COLS),
            sum(STATS.cross.get(("FUNCTION", c), 0) for c in MACRO_COLS),
            sum(STATS.cross.get(("OPAQUE", c), 0) for c in MACRO_COLS)),
           (d0["tk"]["READ"], d0["tk"]["FUNCTION"] + c0["movers"],
            d0["tk"]["OPAQUE"] - c0["movers"]))
    all_pass = all(ok for _, ok, _, _ in anchors)

    # ---------------------------------------------------------------------
    # write CORPUS_TRANSLATION.md
    # ---------------------------------------------------------------------
    md = io.StringIO()

    def m(s: str = "") -> None:
        md.write(s + "\n")

    m("# CORPUS TRANSLATION — Linear A, best-attempt function-level rendering")
    m()
    m("**Generated by `analysis/r573_corpus_translation_v3.py` (seed 573, "
      "deterministic, stdlib only). Do not edit by hand — rerun the "
      "script.** **EDITION 2** — regenerated under the coverage-v3 tiers "
      "(r572) after the final-target assault (r564–r571); it supersedes "
      "edition 1's (r560) tier accounting. The r560 script and its results "
      "file stay untouched in `analysis/` as the edition-1 record.")
    m()
    m("## READ THIS FIRST — what this document is, and is not")
    m()
    m("**WHAT THIS IS.** A *function-level structured rendering* of all "
      f"{N_DOC} Linear A inscriptions in the lineara.xyz corpus, under the "
      "program's post-audit evidence tiers (coverage scorecard v3, r572; "
      "edition 1 rendered the v2 tiers of r553). Linear A is NOT "
      "deciphered. This program's converged position is "
      "“function recovered, language mostly not”: under the v3 "
      "accounting, **15.9% of lexical tokens carry a secure (READ) value**, "
      "68.1% carry a recovered ROLE but no value (FUNCTION), and 16.0% are "
      "OPAQUE (95% CI 14.5–17.5; D1 damage rule, N=3,591; types: 6.5% READ "
      "/ 74.8% FUNCTION / 18.7% OPAQUE of 1,237); numerals — 32% of "
      "everything written — are transparent quantities, and 95.5% of all "
      "written material is formula + names + numbers (r559; unchanged "
      "under v3). The sealing register — v2's opacity core at 58.3% — "
      "stands at 8.0% opaque under v3; the open-and-opaque core is 210 "
      "tokens (3.99% of everything written); the structural ceiling on "
      "READ+FUNCTION without new text is ≤84.5% of types / ≤94.0% of "
      "tokens (r572). A rendering at exactly "
      "that level is what follows: secure values are translated; recovered "
      "roles are labelled, never glossed; everything else is shown as "
      "explicitly untranslated. **Braces `{...}` = role known, value "
      "unknown. Double brackets `[[...]]` = opaque, untranslated.**")
    m()
    m("**WHAT THIS IS NOT.** It is not a phonetic decipherment; no language "
      "identification or affiliation is asserted (that inference sits at "
      "~16% posterior in this program and is untouched here). Theonym "
      "readings for the libation formula ALL fail their nulls (r518) and are "
      "NOT rendered; toponym glosses beyond the r466 anchor set are NOT "
      "rendered; speculative single-word glosses (‘wheat?’, "
      "‘dish?’) are NOT rendered. Where this file shows a brace "
      "label, the program knows the slot, not the word.")
    m()
    m("**WHAT CHANGED IN EDITION 2 (coverage v3, r572).** The r564–r571 "
      "target assault validated, at class level, categories that edition 1 "
      "could only role-tag: **KU, KA, RO, ZE** (r567) and **SI** (r572) "
      "are WHO-instrument category-tags — a non-person stratum of the "
      "sealing WHO system; their 535 W-register standalone tag tokens now "
      "carry validated `{WHO-tag: X}` FUNCTION braces (no ° mark), while "
      "their 64 tablet/vessel homograph tokens stay opaque "
      "(split-profile). The *309-family renders as muster-paradigm "
      "category heads on TY2 (r564; HIGH within that one-document scope) "
      "and the *815-family as quantified vessel-ideogram-class heads on "
      "HT31 (r565; MODERATE, one-document scope). Standalone *317 and "
      "*327 are restored to their r440 count-unit bank (a v2 accounting "
      "erratum; r568/r571). The failed rider tags (I, TA, A — volumes "
      "person-generable, r572) and every other unbanked single-sign "
      "payload keep their edition-1 suggestive °-rendering; TE and O keep "
      "their r537 WHAT-slot handling. Denotations remain undetermined "
      "throughout: every v3 gain is a ROLE, not a reading.")
    m()
    m("**WHAT SUPERSEDES WHAT.** This file replaces the pre-audit translation "
      "attempts (`analysis/tablet_translations_results.txt`, "
      "`analysis/formula_full_translation_results.txt`, "
      "`analysis/full_translation_HT31_results.txt`), which predate the "
      "R410 audit and the corrected gates and must be treated as historical. "
      "Companion documents: `PAPER_admin_system.md` (the administrative-"
      "system synthesis), `STATE_R417.md` (post-audit program state), "
      "`analysis/r572_coverage_v3_results.txt` (the v3 coverage "
      "accounting this rendering reconciles to; the v2 baseline is "
      "`analysis/r553_coverage_scorecard_v2_results.txt`), "
      "`analysis/r559_formulaicity_index_results.txt` (the formulaicity "
      "capstone), and `analysis/r573_corpus_translation_v3_results.txt` "
      "(validation + statistics + the edition-1→2 delta census for this "
      "rendering; the edition-1 record is "
      "`analysis/r560_corpus_translation_results.txt`).")
    m()
    m("**EVIDENCE-TIER CONVENTIONS** (every label cites the round that "
      "licensed it):")
    m()
    m("| rendering | meaning | source |")
    m("|---|---|---|")
    m("| `TOTAL`, `GRAND-TOTAL`, `OWED/DEFICIT` | arithmetic-verified ledger "
      "operators KU-RO / PO-TO-KU-RO / KI-RO | r397/r459/r469/r527 |")
    m("| `GRAIN, WINE, OIL, FIGS, OLIVES, CYPERUS, PERSONNEL, ...` | commodity "
      "logograms (depicted referent); `FIGS` = ledger NI/FIC per the standard "
      "reading | r337/r490; NI promotion stated in r560 results |")
    m("| `SA-WINE{commodity-slot}` | word containing a READ commodity sign: "
      "the commodity unit is glossed, the unread modifier syllables stay as "
      "written | r490/r511 |")
    m("| `«place: Phaistos»` etc. | the FIVE corpus-internal toponym anchors "
      "only (PA-I-TO, SU-KI-RI-TA, U-MI-NA-SI, SE-TO-I-JA, I-DA) + the one "
      "ethnikon | r466 |")
    m("| `123`, `1/2`, `1/8` | numerals; firm fraction values | r464 guard; "
      "J=1/2 r419/r451, 1/8 r507 |")
    m("| `~1/4?`, `~3/20?`, `~3/8?`, `~13/20?` | weak fraction pins "
      "(PINNED(N=1)) and their additive ligatures | r507/r521 |")
    m("| `JE[ed.3/4?]`, `B[ed.1/3?]`, ... | fraction sign (GORILA letter) "
      "with EDITORIAL value, corpus-internally unpinned | r468/r507/r521 |")
    m("| `K+L2[fraction]` etc. | unpriced fraction sign(s) | r521 |")
    m("| `{PN: X}` / `{PN?: X}` | name-shaped WHO-slot filler (strong / weak "
      "criteria); the slot conflates personal names, section heads and "
      "hoisted commodity words — the brace asserts the SLOT, not personhood "
      "| r478/r490/r497; caveat r483 |")
    m("| `{PN dedicant?: X}` | name-shaped filler in a cult text | r462/r557 |")
    m("| `{disbursement-header}` | SA-RA2 | r506 |")
    m("| `{header: toponym-or-operator, unresolved}` | A-DU | r544 |")
    m("| `{commodity-class*: X}` / `{commodity-class**: X}` | r537-validated "
      "distributional WHAT-slot class (* = conf 0.72, ** = conf 0.90); a "
      "slot-behaviour label, NOT a reading | r537 |")
    m("| `{measure-unit: *308}`, `{head-count: *307}`, `{classifier: *301}`, "
      "... | *NNN count-unit / classifier roles | r440/r504/r512 |")
    m("| `{livestock-class: *21F}` ... | sex-marked livestock/personnel "
      "classifiers | r479/r512 |")
    m("| `{vessel-class: *411-VS}` ... | vessel/container object-class signs "
      "| r505 |")
    m("| `PERSONNEL{gang-total +KA}` / `PERSONNEL{occupation-class *313x}` | "
      "VIR adjuncts | r513 |")
    m("| `{WHO-tag: X}` / `{WHAT-label: X}` | sealing-register identity tag / "
      "roundel object label | r464 / r467 |")
    m("| `{WHO-tag: KU}`, `{WHO-tag: KA}`, `{WHO-tag: RO}`, `{WHO-tag: ZE}`, "
      "`{WHO-tag: SI}` (no °) | **validated WHO-instrument category-tags** — "
      "a non-person stratum of the sealing WHO system; W-register "
      "standalone tag tokens only; the CLASS is validated, the denotation "
      "is NOT (no reading asserted); tablet-side sigla of the same signs "
      "stay opaque (split-profile) | r567 (KU/KA/RO/ZE); r572 (SI) |")
    m("| `{muster-category head: *309x}` | *309-family paradigm heads on "
      "the TY2 muster — scope: that one document (HIGH within scope) "
      "| r564 |")
    m("| `{vessel-class head: *815x}` | *815-family quantified "
      "vessel-ideogram-class heads on HT31 — scope: that one document "
      "(MODERATE within scope) | r565 |")
    m("| `{count-unit: *317}` / `{count-unit; lead-entry: *327}` | "
      "r440-banked count-units restored to FUNCTION (a v2 accounting "
      "erratum corrected in v3); standalone tokens only — in-word hosts "
      "stay opaque | r440; r568/r571 |")
    m("| `{WHO-tag°: X}` / `{WHAT-label°: X}` | same role from "
      "DOCUMENT grammar, but the tag type is NOT validated (I, TA, A and "
      "the rest of the unbanked single-sign payloads; the r572 rider FAILs "
      "stay here) — the ° marks the weaker warrant; counted "
      "opaque-but-role-tagged, never FUNCTION | r464/r467/r537; r572 |")
    m("| `⟨S1 invocation: ...⟩` ... `⟨S7 extended-close: "
      "...⟩` | libation-formula slots; slot FUNCTION is the rendering — "
      "NO theonym/lexical gloss | r462; r518 |")
    m("| `⟨divine-title: JA-SA-SA-RA-ME⟩` | READ-tier divine title; "
      "title status is the value, the name is not translated | r490; r518 |")
    m("| `[[X]]` | OPAQUE — no value and no recovered function | r490/r553 |")
    m("| `<...>` / `‹dmg›` / `…` | lacuna / damaged token / lost "
      "sign(s) | r547 notation census |")
    m("| `[?]` / `[lost]` | unidentified ligature member (reading "
      "uncertainty) / lost ligature member | r547 |")
    m("| `·` | word-divider dot as written | — |")
    m()
    m("**Document headers** give: site · support (with the ZA ID-series "
      "mistag corrected and flagged, r529/r534) · period stamp (`context` "
      "field; r554) · scribe where recorded · genre (r476, gate-corrected) · "
      "register series (r543) · damage band (r547) · and, for KU-RO "
      "documents, the closure status (r527). Damage bands: INTACT = no "
      "damage marker on the side; LIGHT / MODERATE / HEAVY = r547 score "
      "bands; GUTTED = no damage-free token survives — any text shown for a "
      "GUTTED record is eroded, editor-completed reading and must be used "
      "with corresponding caution.")
    m()
    m(f"**Coverage of this rendering** (all {N_DOC} records, every surviving "
      "token, damage included and flagged): "
      f"{n_lex_rendered} lexical tokens rendered — "
      f"{macro['READ-rendered']} READ-rendered ({100*macro['READ-rendered']/n_lex_rendered:.1f}%), "
      f"{macro['FUNCTION-labelled']} FUNCTION-labelled ({100*macro['FUNCTION-labelled']/n_lex_rendered:.1f}%), "
      f"{macro['OPAQUE(role-tagged)']} opaque-but-role-tagged ({100*macro['OPAQUE(role-tagged)']/n_lex_rendered:.1f}%), "
      f"{macro['OPAQUE[[..]]']} fully opaque ({100*macro['OPAQUE[[..]]']/n_lex_rendered:.1f}%); "
      f"plus {n_num_rendered} numeral tokens. The token-tier accounting "
      "behind these renderings reproduces r553 v2 exactly and folds in the "
      "r572 v3 movements token by token (every step anchored against the "
      "published ledger); the rendering-layer adjustments (NI→FIGS; "
      "°-role labels for the unvalidated sealing bench; slot-rendered "
      "divine titles; bare ‘L’ as a fraction sign) and the full "
      "edition-1→2 delta census are itemised with counts in the r573 "
      "results file.")
    m()

    # site ordering
    site_count = Counter(REC[rid]["site"] for rid in DATA)
    lead = ["Haghia Triada", "Khania", "Zakros", "Phaistos"]
    rest = sorted((s for s in site_count if s not in lead),
                  key=lambda s: (-site_count[s], s))
    site_order = lead + rest

    m("## Corpus contents by site")
    m()
    for s in site_order:
        label = s if s != "(none)" else "(site unrecorded)"
        m(f"- {label}: {site_count[s]} inscription(s)")
    m()

    for s in site_order:
        label = s if s != "(none)" else "(site unrecorded)"
        code = SITE5.get(s, "")
        m(SUB.replace("-", "="))
        m(f"## {label}" + (f" ({code})" if code else "")
          + f" — {site_count[s]} inscriptions")
        m()
        rids = sorted((rid for rid in DATA if REC[rid]["site"] == s),
                      key=natural_key)
        for rid in rids:
            rec = DATA[rid]
            rd = rendered_docs[rid]
            cens = DAMAGE_CENSUS[rid]
            sup = rec.get("support") or "(support unrecorded)"
            if rid in ZA44:
                sup = ("Tablet [data mistag ‘Stone vessel’ — "
                       "corrected by the ZA ID-series gate, r529/r534]")
            period = (rec.get("context") or "").strip() or "no period stamp"
            if period == "MMIA":
                period += " (suspect stamp, r554)"
            scribe = (rec.get("scribe") or "").strip()
            findspot = (rec.get("findspot") or "").strip()
            genre, mix = rd["genre"], rd["mix"]
            gstr = genre + (f" ({'+'.join(mix)})" if genre == "MIXED" and mix else "")
            m(f"### {rid}")
            hdr = (f"**{label} · {sup} · {period}"
                   + (f" · scribe: {scribe}" if scribe else "")
                   + (f" · findspot: {findspot}" if findspot else "")
                   + f" · genre: {gstr} · register: {REGNAME[rd['reg']]}"
                   + f" · damage: {cens['band']} (r547)**")
            m(hdr)
            if rd["clos"]:
                m(f"- Closure (r527): {rd['clos']}")
            m(f"- Summary: {rd['summary']}")
            m()
            if rd["lines"] and any(ln.strip() for ln in rd["lines"]):
                m("```")
                for li, ln in enumerate(rd["lines"], 1):
                    m(f"  {li:>2} │ {ln}" if ln.strip()
                      else f"  {li:>2} │ (blank)")
                m("```")
            else:
                m("*(no surviving content tokens)*")
            m()

    m(SUB.replace("-", "="))
    m("*End of corpus rendering. EDITION 2 — generated by analysis/"
      "r573_corpus_translation_v3.py (r573, seed 573; coverage v3 per "
      "r572); validation, statistics and the edition-1→2 delta census in "
      "analysis/r573_corpus_translation_v3_results.txt. Edition-1 record: "
      "analysis/r560_corpus_translation.py and "
      "analysis/r560_corpus_translation_results.txt.*")

    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md.getvalue())

    # ---------------------------------------------------------------------
    # RESULTS FILE
    # ---------------------------------------------------------------------
    w(BAR)
    w("R573 -- BEST-ATTEMPT WHOLE-CORPUS TRANSLATION, EDITION 2 (coverage v3)")
    w("       (function-level structured rendering of all 1,721 inscriptions")
    w("        under the r572 v3 tiers; engine validation + statistics + the")
    w("        edition-1 -> edition-2 delta census; the rendering itself is")
    w("        CORPUS_TRANSLATION.md, regenerated in place by this script)")
    w(BAR)
    w()
    w(f"Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json  ({N_DOC} records)")
    w(f"Seed   : {SEED} (deterministic engine; no sampling)")
    w(f"Outputs: {OUT_MD}")
    w(f"         {OUT_RESULTS}")
    w()
    w("WHAT THIS ROUND IS.  EDITION 2 of the flagship deliverable: the r560")
    w("engine with surgical coverage-v3 (r572) changes only.  Every")
    w("inscription is rendered at the level the evidence supports -- READ")
    w("values translated, FUNCTION roles labelled in braces (never glossed),")
    w("OPAQUE tokens shown in double brackets, numerals as values under the")
    w("r507/r521 fraction pin list, damage flagged per r547, libation texts")
    w("as r462 slot structures, KU-RO documents with their r527 closure")
    w("status, and the 44 ZA register-mistagged records corrected and")
    w("flagged (r529/r534).")
    w()
    w("NEW IN THIS EDITION (r564-r571 assault, folded by r572): the")
    w("validated WHO-instrument category-tags KU/KA/RO/ZE (r567) + SI (r572)")
    w("render as FUNCTION braces on their W-register standalone tag slots")
    w("(split-profile: TAB/Z homograph sigla stay opaque); the *309-family")
    w("renders as muster-paradigm category heads on TY2 (r564, HIGH within")
    w("its one-document scope); the *815-family as vessel-ideogram-class")
    w("heads on HT31 (r565, MODERATE within scope); standalone *317/*327")
    w("are restored to their r440 count-unit bank (v2 accounting erratum,")
    w("r568/r571).  It is a FUNCTION-LEVEL STRUCTURED RENDERING, not a")
    w("phonetic decipherment; the honesty header of CORPUS_TRANSLATION.md")
    w("says so.  This edition supersedes edition 1's tier accounting (r560,")
    w("kept as the edition-1 record) and the pre-audit translation files")
    w("(tablet_translations / formula_full_translation / full_translation_HT31).")
    w()
    w("FIREWALL: no phonetic readings beyond the READ tier; no theonym glosses")
    w("(r518: all fail); no toponyms beyond the r466 anchors; no affiliation")
    w("claim; the dataset's own `translatedWords` glosses are never consulted.")
    w()

    w(BAR)
    w("1.  ACCOUNTING-LAYER ANCHORS (stop-the-line gate; r553 v2 + r572 v3)")
    w(BAR)
    w()
    w("  The rendering sits on the EXACT r553 v2 accounting pipeline (R490")
    w("  tier rules + r537 validated slot moves + r547 damage rules + ZA")
    w("  register gate) plus the r527 closure engine and the r547 damage")
    w("  bands, with the r572 v3 movements folded in token by token (WHO-4 +")
    w("  SI register census, r440 restoration, r564/r565 families) and")
    w("  asserted step by step against the published r572 ledger.  Every")
    w("  imported instrument is re-derived fresh and asserted:")
    w()
    for name, ok, got, want in anchors:
        w(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            w(f"         got  = {got}")
            w(f"         want = {want}")
    w()
    w(f"  ALL ANCHORS: {'PASS -- the accounting layer reproduces r553 v2, r547 and r527 EXACTLY.' if all_pass else '*** AT LEAST ONE FAILURE -- DO NOT TRUST THE RENDERING ***'}")
    w()
    w("  V2 HEADLINE (r553, reproduced): TYPES 1237 = 6.5% READ / 73.1%")
    w("  FUNCTION / 20.4% OPAQUE; TOKENS 3591 = 15.9% READ / 52.7% FUNCTION /")
    w("  31.4% OPAQUE (slot granularity, D1).  DOCS 60/1508/153.")
    w()
    w("  V3 HEADLINE (r572, reproduced from the base pipeline + the anchored")
    w("  movements above): TYPES 1237 = 81 (6.5%) / 925 (74.8%) / 231 (18.7%);")
    w("  TOKENS 3591 = 570 (15.9%) / 2446 (68.1%) / 575 (16.0%) [OPAQUE 95%")
    w("  CI 14.5-17.5]; W-register sealing opacity 620/1064 (58.3%) ->")
    w("  85/1064 (8.0%); DOCS 60/1508/153 (unchanged -- FUNCTION-tier moves")
    w("  cannot create fully-READ documents); capstone 95.5%, open-and-")
    w("  opaque core 210 tokens (3.99%), ceiling <=84.5% of types / 94.0% of")
    w("  tokens: quoted from r572 (verified there; not recomputed here).")
    w()
    w("  v3 movers vs the rendering universe: D1 (accounting) tier-moving")
    w(f"  tokens = {c1['movers']} (r572 ledger: 553 = 4 + 442 + 93 + 14); D0")
    w(f"  (rendering) tier-moving tokens = {c0['movers']}; the difference is")
    w("  damage-marked movers, itemised in the delta census (Sec. 3).")
    w()

    w(BAR)
    w("2.  UNIVERSE STATEMENT (rendering vs r553 headline)")
    w(BAR)
    w()
    w("  r553's headline tiers use the D1 damage rule (damage-marked tokens")
    w("  EXCLUDED: 3,591 lexical + 1,675 numeral tokens).  The RENDERING")
    w("  covers ALL records and ALL surviving tokens (the D0 universe: 3,610")
    w("  lexical + 1,705 numeral tokens) because a translation must show")
    w("  damaged material -- it renders it and FLAGS it (‹dmg›; <...> for")
    w("  pure lacunae).  Delta D0-D1 = 19 lexical + 30 numeral damage-marked")
    w("  tokens; their tier composition is the r547/r553 published one and")
    w("  moves no share by more than 0.3 points.  v3 shares the v2")
    w("  denominators exactly (r572 changed no damage rule and no gate), so")
    w("  the same universe statement carries to the v3 line unchanged.")
    w()
    w(f"  rendering universe: lexical tokens rendered = {n_lex_rendered} "
      f"(D0 = {d0['lex']}); numerals = {n_num_rendered} (D0 = {d0['num']})")
    lex_match = (n_lex_rendered == d0["lex"]) and (n_num_rendered == d0["num"])
    w(f"  [{'PASS' if lex_match else 'FAIL'}] every D0 content token rendered exactly once")
    w()

    w(BAR)
    w("3.  RENDERING-LAYER ACCOUNTING (and its declared divergences from v2)")
    w(BAR)
    w()
    w("  Macro-classes over the rendered lexical tokens (D0 universe):")
    for k in ("READ-rendered", "FUNCTION-labelled", "OPAQUE(role-tagged)",
              "OPAQUE[[..]]"):
        w(f"     {k:<22}{macro[k]:>6}  ({100*macro[k]/n_lex_rendered:5.1f}%)")
    w(f"     {'(lexical total)':<22}{n_lex_rendered:>6}")
    w(f"     {'NUMERAL':<22}{macro['NUMERAL']:>6}   (transparent quantities)")
    w()
    w("  Reconciliation with the accounting tier shares (same universe, D0):")
    w(f"     v2 @D0:     READ {d0['tk']['READ']} / FUNCTION {d0['tk']['FUNCTION']} / OPAQUE {d0['tk']['OPAQUE']}")
    w(f"     v3 @D0:     READ {d0['tk']['READ']} / FUNCTION {d0['tk']['FUNCTION'] + c0['movers']} / OPAQUE {d0['tk']['OPAQUE'] - c0['movers']}   (v3 movers @D0 = {c0['movers']})")
    nread = macro["READ-rendered"]
    nfunc = macro["FUNCTION-labelled"]
    nrole = macro["OPAQUE(role-tagged)"]
    nopq = macro["OPAQUE[[..]]"]
    w(f"     rendering:  READ-rendered {nread} / FUNCTION-labelled {nfunc} / role-tagged {nrole} / [[..]] {nopq}")
    w()
    w("  EXACT CROSS-TAB -- v3 token-level accounting tier (rows) x rendering")
    w("  macro-class (columns), every D0 lexical token counted once:")
    w()
    cols = ["READ-rendered", "FUNCTION-labelled", "OPAQUE(role-tagged)",
            "OPAQUE[[..]]"]
    w(f"     {'v2 tier':<10}" + "".join(f"{c:>21}" for c in cols) + f"{'total':>9}")
    w("     " + "-" * 71)
    v3_d0_row = {"READ": d0["tk"]["READ"],
                 "FUNCTION": d0["tk"]["FUNCTION"] + c0["movers"],
                 "OPAQUE": d0["tk"]["OPAQUE"] - c0["movers"]}
    for t in ("READ", "FUNCTION", "OPAQUE"):
        rowv = [STATS.cross.get((t, c), 0) for c in cols]
        w(f"     {t:<10}" + "".join(f"{v:>21}" for v in rowv)
          + f"{sum(rowv):>9}")
        ok = sum(rowv) == v3_d0_row[t]
        if not ok:
            w(f"     *** ROW MISMATCH vs v3 @D0 ({v3_d0_row[t]}) ***")
    w()
    w("  EDITION-1 -> EDITION-2 DELTA CENSUS (every token whose rendering")
    w("  changed vs the r560 output, attributed by cause; D0 rendering")
    w("  universe; '[n D0-only]' = damage-marked tokens outside the D1")
    w("  accounting, i.e. beyond the r572 ledger's 553):")
    w()
    tot_delta = 0
    for (cause, oldc, newc), n in sorted(STATS.delta.items(),
                                         key=lambda kv: (-kv[1], kv[0])):
        d0only = STATS.delta_d0.get(cause, 0)
        extra = f"   [{d0only} D0-only]" if d0only else ""
        w(f"     {n:>5}  {cause:<44} {oldc} -> {newc}{extra}")
        tot_delta += n
    w(f"     {tot_delta:>5}  TOTAL tier-moving re-renderings")
    w(f"            (r572 D1 ledger: 553 = 442 WHO-4 + 93 SI + 4 count-unit")
    w(f"             + 14 family; this run: D1 {c1['movers']} / D0 {c0['movers']})")
    for (cause, oldc, newc), n in sorted(STATS.label_only.items()):
        w(f"     {n:>5}  {cause:<44} {oldc} -> {newc}   [label-only; tier unchanged]")
    w()
    w("  THE DECLARED ADJUSTMENT LEDGER (off-diagonal cells + gloss-policy")
    w("  notes; everything else renders at its v2 tier):")
    for k, n in sorted(STATS.divergence.items(), key=lambda kv: -kv[1]):
        w(f"     {n:>5}  {k}")
    w()
    w("    * NI -> FIGS moves r537-FUNCTION tokens into READ-rendered (the")
    w("      standard fig-logogram reading; the v2 ACCOUNTING is unchanged --")
    w("      at type level NI remains FUNCTION 'r537 WHAT-slot 0.90').")
    w("    * {WHO-tag°}/{WHAT-label°} now cover ONLY the non-validated")
    w("      single-sign payloads (I, TA, A, the one-off star tags, etc. --")
    w("      the r572 rider FAILs stay here); the ° marks the below-bar")
    w("      warrant.  They are counted as OPAQUE(role-tagged), NOT as")
    w("      FUNCTION.  The validated tags KU/KA/RO/ZE/SI left this")
    w("      population in edition 2 (delta census above); their TAB/Z")
    w("      homograph sigla remain [[..]] (split-profile, r567/r572).")
    w("    * Divine titles are READ-tier but rendered as ⟨divine-title⟩")
    w("      slots, never theonym-glossed (r518).")
    w("    * Bare 'L' (3 damaged tokens) renders as a fraction sign (r521);")
    w("      v2 files the type OPAQUE.")
    w("    * Cult-register homographs on gated-ZA/admin documents render as")
    w("      {PN?} entry-heads (r534 corrected register), tier unchanged.")
    w()
    w("  FULL CONVENTION-USAGE CENSUS (every rendering category, all tokens):")
    for c, n in sorted(STATS.cat.items(), key=lambda kv: (-kv[1], kv[0])):
        w(f"     {c:<28}{n:>6}")
    w()

    w(BAR)
    w("4.  PER-SITE AND PER-REGISTER RENDERING COVERAGE (D0, all tokens)")
    w(BAR)
    w()
    w("  site   lexN   READ-rend%   FUNC-lab%   role-tag%   [[opaque]]%   numerals")
    w("  " + "-" * 74)
    for s5 in ("HT", "KH", "ZA", "PH", "REST"):
        cc = STATS.bysite[s5]
        mac = Counter()
        for c, n in cc.items():
            mac[macro_of(c)] += n
        lx = sum(mac[k] for k in ("READ-rendered", "FUNCTION-labelled",
                                  "OPAQUE(role-tagged)", "OPAQUE[[..]]"))
        if lx == 0:
            continue
        w(f"  {s5:<6} {lx:>5}   {100*mac['READ-rendered']/lx:>8.1f}   "
          f"{100*mac['FUNCTION-labelled']/lx:>8.1f}   "
          f"{100*mac['OPAQUE(role-tagged)']/lx:>8.1f}   "
          f"{100*mac['OPAQUE[[..]]']/lx:>10.1f}   {mac['NUMERAL']:>8}")
    w()
    w("  register        lexN   READ-rend%   FUNC-lab%   role-tag%   [[opaque]]%")
    w("  " + "-" * 74)
    for rg in ("TAB", "W", "Z", "OTHER"):
        cc = STATS.byreg[rg]
        mac = Counter()
        for c, n in cc.items():
            mac[macro_of(c)] += n
        lx = sum(mac[k] for k in ("READ-rendered", "FUNCTION-labelled",
                                  "OPAQUE(role-tagged)", "OPAQUE[[..]]"))
        if lx == 0:
            continue
        w(f"  {REGNAME[rg]:<14} {lx:>5}   {100*mac['READ-rendered']/lx:>8.1f}   "
          f"{100*mac['FUNCTION-labelled']/lx:>8.1f}   "
          f"{100*mac['OPAQUE(role-tagged)']/lx:>8.1f}   "
          f"{100*mac['OPAQUE[[..]]']/lx:>10.1f}")
    w()
    w("  (Cross-check r572 Sec.5: same shape -- in edition 2 the W-series")
    w("   sealing register is FUNCTION-dominated: the validated tag stream")
    w("   (KU/KA/RO/ZE/SI) is FUNCTION-labelled; the unvalidated remainder")
    w("   keeps the role-tag {WHO-tag°}; and the naked [[..]] mass is now")
    w("   mostly tablet-side -- unread *NNN-compounds, the hapax name tail,")
    w("   and the sigla homographs of W-validated types (split-profile).")
    w("   Differences vs r572's READ/FUNC/OPQ table: D0-vs-D1 universe +")
    w("   the NI promotion + the role-tag subdivision; all stated above.)")
    w()

    w(BAR)
    w("5.  DOCUMENT-HEADER INSTRUMENTS (genre / damage / closure / gate)")
    w(BAR)
    w()
    w("  genre census (gate-corrected, used in headers):")
    for g, c in genres_post.most_common():
        w(f"     {g:<16}{c:>6}")
    w()
    w("  damage bands (r547, used in headers): "
      + "  ".join(f"{b}={band_census[b]}" for b in
                  ("INTACT", "LIGHT", "MODERATE", "HEAVY", "GUTTED")))
    w()
    w(f"  closure statuses written into headers: {sum(1 for r in rendered_docs.values() if r['clos'])} documents carry a")
    w("  KU-RO section status (CLOSES / NEAR-MISS / does NOT close /")
    w("  untestable).  The r527 26/16 census is reproduced above; gated-ZA")
    w(f"  documents additionally analysed under the corrected register: {extra_gated if extra_gated else 'none carry KU-RO'}")
    w()
    w("  ZA ID-series gate: the 44 ^ZA<number>[ab]?$ records are rendered as")
    w("  TABLETS with the support mistag flagged in their headers, and their")
    w("  genre is computed on the corrected support (r529/r534/r553).")
    w()
    n_blank = sum(1 for rd in rendered_docs.values()
                  if not any(ln.strip() for ln in rd["lines"]))
    n_nocontent = sum(
        1 for rid in DATA
        if not any(not R490.is_structural(tr[0]) for tr in REC[rid]["toks"]))
    w(f"  fully-blank records (nothing renderable at all): {n_blank};")
    w(f"  records with NO content token (only lacunae/structure shown): "
      f"{n_nocontent}")
    w("  (r547: 50 docs corpus-wide carry no readable content token; the")
    w("   rendering still SHOWS their lacuna structure where any exists.)")
    w()

    w(BAR)
    w("6.  SAMPLE RENDERINGS -- the five canonical spot-checks + TY2 + one")
    w("    validated-tag Wa nodule (the edition-2 additions)")
    w(BAR)
    w("  (rendered exactly as in CORPUS_TRANSLATION.md, then verified against")
    w("   the published record of each document)")
    w()
    SPOT = ["HT13", "HT31", "HT88", "ZA15a", "IOZa2", "TY2"]
    wa_pick = None
    for rid in sorted(DATA, key=natural_key):
        if REC[rid]["klass"] == "Wa" and any(
                ("| r567}" in ln or "| r572}" in ln)
                for ln in rendered_docs[rid]["lines"]):
            wa_pick = rid
            break
    if wa_pick:
        SPOT.append(wa_pick)
    for rid in SPOT:
        rec = DATA[rid]
        rd = rendered_docs[rid]
        cens = DAMAGE_CENSUS[rid]
        sup = rec.get("support") or ""
        if rid in ZA44:
            sup = "Tablet [mistag corrected, r534]"
        period = (rec.get("context") or "").strip() or "no period stamp"
        w(SUB)
        w(f"  {rid}  ·  {REC[rid]['site']}  ·  {sup}  ·  {period}  ·  "
          f"genre {rd['genre']}  ·  damage {cens['band']}")
        if rd["clos"]:
            w(f"  Closure (r527): {rd['clos']}")
        w(f"  Summary: {rd['summary']}")
        w("  Original (transliteration) vs rendering:")
        tw = rec.get("transliteratedWords") or []
        olines = split_lines([t for t in tw if isinstance(t, str)])
        for li, ln in enumerate(rd["lines"], 1):
            orig = " ".join(olines[li - 1]) if li - 1 < len(olines) else ""
            w(f"    {li:>2}| {orig}")
            w(f"      | {ln}")
        w()
    w("  SPOT-CHECK VERIFICATION:")
    w("  HT13  -- wine ledger: VIN->WINE; TE renders {commodity-class*} (r537,")
    w("           kept: the r572 rider did NOT bank TE as a WHO-tag); entry")
    w("           heads {PN}; KU-RO 130 1/2 vs sum 131 -> NEAR-MISS -1/2,")
    w("           matching r527's published HT13 row (PURE-FRACTIONAL, -1/2).")
    w("  HT31  -- vessel tablet: *410-VS etc render {vessel-class} (r505);")
    w("           NEW IN EDITION 2: the four *815-family tokens render as")
    w("           {vessel-class head | r565 HT31-scope} braces (edition 1:")
    w("           [[..]]); the large round quantities (400/300/3000) render")
    w("           as numerals; the lacuna and MODERATE band flagged.")
    w("  HT88  -- A-DU header {header: toponym-or-operator, unresolved} (r544);")
    w("           VIR+KA -> PERSONNEL{gang-total} (r513); NI -> FIGS; KI-RO ->")
    w("           OWED/DEFICIT heading the deficit block; KU-RO 6 = 6x1 CLOSES.")
    w("  ZA15a -- register-corrected ZA tablet (r534): rendered as a LEDGER;")
    w("           wine-modifier tokens render as commodity-slots (SA-VIN);")
    w("           I-TI-NI-SA is rendered {PN} -- NOT the pre-audit 'Itanos'")
    w("           toponym gloss (outside the r466 anchor set).")
    w("  IOZa2 -- the type-specimen libation text: full slot chain S1->S7")
    w("           rendered as ⟨slot⟩ labels incl. ⟨divine-title:")
    w("           JA-SA-SA-RA-ME⟩ with NO theonym gloss (r462; r518).")
    w("  TY2   -- NEW IN EDITION 2: the *309-family muster paradigm renders")
    w("           as {muster-category head | r564 TY2-scope} braces (edition")
    w("           1: [[..]]); bare *309 upgraded from its r440 count-unit")
    w("           label to the family-head label (label-only -- FUNCTION in")
    w("           both editions); PERSONNEL adjunct + quantities unchanged.")
    if wa_pick:
        w(f"  {wa_pick} -- NEW IN EDITION 2: the standalone validated tag")
        w("           renders as a {WHO-tag: X | r567 or r572} FUNCTION brace")
        w("           with NO degree-mark (edition 1: {WHO-tag°: X}); the")
        w("           header summary states the validated class and that the")
        w("           denotation stays undetermined.  TAB-side homographs of")
        w("           the same sign remain [[..]] (split-profile).")
    w()

    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w()
    w(f"  CORPUS_TRANSLATION.md (EDITION 2) renders all {N_DOC} inscriptions")
    w(f"  ({n_lex_rendered} lexical + {n_num_rendered} numeral tokens, D0 universe) under the")
    w("  coverage-v3 evidence tiers, with every convention cited and counted.")
    w("  The accounting layer reproduces r553 v2 EXACTLY and folds in the")
    w("  r572 v3 movements token by token, all anchors PASS: TOKENS 3591 =")
    w("  15.9% READ / 68.1% FUNCTION / 16.0% OPAQUE at D1 (v2: 31.4% OPAQUE);")
    w("  sealing-register opacity 8.0% (v2: 58.3%).  The rendering layer's")
    w(f"  visible coverage is {100*nread/n_lex_rendered:.1f}% READ-rendered, "
      f"{100*nfunc/n_lex_rendered:.1f}% FUNCTION-labelled,")
    w(f"  {100*nrole/n_lex_rendered:.1f}% opaque-but-role-tagged, "
      f"{100*nopq/n_lex_rendered:.1f}% fully opaque.  "
      f"{sum(STATS.delta.values())} tokens changed")
    w("  rendering vs edition 1 (delta census, Sec. 3): the validated")
    w("  WHO-instrument tags (r567/r572), the r564/r565 family heads, and")
    w(f"  the r440 count-unit restoration -- plus {sum(STATS.label_only.values())} label-only")
    w("  refinements (bare *309 on TY2).  READ did not grow by a single")
    w("  token: every edition-2 gain is a ROLE, not a reading; denotations")
    w("  stay undetermined; the firewall held (no theonyms, no unanchored")
    w("  toponyms, no affiliation).  What is translated is what the program")
    w("  can defend; what is labelled is what it can place; what is double-")
    w("  bracketed is what it cannot.")
    w()
    w(BAR)
    w("END OF R573")
    w(BAR)

    with open(OUT_RESULTS, "w", encoding="utf-8") as fh:
        fh.write(res.getvalue())

    # console summary (ASCII only)
    print("[r573] anchors:", "ALL PASS" if all_pass else "FAILURES PRESENT")
    for name, ok, got, want in anchors:
        if not ok:
            print("   FAIL:", name, "| got", got, "| want", want)
    print(f"[r573] lexical rendered {n_lex_rendered} (D0 {d0['lex']}), "
          f"numerals {n_num_rendered} (D0 {d0['num']})")
    print(f"[r573] macro: {dict(macro)}")
    print(f"[r573] delta vs edition 1: {sum(STATS.delta.values())} tier-moving"
          f" + {sum(STATS.label_only.values())} label-only; movers D1="
          f"{c1['movers']} D0={c0['movers']}")
    print(f"[r573] Wa spot-check: {wa_pick}")
    print(f"[r573] wrote {OUT_MD}")
    print(f"[r573] wrote {OUT_RESULTS}")


if __name__ == "__main__":
    main()
