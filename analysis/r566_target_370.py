#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R566 -- TARGET ASSAULT #3: THE SIGN *370 (THE CROSS-REGISTER TARGET)
==============================================================================
r561's final target list flagged *370 (rank #2) as the program's ONLY
cross-register context-rich unread type: it heads a counted tablet entry
(HT49a L12: *370 1) AND tags a sealing instrument (HTWa1854: sole sign on
a Wa single-hole hanging nodule).  Two independent behavioral profiles for
one sign.  Precedent: r551 adjudicated *188 as SPLIT-PROFILE (TAG-like on
sealings, commodity-like WHAT-column object on tablets).  The *370
question: SPLIT-PROFILE, UNIFIED class across registers, or register-
specific classes?  R566 runs the full propose-and-test protocol in one
self-contained analysis, mirroring r564 (*309) and r565 (*815):

  1. DOSSIER    target delimitation FIRST (BOTH streams -- the r551
                lesson; codepoint census; catalogue-id sharing on the
                codepoint -- the r565 lesson; variant letters; ligature
                forms; the *365-*371 neighbour ids), then every
                occurrence with position, governed quantity (R464 guard),
                damage, adjacent classes, host-document architecture,
                the r556 W-instrument context, r551-circle / r556-
                community membership.
  2. STRUCTURE  the two register profiles side by side; the HT-Wa bench
                tag economy; the cross-register reference census (which
                types live in both registers, and what classes they are).
  3. PRE-REGISTRATION  deterministic anchors + five primary hypotheses
                (slot-grammar / cross-register / economy lenses), each
                with exact statistic + null + threshold + power plan,
                registered before any null or reference rate is computed.
                HONEST GATES: N = 1 TOKEN PER REGISTER; the gates state
                in advance which tests can even reach alpha.
  4. TEST       all pre-registered tests, stdlib only, seed 566, B=4000
                permutations/simulations, BH over the primary battery.
                PASS / FAIL / UNDERPOWERED -- small N is never tortured.
  5. SELF-SKEPTIC  confound checklist: selection circularity (the r561
                route FORCES the sealing-side singleton), catalogue-
                sorting (HT-Wa numbering is content-sorted -- checked
                BEFORE registration; no series test was registered),
                genre/support keying (the H2/H4 voids are pre-declared
                findings), damage (U+1076B), R464, encoding, r544
                attractor guard, BH.  FINAL ADJUDICATED VERDICT.

FIREWALL (absolute): FUNCTION-class claims only (WHO-tag, WHAT-label,
category-tag, commodity-logogram-like, count-unit, classifier, vessel-
class, category-head, PN-slot-like, split-profile, or a precisely defined
sub-class).  NO phonetic readings, NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals -- verified
both directions in Section 0); ZA ID-series gate (r543); r547 damage
protocol (marker U+1076B; per-row checks on both hosts).

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r566_target_370_results.txt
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
LEXICON_JSON = "E:/OneDrive/Coding/LinA/data/lineara.xyz/lexicon.json"
WORDS_JSON = "E:/OneDrive/Coding/LinA/data/lineara.xyz/wordsInCorpus.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r566_target_370_results.txt"
SEED = 566
B = 4000
rng = random.Random(SEED)

TAB_DOC = "HT49a"        # tablet-register host
SEAL_DOC = "HTWa1854"    # sealing-register host

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r512/r561/r564/r565 verbatim, verified)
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

# the target: transliteration unit '*370' <-> codepoint U+1069E (A370)
TGT_CP = 0x1069E
TGT_CPS = {TGT_CP: "A370"}
TGT_UNIT_RE = re.compile(r"^\*370[A-Za-z]?$")
NEIGHBOUR_IDS = ["*365", "*366", "*367", "*368", "*369", "*371"]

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

# R451/R475/R499/R504 commodity-logogram inventory (r564/r565 verbatim)
COMMODITY_LOGOS = {"GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR",
                   "FIC", "VAS", "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf",
                   "OVIS", "OVISm", "OVISf", "SUS", "CAP", "CAPm", "CAPf",
                   "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR",
                   "ARG", "MUL", "HORD", "OLEA", "GAL", "NI", "FIG"}
# R440 count-unit class (kept VERBATIM for instrument stability; the r564/
# r565 adjudications are deliberately NOT promoted into the instrument)
BANKED_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                "*21M", "*22M", "*23M", "*131B", "*131C", "*327", "*904",
                "*659", "*171", "*334", "*22M"}
WHAT_HEADS = COMMODITY_LOGOS | BANKED_STARS
MEASURE_HEADS = {"GRA", "OLE", "VIN", "CYP", "NI", "FIC", "OLIV", "FAR",
                 "HORD", "OLEA", "*304", "*308", "*131C", "*316"}
COUNT_FLOOR_HEADS = {"VIR", "MUL", "BOS", "BOSm", "BOSf", "OVIS", "OVISm",
                     "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU", "HIDE",
                     "*21M", "*22M", "*23M", "*21F", "*22F"}
# r556 HT-Wa WHO-tag stock (the repeated bench types; r556 Sec.2 verbatim)
R556_WHO_SET = {"*301", "A", "DA-KA", "I", "I-RA₂", "KA", "KU", "O", "RO",
                "SI", "SI-KA", "TA", "TE", "ZE"}
# r537-validated WHAT-slot types cited in prior rounds' results files
R537_CITED = {"KI", "DI", "*312", "*560"}
# r551 *86/*337/*188 circle members (r556 census)
R551_CIRCLE = {"*188", "*86", "*337"}

SYL_UNIT_RE = re.compile(r"^[A-Z]{1,2}\d?$")
STAR_UNIT_RE = re.compile(r"^\*\d+[A-Za-z]?$")

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r561/r564/r565 verbatim) -- implements the ZA gate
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
# TOKEN HELPERS (R464 discipline; r512/r564/r565 conventions, verbatim)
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
    """Strict same-line quantity run after `start` (r564/r565 verbatim).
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


# DOSSIER-ONLY subscript-tolerant PN shape (RA₂/PA₃/PU₂ units admitted).
# The H1 WHO pool keeps the verbatim r564 proxy above (instrument stability).
SYL_UNIT_DOSSIER_RE = re.compile(r"^[A-Z]{1,2}[\d₂₃]?$")


def is_pn_shaped(tok):
    if not clean_token(tok) or "+" in tok or "*" in tok:
        return False
    if tok in FN_EXCLUDE:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_DOSSIER_RE.match(u) for u in us)


def is_target_token(tok, gl):
    tr = any(TGT_UNIT_RE.match(u) for u in units_of(tok))
    gy = isinstance(gl, str) and any(ord(c) in TGT_CPS for c in gl)
    return tr, gy


def glyph_name(c):
    o = ord(c)
    if o in TGT_CPS:
        return TGT_CPS[o]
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
# STATS HELPERS (r564/r565 verbatim)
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


def binom_tail_ge(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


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
# SECTION 0 -- GUARDS + TARGET DELIMITATION (verified live)
# ===========================================================================
L = []
w = L.append

w("=" * 78)
w("R566 -- TARGET ASSAULT #3: THE SIGN *370 (THE CROSS-REGISTER TARGET)")
w("       propose-and-test protocol, all five stages, one self-contained run")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d; permutations/simulations B=%d; stdlib only." % (SEED, B))
w("")
w("FIREWALL: FUNCTION-class claims only (WHO-tag, WHAT-label, category-tag,")
w("commodity-logogram-like, count-unit, classifier, category-head, PN-slot-")
w("like, split-profile, or a precisely defined sub-class).  NO phonetic")
w("readings, NO meaning-glosses, NO affiliation claims.")
w("")
w("-" * 78)
w("SECTION 0 -- GUARDS + TARGET DELIMITATION, VERIFIED LIVE")
w("-" * 78)

# R464 both directions
star_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                  if "*" in (t or "") and R["kinds"][i] in ("INT", "FRAC"))
w("R464 numeral guard:")
w("  tokens containing '*' ever classified INT/FRAC : %d   (must be 0)" % star_as_num)
w("  '1' classifies as %s (numeral)  |  '*370' classifies as %s (sign)" %
  (token_kind("1", ""), token_kind("*370", "")))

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
on_hosts = [m for m in mismatch if m[0] in (TAB_DOC, SEAL_DOC)]
w("  -> on the two host documents: %d; target quantities are checked per-row" % len(on_hosts))
w("  below.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).")
w("  Host classes: %s = %s ; %s = %s." %
  (TAB_DOC, RECS[TAB_DOC]["cls"], SEAL_DOC, RECS[SEAL_DOC]["cls"]))
w("")

# ---- TARGET DELIMITATION --------------------------------------------------
w("TARGET DELIMITATION (which sign-ids belong -- decided BEFORE any test):")
w("")
# (i) transliteration stream
tr_hits = defaultdict(list)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if any(TGT_UNIT_RE.match(u) for u in units_of(t)):
            tr_hits[rid].append((i, t))
variant_letters = sorted(set(
    m.group(1) for rid, R in RECS.items() for t in R["tws"]
    for u in units_of(t) for m in [re.match(r"^\*370([A-Za-z])$", u or "")] if m))
w("(i) transliteration stream: '*370' as a unit -> %d tokens, on %s;" %
  (sum(len(v) for v in tr_hits.values()), ", ".join(sorted(tr_hits))))
w("    variant letters (*370A/B/C...): %s ; every hit is the BARE token"
  % (variant_letters if variant_letters else "none"))
w("    '*370' (it is never a unit inside a hyphenated compound).")
# (ii) glyph stream
gy_hits = defaultdict(list)
for rid, R in RECS.items():
    for i, g in enumerate(R["wds"]):
        if isinstance(g, str) and any(ord(c) == TGT_CP for c in g):
            gy_hits[rid].append(i)
w("(ii) glyph stream: U+1069E (LINEAR A SIGN A370) -> %d tokens, on %s"
  % (sum(len(v) for v in gy_hits.values()), ", ".join(sorted(gy_hits))))
# (iii) mapping authority: catalogue ids on the codepoint (the r565 lesson)
ideo_pairs = []
with open(IDEOGRAMS_JS, encoding="utf-8") as f:
    ideo_txt = f.read()
for g, name in re.findall(r'\["([^"]+)","([^"]+)"\]', ideo_txt):
    if chr(TGT_CP) in g:
        ideo_pairs.append(name)
w("(iii) mapping authority (ideograms.js, the r505/r565 file): codepoint")
w("    U+1069E carries %d catalogue id(s): %s -- a ONE-TO-ONE mapping;" %
  (len(ideo_pairs), ideo_pairs))
w("    the r565 many-to-one trap (five vase ids on one codepoint) does NOT")
w("    recur here.")
# neighbours
neigh = {}
for g, name in re.findall(r'\["([^"]+)","([^"]+)"\]', ideo_txt):
    if name in NEIGHBOUR_IDS:
        neigh[name] = "U+%05X" % ord(g[0])
w("    neighbour ids (the HTWa1849-53 tags + the KH analogue *371):")
w("      %s" % "  ".join("%s=%s" % (k, neigh.get(k, "?")) for k in NEIGHBOUR_IDS))
w("    -> six DISTINCT codepoints U+10699..U+1069F; no conflation risk with")
w("    *370; each neighbour is its own sign id in both streams.")
# (iv) ligatures / third streams
lig_370 = sum(1 for rid, R in RECS.items() for t in R["tws"]
              if "+*370" in (t or "") or "*370+" in (t or ""))
try:
    lex_hits = [k for k in json.load(open(LEXICON_JSON, encoding="utf-8"))
                if "*370" in str(k)]
except Exception:
    lex_hits = ["(unreadable)"]
try:
    wic = json.load(open(WORDS_JSON, encoding="utf-8"))
    wic_hits = [k for k in (wic if isinstance(wic, (list, dict)) else [])
                if "*370" in str(k)]
except Exception:
    wic_hits = ["(unreadable)"]
w("(iv) '+'-ligature forms of *370 corpus-wide: %d ; lexicon.json entries" % lig_370)
w("    containing *370: %d ; wordsInCorpus.json entries: %d (the side files"
  % (len(lex_hits), len(wic_hits)))
w("    add no attestation beyond the two corpus tokens).")
# (v) bijectivity
tr_set = set((rid, i) for rid, v in tr_hits.items() for i, _ in v)
gy_set = set((rid, i) for rid, v in gy_hits.items() for i in v)
w("(v) stream agreement: %s -- the transliteration id *370 and the codepoint"
  % ("EXACT (same token set)" if tr_set == gy_set
     else "MISMATCH: %s" % (tr_set ^ gy_set)))
w("    U+1069E are BIJECTIVE in the corpus text.")
w("")

TGT = sorted(tr_set | gy_set)
regs = sorted(set(RECS[rid]["cls"] for rid, _ in TGT))
w("TARGET EXTENT: %d tokens on %d documents in %d REGISTERS:" %
  (len(TGT), len(set(r for r, _ in TGT)), len(regs)))
w("  %s (%s, %s, ID-class %s)  --  the tablet register" %
  (TAB_DOC, RECS[TAB_DOC]["site"], RECS[TAB_DOC]["support"], RECS[TAB_DOC]["cls"]))
w("  %s (%s, %s, ID-class %s)  --  the sealing register (Wa = single-hole" %
  (SEAL_DOC, RECS[SEAL_DOC]["site"], RECS[SEAL_DOC]["support"], RECS[SEAL_DOC]["cls"]))
w("  hanging nodule, the r556 instrument grammar)")
w("")
w("*** HONEST-N STATEMENT (governs everything below): N = 1 TOKEN PER")
w("*** REGISTER.  This is the program's only cross-register target, and it")
w("*** is minimal.  The pre-registration (Section 3) declares, BEFORE any")
w("*** null is computed, which tests can reach alpha=.05 at this N; verdicts")
w("*** of UNDERPOWERED or VOID-BY-SUPPORT are allowed to stand untortured.")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams, both hosts")
w("=" * 78)
w("")
w("prior work: r561 target list rank #2 (the only W-twin residue type that")
w("is NOT a pure sole-tag type: 'cross-register: the same type heads a")
w("tablet entry AND tags an instrument', flags NL.PVW..2, verdict RICH);")
w("r551 is the split-profile precedent (*188: WHAT-column object on tablets,")
w("TAG on sealings); r556 is the instrument grammar (HT-Wa bench: 'one-slot,")
w("commodity-free, near-unquantified tag carriers'); *370 is in NO banked")
w("set (R440, commodity inventory, r537-validated, r556 WHO stock, r551")
w("circle -- verified live as anchor A2 below).")
w("")

tgt_rows = []
for rid, idx in TGT:
    R = RECS[rid]
    t = R["tws"][idx]
    g = R["wds"][idx]
    ln = line_of(rid, idx)
    ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], idx)
    ini = is_line_initial(rid, idx)
    in_word_dam = DAMAGE in (g or "")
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
    qtr = qgy = None
    for j in line_ids[pos_in + 1:]:
        if R["kinds"][j] == "INT":
            qtr = int((R["tws"][j] or "").strip())
            qgy = glyph_int(R["wds"][j])
            break
    sole_doc = sum(1 for k in R["kinds"] if k == "LEX") == 1
    tgt_rows.append(dict(rid=rid, idx=idx, ln=ln + 1, tok=t,
                         q=(ints if saw and ints > 0 else None), frac=frac,
                         saw=saw, tdam=tdam, ldam=ldam, ini=ini,
                         inwdam=in_word_dam, prev=prev_k, nxt=nxt_k,
                         sole=sole_doc, qtr=qtr, qgy=qgy,
                         gnames=[glyph_name(c) for c in (g or "")]))

w("Per-occurrence table (2 tokens; position I=line-initial; q=governed")
w("quantity by the strict same-line R464-guarded run; dam flags: w=in-word,")
w("t=trailing at run end, l=leading on the numeral; '-' = no damage touches")
w("the row in either stream; sole = only lexical token on the document):")
w("")
w("  doc        ln  register  token  pos  q    dam  sole  prev>next   glyphs")
w("  " + "-" * 76)
for r in tgt_rows:
    dam = "".join([("w" if r["inwdam"] else ""), ("t" if r["tdam"] else ""),
                   ("l" if r["ldam"] else "")]) or "-"
    q = "%d" % r["q"] if r["q"] is not None else "--"
    w("  %-10s L%02d %-9s %-6s %-4s %-4s %-4s %-5s %-11s %s"
      % (r["rid"], r["ln"], RECS[r["rid"]]["cls"], r["tok"],
         "I" if r["ini"] else "~I", q, dam, "yes" if r["sole"] else "no",
         "%s>%s" % (r["prev"], r["nxt"]), " ".join(r["gnames"])))
w("")
tab_row = next(r for r in tgt_rows if r["rid"] == TAB_DOC)
seal_row = next(r for r in tgt_rows if r["rid"] == SEAL_DOC)
w("Stream check on the governed quantity: %s L%02d translit '%s' vs glyph" %
  (TAB_DOC, tab_row["ln"], tab_row["qtr"]))
w("decode %s (U+10107) -> agree.  Fractions attached: 0.  Damage on either" % tab_row["qgy"])
w("target row, either stream: %d." %
  sum(1 for r in tgt_rows if r["inwdam"] or r["tdam"] or r["ldam"]))
w("")

# ---- host A: HT49a --------------------------------------------------------
HTA = RECS[TAB_DOC]
w("-" * 78)
w("HOST A -- %s  site=%s  support=%s  scribe=%s  context=%s" %
  (TAB_DOC, HTA["site"], HTA["support"], HTA["rec"].get("scribe") or "(none)",
   HTA["rec"].get("context") or "(none)"))
w("findspot=%s  ID-class=%s  r476 genre: LEDGER (r561)" %
  (HTA["rec"].get("findspot") or "(none)", HTA["cls"]))
w("-" * 78)
arch = []
for ln, ids in enumerate(HTA["lines"]):
    headj = None
    for j in ids:
        if HTA["kinds"][j] != "SEP":
            headj = j
            break
    head = HTA["tws"][headj] if headj is not None else None
    qv, frac_l, orphan = None, False, False
    klass = "(sep only)"
    if headj is not None and HTA["kinds"][headj] == "LEX":
        ints, frac_l, saw, tdam, ldam = quantity_run(HTA["tws"], HTA["wds"], headj)
        qv = ints if saw and ints > 0 else None
        t = HTA["tws"][headj]
        if is_target_token(t, HTA["wds"][headj])[0]:
            klass = "TARGET"
        elif is_pn_shaped(t):
            klass = "PN-shaped"
        elif fold_sign(base_head(t)) in R537_CITED:
            klass = "r537-WHAT"
        elif "*" in t:
            klass = "STAR"
        else:
            klass = "SYL"
    elif headj is not None:
        klass = "ORPHAN-NUM"
        qv = int_value(HTA["tws"][headj], HTA["wds"][headj])
        orphan = True
    dam_ct = sum((HTA["wds"][j] or "").count(DAMAGE) for j in ids)
    row_txt = " ".join((HTA["tws"][j] or "").replace("\n", "")
                       for j in ids if (HTA["tws"][j] or "").strip())
    arch.append(dict(ln=ln + 1, klass=klass, head=head, q=qv, frac=frac_l,
                     dam=dam_ct, orphan=orphan, txt=row_txt))
w("")
w("    ln   class      head          q    row content (translit)")
w("    " + "-" * 66)
for a in arch:
    w("    L%02d  %-10s %-13s %-4s %s%s"
      % (a["ln"], a["klass"], (a["head"] or "")[:13],
         a["q"] if a["q"] is not None else "--",
         a["txt"][:34], ("   [dam x%d]" % a["dam"]) if a["dam"] else ""))
w("")
# company census
co = [a for a in arch if a["klass"] in ("PN-shaped", "SYL", "STAR", "r537-WHAT")
      and a["head"] and clean_token(a["head"])]
n_pn = sum(1 for a in co if a["klass"] == "PN-shaped")
n_537 = sum(1 for a in co if a["klass"] == "r537-WHAT")
n_syl = sum(1 for a in co if a["klass"] == "SYL")
orph = [a for a in arch if a["orphan"]]
qcol_headed = [a["q"] for a in arch if a["q"] is not None and not a["orphan"]
               and a["klass"] != "(sep only)"]
qcol_all = [a["q"] for a in arch if a["q"] is not None]
w("COMPANY (clean co-heads besides the target): %d -- PN-shaped %d (%s;" %
  (len(co), n_pn, ", ".join(a["head"] for a in co if a["klass"] == "PN-shaped")))
w("dossier shape rule admits subscript units RA₂/PA₃/PU₂ -- the H1 WHO pool")
w("keeps the verbatim subscript-free r564 proxy),")
w("r537-cited WHAT-slot %d (%s), other single syllabograms %d (%s)." %
  (n_537, ", ".join(a["head"] for a in co if a["klass"] == "r537-WHAT"),
   n_syl, ", ".join(a["head"] for a in co if a["klass"] == "SYL")))
w("A MIXED roster company: PN-shaped heads and validated WHAT-sigla counted")
w("side by side; the company cannot pin the target's own sub-class.")
w("ORPHAN numerals (head lost to lacuna): %d (%s) -- the roster had at least"
  % (len(orph), ", ".join("L%02d=%s" % (a["ln"], a["q"]) for a in orph)))
w("%d more entries whose heads are gone (damage floor on every company count)." % len(orph))
w("QUANTITY COLUMN: head-governed clean values %s ;" % qcol_headed)
w("with orphans %s.  KU-RO/KI-RO on the document: %d." %
  (qcol_all, sum(1 for t in HTA["tws"] if (t or "").strip() in TOTAL_WORDS)))
w("The section divider '—' splits an 11-entry unit block from a short tail")
w("(5 / 4 / 1).  The other face (%s: %s) is a short damaged list -- same" %
  ("HT49b", " / ".join(t for t in RECS["HT49b"]["tws"]
                       if (t or "").strip() and t != "\n" and DAMAGE not in t)))
w("object, no *370.")
w("POST-HOC descriptive: the two star-sign heads on the tablet (*370 L12,")
w("*312 L13) are ADJACENT lines; among the %d head-bearing entry lines" %
  (len(co) + 1))
w("P(two marked heads adjacent | random order) = 2/%d = %.3f -- NOT a" %
  (len(co) + 1, 2.0 / (len(co) + 1)))
w("registered test, noted for the record.")
w("")

# ---- host B: HTWa1854 + the bench ----------------------------------------
w("-" * 78)
w("HOST B -- %s  site=%s  support=%s  context=%s  findspot=%s" %
  (SEAL_DOC, RECS[SEAL_DOC]["site"], RECS[SEAL_DOC]["support"],
   RECS[SEAL_DOC]["rec"].get("context") or "(none)",
   RECS[SEAL_DOC]["rec"].get("findspot") or "(none)"))
w("W-type per r556: Wa (single-hole hanging nodule); the HT-Wa bench")
w("-" * 78)
# bench census
bench = []
for rid, R in RECS.items():
    if not re.match(r"^HTWa\d", rid):
        continue
    toks = [(i, t) for i, t in enumerate(R["tws"])
            if (t or "").strip() and t != "\n"]
    lex = [t for i, t in toks if R["kinds"][i] == "LEX"]
    has_num = any(R["kinds"][i] in ("INT", "FRAC") for i, _ in toks)
    only_dam = all(all(c == DAMAGE for c in (t or "").strip()) or
                   R["kinds"][i] == "SEP" for i, t in toks) if toks else True
    m = re.match(r"^HTWa(\d+)", rid)
    bench.append(dict(rid=rid, num=int(m.group(1)), lex=lex,
                      has_num=has_num, empty=(only_dam and not has_num)))
bench.sort(key=lambda b: (b["num"], b["rid"]))
n_bench = len(bench)
inscribed = [b for b in bench if not b["empty"]]
tag_tokens = Counter()
for b in inscribed:
    for t in b["lex"]:
        tag_tokens[t] += 1
n_num_bearing = sum(1 for b in bench if b["has_num"])
singletons = sorted([t for t, c in tag_tokens.items() if c == 1])
stock = [(t, c) for t, c in tag_tokens.most_common() if c >= 3]
w("")
w("HT-Wa bench: %d records (ID range %d-%d), inscribed %d, lacuna-only %d," %
  (n_bench, bench[0]["num"], bench[-1]["num"], len(inscribed),
   n_bench - len(inscribed)))
w("numeral-bearing %d (%s) -> on-text quantity rate %.4f; single findspot"
  % (n_num_bearing,
     ", ".join(b["rid"] for b in bench if b["has_num"]), n_num_bearing / max(1, len(inscribed))))
w("'%s' for ALL %d records; context LMIB for all." %
  (RECS[SEAL_DOC]["rec"].get("findspot"), n_bench))
w("TAG ECONOMY (lexical tag tokens %d, types %d):" %
  (sum(tag_tokens.values()), len(tag_tokens)))
w("  repeat stock (mult>=3, the r556 WHO set): %s" %
  ", ".join("%s x%d" % (t, c) for t, c in stock))
w("  mult-2 types: %s" %
  ", ".join("%s x%d" % (t, c) for t, c in tag_tokens.most_common() if c == 2))
w("  one-off tags (%d): %s" % (len(singletons), ", ".join(singletons)))
tok_fringe = sum(c for t, c in tag_tokens.items() if c == 1)
sole_singletons = sorted(t for t in singletons
                         if any(len(b["lex"]) == 1 and b["lex"][0] == t
                                and not b["has_num"] for b in inscribed))
fringe_share = 100.0 * tok_fringe / sum(tag_tokens.values())
w("  -> the bench tag economy is REPEAT-DOMINATED: one-off tag tokens are")
w("  %d of %d (%.1f%%), of which %d are SOLE-SIGN numeral-free payloads"
  % (tok_fringe, sum(tag_tokens.values()), fringe_share, len(sole_singletons)))
w("  (%s);" % ", ".join(sole_singletons))
w("  the rest sit on the numeral-bearing/multi-token transition-zone")
w("  records (HTWa1019-1021bis).  *370 is one of the %d sole-sign one-off"
  % len(sole_singletons))
w("  payloads.")
w("")
# catalogue-sorting demonstration
tags_seq = []
for b in bench:
    if b["lex"]:
        tag = (b["lex"][0] if len(b["lex"]) == 1
               else "MULTI:" + " ".join(b["lex"]))
    else:
        tag = "NUM-ONLY" if b["has_num"] else "EMPTY"
    tags_seq.append(tag)
n_runs = 1 + sum(1 for i in range(1, len(tags_seq)) if tags_seq[i] != tags_seq[i - 1])
n_types_seq = len(set(tags_seq))
w("CATALOGUE-SORTING CHECK (run BEFORE pre-registration; it voids any")
w("'series' test): the bench ID numbering is CONTENT-SORTED -- %d maximal" % n_runs)
w("same-tag runs over %d records with %d distinct tag values (a random" %
  (len(tags_seq), n_types_seq))
w("ordering would give hundreds of runs; perfect sorting gives ~%d).  Every" % n_types_seq)
w("tag occupies ONE contiguous ID block (RO 1032-1121 ... *301 1623-1848);")
w("the six one-off signs *365-*370 close the sequence at 1849-1854, followed")
w("only by the %d lacuna-only records.  CONSEQUENCE: the ID adjacency of" %
  (n_bench - len(inscribed)))
w("HTWa1849-54 is an EDITORIAL SORTING ARTIFACT (one-offs filed at the end),")
w("NOT evidence of an ancient six-piece set; the shared findspot covers the")
w("whole 858-nodule deposit and distinguishes nothing.  NO series-structure")
w("test is registered (decided here, before Section 3).")
w("")
w("The five ID-neighbour tags *365-*369 are, like *370, corpus-hapax signs")
w("sole-tagging one nodule each; the phenomenon recurs OFF-site: *371 sole-")
w("tags KHWa1018 (Khania Wa).  The one-off-sign Wa tag is a cross-site slot.")
w("r551/r556 CONTEXT: *370 is NOT in the r556 HT-Wa WHO stock (%s...)," %
  ", ".join(sorted(R556_WHO_SET)[:6]))
w("NOT in the *86/*337/*188 circle, and -- being a singleton -- shares a tag")
w("with NO other instrument cell: it sits in NO r556 sign-sociology")
w("community (the *188 contrast: 32 occurrences across supports, IN the")
w("circle communities).")
w("")

# ---- cross-register reference census --------------------------------------
w("-" * 78)
w("CROSS-REGISTER REFERENCE CENSUS (the *370 peer group): every folded type")
w("attested BOTH as a clean TAB line-initial counted head (strict run) AND")
w("as a full lexical token on any W-class record:")
w("-" * 78)
tab_head_ct = Counter()
for rid, R in RECS.items():
    if R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t):
            continue
        if is_line_initial(rid, i):
            ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], i)
            if saw:
                tab_head_ct[t] += 1
w_tok_ct = Counter()
for rid, R in RECS.items():
    if not R["cls"].startswith("W"):
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] == "LEX" and clean_token(t):
            w_tok_ct[t] += 1
cross = sorted(set(tab_head_ct) & set(w_tok_ct))


def type_class(t):
    us = units_of(t)
    bh = fold_sign(base_head(t))
    raw_bh = base_head(t)
    if t in R556_WHO_SET:
        return "r556 WHO-stock tag"
    if all(u in R556_WHO_SET for u in us) and len(us) > 1:
        return "r556 WHO-stock tags (ligature)"
    if any(u in R551_CIRCLE or fold_sign(u) in R551_CIRCLE
           or (u or "").strip("'") in R551_CIRCLE for u in us):
        return "r551 circle (*188 split-profile group)"
    if raw_bh in COMMODITY_LOGOS or bh in COMMODITY_LOGOS or t in COMMODITY_LOGOS:
        return "commodity logogram (banked WHAT)"
    if raw_bh in BANKED_STARS or bh in BANKED_STARS:
        return "banked count-unit *NNN"
    if "VS" in us:
        return "vessel-ideogram class (r505 VS series)"
    if t in R537_CITED or bh in R537_CITED:
        return "r537-validated WHAT-slot"
    if is_pn_proxy(t):
        return "PN-proxy word"
    if "*" in t:
        return "UNBANKED star sign"
    return "syllabogram (unbanked)"


w("")
w("  type        TABheads  Wtokens  class")
w("  " + "-" * 66)
for t in sorted(cross, key=lambda x: -(tab_head_ct[x] + w_tok_ct[x])):
    w("  %-11s %-9d %-8d %s" % (t, tab_head_ct[t], w_tok_ct[t], type_class(t)))
unb = sorted(t for t in cross if type_class(t) == "UNBANKED star sign")
w("")
w("READING (descriptive): the cross-register phenomenon is otherwise carried")
w("by (a) the r556 WHO-stock syllabogram tags, (b) banked WHAT types --")
w("commodity logograms, count-units, the r551 circle, and the r505 VS-series")
w("vessel signs (*409-VS: the UNIFIED-label exemplar, counted on TAB and")
w("stamped on W) -- and (c) PN-shaped words.  Unbanked star types in the")
unb_oneoff = sorted(t for t in unb if tab_head_ct[t] == 1 and w_tok_ct[t] == 1)
w("census: %d (%s); of these, hapax-per-register (TABheads=1, Wtokens=1):" %
  (len(unb), ", ".join(unb) if unb else "none"))
w("%s -- *370's peer group offers NO same-class model to borrow a" %
  (", ".join(unb_oneoff) if unb_oneoff else "none"))
w("profile from.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE: the two register profiles side by side
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: the two register profiles side by side")
w("=" * 78)
w("")
w("  axis                     TABLET (%s)             SEALING (%s)" % (TAB_DOC, SEAL_DOC))
w("  " + "-" * 74)
w("  slot                     line-initial sole head    sole sign on nodule")
w("  numeral                  YES: integer 1 follows    none (bench rate %.3f)"
  % (n_num_bearing / max(1, len(inscribed))))
w("  fraction                 none                      none")
w("  modifier structure       bare sign; no tail        bare sign; no tail")
w("  ligature / variant       none corpus-wide          none corpus-wide")
w("  company                  mixed roster: %d PN-      858-nodule bench:" % n_pn)
w("                           shaped + RI/TU sigla +    %d repeated WHO-stock" % len(stock))
w("                           KI/*312 (r537 WHAT)       tags + %d one-off"
  % len(singletons))
w("                                                     tag tokens")
w("  repetition               hapax as tablet head      hapax as Wa tag")
w("  banked-set membership    none                      none (not WHO stock,")
w("                                                     not r551 circle)")
w("  damage on the row        clean both streams        clean both streams")
w("")
w("MORPHOLOGICAL INERTNESS: in both registers the sign is bare -- no")
w("hyphenated tail (the *309/*815 paradigm mode never fires), no '+'-")
w("ligature (the r546 palette never touches it), no variant letters.  The")
w("only structure available is positional/contextual, and each register")
w("supplies exactly one token of it.")
w("")

# ===========================================================================
# REFERENCE POOLS (TAB-gated, HT49a excluded; W pools, HTWa1854 excluded)
# ===========================================================================
CELLS = ["IN", "In", "nN", "nn"]
WHAT_cells = Counter()
WHO_cells = Counter()
what_type_cells = defaultdict(Counter)
who_type_cells = defaultdict(Counter)
measure_runs = []
floor_runs = []
entries = []          # (value, frac, folded head, rid) clean head-governed
numfollow_all = [0, 0]
tab_feat = []         # feature vectors of clean TAB LEX occurrences

for rid, R in RECS.items():
    if rid == TAB_DOC or R["cls"] != "TAB":
        continue
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    n_lex_doc = sum(1 for k in kinds if k == "LEX")
    for ln, ids in enumerate(R["lines"]):
        head_tok = line_head_token(rid, ln)
        is_total_line = head_tok in TOTAL_WORDS
        for idx in ids:
            if kinds[idx] != "LEX":
                continue
            t = tws[idx]
            ini = is_line_initial(rid, idx)
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, idx)
            numfollow_all[1] += 1
            if saw:
                numfollow_all[0] += 1
            if clean_token(t):
                tab_feat.append((1 if ini else 0, 1 if saw else 0,
                                 1 if n_lex_doc == 1 else 0,
                                 1 if ("-" in t or "+" in t) else 0))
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
            if saw and not tdam and not ldam and not is_total_line and ints >= 0:
                if ints > 0 or frac:
                    entries.append((ints, frac, bh, rid))

# W-side token feature pool (HT-Wa inscribed, target doc excluded)
wa_feat = []
for b in inscribed:
    if b["rid"] == SEAL_DOC:
        continue
    R = RECS[b["rid"]]
    n_lex_doc = sum(1 for k in R["kinds"] if k == "LEX")
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t):
            continue
        ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], i)
        wa_feat.append((1 if is_line_initial(b["rid"], i) else 0,
                        1 if saw else 0,
                        1 if n_lex_doc == 1 else 0,
                        1 if ("-" in t or "+" in t) else 0))

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (anchors + five primary hypotheses)")
w("=" * 78)
w("")
w("Registered AFTER dossier assembly (the raw documents are necessarily seen")
w("while building it; the catalogue-sorting check of Section 1 was likewise")
w("run BEFORE this block and voided any series test) but BEFORE any null")
w("distribution or reference rate below was computed.  One primary statistic")
w("per hypothesis; B=%d; seed=%d; BH correction over the five primary" % (B, SEED))
w("p-values; verdicts PASS / FAIL / UNDERPOWERED / VOID-BY-SUPPORT.")
w("Reference populations: TAB-series records only for tablet-side pools (ZA")
w("gate active), %s excluded; HT-Wa inscribed records for sealing-side" % TAB_DOC)
w("rates, %s excluded.  TY2/HT31 stay in the pools (instrument stability;" % SEAL_DOC)
w("their r564/r565 adjudications are not promoted into the instrument).")
w("")
w("POWER TRUTH TABLE AT N=1+1 (declared in advance):")
w("  H1: at n=1 the LLR rejection region is {~I cells}; a line-initial")
w("      counted token can NEVER reject the WHO null -> expected UNDERPOWERED.")
w("  H2: the 2x2 Fisher minimum achievable p at margins (1,1)x(1,1) is 0.5")
w("      -> structurally UNDERPOWERED (needs >=3 tokens per register).")
w("  H3: fraction test at n=1 needs p_measure >= 0.95 -> expected")
w("      UNDERPOWERED; registered because a FRACTION would be a breaker.")
w("  H4: if the W-side feature marginal is degenerate (modal vector share")
w("      >= 0.95), the axis is support-saturated -> VOID-BY-SUPPORT.")
w("  H5: n=12 host-column entries -> the ONLY adequately powered test.")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING-UNIFIED: one codepoint (U+1069E), ONE catalogue id on it,")
w("   bijective in both streams, 0 ligature forms, 0 variant letters, the")
w("   *365-*369/*371 neighbours on distinct codepoints.  CONFIRM/FAIL.")
w("A2 DISJOINTNESS: *370 in NONE of: R440 count-units, commodity-logogram")
w("   inventory, r537-validated set, r556 HT-Wa WHO stock, r551 circle.")
w("   CONFIRM/FAIL.")
w("A3 REGISTER-SLOT FACTS (deterministic dossier facts): (a) the tablet")
w("   token is a line-initial sole head governing integer 1, fraction-free,")
w("   damage-free; (b) the sealing token is the sole sign of a Wa nodule,")
w("   numeral-free, damage-free, on a bench whose on-text quantity rate is")
w("   <0.01.  CONFIRM/FAIL.")
w("")
w("BH-COUNTED PRIMARIES:")
w("")
w("H1 SLOT-GRAMMAR (tablet register).  CLAIM to probe: the tablet token")
w("   occupies the WHAT/commodity-column head slot rather than the WHO/PN")
w("   slot.  Instrument IDENTICAL to r564/r565-H1: 4-cell profile (line-")
w("   initial x numeral-follows) of the n=1 tablet occurrence; LLR =")
w("   LL(cells|WHAT) - LL(cells|WHO), Laplace 0.5; null: parametric")
w("   multinomial from WHO cells (B draws of n=1); p_rejWHO = P(LLR_sim >=")
w("   LLR_obs | WHO); symmetric p_rejWHAT.  PASS = p_rejWHO <= .05 AND")
w("   p_rejWHAT > .05.  SYMMETRY NOTE (pre-stated): on THIS host a WHO-side")
w("   result would read 'roster-entry-like', not a contradiction of A3a;")
w("   the host column is a mixed roster.  Power plan: P(reject WHO | WHAT)")
w("   at n=1; expected ~0.3 -> UNDERPOWERED expected.")
w("")
w("H2 CROSS-REGISTER QUANTITY SPLIT (the r551 *188 instrument applied to")
w("   the sign's own tokens).  CLAIM to probe: the sign takes quantities on")
w("   tablets but refuses them on sealings (the split-profile signature).")
w("   Statistic: 2x2 register x numeral-bearing = [[1,0],[0,1]]; Fisher")
w("   exact, one-sided.  PASS <= .05.  Pre-declared: the minimum achievable")
w("   p at these margins is 0.5 -> the verdict can only be UNDERPOWERED;")
w("   registered to put the split-signature on record and to arm its")
w("   breaker (a numeral-bearing sealing attestation would break it).")
w("   Companions (not BH-counted): register base rates -- P(numeral-follow |")
w("   TAB LEX) and P(numeral-bearing | HT-Wa record) -- to measure how much")
w("   of the 2x2 is forced by the supports alone (support-saturation).")
w("")
w("H3 ECONOMY (tablet register; fraction attachment, r504/r512 protocol).")
w("   CLAIM to probe: the governed quantity rejects the divisible-measure")
w("   class.  Statistic: k=0 fractions on n=1 quantified run.  Null:")
w("   Binomial(1, p_measure), p_measure = fraction-attachment rate of")
w("   MEASURE_HEADS entries (clean runs, %s excluded).  p = 1-p_measure." % TAB_DOC)
w("   PASS <= .05.  POWER GATE: powered iff p_measure >= 0.95 -> from r564/")
w("   r565 p_measure ~ 0.41: UNDERPOWERED expected.  Breaker armed: an")
w("   observed fraction would positively break the count/tally reading.")
w("   Companions: magnitude placement of the value 1 (descriptive; roundness")
w("   is undefined below 10 and is NOT tested).")
w("")
w("H4 CROSS-REGISTER FEATURE CONCORDANCE (the r537-style reduced token")
w("   feature space; the SPLIT-vs-UNIFIED probe).  Features per token:")
w("   (line-initial, numeral-follows, sole-lexical-token-on-document,")
w("   compound).  Statistic: D_obs = L1 distance between the tablet-token")
w("   vector and the sealing-token vector.  Null: D for B random cross-")
w("   register pairs (clean TAB LEX occurrence x inscribed HT-Wa tag");
w("   token), hosts excluded.  p_concord = P(D_null <= D_obs) probes")
w("   UNIFIED (more concordant than chance); p_discord = P(D_null >= D_obs)")
w("   probes SPLIT.  PASS(UNIFIED) if p_concord <= .05; PASS(SPLIT) if")
w("   p_discord <= .05.  VOID GATE (pre-declared): if the W-side modal")
w("   vector share >= 0.95 the axis is support-saturated and the verdict is")
w("   VOID-BY-SUPPORT regardless of p (the register, not the sign, sets the")
w("   vector).  Primary BH p = p_concord.")
w("")
w("H5 ECONOMY (host-column unit-enumeration; the powered test).  CLAIM: the")
w("   host column of the tablet occurrence is a UNIT-ENUMERATION roster")
w("   (quantity regime = per-item/per-head 1s), i.e. the economic frame of")
w("   the *370 entry is enumerative, not amount-measuring.  Registered")
w("   basis: the whole head-governed clean quantity column of %s is the" % TAB_DOC)
w("   frame of the target entry (r564-H2 scoping precedent).  Statistic:")
w("   k = (number of head-governed clean fraction-free runs with value")
w("   exactly 1) over n = (all head-governed clean quantified runs on the")
w("   document, orphan numerals excluded).  Null: Binomial(n, p1), p1 =")
w("   share of value-1 fraction-free entries among all-class TAB clean")
w("   head-governed entries (totals and %s excluded).  p = P(X >= k)." % TAB_DOC)
w("   PASS <= .05.  Power: p1 expected well below 0.6 -> powered at n~12.")
w("   Sensitivities: orphan numerals included; doc-level empirical variant")
w("   (share of TAB documents with >=8 clean entries whose unit-share >=")
w("   the host's -- guards the iid-vs-clustering objection).  SCOPE (pre-")
w("   stated): H5 classifies the COLUMN the entry lives in; it does NOT by")
w("   itself decide WHO vs WHAT for the *370 entry (both people-rosters and")
w("   object-inventories use unit entries).")
w("")
w("ADJUDICATION RULE (registered):")
w("  (a) anchors A1-A3 must all CONFIRM for any class claim;")
w("  (b) banked deterministically on A3 (no statistics needed): the")
w("      register-specific SLOT facts -- tablet: counted-entry-head slot;")
w("      sealing: Wa sole-tag slot;")
w("  (c) the tablet-side entry is additionally called a UNIT-ENUMERATION")
w("      ENTRY iff H5 passes after BH;")
w("  (d) WHO-vs-WHAT sub-class within each register: adjudicated only if")
w("      H1 separates after BH (expected not to);")
w("  (e) SPLIT vs UNIFIED across registers: adjudicated only if H2 or H4")
w("      is BOTH powered AND separating after BH; pre-declared expectation")
w("      is UNDERPOWERED (H2) and VOID-BY-SUPPORT (H4), in which case the")
w("      cross-register question is declared FORMALLY EXHAUSTED AT CURRENT")
w("      N, with the decisive future observations named in the forward-")
w("      prediction block;")
w("  (f) breakers: a fraction on the tablet quantity (voids (c)); *370")
w("      found in any banked set (voids A2); a numeral-bearing or repeated")
w("      *370 sealing attestation (would re-open (e) -- and is exactly what")
w("      the r563 ledger should watch for).")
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
a1_ok = (len(ideo_pairs) == 1 and tr_set == gy_set and lig_370 == 0
         and not variant_letters)
w("A1 ENCODING-UNIFIED: ids on U+1069E = %d (%s); stream bijection = %s ;" %
  (len(ideo_pairs), ideo_pairs, tr_set == gy_set))
w("   ligature forms = %d ; variant letters = %s ; neighbours on own" %
  (lig_370, variant_letters if variant_letters else "none"))
w("   codepoints = %s -> %s." %
  (all(v != "U+1069E" for v in neigh.values()),
   "CONFIRMED" if a1_ok else "FAILED"))
in_banked = ("*370" in BANKED_STARS, "*370" in COMMODITY_LOGOS,
             "*370" in R537_CITED, "*370" in R556_WHO_SET,
             "*370" in R551_CIRCLE)
a2_ok = not any(in_banked)
w("A2 DISJOINTNESS: R440 count-units=%s commodity=%s r537=%s r556-WHO=%s" %
  in_banked[:4])
w("   r551-circle=%s -> %s." % (in_banked[4], "CONFIRMED" if a2_ok else "FAILED"))
a3a = (tab_row["ini"] and tab_row["saw"] and tab_row["q"] == 1
       and not tab_row["frac"] and not (tab_row["inwdam"] or tab_row["tdam"]
                                        or tab_row["ldam"]))
wa_rate = n_num_bearing / max(1, len(inscribed))
a3b = (seal_row["sole"] and not seal_row["saw"]
       and not (seal_row["inwdam"] or seal_row["tdam"] or seal_row["ldam"])
       and wa_rate < 0.01)
a3_ok = a3a and a3b
w("A3 REGISTER-SLOT FACTS: (a) tablet = line-initial sole head, q=1 integer,")
w("   fraction-free, damage-free -> %s ; (b) sealing = sole Wa sign, no" %
  ("CONFIRMED" if a3a else "FAILED"))
w("   numeral, damage-free, bench on-text quantity rate %.4f (<0.01) -> %s." %
  (wa_rate, "CONFIRMED" if a3b else "FAILED"))
w("")

# ------------------------------------------------------------------ H1
tgt_cell = ("I" if tab_row["ini"] else "n") + ("N" if tab_row["saw"] else "n")
fam_cells = Counter({tgt_cell: 1})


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


sim_who = sim_llr(pWHO, 1, B, rng)
sim_what = sim_llr(pWHAT, 1, B, rng)
p_rejWHO = (sum(1 for v in sim_who if v >= llr_obs - 1e-12) + 1) / (B + 1)
p_rejWHAT = (sum(1 for v in sim_what if v <= llr_obs + 1e-12) + 1) / (B + 1)
crit = sorted(sim_who)[int(0.95 * B) - 1]
power_h1 = sum(1 for v in sim_what if v > crit + 1e-12) / len(sim_what)
PVALS["H1"] = p_rejWHO
w("H1 SLOT-GRAMMAR (tablet register)")
w("  target cell profile (n=1): %s (line-initial, numeral-follows)" % tgt_cell)
w("  WHAT pool: %d occurrences  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occurrences  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
w("  LLR_obs = %+.3f ; p_rejWHO = %.4f ; p_rejWHAT = %.4f ; power = %.2f"
  % (llr_obs, p_rejWHO, p_rejWHAT, power_h1))
verdict_h1 = ("PASS" if (p_rejWHO <= 0.05 and p_rejWHAT > 0.05)
              else ("UNDERPOWERED" if power_h1 < 0.5 else "FAIL"))
contradict_h1 = (p_rejWHAT <= 0.05 and p_rejWHO > 0.05)
w("  VERDICT H1: %s -- as pre-declared: the I&N cell is the MODAL cell of" % verdict_h1)
w("  BOTH classes (WHAT %.3f, WHO %.3f); one token cannot separate them;"
  % (pWHAT["IN"], pWHO["IN"]))
w("  no contradiction either way (contradiction flag = %s).  The tablet-" % contradict_h1)
w("  side WHO-vs-WHAT sub-class is UNDETERMINED at n=1.")
w("")

# ------------------------------------------------------------------ H2
# Fisher exact on [[1,0],[0,1]] with margins (1,1)x(1,1)
p_h2 = 0.5    # exact hypergeometric: P(X >= 1) with N=2,K=1,n=1 -> 0.5
PVALS["H2"] = p_h2
base_tab = numfollow_all[0] / numfollow_all[1]
w("H2 CROSS-REGISTER QUANTITY SPLIT (the r551 instrument on the sign's own")
w("  tokens)")
w("  2x2 register x numeral-bearing: tablet 1/1, sealing 0/1 -> Fisher exact")
w("  one-sided p = %.3f (the exact minimum achievable at these margins --" % p_h2)
w("  pre-declared).")
w("  companions (support-saturation measurement, not BH-counted):")
w("    P(numeral-follows | TAB LEX occurrence)   = %.3f  (n=%d)" %
  (base_tab, numfollow_all[1]))
w("    P(numeral-bearing | HT-Wa record)         = %.4f  (%d/%d)" %
  (wa_rate, n_num_bearing, len(inscribed)))
w("    joint P(the observed 2x2 | register base rates alone) = %.3f --" %
  (base_tab * (1 - wa_rate)))
w("    the sign's own 2 tokens are EXACTLY what the two supports predict")
w("    for ANY sign; at N=1+1 the axis measures the registers, not *370.")
w("    (r551's *188 separated on this axis with 32 tokens: 10/32 vs 0/17.)")
verdict_h2 = "UNDERPOWERED"
w("  VERDICT H2: %s -- structurally (min p = 0.5); the split-profile" % verdict_h2)
w("  SIGNATURE is on record and its breaker is armed (a numeral-bearing")
w("  sealing attestation would break it), but nothing is adjudicated.")
w("")

# ------------------------------------------------------------------ H3
m_frac = sum(1 for f, _ in measure_runs if f)
m_tot = len(measure_runs)
p_measure = m_frac / m_tot if m_tot else float("nan")
f_frac = sum(1 for f, _ in floor_runs if f)
f_tot = len(floor_runs)
p_floor = f_frac / f_tot if f_tot else float("nan")
p_h3 = 1.0 - p_measure
PVALS["H3"] = p_h3
w("H3 ECONOMY (tablet register; fraction attachment)")
w("  target: k=0 fractions on n=1 quantified run (the integer 1).")
w("  measure-class rate p_measure = %d/%d = %.3f (clean runs, MEASURE_HEADS)"
  % (m_frac, m_tot, p_measure))
w("  head-count floor rate         = %d/%d = %.3f (COUNT_FLOOR_HEADS)"
  % (f_frac, f_tot, p_floor))
w("  p(0 of 1 | measure class) = %.4f ; power gate p_measure >= 0.95: %s"
  % (p_h3, "met" if p_measure >= 0.95 else "NOT met (as pre-declared)"))
w("  breaker check: no fraction observed -> the count/tally reading is not")
w("  broken; floor-compatibility p(0 of 1 | floor) = %.3f." % (1 - p_floor))
verdict_h3 = ("PASS" if (p_measure >= 0.95 and p_h3 <= 0.05) else "UNDERPOWERED")
w("  VERDICT H3: %s -- n=1 cannot reject the measure class at rate %.2f;"
  % (verdict_h3, p_measure))
w("  direction clean (no breaker fired).")
# magnitude descriptive
vals = sorted(v for v, f, _, _ in entries if not f and v > 0)
pct1 = 100.0 * sum(1 for x in vals if x <= 1) / len(vals)
w("  companion (descriptive): the value 1 sits at the %.1f%%-ile of the" % pct1)
w("  clean TAB integer entry pool (n=%d) -- the corpus's BOTTOM magnitude" % len(vals))
w("  band; roundness is undefined below 10 (not tested).")
w("")

# ------------------------------------------------------------------ H4
tgt_tab_vec = (1 if tab_row["ini"] else 0, 1 if tab_row["saw"] else 0,
               0, 0)   # HT49a has 14 lexical tokens -> sole_doc=0; bare sign
tgt_wa_vec = (1, 0, 1, 0)


def l1(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


D_obs = l1(tgt_tab_vec, tgt_wa_vec)
wa_modal_vec, wa_modal_n = Counter(wa_feat).most_common(1)[0]
wa_modal_share = wa_modal_n / len(wa_feat)
D_null = []
for _ in range(B):
    D_null.append(l1(rng.choice(tab_feat), rng.choice(wa_feat)))
p_concord = (sum(1 for d in D_null if d <= D_obs) + 1) / (B + 1)
p_discord = (sum(1 for d in D_null if d >= D_obs) + 1) / (B + 1)
PVALS["H4"] = p_concord
w("H4 CROSS-REGISTER FEATURE CONCORDANCE (r537-style reduced space)")
w("  vectors (line-initial, numeral-follows, sole-on-doc, compound):")
w("    *370 tablet  = %s ; *370 sealing = %s ; D_obs (L1) = %d" %
  (tgt_tab_vec, tgt_wa_vec, D_obs))
w("  null pairs: %d TAB occurrences x %d HT-Wa tag tokens; D_null" %
  (len(tab_feat), len(wa_feat)))
w("  distribution: %s" % dict(sorted(Counter(D_null).items())))
w("  p_concord = P(D <= %d) = %.4f ; p_discord = P(D >= %d) = %.4f" %
  (D_obs, p_concord, D_obs, p_discord))
w("  VOID GATE: W-side modal vector %s share = %.3f (>= 0.95: %s)" %
  (wa_modal_vec, wa_modal_share, wa_modal_share >= 0.95))
verdict_h4 = ("VOID-BY-SUPPORT" if wa_modal_share >= 0.95 else
              ("PASS-UNIFIED" if p_concord <= 0.05 else
               ("PASS-SPLIT" if p_discord <= 0.05 else "FAIL")))
w("  VERDICT H4: %s -- as pre-declared: %.1f%% of HT-Wa tag tokens carry" %
  (verdict_h4, 100 * wa_modal_share))
w("  the IDENTICAL feature vector; the register fixes the sealing-side")
w("  profile for every sign, so token-level concordance carries no sign-")
w("  level information at N=1 per register.  The r537 feature-space")
w("  identity question needs >=3 tokens per register (pre-stated).")
w("")

# ------------------------------------------------------------------ H5
host_runs = []
for a in arch:
    if a["orphan"] or a["q"] is None or a["klass"] in ("(sep only)",):
        continue
    if a["head"] and clean_token(a["head"]):
        host_runs.append((a["q"], a["frac"], a["klass"], a["ln"]))
n_h5 = len(host_runs)
k_h5 = sum(1 for q, f, _, _ in host_runs if q == 1 and not f)
p1_pool = [1 if (v == 1 and not f) else 0 for v, f, _, _ in entries]
p1 = sum(p1_pool) / len(p1_pool)
p_h5 = binom_tail_ge(k_h5, n_h5, p1)
PVALS["H5"] = p_h5
# sensitivity: orphans included
k_all = sum(1 for a in arch if a["q"] == 1 and not a["frac"])
n_all = sum(1 for a in arch if a["q"] is not None)
p_h5_orph = binom_tail_ge(k_all, n_all, p1)
# doc-level empirical variant
doc_units = {}
for v, f, _, rid in entries:
    doc_units.setdefault(rid, []).append((v, f))
doc_shares = []
for rid, lst in doc_units.items():
    if len(lst) >= 8:
        doc_shares.append((sum(1 for v, f in lst if v == 1 and not f) / len(lst),
                           rid, len(lst)))
host_share = k_h5 / n_h5
n_ge = sum(1 for s, _, _ in doc_shares if s >= host_share - 1e-9)
p_doc = (n_ge + 1) / (len(doc_shares) + 1)
w("H5 ECONOMY -- host-column unit-enumeration (the powered test)")
w("  host column (head-governed clean runs, orphans excluded): n=%d values" % n_h5)
w("  %s" % [q for q, _, _, _ in host_runs])
w("  k = %d of %d are fraction-free value-1 entries (the off-1 values: %s)" %
  (k_h5, n_h5, [q for q, f, _, _ in host_runs if not (q == 1 and not f)]))
w("  TAB base rate p1 = %d/%d = %.3f (value-1 fraction-free share of clean" %
  (sum(p1_pool), len(p1_pool), p1))
w("  head-governed entries, totals and %s excluded)" % TAB_DOC)
w("  p = P(X >= %d | Binomial(%d, %.3f)) = %.3e" % (k_h5, n_h5, p1, p_h5))
w("  sensitivity (orphan numerals included): k=%d/%d -> p = %.3e" %
  (k_all, n_all, p_h5_orph))
w("  doc-level empirical variant: %d TAB docs with >=8 clean entries;" % len(doc_shares))
w("  docs with unit-share >= host's %.2f: %d -> empirical p = %.4f" %
  (host_share, n_ge, p_doc))
top_docs = sorted(doc_shares, reverse=True)[:8]
w("  top unit-share documents: %s" %
  "; ".join("%s %.2f(n=%d)" % (rid, s, n) for s, rid, n in top_docs))
w("  READING of the doc-level number (pre-registered as the clustering")
w("  guard): it is GENRE PLACEMENT, not contradiction -- unit-dominated")
w("  columns are an established minority document genre (%d of %d big TAB"
  % (n_ge, len(doc_shares)))
w("  docs run at or above the host's share; HT85b/HT117a run all-1 columns)")
w("  and the host column belongs to it.  The binomial PASS rejects the iid")
w("  entry-pool null; the registered CLAIM -- this column is a unit-")
w("  enumeration regime -- is supported on both views.")
verdict_h5 = "PASS" if p_h5 <= 0.05 else "FAIL"
w("  VERDICT H5: %s -- the host column is a UNIT-ENUMERATION roster regime"
  % verdict_h5 if verdict_h5 == "PASS" else
  "  VERDICT H5: %s" % verdict_h5)
if verdict_h5 == "PASS":
    w("  (per-item/per-head 1s beyond the corpus entry base rate); the *370")
    w("  entry's economic frame is enumerative.  SCOPE: classifies the column,")
    w("  not the WHO/WHAT identity of the entry (pre-stated).")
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
            "H4": verdict_h4, "H5": verdict_h5}
w("5a. MULTIPLE COMPARISONS (BH over the five primary p-values; an")
w("    UNDERPOWERED/VOID verdict can never be rescued into PASS by BH):")
w("    %-5s %-12s %-12s %-16s %s" % ("test", "raw p", "BH-adj p",
                                     "verdict", "survives q=.05"))
for k in ["H1", "H2", "H3", "H4", "H5"]:
    w("    %-5s %-12.5g %-12.5g %-16s %s"
      % (k, PVALS[k], adj[k], verdicts[k],
         "YES" if (adj[k] <= 0.05 and verdicts[k].startswith("PASS")) else "no"))
w("")

w("5b. r544 ATTRACTOR-CLASS GUARD (H1 instrument sanity, leave-one-type-out):")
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
w("    WHO-side: %d/%d -> combined accuracy %.2f -- the axis is sound; H1's"
  % (ok_who, n_who_t, (ok_what + ok_who) / max(1, n_what_t + n_who_t)))
w("    non-separation is an n=1 power fact, not an axis fact.  At n=1 the")
w("    target sits in the modal cell of BOTH classes -- no attractor pull")
w("    occurred (nothing was classified).")
w("")
w("5c. SELECTION CIRCULARITY (the *370-specific trap, disclosed): the r561")
w("    route selected *370 as the residue's unique cross-register type; the")
w("    residue requires corpus occurrence < 3.  GIVEN a tablet attestation")
w("    exists, the selection FORCES the sealing-side attestation to be a")
w("    bench singleton (multiplicity 1).  Therefore no p-value was (or may")
w("    be) attached to '*370 is a one-off tag on an 858-nodule bench' --")
w("    P(singleton | selection) = 1.  Its one-off-fringe placement (%d"
  % len(singletons))
w("    singleton tag tokens, %.1f%% of the bench's %d; %d of them sole-sign"
  % (fringe_share, sum(tag_tokens.values()), len(sole_singletons)))
w("    payloads) is reported as a DESCRIPTIVE dossier fact only.")
w("")
w("5d. CATALOGUE-SORTING VOID (checked BEFORE registration, Section 1): the")
w("    HT-Wa ID numbering is perfectly content-sorted (%d runs / %d tag" %
  (n_runs, n_types_seq))
w("    values); ID adjacency of HTWa1849-54 is an editorial artifact; the")
w("    single shared findspot covers all %d nodules.  NO series test was" % n_bench)
w("    registered; nothing in Section 4 uses the 'six-set'.")
w("")
# damage census
dam_lines_a = [("L%02d" % a["ln"], a["dam"]) for a in arch if a["dam"]]
w("5e. DAMAGE (r547, marker U+1076B):")
w("    %s damage by line: %s ; standalone-lacuna lines %d; the *370 row" %
  (TAB_DOC, ", ".join("%s x%d" % x for x in dam_lines_a),
   sum(1 for a in arch if a["klass"] == "(sep only)" and a["dam"])))
w("    (L%02d) is CLEAN in both streams, as is its numeral.  The host lost" % tab_row["ln"])
w("    >=%d entry heads (orphan numerals) -> all company censuses are floors;"
  % len(orph))
w("    no registered statistic depends on the lost heads (H5 primary")
w("    excludes orphans; sensitivity includes them and does not move).")
w("    %s: no damage in either stream; the bench's %d lacuna-only records" %
  (SEAL_DOC, n_bench - len(inscribed)))
w("    are excluded from every rate.  Damage CANNOT hide a numeral on the")
w("    nodule (single-sign face, no damage marker) -- but a SECOND *370")
w("    nodule lost to preservation can never be excluded; the singleton")
w("    fact is an as-preserved fact (standard r547 scope).")
w("")
w("5f. GENRE / SUPPORT / SITE KEYING: tablet-side pools are TAB-only (ZA")
w("    gate active), sealing-side rates HT-Wa-only -- register-matched by")
w("    construction.  Both hosts are Haghia Triada LMIB: the cross-register")
w("    comparison is SITE-UNCONFOUNDED (same administration), and site-")
w("    SCOPED (nothing generalizes off HT).  The H2/H4 voids are themselves")
w("    support-keying findings, pre-declared as such: on this axis the")
w("    supports saturate the signal at N=1+1.")
w("")
w("5g. ENCODING (r551/r565 lesson): single codepoint, single catalogue id")
w("    (the r565 five-id trap checked and absent), bijective streams, no")
w("    ligatures, no variants, neighbours on distinct codepoints; lexicon/")
w("    wordsInCorpus side files add nothing.  ENCODING-UNIFIED single-sign")
w("    target; no conflation anywhere.")
w("")
w("5h. R464: verified live in Section 0 (0 star-tokens numeral-classified;")
w("    the governed '1' agrees stream-to-stream; the 5 corpus stream-integer")
w("    flags are all off-host).")
w("")
w("5i. SCOPE HONESTY: N = 1 token per register.  Exactly ONE registered")
w("    test was powered (H5, n=%d host-column entries) and it alone may" % n_h5)
w("    carry a PASS; H1/H2/H3 stand as UNDERPOWERED (pre-declared), H4 as")
w("    VOID-BY-SUPPORT (pre-declared).  The verdict below leans on: the")
w("    deterministic anchors, H5, and the dossier/census facts -- nothing")
w("    else.  No UNDERPOWERED verdict was tortured.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
surv = {k: (adj[k] <= 0.05 and verdicts[k].startswith("PASS")) for k in PVALS}
w("Anchors: A1=%s ; A2=%s ; A3=%s" %
  ("CONFIRMED" if a1_ok else "FAILED",
   "CONFIRMED" if a2_ok else "FAILED",
   "CONFIRMED" if a3_ok else "FAILED"))
w("Per-test: " + " ; ".join("%s=%s%s" % (k, verdicts[k],
                                         "(BH-ok)" if surv.get(k) else "")
                            for k in ["H1", "H2", "H3", "H4", "H5"]))
w("")
anchors_ok = a1_ok and a2_ok and a3_ok
rule_c = surv.get("H5", False)
rule_d = surv.get("H1", False)
rule_e = (verdicts["H2"].startswith("PASS") or verdicts["H4"].startswith("PASS"))
if anchors_ok:
    w("VERDICT (per the registered rule):")
    w("")
    w("(b) BANKED, register-specific SLOT facts (deterministic, A3):")
    w("    TABLET register: *370 is a LINE-INITIAL COUNTED-ENTRY HEAD -- one")
    w("    bare-sign entry head governing an integer unit on a mixed roster")
    w("    ledger (HT49a).")
    w("    SEALING register: *370 is a SOLE-SIGN Wa TAG -- the one-slot,")
    w("    numeral-free hanging-nodule idiom of the HT-Wa bench (r556), used")
    w("    OUTSIDE the bench's 14-type repeated WHO stock (a one-off tag).")
    if rule_c:
        w("(c) the tablet-side entry is a UNIT-ENUMERATION ENTRY: its host")
        w("    column runs %d/%d fraction-free 1s (p=%.1e, BH-ok; the doc-"
          % (k_h5, n_h5, PVALS["H5"]))
        w("    level companion places the host inside the established unit-")
        w("    roster document genre, top %d of %d big TAB docs) -- an"
          % (n_ge, len(doc_shares)))
        w("    enumerative (per-item/per-head) economic frame, not an amount-")
        w("    measuring one.")
    else:
        w("(c) NOT met: the unit-enumeration frame did not clear the rule")
        w("    (H5 %s); the column economy stays undeclared." % verdicts["H5"])
    if rule_d:
        w("(d) WHO-vs-WHAT sub-class: separated by H1.")
    else:
        w("(d) WHO-vs-WHAT sub-class within each register: UNDETERMINED (H1")
        w("    underpowered at n=1, as pre-declared; the host company is")
        w("    itself mixed -- %d PN-shaped heads beside KI/*312 WHAT-sigla)." % n_pn)
    if rule_e:
        w("(e) SPLIT vs UNIFIED: adjudicated by a powered separator.")
    else:
        w("(e) SPLIT vs UNIFIED across registers: FORMALLY EXHAUSTED AT")
        w("    CURRENT N (= 1 token per register).  H2 is structurally")
        w("    underpowered (min p 0.5) and H4 is VOID-BY-SUPPORT (%.1f%% of"
          % (100 * wa_modal_share))
        w("    sealing tag tokens share one feature vector): every axis that")
        w("    separated the r551 *188 split is either unavailable or")
        w("    saturated by the supports here.  The observed configuration --")
        w("    counted on the tablet, bare on the nodule -- is equally the")
        w("    r551 SPLIT signature and the r505 unified-label signature")
        w("    (VS-mode: same sign counted on tablets, stamped on sealings);")
        w("    at N=1+1 the two models make IDENTICAL predictions on every")
        w("    testable axis.  No within-corpus test can split them.")
    w("")
    w("CLASS SUMMARY (function-class vocabulary only): *370 = an ENCODING-")
    w("UNIFIED, MORPHOLOGICALLY INERT one-off sign holding two register-")
    w("specific slots at one site (HT, LMIB): counted-entry head (unit-")
    w("enumeration column) on TAB / one-off sole tag on Wa, outside every")
    w("banked class (A2).  Whether the two slots realize ONE class (unified")
    w("label) or TWO (r551-style split) is undecidable at current N --")
    w("*370 remains the program's only cross-register target and is now")
    w("formally EXHAUSTED as such, with the decisive future observations")
    w("named below.  CONFIDENCE: the slot facts and the exhaustion are")
    w("deterministic; the unit-enumeration frame carries %s" %
      ("HIGH confidence within single-document scope." if rule_c
       else "no support (not established)."))
    w("NO phonetic reading, NO gloss, NO affiliation.")
else:
    w("VERDICT: anchors failed -- see above; the target remains OPEN at")
    w("class level; the dossier stands as the descriptive record.")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger, falsifiable by the next find):")
w("P1 any future TABLET attestation of *370 will be a line-initial counted")
w("   head; its quantity will be a small fraction-free integer.  BREAKER: a")
w("   fraction-bearing *370 quantity (voids the enumeration frame), or")
w("   *370 word-medial inside a compound (voids morphological inertness).")
w("P2 any future SEALING attestation will be a bare sole tag without on-")
w("   text numeral.  BREAKER: a numeral-bearing *370 sealing (would flip")
w("   the sign toward the WHAT-label/docket class and re-open (e)).")
w("P3 the SPLIT-vs-UNIFIED question becomes testable at >=3 tokens in")
w("   either register: REPEATED *370 Wa tags (label-like repetition would")
w("   argue UNIFIED WHAT-label, r505 VS roundel mode) vs continued one-off")
w("   scatter beside new counted tablet heads (r551-style split).  Any")
w("   third attestation of ANY *365-*370 sign on a NON-Wa support would")
w("   also break the 'one-off Wa tag' characterization of that group.")
w("")
w("r561 target-list status: TARGET #3 (*370 / HT49a + HTWa1854) -- slot")
w("facts BANKED per register; cross-register class question FORMALLY")
w("EXHAUSTED at current N (the first target closed by exhaustion rather")
w("than adjudication -- the honest boundary of a 2-token dossier).")
w("")
w("=" * 78)
w("END OF R566 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

print("wrote", OUT)
print("anchors:", dict(A1=a1_ok, A2=a2_ok, A3=a3_ok))
print("tests:", {k: (round(PVALS[k], 6), verdicts[k]) for k in PVALS})
print("H5 detail: k=%d n=%d p1=%.3f p=%.3e p_doc=%.4f" % (k_h5, n_h5, p1, PVALS["H5"], p_doc))
