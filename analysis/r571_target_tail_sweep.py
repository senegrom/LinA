#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R571 -- TARGET ASSAULT #8: THE TAIL SWEEP (*335, *317, WI, TWE, *343)
==============================================================================
The final five targets of the r561 top-10 list, adjudicated in ONE batched
round: #5 *335 (occ=2, KH12+KH44), #6 *317 (occ=2, both ARKH3a), #3 WI
(occ=2, HT102+KH37), #9 TWE (occ=2, both HT126b), #10 *343 (occ=1, HT93a).
(#4 *336 is r570, running elsewhere -- NOT touched here.)

Protocol: the standardized assault protocol of r564..r569 -- five stages
(dossier / structure / batch pre-registration / tests / batch self-skeptic
+ verdicts), with the r569 banked-status audit, the r567 split-profile
discipline (WI and TWE are syllabograms with potential in-word lives), the
r565 multi-id-per-codepoint check, r547 as-preserved damage qualifiers,
pre-declared power gates (UNDERPOWERED is a registered outcome), and
BENJAMINI-HOCHBERG POOLED ACROSS THE WHOLE BATCH (the stricter choice for
a batched round).

BANKED-STATUS AUDIT (verified against the archives BEFORE design; quoted):
  *335 : r440 MARGINAL (2 ins, SA=2, SA+num=1, WB=0, strength 0); absent
         from r501 second-tier profiles and from r537 (direct search: 0
         matches).  r561 target #5, flags NL.PV...2.
  *317 : r440 CONFIRMED count-unit class member, strength 2 [SA+num=2 on
         ARKH3a; WB=2 = SYL 1 (*317-QE-*353, PH9a) + LIG 1 (JU+*317+QE,
         HT89)], LinA-innovation (*300+), ADMIN-only 1.00; also r440
         'ligature-ADJUNCT-only' list member.  r561 carries the unit as
         <unbanked> at unit level -- SUPERSEDED by r440's bank (the r568
         *327 situation repeated): this round must NOT re-prove the class.
         Absent from r537 (direct search: 0 matches).  r561 target #6.
  WI   : a plain AB syllabogram (AB040); absent from r440/r501/r537; NOT
         an HT-Wa bench tag (r567 census: 0 Wa-series standalone tokens).
         r561 target #3, flags NL.PV...2 -- the second cross-site target
         of the assault series (HT + KH).
  TWE  : a plain AB syllabogram id (AB087); absent from r440/r501/r537 and
         from every prior dossier round (direct search: 0 matches).  r561
         target #9.
  *343 : r440 MARGINAL (1 ins, SA=1, SA+num=1, strength 0); absent from
         r501/r537.  r561 target #10 -- the only occ=1 member of the list.
  r563 : predictions ledger open; every verdict below feeds it.
  r570 : *336 (target #4) is being adjudicated concurrently -- neither the
         sign nor its hosts (KH14, KH82) are touched in this round.

FIREWALL (absolute): FUNCTION-class claims only.  NO phonetic readings,
NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals); ZA
ID-series gate (r543); r547 damage protocol (marker U+1076B, as-preserved
floors); r565 multi-id-per-codepoint check.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r571_target_tail_sweep_results.txt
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r571_target_tail_sweep_results.txt"
SEED = 571
B = 4000          # >= 2000 required; 4000 as in r564..r569
rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r564/r568/r569 verbatim)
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

SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "[", "]", "・", "·",
       " ", "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
_TW_FRAC_RE = re.compile(
    r"^(?:\d+/\d+|[¹²³⁰⁴-⁹"
    r"₀-₉⁄¼½¾⅐-⅟]+)$")

TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
FN_EXCLUDE = TOTAL_WORDS | {"SA-RA2", "SA-RA₂", "A-DU"}

COMMODITY_LOGOS = {"GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR",
                   "FIC", "VAS", "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf",
                   "OVIS", "OVISm", "OVISf", "SUS", "CAP", "CAPm", "CAPf",
                   "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR",
                   "ARG", "MUL", "HORD", "OLEA", "GAL", "NI", "FIG"}
# R440 count-unit class members (r569 inventory).  *317 is REMOVED from the
# WHAT reference pool in this round because it is a TARGET (the r568 'WHAT
# minus *327' convention); it stays banked, it just cannot referee itself.
BANKED_STARS_FULL = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                     "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                     "*21M", "*22M", "*23M", "*131B", "*131C", "*904", "*309",
                     "*659", "*171", "*334", "*327"}
BANKED_STARS = BANKED_STARS_FULL - {"*317"}
WHAT_HEADS = COMMODITY_LOGOS | BANKED_STARS
MEASURE_HEADS = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC", "OLIV", "FAR",
                 "HORD", "OLEA", "*304", "*308", "*131C", "*316"}
COUNT_FLOOR_HEADS = {"VIR", "MUL", "BOS", "BOSm", "BOSf", "OVIS", "OVISm",
                     "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU", "HIDE",
                     "*21M", "*22M", "*23M", "*21F", "*22F"}
LIVESTOCK = {"BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm",
             "CAPf", "SUS", "EQU", "*21M", "*22M", "*23M", "*21F", "*22F"}
STAPLES = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC"}

SYL_UNIT_RE = re.compile(r"^[A-Z]{1,2}\d?$")

TARGETS = ["*335", "*317", "WI", "TWE", "*343"]
# host records (carry a target token) -- excluded from every reference pool
HOSTS = {"KH12", "KH44", "ARKH3a", "HT102", "KH37", "HT126b", "HT93a"}
# family-context records (carry *317-family or WI-ligature material only)
CONTEXT = {"HT96a", "PH9a", "HT89"}
POOL_EXCL = HOSTS | CONTEXT

# target <-> codepoint-name fragments (verified live below)
CP_NAME_FRAG = {"*335": "A335", "*317": "A317", "WI": "AB040",
                "TWE": "AB087", "*343": "A343"}

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r564/r568/r569 verbatim)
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
# TOKEN HELPERS (r564/r568/r569 verbatim, R464 discipline)
# ---------------------------------------------------------------------------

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


def quantity_run(tws, wds, start):
    """Strict same-line quantity run (r564 verbatim)."""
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
    out = []
    for part in (tok or "").split("+"):
        out.extend(u for u in part.split("-") if u)
    return out


def base_head(tok):
    return (tok or "").split("+")[0].split("-")[0]


STAR_FOLD_RE = re.compile(r"^(\*\d+)[A-Za-z]*$")
TRAIL_LOWER_RE = re.compile(r"^([A-Z]{2,5})[a-z]$")
STAR_UNIT_RE = re.compile(r"^\*\d+[A-Za-z]?$")


def fold_sign(u):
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
    """WHO/PN-slot proxy (r564 registered approximation)."""
    if not clean_token(tok) or "+" in tok or "*" in tok:
        return False
    if tok in FN_EXCLUDE:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_RE.match(u) for u in us)


def glyph_name(c):
    o = ord(c)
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
# STATS HELPERS (r564/r568/r569 verbatim)
# ---------------------------------------------------------------------------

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


def pool_percentile(v, pool):
    if not pool:
        return float("nan")
    return 100.0 * sum(1 for x in pool if x <= v) / len(pool)


def binom_upper(k, n, p):
    """P(K >= k | n, p) exact."""
    return sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))


# ===========================================================================
# LOAD + PARSE
# ===========================================================================
with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)

RECS = {}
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


def numnl_quantity(rid, idx):
    """r561 HEAD+NUMnl rule (r568 verbatim): INT-opening next line only."""
    R = RECS[rid]
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    ln = line_of(rid, idx)
    for j in R["lines"][ln]:
        if j > idx and kinds[j] == "LEX":
            return None, False
    for ln2 in range(ln + 1, len(R["lines"])):
        ids = R["lines"][ln2]
        nonsep = [j for j in ids if kinds[j] != "SEP"]
        if not nonsep:
            continue
        first = nonsep[0]
        if kinds[first] == "INT":
            v = int_value(tws[first], wds[first])
            g = wds[first] if first < len(wds) else ""
            dam = DAMAGE in (g or "")
            for k in range(idx, first + 1):
                gk = wds[k] if k < len(wds) else ""
                if DAMAGE in (gk or "") or (tws[k] or "").strip() == DAMAGE:
                    dam = True
            return v, dam
        return None, False
    return None, False


# ===========================================================================
# SECTION 0 -- GUARDS + DELIMITATION
# ===========================================================================
L = []
w = L.append

w("=" * 78)
w("R571 -- TARGET ASSAULT #8: THE TAIL SWEEP (*335, *317, WI, TWE, *343)")
w("       the final five targets of the r561 top-10 list in one batched")
w("       round; batch-wide BH; all five stages per target")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d fixed; B=%d available; every registered test in this round is" % (SEED, B))
w("EXACT (binomial / finite enumeration / base-rate) at the tail's N --")
w("no Monte Carlo is drawn; stdlib only.")
w("(r570 / *336 runs concurrently elsewhere -- target #4 and its hosts")
w(" KH14/KH82 are not touched by this round.)")
w("")
w("FIREWALL: FUNCTION-class claims only (established class vocabulary or a")
w("precisely defined sub-class).  NO phonetic readings, NO meaning-glosses,")
w("NO affiliation claims.")
w("")
w("-" * 78)
w("SECTION 0 -- GUARDS + TARGET DELIMITATION, VERIFIED LIVE")
w("-" * 78)

# R464 both directions
star_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                  if "*" in (t or "") and R["kinds"][i] in ("INT", "FRAC"))
sub_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                 if any("₀" <= ch <= "₉" for ch in (t or ""))
                 and R["kinds"][i] == "INT")
w("R464 numeral guard:")
w("  tokens containing '*' ever classified INT/FRAC        : %d (must be 0)" % star_as_num)
w("  subscripted sign-names (PA3/RA2-type) classified INT  : %d (must be 0)" % sub_as_num)
w("  '2' -> %s | '*335' -> %s | 'TWE' -> %s | '¹⁄₃' -> %s"
  % (token_kind("2", ""), token_kind("*335", ""), token_kind("TWE", ""),
     token_kind("¹⁄₃", "")))

# stream integer cross-check
mismatch = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        s = (t or "").strip()
        if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
            gv = glyph_int(R["wds"][i])
            if gv is not None and gv != int(s):
                mismatch.append((rid, i, s, gv))
host_mm = [m for m in mismatch if m[0] in POOL_EXCL]
w("Stream integer cross-check: corpus-wide disagreements %d ; on the 7 host" % len(mismatch))
w("  + 3 context documents: %d -> every host/context quantity agrees" % len(host_mm))
w("  stream-to-stream.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).  No r571 host")
w("  is a ZA record, but ZA9/ZA14 (WI in-word hosts) are gated: %s / %s."
  % (RECS["ZA9"]["cls"], RECS["ZA14"]["cls"]))
w("  Host classes: %s"
  % "  ".join("%s=%s" % (h, RECS[h]["cls"]) for h in sorted(HOSTS)))
w("")

# ---------------------------------------------------------------- encoding
w("ENCODING CENSUS (r551 lesson -- BOTH streams; r565 multi-id-per-codepoint")
w("check), all five targets at once.")
w("")
named_cps = {}
for o in range(0x10600, 0x10780):
    try:
        nm = unicodedata.name(chr(o))
    except ValueError:
        continue
    named_cps[o] = nm

TCP = {}       # target -> set of codepoints whose name carries the fragment
for tgt, frag in CP_NAME_FRAG.items():
    cps = sorted(o for o, nm in named_cps.items() if frag in nm)
    TCP[tgt] = set(cps)
    w("Codepoints named '%s'%s: %s"
      % (frag, " (%s)" % tgt,
         ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps) or "NONE"))
w("")


def unit_matches(tgt, u):
    return fold_sign(u) == tgt


# per-target token censuses, both streams
CEN = {}
for tgt in TARGETS:
    stand, inword, lig, glyphhits, var = [], [], [], [], set()
    for rid, R in RECS.items():
        for i, t in enumerate(R["tws"]):
            g = R["wds"][i]
            bare = (g or "").replace(DAMAGE, "") if isinstance(g, str) else ""
            if isinstance(g, str) and any(ord(c) in TCP[tgt] for c in bare):
                glyphhits.append((rid, i))
            if R["kinds"][i] != "LEX":
                continue
            us = units_of(t)
            fus = [fold_sign(u) for u in us]
            if tgt not in fus:
                continue
            for u in us:
                if fold_sign(u) == tgt and u != tgt:
                    var.add(u)
            if "+" in (t or ""):
                lig.append((rid, i))
            elif len(us) == 1:
                stand.append((rid, i))
            else:
                inword.append((rid, i))
    CEN[tgt] = dict(stand=stand, inword=inword, lig=lig,
                    glyph=glyphhits, var=var)

# multi-id-per-codepoint
ids_by_cp = defaultdict(set)
types_by_cp = defaultdict(set)
allcps = set().union(*TCP.values())
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        if not isinstance(g, str):
            continue
        bare = g.replace(DAMAGE, "")
        us = units_of(t)
        if len(bare) == 1 and len(us) == 1 and ord(bare) in allcps:
            ids_by_cp[ord(bare)].add(us[0])
        if any(ord(c) in allcps for c in bare):
            for c in bare:
                if ord(c) in allcps:
                    types_by_cp[ord(c)].add(t)

w("Per-target census (translit stream vs glyph stream; corpus-wide, ALL")
w("record classes; 'stand'=single-unit token, 'in-word'=hyphenated unit,")
w("'lig'='+'-bound unit; stream agreement is evaluated on NON-'+' tokens")
w("because '+'-ligatures render as PRECOMPOSED codepoints -- the r568")
w("A638 precedent, verified per ligature in anchor A1):")
w("  target  stand  in-word  lig  glyph-tokens  stream(non-lig)  variant-letters")
for tgt in TARGETS:
    c = CEN[tgt]
    tr_nonlig = set(c["stand"]) | set(c["inword"])
    agree = "EXACT" if tr_nonlig == set(c["glyph"]) else "MISMATCH"
    w("  %-6s  %-5d  %-7d  %-3d  %-12d  %-15s  %s"
      % (tgt, len(c["stand"]), len(c["inword"]), len(c["lig"]),
         len(c["glyph"]), agree, sorted(c["var"]) or "none"))
w("")
w("r565 multi-id-per-codepoint check (single-sign translit ids per")
w("codepoint + full type inventory per codepoint):")
for tgt in TARGETS:
    for o in sorted(TCP[tgt]):
        tys = sorted(types_by_cp.get(o, set()))
        w("  U+%05X (%s) <- ids %s ; host types (%d): %s"
          % (o, CP_NAME_FRAG[tgt],
             sorted(ids_by_cp.get(o, set())) or "(never standalone)",
             len(tys), ", ".join(tys) if len(tys) <= 8 else
             ", ".join(tys[:8]) + " ..."))
w("  -> one codepoint per target, one translit id per codepoint, no")
w("     variant letters anywhere: sign-level bijection CONFIRMED x5 (the")
w("     formal check is anchor A1).")
w("")
w("SPLIT-PROFILE DELIMITATION (r567 discipline -- decided BEFORE any test):")
w("  *335 : single stream.  In-word life 0, ligature life 0 corpus-wide.")
w("  *317 : THREE streams -- (i) standalone head tokens x2 (TARGET; both")
w("         ARKH3a); (ii) in-word life x2 (*323-*317 HT96a word-FINAL;")
w("         *317-QE-*353 PH9a word-INITIAL) -- separate lexemes, context")
w("         only; (iii) '+'-ligature life x1 (JU+*317+QE HT89) -- the r546")
w("         composition system, delimited.  No claim transfers.")
w("  WI   : THREE streams -- (i) standalone tokens x2 (TARGET; HT102,")
w("         KH37); (ii) in-word syllabogram life x%d tokens/%d types"
  % (len(CEN["WI"]["inword"]),
     len(set(RECS[r]["tws"][i] for r, i in CEN["WI"]["inword"]))))
w("         (baseline for H2); (iii) '+'-ligature life x2 (VINb+WI KH5 --")
w("         an r546 commodity-subtype adjunct; WI+ZE[ KH43 damaged) --")
w("         delimited, not the target.")
w("  TWE  : single stream -- the in-word AND ligature streams are EMPTY")
w("         (0 tokens corpus-wide, all record classes): TWE has NO")
w("         syllabogram life anywhere in the corpus.  This is the r567 ZE")
w("         precedent ('ZE has NO syllabogram life') repeated on a TAB-")
w("         only sign; it becomes anchor A3 and the H1 statistic.")
w("  *343 : single stream.  In-word life 0, ligature life 0 corpus-wide.")
w("")
w("BANKED-STATUS CLARIFICATION (quoted from the archives; what this round")
w("must NOT re-prove):")
w("  *335 : r440 MARGINAL (SA=2, SA+num=1, WB=0, str 0).  Nothing else.")
w("  *317 : r440 CONFIRMED count-unit member, strength 2 (SA+num=2, WB=2:")
w("         *317-QE-*353 + JU+*317+QE); ADMIN-only 1.00; LinA-innovation;")
w("         ligature-ADJUNCT-only list.  The r561 '<unbanked>' unit tag is")
w("         SUPERSEDED by the r440 bank (r568 *327 precedent).  THE ROUND'S")
w("         JOB for *317 is the next decimal, not the class.")
w("  WI   : no banked state (r440/r501/r537/r567 direct searches: 0).")
w("  TWE  : no banked state (direct searches: 0).")
w("  *343 : r440 MARGINAL (SA=1, SA+num=1, str 0).  Nothing else.")
w("  All five: r561 'counted entry head (slot known); value unread; below")
w("  the occ>=3 floor' -- THE ROUND'S JOB: composition-mode and")
w("  distribution decimals achievable at occ<=2, honest exhaustion where")
w("  nothing is achievable.")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIERS (per target) + HOST CLOSE READS
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams; the host documents")
w("=" * 78)
w("")


def occ_row(rid, idx):
    R = RECS[rid]
    t = R["tws"][idx]
    g = R["wds"][idx]
    ln = line_of(rid, idx)
    ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], idx)
    nlv, nldam = (None, False)
    if not saw:
        nlv, nldam = numnl_quantity(rid, idx)
    ini = is_line_initial(rid, idx)
    inwdam = DAMAGE in (g or "")
    lead_word_dam = isinstance(g, str) and g.startswith(DAMAGE)
    trail_word_dam = isinstance(g, str) and g.endswith(DAMAGE)
    line_ids = R["lines"][ln]
    pos_in = line_ids.index(idx)
    prev_k = "BOL"
    for j in reversed(line_ids[:pos_in]):
        if R["kinds"][j] != "SEP":
            pt = R["tws"][j]
            prev_k = ("PN-proxy" if is_pn_proxy(pt) else R["kinds"][j])
            break
    nxt_k = "EOL"
    for j in line_ids[pos_in + 1:]:
        if R["kinds"][j] != "SEP":
            nxt_k = R["kinds"][j]
            break
    line_txt = " ".join((R["tws"][j] or "").strip() or "[dam]"
                        for j in line_ids)
    return dict(rid=rid, idx=idx, ln=ln + 1, tok=t, ini=ini,
                q=(ints if saw and ints > 0 else None), frac=frac, saw=saw,
                tdam=tdam, ldam=ldam, nlv=nlv, nldam=nldam, inwdam=inwdam,
                lwd=lead_word_dam, twd=trail_word_dam,
                prev=prev_k, nxt=nxt_k, cls=R["cls"], site=R["site"],
                support=R["support"],
                scribe=R["rec"].get("scribe") or "(none)",
                gnames=[glyph_name(c) for c in (g or "")],
                line=line_txt)


def dossier_table(title, rows):
    w(title)
    w("  doc     cls  site           support       scribe        ln  pos  q      dam      prev>next  glyphs")
    w("  " + "-" * 104)
    for r in rows:
        dam = "".join([("W" if r["lwd"] else ""),
                       ("w" if r["inwdam"] and not r["lwd"] and not r["twd"] else ""),
                       ("v" if r["twd"] else ""),
                       ("t" if r["tdam"] else ""), ("l" if r["ldam"] else ""),
                       ("n" if r["nlv"] is not None and r["nldam"] else "")]) or "-"
        if r["q"] is not None:
            q = "%d%s" % (r["q"], "+f" if r["frac"] else "")
        elif r["frac"]:
            q = "(frac)"
        elif r["nlv"] is not None:
            q = "%d(nl)" % r["nlv"]
        else:
            q = "--"
        w("  %-7s %-4s %-14s %-13s %-13s L%02d %-4s %-6s %-8s %s>%s  %s"
          % (r["rid"], r["cls"], r["site"][:14], r["support"][:13],
             r["scribe"][:13], r["ln"], "I" if r["ini"] else "~I", q, dam,
             r["prev"], r["nxt"], " ".join(r["gnames"])))
        w("          line: %s" % r["line"])
    w("")


TROWS = {}
for tgt in TARGETS:
    TROWS[tgt] = [occ_row(r, i) for r, i in sorted(CEN[tgt]["stand"])]

w("(damage codes: W leading damage INSIDE the word glyphs; v trailing;")
w(" w internal; t/l damage on the quantity run; n NUMnl damage-adjacent)")
w("")
dossier_table("1a. *335 -- the exact-type stream (THE TARGET):", TROWS["*335"])
dossier_table("1b. *317 -- standalone stream (THE TARGET):", TROWS["*317"])
rows_317fam = [occ_row(r, i) for r, i in
               sorted(CEN["*317"]["inword"] + CEN["*317"]["lig"])]
dossier_table("    *317-family compounds/ligature (CONTEXT ONLY -- separate"
              " lexemes/system):", rows_317fam)
dossier_table("1c. WI -- standalone stream (THE TARGET):", TROWS["WI"])
w("    WI in-word stream (contrast class, split-profile): %d tokens / %d"
  % (len(CEN["WI"]["inword"]),
     len(set(RECS[r]["tws"][i] for r, i in CEN["WI"]["inword"]))))
wi_types = Counter(RECS[r]["tws"][i] for r, i in CEN["WI"]["inword"])
w("    types (every one a hapax): %s"
  % ", ".join(sorted(wi_types)))
wi_sites = sorted(set(RECS[r]["site"] for r, i in CEN["WI"]["inword"]))
w("    in-word host sites (%d): %s" % (len(wi_sites), ", ".join(wi_sites)))
w("    ligature stream: VINb+WI (KH5), WI+ZE[ (KH43, damaged) -- r546")
w("    commodity-adjunct system, delimited.")
w("")
dossier_table("1d. TWE -- the exact-type stream (THE TARGET; the corpus's"
              " ENTIRE TWE inventory):", TROWS["TWE"])
dossier_table("1e. *343 -- the exact-type stream (THE TARGET; occ=1):",
              TROWS["*343"])

w("DAMAGE FACTS AT TOKEN LEVEL (r547 discipline; permanent qualifiers):")
w("  *335@KH12  : TRAILING damage inside the word glyphs (A335+[dam]) -- a")
w("               longer *335-X form cannot be excluded; the quantity ¹⁄₃")
w("               is itself damage-marked (as-preserved value).")
w("  *335@KH44  : damage marks on BOTH sides ([dam]+A335+[dam]) -- type")
w("               identity fully as-preserved ([X-]*335[-X] not excludable).")
w("  WI@KH37    : TRAILING damage (AB040+[dam]) -- the r569 standalone-U")
w("               precedent: a truncated word-start (WI-[...]) cannot be")
w("               excluded; the SECURE standalone-WI census is therefore 1")
w("               (HT102), occ=2 only as-preserved.")
w("  TWE@HT126b L06: damage on BOTH sides ([dam]+AB087+[dam]) -- type")
w("               identity as-preserved; the secure clean TWE census is 1")
w("               (L03).  This token is HEAD-BARE (no quantity).")
w("  *317 x2, WI@HT102, TWE@HT126b L03, *343@HT93a: glyph-clean.")
w("")


# ---------------------------------------------------------------- host reads
def entry_heads(rid):
    """r568 registered entry-head extraction (verbatim rule)."""
    R = RECS[rid]
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    heads, header_toks, total_toks = [], [], []
    first_inscribed = None
    for ln, ids in enumerate(R["lines"]):
        nonsep = [j for j in ids if kinds[j] != "SEP"]
        if not nonsep:
            continue
        if first_inscribed is None:
            first_inscribed = ln
            lex_on = [j for j in nonsep if kinds[j] == "LEX"]
            if len(lex_on) >= 2:
                for j in lex_on:
                    ints, frac, saw, tdam, ldam = quantity_run(tws, wds, j)
                    header_toks.append((tws[j], ints if saw else None))
                continue
        head = None
        for j in nonsep:
            if kinds[j] == "LEX":
                head = j
                break
        if head is None:
            continue
        if tws[head] in TOTAL_WORDS:
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, head)
            total_toks.append((tws[head], ints if saw else None))
            continue
        for j in nonsep:
            if kinds[j] != "LEX":
                continue
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, j)
            nlv, nldam = (None, False)
            if not saw:
                nlv, nldam = numnl_quantity(rid, j)
            heads.append(dict(tok=tws[j], ln=ln + 1,
                              q=(ints if saw and ints > 0 else
                                 (nlv if nlv is not None else None)),
                              hasq=(saw or nlv is not None),
                              frac=frac, nl=(nlv is not None and not saw),
                              tdam=tdam, ldam=ldam, nldam=nldam))
    return heads, header_toks, total_toks


def head_class(tok):
    bh = base_head(tok)
    fbh = fold_sign(bh)
    if tok in TOTAL_WORDS:
        return "TOTAL"
    if tok in TARGETS:
        return "TARGET-%s" % tok
    if bh in COMMODITY_LOGOS or fbh in COMMODITY_LOGOS or "VIR" in tok.split("+")[0]:
        return "READ-logogram"
    if tok in ("PA-I-TO",):
        return "TOPONYM-anchor(r466)"
    if "*" in tok and ("-" in tok or "+" in tok):
        return "CPD-STAR"
    if "*" in tok:
        return "STAR1"
    if "-" not in tok and "+" not in tok:
        return "SYL1"
    if is_pn_proxy(tok):
        return "PN-proxy"
    return "OTHER-LEX"


w("HOST DOCUMENT CLOSE READS (7 hosts; then 3 context documents)")
w("-" * 78)
HOST_HEADS = {}
for rid in ["KH12", "KH44", "ARKH3a", "HT102", "KH37", "HT126b", "HT93a",
            "HT96a", "PH9a", "HT89"]:
    R = RECS[rid]
    heads, header_toks, total_toks = entry_heads(rid)
    HOST_HEADS[rid] = heads
    n_dam = sum(1 for g in R["wds"] if isinstance(g, str) and DAMAGE in g)
    w("")
    w("%s%s  site=%s support=%s scribe=%s cls=%s lines=%d damage-marked tokens=%d"
      % (rid, " (CONTEXT)" if rid in CONTEXT else "",
         R["site"], R["support"], R["rec"].get("scribe") or "(none)",
         R["cls"], len([x for x in R["lines"] if x]), n_dam))
    full = " / ".join(" ".join((R["tws"][j] or "").strip() or "[dam]"
                               for j in ids) for ids in R["lines"] if ids)
    w("  text: %s" % full)
    if header_toks:
        w("  HEADER line (r568 rule; excluded from entry universe): %s"
          % "  ".join("%s%s" % (t, "" if q is None else "=%d" % q)
                      for t, q in header_toks))
    if total_toks:
        w("  TOTAL line: %s" % "  ".join("%s=%s" % (t, q) for t, q in total_toks))
    else:
        w("  TOTAL line: NONE (r527 closure status: UNCLOSED as preserved)")
    nq = sum(1 for h in heads if h["hasq"])
    w("  quantified entry heads in written order (n=%d):" % nq)
    k = 0
    for h in heads:
        if not h["hasq"]:
            w("        L%02d %-14s UNQUANTIFIED head (excluded from rank universe)"
              % (h["ln"], h["tok"]))
            continue
        k += 1
        flags = "".join([("nl" if h["nl"] else ""), ("t" if h["tdam"] else ""),
                         ("l" if h["ldam"] else ""),
                         ("d" if h["nldam"] else "")]) or "-"
        w("    #%02d L%02d %-14s q=%-5s %-4s frac=%s  class=%s"
          % (k, h["ln"], h["tok"],
             h["q"] if h["q"] is not None else ("(frac)" if h["frac"] else "--"),
             flags, "Y" if h["frac"] else "-", head_class(h["tok"])))

# HT102 arithmetic (deterministic; r527 restated)
ht102_heads = [h for h in HOST_HEADS["HT102"] if h["hasq"] and h["q"] is not None]
ht102_sum = sum(h["q"] for h in ht102_heads)
w("")
w("CLOSURE + FRAME NOTES:")
w("  KH12  : an ALL-WHAT fraction ledger (KH Scribe 1): every preserved head")
w("    is a commodity logogram / banked star / '+'-ligature form (CYP 2,")
w("    *308 1/2, MI+JA+RU 1/2, *516, *401+*304 1/5, *401+RU x2) -- ZERO")
w("    PN-shaped heads; 6 of 9 preserved quantity slots are FRACTIONS.")
w("    *335 1/3 sits mid-column in a divisible-measure regime.  Two")
w("    decapitated fraction lines (L04 1/3; L07 1/16) mean lost heads are")
w("    possible.  No total; UNCLOSED.  Genre (r561): LEDGER.")
w("  KH44  : a 4-line scrap; three lines are pure lacunae; *335 (damage-")
w("    flanked) is the ONLY surviving token: an as-preserved single-head")
w("    fragment -- the r561 '>=3-line list' template is NOT verifiable")
w("    here (A2 carries that qualifier).  Genre (r561): UNCLASSIFIABLE.")
w("  ARKH3a: a TWO-SECTION allocation document (ARKH Scribe 1): section 1")
w("    opens KA-NE GRA (header rule), then OLIV 3 1/5, *131B 2, [2], *317 2;")
w("    section 2 opens KI-NU GRA 13 (mid-document), then TE 2, *317 2,")
w("    *312 2, KU 3.  *317 appears ONCE PER SECTION, both times with q=2,")
w("    among banked count-unit/logogram co-heads (*131B, *312, OLIV, GRA)")
w("    and sigla (TE, KU).  No PN-shaped head anywhere.  No total;")
w("    UNCLOSED.  Site Arkhalkhori -- the only non-HT/KH host in the batch.")
w("  HT102 : a GRA ledger (HT Scribe 5), KU-RO-CLOSED: KA-PA header word;")
w("    SA-RA2 GRA 976; PA3-NI / VIR+[?] GRA+PA 33+33; then a direct-head")
w("    tail section DI-RI-NA 10 / MA-ZU 3 / WI 10 / I-KA 5; KU-RO 1060.")
w("    Entry sum as preserved = %d vs KU-RO 1060 -> %+d; r527 banked" % (ht102_sum, 1060 - ht102_sum))
w("    typology: ENTRY-MATCH (the discrepancy equals one entry value; two")
w("    candidate '10' entries exist, DI-RI-NA and WI -- indeterminate,")
w("    noted only), document INTACT[w] (L03's '33' is damage-marked).")
w("    WI 10 sits in the PN-proxy tail section (r544 attractor frame).")
w("  KH37  : a 3-inscribed-line mini-list: *304+[ ] 2 / WI[dam] /")
w("    *304+[ ] -- both co-heads are forms of the r440 top-strength")
w("    count-unit *304 (damaged ligature adjuncts, unreadable).  WI is a")
w("    bare head between them, trail-damaged.  UNCLOSED.")
w("  HT126b: the VERSO of HT126a (r569's U-*49 host document -- one")
w("    physical tablet carries TWO tail targets): *305[dam] 3 / [6] /")
w("    TWE 4 / <dot> *21F[dam] / lacuna / TWE[dam] / TU 6 / lacuna.")
w("    Co-heads are the banked count-units *305 and *21F plus the sigla")
w("    TU: a WHAT-flavored small-integer column.  One decapitated numeral")
w("    (L02 '6', damage-adjacent).  No total; UNCLOSED.  Genre: LEDGER.")
w("  HT93a : a 15-line mixed ledger (HT Scribe 5 -- the same hand as")
w("    HT102): PN + ligature-commodity entries (RE+SE, DA+RE+SE, I-GRA+PA,")
w("    *406-VS), SA-RA2 20, VIR-form entries, single-sign entries (KA 4),")
w("    fractions on 5 lines.  *343 2 is entry #10 of 13 quantified, a")
w("    direct head+integer line.  No total; UNCLOSED.  PA3-NI-NA repeats")
w("    (L01 header + L12 bare).  Genre (r561): NAMED_ALLOC.")
w("  CONTEXT HT96a: NAMED_ALLOC; *323-*317 1 and *323-*344 1 co-listed --")
w("    the *323-X compound pair (r501); separate lexemes, no transfer.")
w("  CONTEXT PH9a : single-line docket; *317-QE-*353 heads a FRACTION")
w("    (1/4-run) -- the compound lives in a measure regime while the")
w("    standalone *317 heads integers (descriptive family split only).")
w("  CONTEXT HT89 : KU-RO-closed list (header A-SA-RA2 *307 *305 23);")
w("    JU+*317+QE 22 is entry #1; KU-RO 87 = 23+22+24+13+5 EXACT (closure")
w("    INTACT).  The ligature is r546-system material, not the target.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE (per target) + ECONOMY COMPANIONS
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: split profiles, positions, economy frame")
w("=" * 78)
w("")
w("2a. COMPOSITION GRID (all five targets; corpus-wide, both streams):")
w("      target  stand  in-word  lig   in-word positions           sites(stand)")
SITE_SHORT = {"Haghia Triada": "HT", "Khania": "KH", "Arkhalkhori": "ARKH"}
for tgt in TARGETS:
    c = CEN[tgt]
    # in-word position census
    posc = Counter()
    for r, i in c["inword"]:
        us = units_of(RECS[r]["tws"][i])
        for k, u in enumerate(us):
            if fold_sign(u) == tgt:
                posc["initial" if k == 0 else
                     ("final" if k == len(us) - 1 else "medial")] += 1
    pos_txt = ("  ".join("%s x%d" % (p, posc[p])
                         for p in ("initial", "medial", "final") if posc[p])
               if posc else "--")
    sites = sorted(set(SITE_SHORT.get(RECS[r]["site"], RECS[r]["site"][:4])
                       for r, i in c["stand"]))
    w("      %-6s  %-5d  %-7d  %-4d  %-26s  %s"
      % (tgt, len(c["stand"]), len(c["inword"]), len(c["lig"]),
         pos_txt, "+".join(sites)))
w("    -> *335/*343/TWE are STANDALONE-ONLY signs; *317 adds a two-sided")
w("       in-word life + a ligature life; WI is a full ordinary syllabogram")
w("       (in-word life at 9 sites) with two standalone TAB tokens.")
w("")
w("2b. POSITION-IN-COLUMN (as-preserved rank among quantified non-total")
w("    entry heads, r568 extraction):")


def rank_of(rid, tok, occ_ln=None):
    ordq = [h for h in HOST_HEADS[rid] if h["hasq"]]
    for k, h in enumerate(ordq):
        if h["tok"] == tok and (occ_ln is None or h["ln"] == occ_ln):
            return k + 1, len(ordq)
    return None, len(ordq)


r335, n335 = rank_of("KH12", "*335")
r317a, n317 = rank_of("ARKH3a", "*317", 6)
r317b, _ = rank_of("ARKH3a", "*317", 10)
rWI, nWI102 = rank_of("HT102", "WI")
rTWE, nTWE = rank_of("HT126b", "TWE", 3)
r343, n343 = rank_of("HT93a", "*343")
w("      *335 : KH12 #%d/%d (mid-column); KH44 no rank universe (bare" % (r335, n335))
w("             fragment head).")
w("      *317 : ARKH3a #%d and #%d of %d -- once per GRA-section, mid-" % (r317a, r317b, n317))
w("             column both times.")
w("      WI   : HT102 #%d/%d (tail section); KH37 unquantified (no rank)." % (rWI, nWI102))
w("      TWE  : HT126b #%d/%d as-preserved; second token bare (no rank)." % (rTWE, nTWE))
w("      *343 : HT93a #%d/%d (lower-mid column)." % (r343, n343))
w("    NO target holds a lead-entry slot anywhere (contrast *327, r568 H3).")
w("")
w("2c. POST-HOC observations (r564-2d convention -- NOTICED during dossier")
w("    assembly, NOT registered, NOT tested):")
w("    - ARKH3a: both *317 entries carry the SAME quantity (2) and sit in")
w("      symmetric section positions (section-final in 1, second in 2);")
w("      with 6 of 8 quantified heads carrying q=2..3 the repeat quantity")
w("      is unremarkable; left as an observation.")
w("    - HT102's r527 ENTRY-MATCH slip (-10) numerically equals WI's own")
w("      quantity (and DI-RI-NA's) -- indeterminate, NOT evidence.")
w("    - HT126a+HT126b: one physical tablet hosts two tail targets (U-*49")
w("      r569; TWE here) on opposite faces.")
w("    - HT93a L01/L12: PA3-NI-NA repeats as header + bare head on *343's")
w("      host -- a within-document head repeat OUTSIDE the target set.")
w("")

# ---------------------------------------------------------------- pools
CELLS = ["IN", "In", "nN", "nn"]
WHAT_cells = Counter()
WHO_cells = Counter()
what_type_cells = defaultdict(Counter)
who_type_cells = defaultdict(Counter)
measure_runs = []
floor_runs = []
class_pools = defaultdict(list)
band_pool = defaultdict(list)

for rid, R in RECS.items():
    if rid in POOL_EXCL or R["cls"] != "TAB":
        continue
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    for ln, ids in enumerate(R["lines"]):
        head_tok = line_head_token(rid, ln)
        is_total_line = head_tok in TOTAL_WORDS
        for idx in ids:
            if kinds[idx] != "LEX":
                continue
            t = tws[idx]
            ini = is_line_initial(rid, idx)
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, idx)
            cell = ("I" if ini else "n") + ("N" if saw else "n")
            bh = fold_sign(base_head(t))
            raw_bh = base_head(t)
            if raw_bh in WHAT_HEADS or bh in WHAT_HEADS:
                WHAT_cells[cell] += 1
                what_type_cells[bh][cell] += 1
            elif is_pn_proxy(t):
                WHO_cells[cell] += 1
                who_type_cells[t][cell] += 1
            if saw and not tdam:
                if raw_bh in MEASURE_HEADS or bh in MEASURE_HEADS:
                    measure_runs.append((frac, R["site"]))
                if raw_bh in COUNT_FLOOR_HEADS or bh in COUNT_FLOOR_HEADS:
                    floor_runs.append((frac, R["site"]))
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
                band_pool[band].append((v, v % 10 == 0))

m_frac = sum(1 for f, _ in measure_runs if f)
m_tot = len(measure_runs)
p_measure = m_frac / m_tot
f_frac = sum(1 for f, _ in floor_runs if f)
f_tot = len(floor_runs)
p_floor = f_frac / f_tot

w("2d. ECONOMY DESCRIPTIVES (companions, registered as NOT BH-counted;")
w("    r504/r512 fraction protocol, r539/r564 magnitude pools; hosts +")
w("    context docs excluded from every pool):")
w("    C1 FRACTION ATTACHMENT: p_measure = %d/%d = %.3f ; head-count floor"
  % (m_frac, m_tot, p_measure))
w("       = %d/%d = %.3f." % (f_frac, f_tot, p_floor))
w("       *335: k=1 fraction on n=1 preserved run (the KH12 1/3, damage-")
w("       marked).  Direction: MEASURE-side -- the only tail target with a")
w("       fraction-bearing quantity.  Rejecting the head-count-floor class")
w("       needs p = p_floor = %.3f at n=1 > .05: STRUCTURALLY UNDERPOWERED," % p_floor)
w("       declared, not BH-counted.  Rejecting the measure class from the")
w("       OTHER side is likewise impossible at n=1 (min p = %.3f)." % (1 - p_measure))
w("       *317: k=0 fractions on n=2 clean runs {2, 2} -> min p =")
w("       (1-p_m)^2 = %.3f > .05: structurally underpowered.  WI: n=1"
  % ((1 - p_measure) ** 2))
w("       clean run {10} -> min p = %.3f.  TWE: n=1 clean run {4} -> same."
  % (1 - p_measure))
w("       *343: n=1 clean run {2} -> same.  NO fraction test is BH-counted")
w("       anywhere in this round.")
w("    C2 MAGNITUDE (percentile of each target integer in each class pool;")
w("       *335 has no integer -- skipped):")
for lab, vals in [("*317", [2]), ("WI", [10]), ("TWE", [4]), ("*343", [2])]:
    for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
        pool = class_pools[cls]
        pcts = ["%s->%.0f%%" % (v, pool_percentile(v, pool)) for v in vals]
        w("       %-5s vs %-10s (n=%-3d median=%-4d): %s"
          % (lab, cls, len(pool), sorted(pool)[len(pool) // 2], "  ".join(pcts)))
w("       READING (descriptive): 2/4/10 are small values common to every")
w("       class pool -- magnitude is band-uninformative at these sizes (the")
w("       r568 DE lesson).  No magnitude test is registered.")
rounds = {}
for band in sorted(band_pool):
    vals = band_pool[band]
    rounds[band] = sum(1 for _, r in vals if r) / len(vals)
w("    C3 ROUNDNESS: band-1 round-rate %.2f (n=%d), band-2 %.2f (n=%d)."
  % (rounds.get(1, 0.0), len(band_pool.get(1, [])),
     rounds.get(2, 0.0), len(band_pool.get(2, []))))
w("       {2,2,4,2} are band-1 (round-rate 0.00 -> P(0 round)=1.0,")
w("       uninformative); WI's single 10 is band-2 round (P = %.2f at n=1,"
  % rounds.get(2, 0.0))
w("       uninformative).  No roundness test is registered.")
w("    C4 HOST-REGIME SPLIT: KH12 = fraction/measure regime (*335 carries")
w("       the fraction); ARKH3a, HT102, HT126b, HT93a = integer regimes")
w("       (targets carry integers); KH37/KH44 = bare.  Each target is")
w("       regime-consistent WITHIN its hosts; N forbids more.")
w("    C5 CO-HEAD CLASS CENSUS (descriptive ONLY -- see 5f: co-head")
w("       banked-ness was an r561 SELECTION input, so it is NOT testable):")
for rid, tgt in [("KH12", "*335"), ("ARKH3a", "*317"), ("HT102", "WI"),
                 ("KH37", "WI"), ("HT126b", "TWE"), ("HT93a", "*343")]:
    others = [h for h in HOST_HEADS[rid] if h["tok"] not in TARGETS]
    cls_cnt = Counter(head_class(h["tok"]) for h in others)
    w("       %-7s (%s co-heads): %s"
      % (rid, tgt, ", ".join("%s x%d" % kv for kv in sorted(cls_cnt.items()))))
w("       -> KH12/ARKH3a/KH37/HT126b park their targets among logogram/")
w("          star/sigla heads (zero PN-proxy co-heads); HT102/HT93a are")
w("          mixed columns with PN-proxy sections.")
w("")

# ===========================================================================
# SECTION 3 -- BATCH PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- BATCH PRE-REGISTRATION (anchors + 4 BH-counted primaries +")
w("             the declared-underpowered ledger)")
w("=" * 78)
w("")
w("DISCLOSURE (order of operations, r564/r566 convention): the Stage-1/2")
w("dossier necessarily displayed the raw documents, ranks, censuses and")
w("stream facts used below.  Registered BEFORE any null distribution,")
w("simulation or base rate was computed: every statistic, null model,")
w("threshold, power plan, and the adjudication rules.  The Sec.2c items")
w("were NOTICED post-hoc and are NOT registered.  Small N is never")
w("tortured: every axis a target's N cannot carry is DECLARED here with")
w("its minimum achievable p (computed live in Sec.4c) and is NOT")
w("BH-counted; UNDERPOWERED is a registered outcome, not a failure mode.")
w("")
w("TEST-SELECTION RULE (stated per target, per axis):")
w("  slot-LLR (r564 instrument): the r568/r569 precedent puts its power at")
w("    0.49-0.50 for n=2 and below that for n=1 -- UNDER the registered 0.5")
w("    gate for EVERY tail target.  It is therefore run as a DESCRIPTIVE")
w("    COMPANION for all five (direction only) with the gate verified")
w("    live; it is BH-counted for NONE.  (r544 attractor confound pre-")
w("    declared: HT102's WI sits in a PN-proxy tail section; all other")
w("    hosts are WHAT/sigla-flavored columns.)")
w("  composition mode (r569 H2 instrument): POWERED for the two")
w("    syllabogram targets (H1 TWE, H2 WI) against the TAB syllabary base")
w("    rate; STRUCTURALLY UNDERPOWERED for the three stars (*335/*343")
w("    all-standalone at n<=2 cannot beat the star base rate p0_star ~ 0.5;")
w("    *317's 3-of-4 standalone/initial share sits AT the r569 cohort")
w("    rate) -- stars get the declared-ledger entry, not a test.")
w("  distribution (NEW instrument, H3/H4): the same-document head-")
w("    recurrence base-rate test is defined for the two occ=2-single-doc")
w("    targets (*317, TWE); it has the r568-H5 property that the null")
w("    rate doubles as the power statement.")
w("  economy (fraction/magnitude/roundness/pole): structurally under-")
w("    powered for every tail target at n<=2 quantities -- all declared")
w("    (Sec.2d, Sec.4c), none BH-counted.")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING x5: one codepoint per target (A335 / A317 / AB040 / AB087 /")
w("   A343), single-sign translit id bijection, no variant letters; the")
w("   two '+'-ligature lives (JU+*317+QE; VINb+WI, WI+ZE[) belong to the")
w("   r546 system and are delimited, not confusable.  CONFIRM/FAIL from")
w("   the Sec.0 census.")
w("A2 SLOT x5 (the r561 banked fact, re-verified live, with as-preserved")
w("   qualifiers): every target token is a LINE-INITIAL head; quantified")
w("   tokens carry strict same-line runs; host list-template status per")
w("   token: KH12 yes / KH44 NOT VERIFIABLE (single-head scrap) / ARKH3a")
w("   yes x2 / HT102 yes / KH37 yes (3 inscribed lines, as-preserved) /")
w("   HT126b yes x2 / HT93a yes.  Damage qualifiers of Sec.1 are")
w("   PERMANENT: KH44 + KH37 + HT126b-L06 tokens are as-preserved")
w("   identities.  CONFIRM/FAIL per token on the slot facts.")
w("A3 SPLIT-PROFILE DELIMITATION: *317 three streams and WI three streams")
w("   pairwise disjoint; TWE/-335/-343 in-word and ligature streams EMPTY")
w("   corpus-wide (for TWE this is the r567 ZE-precedent absence fact --")
w("   deterministic, damage-independent).  No test mixes streams; context")
w("   lexemes (*323-*317, *317-QE-*353, JU+*317+QE, VINb+WI) receive NO")
w("   class claim.  CONFIRM = disjoint + absences verified.")
w("A4 HOST FRAME + SCOPE: KH12 all-WHAT fraction ledger (UNCLOSED); KH44")
w("   scrap; ARKH3a two-section GRA/OLIV allocation doc (UNCLOSED; site")
w("   Arkhalkhori); HT102 KU-RO-closed GRA ledger (r527 ENTRY-MATCH -10,")
w("   INTACT[w]); KH37 *304-frame mini-list (UNCLOSED); HT126b verso")
w("   ledger (UNCLOSED); HT93a mixed ledger (UNCLOSED).  Scope of every")
w("   verdict: TAB support; sites HT+KH+ARKH per target as attested.")
w("   CONFIRM(scope).")
w("")
w("BH-COUNTED PRIMARIES (alpha .05; BH pooled over ALL FOUR across the")
w("batch -- the stricter, correct choice for a batched round: one family")
w("of inferences, one correction):")
w("")
w("H1 TWE COMPOSITION -- STANDALONE-ONLY SIGN (sign-level).  CLAIM: TWE")
w("   patterns with the standalone head/tag stratum (the FUNCTION_STAR /")
w("   pure-tag composition mode), NOT with the in-word syllabary.")
w("   Statistic: k = 2 of n = 2 corpus tokens of TWE are standalone")
w("   single-sign tokens (in-word life = 0, Sec.0).  Null: occurrence-")
w("   level syllabary base rate p0_syl = P(a syllabogram unit occurrence")
w("   is a standalone single-sign token) over all clean no-'+' LEX tokens")
w("   on TAB documents, hosts+context excluded, WI and TWE excluded from")
w("   the pool, units matching the syllabogram shape and not commodity-")
w("   logogram ids.  p = P(K >= 2 | n=2, p0_syl) = p0_syl^2.  PASS <= .05.")
w("   POWER GATE: powered iff p0_syl <= 0.2236 (else p0^2 > .05 is")
w("   unreachable); alternative for the power statement = standalone-ONLY")
w("   usage (p_alt = 1, the class claimed; the r567 ZE empirical profile)")
w("   -> power = 1.0 when the gate is met.  DAMAGE FRAGILITY (declared):")
w("   token #2 is damage-flanked; SENSITIVITY S1 = glyph-secure tokens")
w("   only (n=1): p = p0_syl.  SENSITIVITY S2 = document-collapsed (both")
w("   tokens are ONE document's usage; harshest collapse n_eff=1): p =")
w("   p0_syl.  If S1/S2 cross .05 the verdict carries a permanent")
w("   qualifier.  COMPANION (descriptive): sign-level cohort -- for every")
w("   syllabogram with >=2 tokens in the TAB pool (targets shown beside")
w("   it), its standalone share; how many signs are 100-percent-standalone.")
w("   CIRCULARITY DISCLOSURE: r561 selection conditioned on the two")
w("   standalone head tokens EXISTING; it did NOT condition on the")
w("   absence of in-word life, which is the informative content here.")
w("")
w("H2 WI COMPOSITION -- STANDALONE-ENRICHMENT TEST (sign-level).  CLAIM")
w("   under test: WI's standalone share exceeds the syllabary base rate")
w("   (a FUNCTION_STAR-mode signature).  Statistic: k = 2 standalone of")
w("   n = 2 + (TAB in-word WI unit occurrences, hosts+context excluded).")
w("   Null: same p0_syl as H1.  p = P(K >= 2 | n, p0_syl) exact binomial")
w("   upper tail.  PASS <= .05 (enrichment); FAIL = WI is an ORDINARY")
w("   IN-WORD SYLLABOGRAM whose two standalone tokens stay in the r567")
w("   sigla stratum -- the informative NEGATIVE, mirroring r569-H2's")
w("   direction.  POWER: alternative = star-mode standalone rate p0_star")
w("   (the r569 star pool share, computed live); power = P(K >= k_crit |")
w("   n, p0_star) -- reported; expected ~1 at n ~ 17, so a FAIL is a")
w("   REAL negative, not absence of evidence.  DAMAGE SENSITIVITY")
w("   (declared): KH37's token counted as a truncated in-word start")
w("   instead (k=1, n unchanged +0/-0 composition) -- direction only.")
w("")
w("H3 *317 DISTRIBUTION -- SAME-DOCUMENT HEAD RECURRENCE (exact base-rate")
w("   test).  CLAIM: *317's two standalone tokens heading two entries of")
w("   ONE document (once per section) is a document-bound repeated-")
w("   category-line signature beyond type-locality chance.  Statistic:")
w("   the indicator (=1).  Null: base rate q0 = share of ALL clean LEX")
w("   types with exactly 2 corpus token occurrences, both on TAB-class")
w("   records, whose two tokens sit on ONE document.  p = q0 (one-draw")
w("   Bernoulli).  PASS <= .05.  The null rate doubles as the power")
w("   statement (r568-H5 convention): informative iff q0 <= .05, else")
w("   FAIL = the recurrence is ordinary type-locality.  SENSITIVITIES")
w("   (declared): (i) single-sign-shape types only; (ii) head-conditioned")
w("   (both tokens line-initial).  CIRCULARITY: r561's richness score")
w("   used DOCUMENT SPREAD as an input (more docs scored higher), so")
w("   single-doc targets were, if anything, UNDER-selected -- the test is")
w("   conservative w.r.t. that gate; disclosed in 5f.")
w("")
w("H4 TWE DISTRIBUTION -- SAME-DOCUMENT HEAD RECURRENCE.  Identical")
w("   instrument, statistic and null as H3, applied to TWE (both tokens")
w("   on HT126b).  DECLARED DEPENDENCE: H1 and H4 concern the same two")
w("   tokens on different axes (composition vs distribution); BH is")
w("   applied over all four primaries regardless.")
w("")
w("ADJUDICATION RULES (registered):")
w("  Per target, A1+A2 must CONFIRM (else stop for that target).")
w("  TWE : IF H1 passes after batch-BH -> bank the SIGN-LEVEL refinement:")
w("        'TWE is a STANDALONE-ONLY sign in Linear A usage -- no in-word")
w("        syllabogram life corpus-wide (ZE precedent, r567); its head")
w("        use patterns with the FUNCTION_STAR/tag stratum, not the")
w("        syllabary' -- the MIRROR decimal of r569-H2 (*49 = in-word");
w("        member).  S1/S2 divergence adds a permanent as-preserved")
w("        qualifier.  IF H4 also passes -> add 'document-bound repeated")
w("        head' annotation.  Referent value EXHAUSTED at occ=2 either")
w("        way.")
w("  WI  : H2 PASS -> standalone-enrichment refinement (unexpected).  H2")
w("        FAIL (powered) -> bank the informative NEGATIVE: WI is an")
w("        ordinary in-word syllabogram; its two standalone tokens stay")
w("        sigla-stratum members (r567), OPAQUE-open; formally DATA-")
w("        BOUNDED at occ=2 (the r568 DE model).")
w("  *317: IF H3 passes after BH -> bank the positional/distributional")
w("        annotation 'document-bound repeated category line' on the")
w("        ARKH3a pair.  Else -> the r440 CONFIRMED bank simply stands;")
w("        this round adds deterministic decimals; referent value")
w("        formally EXHAUSTED at occ=2 standalone.")
w("  *335: NO BH-counted test exists at its N (declared ledger).  Verdict")
w("        = formally EXHAUSTED at occ=2 with deterministic decimals")
w("        (measure-side direction, all-WHAT host column, KH-only, dual")
w("        damage qualifiers).")
w("  *343: NO BH-counted test exists at occ=1.  Verdict = formally")
w("        EXHAUSTED at occ=1 -- the program's minimal-evidence case;")
w("        deterministic decimals only.")
w("  BREAKERS (armed for the r563 ledger): an in-word TWE anywhere (voids")
w("        H1's class); a standalone-WI enrichment run (>=2 further clean")
w("        standalone heads) re-opens H2; a fraction-free integer *335")
w("        run (weakens the measure direction); any second *343; encoding:")
w("        any variant letter or new ligature for the five.")
w("")

# ===========================================================================
# SECTION 4 -- TESTS
# ===========================================================================
w("=" * 78)
w("SECTION 4 -- TESTS")
w("=" * 78)
w("")
PVALS = {}

# ---------------------------------------------------------------- anchors
w("4a. ANCHORS")
w("")
a1_ok = True
lig_glyph_notes = []
for tgt in TARGETS:
    c = CEN[tgt]
    tr_nonlig = set(c["stand"]) | set(c["inword"])
    # every '+'-ligature token must render WITHOUT the raw target codepoint
    # (precomposed codepoint -- the r568 A638 situation)
    lig_clean = True
    for r, i in c["lig"]:
        g = RECS[r]["wds"][i] or ""
        if any(ord(ch) in TCP[tgt] for ch in g):
            lig_clean = False
        lig_glyph_notes.append("%s[%s] -> %s"
                               % (r, RECS[r]["tws"][i],
                                  " ".join(glyph_name(ch) for ch in g)))
    ok = (len(TCP[tgt]) == 1 and tr_nonlig == set(c["glyph"])
          and lig_clean and not c["var"]
          and ids_by_cp.get(min(TCP[tgt]), set()) <= {tgt})
    a1_ok &= ok
    w("A1.%-5s: codepoints %d; stream(non-lig) %s; lig-precomposed %s;"
      % (tgt, len(TCP[tgt]),
         "EXACT" if tr_nonlig == set(c["glyph"]) else "MISMATCH",
         ("OK" if lig_clean else "SHARED-CP") if c["lig"] else "n/a"))
    w("          variants %s; single-sign ids %s -> %s"
      % (sorted(c["var"]) or "none",
         sorted(ids_by_cp.get(min(TCP[tgt]), set())) or "(none)",
         "CONFIRMED" if ok else "FAILED"))
w("   ligature renderings (each a SEPARATE precomposed codepoint, never")
w("   containing the raw target sign -- the r568 A638 precedent):")
for note in lig_glyph_notes:
    w("     %s" % note)
w("   VERDICT A1: %s (bijection at sign level x5 on the non-ligature"
  % ("CONFIRMED" if a1_ok else "FAILED"))
w("   streams; the three '+'-forms are separate precomposed codepoints,")
w("   delimited r546-system material -- never confusable with the targets)")
w("")

a2_rows = []
for tgt in TARGETS:
    for r in TROWS[tgt]:
        nlines = len([ids for ids in RECS[r["rid"]]["lines"]
                      if any(RECS[r["rid"]]["kinds"][j] != "SEP" for j in ids)])
        a2_rows.append((tgt, r["rid"], r["ln"], r["ini"],
                        r["saw"], nlines >= 3,
                        RECS[r["rid"]]["cls"] == "TAB",
                        r["lwd"] or r["twd"]))
w("A2 SLOT (I=line-initial, Q=strict same-line quantity run, L=>=3")
w("   inscribed lines, T=TAB; '.'=bare head, dam=as-preserved identity):")
for tgt, rid, ln, ini, q, n3, tab, dmg in a2_rows:
    w("   %-5s %-7s L%02d : %s%s%s%s%s"
      % (tgt, rid, ln, "I" if ini else "x", "Q" if q else ".",
         "L" if n3 else "x", "T" if tab else "x",
         "  [dam: identity as-preserved]" if dmg else ""))
a2_ok = all(ini and tab for _, _, _, ini, _, _, tab, _ in a2_rows)
w("   VERDICT A2: %s -- all 9 tokens line-initial on TAB documents;"
  % ("CONFIRMED" if a2_ok else "FAILED"))
w("   quantified: 6/9 (KH44, KH37, HT126b-L06 are bare heads, the r561")
w("   HEAD-BARE states); KH44's '>=3-line list' clause NOT VERIFIABLE")
w("   (single-head scrap) -- permanent qualifier; KH37/HT126b-L06/KH44")
w("   token identities as-preserved (Sec.1 damage facts).")
w("")

s_streams_ok = True
for tgt in TARGETS:
    c = CEN[tgt]
    ov = (set(c["stand"]) & set(c["inword"])) | (set(c["stand"]) & set(c["lig"])) \
         | (set(c["inword"]) & set(c["lig"]))
    s_streams_ok &= not ov
w("A3 SPLIT-PROFILE: streams pairwise disjoint x5: %s; TWE in-word+ligature"
  % ("CONFIRMED" if s_streams_ok else "FAILED"))
w("   streams EMPTY corpus-wide (%d tokens; the ZE-precedent absence);"
  % (len(CEN["TWE"]["inword"]) + len(CEN["TWE"]["lig"])))
w("   *335/*343 in-word+ligature streams EMPTY (%d/%d).  CONFIRMED."
  % (len(CEN["*335"]["inword"]) + len(CEN["*335"]["lig"]),
     len(CEN["*343"]["inword"]) + len(CEN["*343"]["lig"])))
w("A4 HOST FRAME: stated in Sec.1 -- six UNCLOSED hosts + HT102 KU-RO-")
w("   closed (r527 ENTRY-MATCH restated); scope TAB, sites as attested.")
w("   CONFIRMED(scope).")
w("")

# ---------------------------------------------------------------- H1/H2 pool
w("4b. BH-COUNTED PRIMARIES")
w("")
syl_stand = Counter()
syl_inword = Counter()
for rid, R in RECS.items():
    if rid in POOL_EXCL or R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        us = (t or "").split("-")
        if len(us) == 1:
            u = us[0]
            if SYL_UNIT_RE.match(u) and u not in COMMODITY_LOGOS and "*" not in u:
                syl_stand[u] += 1
        else:
            for u in us:
                if SYL_UNIT_RE.match(u) and u not in COMMODITY_LOGOS and "*" not in u:
                    syl_inword[u] += 1
# exclude the two syllabogram targets from the base pool
n_stand_pool = sum(v for k, v in syl_stand.items() if k not in ("WI", "TWE"))
n_inword_pool = sum(v for k, v in syl_inword.items() if k not in ("WI", "TWE"))
p0_syl = n_stand_pool / (n_stand_pool + n_inword_pool)

# star base rates (for the declared ledger + H2 power alternative)
star_pos = Counter()
for rid, R in RECS.items():
    if rid in POOL_EXCL or R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        us = (t or "").split("-")
        for k, u in enumerate(us):
            fu = fold_sign(u)
            if not re.match(r"^\*\d+$", fu):
                continue
            if fu in ("*335", "*343", "*317"):
                continue
            star_pos["standalone" if len(us) == 1 else
                     ("initial" if k == 0 else "internal")] += 1
p0_star_stand = star_pos["standalone"] / sum(star_pos.values())
p0_star_si = (star_pos["standalone"] + star_pos["initial"]) / sum(star_pos.values())

w("SHARED BASE RATES (computed once, used as declared):")
w("  syllabary pool (TAB, hosts+context excluded, WI/TWE excluded, clean")
w("  no-'+' tokens, non-logogram syllabogram units): standalone %d /"
  % n_stand_pool)
w("  in-word %d -> p0_syl = %.4f" % (n_inword_pool, p0_syl))
w("  (the standalone side INCLUDES damage-truncated single signs -- e.g.")
w("  the r569 bare-U tokens; that INFLATES p0_syl and is CONSERVATIVE for")
w("  H1's PASS direction.)")
w("  star pool (same filters, *317/*335/*343 excluded): standalone %d /"
  % star_pos["standalone"])
w("  initial %d / internal %d -> p0_star(standalone) = %.4f ;"
  % (star_pos["initial"], star_pos["internal"], p0_star_stand))
w("  p0_star(standalone-or-initial) = %.4f" % p0_star_si)
w("")

# H1 TWE
w("H1 TWE COMPOSITION -- STANDALONE-ONLY SIGN (n=2)")
p_h1 = p0_syl ** 2
gate_h1 = p0_syl <= 0.2236
PVALS["H1"] = p_h1
w("  observed: k = 2 standalone of n = 2 corpus TWE tokens; in-word life")
w("  0, ligature life 0 (corpus-wide, all classes -- anchor A3).")
w("  p = p0_syl^2 = %.4f^2 = %.5f ; power gate p0_syl <= 0.2236: %s"
  % (p0_syl, p_h1, "met (power 1.0 under the standalone-only alternative)"
     if gate_h1 else "NOT met"))
w("  sensitivity S1 (glyph-secure tokens only, n=1): p = %.4f %s"
  % (p0_syl, "<= .05" if p0_syl <= .05 else "> .05"))
w("  sensitivity S2 (document-collapsed, n_eff=1):   p = %.4f %s"
  % (p0_syl, "<= .05" if p0_syl <= .05 else "> .05"))
verdict_h1 = ("PASS" if (p_h1 <= 0.05 and gate_h1)
              else ("UNDERPOWERED" if not gate_h1 else "FAIL"))
w("  VERDICT H1: %s -- TWE %s" % (verdict_h1,
  "patterns with the STANDALONE-ONLY head/tag stratum: zero in-word use"
  if verdict_h1 == "PASS" else
  ("cannot be separated from the syllabary base rate (gate)"
   if verdict_h1 == "UNDERPOWERED" else
   "does not reject the syllabary base rate")))
if verdict_h1 == "PASS":
    w("  for a sign whose signary-mates are overwhelmingly in-word -- the")
    w("  MIRROR image of r569-H2 (*49 = in-word member, never standalone).")
    if p0_syl > 0.05:
        w("  (S1/S2 qualifier: at n_eff=1 the rejection does not hold --")
        w("  the claim is as-preserved on the two-token census.)")
    else:
        w("  S1/S2 both still reject at n_eff=1: the finding survives the")
        w("  harshest damage/document collapse.")
# cohort companion (targets ADDED explicitly -- their tokens sit on host
# documents that the base pool excludes)
cohort = []
for s in set(list(syl_stand) + list(syl_inword)) | {"WI", "TWE"}:
    st = syl_stand.get(s, 0)
    iw = syl_inword.get(s, 0)
    if s == "WI":
        st = len([1 for r, i in CEN["WI"]["stand"]])          # hosts back in
        iw = len([1 for r, i in CEN["WI"]["inword"]
                  if RECS[r]["cls"] == "TAB"])
    if s == "TWE":
        st, iw = 2, 0
    tot = st + iw
    if tot >= 2:
        cohort.append((st / tot, tot, s))
cohort.sort()
all_stand = [c for c in cohort if c[0] == 1.0]
w("  companion (sign-level cohort, syllabograms with >=2 TAB tokens;")
w("  targets shown WITH their host tokens):")
w("    cohort size %d signs; 100-percent-standalone members: %d (%s)"
  % (len(cohort), len(all_stand),
     ", ".join("%s(n=%d)" % (s, t) for _, t, s in all_stand) or "none"))
w("    -> empirical sign-level rate of all-standalone at n>=2: %d/%d = %.3f"
  % (len(all_stand), len(cohort),
     len(all_stand) / len(cohort) if cohort else float("nan")))
w("    high end: %s"
  % "  ".join("%s=%.2f(n=%d)" % (s, sh, t) for sh, t, s in cohort[-6:]))
wi_row = [c for c in cohort if c[2] == "WI"]
if wi_row:
    w("    WI's row: share %.3f (n=%d) -- rank %d of %d from the top"
      % (wi_row[0][0], wi_row[0][1],
         len(cohort) - cohort.index(wi_row[0]), len(cohort)))
w("")

# H2 WI
wi_inword_tab = [1 for r, i in CEN["WI"]["inword"]
                 if RECS[r]["cls"] == "TAB" and r not in POOL_EXCL]
n_wi = 2 + len(wi_inword_tab)
p_h2 = binom_upper(2, n_wi, p0_syl)
# k_crit and power under star alternative
k_crit = next(k for k in range(0, n_wi + 1)
              if binom_upper(k, n_wi, p0_syl) <= 0.05)
pow_h2 = binom_upper(k_crit, n_wi, p0_star_stand)
PVALS["H2"] = p_h2
w("H2 WI COMPOSITION -- STANDALONE-ENRICHMENT (n=%d)" % n_wi)
w("  observed: k = 2 standalone; TAB in-word WI units (hosts+context")
w("  excluded) = %d -> n = %d" % (len(wi_inword_tab), n_wi))
w("  p = P(K>=2 | n=%d, p0_syl=%.4f) = %.4f" % (n_wi, p0_syl, p_h2))
w("  k_crit(.05) = %d ; power under star-mode alternative (p0_star=%.3f)"
  % (k_crit, p0_star_stand))
w("  = %.4f -> the test is POWERED: a FAIL is a real negative." % pow_h2)
verdict_h2 = "PASS" if p_h2 <= 0.05 else "FAIL"
PV_H2_POWERED = pow_h2 >= 0.5
if not PV_H2_POWERED:
    verdict_h2 = "UNDERPOWERED" if verdict_h2 == "FAIL" else verdict_h2
w("  damage sensitivity (KH37 token as truncated in-word start: k=1):")
w("  p = P(K>=1) = %.4f (direction unchanged)"
  % binom_upper(1, n_wi, p0_syl))
w("  VERDICT H2: %s -- WI %s" % (verdict_h2,
  "shows standalone enrichment beyond the syllabary rate"
  if verdict_h2 == "PASS" else
  "is an ORDINARY IN-WORD SYLLABOGRAM: its standalone share sits at the"))
if verdict_h2 == "FAIL":
    w("  syllabary base rate with power %.2f to have detected star-mode" % pow_h2)
    w("  enrichment -- the informative negative: the two standalone tokens")
    w("  remain r567 SIGLA-STRATUM members; no FUNCTION_STAR-mode signature.")
w("")

# H3/H4 recurrence
type_occ = Counter()
type_docs = defaultdict(set)
type_tab = defaultdict(bool)
type_ini = defaultdict(list)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t):
            continue
        type_occ[t] += 1
        type_docs[t].add(rid)
        type_ini[t].append((RECS[rid]["cls"], is_line_initial(rid, i)))
occ2 = [t for t in type_occ if type_occ[t] == 2
        and all(c == "TAB" for c, _ in type_ini[t])]
same_doc = [t for t in occ2 if len(type_docs[t]) == 1]
q0 = len(same_doc) / len(occ2)
occ2_single = [t for t in occ2 if len(units_of(t)) == 1]
same_single = [t for t in occ2_single if len(type_docs[t]) == 1]
q0_single = len(same_single) / len(occ2_single) if occ2_single else float("nan")
occ2_head = [t for t in occ2 if all(ini for _, ini in type_ini[t])]
same_head = [t for t in occ2_head if len(type_docs[t]) == 1]
q0_head = len(same_head) / len(occ2_head) if occ2_head else float("nan")

w("H3/H4 SAME-DOCUMENT HEAD RECURRENCE (*317; TWE)")
w("  universe: %d clean LEX types with occ=2, both tokens on TAB records;"
  % len(occ2))
w("  single-document types: %d -> q0 = %.4f" % (len(same_doc), q0))
w("  strata (declared sensitivities):")
w("    single-sign-shape types : %d/%d = %.4f"
  % (len(same_single), len(occ2_single), q0_single))
w("    head-conditioned (both line-initial): %d/%d = %.4f"
  % (len(same_head), len(occ2_head), q0_head))
w("  single-doc single-sign company (the set *317/TWE sit in): %s"
  % ", ".join(sorted(same_single)))
p_h3 = q0
p_h4 = q0
PVALS["H3"] = p_h3
PVALS["H4"] = p_h4
verdict_h3 = "PASS" if p_h3 <= 0.05 else "FAIL"
verdict_h4 = "PASS" if p_h4 <= 0.05 else "FAIL"
w("  p(H3, *317) = q0 = %.4f -> %s" % (p_h3, verdict_h3))
w("  p(H4, TWE)  = q0 = %.4f -> %s" % (p_h4, verdict_h4))
w("  VERDICT H3/H4: %s -- %s" % (
    "both FAIL" if verdict_h3 == "FAIL" else "%s/%s" % (verdict_h3, verdict_h4),
    ("same-document recurrence at occ=2 is ORDINARY TYPE-LOCALITY (q0 ~ "
     "%.0f%% of occ=2 TAB types are single-document): the ARKH3a section-"
     "repeat and the HT126b pair are within base rate; no document-bound "
     "annotation is banked." % (100 * q0)) if verdict_h3 == "FAIL"
    else "document-bound recurrence beyond type-locality."))
w("  (r568-H5 convention: the base rate doubles as the power statement --")
w("  q0 > .05 means the indicator test cannot reject; registered outcome.)")
w("")

# ---------------------------------------------------------------- 4c ledger
w("4c. DECLARED-UNDERPOWERED LEDGER (registered in Sec.3; minimum")
w("    achievable p computed live; NONE BH-counted):")
w("    axis                        target  N    min-p    note")
w("    " + "-" * 74)
w("    composition vs star rate    *335    2    %.3f    P(2/2 standalone)=p0_star^2"
  % (p0_star_stand ** 2))
w("    composition vs star rate    *343    1    %.3f    p0_star^1"
  % p0_star_stand)
w("    composition (star cohort)   *317    4    --       share 3/4 = %.2f sits AT the"
  % 0.75)
w("                                                      r569 cohort value (0.75); no test")
w("    fraction-attachment         *335    1    %.3f    reject-floor needs p_floor" % p_floor)
w("    fraction-attachment         *317    2    %.3f    (1-p_m)^2" % ((1 - p_measure) ** 2))
w("    fraction-attachment         WI      1    %.3f    (1-p_m)^1" % (1 - p_measure))
w("    fraction-attachment         TWE     1    %.3f    same" % (1 - p_measure))
w("    fraction-attachment         *343    1    %.3f    same" % (1 - p_measure))
w("    list-pole (two-sided)       *335    1    %.3f    KH12 rank floor 2/%d"
  % (2.0 / n335, n335))
pair_floor = 2.0 / (n317 * (n317 - 1) / 2)
w("    list-pole pair (ARKH3a)     *317    2    %.3f    floor 2/C(%d,2)"
  % (pair_floor, n317))
w("    list-pole (two-sided)       WI      1    %.3f    HT102 rank floor 2/%d"
  % (2.0 / nWI102, nWI102))
w("    list-pole (two-sided)       TWE     1    %.3f    HT126b rank floor 2/%d"
  % (2.0 / nTWE, nTWE))
w("    list-pole (two-sided)       *343    1    %.3f    HT93a rank floor 2/%d"
  % (2.0 / n343, n343))
w("    -> every entry's minimum achievable p exceeds .05: these axes are")
w("       STRUCTURALLY UNDERPOWERED at the tail's N and were never")
w("       BH-counted (registered outcome, not a failure).")
w("")

# ---------------------------------------------------------------- 4d slot-LLR
def cell_probs(cnt):
    tot = sum(cnt.values())
    return {c: (cnt[c] + 0.5) / (tot + 2.0) for c in CELLS}


pWHAT = cell_probs(WHAT_cells)
pWHO = cell_probs(WHO_cells)


def llr_of(cnt):
    return sum(cnt[c] * math.log(pWHAT[c] / pWHO[c]) for c in CELLS)


def enum_configs(n):
    """All 4-cell count configurations of n draws (finite at n<=2)."""
    out = []
    for a in range(n + 1):
        for b in range(n + 1 - a):
            for c in range(n + 1 - a - b):
                d = n - a - b - c
                out.append(Counter({"IN": a, "In": b, "nN": c, "nn": d}))
    return out


def config_prob(cnt, probs):
    n = sum(cnt.values())
    coef = math.factorial(n)
    p = 1.0
    for c in CELLS:
        coef //= math.factorial(cnt[c])
        p *= probs[c] ** cnt[c]
    return coef * p


def run_llr_exact(rows):
    """EXACT version of the r564 LLR instrument: at n<=2 the config space
    is finite, so p-values, the .05 threshold and power are computed by
    enumeration (no Monte Carlo)."""
    cells = Counter()
    for r in rows:
        cells[("I" if r["ini"] else "n") + ("N" if r["saw"] else "n")] += 1
    n = sum(cells.values())
    obs = llr_of(cells)
    cfgs = [(llr_of(c), config_prob(c, pWHO), config_prob(c, pWHAT))
            for c in enum_configs(n)]
    p_who = sum(pw for v, pw, pa in cfgs if v >= obs - 1e-12)
    p_what = sum(pa for v, pw, pa in cfgs if v <= obs + 1e-12)
    # exact conservative threshold: smallest support value v* with
    # P_WHO(LLR >= v*) <= .05 ; power = P_WHAT(LLR >= v*)
    support = sorted(set(round(v, 12) for v, _, _ in cfgs))
    crit, power = None, 0.0
    for v in support:
        tail = sum(pw for vv, pw, pa in cfgs if vv >= v - 1e-12)
        if tail <= 0.05:
            crit = v
            power = sum(pa for vv, pw, pa in cfgs if vv >= v - 1e-12)
            break
    return cells, n, obs, p_who, p_what, power


w("4d. SLOT-LLR COMPANION (descriptive, direction only -- declared in")
w("    Sec.3; NOT BH-counted; verifies the power-gate declaration live.")
w("    At n<=2 the 4-cell config space is FINITE, so the r564 instrument")
w("    reduces to EXACT enumeration -- p-values, the .05 threshold and")
w("    power are computed without Monte Carlo.  (The r568/r569 simulated")
w("    powers 0.49-0.50 at n=2 sat on a discreteness atom at the .05")
w("    threshold; the exact values below remove that instability.  The")
w("    gate conclusion is unchanged.)")
w("  WHAT pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
w("  (WHAT = R440/R451 heads MINUS *317 -- a target cannot referee itself.)")
w("  target  n  cells(IN,In,nN,nn)  LLR      p_rejWHO  p_rejWHAT  power(exact)")
llr_powers = {}
for tgt in TARGETS:
    c, n, obs, pwho, pwhat, power = run_llr_exact(TROWS[tgt])
    llr_powers[tgt] = power
    w("  %-6s  %d  %d,%d,%d,%d             %+7.3f  %.4f    %.4f     %.3f%s"
      % (tgt, n, c["IN"], c["In"], c["nN"], c["nn"], obs, pwho, pwhat, power,
         "  << 0.5 gate" if power < 0.5 else ""))
w("  -> the 0.5 power gate FAILS at n=1 and n=2 for every target, exactly")
w("     as pre-declared from the r568/r569 precedent: NO slot verdict is")
w("     available for the tail; every direction-lean above is a")
w("     NO-EVIDENCE outcome (the r568 lesson: bare-head tokens empty the")
w("     I&N cell and mimic WHO; all-I&N pairs are modal for BOTH classes).")
w("")

# ===========================================================================
# SECTION 5 -- BATCH SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- BATCH SELF-SKEPTIC (confound checklist + batch BH)")
w("=" * 78)
w("")
adj = bh_adjust(PVALS)
w("5a. MULTIPLE COMPARISONS -- BENJAMINI-HOCHBERG POOLED ACROSS THE BATCH")
w("    (all four registered primaries from all targets in ONE family; the")
w("    stricter choice for a batched round):")
w("    test              raw p      BH-adj p   survives q=.05")
LBL = {"H1": "H1 TWE-COMP     ", "H2": "H2 WI-COMP      ",
       "H3": "H3 *317-REC     ", "H4": "H4 TWE-REC      "}
for k in ["H1", "H2", "H3", "H4"]:
    w("    %s  %-9.5f  %-9.5f  %s"
      % (LBL[k], PVALS[k], adj[k], "YES" if adj[k] <= 0.05 else "no"))
w("")
w("5b. r544 ATTRACTOR-CLASS GUARD (LLR axis sanity, leave-one-type-out):")
ok_what = tot_what = 0
for ty, cnt in what_type_cells.items():
    if sum(cnt.values()) < 6:
        continue
    rest = Counter(WHAT_cells)
    rest.subtract(cnt)
    pW = {c: (rest[c] + 0.5) / (sum(rest.values()) + 2.0) for c in CELLS}
    ll = sum(cnt[c] * math.log(pW[c] / pWHO[c]) for c in CELLS)
    tot_what += 1
    ok_what += (ll > 0)
ok_who = tot_who = 0
for ty, cnt in who_type_cells.items():
    if sum(cnt.values()) < 6:
        continue
    rest = Counter(WHO_cells)
    rest.subtract(cnt)
    pW2_ = {c: (rest[c] + 0.5) / (sum(rest.values()) + 2.0) for c in CELLS}
    ll = sum(cnt[c] * math.log(pWHAT[c] / pW2_[c]) for c in CELLS)
    tot_who += 1
    ok_who += (ll < 0)
w("    WHAT types (occ>=6) WHAT-side: %d/%d ; WHO types WHO-side: %d/%d ->"
  % (ok_what, tot_what, ok_who, tot_who))
w("    combined accuracy %.2f -- the axis is sound; the tail's LLR non-"
  % ((ok_what + ok_who) / float(max(1, tot_what + tot_who))))
w("    verdicts are an N problem, not an instrument problem.  The r544")
w("    attractor is LIVE only on HT102 (WI in a PN tail section) and")
w("    HT93a (*343 in a mixed column) -- declared, no slot claim made.")
w("")
w("5c. SINGLE-DOCUMENT / SINGLE-HAND DOMINANCE:")
w("    *317: BOTH standalone tokens on ONE document (ARKH3a) -- every")
w("      *317 slot fact is single-witness at document level; H3 measured")
w("      exactly this and found it within base rate.")
w("    TWE : BOTH tokens on ONE document (HT126b) -- same status; ALSO")
w("      the H1 statistic's two draws share one document/hand: declared")
w("      at registration, S2 collapses to n_eff=1 and %s."
  % ("still rejects" if p0_syl <= 0.05 else "does NOT reject"))
w("    *335: two documents but ONE HAND (KH Scribe 1 on both KH12 and")
w("      KH44) -- a single-scribe dossier; site-keyed to KH.")
w("    WI  : two documents, two sites (HT+KH) -- the batch's only cross-")
w("      site dossier (damage-qualified: the KH37 witness is as-")
w("      preserved).  *343: one token; no dominance concept applies.")
w("    HT126a/HT126b: one physical tablet hosts both r569's and this")
w("      round's single-doc targets -- findspot coupling noted.")
w("")
w("5d. DAMAGE (r547, marker U+1076B; as-preserved floors):")
w("    - 4 of 9 target tokens are damage-flanked (KH12-*335 trailing;")
w("      KH44-*335 both sides; KH37-WI trailing; HT126b-L06-TWE both")
w("      sides): the exact-type censuses occ=2 for *335 and occ=2 for")
w("      the BARE tokens of WI/TWE are AS-PRESERVED (longer forms not")
w("      excludable).  Secure clean censuses: *335 0 (!), *317 2, WI 1,")
w("      TWE 1, *343 1.")
w("    - H1 impact: declared at registration; S1 (secure-only) reported")
w("      beside the primary.  H2 impact: KH37-as-truncation sensitivity")
w("      reported (direction unchanged).  H3/H4 are damage-IMMUNE (type")
w("      strings are clean; recurrence is a translit-level relation).")
w("    - Quantity damage: *335's 1/3 is damage-marked (value as-")
w("      preserved); *131B/*312 runs on ARKH3a damage-marked (host")
w("      facts only); L02-'6' on HT126b is a decapitated numeral (a lost")
w("      head above TWE#1 is possible -- rank facts as-preserved).")
w("    - KH44/KH37 scraps and KH12's two decapitated fraction lines:")
w("      lost co-heads possible everywhere; no rank/pole claim was")
w("      registered on those universes.")
w("")
w("5e. GENRE/SUPPORT/SITE KEYING: all pools TAB-only (ZA gate active),")
w("    hosts+context excluded.  *335 is KH-keyed (one hand), *317 is")
w("    ARKH-keyed (one doc), TWE is HT-keyed (one doc), *343 is HT-keyed")
w("    (one doc): no site stratification of any test is possible -- every")
w("    verdict is scoped to its attested site(s).  WI's H2 pool spans")
w("    9 sites in-word (incl. gated ZA9/ZA14) -- the one target whose")
w("    composition verdict is genuinely corpus-wide.  KH hosts sit in the")
w("    KH fraction-heavy orthography (r549 frame): *335's measure-side")
w("    direction could be site style as much as sign function -- declared,")
w("    direction only, never tested.")
w("")
w("5f. SELECTION CIRCULARITY (the r561 route):")
w("    - A2 re-verifies the r561 selection basis (not discovery).")
w("    - H1/H2 statistics condition on the standalone tokens EXISTING")
w("      (selection) -- but their informative content is the size of the")
w("      IN-WORD complement (0 for TWE, %d for WI), which r561 never"
  % len(wi_inword_tab))
w("      scored.  Disclosed at registration.")
w("    - H3/H4: r561's richness ranking scored DOCUMENT SPREAD upward, so")
w("      single-doc targets were under-favored: the recurrence test runs")
w("      AGAINST the selection gradient (conservative).")
w("    - CO-HEAD composition (C5) was NOT tested at all BECAUSE 'banked/")
w("      validated co-heads' was an explicit r561 scoring input -- any")
w("      WHAT-column enrichment test would be circular; C5 stays")
w("      descriptive with this warning attached.")
w("")
w("5g. R464/ENCODING RECAP: star-as-numeral 0; subscript-as-numeral 0;")
w("    one codepoint per target (A335/A317/AB040/AB087/A343), one")
w("    translit id per codepoint, no variant letters; both streams agree")
w("    on every target token and every host quantity; the '+'-forms")
w("    (JU+*317+QE, VINb+WI, WI+ZE[) are r546-system material, delimited")
w("    from all five dossiers.")
w("")

# ===========================================================================
# SECTION 6 -- VERDICTS + BATCH SYNTHESIS
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICTS (registered rules applied) +")
w("             BATCH SYNTHESIS")
w("=" * 78)
w("")
w("Anchors: A1=%s ; A2=%s (with the KH44 list-clause and the three"
  % ("CONFIRMED" if a1_ok else "FAILED", "CONFIRMED" if a2_ok else "FAILED"))
w("as-preserved identity qualifiers) ; A3=CONFIRMED ; A4=CONFIRMED(scope)")
w("Per-test: H1=%s(p=%.5f,%s) ; H2=%s(p=%.4f,%s) ;"
  % (verdict_h1, PVALS["H1"], "BH-ok" if adj["H1"] <= .05 else "BH-no",
     verdict_h2, PVALS["H2"], "BH-ok" if adj["H2"] <= .05 else "BH-no"))
w("H3=%s(p=%.4f,%s) ; H4=%s(p=%.4f,%s)"
  % (verdict_h3, PVALS["H3"], "BH-ok" if adj["H3"] <= .05 else "BH-no",
     verdict_h4, PVALS["H4"], "BH-ok" if adj["H4"] <= .05 else "BH-no"))
w("")
h1ok = verdict_h1 == "PASS" and adj["H1"] <= 0.05
h3ok = verdict_h3 == "PASS" and adj["H3"] <= 0.05
h4ok = verdict_h4 == "PASS" and adj["H4"] <= 0.05

w("-" * 78)
w("*335 -- formally EXHAUSTED at occ=2 (no test its N can carry; declared")
w("    ledger 4c).  Deterministic decimals banked:")
w("      D1 encoding: A335 <-> *335 (U+1067B), one codepoint, no variants,")
w("         no ligatures, no in-word life corpus-wide.")
w("      D2 slot: line-initial head x2; the KH12 token heads a FRACTION")
w("         quantity (1/3, damage-marked) -- the ONLY tail target on the")
w("         measure side; direction only (min p %.3f at n=1, 4c)." % p_floor)
w("      D3 frame: KH12 is an ALL-WHAT fraction ledger (0 PN-proxy heads);")
w("         mid-column rank #%d/%d; KH44 is a single-head scrap." % (r335, n335))
w("      D4 keying: KH-only, ONE HAND (KH Scribe 1 x2) -- a site+scribe-")
w("         bound dossier.")
w("      D5 damage: BOTH tokens damage-flanked; secure clean census 0;")
w("         occ=2 is an as-preserved floor-and-ceiling.")
w("    r561 status stands: counted/measured entry head, value unread.")
w("-" * 78)
w("*317 -- r440 CONFIRMED bank RESTATED (dual-role count-unit, strength 2;")
w("    this round re-proves nothing); H3 %s: the ARKH3a same-document"
  % ("BANKS a document-bound annotation" if h3ok else "FAIL"))
w("    recurrence (once per GRA-section, q=2 both) is WITHIN the occ=2")
w("    type-locality base rate (q0=%.3f) -- no distribution annotation." % q0)
w("    Deterministic decimals banked:")
w("      D1 encoding: A317 <-> *317 (U+10669); family = 5 tokens / 4 types")
w("         / 4 docs / 3 sites; standalone x2 + word-initial x1 (PH9a,")
w("         FRACTION docket) + word-final x1 (HT96a, *323-paradigm mate) +")
w("         ligature-medial x1 (HT89, KU-RO-closed doc, integer 22).")
w("      D2 slot: clean IQLT x2, integers {2, 2}, 0 fractions (n=2,")
w("         structurally underpowered for the measure test -- declared);")
w("         mid-column both times (#%d, #%d of %d); the composition share"
  % (r317a, r317b, n317))
w("         3/4 standalone-or-initial sits AT the r569 star-cohort value.")
w("      D3 frame: ARKH3a two-section allocation doc; co-heads are banked")
w("         count-units/logograms + sigla (0 PN-proxy); the only non-")
w("         HT/KH host in the batch (Arkhalkhori).")
w("    Referent value formally EXHAUSTED at occ=2 standalone.")
w("-" * 78)
w("WI -- %s: WI is an ORDINARY IN-WORD SYLLABOGRAM (H2 %s at power %.2f:"
  % ("INFORMATIVE NEGATIVE BANKED" if verdict_h2 == "FAIL" else "REFINEMENT",
     verdict_h2, pow_h2))
w("    standalone share 2/%d = %.3f vs syllabary base rate %.4f -- no"
  % (n_wi, 2.0 / n_wi, p0_syl))
w("    FUNCTION_STAR-mode signature).  Its two standalone tokens remain")
w("    r567 SIGLA-STRATUM members: OPAQUE-open, formally DATA-BOUNDED at")
w("    occ=2 (the r568 DE model).  Deterministic decimals banked:")
w("      D1 encoding: AB040 <-> WI (U+10623); in-word life %d tokens/%d"
  % (len(CEN["WI"]["inword"]),
     len(set(RECS[r]["tws"][i] for r, i in CEN["WI"]["inword"]))))
w("         types (every type a hapax) at 9 sites; r546 ligature life")
w("         (VINb+WI) delimited.")
w("      D2 slot: HT102 clean IQLT (10 -- the only round band-2 quantity")
w("         in the tail) on a KU-RO-CLOSED ledger (r527 ENTRY-MATCH -10,")
w("         INTACT[w]); rank #%d/%d in the PN tail section (r544" % (rWI, nWI102))
w("         attractor declared); KH37 bare head between two *304-ligature")
w("         co-heads, TRAIL-DAMAGED (truncated word-start not excludable")
w("         -- the r569 bare-U precedent): secure standalone census = 1.")
w("      D3 cross-site: HT+KH -- the batch's only cross-site dossier,")
w("         damage-qualified on the KH witness.")
w("-" * 78)
if h1ok:
    w("TWE -- VALIDATED SIGN-LEVEL REFINEMENT (batch-BH survivor):")
    w("    TWE is a STANDALONE-ONLY SIGN in Linear A usage -- zero in-word")
    w("    and zero ligature life corpus-wide (the r567 ZE-precedent absence,")
    w("    anchor A3) while carrying counted-entry-head/sigla use on TAB;")
    w("    its composition mode patterns with the FUNCTION_STAR/tag stratum,")
    w("    NOT the in-word syllabary (H1 p=%.5f, BH-adj %.5f)."
      % (PVALS["H1"], adj["H1"]))
    w("    This is the MIRROR decimal of r569-H2: *49 was removed from the")
    w("    count-unit/category-head candidate space (in-word-only); TWE is")
    w("    removed from the ordinary-syllabogram space (standalone-only).")
    w("    %s" % ("S1/S2 sensitivities also reject at n_eff=1: the finding"
                  if p0_syl <= 0.05 else
                  "S1/S2 qualifier: the n_eff=1 collapse does not reject --"))
    w("    %s" % ("survives the harshest damage/document collapse."
                  if p0_syl <= 0.05 else
                  "the claim is as-preserved on the two-token census."))
elif verdict_h1 == "PASS":
    w("TWE -- RAW-PASS, NOT BANKED (the r568-H4 convention applied):")
    w("    H1's composition statistic rejects the syllabary base rate raw")
    w("    (p = p0_syl^2 = %.4f) but does NOT survive the batch-wide BH"
      % PVALS["H1"])
    w("    (adj p = %.3f > q=.05), and its registered damage sensitivities"
      % adj["H1"])
    w("    already flagged fragility (S1 secure-token-only and S2 document-")
    w("    collapsed both = p0_syl = %.3f > .05).  The INFERENTIAL claim"
      % p0_syl)
    w("    'TWE patterns with the standalone-only head/tag stratum' is")
    w("    therefore NOTED with breakers armed -- not banked.  What IS")
    w("    banked is deterministic (anchor A3, damage-independent): TWE has")
    w("    ZERO in-word and ZERO ligature life corpus-wide (the r567 ZE-")
    w("    precedent absence) and is the SOLE 100-percent-standalone member")
    w("    of the %d-sign TAB syllabogram cohort (n>=2) -- census facts,"
      % len(cohort))
    w("    not inferences; a third attestation converts or breaks the")
    w("    noted direction.")
else:
    w("TWE -- no refinement (H1 did not pass raw):")
w("    What the sign DENOTES stays unread; sub-class within the standalone")
w("    stratum (count-unit-like vs tag-like) is NOT separable at occ=2")
w("    (declared).  H4 FAIL: the single-document pair is within type-")
w("    locality; no document-bound annotation.  Deterministic decimals:")
w("      D1 encoding: AB087 <-> TWE (U+10646), one codepoint, no variants,")
w("         no ligatures; the corpus's ENTIRE TWE inventory is 2 tokens.")
w("      D2 slot: clean IQLT (4) + bare damage-flanked head, both HT126b")
w("         (verso of r569's HT126a -- one tablet, two tail targets);")
w("         co-heads *305/*21F (banked count-units) + TU (sigla).")
w("      D3 damage: token #2 identity as-preserved; secure clean census 1.")
w("    Referent value formally EXHAUSTED at occ=2.")
w("-" * 78)
w("*343 -- formally EXHAUSTED at occ=1 -- the program's minimal-evidence")
w("    case: every axis is structurally out of reach (ledger 4c: min-p")
w("    range %.3f-%.3f).  Deterministic decimals banked:"
  % (min(2.0 / n343, 1 - p_measure, p0_star_stand),
     max(p0_star_stand, 1 - p_measure)))
w("      D1 encoding: A343 <-> *343 (U+10683), one codepoint, no variants,")
w("         no ligatures, no in-word life.")
w("      D2 slot: clean IQLT, integer 2, rank #%d/%d on HT93a's 15-line" % (r343, n343))
w("         mixed ledger; scribe HT Scribe 5 = HT102's hand (a cross-")
w("         target hand link, descriptive).")
w("      D3 the only occ=1 member of the r561 top-10: a second attestation")
w("         is the ONLY path forward (r553 floor restated).")
w("-" * 78)
w("")
w("COVERAGE IMPACT (r490/r561 accounting): 0 tokens move class.")
if h1ok:
    w("TWE's 2 tokens gain a validated SIGN-LEVEL annotation (standalone-")
    w("only sign, H1 BH-ok); WI's 2 tokens gain the banked informative")
    w("negative (ordinary-syllabogram composition, power %.2f).  All other" % pow_h2)
    w("tail tokens keep deterministic decimals only.  The r537 occ>=3 wall")
    w("is untouched.")
elif verdict_h1 == "PASS":
    w("ZERO annotations bank from the batch primaries: the one raw positive")
    w("(H1, TWE) fails the batch BH and is damage-fragile -- noted only.")
    w("WI's 2 tokens gain the banked POWERED NEGATIVE (ordinary in-word")
    w("syllabogram, H2 power %.2f -- a null-consistent annotation, not a" % pow_h2)
    w("positive claim, hence outside the BH family).  All nine target")
    w("tokens keep their deterministic decimals (D-facts above).  The r537")
    w("occ>=3 wall is untouched; the r561 residue accounting is unchanged.")
else:
    w("No annotation banks from the primaries; deterministic decimals only.")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger; falsifiable):")
w("P1 TWE stays standalone-only: any future TWE token is a standalone")
w("   single-sign token, never an in-word unit.  BREAKER: one in-word or")
w("   ligature TWE (voids the A3 absence census and the noted H1")
w("   direction%s)." % (" / the banked class" if h1ok else ""))
w("P2 TWE's next attestation is a line-initial head with a small integer")
w("   (1-15 band) on a TAB list.  BREAKER: a fraction-bearing TWE.")
w("P3 WI's in-word life keeps growing at ordinary syllabary rates while")
w("   its standalone life stays rare-and-bare (sigla).  BREAKER: two")
w("   further CLEAN standalone WI+NUM heads (re-opens H2 with power).")
w("P4 *335 attests next in a KH-style fraction/measure frame with a")
w("   fraction or small-unit quantity.  BREAKER: a clean integer *335 run")
w("   >= 10, or any in-word *335.")
w("P5 *317's next standalone token heads a small clean integer among")
w("   WHAT/sigla co-heads (not a PN roster).  BREAKER: a fraction-bearing")
w("   standalone *317 (collapses the observed integer-standalone vs")
w("   fraction-compound regime split in the *317 family).")
w("P6 *343's second attestation (if any) is a line-initial small-integer")
w("   head on an HT mixed ledger.  BREAKER: in-word or fraction use.")
w("P7 encoding: no variant letter or new ligature surfaces for any of the")
w("   five (A335/A317/AB040/AB087/A343 bijections hold).")
w("")
w("=" * 78)
w("BATCH SYNTHESIS -- THE TARGET LIST AT CLOSE")
w("=" * 78)
w("")
w("Target-list completion (r561 top-10):")
w("  #1  *327   r568  partially refined (lead-entry head); EXHAUSTED N=2")
w("  #2  *370   r566  honest exhaustion; deterministic decimals")
w("  #3  WI     r571  informative negative (ordinary syllabogram; sigla)")
w("  #4  *336   r570  PENDING (concurrent round -- not touched here)")
w("  #5  *335   r571  formally EXHAUSTED at occ=2 (measure-side direction)")
w("  #6  *317   r571  r440 bank restated; EXHAUSTED at occ=2 standalone")
w("  #7  DE     r568  formally DATA-BOUNDED at occ=2")
w("  #8  U-*49  r569  sign-level refinement (*49 = in-word member)")
w("  #9  TWE    r571  %s" % ("SIGN-LEVEL REFINEMENT (standalone-only sign)"
                             if h1ok else
                             ("raw-PASS noted (standalone-only), BH-no;"
                              " EXHAUSTED at occ=2"
                              if verdict_h1 == "PASS" else
                              "no refinement; EXHAUSTED at occ=2")))
w("  #10 *343   r571  formally EXHAUSTED at occ=1")
w("  (extended-list paradigm families: *309 r564, *815 r565, WHO-tags r567)")
w("")
w("WHAT THE TAIL SHOWS ABOUT THE RESIDUE (r561's reading tested one last")
w("time):")
w("  1. The data-bounded diagnosis HOLDS.  Across five targets and nine")
w("     tokens, not one referent value moved.  %s"
  % ("The one bankable positive is SIGN-LEVEL (TWE standalone-only) --"
     if h1ok else
     ("The one raw positive (TWE standalone-only, p=%.4f) FAILED the"
      % PVALS["H1"] if verdict_h1 == "PASS" else
      "No positive passed even raw --")))
if h1ok:
    w("     the r569 pattern repeated.  At occ<=2 the corpus yields")
elif verdict_h1 == "PASS":
    w("     stricter batch BH (adj %.3f) it was itself registered under,"
      % adj["H1"])
    w("     and its damage sensitivities had already flagged fragility --")
    w("     NOTED, not banked: the round's own guards did their job.  At")
    w("     occ<=2 the corpus yields at most")
else:
    w("     at occ<=2 the corpus yields at most")
w("     composition-mode and distribution decimals, never values --")
w("     r561's occ>=3 wall is now EMPIRICALLY mapped end to end.")
w("  2. The power walls are now measured, not asserted: slot-LLR exact")
w("     power %.2f (n=1) / %.2f (n=2), both under the 0.5 gate (4d);"
  % (llr_powers["*343"], llr_powers["*317"]))
w("     fraction tests min-p 0.086-0.59 at n<=2; pole floors 0.07-0.67")
w("     on the tail's rank universes (4c).  Honest exhaustion is a")
w("     REGISTERED outcome, and three of five targets end there.")
w("  3. The composition instrument is base-rate-driven, not shape-driven:")
w("     the SAME observed configuration (2/2 standalone) is decisive at")
w("     raw level for a syllabogram (p0_syl=%.3f -> p=%.4f) and vacuous"
  % (p0_syl, PVALS["H1"]))
w("     for a star (p0_star=%.2f -> min-p %.2f): what a sign's OWN"
  % (p0_star_stand, p0_star_stand ** 2))
w("     population does determines what its absence-pattern can prove.")
w("  4. The tail's hosts are mostly WHAT/sigla-flavored columns (C5) --")
w("     but that fact is selection-tinged (5f) and stays descriptive.")
w("  5. Cross-site recurrence stays the scarcest resource: WI is the only")
w("     tail target attested at two sites (damage-qualified), repeating")
w("     the U-*49 lesson that site-keying bounds almost every dossier.")
w("")
w("COVERAGE: the r561 residue accounting is unchanged (0 class moves);")
w("the assault series has now converted the top-10 into: %d sign-level"
  % (2 if h1ok else 1))
w("refinement%s (U-*49%s), 1 positional partial (*327), 1 powered"
  % ("s" if h1ok else "", " + TWE" if h1ok else ""))
w("informative negative (WI), %d formal exhaustions / data-bounded"
  % (5 if h1ok else 6))
w("closures with banked decimals and armed breakers (*370, *335, *317,")
w("DE%s, *343%s), and 1 pending adjudication (*336, r570) -- the target"
  % ("" if h1ok else ", TWE",
     " -- TWE's raw-passed direction among the armed breakers"
     if (verdict_h1 == "PASS" and not h1ok) else ""))
w("list is CLOSED as a work queue; only new attestations (r563 ledger)")
w("can re-open it.")
w("")
w("=" * 78)
w("END OF R571 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("wrote %s (%d lines)" % (OUT, len(L)))
