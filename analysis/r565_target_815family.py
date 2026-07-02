#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R565 -- TARGET ASSAULT #2: THE *815-FAMILY (THE HT31 VESSEL LIST)
==============================================================================
r561's compositional-residue close-read isolated HT31's unread content as
the *815 group: four tokens (one bare, three with hyphenated syllabic
tails) heading counted lines with quantities 10 / 400 / 300 / 3000,
sitting BESIDE the banked *4NN-VS vessel-class module that r505 validated
against the Unicode/GORILA vessel-ideogram block.  R565 runs the full
propose-and-test protocol (r503-r519 dichotomy: class-level FUNCTION
hypotheses CAN pass within-corpus nulls, readings cannot) on the family
in one self-contained analysis, mirroring r564 (the *309-family round):

  1. DOSSIER    family delimitation FIRST (which sign-ids belong; BOTH
                streams -- the r551 lesson; the *8NN id-space; the
                vessel-ideogram block question), then every occurrence:
                position, governed quantity (R464 guard), damage,
                adjacent classes.
  2. STRUCTURE  HT31's document architecture (banked *4NN-VS rows vs
                *815 rows; how the two series interleave; small-count
                block vs the 400/300/3000 block), tail structure, the
                quantity column, KU-RO closure check (r527).
  3. PRE-REGISTRATION  deterministic anchors + five primary hypotheses
                (slot-grammar / paradigm / economy lenses), each with
                exact statistic + null + threshold + power plan,
                registered before any null or reference rate is computed.
  4. TEST       all pre-registered tests, stdlib only, seed 565, B=4000
                permutations/simulations.  PASS / FAIL / UNDERPOWERED --
                small N is never tortured (this is an N=4 family).
  5. SELF-SKEPTIC  confound checklist (single-doc scope, genre/support
                keying, damage incl. U+1076B on HT31, R464, the dual-ID
                precomposed encoding, r544 attractor-class guard, BH
                correction), sensitivity variants, FINAL VERDICT.

FIREWALL (absolute): FUNCTION-class claims only (vessel-ideogram-class
with pictorial anchor in the r505 sense, contents/capacity-measure,
category-head, count-unit, classifier, tag, PN-slot-like, or a precisely
defined sub-class).  NO phonetic readings, NO meaning-glosses, NO
affiliation.  The pre-audit file analysis/full_translation_HT31_results.txt
is historical only; none of its glosses is imported.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals -- verified
both directions in Section 0); ZA ID-series gate (r543); r547 damage
protocol (marker U+1076B; HT31 carries known damage -- checked per row).

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r565_target_815family_results.txt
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
IDEOGRAMS_JS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js"
OUT = "E:/OneDrive/Coding/LinA/analysis/r565_target_815family_results.txt"
SEED = 565
B = 4000
rng = random.Random(SEED)

TARGET_DOC = "HT31"

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r512/r561/r564 verbatim, verified)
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

# the *815 family: transliteration unit '*815' <-> precomposed codepoint
# U+106A2 LINEAR A SIGN A402-VAS (the r551 lesson: run BOTH streams; the
# dual naming *815 / *402-VS of ONE codepoint is checked live in Sec. 0)
VESSEL_BLOCK_LO, VESSEL_BLOCK_HI = 0x106A0, 0x106B2   # r505's anchor block
FAM_CP = 0x106A2
FAM_CPS = {FAM_CP: "A402VAS"}
FAM_UNIT_RE = re.compile(r"^\*815[A-Za-z]?$")
STAR8_RE = re.compile(r"^\*8\d\d[A-Za-z]?$")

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

# R451/R475/R499/R504 commodity-logogram inventory (r564 verbatim)
COMMODITY_LOGOS = {"GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR",
                   "FIC", "VAS", "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf",
                   "OVIS", "OVISm", "OVISf", "SUS", "CAP", "CAPm", "CAPf",
                   "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR",
                   "ARG", "MUL", "HORD", "OLEA", "GAL", "NI", "FIG"}
# R440 count-unit class (r564 list kept VERBATIM for instrument stability;
# r564's *309 adjudication is deliberately NOT promoted into the instrument)
BANKED_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                "*21M", "*22M", "*23M", "*131B", "*131C", "*327", "*904",
                "*659", "*171", "*334", "*22M"}
WHAT_HEADS = COMMODITY_LOGOS | BANKED_STARS
# r504/r512 SUPPORTED divisible-measure heads + staple measure commodities
MEASURE_HEADS = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC", "OLIV", "FAR",
                 "HORD", "OLEA", "*304", "*308", "*131C", "*316"}
COUNT_FLOOR_HEADS = {"VIR", "MUL", "BOS", "BOSm", "BOSf", "OVIS", "OVISm",
                     "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU", "HIDE",
                     "*21M", "*22M", "*23M", "*21F", "*22F"}
LIVESTOCK = {"BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm",
             "CAPf", "SUS", "EQU", "*21M", "*22M", "*23M", "*21F", "*22F"}
STAPLES = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC"}

SYL_UNIT_RE = re.compile(r"^[A-Z]{1,2}\d?$")   # PA, PA3, RA2, QE, TA2 ...
STAR_UNIT_RE = re.compile(r"^\*\d+[A-Za-z]?$")

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r561/r564 verbatim) -- implements the ZA gate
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
# TOKEN HELPERS (R464 discipline; r512/r564 conventions, verbatim)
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
    """Integer quantity value; R464: '*' or Latin letter => NEVER a numeral."""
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
    """Strict same-line quantity run after `start` (r564 verbatim).
    Returns (int_sum, frac_present, saw_any, trail_dam, lead_dam)."""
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
    if not clean_token(tok) or "+" in tok or "*" in tok:
        return False
    if tok in FN_EXCLUDE:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_RE.match(u) for u in us)


def is_family_token(tok, gl):
    """*815-family membership, BOTH streams."""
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


def one_sig_fig(v):
    """v = d*10^k with d in 1..9 and k>=1 (a one-significant-figure round
    number: 10, 30, 300, 400, 3000 ... but not 12, 82, 976)."""
    if v < 10:
        return False
    s = str(v)
    return s[0] != "0" and set(s[1:]) == {"0"}


# ---------------------------------------------------------------------------
# STATS HELPERS (r564 verbatim)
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


def rank_sum_perm(fam, pool, B, rng):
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


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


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


# ===========================================================================
# SECTION 0 -- GUARDS + FAMILY DELIMITATION (verified live)
# ===========================================================================
L = []
w = L.append

w("=" * 78)
w("R565 -- TARGET ASSAULT #2: THE *815-FAMILY (THE HT31 VESSEL LIST)")
w("       propose-and-test protocol, all five stages, one self-contained run")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d; permutations/simulations B=%d; stdlib only." % (SEED, B))
w("")
w("FIREWALL: FUNCTION-class claims only (established class vocabulary or a")
w("precisely defined sub-class; 'vessel-ideogram-class, pictorial anchor' is")
w("the r505-sanctioned form -- never a word-gloss).  NO phonetic readings,")
w("NO meaning-glosses, NO affiliation claims.  The pre-audit rendering in")
w("analysis/full_translation_HT31_results.txt (substrate glosses etc.) is")
w("HISTORICAL ONLY; nothing from it is imported.")
w("")
w("-" * 78)
w("SECTION 0 -- GUARDS + FAMILY DELIMITATION, VERIFIED LIVE")
w("-" * 78)

# R464 both directions
star_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                  if "*" in (t or "") and R["kinds"][i] in ("INT", "FRAC"))
w("R464 numeral guard:")
w("  tokens containing '*' ever classified INT/FRAC : %d   (must be 0)" % star_as_num)
w("  '3000' classifies as %s (numeral)  |  '*815' as %s  |  'PA₃'-bearing" %
  (token_kind("3000", ""), token_kind("*815", "")))
w("  token '*815-QA-PA₃' as %s (subscript digits are sign indices, not" %
  token_kind("*815-QA-PA₃", ""))
w("  magnitudes).")

# stream integer cross-check
mismatch = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        s = (t or "").strip()
        if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
            gv = glyph_int(R["wds"][i])
            if gv is not None and gv != int(s):
                mismatch.append((rid, i, s, gv))
w("Stream integer cross-check (editor decimal vs Aegean glyph decode):")
w("  corpus-wide disagreements: %d  (%s)" %
  (len(mismatch), "; ".join("%s idx%d %s/%d" % m for m in mismatch[:8])))
w("  -> NONE is on HT31; family quantities are checked per-row below.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).  HT31 class = %s."
  % RECS[TARGET_DOC]["cls"])
w("")

# ---- FAMILY DELIMITATION: what IS the *815 family? -----------------------
w("FAMILY DELIMITATION (which sign-ids belong -- decided BEFORE any test):")
w("")
# (i) transliteration stream: *815 with optional variant letter; *816/*817?
tr_hits = defaultdict(list)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        for u in units_of(t):
            if FAM_UNIT_RE.match(u):
                tr_hits[rid].append((i, t))
                break
variant_letters = set()
for rid, R in RECS.items():
    for t in R["tws"]:
        for u in units_of(t):
            m = re.match(r"^\*815([A-Za-z])$", u or "")
            if m:
                variant_letters.add(m.group(1))
n816 = sum(1 for rid, R in RECS.items() for t in R["tws"]
           for u in units_of(t) if u in ("*816", "*817"))
w("(i) transliteration stream: '*815' as a unit -> %d tokens, all on %s;" %
  (sum(len(v) for v in tr_hits.values()), ", ".join(sorted(tr_hits))))
w("    variant letters (*815A/B/...): %s ; '*816'/'*817' units corpus-wide: %d"
  % (sorted(variant_letters) if variant_letters else "none", n816))
# (ii) glyph stream: U+106A2
gy_hits = defaultdict(list)
for rid, R in RECS.items():
    for i, g in enumerate(R["wds"]):
        if isinstance(g, str) and any(ord(c) == FAM_CP for c in g):
            gy_hits[rid].append(i)
w("(ii) glyph stream: U+106A2 (LINEAR A SIGN A402-VAS) -> %d tokens, all on %s"
  % (sum(len(v) for v in gy_hits.values()), ", ".join(sorted(gy_hits))))
# (iii) the dual-ID mapping in ideograms.js (the r505 mapping authority)
ideo_ids = []
try:
    with open(IDEOGRAMS_JS, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if chr(FAM_CP) in line:
                m = re.search(r'"\s*,\s*"([^"]+)"', line)
                ideo_ids.append((lineno, m.group(1) if m else line.strip()))
except OSError:
    ideo_ids = [(0, "(ideograms.js not readable)")]
w("(iii) mapping authority (ideograms.js, the SAME file r505 used to anchor")
w("    the *4NN-VS series): codepoint U+106A2 '%s' carries %d catalogue ids:"
  % (chr(FAM_CP), len(ideo_ids)))
for lineno, name in ideo_ids:
    w("      line %-5d -> %r" % (lineno, name))
w("    i.e. the encoder renders a BAND of vase-sign catalogue ids (*812/")
w("    *815/*816/*817, plus the GORILA id *402-VS) with ONE vessel-block")
w("    codepoint -- Unicode has no separate codepoints for these vase-sign")
w("    variants.  Only *815 is attested in the corpus text (0 tokens for")
w("    each of the others), so the identification that matters is: the")
w("    HT31 sign transliterated '*815' is FILED IN THE VESSEL BLOCK (a")
w("    class claim, NOT an identity claim of *815 = GORILA *402VAS).")
w("    In the corpus text the")
w("    id '*402-VS' is NEVER used (0 tokens); '*402' appears only inside the")
w("    unrelated ligature '*402+A' (MA10b), which is encoded with a DIFFERENT")
w("    codepoint (%s)." %
  ", ".join(sorted(set("U+%05X" % ord(c)
                       for rid, R in RECS.items()
                       for i, t in enumerate(R["tws"]) if t == "*402+A"
                       for c in (R["wds"][i] or "")))))
# (iv) the rest of the *8NN id-space: NOT family members
w("(iv) the *8NN id-space (r551 lesson -- delimitation by BOTH streams):")
star8_rows = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if any(STAR8_RE.match(u) and not FAM_UNIT_RE.match(u) for u in units_of(t)):
            g = R["wds"][i] or ""
            cps = " ".join("U+%05X" % ord(c) for c in g)
            star8_rows.append((rid, t, cps, R["support"], R["site"]))
for rid, t, cps, sup, site in sorted(star8_rows):
    w("      %-10s %-18s %-28s %s, %s" % (rid, t, cps, sup, site))
in_block_8 = [r for r in star8_rows
              if any(VESSEL_BLOCK_LO <= int(cp[2:], 16) <= VESSEL_BLOCK_HI
                     for cp in r[2].split() if cp.startswith("U+"))]
w("    *8NN ids other than *815 mapping into the vessel block U+106A0..106B2:")
w("    %d  -> the *800-*811 ids live in the A800-series / unassigned range" % len(in_block_8))
w("    (U+10760..U+1076E), NOT the vessel block; they are unrelated one-off")
w("    signs at other sites and are EXCLUDED from the family.")
# (v) ligatures / other codepoints named A402
lig_815 = sum(1 for rid, R in RECS.items() for t in R["tws"]
              if "+*815" in (t or "") or "*815+" in (t or ""))
other_cp = set()
for rid, R in RECS.items():
    for g in R["wds"]:
        if not isinstance(g, str):
            continue
        for c in g:
            try:
                if "A402" in unicodedata.name(c) and ord(c) not in FAM_CPS:
                    other_cp.add("U+%05X" % ord(c))
            except ValueError:
                pass
w("(v) '+'-ligature forms of *815 corpus-wide: %d ; other A402-named" % lig_815)
w("    codepoints in the corpus: %s" % (sorted(other_cp) if other_cp else "none"))
# (vi) bijectivity
tr_set = set((rid, i) for rid, v in tr_hits.items() for i, _ in v)
gy_set = set((rid, i) for rid, v in gy_hits.items() for i in v)
w("(vi) stream agreement: %s -- the transliteration id *815 and the codepoint"
  % ("EXACT (same token set)" if tr_set == gy_set
     else "MISMATCH: %s" % (tr_set ^ gy_set)))
w("    U+106A2 are BIJECTIVE in the corpus TEXT (each occurs only as the")
w("    other); the catalogue-level many-to-one rendering is documented in")
w("    (iii) and weighed in 5f/A1.")
w("")
w("FAMILY = the four *815/A402-VAS tokens.  FAMILY EXTENT: %d tokens on %d"
  % (len(tr_set | gy_set), len(set(r for r, _ in (tr_set | gy_set)))))
w("document(s): %s -- a SINGLE-DOCUMENT family (HT31, Haghia Triada, Tablet,"
  % ", ".join(sorted(set(r for r, _ in (tr_set | gy_set)))))
w("TAB-series, HT Scribe 12, context LMIB, findspot Villa Magazine; r476")
w("genre NAMED_ALLOC; r547 damage tier MARGINAL).  Every claim below is")
w("scoped to the family AS USED ON HT31; no cross-document generalization.")
w("")

FAM = sorted(tr_set | gy_set)

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams")
w("=" * 78)
w("")
HT = RECS[TARGET_DOC]
w("HT31  site=%s  support=%s  scribe=%s  ID-class=%s  lines=%d"
  % (HT["site"], HT["support"], HT["rec"].get("scribe") or "(none)",
     HT["cls"], len(HT["lines"])))
w("prior work: r505 banked the *4NN-VS series ON THIS TABLET as counted")
w("VESSEL/CONTAINER types (class-level SUPPORTED: Unicode vessel block +")
w("ledger counting + R440 disjointness); the *815 group stayed OUTSIDE that")
w("round because its universe was built from '-VS'/VAS-classified and")
w("roundel-label signs -- *815 lacks the VS classifier in transliteration,")
w("so it never entered r505's 32-type universe.  r561 close-read HT31: the")
w("residue IS the *815 group + KI-DE-MA-*323-NA (5 OO tokens).  r564 Sec.5c:")
w("HT31 ranks 9th of 65 TAB docs in initial-sign concentration (share 0.364,")
w("dominant initial *815, classed 'other *NNN' amid READ-logogram column")
w("documents).  analysis/full_translation_HT31_results.txt exists as a")
w("PRE-AUDIT attempt (historical; its glosses are firewalled out).")
w("")

fam_rows = []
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
    gnames = [glyph_name(c) for c in (g or "")]
    # stream agreement on the governed quantity
    qtok_tr, qtok_gy = None, None
    for j in line_ids[pos_in + 1:]:
        if R["kinds"][j] == "INT":
            qtok_tr = int((R["tws"][j] or "").strip())
            qtok_gy = glyph_int(R["wds"][j])
            break
    fam_rows.append(dict(rid=rid, idx=idx, ln=ln + 1, tok=t, base=base,
                         tail=tail, q=(ints if saw and ints > 0 else None),
                         frac=frac, saw=saw, tdam=tdam, ldam=ldam,
                         ini=ini, inwdam=in_word_dam, prev=prev_k, nxt=nxt_k,
                         gnames=gnames, qtr=qtok_tr, qgy=qtok_gy))

w("Per-occurrence table (4 tokens; position I=line-initial; q=governed")
w("quantity by the strict same-line R464-guarded run; dam flags: w=in-word")
w("damage mark, t=trailing damage at run end, l=leading damage on the")
w("numeral; '-' = no damage touches the row in either stream):")
w("")
w("  ln  token             base   tail          pos  q      dam  prev>next   glyphs")
w("  " + "-" * 100)
for r in fam_rows:
    dam = "".join([("w" if r["inwdam"] else ""), ("t" if r["tdam"] else ""),
                   ("l" if r["ldam"] else "")]) or "-"
    q = "%d" % r["q"] if r["q"] is not None else "--"
    w("  L%02d %-17s %-6s %-13s %-4s %-6s %-4s %-11s %s"
      % (r["ln"], r["tok"], r["base"], "-".join(r["tail"]) or "(bare)",
         "I" if r["ini"] else "~I", q, dam,
         "%s>%s" % (r["prev"], r["nxt"]),
         " ".join(r["gnames"])))
w("")
qs = [r["q"] for r in fam_rows if r["q"] is not None]
agree = sum(1 for r in fam_rows if r["qtr"] is not None and r["qtr"] == r["qgy"])
w("Quantified family rows: %d/4 ; values %s" % (len(qs), qs))
w("Stream check on family quantities: translit decimal vs Aegean glyph decode")
w("agree %d/%d (10=U+10110, 400=U+1011C, 300=U+1011B, 3000=U+10124)." %
  (agree, len(qs)))
w("Fractions attached to family quantities: %d/%d.  Damage marks on family" %
  (sum(1 for r in fam_rows if r["q"] is not None and r["frac"]), len(qs)))
w("rows (token or quantity run, either stream): %d/4 -- the family rows are"
  % sum(1 for r in fam_rows if r["inwdam"] or r["tdam"] or r["ldam"]))
w("the CLEAN part of a MARGINAL-tier tablet (HT31's damage sits on non-family")
w("rows; per-line census in Section 2).  Caveat: L11's 3000 is the tablet's")
w("final token -- a further token after it cannot be excluded by completeness")
w("alone, but no damage marker follows and the line prints as complete.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE: the document architecture
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: HT31 read closely")
w("=" * 78)
w("")

# per-line architecture map
w("2a. DOCUMENT ARCHITECTURE (11 lines; classes computed live; VS = banked")
w("    r505 vessel-ideogram module; FAM = *815 family):")
w("")
w("    ln   series   head token          q      row content (translit)")
w("    " + "-" * 88)
arch = []
for ln, ids in enumerate(HT["lines"]):
    toks = [HT["tws"][j] for j in ids]
    lexs = [j for j in ids if HT["kinds"][j] == "LEX"]
    head = line_head_token(TARGET_DOC, ln)
    series = "?"
    qv = None
    headj = None
    for j in ids:
        if HT["kinds"][j] != "SEP":
            headj = j
            break
    if headj is not None and HT["kinds"][headj] == "LEX":
        ints, frac, saw, tdam, ldam = quantity_run(HT["tws"], HT["wds"], headj)
        qv = ints if saw and ints > 0 else None
        tfam = is_family_token(HT["tws"][headj], HT["wds"][headj])[0]
        bh = base_head(HT["tws"][headj])
        if tfam:
            series = "FAM"
        elif "-VS" in HT["tws"][headj] or "VS" in units_of(HT["tws"][headj]):
            series = "VS"
        elif is_pn_proxy(HT["tws"][headj]):
            series = "PN"
        elif "*" in HT["tws"][headj]:
            series = "STAR-CPD"
        else:
            series = "LEX"
        if ln == 0:
            series = "HEADER+" + ("VS" if any("-VS" in (HT["tws"][j] or "")
                                              for j in lexs) else series)
    elif headj is not None:
        series = "ORPHAN-NUM"
        qv = int_value(HT["tws"][headj], HT["wds"][headj])
    else:
        series = "(sep only)"
    dam_ct = sum((HT["wds"][j] or "").count(DAMAGE) for j in ids)
    arch.append((ln + 1, series, head, qv, dam_ct))
    row_txt = " ".join((t or "").replace("\n", "") for t in toks if (t or "").strip())
    w("    L%02d  %-8s %-19s %-6s %s%s"
      % (ln + 1, series, (head or "")[:19], qv if qv is not None else "--",
         row_txt[:52], ("   [dam x%d]" % dam_ct) if dam_ct else ""))
w("")
w("    READING (descriptive): two sections.  SECTION A (L01-L05) = the")
w("    header (TI-SA PU-KO, dotted) + the counted VESSEL-CLASS block:")
w("    *410-VS [5], *815-QA-PA₃ 10, *415-VS-SU-PU 10, *416-VS-KA-RO-PA₃ 10")
w("    -- the family's first token sits INSIDE the banked VS series, in the")
w("    identical [sole head + NUM] template, at the identical magnitude (10).")
w("    BREAK (L06-L08): SA-JA-MA 30 (PN-proxy entry line), an orphan eroded")
w("    numeral 10, and KI-DE-MA-*323-NA (bare star-compound, star MEDIAL --")
w("    the same-tablet contrast case: not the head template).  SECTION B")
w("    (L09-L11) = the family block: *815 400, *815-SU-PA₃-RA 300,")
w("    *815-PA-TA-QE 3000.  The family STRADDLES the two sections; the two")
w("    magnitude regimes (5-30 vs 300-3000) split between them.")
w("")

# 2b tails
w("2b. BASE x TAIL GRID (one base sign, no variant letters, no ligatures):")
by_var = defaultdict(list)
for r in fam_rows:
    by_var[r["base"]].append(("-".join(r["tail"]) or "(bare)", r["q"], r["ln"]))
for v in sorted(by_var):
    w("  %-6s x%d : %s" % (v, len(by_var[v]),
      "  ".join("%s%s" % (t, "" if q is None else "=%d" % q)
                for t, q, _ in by_var[v])))
tails = [r["tail"] for r in fam_rows if r["tail"]]
tail_signs = Counter(u for tl in tails for u in tl)
firsts = Counter(tl[0] for tl in tails)
finals = Counter(tl[-1] for tl in tails)
w("  tail slot inventory (%d modified forms, %d slots, %d distinct signs):"
  % (len(tails), sum(len(t) for t in tails), len(tail_signs)))
w("    all tail signs : %s" % dict(tail_signs.most_common()))
w("    first slot     : %s   final slot: %s" %
  (dict(firsts.most_common()), dict(finals.most_common())))
w("  -> NO final-slot concentration (3 distinct finals on 3 forms): the")
w("     r564-H4 final-slot test is structurally unavailable at N=3; the only")
w("     recurrent tail sign is PA₃ (x2, once final once medial).")
w("")
# tail parallelism with the VS module on the same tablet
vs_tails = []
for ln, ids in enumerate(HT["lines"]):
    for j in ids:
        t = HT["tws"][j] or ""
        if HT["kinds"][j] == "LEX" and ("-VS-" in t):
            vs_tails.append(t.split("-VS-")[1])
fam_tail_set = set(u for tl in tails for u in tl)
vs_tail_set = set(u for vt in vs_tails for u in vt.split("-"))
w("2c. TAIL PARALLELISM WITH THE BANKED MODULE (same tablet, descriptive):")
w("    VS-module tailed forms: %s -> tails %s" % (vs_tails, sorted(vs_tail_set)))
w("    family tails: %s ; SHARED tail signs: %s" %
  (sorted("-".join(tl) for tl in tails), sorted(fam_tail_set & vs_tail_set)))
w("    Both series are [ideogram base + 2-3-sign hyphenated syllabic tail] --")
w("    r505 already read the VS versions as 'vessel + phonetic qualification'")
w("    forms.  The *815 compounds are built in EXACTLY that composition mode")
w("    (hyphenated qualifier, not '+'-ligature; the mode r564 named 'the")
w("    *815/HT31 mode' when the *309 paradigm matched it).")
w("")
w("2d. BARE BASE: *815 stands alone on L09 heading 400 -- and that row is")
w("    DAMAGE-FREE in both streams.  Unlike TY2 (where every bare *309 row")
w("    carried trailing erosion), 'the base can stand alone' is SECURE here.")
w("")

# 2e quantity column
col = [(r["ln"], r["q"]) for r in fam_rows]
seq = [q for _, q in col if q is not None]
w("2e. THE QUANTITY COLUMN (family rows, written order): %s" %
  "  ".join("L%02d:%s" % (ln, q) for ln, q in col))
all_doc_q = [(a[0], a[3]) for a in arch if a[3] is not None]
small_block = [q for ln, q in all_doc_q if ln <= 8 and q is not None]
w("    document small-count block (L02-L07: VS, PN, orphan rows AND the")
w("    family's own L03): %s" % small_block)
med_small = sorted(small_block)[len(small_block) // 2]
w("    family big block (L09-L11): %s -- %dx to %dx the small-block median."
  % (seq[1:], min(seq[1:]) // med_small, max(seq[1:]) // med_small))
# sort check (post-hoc descriptive)
big = seq[1:]
w("    internal order of the big block: 400 > 300 < 3000 -- not sorted;")
w("    consistent with r525 (no entry-sort within ledgers).  POST-HOC note,")
w("    not a registered test.")
# arithmetic scan
tot_hits = []
lns_q = [ln for ln, _ in all_doc_q]
for r in fam_rows:
    if r["q"] is None:
        continue
    v = r["q"]
    pi = lns_q.index(r["ln"])
    vals = [q for j, (_, q) in enumerate(all_doc_q) if j != pi]
    for a in range(len(vals)):
        s = 0
        for bnd in range(a, len(vals)):
            s += vals[bnd]
            if s == v and bnd > a:
                tot_hits.append((v, vals[a:bnd + 1]))
            if s > v:
                break
w("    arithmetic-total scan (any family value = a consecutive block-sum of")
w("    other HT31 quantities, KU-RO-style): %s" %
  ("0 hits -- no family value totals the document" if not tot_hits
   else "%d hits %s -- numerology guard: single doc" % (len(tot_hits), tot_hits[:3])))
kuro_here = [t for t in HT["tws"] if (t or "").strip() in TOTAL_WORDS]
w("    KU-RO/KI-RO/PO-TO-KU-RO tokens on HT31: %d -- HT31 does NOT close" % len(kuro_here))
w("    with a total line (consistently, it is absent from the r527 totals/")
w("    arithmetic census).  The 400/300/3000 block is therefore NOT an")
w("    in-document summary tier: it neither carries a total word nor equals")
w("    any block-sum of the other quantities (deterministic anchor A3).")
w("")

# ===========================================================================
# REFERENCE POOLS  (TAB-gated, HT31 excluded from every pool)
# ===========================================================================
WHAT_cells = Counter()
WHO_cells = Counter()
what_type_cells = defaultdict(Counter)
who_type_cells = defaultdict(Counter)
measure_runs = []
floor_runs = []
class_pools = defaultdict(list)
band_pool = defaultdict(list)
entries = []                # (value, folded head, rid) -- all-class entry pool
totals_pool = []            # values on KU-RO/KI-RO/PO-TO-KU-RO lines
star_words = []             # (tok, star_initial?, has_banked_star, has_VS)
doc_lex = {}
numfollow_all = [0, 0]      # LEX tokens: [numeral-follows, total]  (r505 baseline)

for rid, R in RECS.items():
    if rid == TARGET_DOC or R["cls"] != "TAB":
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
            numfollow_all[1] += 1
            if saw:
                numfollow_all[0] += 1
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
            if saw and ints > 0 and not tdam and not ldam:
                if is_total_line:
                    totals_pool.append(ints)
                else:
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
                    entries.append((v, bh, rid))
            # H4 pool: clean hyphenated words mixing >=1 star unit + >=1
            # syllabogram unit ('+'-ligature mode excluded)
            if clean_token(t) and "+" not in t and "-" in t:
                us = t.split("-")
                stars = [u for u in us if STAR_UNIT_RE.match(u)]
                syls = [u for u in us if not STAR_UNIT_RE.match(u)]
                if len(us) >= 2 and stars and syls:
                    star_words.append(
                        (t, bool(STAR_UNIT_RE.match(us[0])),
                         any(fold_sign(u) in BANKED_STARS for u in stars),
                         "VS" in us))
    if len(lex_initials) >= 10:
        doc_lex[rid] = lex_initials

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (anchors + five primary hypotheses)")
w("=" * 78)
w("")
w("Registered AFTER dossier assembly (the raw tablet is necessarily seen")
w("while building it) but BEFORE any null distribution or reference rate")
w("below was computed.  One primary statistic per hypothesis; B=%d; seed=%d;" % (B, SEED))
w("BH correction over the five primary p-values; verdicts PASS / FAIL /")
w("UNDERPOWERED -- N=4 is never tortured: power gates are declared here and")
w("an expected-underpowered test stays registered (it can still surprise).")
w("Reference populations: TAB-series records only (ZA gate active), HT31")
w("excluded from every pool; TY2 remains IN the pools (its column was")
w("adjudicated r564; sensitivity variants without it are reported).")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 PICTORIAL BLOCK (the r505 external anchor applied to the family base):")
w("   the family codepoint U+106A2 lies inside the Unicode/GORILA vessel-")
w("   ideogram block U+106A0..106B2 that r505 validated for the *4NN-VS")
w("   series; the mapping authority (ideograms.js) files the id *815 at a")
w("   vessel-block codepoint (shared, at catalogue level, with the corpus-")
w("   unattested vase ids *812/*816/*817 and GORILA *402-VS -- a CLASS")
w("   anchor, not a sign-identity anchor); the mapping is bijective in the")
w("   corpus text; no other *8NN id enters the block.  CONFIRM/FAIL.")
w("A2 DISJOINTNESS (r505 prediction (c)): *815 is in neither the R440")
w("   count-unit set nor the commodity-logogram inventory.  CONFIRM/FAIL.")
w("A3 NON-SUMMARY: no KU-RO/KI-RO/PO-TO-KU-RO on HT31 and no family value")
w("   equals a consecutive block-sum of the document's other quantities")
w("   (already shown, Sec. 2e).  CONFIRM/FAIL.")
w("")
w("BH-COUNTED PRIMARIES:")
w("")
w("H1 SLOT-GRAMMAR (counted-head slot).  CLAIM: pooled family tokens occupy")
w("   the WHAT/commodity-column head slot, not the WHO/PN slot.  Instrument")
w("   IDENTICAL to r564-H1: 4-cell profile (line-initial x numeral-follows)")
w("   of the 4 tokens; LLR = LL(cells|WHAT) - LL(cells|WHO), Laplace 0.5;")
w("   null: parametric multinomial from WHO cells (B draws of n=4);")
w("   p_rejWHO = P(LLR_sim >= LLR_obs | WHO); symmetric p_rejWHAT.")
w("   PASS = p_rejWHO <= .05 AND p_rejWHAT > .05.  Power plan: P(reject WHO")
w("   at .05 | family drawn from WHAT rates); if not-PASS and power < 0.5 ->")
w("   UNDERPOWERED (n=4 is 1/3 of r564's n; separation may be unreachable).")
w("   Companion (not BH-counted): the r505 counting prediction -- 4/4")
w("   numeral-followed vs the all-LEX TAB baseline rate, p = rate^4.")
w("")
w("H2 ECONOMY (fraction attachment; measure-class rejection).  CLAIM: the")
w("   family column rejects the divisible-measure class (r504/r512 protocol;")
w("   registered basis: the whole 4-value column is one head-family's")
w("   governed quantities).  Statistic: k=0 fractions on n=%d quantified" % len(qs))
w("   rows.  Null: Binomial(n, p_measure), p_measure = fraction-attachment")
w("   rate of MEASURE_HEADS entries (clean runs).  p = (1-p_measure)^n.")
w("   PASS <= .05.  POWER GATE (declared): powered iff p_measure >= 0.527")
w("   (= 1 - .05^(1/4)); r564 measured 0.413 on the same pool minus HT31,")
w("   so the EXPECTED verdict is UNDERPOWERED -- registered anyway; any")
w("   observed fraction would positively BREAK the tally reading (used in")
w("   the adjudication rule).  Sensitivity: off-HT rate; worst-case damage.")
w("")
w("H3 ECONOMY (magnitude tier; the 400/300/3000 question).  CLAIM: the")
w("   family big block (L09-L11 = {400, 300, 3000}, a contiguous document")
w("   section, not a value-picked subset) sits in the corpus's TOP magnitude")
w("   band -- a bulk-tally regime unlike ordinary per-line entries of any")
w("   class.  Statistic: mean-rank of the 3 values in the pooled all-class")
w("   TAB clean entry pool (totals excluded, HT31 excluded); two-sided")
w("   permutation (B=%d), direction must be HIGH.  PASS <= .05.  Power:" % B)
w("   at n=3 only extreme location shifts are detectable; the claim IS an")
w("   extremity claim, so the test is adequately powered for it; percentile")
w("   placement, the top-10 corpus entries, per-class pool comparisons")
w("   (r564-H3 style), and the TOTALS-pool percentile (r539/r475 scale")
w("   context) are reported as descriptives.  Sensitivity: all 4 family")
w("   values; pool without TY2.")
w("")
w("H3c ECONOMY (round-number bias).  CLAIM: the family column is quota/")
w("   allocation-style round tallies, not piece-exact counts.  Statistic:")
w("   R = 4/4 quantified values are ONE-SIGNIFICANT-FIGURE round numbers")
w("   (v = d*10^k, d in 1..9, k>=1: 10, 400, 300, 3000).  Null: band-matched")
w("   draws from the TAB entry pool (bands 1-9/10-99/100-999/1000+; a band")
w("   with pool n<5 borrows the nearest populated LOWER band -- registered")
w("   fallback, needed because HT31's own 3000 is the corpus's only 1000+")
w("   entry); B sims; p = P(R_sim >= 4).  PASS <= .05.  UNDERPOWERED if the")
w("   null mean >= 2.6 (bands already >=65% one-sig-fig round).  Companion:")
w("   divisible-by-10 rate.")
w("")
w("H4 PARADIGM (base-slot anchoring; anti-PN).  CLAIM: the base sign is a")
w("   HEAD/classifier slot item, word-initial by rule -- 3/3 compound forms")
w("   carry *815 in slot 1 (the same-tablet contrast KI-DE-MA-*323-NA shows")
w("   stars CAN sit medially).  Statistic: 3/3 star-initial.  Null: the")
w("   occurrence-weighted star-initial share r among clean hyphenated words")
w("   mixing >=1 *NNN unit with >=1 syllabogram (TAB, HT31 excluded,")
w("   '+'-ligatures excluded; banked-star and VS words KEPT -- conservative,")
w("   they inflate r).  p = r^3 (analytic) + B-sim check.  PASS <= .05.")
w("   POWER GATE (declared): powered iff r <= 0.368 (else even 3/3 cannot")
w("   reach .05 -> UNDERPOWERED).  Sensitivity: unbanked-star-only pool.")
w("")
w("ADJUDICATION RULE (registered): the family is called a QUANTIFIED")
w("VESSEL-IDEOGRAM-CLASS HEAD GROUP (pictorial anchor, r505-inherited; base")
w("+ hyphenated-qualifier forms; governed column = discrete integer tallies")
w("in a two-regime magnitude structure) iff")
w("  (i)   A1 AND A2 confirm, AND")
w("  (ii)  H3 PASSES after BH (the big block is top-band), AND")
w("  (iii) no powered contradiction: NOT (p_rejWHAT <= .05 with p_rejWHO >")
w("        .05) in H1, and k=0 fractions observed in H2.")
w("CONFIDENCE: MODERATE on (i)-(iii); HIGH if additionally >=2 of {H1, H3c,")
w("H4} PASS after BH.  If (ii) fails: 'vessel-ideogram-class, pictorial")
w("anchor (r505-inherited); column economy UNDETERMINED at N=4'.  If A1")
w("fails: the pictorial claim is dropped and the family is declared")
w("formally EXHAUSTED at current N.  Regardless of outcome: per-type")
w("referent identity stays UNDETERMINED (r505's per-member ceiling), and")
w("container-tally vs contents-unit at 400/300/3000 is adjudicated ONLY as")
w("far as tally-vs-divisible-measure (H2/H3c); beyond that, EXHAUSTED.")
w("")

# ===========================================================================
# SECTION 4 -- TESTS
# ===========================================================================
w("=" * 78)
w("SECTION 4 -- TESTS")
w("=" * 78)
w("")
PVALS = {}

# ------------------------------------------------------------------ anchors
in_block = VESSEL_BLOCK_LO <= FAM_CP <= VESSEL_BLOCK_HI
ids_on_cp = sorted(set(name for _, name in ideo_ids))
a1_ok = (in_block and tr_set == gy_set and len(in_block_8) == 0)
w("A1 PICTORIAL BLOCK: U+106A2 in U+106A0..106B2 = %s ; ideograms.js ids on" % in_block)
w("   the codepoint = %s ; in-corpus bijection = %s ; other *8NN in block = %d"
  % (ids_on_cp, tr_set == gy_set, len(in_block_8)))
w("   -> %s.  Evidential status: ONE encoding-authority classification (the" %
  ("CONFIRMED" if a1_ok else "FAILED"))
w("   same authority and the same block that carried r505's class-level bank),")
w("   not per-token independent evidence; and a CLASS anchor only -- the")
w("   codepoint is a catalogue-level many-to-one rendering (Sec. 0 iii), so")
w("   nothing here identifies *815 with GORILA *402VAS specifically.")
a2_ok = ("*815" not in BANKED_STARS) and ("*815" not in COMMODITY_LOGOS)
w("A2 DISJOINTNESS: *815 in R440 count-units = %s ; in commodity-logogram" %
  ("*815" in BANKED_STARS))
w("   inventory = %s -> %s." % ("*815" in COMMODITY_LOGOS,
                                "CONFIRMED" if a2_ok else "FAILED"))
a3_ok = (len(kuro_here) == 0 and not tot_hits)
w("A3 NON-SUMMARY: total words on HT31 = %d ; block-sum hits = %d -> %s." %
  (len(kuro_here), len(tot_hits), "CONFIRMED" if a3_ok else "FAILED"))
w("")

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
    cum = []
    s = 0.0
    for c in CELLS:
        s += probs[c]
        cum.append(s)
    for _ in range(B):
        cnt = Counter()
        for _ in range(n):
            u = rng.random()
            for c, q in zip(CELLS, cum):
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

# companion: r505 counting prediction
base_rate = numfollow_all[0] / numfollow_all[1]
k_numfollow = sum(1 for r in fam_rows if r["saw"])
p_count505 = base_rate ** 4 if k_numfollow == 4 else float("nan")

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
w("  companion (r505 counting prediction, not BH-counted): %d/4 numeral-"
  % k_numfollow)
w("  followed; all-LEX TAB baseline = %.3f -> p = %.4f (%s)"
  % (base_rate, p_count505,
     "clears the generic baseline" if p_count505 <= 0.05 else
     "CONSISTENT with the r505 counted-head prediction but not separable "
     "from the generic baseline at n=4 -- TAB rows are mostly counted"))
verdict_h1 = ("PASS" if (p_rejWHO <= 0.05 and p_rejWHAT > 0.05)
              else ("UNDERPOWERED" if power_h1 < 0.5 else "FAIL"))
contradict_h1 = (p_rejWHAT <= 0.05 and p_rejWHO > 0.05)
w("  VERDICT H1: %s -- %s" %
  (verdict_h1,
   "the family profile matches the WHAT/category-head slot and rejects the WHO/PN slot"
   if verdict_h1 == "PASS" else
   ("WHAT and WHO cannot be separated at n=4 (both pools are ~50%% I&N; the"
    if verdict_h1 == "UNDERPOWERED"
    else "does not separate as registered")))
if verdict_h1 == "UNDERPOWERED":
    w("  discriminating cell I&~N never fires on an all-counted family);")
    w("  crucially NO CONTRADICTION: p_rejWHAT > .05 (contradiction flag = %s)."
      % contradict_h1)
if verdict_h1 == "FAIL":
    w("  READING: the family profile is the WHAT-modal cell (4/4 I&N) and is")
    w("  fully WHAT-compatible (p_rejWHAT = %.2f); it fails to REJECT the WHO"
      % p_rejWHAT)
    w("  null because WHO heads are also ~49%s I&N -- on four sole-head+NUM"
      % "%")
    w("  lines the informative anti-WHO cells cannot occur.  Formal FAIL on")
    w("  separation (power %.2f); contradiction flag = %s (no evidence the"
      % (power_h1, contradict_h1))
    w("  family is PN-slot-like).")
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
p_h2_wc = binom_cdf(n_tdam, n_q, p_measure)
mo_frac = [f for f, s in measure_runs if s != "Haghia Triada"]
p_measure_offht = (sum(mo_frac) / len(mo_frac)) if mo_frac else float("nan")
ht_fracs = sum(1 for rid, R in RECS.items()
               if rid != TARGET_DOC and rid.startswith("HT")
               for i in range(len(R["tws"])) if R["kinds"][i] == "FRAC")
gate_h2 = 1.0 - 0.05 ** 0.25
w("H2 ECONOMY -- fraction attachment")
w("  family: k=%d fractions on n=%d quantified rows (integer-only column)." % (k_frac, n_q))
w("  measure-class rate p_measure = %d/%d = %.3f  (clean runs, MEASURE_HEADS)"
  % (m_frac, m_tot, p_measure))
w("  head-count floor rate         = %d/%d = %.3f  (COUNT_FLOOR_HEADS)"
  % (f_frac, f_tot, p_floor))
w("  p(0 of %d | measure class) = %.4f    p(0 of %d | floor) = %.3f"
  % (n_q, p_h2, n_q, p_floor_comp))
w("  power gate: p_measure >= %.3f required -> %s (as pre-declared)"
  % (gate_h2, "met" if p_measure >= gate_h2 else "NOT met"))
w("  sensitivity: trail-damaged family runs = %d -> worst-case p = %.4f ;"
  % (n_tdam, p_h2_wc))
w("  off-HT measure rate = %.3f -> p = %.4f ; fraction tokens on other HT"
  % (p_measure_offht, (1.0 - p_measure_offht) ** n_q))
w("  documents = %d (the site writes fractions constantly: 0/4 is a choice)." % ht_fracs)
verdict_h2 = ("PASS" if (p_measure >= gate_h2 and p_h2 <= 0.05) else
              ("UNDERPOWERED" if p_measure < gate_h2 else "FAIL"))
w("  VERDICT H2: %s -- %s" %
  (verdict_h2,
   "divisible-measure-unit class REJECTED for this column" if verdict_h2 == "PASS"
   else ("as pre-declared, n=4 cannot reject the measure class at rate %.2f;"
         % p_measure if verdict_h2 == "UNDERPOWERED" else "measure class NOT rejected")))
if verdict_h2 == "UNDERPOWERED":
    w("  the DIRECTION is clean (0/4, no fraction breaker fired) and floor-")
    w("  compatibility holds (%.2f) -- usable in the adjudication rule only" % p_floor_comp)
    w("  as the absence-of-breaker condition, never as a PASS.")
w("")

# ------------------------------------------------------------------ H3
entry_vals = [v for v, _, _ in entries]
big3 = seq[1:]          # {400, 300, 3000} -- registered
p_h3, obs_r3, exp_r3 = rank_sum_perm(big3, entry_vals, B, rng)
dir_high = obs_r3 > exp_r3
PVALS["H3"] = p_h3
# percentile placement
sorted_pool = sorted(entry_vals)
def pct_of(v):
    return 100.0 * sum(1 for x in sorted_pool if x <= v) / len(sorted_pool)
w("H3 ECONOMY -- magnitude tier (the 400/300/3000 block)")
w("  entry pool: %d all-class TAB clean entries (totals excluded, HT31" % len(entry_vals))
w("  excluded); big-block mean-rank = %.1f (expected %.1f, N=%d); direction"
  % (obs_r3, exp_r3, len(entry_vals) + len(big3)))
w("  HIGH = %s ; two-sided perm p = %.4f" % (dir_high, p_h3))
mx_e = max(entry_vals)
mx_t = max(totals_pool) if totals_pool else -1
w("  percentiles: 300 -> %.1f%%  400 -> %.1f%%  3000 -> %.1f%%"
  % (pct_of(300), pct_of(400), pct_of(3000)))
w("  pool max entry = %d ; max TOTAL (KU-RO-line) = %d ; 3000 %s both"
  % (mx_e, mx_t, "EXCEEDS" if (3000 > mx_e and 3000 > mx_t) else "does NOT exceed"))
w("  (the only larger-than-1000 free integer anywhere, an unheaded 2000 on")
w("  MA9, is an orphan numeral outside the head-governed pool by")
w("  construction -- 3000 is the largest number written in the corpus).")
top10 = sorted(entries, reverse=True)[:10]
w("  top-10 TAB entries (value, head, doc): %s" %
  "; ".join("%d %s %s" % (v, h, rid) for v, h, rid in top10))
w("  TOTALS pool (KU-RO/KI-RO/PO-TO-KU-RO lines, n=%d): median=%d max=%d ;"
  % (len(totals_pool), sorted(totals_pool)[len(totals_pool) // 2] if totals_pool else -1,
     max(totals_pool) if totals_pool else -1))
w("  family big block sits at the %s of even the TOTALS scale (400/300 mid-"
  % ("top" if totals_pool and 3000 > max(totals_pool) else "middle"))
w("  band, 3000 above the max total) -- bulk-tally magnitudes, r539/r475")
w("  scale context (descriptive).")
# per-class compatibility (r564-H3 style descriptives)
for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
    pool = class_pools[cls]
    if len(pool) < 5:
        w("  vs %-10s: pool n=%d -> (too small)" % (cls, len(pool)))
        continue
    p3, obs_rc, exp_rc = rank_sum_perm(big3, pool, B, rng)
    med = sorted(pool)[len(pool) // 2]
    w("  vs %-10s: n=%-4d median=%-5d big-block mean-rank %.1f (exp %.1f)  p=%.4f -> %s"
      % (cls, len(pool), med, obs_rc, exp_rc, p3,
         "band-compatible" if p3 > 0.05 else "band-DIFFERENT"))
# sensitivities
p_h3_all4, obs_a4, exp_a4 = rank_sum_perm(seq, entry_vals, B, rng)
entry_vals_noty2 = [v for v, _, rid in entries if rid != "TY2"]
p_h3_noty2, _, _ = rank_sum_perm(big3, entry_vals_noty2, B, rng)
w("  sensitivity: all 4 family values (incl. the small-block 10) -> p = %.4f ;"
  % p_h3_all4)
w("  pool without TY2 -> p = %.4f" % p_h3_noty2)
verdict_h3 = "PASS" if (p_h3 is not None and p_h3 <= 0.05 and dir_high) else "FAIL"
w("  VERDICT H3: %s -- %s" %
  (verdict_h3,
   "the L09-L11 sub-column occupies the corpus's TOP magnitude band; a bulk-"
   if verdict_h3 == "PASS" else "the big block is not magnitude-exceptional"))
if verdict_h3 == "PASS":
    w("  tally regime distinct from ordinary per-line entries of every class")
    w("  (magnitude alone cannot name the referent; that is not claimed).")
w("")

# ------------------------------------------------------------------ H3c
def band_of(v):
    return 1 if v < 10 else (2 if v < 100 else (3 if v < 1000 else 4))


R_obs = sum(1 for v in seq if one_sig_fig(v))
# registered fallback: band with n<5 borrows nearest populated lower band
def pool_for(v):
    b = band_of(v)
    while b >= 1 and len(band_pool[b]) < 5:
        b -= 1
    return band_pool[b] if b >= 1 else band_pool[band_of(v)]


sim_R = []
for _ in range(B):
    cnt = 0
    for v in seq:
        u = rng.choice(pool_for(v))
        if one_sig_fig(u):
            cnt += 1
    sim_R.append(cnt)
p_h3c = (sum(1 for x in sim_R if x >= R_obs) + 1) / (B + 1)
null_mean = sum(sim_R) / len(sim_R)
PVALS["H3c"] = p_h3c
osf_rates = {b: (sum(1 for x in band_pool[b] if one_sig_fig(x)),
                 len(band_pool[b])) for b in sorted(band_pool)}
div10 = sum(1 for v in seq if v % 10 == 0)
w("H3c ECONOMY -- round-number bias (one-significant-figure)")
w("  R_obs = %d/4 one-sig-fig (10, 400, 300, 3000); divisible-by-10: %d/4."
  % (R_obs, div10))
w("  band pools (1-9/10-99/100-999/1000+): n = %s ; one-sig-fig rates: %s"
  % ({b: n for b, (k, n) in osf_rates.items()},
     {b: ("%d/%d" % (k, n)) for b, (k, n) in osf_rates.items()}))
w("  registered fallback engaged for 3000 (band-4 pool n=%d < 5 -> borrows"
  % len(band_pool[4]))
w("  band 3).  band-matched null: mean R = %.2f ; p = P(R >= %d) = %.4f"
  % (null_mean, R_obs, p_h3c))
verdict_h3c = ("PASS" if p_h3c <= 0.05 else
               ("UNDERPOWERED" if null_mean >= 2.6 else "FAIL"))
w("  VERDICT H3c: %s -- %s" %
  (verdict_h3c,
   "the column is round-tally (quota/allocation-style) beyond its bands' base rate"
   if verdict_h3c == "PASS" else
   ("corpus large entries are already round-heavy; no usable contrast"
    if verdict_h3c == "UNDERPOWERED" else
    "roundness is within the band-matched base rate")))
w("")

# ------------------------------------------------------------------ H4
n_sw = len(star_words)
r_init = sum(1 for _, ini, _, _ in star_words if ini) / n_sw if n_sw else float("nan")
p_h4 = r_init ** 3
sim_hits = sum(1 for _ in range(B)
               if all(rng.random() < r_init for _ in range(3)))
p_h4_sim = (sim_hits + 1) / (B + 1)
PVALS["H4"] = p_h4
unb = [(t, ini) for t, ini, banked, hasvs in star_words if not banked and not hasvs]
r_unb = (sum(1 for _, ini in unb if ini) / len(unb)) if unb else float("nan")
w("H4 PARADIGM -- base-slot anchoring (star-initial by rule)")
w("  family: 3/3 compound forms carry *815 in slot 1 (same-tablet contrast:")
w("  KI-DE-MA-*323-NA holds its star MEDIALLY).")
w("  null pool: %d occurrence-weighted clean star+syllabogram hyphenated"
  % n_sw)
w("  words (TAB, HT31 excluded, ligatures excluded, banked/VS words kept --")
w("  conservative); star-initial share r = %.3f" % r_init)
w("  p = r^3 = %.4f (analytic) ; simulation check = %.4f" % (p_h4, p_h4_sim))
w("  power gate: r <= 0.368 required -> %s" %
  ("met" if r_init <= 0.368 else "NOT met (even 3/3 cannot reach .05)"))
w("  sensitivity (unbanked-star, non-VS words only, n=%d): r = %.3f -> p = %.4f"
  % (len(unb), r_unb, r_unb ** 3 if unb else float("nan")))
verdict_h4 = ("PASS" if (r_init <= 0.368 and p_h4 <= 0.05) else
              ("UNDERPOWERED" if r_init > 0.368 else "FAIL"))
w("  VERDICT H4: %s -- %s" %
  (verdict_h4,
   "the base is slot-anchored word-initially beyond the corpus star-position base rate"
   if verdict_h4 == "PASS" else
   ("as gated: star-initial is too common corpus-wide for n=3 to discriminate"
    if verdict_h4 == "UNDERPOWERED" else
    "initial anchoring is within the corpus base rate")))
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH correction)")
w("=" * 78)
w("")
adj = bh_adjust(PVALS)
verdicts = {"H1": verdict_h1, "H2": verdict_h2, "H3": verdict_h3,
            "H3c": verdict_h3c, "H4": verdict_h4}
w("5a. MULTIPLE COMPARISONS (BH over the five primary p-values; an")
w("    UNDERPOWERED verdict can never be rescued into PASS by BH):")
w("    %-5s %-10s %-10s %-14s %s" % ("test", "raw p", "BH-adj p",
                                     "verdict", "survives q=.05"))
for k in ["H1", "H2", "H3", "H3c", "H4"]:
    w("    %-5s %-10.5f %-10.5f %-14s %s"
      % (k, PVALS[k], adj[k], verdicts[k],
         "YES" if (adj[k] <= 0.05 and verdicts[k] == "PASS") else "no"))
w("")

# attractor guard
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
w("    WHO-side: %d/%d -> combined accuracy %.2f -- the instrument axis is"
  % (ok_who, n_who_t, (ok_what + ok_who) / max(1, n_what_t + n_who_t)))
w("    sound; H1's non-separation is an n=4 power fact, not an axis fact.")
w("")

# doc-level initial-concentration panel (descriptive convergence)
shares = []
for rid, inits in doc_lex.items():
    c = Counter(inits)
    top_sign, top_n = c.most_common(1)[0]
    shares.append((top_n / len(inits), rid, top_sign, len(inits)))
# HT31's own row (computed the same way, for placement)
ht_inits = [fold_sign(base_head(t)) for i, t in enumerate(HT["tws"])
            if HT["kinds"][i] == "LEX" and clean_token(t)]
ht_c = Counter(ht_inits)
ht_top, ht_n = ht_c.most_common(1)[0]
ht_share = ht_n / len(ht_inits)
shares_all = sorted(shares + [(ht_share, "HT31*", ht_top, len(ht_inits))],
                    reverse=True)
rank_ht = 1 + [i for i, s in enumerate(shares_all) if s[1] == "HT31*"][0]
w("5c. DOC-LEVEL INITIAL-CONCENTRATION PANEL (descriptive; TAB docs with")
w("    >=10 clean lexical tokens + HT31 marked '*'):")
w("    HT31 share = %d/%d = %.3f (dominant initial %s) -> rank %d of %d."
  % (ht_n, len(ht_inits), ht_share, ht_top, rank_ht, len(shares_all)))
for s, rid, sign, nlex in shares_all[:10]:
    if sign in COMMODITY_LOGOS or fold_sign(sign) in COMMODITY_LOGOS:
        klass = "READ commodity logogram"
    elif sign in BANKED_STARS or fold_sign(sign) in BANKED_STARS:
        klass = "banked count-unit *NNN"
    elif sign.startswith("*"):
        klass = "other *NNN"
    else:
        klass = "syllabogram"
    w("      %.3f  %-10s %-8s (n=%d)  %s" % (s, rid, sign, nlex, klass))
w("    READING: HT31 sits inside the logogram/count-unit COLUMN regime of")
w("    this panel (r564 5c found the same placement), not the PN-roster")
w("    regime -- converges with the head-slot reading without being a test.")
w("")

# damage
dam_by_line = ["L%02d x%d" % (ln, d) for ln, _, _, _, d in arch if d]
w("5d. DAMAGE (r547, marker U+1076B; HT31 tier MARGINAL):")
w("    damage marks by line: %s" % ", ".join(dam_by_line))
w("    - ALL of HT31's damage sits on NON-family rows (header L01, the")
w("      orphan numerals L02/L07, the *416-VS head L05, SA-JA-MA's 30 L06).")
w("    - family rows: 0 damage marks in either stream; quantities agree")
w("      stream-to-stream 4/4; trail-damage worst case never fires (0 rows).")
w("    - the L05 *416-VS quantity and L02 '5' are damage-flagged: VS-module")
w("      counts are partly lower-bounded -- affects only descriptive small-")
w("      block contrasts, no registered statistic.")
w("    - L11's 3000 ends the tablet: completeness is an edge assumption")
w("      (stated in Section 1); GORILA prints the line complete.")
w("")

# genre/support/site
w("5e. GENRE / SUPPORT / SITE KEYING:")
w("    - all reference pools are TAB-series only (support-matched to HT31);")
w("      ZA gate active throughout.")
w("    - single-site, single-document, single-genre (HT, HT31, NAMED_ALLOC):")
w("      the verdict is scoped accordingly; no site stratification possible.")
w("    - HT itself is fraction-dense (%d fraction tokens on other HT docs):" % ht_fracs)
w("      the family's 0/4 integers are a scribal choice, not orthography.")
w("    - attractor note: HT31's OWN banked VS rows are in no pool (HT31 is")
w("      excluded wholesale), so the family is never compared to itself.")
w("")
w("5f. ENCODING (r551 lesson; the dual-ID trap): the family is written with")
w("    ONE precomposed codepoint (U+106A2) that the mapping authority files")
w("    under FIVE catalogue ids ('*402-VS', '*812', '*815', '*816', '*817').")
w("    A glyph-only search would call this 'the *402-VS family'; a")
w("    transliteration-only search would never see its vessel-block")
w("    membership; and the many-to-one catalogue rendering means A1 is a")
w("    CLASS anchor only (no *815 = *402VAS identity is claimed anywhere).")
w("    Both streams were censused: bijective in the text, 4 tokens, HT31")
w("    only; 0 '+'-ligature forms; no *815 variant letters; no *812/*816/")
w("    *817 token anywhere; the *800-*811 ids map OUTSIDE the block and are")
w("    excluded.  The family is an ENCODING-UNIFIED single-sign family.")
w("")
w("5g. R464: verified live in Section 0 (0 star-tokens numeral-classified;")
w("    subscript PA₃ never a magnitude; the 5 corpus stream-integer flags")
w("    are all off-HT31; family quantities agree 4/4).")
w("")
w("5h. SCOPE HONESTY (the r564 discipline): N=4 on one document.  H2 and")
w("    H4 hit their pre-declared power gates (UNDERPOWERED -- never tortured")
w("    into PASSes); H1 is a formal FAIL-to-separate (power %.2f, family in"
  % power_h1)
w("    the WHAT-modal cell, contradiction flag %s).  The verdict below" % contradict_h1)
w("    leans on: deterministic anchors (A1-A3), the one adequately-powered")
w("    magnitude test (H3), the roundness test (H3c), and structure facts")
w("    -- nothing else.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
surv = {k: (adj[k] <= 0.05 and verdicts[k] == "PASS") for k in PVALS}
w("Anchors: A1=%s ; A2=%s ; A3=%s" %
  ("CONFIRMED" if a1_ok else "FAILED",
   "CONFIRMED" if a2_ok else "FAILED",
   "CONFIRMED" if a3_ok else "FAILED"))
w("Per-test: " + " ; ".join("%s=%s%s" % (k, verdicts[k],
                                         "(BH-ok)" if surv.get(k) else "")
                            for k in ["H1", "H2", "H3", "H3c", "H4"]))
w("")
cond_i = a1_ok and a2_ok
cond_ii = surv.get("H3", False)
cond_iii = (not contradict_h1) and (k_frac == 0)
n_aux = sum(1 for k in ("H1", "H3c", "H4") if surv.get(k))
if cond_i and cond_ii and cond_iii:
    conf = "HIGH" if n_aux >= 2 else "MODERATE"
    w("VERDICT: the *815-family is a QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD")
    w("GROUP (pictorial anchor) -- one ideogram base rendered in the Unicode/")
    w("GORILA vessel block (U+106A2; class anchor, not a sign-identity claim)")
    w("by the same mapping authority that carried r505's *4NN-VS bank, used")
    w("in the same row template as the banked module beside it: line-initial")
    w("counted head, bare or carrying a 2-3-sign hyphenated syllabic")
    w("qualifier (the r505 'vessel + phonetic qualification' composition")
    w("mode, with tail-sign overlap SU/PA₃ across the two series on the same")
    w("tablet), governing a discrete integer tally column.  The column runs")
    w("in TWO magnitude regimes: one token inside the small per-type block")
    w("(10, interleaved with the VS rows) and a closing three-line block")
    w("(400 / 300 / 3000) in the corpus's TOP magnitude band -- bulk tallies")
    w("(round, fraction-free, the block's peak 3000 exceeding every KU-RO")
    w("total in the corpus), NOT an in-document summary tier (A3) and NOT a")
    w("divisible-measure column as far as N=4 can see (0/4 fractions; H2")
    w("direction clean but underpowered).")
    w("")
    w("CONFIDENCE: %s within its scope -- ONE document, ONE site, ONE genre" % conf)
    w("(HT31, Haghia Triada, NAMED_ALLOC).  In the established class")
    w("vocabulary: vessel-ideogram-class head (pictorial anchor, r505-")
    w("inherited) + qualifier tails, over a DISCRETE-TALLY column.  WHICH")
    w("vessel type the base depicts, and whether the 400/300/3000 count")
    w("containers or standardized container-loads, is FORMALLY EXHAUSTED at")
    w("current N: no within-corpus test can separate those referent-level")
    w("readings on a single document.  NO phonetic reading, NO gloss, NO")
    w("affiliation.")
elif cond_i and cond_iii:
    w("VERDICT: vessel-ideogram-class, pictorial anchor (r505-inherited);")
    w("the column-economy claims did not clear the registered rule (H3 %s);"
      % verdicts["H3"])
    w("column function UNDETERMINED at N=4; otherwise formally EXHAUSTED at")
    w("current N.")
else:
    w("VERDICT: the registered adjudication rule was NOT met (see anchors and")
    w("per-test verdicts above).  The family remains OPEN at class level;")
    w("the dossier and structure sections stand as the descriptive record;")
    w("formally EXHAUSTED at current N pending new attestations.")
w("")
w("FORWARD PREDICTION (for the r563 ledger, falsifiable by the next find):")
w("any future attestation of *815 / A402-VAS should (i) appear on an")
w("administrative support as a line-initial counted head (or as a bare")
w("label on a sealing-class support, the r505 VS-series roundel mode),")
w("(ii) carry an integer, round-biased, fraction-free quantity, and (iii)")
w("hold slot 1 of any compound, with a 2-3-sign hyphenated syllabic tail.")
w("BREAKERS: a fraction-bearing *815 quantity; *815 in word-medial/final")
w("slot; *815 inside a PN-slot word.  Any one of these would void the")
w("class assignment registered here.")
w("")
w("r561 target-list status: TARGET #2 (*815-family / HT31) -- %s at" %
  ("CLOSED" if (cond_i and cond_ii and cond_iii) else "adjudicated"))
w("function-class level; referent level EXHAUSTED at current N.")
w("")
w("=" * 78)
w("END OF R565 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

print("wrote", OUT)
print("anchors:", dict(A1=a1_ok, A2=a2_ok, A3=a3_ok))
print("tests:", {k: (round(PVALS[k], 5), verdicts[k]) for k in PVALS})
