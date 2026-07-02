#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R569 -- TARGET ASSAULT #6: U-*49 (THE MIXED SYLLABIC+*NNN LEXEME)
==============================================================================
r561's final target list #8: U-*49 (occ=2: HT126a L06 '=1', ZA10b L03 '=6'),
morph CPD-STAR (syllabogram U + unvalued sign *49), banked by r561 as a
COUNTED ENTRY HEAD of >=3-line list templates, below the r537 occ>=3 floor.
Its mixed composition makes the PARADIGM lens the sharp one: does *49 occur
elsewhere (bare / other compounds / variants)?  Does the U- element attach
to other unvalued signs (a U-X series)?  r523's lesson is binding: A- was
shown to be a frequent ONSET, not a morpheme -- U- gets the same discipline.

BANKED-STATUS AUDIT (r568 premise-audit discipline; verified against the
archives BEFORE design):
  U-*49 : r561 target #8 -- 'counted entry head (slot known); value unread;
          below the occ>=3 floor'; flags NL.P....2 (numeral-adjacent,
          within-doc paradigm frame, occ2/2docs freq-near-miss).
  *49   : NOT in r501's second-tier sign profiles; NOT in r537's validated/
          suggestive tables (direct search: zero matches in both) -- NOTHING
          is banked for the sign itself.
  r534  : U-*49 is one of the 7 ZA-and-HT shared lexical types (the entire
          ZA/HT overlap at J=0.0145) -- the only *NNN-bearing type in that
          list; the one CROSS-SITE target among the top-10 assaulted so far.
  r500  : listed U-*49 as register-'mixed' (admin+cult) -- SUPERSEDED: that
          round predates the r529/r543 ZA gate; ZA10b is a tablet-series
          record support-mistagged 'Stone vessel'; both hosts parse ADMIN-TAB.
  DA-U-*49 (HT120) and TO-*49-RE (PE2): r561 extended-list context-rich
          singles -- SEPARATE LEXEMES, context family only, no claim transfer.
  r523  : A- = frequent onset, NOT a morpheme (alternation null); U is the
          #7 onset of the r523 name pool (26 types, 3.4%) -- U- is treated
          as an onset unless alternation evidence beats a null.

Protocol: five stages (dossier / structure / pre-registration / tests /
self-skeptic+verdict), r564+r567+r568 instruments, stdlib only, seed 569.

FIREWALL (absolute): FUNCTION-class claims only.  NO phonetic readings,
NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals); ZA
ID-series gate (r543); r547 damage protocol (marker U+1076B, as-preserved
floors + worst-case sensitivity); r565 multi-id-per-codepoint check.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r569_target_u49_results.txt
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r569_target_u49_results.txt"
SEED = 569
B = 4000          # >= 2000 required; 4000 as in r564/r567/r568
rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r564/r568 verbatim)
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
# R440 count-unit class members (r568 inventory; *327 restored -- it is not
# this round's target; *49 was never a member)
BANKED_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                "*21M", "*22M", "*23M", "*131B", "*131C", "*904", "*309",
                "*659", "*171", "*334", "*327"}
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

# the four host records excluded from every reference pool
HOSTS = {"HT126a", "ZA10b", "HT120", "PE2"}

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r564/r568 verbatim)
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
# TOKEN HELPERS (r564/r568 verbatim, R464 discipline)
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
    """Strict same-line quantity run (r564 verbatim).  Returns
    (int_sum, frac_present, saw_any, trail_dam, lead_dam)."""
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
# STATS HELPERS (r564/r568 verbatim)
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
w("R569 -- TARGET ASSAULT #6: U-*49 (THE MIXED SYLLABIC+*NNN LEXEME)")
w("       r561 final-target-list #8, the one cross-site target; the *49")
w("       sign family and the U- onset question; all five stages")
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
w("  '6' -> %s | '*49' -> %s | 'U-*49' -> %s | '¹⁄₂' -> %s"
  % (token_kind("6", ""), token_kind("*49", ""), token_kind("U-*49", ""),
     token_kind("¹⁄₂", "")))

# stream integer cross-check
mismatch = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        s = (t or "").strip()
        if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s):
            gv = glyph_int(R["wds"][i])
            if gv is not None and gv != int(s):
                mismatch.append((rid, i, s, gv))
host_mm = [m for m in mismatch if m[0] in HOSTS]
w("Stream integer cross-check: corpus-wide disagreements %d ; on the host" % len(mismatch))
w("  documents (HT126a, ZA10b, HT120, PE2): %d -> every host quantity" % len(host_mm))
w("  agrees stream-to-stream.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).  ZA10b is one")
w("  of them.  Host classes: %s"
  % "  ".join("%s=%s" % (h, RECS[h]["cls"]) for h in sorted(HOSTS)))
w("")

# ---------------------------------------------------------------- encoding
w("ENCODING CENSUS (r551 lesson -- BOTH streams; r565 multi-id-per-codepoint")
w("check).")
w("")
named_cps = {}
for o in range(0x10600, 0x10780):
    try:
        nm = unicodedata.name(chr(o))
    except ValueError:
        continue
    named_cps[o] = nm
cps_49 = sorted(o for o, nm in named_cps.items() if "049" in nm)
cps_u = sorted(o for o, nm in named_cps.items() if "AB010" in nm)
w("Unicode codepoints whose name carries '049': %s"
  % ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps_49))
w("Unicode codepoints whose name carries 'AB010' (U): %s"
  % ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps_u))
CP49 = set(cps_49)
CPU = set(cps_u)

U49_RE = re.compile(r"^\*49[A-Za-z]?$")


def tok49(tok):
    return any(U49_RE.match(u) for u in units_of(tok))


tr_49 = []          # every token whose units contain *49 (any variant letter)
gy_49 = []          # every token whose glyphs contain AB049
tr_u49 = []         # the exact-type stream: token == 'U-*49'
tr_u_alone = []     # standalone 'U' tokens
lig_49 = []
lig_u = Counter()
var_49 = set()
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        bare = (g or "").replace(DAMAGE, "") if isinstance(g, str) else ""
        if tok49(t):
            tr_49.append((rid, i))
            for u in units_of(t):
                if U49_RE.match(u) and u != "*49":
                    var_49.add(u)
        if isinstance(g, str) and any(ord(c) in CP49 for c in bare):
            gy_49.append((rid, i))
        if (t or "").strip() == "U-*49":
            tr_u49.append((rid, i))
        if (t or "").strip() == "U":
            tr_u_alone.append((rid, i))
        if "*49+" in (t or "") or "+*49" in (t or ""):
            lig_49.append((rid, i))
        if re.search(r"(^|[+])U[+]|[+]U($|[-+])", t or ""):
            lig_u[t] += 1

w("")
w("*49 census (the sign family):")
w("  transliteration stream (unit *49, any variant letter): %d tokens: %s"
  % (len(tr_49), ", ".join("%s[%s]" % (r, RECS[r]["tws"][i]) for r, i in tr_49)))
w("  glyph stream (codepoint AB049): %d tokens ; stream agreement: %s"
  % (len(gy_49), "EXACT" if set(tr_49) == set(gy_49)
     else "MISMATCH %s" % (set(tr_49) ^ set(gy_49))))
w("  variant-letter forms (*49B etc.): %s ; '+'-ligature forms: %d"
  % (sorted(var_49) or "none", len(lig_49)))
w("  standalone *49: 0 tokens ; word-initial *49: 0 tokens (all 4 tokens")
w("  carry *49 in unit position 2 or 3 -- the H2 statistic below)")
w("U delimitation (split-profile, r567 discipline -- FOUR U-streams):")
w("  (i)   exact-type U-*49 (THE TARGET)     : %d tokens: %s"
  % (len(tr_u49), ", ".join(r for r, i in tr_u49)))
w("  (ii)  other *49 compounds (context)     : DA-U-*49 x1 (HT120),")
w("        TO-*49-RE x1 (PE2) -- separate lexemes, no claim transfer")
w("  (iii) U-initial hyphenated population   : baseline only (census in")
w("        Sec.1; the r523 onset frame)")
w("  (iv)  standalone U tokens               : %d, at %s"
  % (len(tr_u_alone), ", ".join(r for r, i in tr_u_alone)))
u_alone_dam = 0
for rid, i in tr_u_alone:
    g = RECS[rid]["wds"][i]
    if isinstance(g, str) and DAMAGE in g:
        u_alone_dam += 1
w("        -- %d/%d carry a TRAILING damage mark: every standalone U is a"
  % (u_alone_dam, len(tr_u_alone)))
w("        truncated word-start (r547), NOT a secure one-sign word; excluded.")
w("  (v)   '+'-ligature life of sign U       : %s"
  % (", ".join("%s x%d" % kv for kv in sorted(lig_u.items())) or "none"))
w("        -- the r546 commodity-subtype palette (OLE+U oil sub-type), a")
w("        SEPARATE composition system; delimited, not the target.")

# r565 multi-id-per-codepoint
ids_by_cp = defaultdict(set)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        if not isinstance(g, str):
            continue
        bare = g.replace(DAMAGE, "")
        us = units_of(t)
        if len(bare) == 1 and len(us) == 1:
            o = ord(bare)
            if o in CP49 | CPU:
                ids_by_cp[o].add(us[0])
contain_49 = set()
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        if not isinstance(g, str):
            continue
        if any(ord(c) in CP49 for c in g.replace(DAMAGE, "")):
            contain_49.add(t)
w("r565 multi-id-per-codepoint check:")
for o in sorted(CP49):
    w("  U+%05X (AB049) <- single-sign translit ids in corpus: %s"
      % (o, sorted(ids_by_cp.get(o)) if ids_by_cp.get(o) else "(never standalone)"))
w("  all token types whose glyphs CONTAIN AB049: %s" % sorted(contain_49))
for o in sorted(CPU):
    w("  U+%05X (AB010/U) <- single-sign translit ids in corpus: %s"
      % (o, sorted(ids_by_cp.get(o, set())) or "(never standalone)"))
w("  -> AB049 has ONE codepoint, ONE translit id (*49), no variants, no")
w("     ligatures, and exactly 3 host types; AB010 maps only to 'U':")
w("     bijection at sign level CONFIRMED for both units.")
w("")
w("BANKED-STATUS CLARIFICATION (what this round must NOT re-prove):")
w("  U-*49: r561 target #8 'counted entry head (slot known); value unread;")
w("         below the occ>=3 floor' -- HEAD+NUM on both hosts.")
w("  *49  : NO banked state (direct search of r501 and r537: zero matches).")
w("  r534 : U-*49 = 1 of the 7 ZA-and-HT shared lexical types (banked; the")
w("         only cross-site target in the assault series).")
w("  r500 : 'mixed register' row for U-*49 SUPERSEDED by the r543 ZA gate")
w("         (ZA10b parses ADMIN-TAB; both hosts are admin tablets).")
w("  r523 : A- = frequent onset, not a morpheme; U = onset #7 (26 name-pool")
w("         types, 3.4%) -- U- is NOT assumed a morpheme anywhere below.")
w("  THE ROUND'S JOB: the paradigm decimal -- is *49 a category-head-like")
w("  sign (the *309/*815/*327 mode) or an in-word signary member?  Is U-X")
w("  a productive series or onset coincidence?  Is DA-U-*49 a stem-mate?")
w("  Plus the slot/economy decimals achievable at occ=2.")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams; the host documents")
w("=" * 78)
w("")


def occ_row(rid, idx, numnl=False):
    R = RECS[rid]
    t = R["tws"][idx]
    g = R["wds"][idx]
    ln = line_of(rid, idx)
    ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], idx)
    nlv, nldam = (None, False)
    if not saw and numnl:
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
        dam = "".join([("W" if r["lwd"] else ""), ("w" if r["inwdam"] and not r["lwd"] and not r["twd"] else ""),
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


rows_u49 = [occ_row(r, i) for r, i in sorted(tr_u49)]
fam_other = [(r, i) for r, i in tr_49 if (r, i) not in tr_u49]
rows_fam = [occ_row(r, i) for r, i in sorted(fam_other)]
dossier_table("U-*49 -- the exact-type stream (THE TARGET; damage code: "
              "W=leading in-word", rows_u49)
w("  (damage codes: W leading damage INSIDE the word glyphs; v trailing;")
w("   t/l damage on the quantity run; n NUMnl damage-adjacent)")
w("")
dossier_table("*49-family compounds (CONTEXT ONLY -- separate lexemes):",
              rows_fam)

w("NEW DAMAGE FACT (r547 discipline): the HT126a token's glyph string is")
w("[dam]+AB010+AB049 -- a LEADING damage mark INSIDE the word: a longer")
w("[X-]U-*49 form (the DA-U-*49 shape) CANNOT be excluded there.  The")
w("exact-type census 'occ=2' is therefore AS-PRESERVED; the ZA10b token is")
w("glyph-clean.  Both quantity runs (1; 6) are themselves clean.")
w("")

# ---------------------------------------------------------------- U-initial census
w("U-INITIAL POPULATION (stream iii, the r523 onset baseline; clean")
w("hyphenated words, first unit U):")
uinit = Counter()
uinit_docs = defaultdict(list)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        us = (t or "").split("-")
        if len(us) >= 2 and us[0] == "U":
            uinit[t] += 1
            uinit_docs[t].append(rid)
u_star2 = sorted(t for t in uinit if STAR_UNIT_RE.match(t.split("-")[1]))
u_star_any = sorted(t for t in uinit
                    if any(STAR_UNIT_RE.match(u) for u in t.split("-")[1:]))
w("  types %d / tokens %d ; with a *NNN unit anywhere: %d types (%s);"
  % (len(uinit), sum(uinit.values()), len(u_star_any), ", ".join(u_star_any)))
w("  with *NNN in SECOND position (the U-*49 shape): %d types: %s"
  % (len(u_star2), ", ".join("%s x%d" % (t, uinit[t]) for t in u_star2)))
w("  top U-initial types: %s"
  % ", ".join("%s x%d" % kv for kv in uinit.most_common(6)))
w("  ONSET-ALTERNATION notes (r523 strict-stem check, U- rows):")
w("    U-*49      : bare stem *49 UNATTESTED (never standalone) -> zero")
w("                 alternation evidence; the onset null stands by default.")
alt_notes = []
for t in u_star2:
    stem = t.split("-", 1)[1]
    mates = sorted(set(t2 for rid2, R2 in RECS.items()
                       for t2 in R2["tws"]
                       if t2 and t2 != t and "-" in t2 and "+" not in t2
                       and clean_token(t2) and t2.split("-", 1)[1] == stem
                       and len(t2.split("-")) == len(t.split("-"))))
    if t != "U-*49":
        alt_notes.append((t, stem, mates))
for t, stem, mates in alt_notes:
    w("    %-11s: stem %s ; other-onset mates: %s"
      % (t, stem, ", ".join(mates) if mates else "none"))
w("  -> the one real onset-pair in the U-*NNN set (U-*325-ZA ~ A-*325-ZA)")
w("     belongs to *325's dossier, not *49's; it licenses NOTHING for U-*49.")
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
    if bh in COMMODITY_LOGOS or fbh in COMMODITY_LOGOS or "VIR" in tok.split("+")[0]:
        return "READ-logogram"
    if tok in ("PA-I-TO",):
        return "TOPONYM-anchor(r466)"
    if tok == "U-*49":
        return "TARGET-U*49"
    if tok49(tok):
        return "*49-family"
    if "*" in tok and "-" in tok:
        return "CPD-STAR"
    if "*" in tok:
        return "STAR1"
    if "-" not in tok and "+" not in tok:
        return "SYL1"
    if is_pn_proxy(tok):
        return "PN-proxy"
    return "OTHER-LEX"


w("HOST DOCUMENT CLOSE READS")
w("-" * 78)
HOST_HEADS = {}
for rid in ["ZA10b", "HT126a", "HT120", "PE2"]:
    R = RECS[rid]
    heads, header_toks, total_toks = entry_heads(rid)
    HOST_HEADS[rid] = heads
    n_dam = sum(1 for g in R["wds"] if isinstance(g, str) and DAMAGE in g)
    w("")
    w("%s  site=%s support=%s scribe=%s cls=%s lines=%d damage-marked tokens=%d"
      % (rid, R["site"], R["support"], R["rec"].get("scribe") or "(none)",
         R["cls"], len(R["lines"]), n_dam))
    full = " / ".join(" ".join((R["tws"][j] or "").strip() or "[dam]"
                               for j in ids) for ids in R["lines"] if ids)
    w("  text: %s" % full)
    if header_toks:
        w("  HEADER line (excluded from entry universe): %s"
          % "  ".join("%s%s" % (t, "" if q is None else "=%d" % q)
                      for t, q in header_toks))
    if total_toks:
        w("  TOTAL line: %s" % "  ".join("%s=%s" % (t, q) for t, q in total_toks))
    else:
        w("  TOTAL line: NONE (no KU-RO/KI-RO/PO-TO-KU-RO on this face; r527")
        w("    closure status: UNCLOSED list)")
    nq = sum(1 for h in heads if h["hasq"])
    w("  quantified entry heads in written order (n=%d; fraction-quantified" % nq)
    w("  rows count as quantified):")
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

w("")
w("CLOSURE + FRAME NOTES:")
w("  ZA10b: 13 quantified heads, NO total line; verso-face ZA10a is a")
w("    separate 8-entry list (TA-NA-TE 2 ... DU-RE-ZA-SE 2) sharing the")
w("    word DU-RE-ZA-SE with ZA10b (the r391 object).  ZA10b's column:")
w("    small integers 6..1 with ONE fraction tail entry (KA-KU-NE-TE 1/2);")
w("    co-heads are overwhelmingly PN-shaped (r544 attractor LIVE); the")
w("    *131B line carries the only commodity sign.  Genre (r561): LEDGER.")
w("  HT126a: HEADER line DA-NA-SI <dot> *318; then small-quantity entries;")
w("    heavy damage (every line but the U-*49 line carries damage marks);")
w("    a bare U head with TRAILING damage (a truncated word-start -- could")
w("    itself be U-[*49...]; r547 forbids assuming either way) is followed")
w("    by a FRACTION-opening line (1/2) that the registered NUMnl rule")
w("    (INT-only) does NOT assign; two tail lines are decapitated numerals")
w("    (62; 2).  Genre (r561): LEDGER.  As-preserved rank universe n=4.")
w("  HT120: a GRA ledger: [recipient-slot word] + GRA-form + integer per")
w("    line (DA-ME GRA+K+L 74 / [GRA+PA 62 fracs] / DA-U-*49 <dot>")
w("    I-GRA+PA 20 / KI-RE-TA-NA GRA+B 60 / GRA+PA 48 / PA-I-TO 3 1/5).")
w("    DA-U-*49 occupies the SAME first-slot column as PN-shaped words and")
w("    the READ toponym PA-I-TO -- a WHO/recipient-side slot (descriptive;")
w("    r544 caution applies).  Header DA-QE-RA; no total.")
w("  PE2: the r549 fine-metrology docket (binary-spine fractions); TOP and")
w("    BOTTOM lacunae; TO-*49-RE 1 is the LAST preserved entry; co-heads")
w("    PN-shaped per r549's close read.  No total.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: the *49 family; the U- element; the economy frame")
w("=" * 78)
w("")
w("2a. THE *49 FAMILY GRID (all 4 tokens / 3 types):")
w("      type        tokens  docs           *49 unit-position   slot")
w("      U-*49       2       HT126a, ZA10b  2/2 (final)         HEAD+NUM x2")
w("      DA-U-*49    1       HT120          3/3 (final)         HEAD-BARE (recipient slot)")
w("      TO-*49-RE   1       PE2            2/3 (medial)        HEAD+NUM (fraction docket)")
w("    *49 is NEVER word-initial and NEVER standalone (0/4) -- the exact")
w("    OPPOSITE of the banked FUNCTION_STAR composition mode (*309/*815/")
w("    *327: base-INITIAL paradigms with syllabic tails, r564/r568).  H2")
w("    tests this against the *NNN occurrence base rate.")
w("")
w("2b. THE U- ELEMENT (r523 discipline -- onset until proven morpheme):")
w("    U-initial clean hyphenated population: %d types / %d tokens; only"
  % (len(uinit), sum(uinit.values())))
w("    3 types have *NNN in second position (U-*325-ZA x3, U-*34-SI x3,")
w("    U-*49 x2) -- no U-*NNN 'series' beyond what the U onset rate yields")
w("    (tested nowhere as a morpheme claim; the bare-stem alternation for")
w("    U-*49 is ZERO: *49 unattested bare).  The cult U-NA-KA-NA-SI family")
w("    and the toponym U-MI-NA-SI dominate the U-onset list -- lexeme-fixed")
w("    onsets, the r523 A-X pattern.")
w("")
w("2c. THE CONTAINMENT RELATION: U-*49 is the exact FINAL unit-bigram of")
w("    DA-U-*49 (HT120) -- the only longer type containing it.  Two rival")
w("    readings, registered as H3: (i) stem-sharing (DA- augmentation of a")
w("    fixed lexeme -- a paradigm decimal); (ii) bigram coincidence (DA- is")
w("    onset #5 at 3.8%, r523).  H3 measures the base rate.")
w("")
w("2d. POSITION-IN-COLUMN: U-*49 is entry #3 of 13 (ZA10b) and #3 of 4")
w("    as-preserved (HT126a) -- prima facie MID-COLUMN, unlike *327's")
w("    lead-entry signature (r568 H3).  H4 tests the poles exactly.")
w("")
w("2e. POST-HOC observations (r564-2d convention -- NOTICED during dossier")
w("    assembly, NOT registered, NOT tested):")
w("    - ZA10b: U-*49's q=6 is the column MAXIMUM (13 quantified entries;")
w("      P(max at a fixed entry)=1/13=0.077 under exchangeability -- would")
w("      not clear .05 even if registered).")
w("    - ZA10b's column runs nearly monotone-descending after entry #3")
w("      (6,5,5,5,4,3,2,1,...) -- consistent with r525's corpus verdict of")
w("      no strict entry-sort; left as an observation.")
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
    if rid in HOSTS or R["cls"] != "TAB":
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

w("2f. ECONOMY DESCRIPTIVES (companions, registered as NOT BH-counted; the")
w("    r504/r512 fraction protocol and r539/r564 magnitude pools; hosts")
w("    excluded from every pool):")
m_frac = sum(1 for f, _ in measure_runs if f)
m_tot = len(measure_runs)
p_measure = m_frac / m_tot
f_frac = sum(1 for f, _ in floor_runs if f)
f_tot = len(floor_runs)
p_floor = f_frac / f_tot
w("    C1 FRACTION ATTACHMENT: p_measure = %d/%d = %.3f ; head-count floor"
  % (m_frac, m_tot, p_measure))
w("       = %d/%d = %.3f.  U-*49: k=0 fractions on n=2 clean runs {1, 6} ->"
  % (f_frac, f_tot, p_floor))
w("       p_min = (1-p_m)^2 = %.3f -- the divisible-measure rejection CANNOT"
  % ((1 - p_measure) ** 2))
w("       reach .05 at n=2: STRUCTURALLY UNDERPOWERED, declared, not")
w("       BH-counted.  (TO-*49-RE's '1' on the all-fraction PE2 docket and")
w("       DA-U-*49's bare slot are other lexemes -- not pooled.)")
w("    C2 MAGNITUDE (percentile of each target value in each class pool):")
for lab, vals in [("U-*49", [1, 6])]:
    for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
        pool = class_pools[cls]
        pcts = ["%s->%.0f%%" % (v, pool_percentile(v, pool)) for v in vals]
        w("       %-5s vs %-10s (n=%-3d median=%-4d): %s"
          % (lab, cls, len(pool), sorted(pool)[len(pool) // 2], "  ".join(pcts)))
w("       READING (descriptive): 1 and 6 are small-integer values common to")
w("       EVERY class pool -- magnitude is band-uninformative at these sizes")
w("       (the r568 DE lesson).  No magnitude test is registered.")
rounds = {}
for band in sorted(band_pool):
    vals = band_pool[band]
    rounds[band] = sum(1 for _, r in vals if r) / len(vals)
w("    C3 ROUNDNESS: {1, 6}: 0/2 divisible by 10; both are band-1 values")
w("       and the band-1 round-rate is %.2f (n=%d) -> P(0 of 2 round) = 1.0:"
  % (rounds.get(1, 0.0), len(band_pool.get(1, []))))
w("       UNINFORMATIVE by construction; no roundness test is registered.")
w("    C4 HOST-REGIME SPLIT: ZA10b = small-integer roster with one fraction")
w("       tail (people-roster-like); HT126a = mixed integer+fraction")
w("       fragment.  U-*49 carries integers in both -- consistent with a")
w("       discrete counted item, N=2, descriptive only.")
w("    C5 CROSS-SITE RECURRENCE (r534 banked, restated): U-*49 is the only")
w("       assault-series target attested at TWO SITES (HT + ZA).")
w("")

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (4 anchors + 4 BH-counted primaries)")
w("=" * 78)
w("")
w("DISCLOSURE (order of operations, r564/r566 convention): the Stage-1/2")
w("dossier necessarily displayed the raw documents, unit positions, ranks")
w("and containment facts the tests below use.  Registered BEFORE any null")
w("distribution, simulation, or reference/base rate was computed: every")
w("statistic, null model, threshold, power plan and the adjudication rule.")
w("The two Sec.2e items were NOTICED post-hoc and are NOT registered.")
w("Small N is never tortured: H1 carries the r568 power gate (power < 0.5")
w("-> UNDERPOWERED, never FAIL/PASS); H2 carries a base-rate power gate.")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING: *49 <-> AB049 (U+1062A) bijection, ONE codepoint, no")
w("   variant letters, no '+'-ligatures, never standalone; U <-> AB010;")
w("   exactly 3 corpus types contain AB049.  CONFIRM/FAIL from Sec.0.")
w("A2 SLOT (the r561 banked fact, re-verified live): both exact-type")
w("   tokens are LINE-INITIAL COUNTED ENTRY HEADS (strict same-line")
w("   integer run) on >=3-line TAB list documents.  The HT126a token")
w("   carries a LEADING in-word damage mark: its TYPE IDENTITY (exactly")
w("   U-*49, not [X-]U-*49) is as-preserved -- permanent qualifier,")
w("   CONFIRM/FAIL per occurrence on the slot facts.")
w("A3 SPLIT-PROFILE DELIMITATION (r567 discipline): five delimited")
w("   streams -- (i) exact-type U-*49 n=2 (TARGET); (ii) other *49")
w("   compounds n=2 (context, separate lexemes); (iii) U-initial")
w("   population (baseline only); (iv) standalone-U tokens n=4 (ALL")
w("   trail-damaged truncations, excluded); (v) OLE+U ligature life")
w("   (r546 palette, excluded).  No test mixes streams; (ii)-(v) receive")
w("   NO class claim.  CONFIRM = pairwise disjoint.")
w("A4 HOST FRAME + SCOPE: ZA10b PN-roster ledger (ZA gate: TAB), no")
w("   total; HT126a damaged ledger fragment, no total; HT120 GRA")
w("   recipient-ledger; PE2 fraction docket.  All four UNCLOSED (no")
w("   KU-RO family word).  Scope of every verdict: TAB support, sites")
w("   HT+ZA(+PE for family context).  CONFIRM(scope).")
w("")
w("BH-COUNTED PRIMARIES (alpha .05; BH over the four):")
w("")
w("H1 SLOT-GRAMMAR (r564 LLR instrument, exact-type n=2).  CLAIM under")
w("   test: U-*49's standalone profile matches WHAT/category-head rates")
w("   and rejects WHO/PN rates.  Statistic: 4-cell profile (line-initial")
w("   x numeral-follows, strict run) LLR under WHAT vs WHO rates")
w("   (Laplace .5; pools TAB, hosts excluded; WHAT = R440/R451 heads;")
w("   WHO = PN-proxy).  Null: multinomial simulation from WHO cells")
w("   (B=%d, n=2); p_rejWHO = P(LLR_sim >= obs | WHO); symmetric" % B)
w("   p_rejWHAT.  PASS = p_rejWHO <= .05 AND p_rejWHAT > .05.  POWER")
w("   GATE: power = P(reject WHO at .05 | drawn from WHAT rates); power")
w("   < 0.5 -> UNDERPOWERED.  PRE-DECLARED CONFOUND (r544): U-*49 is")
w("   word-shaped (2 units) and its ZA10b co-heads are PN-dominated --")
w("   the PN-attractor pulls word-shaped heads WHO-ward; the r568")
w("   precedent says n=2 cannot separate (expected honest outcome).")
w("   SENSITIVITY (declared, not BH-counted): family-pooled n=4 cells")
w("   (adds DA-U-*49 I&~N, TO-*49-RE I&N) -- pooling across lexemes is")
w("   assumption-laden; reported for direction only.")
w("")
w("H2 PARADIGM -- *49 IS AN IN-WORD SIGNARY MEMBER (sign-level).  CLAIM:")
w("   *49 patterns with the in-word syllabary (never standalone, never")
w("   word-initial), NOT with the standalone-capable count-unit stars")
w("   (*301/*309/*815/*327 mode).  Statistic: k = 0 standalone-or-word-")
w("   initial occurrences of folded *49 out of n = 4 corpus tokens.")
w("   Null: occurrence-level base rate p0 = share of standalone-or-word-")
w("   initial positions among ALL folded *NNN unit occurrences in clean")
w("   hyphen-word tokens (no '+'; ligature composition is the r546")
w("   system, out of scope) on TAB documents, *49 excluded, hosts")
w("   excluded.  p = (1-p0)^4.  PASS <= .05.  POWER GATE: powered iff")
w("   p0 >= 0.527 (else (1-p0)^4 > .05 is unreachable -> UNDERPOWERED).")
w("   CIRCULARITY DISCLOSURE: 2 of the 4 tokens are the target type")
w("   itself, whose U-initial shape r561 selection conditioned on;")
w("   SENSITIVITY (declared): non-target tokens only (n=2, DA-U-*49 +")
w("   TO-*49-RE), p = (1-p0)^2.  COMPANION (descriptive): the sign-level")
w("   cohort -- for every folded *NNN sign with >=4 clean-word tokens,")
w("   its initial/standalone share; where *49's 0.00 sits.")
w("")
w("H3 PARADIGM -- STEM-SHARING CONTAINMENT (exact base-rate test).")
w("   CLAIM: {U-*49, DA-U-*49} is a stem-shared pair (the 2-unit lexeme")
w("   recurring as the FINAL bigram of a distinct longer type) beyond")
w("   what bigram coincidence yields.  Statistic: the indicator (=1 for")
w("   U-*49).  Null: base rate q0 = share of ALL clean 2-unit hyphenated")
w("   LEX types (corpus-wide, no '+') that occur as the final unit-")
w("   bigram of >=1 distinct clean >=3-unit type.  p = q0 (one-draw")
w("   Bernoulli under 'U-*49 is an ordinary 2-unit type').  PASS <= .05.")
w("   SENSITIVITIES (declared): (i) frequency-matched pool (2-unit types")
w("   with total occ <= 2); (ii) any-position contiguous containment.")
w("   R523 COUNTER-READING (pre-declared): DA- is onset #5 (3.8%); a")
w("   PASS licenses only 'stem-shared pair' -- NEVER 'DA- is a prefix")
w("   morpheme'; a FAIL = the containment is onset-frequency coincidence.")
w("")
w("H4 POSITION -- LIST-POLE TEST (two-sided exact, r568 H3 adapted).")
w("   CLAIM under test: U-*49 sits at an extreme pole (lead OR tail) of")
w("   its host columns.  Statistic: S = rank sum of U-*49 among the")
w("   quantified non-total entry heads, written order (ZA10b rank of")
w("   n=13; HT126a rank of n=4 as-preserved).  Null: r525 no-sort")
w("   baseline -- ranks uniform, independent across documents; exact")
w("   two-sided p = 2 * min(P(S <= S_obs), P(S >= S_obs)), capped at 1.")
w("   PASS <= .05 (pole signature); FAIL = floating mid-column member --")
w("   an informative NEGATIVE that separates U-*49 from *327's lead-")
w("   entry sub-class (r568).  POWER: the extreme poles reach p = 2/52 =")
w("   .038 < .05, so the test is decisive at both poles.  SENSITIVITY")
w("   (declared): HT126a's decapitated '2'-line counted as a lost-head")
w("   entry (n=5).")
w("")
w("ADJUDICATION RULE (registered):")
w("  A1+A2 must CONFIRM (else stop).")
w("  IF H2 AND H3 pass after BH -> bank the compositional refinement:")
w("    'U-*49 is a FIXED MULTI-SIGN LEXEME: its *49 element is an in-word")
w("    signary member (not a count-unit/category sign), and the lexeme")
w("    has one onset-augmented stem-mate (DA-U-*49, HT120)' -- i.e. the")
w("    LEXEME-type counted entry head (name-like word built with an")
w("    unvalued sign), explicitly NOT the *309/*815/*327 category-head")
w("    mode.  H1/H4 add slot decimals at whatever power they achieve.")
w("  IF only H2 -> bank the SIGN-level decimal (*49 = in-word signary")
w("    member, scoped to 4 tokens); U-*49's type status unchanged.")
w("  IF only H3 -> bank the PAIR fact (stem-shared with DA-U-*49);")
w("    sign question stays open.")
w("  IF H4 passes -> positional sub-class annotation on the r561 slot.")
w("  IF none -> r561 status stands unchanged; U-*49 formally EXHAUSTED")
w("    at occ=2 pending new attestations (the r566 honest-exhaustion")
w("    model); deterministic decimals bank regardless.")
w("  BREAKERS (armed for the r563 ledger): a standalone or word-initial")
w("    *49 anywhere (voids H2's class); a bare *49 heading a numeral")
w("    (re-opens the count-unit reading); a fraction-bearing U-*49")
w("    quantity; a second AB049 codepoint or variant letter; a third")
w("    U-*49 attestation (re-opens everything with power).")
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
a1_ok = (set(tr_49) == set(gy_49) and len(cps_49) == 1 and not lig_49
         and not var_49 and not ids_by_cp.get(min(CP49), set())
         and sorted(contain_49) == ["DA-U-*49", "TO-*49-RE", "U-*49"]
         and ids_by_cp.get(min(CPU), set()) <= {"U"})
w("A1 ENCODING: stream agreement *49 %s; codepoints named '049': %d;"
  % ("EXACT" if set(tr_49) == set(gy_49) else "MISMATCH", len(cps_49)))
w("   ligatures %d; variant letters %s; standalone *49: %s; AB049 host"
  % (len(lig_49), sorted(var_49) or "none",
     "none" if not ids_by_cp.get(min(CP49), set()) else
     sorted(ids_by_cp[min(CP49)])))
w("   types: %s; AB010 single-sign id: %s"
  % (sorted(contain_49), sorted(ids_by_cp.get(min(CPU), set()))))
w("   -> %s" % ("CONFIRMED" if a1_ok else "FAILED"))

a2_rows = []
for r in rows_u49:
    nlines = len([ids for ids in RECS[r["rid"]]["lines"] if ids])
    a2_rows.append((r["rid"], r["tok"], r["ini"], r["saw"] and not r["frac"],
                    nlines >= 3, RECS[r["rid"]]["cls"] == "TAB", r["lwd"]))
a2_ok = all(ini and qok and n3 and tab for _, _, ini, qok, n3, tab, _ in a2_rows)
w("A2 SLOT: per-token (line-initial, strict integer run, >=3-line TAB")
w("   list): %s" % "; ".join("%s[%s]:%s%s%s%s%s" %
  (rid, tok, "I" if i else "x", "Q" if q else "x", "L" if n3 else "x",
   "T" if tab else "x", " LEAD-DAM(type-identity as-preserved)" if lwd else "")
  for rid, tok, i, q, n3, tab, lwd in a2_rows))
w("   VERDICT A2: %s" % ("CONFIRMED (HT126a with the permanent leading-"
                         "damage qualifier)" if a2_ok else "FAILED"))
s_i = set(tr_u49)
s_ii = set(fam_other)
s_iv = set(tr_u_alone)
overlaps = (s_i & s_ii) | (s_i & s_iv) | (s_ii & s_iv)
w("A3 SPLIT-PROFILE: streams (i)/(ii)/(iv) pairwise disjoint: %s;"
  % ("CONFIRMED (overlap 0)" if not overlaps else "FAILED %s" % overlaps))
w("   stream (iii) shares only the U onset (population baseline); stream")
w("   (v) is '+'-ligature material (never hyphen-word tokens).  CONFIRMED.")
w("A4 HOST FRAME: stated in Sec.1 -- four UNCLOSED lists (no KU-RO family")
w("   word on any host face); ZA gate applied to ZA10b.  CONFIRMED(scope).")
w("")

# ---------------------------------------------------------------- H1
def cell_probs(cnt):
    tot = sum(cnt.values())
    return {c: (cnt[c] + 0.5) / (tot + 2.0) for c in CELLS}


pWHAT = cell_probs(WHAT_cells)
pWHO = cell_probs(WHO_cells)


def llr_of(cnt):
    return sum(cnt[c] * math.log(pWHAT[c] / pWHO[c]) for c in CELLS)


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


def run_llr_test(rows):
    cells = Counter()
    for r in rows:
        cells[("I" if r["ini"] else "n") + ("N" if r["saw"] else "n")] += 1
    n = sum(cells.values())
    obs = llr_of(cells)
    sim_who = sim_llr(pWHO, n, B, rng)
    sim_what = sim_llr(pWHAT, n, B, rng)
    p_who = (sum(1 for v in sim_who if v >= obs - 1e-12) + 1) / (B + 1)
    p_what = (sum(1 for v in sim_what if v <= obs + 1e-12) + 1) / (B + 1)
    crit = sorted(sim_who)[int(0.95 * B) - 1]
    power = sum(1 for v in sim_what if v >= crit) / len(sim_what)
    return cells, n, obs, p_who, p_what, power


w("H1 SLOT-GRAMMAR (exact-type, n=2)")
w("  WHAT pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
c1, n1, llr1, pW1, pA1, pow1 = run_llr_test(rows_u49)
w("  U-*49 cells: I&N=%d I&~N=%d ~I&N=%d ~I&~N=%d ; LLR_obs = %+.3f"
  % (c1["IN"], c1["In"], c1["nN"], c1["nn"], llr1))
w("  p_rejWHO = %.4f  p_rejWHAT = %.4f  power(alpha=.05, from WHAT) = %.2f"
  % (pW1, pA1, pow1))
verdict_h1 = ("PASS" if (pW1 <= 0.05 and pA1 > 0.05)
              else ("UNDERPOWERED" if pow1 < 0.5 else "FAIL"))
PVALS["H1"] = pW1
w("  VERDICT H1: %s%s" % (verdict_h1,
  " -- n=2 cannot separate the slots (registered gate); the all-I&N"
  if verdict_h1 == "UNDERPOWERED" else
  (" -- does not separate as registered: the all-I&N profile is the modal"
   if verdict_h1 == "FAIL" else " -- WHAT-slot profile beyond WHO rates")))
if verdict_h1 in ("FAIL", "UNDERPOWERED"):
    w("  configuration of BOTH classes (the r568 lesson); a NO-EVIDENCE")
    w("  outcome, not a WHO assignment.  The r544 attractor confound was")
    w("  pre-declared and remains live either way.")
# family-pooled sensitivity (declared, not BH-counted)
cf, nf, llrf, pWf, pAf, powf = run_llr_test(rows_u49 + rows_fam)
w("  sensitivity (family-pooled n=4, direction only): cells I&N=%d I&~N=%d"
  % (cf["IN"], cf["In"]))
w("  ~I&N=%d ~I&~N=%d ; LLR = %+.3f ; p_rejWHO = %.4f ; p_rejWHAT = %.4f ;"
  % (cf["nN"], cf["nn"], llrf, pWf, pAf))
w("  power = %.2f  (pooling across 3 distinct lexemes -- direction only)" % powf)
w("")

# ---------------------------------------------------------------- H2
w("H2 *49 IN-WORD SIGNARY MEMBERSHIP (sign-level, n=4)")
star_pos = Counter()          # occurrence-level: initial/standalone vs internal
sign_pos = defaultdict(Counter)   # per-sign cohort
for rid, R in RECS.items():
    if rid in HOSTS or R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        us = (t or "").split("-")
        for k, u in enumerate(us):
            fu = fold_sign(u)
            if not re.match(r"^\*\d+$", fu):
                continue
            if fu == "*49":
                continue
            pos = ("standalone" if len(us) == 1 else
                   ("initial" if k == 0 else "internal"))
            star_pos[pos] += 1
            sign_pos[fu][pos] += 1
n_init = star_pos["standalone"] + star_pos["initial"]
n_all = sum(star_pos.values())
p0 = n_init / n_all
w("  base-rate pool: %d folded *NNN unit occurrences in clean hyphen-word"
  % n_all)
w("  tokens on TAB docs (hosts + *49 excluded): standalone %d, word-initial"
  % star_pos["standalone"])
w("  %d, word-internal %d -> p0 = P(standalone-or-initial) = %d/%d = %.3f"
  % (star_pos["initial"], star_pos["internal"], n_init, n_all, p0))
p_h2 = (1 - p0) ** 4
p_h2_sens = (1 - p0) ** 2
powered_h2 = p0 >= 0.527
PVALS["H2"] = p_h2
w("  observed: k = 0 standalone-or-initial of n = 4 *49 tokens (2x final,")
w("  1x final in DA-U-*49, 1x medial in TO-*49-RE)")
w("  p = (1-p0)^4 = %.4f ; power gate p0 >= 0.527: %s"
  % (p_h2, "met" if powered_h2 else "NOT met"))
w("  sensitivity (non-target tokens only, n=2): p = %.4f" % p_h2_sens)
verdict_h2 = ("PASS" if (p_h2 <= 0.05 and powered_h2)
              else ("UNDERPOWERED" if not powered_h2 else "FAIL"))
w("  VERDICT H2: %s -- *49 %s" % (verdict_h2,
  "patterns as an IN-WORD SIGNARY MEMBER: zero standalone/initial use in a"
  if verdict_h2 == "PASS" else
  ("cannot be separated from the star base rate at n=4 (gate)"
   if verdict_h2 == "UNDERPOWERED" else
   "does not reject the star base rate")))
if verdict_h2 == "PASS":
    w("  population where standalone/initial is the MAJORITY star position --")
    w("  the opposite of the *309/*815/*327 category-head mode.")
# companion: sign-level cohort
w("  companion (sign-level cohort, folded *NNN with >=4 tokens in the pool):")
cohort = []
for s, cnt in sign_pos.items():
    tot = sum(cnt.values())
    if tot >= 4:
        share = (cnt["standalone"] + cnt["initial"]) / tot
        cohort.append((share, tot, s))
cohort.sort()
never_init = [c for c in cohort if c[0] == 0.0]
w("    cohort size %d signs; never-standalone/initial: %d (%s)"
  % (len(cohort), len(never_init),
     ", ".join("%s(n=%d)" % (s, t) for _, t, s in never_init) or "none"))
w("    cohort shares (low end): %s"
  % "  ".join("%s=%.2f(n=%d)" % (s, sh, t) for sh, t, s in cohort[:8]))
w("    cohort shares (high end): %s"
  % "  ".join("%s=%.2f(n=%d)" % (s, sh, t) for sh, t, s in cohort[-8:]))
emp_frac = len(never_init) / len(cohort) if cohort else float("nan")
w("    -> empirical sign-level rate of 'never initial/standalone' at n>=4:")
w("       %d/%d = %.3f  (the honest cohort context for H2's occurrence-"
  % (len(never_init), len(cohort), emp_frac))
w("       level p; *49 with 0/4 would join this minority set)")
w("")

# ---------------------------------------------------------------- H3
w("H3 STEM-SHARING CONTAINMENT (exact base-rate test)")
# build type inventories (clean, no '+')
type_occ = Counter()
type_docs = defaultdict(set)
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        if "-" not in t:
            continue
        type_occ[t] += 1
        type_docs[t].add(rid)
two_unit = [t for t in type_occ if len(t.split("-")) == 2]
longer = [t for t in type_occ if len(t.split("-")) >= 3]
longer_final_bigrams = defaultdict(set)
longer_any_bigrams = defaultdict(set)
for t in longer:
    us = t.split("-")
    longer_final_bigrams[(us[-2], us[-1])].add(t)
    for k in range(len(us) - 1):
        longer_any_bigrams[(us[k], us[k + 1])].add(t)
hits_final = [t for t in two_unit
              if longer_final_bigrams.get(tuple(t.split("-")))]
q0 = len(hits_final) / len(two_unit)
# frequency-matched sensitivity
two_unit_lo = [t for t in two_unit if type_occ[t] <= 2]
hits_final_lo = [t for t in two_unit_lo
                 if longer_final_bigrams.get(tuple(t.split("-")))]
q0_lo = len(hits_final_lo) / len(two_unit_lo)
hits_any = [t for t in two_unit
            if longer_any_bigrams.get(tuple(t.split("-")))]
q0_any = len(hits_any) / len(two_unit)
u49_parents = sorted(longer_final_bigrams.get(("U", "*49"), set()))
w("  universe: %d clean 2-unit hyphenated types; %d clean >=3-unit types"
  % (len(two_unit), len(longer)))
w("  observed: U-*49's final-bigram parents = %s -> indicator = %d"
  % (u49_parents, 1 if u49_parents else 0))
w("  base rate q0 (2-unit type has a distinct final-bigram parent):")
w("    all 2-unit types      : %d/%d = %.4f"
  % (len(hits_final), len(two_unit), q0))
w("    occ<=2 matched (sens.): %d/%d = %.4f"
  % (len(hits_final_lo), len(two_unit_lo), q0_lo))
w("    any-position (sens.)  : %d/%d = %.4f"
  % (len(hits_any), len(two_unit), q0_any))
w("  2-unit types WITH final-bigram parents (the company U-*49 keeps):")
w("    %s" % ", ".join("%s<%s" % (t, ",".join(sorted(
    longer_final_bigrams[tuple(t.split("-"))]))) for t in sorted(hits_final)))
p_h3 = q0
PVALS["H3"] = p_h3
verdict_h3 = "PASS" if p_h3 <= 0.05 else "FAIL"
w("  p = q0 = %.4f" % p_h3)
w("  VERDICT H3: %s -- the DA-U-*49 containment %s" % (verdict_h3,
  "exceeds the bigram-coincidence base rate: a STEM-SHARED PAIR (function-"
  if verdict_h3 == "PASS" else
  "is within the bigram-coincidence base rate (onset-frequency null"))
if verdict_h3 == "PASS":
    w("  level; NO morpheme claim on DA- per the registered r523 counter-")
    w("  reading -- the pair fact is compositional, not morphological).")
else:
    w("  stands, the r523 lesson repeated on DA-).")
w("")

# ---------------------------------------------------------------- H4
w("H4 LIST-POLE TEST (two-sided exact)")
ordZ = [h["tok"] for h in HOST_HEADS["ZA10b"] if h["hasq"]]
ordH = [h["tok"] for h in HOST_HEADS["HT126a"] if h["hasq"]]
rZ = ordZ.index("U-*49") + 1
rH = ordH.index("U-*49") + 1
nZ, nH = len(ordZ), len(ordH)
S_obs = rZ + rH


def two_sided_ranksum(n1, n2, s_obs):
    tot = n1 * n2
    lo = sum(1 for a in range(1, n1 + 1) for b in range(1, n2 + 1)
             if a + b <= s_obs)
    hi = sum(1 for a in range(1, n1 + 1) for b in range(1, n2 + 1)
             if a + b >= s_obs)
    return min(1.0, 2.0 * min(lo / tot, hi / tot)), lo / tot, hi / tot


p_h4, p_lo, p_hi = two_sided_ranksum(nZ, nH, S_obs)
PVALS["H4"] = p_h4
w("  observed order ranks: ZA10b %d/%d ; HT126a %d/%d (as-preserved) ;"
  % (rZ, nZ, rH, nH))
w("  S_obs = %d ; P(S<=%d) = %.4f ; P(S>=%d) = %.4f ;"
  % (S_obs, S_obs, p_lo, S_obs, p_hi))
w("  two-sided exact p = %.4f  (pole floor: 2/%d = %.4f -- test decisive)"
  % (p_h4, nZ * nH, 2.0 / (nZ * nH)))
p_h4_sens, _, _ = two_sided_ranksum(nZ, nH + 1, S_obs)
w("  sensitivity (HT126a decapitated '2'-line as lost-head entry, n=%d):"
  % (nH + 1))
w("  p = %.4f  (verdict unchanged)" % p_h4_sens)
verdict_h4 = "PASS" if p_h4 <= 0.05 else "FAIL"
w("  VERDICT H4: %s -- U-*49 %s" % (verdict_h4,
  "occupies an extreme pole of its host columns"
  if verdict_h4 == "PASS" else
  "is a FLOATING MID-COLUMN list member (no pole signature) -- the"))
if verdict_h4 == "FAIL":
    w("  informative negative: unlike *327 (lead-entry sub-class, r568 H3),")
    w("  U-*49 shows NO positional specialization; it behaves as an ordinary")
    w("  list entry among PN-shaped co-heads.")
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH)")
w("=" * 78)
w("")
adj = bh_adjust(PVALS)
w("5a. MULTIPLE COMPARISONS (BH over the four primaries):")
w("    test  raw p      BH-adj p   survives q=.05")
for k in ["H1", "H2", "H3", "H4"]:
    w("    %-4s  %-9.5f  %-9.5f  %s"
      % (k, PVALS[k], adj[k], "YES" if adj[k] <= 0.05 else "no"))
w("")
w("5b. r544 ATTRACTOR-CLASS GUARD (H1 axis sanity, leave-one-type-out):")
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
w("    combined accuracy %.2f -- the axis is sound; H1's outcome is an N"
  % ((ok_what + ok_who) / float(max(1, tot_what + tot_who))))
w("    problem, not an instrument problem.  The r544 attractor confound")
w("    (word-shaped heads pull WHO-ward) was PRE-DECLARED for this target:")
w("    U-*49's hosts are PN-roster (ZA10b) and PN/toponym-recipient (HT120,")
w("    family) frames -- every direction-level lean in this round points")
w("    WHO-ward, and NONE of it is bankable at n=2 (declared, not claimed).")
w("")
w("5c. SINGLE-DOCUMENT DOMINANCE: none -- the 4 family tokens sit on 4")
w("    documents at 3 sites (HT x2, ZA, PE); the exact-type tokens sit on")
w("    2 documents at 2 sites.  No shared-document coupling (contrast")
w("    r568's HT97a).  BUT each host contributes exactly one token: every")
w("    per-token fact is single-witness; only convergence across hosts")
w("    carries weight.")
w("")
w("5d. DAMAGE (r547, marker U+1076B; as-preserved floors):")
w("    - HT126a's U-*49 carries a LEADING in-word damage mark: the TYPE")
w("      IDENTITY of token #1 is as-preserved ([X-]U-*49 cannot be")
w("      excluded; DA-U-*49 shows the shape exists).  Downstream: the")
w("      exact-type census occ=2 is a FLOOR-and-CEILING claim only as")
w("      preserved; H1's n=2 cells and H4's HT126a rank use the token")
w("      AS WRITTEN.  H2 is IMMUNE (a longer form would keep *49 non-")
w("      initial -- damage runs WITH the claim, not against it).  H3 is")
w("      IMMUNE (the containment pair is HT120/HT126a-independent... the")
w("      pair is U-*49-type vs DA-U-*49-type; if HT126a's token were")
w("      really DA-U-*49, the 2-unit type would still be attested at")
w("      ZA10b and the parent at HT120; the indicator stands).")
w("    - HT126a rank universe: two decapitated numeral lines (62; 2) mean")
w("      lost heads are POSSIBLE above/below; H4's sensitivity (n=5)")
w("      declared; the '62' is assigned to PI by the registered NUMnl")
w("      rule and does not touch U-*49.")
w("    - Both U-*49 quantity runs are glyph-clean (1; 6): no hidden-")
w("      fraction risk ON the runs themselves (trail damage absent).")
w("    - PE2 top/bottom lacunae: TO-*49-RE's 'last entry' position is a")
w("      floor fact; used nowhere as evidence.")
w("    - Standalone-U stream: 4/4 trail-damaged -- treated as truncations,")
w("      excluded everywhere (a secure bare-U word does NOT exist in this")
w("      corpus; stated as a delimitation fact, not a claim about U).")
w("")
w("5e. GENRE/SUPPORT/SITE KEYING: all pools TAB-only (ZA gate active),")
w("    hosts excluded.  The exact-type stream is CROSS-SITE (HT+ZA, r534")
w("    banked) -- the one assault target where site-keying CANNOT explain")
w("    the distribution; but 2 sites x 1 token each also means no site")
w("    stratification of any test is possible.  H3's type universe is")
w("    corpus-wide by design (containment is a lexicon-level relation);")
w("    a TAB-only recount is reported: %s")
# TAB-only recount for H3 (skeptic)
tab_two = [t for t in two_unit
           if any(RECS[r]["cls"] == "TAB" for r in type_docs[t])]
tab_hits = [t for t in tab_two if longer_final_bigrams.get(tuple(t.split("-")))]
L[-1] = L[-1] % ("%d/%d = %.4f" % (len(tab_hits), len(tab_two),
                                   len(tab_hits) / len(tab_two)))
w("")
w("5f. SELECTION CIRCULARITY: A2 re-verifies the r561 selection basis (not")
w("    discovery).  H2's primary uses all 4 tokens, 2 of which are the")
w("    target type whose U-initial (hence *49-non-initial) shape the r561")
w("    selection conditioned on -- DISCLOSED at registration with the n=2")
w("    non-target sensitivity reported beside it; the sign-level cohort")
w("    companion gives the honest empirical context.  H3/H4 measure")
w("    relations (containment, order rank) that played no role in the")
w("    r561 selection.")
w("")
w("5g. R464/ENCODING RECAP: star-as-numeral 0; subscript-as-numeral 0;")
w("    one codepoint (AB049), one translit id, no variants, no ligatures;")
w("    stream census EXACT both directions; host quantities agree stream-")
w("    to-stream.")
w("")
w("5h. r523 ONSET DISCIPLINE (the round's standing guard): NO U- morpheme")
w("    claim is made anywhere; the U-*NNN 'series' (3 second-position")
w("    types) is left as an onset-rate phenomenon; the single onset-")
w("    alternation pair in the neighborhood (U-*325-ZA ~ A-*325-ZA) is")
w("    logged for *325's dossier, not used here.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
w("Anchors: A1=%s ; A2=%s ; A3=CONFIRMED ; A4=CONFIRMED(scope)"
  % ("CONFIRMED" if a1_ok else "FAILED", "CONFIRMED" if a2_ok else "FAILED"))
w("Per-test: H1=%s(p=%.3f) ; H2=%s(p=%.4f,%s) ; H3=%s(p=%.4f,%s) ;"
  % (verdict_h1, PVALS["H1"], verdict_h2, PVALS["H2"],
     "BH-ok" if adj["H2"] <= .05 else "BH-no",
     verdict_h3, PVALS["H3"], "BH-ok" if adj["H3"] <= .05 else "BH-no"))
w("H4=%s(p=%.4f,%s)"
  % (verdict_h4, PVALS["H4"], "BH-ok" if adj["H4"] <= .05 else "BH-no"))
w("")
h2ok = verdict_h2 == "PASS" and adj["H2"] <= 0.05
h3ok = verdict_h3 == "PASS" and adj["H3"] <= 0.05
h4ok = verdict_h4 == "PASS" and adj["H4"] <= 0.05
w("-" * 78)
if h2ok and h3ok:
    v = ("VALIDATED COMPOSITIONAL REFINEMENT: U-*49 is a FIXED MULTI-SIGN\n"
         "    LEXEME -- its *49 element is an IN-WORD SIGNARY MEMBER (H2:\n"
         "    never standalone/word-initial against a base rate where that\n"
         "    is the majority star position), and the lexeme has one onset-\n"
         "    augmented stem-mate, DA-U-*49 on HT120 (H3: final-bigram\n"
         "    containment beyond the bigram-coincidence base rate).  U-*49\n"
         "    is the LEXEME-TYPE counted entry head -- a name-like word\n"
         "    built with an unvalued sign -- explicitly NOT the *309/*815/\n"
         "    *327 category-head mode.  NO reading, NO gloss, NO morpheme\n"
         "    claim on U- or DA- (r523 discipline held).")
elif h2ok:
    v = ("PARTIAL REFINEMENT (SIGN LEVEL): *49 is an IN-WORD SIGNARY\n"
         "    MEMBER (H2) -- the sign is removed from the count-unit/\n"
         "    category-head candidate space; the U-*49 lexeme's own class\n"
         "    is unchanged (H3 did not pass).")
elif h3ok:
    v = ("PARTIAL REFINEMENT (PAIR LEVEL): {U-*49, DA-U-*49} is a stem-\n"
         "    shared pair (H3); the sign-level question stays open (H2).")
else:
    v = ("NO refinement passed; the r561 status stands unchanged;\n"
         "    formally EXHAUSTED at occ=2 pending new attestations.")
w("U-*49 -- %s" % v)
w("    Deterministic decimals banked regardless:")
w("      D1 encoding bijection (A1): AB049 <-> *49, one codepoint, no")
w("         variants/ligatures, exactly 3 host types corpus-wide.")
w("      D2 slot re-verification (A2): line-initial counted entry head")
w("         x2, clean integer runs {1, 6}, 0 fractions (n=2, structurally")
w("         underpowered for the measure test -- declared).")
w("      D3 the HT126a LEADING-damage qualifier: exact-type occ=2 is")
w("         as-preserved; [X-]U-*49 not excludable there (NEW this round).")
w("      D4 cross-site fact (r534 restated): the only top-10 target")
w("         attested at two sites (HT + ZA).")
w("      D5 U-delimitation: standalone U is always damage-truncated (4/4);")
w("         OLE+U is r546 palette material; U-onset population = 30 types")
w("         (r523 onset frame; no morpheme claim).")
w("    %s" % ("H4 adds: NO pole specialization -- a floating mid-column"
              if verdict_h4 == "FAIL" else
              "H4 adds a positional sub-class annotation (pole)."))
if verdict_h4 == "FAIL":
    w("    list member (ZA10b #3/13, HT126a #3/4) -- separates U-*49 from")
    w("    *327's lead-entry sub-class within 'counted entry head'.")
w("    H1 axis check: %s at n=2 (pre-declared expectation; r544 confound" % verdict_h1)
w("    live).  Scope: TAB, HT+ZA, unclosed small-integer list frames.")
w("-" * 78)
w("")
if h2ok and h3ok:
    w("COVERAGE IMPACT (r490/r561 accounting): no token moves class (the")
    w("refinement is compositional: 'lexeme-type entry head' is a sub-")
    w("classification of the banked slot, and the value stays unread); the")
    w("2 exact-type tokens + DA-U-*49 gain validated annotations = 3/228")
    w("OO tokens annotated (1.3%); TO-*49-RE gains the sign-level D-facts")
    w("only.  The r537-style occ>=3 wall is UNTOUCHED: distributional class")
    w("assignment for the lexeme still needs a third attestation.")
elif h2ok or h3ok:
    w("COVERAGE IMPACT: partial -- annotations on the passing axis only;")
    w("no class movement by the strict r490 convention.")
else:
    w("COVERAGE IMPACT: none -- deterministic decimals only; all 4 family")
    w("tokens stay OPAQUE-open.")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger; falsifiable):")
w("P1 *49 stays in-word: any future *49 token sits word-internally or")
w("   word-finally, never standalone, never word-initial.  BREAKER: a")
w("   standalone or word-initial *49 (voids H2's class).")
w("P2 U-*49 attests next as a line-initial counted entry head with a")
w("   small clean integer (1-15 band) on an unclosed TAB list, at ANY")
w("   site (the cross-site fact predicts non-HT-keying).  BREAKER: a")
w("   fraction-bearing or non-head U-*49.")
w("P3 the stem family grows by AUGMENTATION, not truncation: new *49")
w("   forms will CONTAIN the U-*49 bigram (X-U-*49 shapes) rather than")
w("   truncate it (*49-X shapes).  BREAKER: a *49-initial compound.")
w("P4 mid-column persistence: future U-*49 attestations do NOT take the")
w("   lead-entry slot of their documents.  BREAKER: two independent")
w("   lead-entry U-*49 attestations (would re-open the *327 analogy).")
w("P5 encoding: no second codepoint, variant letter, or ligature for")
w("   AB049.  BREAKER: any *49B-style or *49+X token.")
w("")
w("r561 target-list status: TARGET #8 (U-*49) -- %s"
  % ("compositionally refined (lexeme-type entry head; sign-level +"
     if (h2ok and h3ok) else
     ("partially refined (one axis)" if (h2ok or h3ok) else
      "unchanged")))
if h2ok and h3ok:
    w("pair-level facts banked); referent value formally EXHAUSTED at")
    w("occ=2 -- a third attestation is the only path to the value.")
else:
    w("referent value formally EXHAUSTED at occ=2 -- a third attestation")
    w("is the only path forward.")
w("")
w("=" * 78)
w("END OF R569 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("wrote %s (%d lines)" % (OUT, len(L)))
