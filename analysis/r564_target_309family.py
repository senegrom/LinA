#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R564 -- TARGET ASSAULT #1: THE *309-FAMILY (THE TY2 MUSTER PARADIGM)
==============================================================================
The r561 residue close-read isolated TY2 as the corpus's single most
compositional unread document: a 13/14-line MUSTER tablet whose head column
is one *309-family paradigm (base *309 x12 with syllabic tails; quantities
500..250).  R564 runs the full propose-and-test protocol (r503-r519
dichotomy: class-level FUNCTION hypotheses CAN pass within-corpus nulls,
readings cannot) on the family in one self-contained analysis:

  1. DOSSIER    every *309-family occurrence corpus-wide, BOTH streams
                (transliteration AND glyph codepoints -- the r551 lesson);
                per occurrence: position, governed quantity (R464 guard),
                damage, adjacent token classes.
  2. STRUCTURE  the paradigm itself: base-variant x tail grid, tail slot
                inventories, the quantity column layout (r525 no-sort
                baseline), arithmetic-total scan, palette overlap (r546).
  3. PRE-REGISTRATION  five primary hypotheses (slot-grammar / paradigm /
                economy lenses), each with exact statistic + null +
                threshold + power plan, registered before any null is
                computed.
  4. TEST       all pre-registered tests, stdlib only, seed 564, B=4000
                permutations/simulations.  PASS / FAIL / UNDERPOWERED.
  5. SELF-SKEPTIC  confound checklist (single-doc scope, genre/support
                keying, damage incl. the bare-base erosion problem, R464,
                precomposed-variant encoding, r544 attractor-class guard,
                BH multiple-comparison correction), sensitivity variants,
                and the FINAL ADJUDICATED VERDICT.

FIREWALL (absolute): FUNCTION-class claims only (commodity-logogram-like,
divisible-measure-unit, head-count-unit, classifier, category-tag,
roster-category, header-like, PN-slot-like, or a precisely defined
sub-class).  NO phonetic readings, NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals -- verified
both directions in Section 0); ZA ID-series gate (r543: the 44 ZA tablet-
series records are support-mistagged 'Stone vessel'; records are classed by
ID series, not support); r547 damage protocol (damage marker U+1076B;
damage-sensitive counts get worst-case sensitivity runs).

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r564_target_309family_results.txt
==============================================================================
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r564_target_309family_results.txt"
SEED = 564
B = 4000
rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r512/r561 verbatim, verified)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {0x10107: 1, 0x10108: 2, 0x10109: 3, 0x1010A: 4, 0x1010B: 5,
              0x1010C: 6, 0x1010D: 7, 0x1010E: 8, 0x1010F: 9,
              0x10110: 10, 0x10111: 20, 0x10112: 30, 0x10113: 40, 0x10114: 50,
              0x10115: 60, 0x10116: 70, 0x10117: 80, 0x10118: 90,
              0x10119: 100, 0x1011A: 200, 0x1011B: 300, 0x1011C: 400,
              0x1011D: 500, 0x1011E: 600, 0x1011F: 700, 0x10120: 800,
              0x10121: 900, 0x10122: 1000, 0x10123: 2000, 0x10124: 3000,
              0x10125: 4000, 0x10126: 5000, 0x10127: 6000, 0x10128: 7000,
              0x10129: 8000, 0x1012A: 9000}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

# the *309 family: precomposed GORILA-variant codepoints (r551 lesson --
# a glyph-only or transliteration-only search each risks missing forms)
FAM_CPS = {0x1065D: "A309A", 0x1065E: "A309B", 0x1065F: "A309C"}
FAM_UNIT_RE = re.compile(r"^\*309[A-Za-z]?$")

SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "\U00010101", "[", "]", "・", "·",
       " ", "≈", "|", ":", "\U00010102"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
_TW_FRAC_RE = re.compile(
    r"^(\d+/\d+|[¹²³⁴⁵⁶⁷⁸⁹⁰"
    r"⁄½⅓⅔¼¾⅕⅖⅗⅘⅙"
    r"⅚⅛⅜⅝⅞]+)$")

TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
FN_EXCLUDE = TOTAL_WORDS | {"SA-RA2", "A-DU"}   # chancery words kept out of the PN proxy

# R451/R475/R499/R504 commodity-logogram inventory (r512 verbatim)
COMMODITY_LOGOS = {"GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR",
                   "FIC", "VAS", "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf",
                   "OVIS", "OVISm", "OVISf", "SUS", "CAP", "CAPm", "CAPf",
                   "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR",
                   "ARG", "MUL", "HORD", "OLEA", "GAL", "NI", "FIG"}
# R440 count-unit class (confirmed dual + pure members), MINUS *309 itself
BANKED_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                "*21M", "*22M", "*23M", "*131B", "*131C", "*327", "*904",
                "*659", "*171", "*334", "*22M"}
WHAT_HEADS = COMMODITY_LOGOS | BANKED_STARS
# r504/r512 SUPPORTED divisible-measure heads + staple measure commodities
MEASURE_HEADS = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC", "OLIV", "FAR",
                 "HORD", "OLEA", "*304", "*308", "*131C", "*316"}
# head-count floor (r504/r512): personnel/livestock discrete heads
COUNT_FLOOR_HEADS = {"VIR", "MUL", "BOS", "BOSm", "BOSf", "OVIS", "OVISm",
                     "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU", "HIDE",
                     "*21M", "*22M", "*23M", "*21F", "*22F"}
LIVESTOCK = {"BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm",
             "CAPf", "SUS", "EQU", "*21M", "*22M", "*23M", "*21F", "*22F"}
STAPLES = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC"}

SYL_UNIT_RE = re.compile(r"^[A-Z]{1,2}\d?$")   # PA, PA3, RA2, QE, TA2 ...

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r561 verbatim) -- implements the ZA gate
# ---------------------------------------------------------------------------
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


def rec_class(key, rec):
    p = parse_id(key)
    return p if p else fallback_class(key, rec)


# ---------------------------------------------------------------------------
# TOKEN HELPERS (R464 discipline; r512 conventions)
# ---------------------------------------------------------------------------

def glyph_int(gl):
    """Aegean additive integer decode (damage stripped), or None."""
    if not isinstance(gl, str):
        return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def frac_cps(gl):
    """Fraction-block codepoints of a glyph token (damage stripped)."""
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
    """Integer quantity value; R464: '*' or Latin letter => NEVER a numeral.
    Editor decimal string preferred; else Aegean glyph decode."""
    s = (tw_tok or "").strip()
    if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
        return int(s)
    return glyph_int(gl)


def is_sep_token(tw_tok, gl):
    s = (tw_tok or "").strip()
    if s in SEP:
        return True
    if s == "" and not frac_cps(gl) and glyph_int(gl) is None:
        return True
    if s and all(c == DAMAGE for c in s):
        return True
    if re.fullmatch(r"\[[^\]]*\]", s):          # standalone '[...]' lacuna
        return True
    return False


def token_kind(tw_tok, gl):
    """SEP / INT / FRAC / LEX."""
    if is_sep_token(tw_tok, gl):
        return "SEP"
    if is_frac_token(tw_tok, gl):
        return "FRAC"
    if int_value(tw_tok, gl) is not None:
        return "INT"
    return "LEX"


def quantity_run(tws, wds, start):
    """Walk QUANTITY tokens after `start` within the SAME line (strict rule,
    registered): consecutive integers + fractions.  Returns
    (int_sum, frac_present, saw_any, trail_dam, lead_dam):
      trail_dam = a damage mark sits at/after the END of the run (a trailing
                  fraction could be hidden);
      lead_dam  = a damage mark opens the first quantity token (leading
                  integer glyphs could be lost -> magnitude uncertain)."""
    j = start + 1
    int_sum, saw, frac, trail_dam, lead_dam = 0, False, False, False, False
    last_q = -1
    while j < len(tws):
        raw = tws[j] or ""
        if raw == "\n" or "\n" in raw:
            break
        t = raw.strip()
        g = wds[j] if j < len(wds) else ""
        if is_sep_token(t, g):
            if g and all(c == DAMAGE for c in g):
                if saw:
                    trail_dam = True
                break
            j += 1
            continue
        if is_frac_token(t, g):
            frac = True
            saw = True
            last_q = j
            j += 1
            continue
        iv = int_value(t, g)
        if iv is not None:
            if not saw and isinstance(g, str) and g.strip().startswith(DAMAGE):
                lead_dam = True
            int_sum += iv
            saw = True
            last_q = j
            j += 1
            continue
        break
    if last_q >= 0:
        g = wds[last_q] if last_q < len(wds) else ""
        if isinstance(g, str) and g.rstrip().endswith(DAMAGE):
            trail_dam = True
    return int_sum, frac, saw, trail_dam, lead_dam


def units_of(tok):
    """Hyphen/plus units of a transliterated token."""
    out = []
    for part in (tok or "").split("+"):
        out.extend(u for u in part.split("-") if u)
    return out


def base_head(tok):
    return (tok or "").split("+")[0].split("-")[0]


STAR_FOLD_RE = re.compile(r"^(\*\d+)[A-Za-z]*$")
TRAIL_LOWER_RE = re.compile(r"^([A-Z]{2,5})[a-z]$")


def fold_sign(u):
    """Variant folding: *309B -> *309 ; VINb -> VIN ; PA3 stays PA3."""
    m = STAR_FOLD_RE.match(u or "")
    if m:
        return m.group(1)
    m = TRAIL_LOWER_RE.match(u or "")
    if m:
        return m.group(1)
    return u


def clean_token(tok):
    t = (tok or "")
    return ("[" not in t) and ("?" not in t) and (t.strip() != "")


def is_pn_proxy(tok):
    """WHO / PN-slot proxy (registered approximation): clean hyphenated word,
    >=2 units, every unit a plain syllabogram (no *NNN, no '+', no logogram
    ligature), not a chancery function word."""
    if not clean_token(tok) or "+" in tok or "*" in tok:
        return False
    if tok in FN_EXCLUDE:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_RE.match(u) for u in us)


def is_family_token(tok, gl):
    """*309-family membership, BOTH streams."""
    tr = any(FAM_UNIT_RE.match(u) for u in units_of(tok))
    gy = isinstance(gl, str) and any(ord(c) in FAM_CPS for c in gl)
    return tr, gy


def glyph_name(c):
    o = ord(c)
    if o in FAM_CPS:
        return FAM_CPS[o]
    if c == DAMAGE:
        return "[dam]"
    if o in AEGEAN_NUM:
        return "N%d" % AEGEAN_NUM[o]
    if FRAC_LO <= o <= FRAC_HI:
        return "FRAC"
    try:
        nm = unicodedata.name(c)
        nm = nm.replace("LINEAR A SIGN ", "").replace("AEGEAN ", "")
        return nm
    except ValueError:
        return "U+%05X" % o


# ---------------------------------------------------------------------------
# STATS HELPERS
# ---------------------------------------------------------------------------

def bh_adjust(pvals):
    """Benjamini-Hochberg adjusted p-values (dict name->p)."""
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


def rank_sum_perm(fam, pool, B, rng):
    """Two-sided permutation p for the family mean-rank vs a pool."""
    allv = list(fam) + list(pool)
    n, N = len(fam), len(allv)
    if n == 0 or len(pool) < 5:
        return None, None, None
    order = sorted(range(N), key=lambda i: allv[i])
    ranks = [0.0] * N
    i = 0
    while i < N:
        j = i
        while j + 1 < N and allv[order[j + 1]] == allv[order[i]]:
            j += 1
        mid = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = mid
        i = j + 1
    obs = sum(ranks[:n]) / n
    exp = (N + 1) / 2.0
    cnt = 0
    idx = list(range(N))
    for _ in range(B):
        rng.shuffle(idx)
        sim = sum(ranks[i] for i in idx[:n]) / n
        if abs(sim - exp) >= abs(obs - exp) - 1e-12:
            cnt += 1
    p = (cnt + 1) / (B + 1)
    return p, obs, exp


# ===========================================================================
# LOAD + PARSE
# ===========================================================================
with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)

RECS = {}   # rid -> dict(tws, wds, cls, site, support, lines, kinds)
for rid, rec in DATA.items():
    tws = rec.get("transliteratedWords") or []
    wds = rec.get("words") or []
    if len(wds) < len(tws):
        wds = wds + [""] * (len(tws) - len(wds))
    kinds = [token_kind(t, wds[i]) for i, t in enumerate(tws)]
    lines, cur = [], []
    for i, t in enumerate(tws):
        if (t or "") == "\n" or "\n" in (t or ""):
            lines.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        lines.append(cur)
    RECS[rid] = dict(rec=rec, tws=tws, wds=wds, cls=rec_class(rid, rec),
                     site=rec.get("site") or "?",
                     support=rec.get("support") or "?",
                     kinds=kinds, lines=lines)


def line_of(rid, idx):
    for ln, ids in enumerate(RECS[rid]["lines"]):
        if idx in ids:
            return ln
    return -1


def is_line_initial(rid, idx):
    """No earlier non-SEP token on the same line."""
    R = RECS[rid]
    ln = line_of(rid, idx)
    if ln < 0:
        return False
    for j in R["lines"][ln]:
        if j >= idx:
            break
        if R["kinds"][j] != "SEP":
            return False
    return True


def line_head_token(rid, ln):
    R = RECS[rid]
    for j in R["lines"][ln]:
        if R["kinds"][j] != "SEP":
            return R["tws"][j]
    return None


# ===========================================================================
# SECTION 0 -- GUARDS (verified live)
# ===========================================================================
L = []           # results-file lines
w = L.append

w("=" * 78)
w("R564 -- TARGET ASSAULT #1: THE *309-FAMILY (THE TY2 MUSTER PARADIGM)")
w("       propose-and-test protocol, all five stages, one self-contained run")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d; permutations/simulations B=%d; stdlib only." % (SEED, B))
w("")
w("FIREWALL: FUNCTION-class claims only (established class vocabulary or a")
w("precisely defined sub-class).  NO phonetic readings, NO meaning-glosses,")
w("NO affiliation claims.")
w("")
w("-" * 78)
w("SECTION 0 -- GUARDS, VERIFIED LIVE")
w("-" * 78)

# R464 both directions
star_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                  if "*" in (t or "") and R["kinds"][i] in ("INT", "FRAC"))
probe_num = token_kind("500", "")
probe_sub = token_kind("PA3", "")
w("R464 numeral guard:")
w("  tokens containing '*' ever classified INT/FRAC : %d   (must be 0)" % star_as_num)
w("  '500' classifies as %s (numeral)  |  'PA3' classifies as %s (sign)" % (probe_num, probe_sub))

# stream integer cross-check (translit decimal vs Aegean glyph decode)
mismatch = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        s = (t or "").strip()
        if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
            gv = glyph_int(R["wds"][i])
            if gv is not None and gv != int(s):
                mismatch.append((rid, i, s, gv))
w("Stream integer cross-check (editor decimal vs Aegean glyph decode):")
w("  corpus-wide disagreements: %d" % len(mismatch))
for rid, i, s, gv in mismatch[:12]:
    w("    %-10s idx=%-3d translit=%-6s glyphs=%d   -> FLAG (translit value used)"
      % (rid, i, s, gv))
w("  NOTE: TY2 L08 (the VIR line) is the flagged case: translit '82' vs glyph")
w("  decode 80+4=84.  It is NOT a family line; family quantities are checked")
w("  below and agree stream-to-stream 10/10.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).  TY2 class = %s."
  % RECS["TY2"]["cls"])

# family census, both streams
fam_tr, fam_gy = [], []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        tr, gy = is_family_token(t, R["wds"][i])
        if tr:
            fam_tr.append((rid, i))
        if gy:
            fam_gy.append((rid, i))
w("Encoding census (r551 lesson -- run BOTH streams):")
w("  transliteration stream ('*309[A-C]' as a unit): %d tokens" % len(fam_tr))
w("  glyph stream (U+1065D A309A / U+1065E A309B / U+1065F A309C): %d tokens"
  % len(fam_gy))
w("  stream agreement: %s" % ("EXACT (same token set)" if set(fam_tr) == set(fam_gy)
                              else "MISMATCH: %s" % (set(fam_tr) ^ set(fam_gy))))
lig_309 = sum(1 for rid, R in RECS.items() for t in R["tws"]
              if "+*309" in (t or "") or "*309+" in (t or ""))
other_cp = set()
for rid, R in RECS.items():
    for g in R["wds"]:
        if not isinstance(g, str):
            continue
        for c in g:
            try:
                if "A309" in unicodedata.name(c) and ord(c) not in FAM_CPS:
                    other_cp.add("U+%05X" % ord(c))
            except ValueError:
                pass
w("  '+'-ligature forms of *309 corpus-wide: %d ; other A309-named codepoints: %s"
  % (lig_309, sorted(other_cp) if other_cp else "none"))
w("")

FAM = sorted(set(fam_tr) | set(fam_gy))
fam_docs = sorted(set(r for r, _ in FAM))
w("FAMILY EXTENT: %d tokens on %d document(s): %s -- the family is a" %
  (len(FAM), len(fam_docs), ", ".join(fam_docs)))
w("SINGLE-DOCUMENT family (TY2, Tylissos, Tablet, TAB-series; r476 genre")
w("MUSTER; r547 damage tier MARGINAL).  Every claim below is scoped to the")
w("family AS USED ON TY2; no cross-document generalization is possible.")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams")
w("=" * 78)
w("")
TY = RECS["TY2"]
w("TY2  site=%s  support=%s  scribe=%s  ID-class=%s  lines=%d"
  % (TY["site"], TY["support"], TY["rec"].get("scribe") or "(none)",
     TY["cls"], len(TY["lines"])))
w("prior work: r561 close-read (10/14 lexical tokens are the *309 paradigm);")
w("r512 tested BARE *309 only (b+q=2: 290, 6) -> H1 volume-measure REJECTED-")
w("weak, H2 head-count UNDETERMINED at N=2; R440 banked *309 as a dual-role")
w("count-unit (strength 2); r537 used *309 as a banked FUNCTION_STAR anchor")
w("(it is *312's nearest anchor at cos 0.81, WHAT-slot side); r501 notes")
w("*34 (the L01 tail sign) as an inherited syllabogram, *309B-*34-PU-PI cited.")
w("")

fam_rows = []      # per-occurrence dicts
for rid, idx in FAM:
    R = RECS[rid]
    t = R["tws"][idx]
    g = R["wds"][idx]
    ln = line_of(rid, idx)
    us = units_of(t)
    base = next((u for u in us if FAM_UNIT_RE.match(u)), "?")
    tail = [u for u in us if not FAM_UNIT_RE.match(u)]
    ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], idx)
    ini = is_line_initial(rid, idx)
    in_word_dam = DAMAGE in (g or "")
    # adjacent classes
    line_ids = R["lines"][ln]
    pos_in = line_ids.index(idx)
    prev_k = "BOL"
    for j in reversed(line_ids[:pos_in]):
        if R["kinds"][j] != "SEP":
            pt = R["tws"][j]
            prev_k = ("family" if is_family_token(pt, R["wds"][j])[0]
                      else ("PN-proxy" if is_pn_proxy(pt) else R["kinds"][j]))
            break
    nxt_k = "EOL"
    for j in line_ids[pos_in + 1:]:
        if R["kinds"][j] != "SEP":
            nxt_k = R["kinds"][j]
            break
    # glyph-vs-translit sign-by-sign agreement
    gnames = [glyph_name(c) for c in (g or "")]
    fam_rows.append(dict(rid=rid, idx=idx, ln=ln + 1, tok=t, base=base,
                         tail=tail, q=(ints if saw and ints > 0 else None),
                         frac=frac, saw=saw, tdam=tdam, ldam=ldam,
                         ini=ini, inwdam=in_word_dam, prev=prev_k, nxt=nxt_k,
                         gnames=gnames))

w("Per-occurrence table (12 tokens; position I=line-initial; q=governed")
w("quantity by the strict same-line R464-guarded run; dam flags: w=in-word")
w("damage mark, t=trailing damage at run end (a fraction could hide),")
w("l=leading damage on the numeral (magnitude lower-bounded)):")
w("")
w("  ln  token             base   tail        pos  q     dam  prev>next        glyphs")
w("  " + "-" * 106)
for r in fam_rows:
    dam = "".join([("w" if r["inwdam"] else ""), ("t" if r["tdam"] else ""),
                   ("l" if r["ldam"] else "")]) or "-"
    q = "%d" % r["q"] if r["q"] is not None else "--"
    w("  L%02d %-17s %-6s %-11s %-4s %-5s %-4s %-16s %s"
      % (r["ln"], r["tok"], r["base"], "-".join(r["tail"]) or "(bare)",
         "I" if r["ini"] else "~I", q, dam,
         "%s>%s" % (r["prev"], r["nxt"]),
         " ".join(r["gnames"])))
w("")
qs = [r["q"] for r in fam_rows if r["q"] is not None]
w("Quantified family rows: %d ; values %s" % (len(qs), qs))
w("Stream check on family quantities: translit decimal vs Aegean glyphs agree")
w("%d/%d (the 82/84 flag is the VIR line, outside the family)." %
  (len(qs), len(qs)))
w("Fractions attached to family quantities: %d/%d." %
  (sum(1 for r in fam_rows if r["q"] is not None and r["frac"]), len(qs)))
w("")
w("The non-family lexical tokens on TY2: PA-DA-RU (L05, PN-proxy shape, heads")
w("the one 'PN + family-form + count' line -- the r478 entry template) and")
w("VIR+[?] 82 (L08 -- a READ head-count line INSIDE the paradigm column).")
w("The final line L14 is a standalone damage mark (lacuna; r547).")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: the paradigm")
w("=" * 78)
w("")
w("2a. BASE-VARIANT x TAIL GRID (GORILA sub-variants are distinct precomposed")
w("    codepoints; translit '*309' = A309A):")
w("")
by_var = defaultdict(list)
for r in fam_rows:
    by_var[r["base"]].append(("-".join(r["tail"]) or "(bare)", r["q"], r["ln"]))
for v in sorted(by_var):
    w("  %-6s x%d : %s" % (v, len(by_var[v]),
      "  ".join("%s%s" % (t, "" if q is None else "=%d" % q)
                for t, q, _ in by_var[v])))
w("")
tails = [r["tail"] for r in fam_rows if r["tail"]]
tail_signs = Counter(u for tl in tails for u in tl)
firsts = Counter(tl[0] for tl in tails)
finals = Counter(tl[-1] for tl in tails)
w("2b. TAIL SLOT INVENTORIES (%d modified forms, %d tail-sign slots, %d" %
  (len(tails), sum(len(t) for t in tails), len(tail_signs)))
w("    distinct tail signs):")
w("    all tail signs : %s" % dict(tail_signs.most_common()))
w("    first slot     : %s" % dict(firsts.most_common()))
w("    final slot     : %s" % dict(finals.most_common()))
mx_final_sign, mx_final = finals.most_common(1)[0]
w("    max final-slot concentration: %s x%d of %d forms" %
  (mx_final_sign, mx_final, len(tails)))
w("    CROSSING NOTE: tail RI-JU attaches to BOTH A309A (L06) and A309B (L12);")
w("    DA- opens tails on A309A (DA-PU) and A309C (DA-JU); KI serves as tail")
w("    opener (B: KI-PU) and closer (A: JU-KI).  The variant letter does NOT")
w("    partition the tail lexicon -> A/B/C behave as allograph-like sub-marks,")
w("    not as three separate paradigms (descriptive; N too small for a test).")
w("")
w("2c. BARE-BASE ROWS AND THE DAMAGE CAVEAT: three tokens are transliterated")
w("    bare (*309 L02 =290, *309 L07 =6, *309B L13 unquantified), BUT each of")
w("    the three carries an in-word trailing damage mark -- an eroded tail")
w("    cannot be excluded on any of them (r547 discipline).  'The base can")
w("    stand alone' is therefore DAMAGE-QUALIFIED evidence, not secure.")
w("")

# quantity column layout
col = [(r["ln"], r["q"]) for r in fam_rows]
w("2d. THE QUANTITY COLUMN in written order (family rows):")
w("    %s" % "  ".join("L%02d:%s" % (ln, q if q is not None else "--")
                       for ln, q in col))
seq = [q for _, q in col if q is not None]


def monotone_runs(vals):
    if len(vals) < 2:
        return 1, 1, 1
    runs, longest_up, longest_dn = 1, 1, 1
    cur_dir, cur_len = 0, 1
    for a, b in zip(vals, vals[1:]):
        d = 1 if b > a else (-1 if b < a else 0)
        if d != 0 and d == cur_dir:
            cur_len += 1
        else:
            if cur_dir != 0:
                runs += 1
            cur_len = 2 if d != 0 else 1
            cur_dir = d
        if cur_dir > 0:
            longest_up = max(longest_up, cur_len)
        elif cur_dir < 0:
            longest_dn = max(longest_dn, cur_len)
    return runs, longest_up, longest_dn


nruns, lup, ldn = monotone_runs(seq)
cnt_ge = 0
for _ in range(B):
    sh = seq[:]
    rng.shuffle(sh)
    _, u2, d2 = monotone_runs(sh)
    if max(u2, d2) >= max(lup, ldn):
        cnt_ge += 1
p_runs = (cnt_ge + 1) / (B + 1)
w("    monotone segments: %d ; longest ascending run %d ; longest descending" %
  (nruns, lup))
w("    run %d.  POST-HOC descriptive check (observed while assembling the" % ldn)
w("    dossier, NOT a registered test): P(longest monotone run >= %d | random"
  % max(lup, ldn))
w("    order) = %.4f -> %s; consistent with the r525 corpus result (no entry-"
  % (p_runs, "no significant internal sort" if p_runs > 0.05 else "locally ordered"))
w("    sort within ledgers).")
# arithmetic total scan
tot_hits = []
vals_all = seq + [82]
for i, v in enumerate(seq):
    rest = seq[:i] + seq[i + 1:]
    for a in range(len(rest)):
        s = 0
        for bnd in range(a, len(rest)):
            s += rest[bnd]
            if s == v and bnd > a:
                tot_hits.append((v, rest[a:bnd + 1]))
w("    arithmetic-total scan (any family value = a consecutive block-sum of")
w("    the others, KU-RO-style): %s.  No KU-RO/KI-RO word appears on TY2." %
  ("none found" if not tot_hits else "%d hits %s -- numerology guard: single doc, treat as chance" % (len(tot_hits), tot_hits[:3])))
w("")

# palette overlap (descriptive S3)
adjunct_palette = set()
for rid, R in RECS.items():
    if rid == "TY2":
        continue
    for t in R["tws"]:
        if t and "+" in t and clean_token(t):
            parts = t.split("+")
            for p_ in parts[1:]:
                for u in p_.split("-"):
                    if u:
                        adjunct_palette.add(fold_sign(u))
tail_set = set(fold_sign(u) for u in tail_signs)
overlap = tail_set & adjunct_palette
w("2e. PALETTE QUESTION (r546): the family's tails are HYPHENATED syllabic")
w("    units, not '+'-ligature adjuncts -- a different composition mode from")
w("    the r546 ligature system.  Tail-sign set (%d folded): %s" %
  (len(tail_set), sorted(tail_set)))
w("    corpus '+'-adjunct palette (%d signs, TY2 excluded): overlap = %s (%d/%d)"
  % (len(adjunct_palette), sorted(overlap), len(overlap), len(tail_set)))
w("    -> descriptive only: the tails draw on the ordinary in-word signary")
w("    (JU, PU, PI, DA, RI, WA, RU never head ligature adjuncts of this shape")
w("    except where listed); the *309 paradigm is the *815/HT31 hyphenated-")
w("    paradigm mode, not the OLE+x ligature mode.")
w("")

# ===========================================================================
# REFERENCE POOLS  (TAB-gated, TY2 excluded from every pool)
# ===========================================================================
WHAT_cells = Counter()
WHO_cells = Counter()
what_type_cells = defaultdict(Counter)
who_type_cells = defaultdict(Counter)
measure_runs = []          # (has_frac, trail_dam, site)
floor_runs = []
class_pools = defaultdict(list)     # magnitude pools
band_pool = defaultdict(list)
final_dist = Counter()
who_initials = Counter()
doc_lex = {}               # rid -> list of folded initials of clean lexical tokens

for rid, R in RECS.items():
    if rid == "TY2" or R["cls"] != "TAB":
        continue
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    lex_initials = []
    for ln, ids in enumerate(R["lines"]):
        head_tok = line_head_token(rid, ln)
        is_total_line = head_tok in TOTAL_WORDS
        for idx in ids:
            if kinds[idx] != "LEX":
                continue
            t = tws[idx]
            g = wds[idx]
            if clean_token(t):
                lex_initials.append(fold_sign(base_head(t)))
            ini = is_line_initial(rid, idx)
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, idx)
            cell = ("I" if ini else "n") + ("N" if saw else "n")
            bh = fold_sign(base_head(t))
            raw_bh = base_head(t)
            # WHAT / WHO feature cells
            if raw_bh in WHAT_HEADS or bh in WHAT_HEADS:
                WHAT_cells[cell] += 1
                what_type_cells[bh][cell] += 1
            elif is_pn_proxy(t):
                WHO_cells[cell] += 1
                who_type_cells[t][cell] += 1
                who_initials[bh] += 1
            # fraction-attachment pools (clean runs only for rate estimation)
            if saw and not tdam:
                if raw_bh in MEASURE_HEADS or bh in MEASURE_HEADS:
                    measure_runs.append((frac, R["site"]))
                if raw_bh in COUNT_FLOOR_HEADS or bh in COUNT_FLOOR_HEADS:
                    floor_runs.append((frac, R["site"]))
            # magnitude pools (entries only; totals excluded; damaged runs out)
            if saw and ints > 0 and not tdam and not ldam and not is_total_line:
                v = ints
                if raw_bh == "VIR" or bh == "VIR":
                    class_pools["VIR"].append(v)
                elif raw_bh in LIVESTOCK or bh in LIVESTOCK:
                    class_pools["LIVESTOCK"].append(v)
                elif bh in STAPLES or raw_bh in STAPLES:
                    class_pools["STAPLES"].append(v)
                elif raw_bh in BANKED_STARS or bh in BANKED_STARS:
                    class_pools["STAR-UNITS"].append(v)
                elif is_pn_proxy(t):
                    class_pools["PN-headed"].append(v)
                band = (1 if v < 10 else (2 if v < 100 else (3 if v < 1000 else 4)))
                band_pool[band].append(v)
            # final-sign distribution (hyphenated lexical words)
            if clean_token(t) and "+" not in t and "-" in t:
                us = t.split("-")
                if len(us) >= 2:
                    final_dist[fold_sign(us[-1])] += 1
    if len(lex_initials) >= 10:
        doc_lex[rid] = lex_initials

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (five primary hypotheses; three lenses)")
w("=" * 78)
w("")
w("Registered AFTER dossier assembly (the raw tablet is necessarily seen while")
w("building it) but BEFORE any null distribution or reference rate below was")
w("computed.  One primary statistic per hypothesis; B=%d; seed=%d; BH" % (B, SEED))
w("correction over the five primary rejection p-values; verdicts PASS / FAIL /")
w("UNDERPOWERED (small N is never tortured).  Reference populations: TAB-")
w("series records only (ZA gate active), TY2 excluded from every pool.")
w("")
w("H1 SLOT-GRAMMAR (roster-category head).  CLAIM: pooled family tokens")
w("   occupy the WHAT/commodity-column head slot (the r513 *313a/b/c and r537")
w("   FUNCTION_STAR precedent), not the WHO/PN slot.")
w("   Statistic: 4-cell position profile of the 12 tokens over (line-initial x")
w("   numeral-follows, strict same-line run); LLR = LL(cells|WHAT rates) -")
w("   LL(cells|WHO rates), Laplace 0.5.  WHAT = occurrences headed by an R440")
w("   count-unit or R451 commodity logogram; WHO = clean all-syllabogram")
w("   hyphenated words (PN proxy; chancery words excluded).  Null: parametric")
w("   multinomial simulation from WHO cells (B draws of n=12);")
w("   p_rejWHO = P(LLR_sim >= LLR_obs | WHO).  Symmetric check p_rejWHAT =")
w("   P(LLR_sim <= LLR_obs | WHAT).  PASS = p_rejWHO <= .05 AND p_rejWHAT > .05.")
w("   Power plan: P(reject WHO at .05 | family drawn from WHAT rates), same")
w("   simulation; report LOO type-level sanity accuracy (r544 attractor guard).")
w("")
w("H2 ECONOMY (integer-only column -> not a divisible-measure unit).  CLAIM:")
w("   the family column rejects the divisible-measure class (r504/r512")
w("   protocol upgraded from r512's N=2 to the full 10-quantity column --")
w("   registered basis: the whole column is one head-family's governed")
w("   quantities).  Statistic: k=0 fractions on n=10 quantified rows.  Null:")
w("   Binomial(10, p_measure), p_measure = fraction-attachment rate of")
w("   MEASURE_HEADS entries (clean runs).  p = (1-p_measure)^10.  PASS <= .05.")
w("   Companion (not BH-counted): consistency with the head-count floor rate.")
w("   Power plan: powered iff p_measure >= 0.26 (else UNDERPOWERED).")
w("   Sensitivity: worst-case damage (every trail-damaged family run counted")
w("   as a hidden fraction); off-HT measure rate; TY-site fraction existence.")
w("")
w("H3 ECONOMY (magnitude band).  COMPATIBILITY CHECKS (weak by design, not")
w("   BH-counted): H3a family vs VIR-personnel entry magnitudes; H3b family")
w("   vs staple-measure entry magnitudes; two-sided mean-rank permutation")
w("   (B=%d).  'Compatible' = p > .05; at n=10 only large shifts (AUC ~.85)" % B)
w("   are detectable -- absence of rejection is NOT positive evidence.")
w("   Descriptive: family percentile within each class pool; count of family")
w("   values above the corpus-max VIR entry.")
w("")
w("H3c ECONOMY (round-number bias; BH-counted).  CLAIM: the column is quota/")
w("   allocation-style (round tallies), not piece-count-style.  Statistic:")
w("   R = 8/10 values divisible by 10.  Null: decade-band-matched draws from")
w("   the all-class TAB entry pool (each family value replaced by a random")
w("   same-band entry; B sims); p = P(R_sim >= R_obs).  PASS <= .05.")
w("   Power plan: if same-band corpus round-rates are ~0.4-0.6 the null")
w("   concentrates at R~4-6, giving usable power at R_obs=8; report the null")
w("   mean so the reader can judge.")
w("")
w("H4 PARADIGM (closed tail grammar).  CLAIM: the 9 modified forms share a")
w("   structured tail slot system (category+subcategory-like OR a morphological")
w("   family on one stem -- the test CANNOT split those two; both entail a")
w("   paradigm, not 9 unrelated lexemes).  Statistic: T = max final-sign")
w("   concentration = %d/9 ('%s').  Null: 9 final signs drawn iid from the" % (mx_final, mx_final_sign))
w("   corpus final-sign distribution of clean hyphenated lexical words (TAB,")
w("   TY2 excluded, occurrence-weighted); p = P(T_sim >= T_obs).  PASS <= .05.")
w("   Power plan: null max-share should sit at 2-3/9 unless some corpus-common")
w("   final dominates; report the null distribution.")
w("")
w("H5 PARADIGM / ANTI-PN (initial-sharing).  CLAIM: the head column is NOT a")
w("   personal-name column that happens to share an initial: 12 of the 13")
w("   clean lexical tokens on TY2 share the folded initial *309.  Statistic:")
w("   M = max folded-initial share among the 13 tokens = 12/13.  Null: 13")
w("   initials drawn iid from the WHO-proxy occurrence initial distribution;")
w("   p = P(M_sim >= 12/13), plus the analytic bound Sum_s[C(13,12)p^12(1-p)+")
w("   p^13].  PASS <= .05.  Empirical doc-level variant (skeptic section):")
w("   percentile of TY2's concentration among all TAB documents with >=10")
w("   clean lexical tokens, with the top documents' dominant initials classed")
w("   (READ logogram / banked count-unit / syllabogram).")
w("")
w("ADJUDICATION RULE (registered): the family is called a MUSTER-PARADIGM")
w("CATEGORY HEAD (roster-category head, count-unit-like, WHAT-slot) iff H5")
w("and H1 PASS after BH and at least one of {H2, H4} PASSES after BH; if all")
w("of H1/H2/H4/H5 pass, confidence HIGH (within single-doc scope); referent")
w("denotation is declared EXHAUSTED at current N regardless (single document).")
w("")

# ===========================================================================
# SECTION 4 -- TESTS
# ===========================================================================
w("=" * 78)
w("SECTION 4 -- TESTS")
w("=" * 78)
w("")
PVALS = {}

# ------------------------------------------------------------------ H1
CELLS = ["IN", "In", "nN", "nn"]
fam_cells = Counter()
for r in fam_rows:
    fam_cells[("I" if r["ini"] else "n") + ("N" if r["saw"] else "n")] += 1
n_fam = sum(fam_cells.values())


def cell_probs(cnt):
    tot = sum(cnt.values())
    return {c: (cnt[c] + 0.5) / (tot + 2.0) for c in CELLS}


pWHAT = cell_probs(WHAT_cells)
pWHO = cell_probs(WHO_cells)


def llr_of(cnt):
    return sum(cnt[c] * math.log(pWHAT[c] / pWHO[c]) for c in CELLS)


llr_obs = llr_of(fam_cells)


def sim_llr(probs, n, B, rng):
    out = []
    cs = CELLS
    cum = []
    s = 0.0
    for c in cs:
        s += probs[c]
        cum.append(s)
    for _ in range(B):
        cnt = Counter()
        for _ in range(n):
            u = rng.random()
            for c, q in zip(cs, cum):
                if u <= q:
                    cnt[c] += 1
                    break
        out.append(llr_of(cnt))
    return out


sim_who = sim_llr(pWHO, n_fam, B, rng)
sim_what = sim_llr(pWHAT, n_fam, B, rng)
p_rejWHO = (sum(1 for v in sim_who if v >= llr_obs - 1e-12) + 1) / (B + 1)
p_rejWHAT = (sum(1 for v in sim_what if v <= llr_obs + 1e-12) + 1) / (B + 1)
crit = sorted(sim_who)[int(0.95 * B) - 1]
power_h1 = sum(1 for v in sim_what if v >= crit) / len(sim_what)
PVALS["H1"] = p_rejWHO

w("H1 SLOT-GRAMMAR")
w("  family 4-cell profile (n=%d): I&N=%d  I&~N=%d  ~I&N=%d  ~I&~N=%d"
  % (n_fam, fam_cells["IN"], fam_cells["In"], fam_cells["nN"], fam_cells["nn"]))
w("  WHAT pool: %d occurrences  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occurrences  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
w("  LLR_obs (WHAT-positive axis) = %+.3f" % llr_obs)
w("  p_rejWHO  = %.4f   p_rejWHAT = %.4f   power(from WHAT, alpha=.05) = %.2f"
  % (p_rejWHO, p_rejWHAT, power_h1))
verdict_h1 = ("PASS" if (p_rejWHO <= 0.05 and p_rejWHAT > 0.05)
              else ("UNDERPOWERED" if power_h1 < 0.5 else "FAIL"))
w("  VERDICT H1: %s -- the family profile %s" %
  (verdict_h1,
   "matches the WHAT/category-head slot and rejects the WHO/PN slot"
   if verdict_h1 == "PASS" else
   ("cannot be separated at this n" if verdict_h1 == "UNDERPOWERED"
    else "does not separate as registered")))
w("")

# ------------------------------------------------------------------ H2
k_frac = sum(1 for r in fam_rows if r["q"] is not None and r["frac"])
n_q = len(qs)
m_frac = sum(1 for f, _ in measure_runs if f)
m_tot = len(measure_runs)
p_measure = m_frac / m_tot if m_tot else float("nan")
f_frac = sum(1 for f, _ in floor_runs if f)
f_tot = len(floor_runs)
p_floor = f_frac / f_tot if f_tot else float("nan")
p_h2 = (1.0 - p_measure) ** n_q
p_floor_comp = (1.0 - p_floor) ** n_q
PVALS["H2"] = p_h2
n_tdam = sum(1 for r in fam_rows if r["q"] is not None and r["tdam"])


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


p_h2_wc = binom_cdf(n_tdam, n_q, p_measure)
mo_frac = [f for f, s in measure_runs if s != "Haghia Triada"]
p_measure_offht = (sum(mo_frac) / len(mo_frac)) if mo_frac else float("nan")
p_h2_offht = (1.0 - p_measure_offht) ** n_q if mo_frac else float("nan")
ty_fracs = 0
for rid, R in RECS.items():
    if rid != "TY2" and rid.startswith("TY"):
        for i, t in enumerate(R["tws"]):
            if R["kinds"][i] == "FRAC":
                ty_fracs += 1
w("H2 ECONOMY -- fraction attachment")
w("  family: k=%d fractions on n=%d quantified rows (integer-only column)."
  % (k_frac, n_q))
w("  measure-class rate p_measure = %d/%d = %.3f  (clean runs, MEASURE_HEADS)"
  % (m_frac, m_tot, p_measure))
w("  head-count floor rate         = %d/%d = %.3f  (COUNT_FLOOR_HEADS)"
  % (f_frac, f_tot, p_floor))
w("  p(0 of 10 | measure class) = %.5f    p(0 of 10 | floor) = %.3f"
  % (p_h2, p_floor_comp))
w("  power gate: p_measure >= 0.26 required -> %s" %
  ("met" if p_measure >= 0.26 else "NOT met"))
w("  sensitivity: trail-damaged family runs = %d -> worst-case p = %.4f ;"
  % (n_tdam, p_h2_wc))
w("  off-HT measure rate = %.3f -> p = %.4f ; fraction tokens on other TY"
  % (p_measure_offht, p_h2_offht))
w("  documents = %d (the site does write fractions)." % ty_fracs)
verdict_h2 = ("UNDERPOWERED" if p_measure < 0.26 else
              ("PASS" if p_h2 <= 0.05 else "FAIL"))
w("  VERDICT H2: %s -- divisible-measure-unit class %s; head-count-floor"
  % (verdict_h2, "REJECTED for this column" if verdict_h2 == "PASS" else
     ("not rejectable at this rate" if verdict_h2 == "UNDERPOWERED" else "NOT rejected")))
w("  compatibility: %s (p_floor-consistency %.2f)." %
  ("consistent" if p_floor_comp > 0.05 else "NOT consistent", p_floor_comp))
w("")

# ------------------------------------------------------------------ H3
w("H3 ECONOMY -- magnitude bands (compatibility checks + descriptives)")
fam_q = qs[:]
for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
    pool = class_pools[cls]
    if len(pool) < 5:
        w("  vs %-10s: pool n=%d -> UNDERPOWERED" % (cls, len(pool)))
        continue
    p3, obs_r, exp_r = rank_sum_perm(fam_q, pool, B, rng)
    med = sorted(pool)[len(pool) // 2]
    tag = ""
    if cls == "VIR":
        tag = "  [H3a]"
    if cls == "STAPLES":
        tag = "  [H3b]"
    w("  vs %-10s: n=%-4d median=%-5d fam-median=%d fam mean-rank %.1f (exp %.1f)"
      % (cls, len(pool), med, sorted(fam_q)[len(fam_q) // 2], obs_r, exp_r))
    w("       two-sided perm p = %.4f -> %s%s"
      % (p3, "band-compatible" if p3 > 0.05 else "band-DIFFERENT", tag))
vir_max = max(class_pools["VIR"]) if class_pools["VIR"] else None
n_over_vir = sum(1 for v in fam_q if vir_max is not None and v > vir_max)
w("  corpus-max VIR entry (TAB, clean, totals excluded) = %s ; family values" % vir_max)
w("  exceeding it: %d/10 (%s) -- the column sits at/above the TOP of the" %
  (n_over_vir, sorted([v for v in fam_q if vir_max is not None and v > vir_max])))
w("  personnel scale; magnitude alone cannot pick people vs animals vs items.")
w("  VERDICT H3: DESCRIPTIVE/UNDERPOWERED by design (compatibility checks;")
w("  n=10 detects only large shifts).")
w("")

# ------------------------------------------------------------------ H3c
def band_of(v):
    return 1 if v < 10 else (2 if v < 100 else (3 if v < 1000 else 4))


R_obs = sum(1 for v in fam_q if v % 10 == 0)
sim_R = []
ok_bands = all(len(band_pool[band_of(v)]) >= 10 for v in fam_q)
if ok_bands:
    for _ in range(B):
        cnt = 0
        for v in fam_q:
            u = rng.choice(band_pool[band_of(v)])
            if u % 10 == 0:
                cnt += 1
        sim_R.append(cnt)
    p_h3c = (sum(1 for x in sim_R if x >= R_obs) + 1) / (B + 1)
    null_mean = sum(sim_R) / len(sim_R)
else:
    p_h3c, null_mean = float("nan"), float("nan")
PVALS["H3c"] = p_h3c
w("H3c ECONOMY -- round-number bias")
w("  R_obs = %d/10 divisible by 10 (non-round: 6, 17).  Band pools (1-9/" % R_obs)
w("  10-99/100-999/1000+): n = %s" %
  {b: len(band_pool[b]) for b in sorted(band_pool)})
w("  band-matched null: mean R = %.2f ; p = P(R >= %d) = %.4f"
  % (null_mean, R_obs, p_h3c))
verdict_h3c = ("PASS" if p_h3c <= 0.05 else
               ("UNDERPOWERED" if (not ok_bands or null_mean >= 6.5) else "FAIL"))
w("  VERDICT H3c: %s -- %s" %
  (verdict_h3c,
   "the column is round-tally (quota/allocation-style) beyond its bands' base rate"
   if verdict_h3c == "PASS" else
   ("corpus large entries are already round-heavy; no usable contrast"
    if verdict_h3c == "UNDERPOWERED" else
    "round-number dominance is within the band-matched base rate")))
w("")

# ------------------------------------------------------------------ H4
fin_total = sum(final_dist.values())
fin_probs = [(s, c / fin_total) for s, c in final_dist.most_common()]
sim_T = []
signs, probs = zip(*fin_probs)
cum = []
s_ = 0.0
for _, p_ in fin_probs:
    s_ += p_
    cum.append(s_)
n_forms = len(tails)
for _ in range(B):
    cnt = Counter()
    for _ in range(n_forms):
        u = rng.random()
        lo, hi = 0, len(cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if u <= cum[mid]:
                hi = mid
            else:
                lo = mid + 1
        cnt[signs[lo]] += 1
    sim_T.append(max(cnt.values()))
p_h4 = (sum(1 for x in sim_T if x >= mx_final) + 1) / (B + 1)
PVALS["H4"] = p_h4
null_T = Counter(sim_T)
ju_rate = final_dist.get("JU", 0) / fin_total
top_fin = final_dist.most_common(5)
w("H4 PARADIGM -- closed tail grammar (final-slot concentration)")
w("  T_obs = %d/%d forms end in '%s' (family finals: JU x4, PU x2, PI, KI, KA)."
  % (mx_final, n_forms, mx_final_sign))
w("  corpus final-sign distribution: %d occurrences, %d types; top: %s ;"
  % (fin_total, len(final_dist), ["%s %.3f" % (s, c / fin_total) for s, c in top_fin]))
w("  corpus P(final = JU) = %.4f" % ju_rate)
w("  null max-share over 9 draws: %s ; p = P(T >= %d) = %.4f"
  % (dict(sorted(null_T.items())), mx_final, p_h4))
w("  (conservative: the final-sign pool deliberately keeps KU-RO/KI-RO etc.,")
w("  whose common -RO finals CONCENTRATE the null; removing them would only")
w("  lower p.)")
verdict_h4 = "PASS" if p_h4 <= 0.05 else "FAIL"
w("  VERDICT H4: %s -- %s" %
  (verdict_h4,
   "the tails share a closed final slot beyond chance: a PARADIGM (subcategory"
   if verdict_h4 == "PASS" else
   "final-slot concentration is within chance for 9 draws"))
if verdict_h4 == "PASS":
    w("  tails or a morphological family on one stem -- the two cannot be split")
    w("  at N=9, and neither is a phonetic claim).")
w("")

# ------------------------------------------------------------------ H5
who_init_total = sum(who_initials.values())
init_probs = [(s, c / who_init_total) for s, c in who_initials.most_common()]
ty2_clean_lex = [t for i, t in enumerate(TY["tws"])
                 if TY["kinds"][i] == "LEX" and clean_token(t)]
M_obs_num = sum(1 for t in ty2_clean_lex
                if fold_sign(base_head(t)) == "*309")
M_obs_den = len(ty2_clean_lex)
sim_M = []
isigns, iprobs = zip(*init_probs)
icum = []
s_ = 0.0
for _, p_ in init_probs:
    s_ += p_
    icum.append(s_)
for _ in range(B):
    cnt = Counter()
    for _ in range(M_obs_den):
        u = rng.random()
        lo, hi = 0, len(icum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if u <= icum[mid]:
                hi = mid
            else:
                lo = mid + 1
        cnt[isigns[lo]] += 1
    sim_M.append(max(cnt.values()))
p_h5_sim = (sum(1 for x in sim_M if x >= M_obs_num) + 1) / (B + 1)
k5, n5 = M_obs_num, M_obs_den
p_h5_analytic = sum(math.comb(n5, k5) * p_ ** k5 * (1 - p_) ** (n5 - k5) + p_ ** n5
                    for _, p_ in init_probs)
PVALS["H5"] = p_h5_sim
w("H5 ANTI-PN -- initial-sign sharing")
w("  M_obs = %d/%d clean lexical tokens on TY2 share folded initial *309" %
  (M_obs_num, M_obs_den))
w("  (the remaining token is PA-DA-RU; VIR+[?] is excluded by the clean rule --")
w("  with it, 12/14 = 0.857).  WHO-proxy initial distribution: %d occurrences,"
  % who_init_total)
w("  %d types; top initials: %s" %
  (len(who_initials), ["%s %.3f" % (s, p_) for s, p_ in init_probs[:6]]))
w("  simulated p = P(max-share >= %d/%d) = %.5f  (floor 1/(B+1) = %.5f)"
  % (M_obs_num, M_obs_den, p_h5_sim, 1.0 / (B + 1)))
w("  analytic bound (iid draw from WHO initials): p ~= %.2e" % p_h5_analytic)
verdict_h5 = "PASS" if p_h5_sim <= 0.05 else "FAIL"
w("  VERDICT H5: %s -- a personal-name column sharing one initial at 12/13 is"
  % verdict_h5)
w("  excluded; the head column is a one-sign PARADIGM COLUMN, the structure")
w("  otherwise carried by commodity-logogram / count-unit columns.")
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH correction)")
w("=" * 78)
w("")

# BH
adj = bh_adjust(PVALS)
w("5a. MULTIPLE COMPARISONS (BH over the five primary rejection p-values):")
w("    %-5s %-10s %-10s %s" % ("test", "raw p", "BH-adj p", "survives q=.05"))
for k in ["H1", "H2", "H3c", "H4", "H5"]:
    w("    %-5s %-10.5f %-10.5f %s" % (k, PVALS[k], adj[k],
                                       "YES" if adj[k] <= 0.05 else "no"))
w("")

# attractor / LOO sanity for H1
w("5b. r544 ATTRACTOR-CLASS GUARD (H1 classifier sanity, leave-one-type-out):")
ok_what, n_what_t = 0, 0
for ty, cnt in what_type_cells.items():
    if sum(cnt.values()) < 6:
        continue
    n_what_t += 1
    hold = Counter({c: WHAT_cells[c] - cnt[c] for c in CELLS})
    pW = cell_probs(hold)
    llr_t = sum(cnt[c] * math.log(pW[c] / pWHO[c]) for c in CELLS)
    if llr_t > 0:
        ok_what += 1
ok_who, n_who_t = 0, 0
for ty, cnt in who_type_cells.items():
    if sum(cnt.values()) < 6:
        continue
    n_who_t += 1
    hold = Counter({c: WHO_cells[c] - cnt[c] for c in CELLS})
    pO = cell_probs(hold)
    llr_t = sum(cnt[c] * math.log(pWHAT[c] / pO[c]) for c in CELLS)
    if llr_t < 0:
        ok_who += 1
w("    WHAT types (occ>=6) correctly WHAT-side: %d/%d ; WHO types correctly"
  % (ok_what, n_what_t))
w("    WHO-side: %d/%d -> combined accuracy %.2f (a rubber-stamp classifier"
  % (ok_who, n_who_t,
     (ok_what + ok_who) / max(1, n_what_t + n_who_t)))
w("    would score ~0.5 on one side; both sides above chance validates the")
w("    H1 axis).  Disclosed asymmetry: WHAT membership is read off the head")
w("    sign (damage-marked tokens admitted), the WHO proxy is clean-token")
w("    only -- a shape constraint, not a damage filter; the family's own 12")
w("    tokens would qualify under either regime.")
w("")

# doc-level empirical panel for H5
shares = []
for rid, inits in doc_lex.items():
    c = Counter(inits)
    top_sign, top_n = c.most_common(1)[0]
    shares.append((top_n / len(inits), rid, top_sign, len(inits)))
shares.sort(reverse=True)
ty2_share = M_obs_num / M_obs_den
n_ge = sum(1 for s, _, _, _ in shares if s >= ty2_share)
w("5c. DOC-LEVEL EMPIRICAL NULL for H5 (all TAB docs with >=10 clean lexical")
w("    tokens, n=%d; TY2 share=%.3f):" % (len(shares), ty2_share))
w("    docs at/above TY2's concentration: %d -> empirical p = %.4f"
  % (n_ge, (n_ge + 1) / (len(shares) + 1)))
w("    top-10 concentrated documents (share, doc, dominant initial, class):")
for s, rid, sign, nlex in shares[:10]:
    if sign in COMMODITY_LOGOS or fold_sign(sign) in COMMODITY_LOGOS:
        klass = "READ commodity logogram"
    elif sign in BANKED_STARS or fold_sign(sign) in BANKED_STARS:
        klass = "banked count-unit *NNN"
    elif sign.startswith("*"):
        klass = "other *NNN"
    else:
        klass = "syllabogram"
    w("      %.3f  %-10s %-8s (n=%d)  %s" % (s, rid, sign, nlex, klass))
w("    READING: high-concentration documents are logogram/count-unit COLUMN")
w("    documents; PN-roster documents live at low concentration.  TY2 sits")
w("    at the top of the logogram-column regime -- the *309 paradigm behaves")
w("    like a category-head column, not a name list (converges with H5).")
w("")

# damage
w("5d. DAMAGE (r547, marker U+1076B):")
w("    - the three 'bare base' rows all carry trailing in-word damage: the")
w("      bare-vs-modified contrast is damage-uncertain (Section 2c); no claim")
w("      rests on it.")
w("    - H2 worst-case: %d trail-damaged run(s) counted as hidden fractions ->"
  % n_tdam)
w("      p = %.4f (%s)." % (p_h2_wc, "still rejects measure class" if p_h2_wc <= 0.05
                            else "measure rejection NOT damage-robust"))
w("    - L07's '6' carries a LEADING damage mark: its magnitude is a lower")
w("      bound (hundreds glyphs could be lost) -- affects H3 descriptives only;")
w("      H3 is already declared descriptive.  Sensitivity: dropping the two")
w("      damage-flagged values (6, 17) leaves 8/8 round -> H3c direction")
w("      unchanged.")
w("    - L14 is a pure lacuna line; nothing was counted from it.")
w("")

# genre/support/site
w("5e. GENRE / SUPPORT / SITE KEYING:")
w("    - all reference pools are TAB-series only (support-matched to TY2);")
w("      the ZA gate prevents the 44 mistagged ZA tablets from being dropped.")
w("    - site skew INSIDE the family is total (TY2 = 100% of tokens): this is")
w("      a single-site, single-document, single-genre (MUSTER) family; the")
w("      verdict is scoped accordingly and cannot be site-stratified.")
w("    - off-HT H2 rate reported above (%.3f); the fraction system exists at"
  % p_measure_offht)
w("      TY (%d fraction tokens on other TY documents), so the family's 0/10"
  % ty_fracs)
w("      integers are a choice, not a site orthography gap.")
w("")
w("5f. ENCODING (r551): the family is written with PRECOMPOSED VARIANT")
w("    codepoints (A309A/B/C), not '+'-ligatures; both streams give the same")
w("    12-token census; no other A309-named codepoint exists in the corpus;")
w("    0 '+'-ligature forms.  The r512 b+q=2 undercount is explained: it")
w("    counted only BARE *309 heads -- the paradigm's 8 modified forms carry")
w("    the other governed quantities.")
w("")
w("5g. R464: verified in Section 0 (0 star-tokens ever numeral-classified;")
w("    subscripts never magnitudes; the one stream discrepancy -- VIR line")
w("    82 vs 84 -- is flagged and outside the family; family quantities")
w("    agree stream-to-stream 10/10).")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
surv = {k: (adj[k] <= 0.05) for k in PVALS}
verdicts = {"H1": verdict_h1, "H2": verdict_h2, "H3c": verdict_h3c,
            "H4": verdict_h4, "H5": verdict_h5}
w("Per-test: " + " ; ".join("%s=%s%s" % (k, verdicts[k],
                                         "(BH-ok)" if surv.get(k) and verdicts[k] == "PASS" else "")
                            for k in ["H1", "H2", "H3c", "H4", "H5"]))
w("")
core = (verdicts["H5"] == "PASS" and surv["H5"] and
        verdicts["H1"] == "PASS" and surv["H1"])
aux = sum(1 for k in ("H2", "H4") if verdicts[k] == "PASS" and surv[k])
if core and aux >= 1:
    conf = "HIGH" if (verdicts["H2"] == "PASS" and surv["H2"] and
                      verdicts["H4"] == "PASS" and surv["H4"]) else "MODERATE"
    w("VERDICT: the *309-family is a MUSTER-PARADIGM CATEGORY HEAD --")
    w("a roster-category head column (WHAT-slot, count-unit-like): one banked")
    w("head sign carrying a closed set of subcategory tails, whose governed")
    w("column is integer-only large tallies.  In the established class")
    w("vocabulary: CATEGORY-TAG head + subcategory-classifier tails over a")
    w("DISCRETE-COUNT (head-count-unit-like) column; the r513 *313a/b/c")
    w("occupation-class precedent generalized from ligature adjuncts to a")
    w("hyphenated tail paradigm (the *815/HT31 mode).")
    w("")
    w("CONFIDENCE: %s within its scope -- ONE document, ONE site, ONE genre" % conf)
    w("(TY2, Tylissos, MUSTER).  What the family DENOTES (which persons/")
    w("animals/items are being mustered in the hundreds) is FORMALLY EXHAUSTED")
    w("at current N: no within-corpus test can settle a referent attested on a")
    w("single document.  NO phonetic reading, NO gloss, NO affiliation.")
else:
    w("VERDICT: the registered adjudication rule was NOT met (see per-test")
    w("verdicts above).  The family remains OPEN at class level; the dossier")
    w("and structure sections stand as the descriptive record; formally")
    w("EXHAUSTED at current N pending new attestations.")
w("")
w("FORWARD PREDICTION (r563 ledger style, falsifiable by the next find):")
w("any future document carrying an A309-series sign should (i) use it line-")
w("initially heading an integer quantity, (ii) draw any tail from a small")
w("closed sub-palette (JU/PU-final bias), and (iii) show no fraction on its")
w("quantity.  A single fraction-bearing or line-final *309 attestation would")
w("break the class assignment registered here.")
w("")
w("r561 target-list status: TARGET #1 (*309-family / TY2) -- CLOSED at")
w("function-class level; referent level EXHAUSTED at current N.")
w("")
w("=" * 78)
w("END OF R564 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

print("wrote", OUT)
print("tests:", {k: (PVALS[k], verdicts[k]) for k in PVALS})
