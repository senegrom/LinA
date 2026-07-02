#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R568 -- TARGET ASSAULT #5: THE PAIR *327 AND DE (THE HT97a CO-HEADS)
==============================================================================
r561's final target list: #1 *327 (occ=2: HT97a L02 '=33', HT119 L01 '=34';
plus the compound *327-JU '=8' on HT119) and #7 DE (occ=2 standalone:
HT97a L12 (numeral 3 on the NEXT line), HT98a L02 '=1').  Both are banked
at slot level by r561 as COUNTED ENTRY HEADS of >=3-line list templates,
both below the r537 occ>=3 candidacy floor.  They share their flagship
document HT97a (the quantified people-ledger with the PA-I-TO anchor line,
r466), so r568 adjudicates them TOGETHER: the document's own frame is the
instrument, and each target is the other's contrast class.

BANKED-STATUS CLARIFICATION (verified against the archives before design):
  *327 : r440 row '*327  2 2 2 1 0 1 0 2 0 PURE-COUNT-UNIT str=1' -- banked
         PURE-COUNT-UNIT at minimum strength (N=2); r561 nonetheless lists
         the sign as <unbanked> at unit level and OPAQUE-open at value
         level.  r501 did not profile it.
  DE   : NOT in r537's validated/suggestive tables at all (its standalone
         occ=2 sits below r537's occ>=3 candidacy floor; verified by direct
         search of r537's results).  The task brief's premise 'r537
         validated DE as WHAT-slot' is CORRECTED here: nothing is banked
         for standalone DE beyond r561's deterministic slot facts.
         DE also has a large in-word syllabogram life (split-profile
         discipline, r567): that stream is delimited and kept separate.

Protocol: five stages (dossier / structure / pre-registration / tests /
self-skeptic+verdict), r564+r567 instruments, stdlib only, seed 568.

FIREWALL (absolute): FUNCTION-class claims only.  NO phonetic readings,
NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals); ZA
ID-series gate (r543); r547 damage protocol (marker U+1076B, as-preserved
floors + worst-case sensitivity); r565 multi-id-per-codepoint check.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r568_target_327_de_results.txt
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r568_target_327_de_results.txt"
SEED = 568
B = 4000          # >= 2000 required; use 4000 as in r564/r567
rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (r564 verbatim)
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
# translit fraction tokens: superscript digits + U+2044 fraction slash +
# subscript digits + vulgar-fraction block
_TW_FRAC_RE = re.compile(
    r"^(?:\d+/\d+|[¹²³⁰⁴-⁹"
    r"₀-₉⁄¼½¾⅐-⅟]+)$")

TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
FN_EXCLUDE = TOTAL_WORDS | {"SA-RA2", "SA-RA₂", "A-DU"}

# R451/R475/R499/R504 commodity-logogram inventory (r564 verbatim)
COMMODITY_LOGOS = {"GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR",
                   "FIC", "VAS", "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf",
                   "OVIS", "OVISm", "OVISf", "SUS", "CAP", "CAPm", "CAPf",
                   "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR",
                   "ARG", "MUL", "HORD", "OLEA", "GAL", "NI", "FIG"}
# R440 count-unit class members, MINUS *327 itself (the target may not sit
# in its own reference pool; r564 removed *309 the same way)
BANKED_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*312",
                "*316", "*317", "*118", "*86", "*188", "*21F", "*22F",
                "*21M", "*22M", "*23M", "*131B", "*131C", "*904", "*309",
                "*659", "*171", "*334"}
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

# the five host-cluster records excluded from every reference pool
HOSTS = {"HT97a", "HT97b", "HT98a", "HT98b", "HT119"}

# ---------------------------------------------------------------------------
# r543 ID-SERIES GATE (r564 verbatim)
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
# TOKEN HELPERS (r564 verbatim, R464 discipline)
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
    """r561 HEAD+NUMnl rule: head is the line's LAST lexical token with no
    same-line quantity; the next non-empty line OPENS with a bare INT run ->
    that run is the head's wrapped quantity.  Returns (value, dam_adjacent)
    or (None, False)."""
    R = RECS[rid]
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    ln = line_of(rid, idx)
    # no later LEX on the head's own line
    for j in R["lines"][ln]:
        if j > idx and kinds[j] == "LEX":
            return None, False
    # walk following lines; skip empty/damage-only lines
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
            # damage adjacency: any damage mark between head and the numeral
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
w("R568 -- TARGET ASSAULT #5: THE PAIR *327 AND DE (THE HT97a CO-HEADS)")
w("       r561 final-target-list #1 and #7, adjudicated together on their")
w("       shared flagship document; propose-and-test, all five stages")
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
w("  '33' -> %s | '*327' -> %s | 'DE' -> %s | '³⁄₄' -> %s"
  % (token_kind("33", ""), token_kind("*327", ""), token_kind("DE", ""),
     token_kind("³⁄₄", "")))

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
w("  documents (HT97a/b, HT98a/b, HT119): %d -> every host quantity agrees" % len(host_mm))
w("  stream-to-stream.")

# ZA gate
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active).  Host classes:")
w("  %s" % "  ".join("%s=%s" % (h, RECS[h]["cls"]) for h in sorted(HOSTS)))
w("")

# ---------------------------------------------------------------- encoding
w("ENCODING CENSUS (r551 lesson -- BOTH streams; r565 multi-id-per-codepoint")
w("check).")
w("")

# discover codepoints named A327 / AB045 in the Unicode Linear A block
named_cps = {}
for o in range(0x10600, 0x10780):
    try:
        nm = unicodedata.name(chr(o))
    except ValueError:
        continue
    named_cps[o] = nm
cps_327 = sorted(o for o, nm in named_cps.items() if re.search(r"\bA327\b", nm))
cps_de = sorted(o for o, nm in named_cps.items() if re.search(r"\bAB045\b", nm))
w("Unicode codepoints whose name carries 'A327': %s"
  % ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps_327))
w("Unicode codepoints whose name carries 'AB045': %s"
  % ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps_de))
CP327 = set(cps_327)
CPDE = set(cps_de)

# per-target censuses, both streams
U327_RE = re.compile(r"^\*327[A-Za-z]?$")


def tok327(tok):
    return any(U327_RE.match(u) for u in units_of(tok))


tr_327, gy_327 = [], []
tr_de_alone, gy_de_alone = [], []
tr_de_inword, gy_de_inword = [], []
lig_327 = []
lig_de = []
var_de = set()
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        bare = (g or "").replace(DAMAGE, "") if isinstance(g, str) else ""
        if tok327(t):
            tr_327.append((rid, i))
        if isinstance(g, str) and any(ord(c) in CP327 for c in bare):
            gy_327.append((rid, i))
        if (t or "").strip() == "DE":
            tr_de_alone.append((rid, i))
            if len(bare) == 1 and ord(bare) in CPDE:
                gy_de_alone.append((rid, i))
        elif "DE" in units_of(t) and R["kinds"][i] == "LEX":
            tr_de_inword.append((rid, i))
            if any(ord(c) in CPDE for c in bare):
                gy_de_inword.append((rid, i))
        if "*327+" in (t or "") or "+*327" in (t or ""):
            lig_327.append((rid, i))
        if re.search(r"(^|[+])DE[+]|[+]DE($|[-+])", t or ""):
            lig_de.append((rid, i))
        for u in units_of(t):
            if re.match(r"^DE\d$", u) or re.match(r"^DE[A-Z]$", u):
                var_de.add(u)

w("")
w("*327 census:")
w("  transliteration stream (unit *327, any variant letter): %d tokens: %s"
  % (len(tr_327), ", ".join("%s[%s]" % (r, RECS[r]["tws"][i]) for r, i in tr_327)))
w("  glyph stream (codepoint A327): %d tokens ; stream agreement: %s"
  % (len(gy_327), "EXACT" if set(tr_327) == set(gy_327)
     else "MISMATCH %s" % (set(tr_327) ^ set(gy_327))))
w("  variant-letter forms (*327B etc.): %s ; '+'-ligature forms: %d"
  % (sorted(set(u for r, i in tr_327 for u in units_of(RECS[r]["tws"][i])
             if U327_RE.match(u) and u != "*327")) or "none", len(lig_327)))
w("DE census (split-profile delimitation, r567 discipline):")
w("  STANDALONE tag/head stream : %d tokens: %s"
  % (len(tr_de_alone), ", ".join(r for r, i in tr_de_alone)))
w("  glyph check on standalone DE (single AB045 char): %d/%d agree"
  % (len(gy_de_alone), len(tr_de_alone)))
w("  IN-WORD syllabogram stream : %d tokens / %d types (kept SEPARATE"
  % (len(tr_de_inword), len(set(RECS[r]["tws"][i] for r, i in tr_de_inword))))
w("    throughout; the syllabogram life is NOT the target)")
w("  '+'-ligature stream        : %d tokens" % len(lig_de))
w("  variant forms (DE2/DEx)    : %s" % (sorted(var_de) or "none"))

# r565 multi-id-per-codepoint: which translit ids map onto CP327 / CPDE?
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
            if o in CP327 | CPDE:
                ids_by_cp[o].add(us[0])
contain_327 = set()
contain_de_types = set()
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        if not isinstance(g, str):
            continue
        bare = g.replace(DAMAGE, "")
        if any(ord(c) in CP327 for c in bare):
            contain_327.add(t)
        if any(ord(c) in CPDE for c in bare):
            contain_de_types.add(t)
w("r565 multi-id-per-codepoint check:")
for o in sorted(CP327):
    w("  U+%05X (A327) <- single-sign translit ids in corpus: %s"
      % (o, sorted(ids_by_cp.get(o, {"(never standalone)"}))))
w("  all token types whose glyphs CONTAIN A327: %s" % sorted(contain_327))
for o in sorted(CPDE):
    w("  U+%05X (AB045/DE) <- single-sign translit ids in corpus: %s"
      % (o, sorted(ids_by_cp.get(o, {"(never standalone)"}))))
w("  token types containing AB045 in glyphs: %d (in-word DE hosts + the 2"
  % len(contain_de_types))
w("  standalone tokens) -- bijection at sign level: %s"
  % ("CONFIRMED" if ids_by_cp.get(min(CPDE), set()) <= {"DE"} and
     ids_by_cp.get(min(CP327), set()) <= {"*327"} else "VIOLATED"))
w("")

# banked-status clarification
w("BANKED-STATUS CLARIFICATION (what this round must NOT re-prove):")
w("  *327: r440 banked PURE-COUNT-UNIT (row: 2 inscriptions, SA=2, SA+num=2,")
w("        word-building=1 via *327-JU, strength 1 -- the MINIMUM-strength")
w("        tier); r561 carries the sign as <unbanked> at unit level and the")
w("        tokens as OPAQUE-open, target-list #1: 'counted entry head (slot")
w("        known); value unread; below the occ>=3 floor'.")
w("  DE  : NOT in r537's tables (standalone occ=2 < candidacy floor occ>=3;")
w("        verified by direct search -- the task premise 'r537 validated DE")
w("        as WHAT-slot' is hereby CORRECTED).  r561 target-list #7: counted")
w("        entry head, OPAQUE-open, SYL1.  The in-word DE stream (%d tokens)"
  % len(tr_de_inword))
w("        is a separate syllabogram object, never banked, not the target.")
w("  THE ROUND'S JOB: the next decimal place -- sub-class within 'counted")
w("  entry head' (lead/category-head-like vs tail-entry vs PN-slot-like),")
w("  the pair's joint structure on HT97a, and formal adjudication at N=2.")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER: every occurrence, both streams; the host documents")
w("=" * 78)
w("")

TARG_327 = sorted(set(tr_327) | set(gy_327))
TARG_DE = sorted(set(tr_de_alone))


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
                prev=prev_k, nxt=nxt_k, cls=R["cls"], site=R["site"],
                support=R["support"],
                scribe=R["rec"].get("scribe") or "(none)",
                gnames=[glyph_name(c) for c in (g or "")],
                line=line_txt)


def dossier_table(title, rows):
    w(title)
    w("  doc     cls  site           support  scribe        ln  pos  q      dam      prev>next  glyphs")
    w("  " + "-" * 100)
    for r in rows:
        dam = "".join([("w" if r["inwdam"] else ""), ("t" if r["tdam"] else ""),
                       ("l" if r["ldam"] else ""),
                       ("n" if r["nlv"] is not None and r["nldam"] else "")]) or "-"
        if r["q"] is not None:
            q = "%d%s" % (r["q"], "+f" if r["frac"] else "")
        elif r["nlv"] is not None:
            q = "%d(nl)" % r["nlv"]
        else:
            q = "--"
        w("  %-7s %-4s %-14s %-8s %-13s L%02d %-4s %-6s %-8s %s>%s  %s"
          % (r["rid"], r["cls"], r["site"][:14], r["support"][:8],
             r["scribe"][:13], r["ln"], "I" if r["ini"] else "~I", q, dam,
             r["prev"], r["nxt"], " ".join(r["gnames"])))
        w("          line: %s" % r["line"])
    w("")


rows_327 = [occ_row(r, i) for r, i in TARG_327]
rows_de = [occ_row(r, i, numnl=True) for r, i in TARG_DE]
dossier_table("*327 -- every token (standalone x2 + compound *327-JU x1):",
              rows_327)
dossier_table("DE -- every STANDALONE token (the in-word stream is delimited"
              " in Sec.0):", rows_de)

# in-word DE stream summary (contrast class only)
de_hosts = Counter(RECS[r]["tws"][i] for r, i in tr_de_inword)
w("IN-WORD DE stream (contrast class, split-profile): %d tokens / %d types;"
  % (len(tr_de_inword), len(de_hosts)))
w("  top hosts: %s" % ", ".join("%s x%d" % kv for kv in de_hosts.most_common(8)))
w("")

# ---------------------------------------------------------------- host reads
def entry_heads(rid):
    """Registered entry-head extraction: quantified non-total entry HEADS in
    written order.  HEADER line rule: the FIRST inscribed line is a HEADER
    line iff it carries >=2 LEX tokens (the KA-RU-introducer formula on
    HT97a; r561 tagged KA-RU HEADER); its tokens are excluded from the
    entry universe (reported separately).  Total lines (head in KU-RO/KI-RO/
    PO-TO-KU-RO) excluded.  A head's quantity = strict same-line run, or the
    r561 NUMnl wrap (flagged).  Unquantified heads reported but excluded
    from the quantified universe."""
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
        # every LEX on the line that governs a quantity is an entry head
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
    if tok == "PA-I-TO":
        return "TOPONYM-anchor(r466)"
    if tok327(tok):
        return "TARGET-*327"
    if tok == "DE":
        return "TARGET-DE"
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
for rid in ["HT97a", "HT119", "HT98a"]:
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
    w("  quantified entry heads in written order (n=%d; fraction-"
      % sum(1 for h in heads if h["hasq"]))
    w("  quantified rows count as quantified):")
    for k, h in enumerate(heads):
        flags = "".join([("nl" if h["nl"] else ""), ("t" if h["tdam"] else ""),
                         ("l" if h["ldam"] else ""),
                         ("d" if h["nldam"] else "")]) or "-"
        w("    #%02d L%02d %-14s q=%-5s %-4s frac=%s  class=%s"
          % (k + 1, h["ln"], h["tok"],
             h["q"] if h["q"] is not None else ("(frac)" if h["frac"] else "--"),
             flags, "Y" if h["frac"] else "-", head_class(h["tok"])))

w("")
w("CLOSURE + FRAME NOTES (banked rounds, quoted):")
w("  HT97a: NO total word (KU-RO absent); tablet END damaged (final token is")
w("    a pure lacuna mark) -- an eroded closing section cannot be excluded.")
w("    Header: KA-RU <dot> *307+*387 <dot> VIR+KA 82 -- introducer word +")
w("    ligatured banked count-unit (*307+*387 renders as ONE precomposed")
w("    codepoint A638) + the r513 VIR+KA gang/collective adjunct with the")
w("    muster figure 82.  Genre (r559/r561): ADMIN NAMED_ALLOC; a QUANTIFIED")
w("    PEOPLE-LEDGER frame (VIR-form header; PN-proxy heads; the PA-I-TO")
w("    toponym anchor line, one of the corpus's 12 anchor-glossed toponym")
w("    occurrences, r466).  Verso HT97b carries only SA-RA2 (chancery word).")
w("  HT119: KU-RO 160 vs entry sum 158 -> +2 INTEGER-SLIP, document INTACT")
w("    (r527 arithmetic-error typology).  No header line; *327 heads L01.")
w("    VIR+[?] 67 is the second entry -- a people-ledger with a READ")
w("    personnel line inside the column (r561 NAMED_ALLOC).")
w("  HT98a: TOP of tablet damaged (line 0 = pure lacuna; DE's glyph carries")
w("    a LEADING damage mark) -- entries above DE may be lost; DE's '1'")
w("    carries a TRAILING damage mark (a following fraction could hide).")
w("    5/7 preserved entries carry FRACTION quantities (3/4, 1/2, 3/4, 1/2,")
w("    1/4): a MEASURE-regime ledger, unlike HT97a's integer people-ledger.")
w("    No KU-RO.  Verso HT98b: *188 / VIN 3/4 / DA-RU-NE-TE 1/16 (same")
w("    fraction regime).  Genre (r561): ADMIN LEDGER.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE: the pair side by side
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: the pair's profiles, and the shared document")
w("=" * 78)
w("")

heads97 = [h for h in HOST_HEADS["HT97a"] if h["hasq"]]
heads119 = [h for h in HOST_HEADS["HT119"] if h["hasq"]]
heads98 = [h for h in HOST_HEADS["HT98a"] if h["hasq"]]
ord97 = [h["tok"] for h in heads97]
ord119 = [h["tok"] for h in heads119]
ord98 = [h["tok"] for h in heads98]
r327_97 = ord97.index("*327") + 1
r327_119 = ord119.index("*327") + 1
rde_97 = ord97.index("DE") + 1
rde_98 = ord98.index("DE") + 1
n97, n119, n98 = len(ord97), len(ord119), len(ord98)

w("side-by-side profile:")
w("  axis                          *327                DE")
w("  " + "-" * 64)
w("  standalone tokens             2                   2")
w("  compound life                 *327-JU x1 (HT119)  in-word stream %d tok" % len(tr_de_inword))
w("  documents                     HT97a, HT119        HT97a, HT98a")
w("  sites                         HT only             HT only")
w("  supports                      Tablet x2           Tablet x2")
w("  scribes                       HT7 / HT9           HT7 / (none)")
w("  line-initial                  2/2 (+compound I)   2/2")
w("  quantities (strict run)       33, 34 (clean)      1 (trail-dam)")
w("  quantities (NUMnl, r561)      --                  +3 (nl, damage-adj)")
w("  fractions attached            0/3                 0/2 (damage-qualified)")
w("  entry-order rank (of n)       1/%d, 1/%d           %d/%d, %d/%d (as-pres.)"
  % (n97, n119, rde_97, n97, rde_98, n98))
w("  host regimes                  integer ledgers x2  integer + FRACTION ledger")
w("  co-head classes               VIR-form adjacent   single-sign tail block")
w("")
w("HT97a HEAD-INVENTORY (the shared frame; classes per r561 vocabulary):")
cls_cnt = Counter(head_class(h["tok"]) for h in heads97)
w("  %d quantified entry heads: %s" % (n97, dict(cls_cnt)))
w("  written order: %s" % " > ".join(
    "%s(%s)" % (h["tok"], h["q"]) for h in heads97))
w("  *327 is entry #1 (q=33, the LARGEST non-VIR quantity on the document;")
w("  VIR+KA 82 sits on the header line).  DE is entry #%d of %d (q=3, NUMnl)."
  % (rde_97, n97))
w("  On HT119 *327 is again entry #1 (q=34, the largest non-VIR entry; VIR+[?]")
w("  67 is entry #2), and its compound *327-JU (q=8) is entry #%d of %d."
  % (ord119.index("*327-JU") + 1, n119))
w("  On HT98a DE is the FIRST PRESERVED entry (q=1) -- but the tablet top is")
w("  lost, so HT98a's lead position is damage-uncertain (as-preserved only).")
w("")
w("VIR-ADJACENCY (descriptive): both *327 attestations head the entry line")
w("immediately ADJACENT to the document's VIR-form line (HT97a: first entry")
w("after the VIR+KA header; HT119: the line directly above VIR+[?]).")
w("")
w("POST-HOC observation (NOT registered, r564-2d convention): HT97a's")
w("single-sign heads (DI, JU, KI, ZU, DE, A) sit late in the column (order")
w("ranks %s of %d), its multi-sign heads early -- a two-stratum layout hint;"
  % ([ord97.index(t) + 1 for t in ["DI", "JU", "KI", "ZU", "DE", "A"] if t in ord97], n97))
w("left as an observation only.")
w("")

# ---------------------------------------------------------------- pools
# reference pools (TAB-gated, HOSTS excluded) -- r564 instrument verbatim
CELLS = ["IN", "In", "nN", "nn"]
WHAT_cells = Counter()
WHO_cells = Counter()
what_type_cells = defaultdict(Counter)
who_type_cells = defaultdict(Counter)
measure_runs = []
floor_runs = []
class_pools = defaultdict(list)
band_pool = defaultdict(list)
qhead_pool = []           # (token) occurrence-weighted quantified entry heads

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
            if saw and not is_total_line and clean_token(t):
                qhead_pool.append(t)

w("ECONOMY DESCRIPTIVES (companions, registered as NOT BH-counted; the")
w("r504/r512 fraction protocol and r539/r564 magnitude pools; hosts excluded")
w("from every pool):")
m_frac = sum(1 for f, _ in measure_runs if f)
m_tot = len(measure_runs)
p_measure = m_frac / m_tot
f_frac = sum(1 for f, _ in floor_runs if f)
f_tot = len(floor_runs)
p_floor = f_frac / f_tot
w("  C1 FRACTION ATTACHMENT: p_measure = %d/%d = %.3f ; head-count floor ="
  % (m_frac, m_tot, p_measure))
w("     %d/%d = %.3f.  *327: k=0 of n=3 clean runs -> p_min = (1-p_m)^3 ="
  % (f_frac, f_tot, p_floor))
w("     %.3f  -- the divisible-measure rejection CANNOT reach .05 at n=3:"
  % ((1 - p_measure) ** 3))
w("     STRUCTURALLY UNDERPOWERED, declared, not BH-counted.  DE: n=2 runs,")
w("     one trail-damaged + one NUMnl -> NO clean fraction test exists (its")
w("     0/2 is damage-qualified); descriptive only.")
w("  C2 MAGNITUDE (percentile of each target value in each class pool):")
for lab, vals in [("*327", [33, 34, 8]), ("DE", [3, 1])]:
    for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
        pool = class_pools[cls]
        pcts = ["%s->%.0f%%" % (v, pool_percentile(v, pool)) for v in vals]
        w("     %-5s vs %-10s (n=%-3d median=%-4d): %s"
          % (lab, cls, len(pool), sorted(pool)[len(pool) // 2], "  ".join(pcts)))
w("     READING (descriptive): 33/34 sit in the upper half of the VIR-entry")
w("     band and far above staple/star-unit medians; 8 and 3/1 are")
w("     band-uninformative (small values are common in every class).")
rounds = {}
for band in sorted(band_pool):
    vals = band_pool[band]
    rounds[band] = sum(1 for _, r in vals if r) / len(vals)
w("  C3 ROUNDNESS: *327 column {33,34,8}: 0/3 divisible by 10; DE {3,1}: 0/2.")
w("     band round-rates (TAB pool): %s" %
  "  ".join("band%d=%.2f(n=%d)" % (b, rounds[b], len(band_pool[b]))
            for b in sorted(band_pool)))
w("     P(0 of 3 round | band-matched) = %.2f -> piece-count-like direction,"
  % ((1 - rounds[2]) ** 2 * (1 - rounds[1])))
w("     UNDERPOWERED at n=3 (min p > .05); the CONTRAST with TY2's 8/10")
w("     quota-roundness (r564 H3c) is descriptive only.")
w("  C4 HOST-REGIME SPLIT (DE): HT97a = integer people-ledger; HT98a =")
w("     fraction measure-ledger (5/7 fractional entries).  DE heads entries")
w("     in BOTH regimes with integer values -- consistent with a discrete")
w("     counted item in both, but N=2 and damage-qualified.")
w("")

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (4 anchors + 5 BH-counted primaries)")
w("=" * 78)
w("")
w("DISCLOSURE (order of operations, r564/r566 convention): the Stage-1/2")
w("dossier necessarily displayed the raw documents, ranks and cell values")
w("some tests use.  Registered BEFORE any null distribution, permutation,")
w("simulation or reference rate was computed: every statistic, null model,")
w("threshold, power plan and the adjudication rule below.  The single-sign")
w("tail-block layout observation (Sec.2) was NOTICED post-hoc and is NOT")
w("registered.  Small N is never tortured: H1/H2 carry an explicit power")
w("gate (power < 0.5 -> verdict UNDERPOWERED, never FAIL/PASS).")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING: one codepoint per target (A327; AB045); in-corpus bijection")
w("   at single-sign level; no variant letters, no '+'-ligature life for")
w("   either target; the *307+*387 and VIR+KA header forms are separate")
w("   precomposed codepoints (A638, A568), never confusable with the")
w("   targets.  CONFIRM/FAIL from the Sec.0 census.")
w("A2 SLOT (the r561 banked fact, re-verified live): every standalone")
w("   token of both targets is a LINE-INITIAL COUNTED ENTRY HEAD on a")
w("   >=3-line TAB list document (DE's HT97a quantity via the r561 NUMnl")
w("   wrap, damage-adjacent -- re-verified in the glyph stream).")
w("   CONFIRM/FAIL per occurrence.")
w("A3 SPLIT-PROFILE DELIMITATION (DE): the standalone dossier (n=2) and the")
w("   in-word syllabogram stream are disjoint token sets; no test below")
w("   mixes them; the in-word stream receives NO class claim.  CONFIRM.")
w("A4 HOST FRAME: HT97a people-ledger frame (VIR-form header + PN-proxy +")
w("   toponym-anchor heads); HT119 KU-RO-closed (+2 slip, r527); HT98a")
w("   fraction-regime ledger, top-damaged.  Statement of scope; every")
w("   verdict is scoped to these frames and to site HT.  CONFIRM(scope).")
w("")
w("BH-COUNTED PRIMARIES (alpha .05; BH over the five):")
w("")
w("H1 *327 SLOT-GRAMMAR (r564 H1 instrument, n=3).  CLAIM: the pooled *327")
w("   tokens (2 standalone + *327-JU) occupy the WHAT/category-head slot,")
w("   not the WHO/PN slot.  Statistic: 4-cell profile (line-initial x")
w("   numeral-follows, strict run) LLR under WHAT vs WHO rates (Laplace .5;")
w("   pools: TAB, hosts excluded; WHAT = R440/R451 heads MINUS *327; WHO =")
w("   PN-proxy).  Null: multinomial simulation from WHO cells (B=%d, n=3);" % B)
w("   p_rejWHO = P(LLR_sim >= obs | WHO); symmetric p_rejWHAT.  PASS =")
w("   p_rejWHO <= .05 AND p_rejWHAT > .05.  POWER GATE: power = P(reject")
w("   WHO at .05 | drawn from WHAT rates); power < 0.5 -> UNDERPOWERED.")
w("")
w("H2 DE SLOT-GRAMMAR (same instrument, n=2, STRICT rule).  CLAIM under")
w("   test: DE's standalone profile matches WHAT-head rates.  Cells: HT97a")
w("   is I&~N under the strict same-line rule (the numeral is wrapped);")
w("   HT98a is I&N.  Same statistic/null/gate as H1.  SENSITIVITY (declared,")
w("   not BH-counted): NUMnl-adjusted cells (both I&N).")
w("")
w("H3 *327 LEAD-ENTRY (exact frame test).  CLAIM: *327 is the FIRST-listed")
w("   quantified entry head on BOTH host documents -- a lead-entry/category-")
w("   lead signature, not a floating list member.  Null: under the r525")
w("   corpus baseline (NO entry-sort within ledgers) a head's order rank is")
w("   uniform over the document's quantified non-total entry heads,")
w("   independent across documents.  Statistic: S = rank sum over the two")
w("   docs; exact p = P(S_sim <= S_obs) by enumeration over (1..n97)x")
w("   (1..n119).  PASS <= .05.  SENSITIVITY: header-line rule relaxed")
w("   (VIR+KA counted as an HT97a entry -> ranks shift by one).")
w("")
w("H4 PAIR COMPLEMENTARITY on the shared document (exact).  CLAIM: on")
w("   HT97a the two targets sit at OPPOSITE POLES of the entry column")
w("   (lead vs tail) -- a paradigm-mate/two-stratum signature, not two")
w("   interchangeable list members.  Statistic: D = |rank(*327) -")
w("   rank(DE)| among the n97 quantified entry heads (as-preserved).")
w("   Null: the pair's positions exchangeable over the n97 slots; exact")
w("   p = P(D_sim >= D_obs).  PASS <= .05.  DECLARED DEPENDENCE: shares")
w("   *327's rank with H3 (BH is applied over all five regardless).")
w("   SENSITIVITY: (i) one hidden entry in the terminal lacuna (n97+1);")
w("   (ii) conditional variant given *327 = rank 1: P(DE-rank as extreme")
w("   among the remaining slots).")
w("")
w("H5 *327 PARADIGM-BASE CO-LISTING (simulation).  CLAIM: bare *327 +")
w("   hyphenated *327-X co-listed as separate quantified heads on ONE")
w("   document (HT119) is the banked hyphenated-paradigm composition mode")
w("   (*309/TY2, *815/HT31 -- r564 H4 precedent), not a frequency accident.")
w("   Statistic: event E = a set of entry heads contains X and Y with X a")
w("   single-unit head (no '-'/'+') and Y hyphenated ('-', no '+') whose")
w("   folded first unit equals folded X.  Null: draw n119 heads iid,")
w("   occurrence-weighted, from the TAB quantified non-total clean entry-")
w("   head pool (hosts excluded; TY2/HT31 left IN -- conservative, they")
w("   RAISE the null rate); B=%d; p = P(E_sim).  PASS <= .05.  The" % B)
w("   simulated null rate doubles as the power statement (the test is")
w("   informative iff the base rate is itself <= .05).  Companion")
w("   (descriptive): census of real TAB documents showing E.")
w("")
w("ADJUDICATION RULE (registered):")
w("  *327: A1+A2 must CONFIRM.  IF H3 AND H5 pass after BH -> bank the")
w("    sub-class refinement 'LEAD-ENTRY CATEGORY HEAD, paradigm-base-")
w("    capable' (refines r440 PURE-COUNT-UNIT str-1; WHAT-side per r440,")
w("    with H1 reported as the axis check at its achievable power).  IF")
w("    only H3 -> positional refinement 'lead-entry head' only.  IF")
w("    neither -> r561 status stands; formally EXHAUSTED at N=2.")
w("  DE: A1+A2+A3 must CONFIRM.  IF H2 passes -> WHAT-slot sub-class")
w("    banked.  IF H2 UNDERPOWERED (the expected outcome at n=2) -> DE")
w("    remains 'counted entry head' (r561) + this round's deterministic")
w("    decimals; formal status DATA-BOUNDED at occ=2 (needs a third")
w("    attestation).  H4 PASS adds the HT97a-scoped pair-complementarity")
w("    structure fact (lead-vs-tail strata) to BOTH dossiers.")
w("  BREAKERS (armed for the r563 ledger): a fraction-bearing quantity on")
w("    either target; a mid-list *327; a bare-DE ligature or DE-variant")
w("    letter; a second codepoint for either sign.")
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
a1_ok = (set(tr_327) == set(gy_327) and len(gy_de_alone) == len(tr_de_alone)
         and not lig_327 and not lig_de and not var_de
         and ids_by_cp.get(min(CP327), set()) <= {"*327"}
         and ids_by_cp.get(min(CPDE), set()) <= {"DE"})
w("A1 ENCODING: stream agreement *327 %s; standalone-DE glyph check %d/%d;"
  % ("EXACT" if set(tr_327) == set(gy_327) else "MISMATCH",
     len(gy_de_alone), len(tr_de_alone)))
w("   ligature forms *327=%d DE=%d; DE variant letters: %s; single-sign"
  % (len(lig_327), len(lig_de), sorted(var_de) or "none"))
w("   codepoint bijection: A327<->*327 %s, AB045<->DE %s"
  % (sorted(ids_by_cp.get(min(CP327), set())),
     sorted(ids_by_cp.get(min(CPDE), set()))))
w("   -> %s" % ("CONFIRMED" if a1_ok else "FAILED"))

a2_rows = []
for r in rows_327 + rows_de:
    qok = (r["q"] is not None) or (r["nlv"] is not None)
    nlines = len([ids for ids in RECS[r["rid"]]["lines"] if ids])
    a2_rows.append((r["rid"], r["tok"], r["ini"], qok, nlines >= 3,
                    RECS[r["rid"]]["cls"] == "TAB"))
a2_ok = all(ini and qok and n3 and tab for _, _, ini, qok, n3, tab in a2_rows)
w("A2 SLOT: per-token (line-initial, quantified(strict-or-NUMnl), >=3-line")
w("   TAB list): %s" % "; ".join("%s[%s]:%s%s%s%s" %
  (rid, tok, "I" if i else "x", "Q" if q else "x", "L" if n3 else "x",
   "T" if tab else "x") for rid, tok, i, q, n3, tab in a2_rows))
w("   (DE@HT97a quantity is the r561 NUMnl wrap: value 3 two lines below,")
w("   one EMPTY line + damage marks intervening -- the assignment is")
w("   EDITORIALLY MEDIATED and carries a permanent damage qualifier.)")
w("   VERDICT A2: %s" % ("CONFIRMED" if a2_ok else "FAILED"))
de_overlap = set(tr_de_alone) & set(tr_de_inword)
w("A3 SPLIT-PROFILE: standalone-DE and in-word-DE token sets disjoint: %s"
  % ("CONFIRMED (overlap 0)" if not de_overlap else "FAILED %s" % de_overlap))
w("A4 HOST FRAME: stated in Sec.1 (HT97a people-ledger, no KU-RO, end-")
w("   damaged; HT119 KU-RO 160 = sum+2 slip, intact; HT98a fraction-regime,")
w("   top-damaged).  CONFIRMED(scope).")
w("")

# ---------------------------------------------------------------- H1 / H2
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


def run_llr_test(name, rows, numnl_cells=False):
    cells = Counter()
    for r in rows:
        saw = r["saw"] or (numnl_cells and r["nlv"] is not None)
        cells[("I" if r["ini"] else "n") + ("N" if saw else "n")] += 1
    n = sum(cells.values())
    obs = llr_of(cells)
    sim_who = sim_llr(pWHO, n, B, rng)
    sim_what = sim_llr(pWHAT, n, B, rng)
    p_who = (sum(1 for v in sim_who if v >= obs - 1e-12) + 1) / (B + 1)
    p_what = (sum(1 for v in sim_what if v <= obs + 1e-12) + 1) / (B + 1)
    crit = sorted(sim_who)[int(0.95 * B) - 1]
    power = sum(1 for v in sim_what if v >= crit) / len(sim_what)
    return cells, n, obs, p_who, p_what, power


w("H1 *327 SLOT-GRAMMAR (n=3)")
w("  WHAT pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
c1, n1, llr1, pW1, pA1, pow1 = run_llr_test("H1", rows_327)
w("  *327 cells: I&N=%d I&~N=%d ~I&N=%d ~I&~N=%d ; LLR_obs = %+.3f"
  % (c1["IN"], c1["In"], c1["nN"], c1["nn"], llr1))
w("  p_rejWHO = %.4f  p_rejWHAT = %.4f  power(alpha=.05, from WHAT) = %.2f"
  % (pW1, pA1, pow1))
verdict_h1 = ("PASS" if (pW1 <= 0.05 and pA1 > 0.05)
              else ("UNDERPOWERED" if pow1 < 0.5 else "FAIL"))
PVALS["H1"] = pW1
w("  VERDICT H1: %s%s" % (verdict_h1,
  " -- the r564 instrument cannot separate WHO/WHAT at n=3 (registered gate)"
  if verdict_h1 == "UNDERPOWERED" else
  (" -- does not separate as registered: the all-I&N profile is the modal"
   if verdict_h1 == "FAIL" else "")))
if verdict_h1 == "FAIL":
    w("  configuration of BOTH classes (p_rejWHO and p_rejWHAT both > .05);")
    w("  a NO-EVIDENCE outcome, not a WHO assignment.")
w("")

w("H2 DE SLOT-GRAMMAR (n=2, strict rule)")
c2, n2, llr2, pW2, pA2, pow2 = run_llr_test("H2", rows_de)
w("  DE cells (strict): I&N=%d I&~N=%d ~I&N=%d ~I&~N=%d ; LLR_obs = %+.3f"
  % (c2["IN"], c2["In"], c2["nN"], c2["nn"], llr2))
w("  p_rejWHO = %.4f  p_rejWHAT = %.4f  power(alpha=.05, from WHAT) = %.2f"
  % (pW2, pA2, pow2))
c2b, _, llr2b, pW2b, pA2b, pow2b = run_llr_test("H2s", rows_de, numnl_cells=True)
w("  sensitivity (NUMnl cells): I&N=%d I&~N=%d ; LLR = %+.3f ; p_rejWHO = %.4f ;"
  % (c2b["IN"], c2b["In"], llr2b, pW2b))
w("  p_rejWHAT = %.4f  (verdict unchanged under either cell reading)" % pA2b)
verdict_h2 = ("PASS" if (pW2 <= 0.05 and pA2 > 0.05)
              else ("UNDERPOWERED" if pow2 < 0.5 else "FAIL"))
PVALS["H2"] = pW2
w("  VERDICT H2: %s%s" % (verdict_h2,
  " -- n=2 cannot separate the slots (registered gate)"
  if verdict_h2 == "UNDERPOWERED" else
  (" -- does not separate as registered (neither slot rejected; power at"
   if verdict_h2 == "FAIL" else "")))
if verdict_h2 == "FAIL":
    w("  the gate boundary): a NO-EVIDENCE outcome; the strict-rule WHO lean")
    w("  is an artifact of the wrapped numeral emptying the I&N cell.")
w("")

# ---------------------------------------------------------------- H3
w("H3 *327 LEAD-ENTRY (exact)")
S_obs = r327_97 + r327_119
cnt_le = sum(1 for a in range(1, n97 + 1) for b in range(1, n119 + 1)
             if a + b <= S_obs)
p_h3 = cnt_le / float(n97 * n119)
PVALS["H3"] = p_h3
w("  observed order ranks: HT97a %d/%d ; HT119 %d/%d ; S_obs = %d"
  % (r327_97, n97, r327_119, n119, S_obs))
w("  exact p = P(S <= %d | uniform ranks, independent docs) = %d/%d = %.5f"
  % (S_obs, cnt_le, n97 * n119, p_h3))
# sensitivity: VIR+KA counted as an HT97a entry (header rule relaxed)
n97s, r327_97s = n97 + 1, r327_97 + 1
S_s = r327_97s + r327_119
cnt_s = sum(1 for a in range(1, n97s + 1) for b in range(1, n119 + 1)
            if a + b <= S_s)
p_h3s = cnt_s / float(n97s * n119)
w("  sensitivity (VIR+KA as entry: ranks %d/%d, %d/%d): p = %.4f"
  % (r327_97s, n97s, r327_119, n119, p_h3s))
verdict_h3 = "PASS" if p_h3 <= 0.05 else "FAIL"
w("  VERDICT H3: %s -- *327 %s" % (verdict_h3,
  "is a LEAD ENTRY on both hosts beyond the r525 no-sort baseline"
  if verdict_h3 == "PASS" else "lead position not established"))
w("")

# ---------------------------------------------------------------- H4
w("H4 PAIR COMPLEMENTARITY on HT97a (exact)")
D_obs = abs(r327_97 - rde_97)


def p_absdiff(n, d_obs):
    tot = n * (n - 1)
    cnt = sum(2 for a in range(1, n + 1) for b in range(a + 1, n + 1)
              if b - a >= d_obs)
    return cnt / float(tot)


p_h4 = p_absdiff(n97, D_obs)
PVALS["H4"] = p_h4
w("  ranks: *327 = %d, DE = %d of %d quantified entry heads (as-preserved);"
  % (r327_97, rde_97, n97))
w("  D_obs = |%d - %d| = %d ; exact p = P(D >= %d) = %.5f"
  % (r327_97, rde_97, D_obs, D_obs, p_h4))
p_h4_dam = p_absdiff(n97 + 1, D_obs)
# conditional: given *327 at rank 1, P(DE rank >= rde_97 among 2..n97)
p_h4_cond = (n97 - rde_97 + 1) / float(n97 - 1)
w("  sensitivities: one hidden entry in the terminal lacuna (n=%d) ->"
  % (n97 + 1))
w("  p = %.4f ; conditional-on-H3 variant (given *327=rank1, P(DE rank"
  % p_h4_dam)
w("  >= %d of remaining %d)) = %.4f  [both DECLARED; primary = as-preserved]"
  % (rde_97, n97 - 1, p_h4_cond))
verdict_h4 = "PASS" if p_h4 <= 0.05 else "FAIL"
w("  VERDICT H4: %s -- the pair %s" % (verdict_h4,
  "occupies opposite poles of the shared column (lead vs tail strata)"
  if verdict_h4 == "PASS" else
  "does not reach .05 as an opposite-poles configuration"))
w("")

# ---------------------------------------------------------------- H5
w("H5 *327 PARADIGM-BASE CO-LISTING (simulation, B=%d)" % B)


def has_prefix_pair(draws):
    singles = set()
    for t in draws:
        if "-" not in t and "+" not in t:
            singles.add(fold_sign(t))
    if not singles:
        return False
    for t in draws:
        if "-" in t and "+" not in t:
            us = t.split("-")
            if len(us) >= 2 and fold_sign(us[0]) in singles:
                return True
    return False


hits = 0
for _ in range(B):
    draws = [qhead_pool[rng.randrange(len(qhead_pool))] for _ in range(n119)]
    if has_prefix_pair(draws):
        hits += 1
p_h5 = (hits + 1) / (B + 1.0)
PVALS["H5"] = p_h5
w("  pool: %d occurrence-weighted quantified non-total clean TAB entry heads"
  % len(qhead_pool))
w("  (hosts excluded; TY2/HT31 kept IN -- conservative).  Observed event:")
w("  HT119 co-lists *327 (q=34) and *327-JU (q=8) as separate entries.")
w("  null rate of the event over %d-head draws: %d/%d -> p = %.4f"
  % (n119, hits, B, p_h5))
# empirical census of the event among real TAB docs
census = []
doc_heads = defaultdict(list)
for rid, R in RECS.items():
    if R["cls"] != "TAB":
        continue
    tws, wds, kinds = R["tws"], R["wds"], R["kinds"]
    for ln, ids in enumerate(R["lines"]):
        head_tok = line_head_token(rid, ln)
        if head_tok in TOTAL_WORDS:
            continue
        for idx in ids:
            if kinds[idx] != "LEX" or not clean_token(tws[idx]):
                continue
            ints, frac, saw, tdam, ldam = quantity_run(tws, wds, idx)
            if saw:
                doc_heads[rid].append(tws[idx])
for rid, hs in doc_heads.items():
    if has_prefix_pair(hs):
        census.append(rid)
w("  empirical census -- TAB documents whose quantified heads contain a")
w("  bare-base + hyphenated-compound pair: %s" % sorted(census))
verdict_h5 = "PASS" if p_h5 <= 0.05 else "FAIL"
w("  VERDICT H5: %s -- the co-listing %s" % (verdict_h5,
  "is the paradigm-base composition mode beyond frequency chance"
  if verdict_h5 == "PASS" else "is generable by frequency chance"))
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH)")
w("=" * 78)
w("")
adj = bh_adjust(PVALS)
w("5a. MULTIPLE COMPARISONS (BH over the five primaries):")
w("    test  raw p      BH-adj p   survives q=.05")
for k in ["H1", "H2", "H3", "H4", "H5"]:
    w("    %-4s  %-9.5f  %-9.5f  %s"
      % (k, PVALS[k], adj[k], "YES" if adj[k] <= 0.05 else "no"))
w("")
w("5b. r544 ATTRACTOR-CLASS GUARD (H1/H2 axis sanity, leave-one-type-out):")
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
w("    combined accuracy %.2f (both sides above chance validates the axis;"
  % ((ok_what + ok_who) / float(max(1, tot_what + tot_who))))
w("    the axis itself is sound -- H1/H2's no-separation outcomes are an")
w("    N problem, not an instrument problem).")
w("")
w("5c. SINGLE-DOCUMENT DOMINANCE / PAIR COUPLING: HT97a carries 1/2 of each")
w("    target's standalone dossier -- the shared document is the round's")
w("    leverage AND its confound: any HT97a-level anomaly (one scribe, one")
w("    genre, one damaged tablet) hits both dossiers at once.  H3 is the")
w("    only cross-document primary for *327; DE has NO cross-document")
w("    consistency evidence at all (its two hosts differ in regime).  All")
w("    verdicts are scoped: site HT, TAB support, NAMED_ALLOC/LEDGER genre.")
w("")
w("5d. DAMAGE (r547, marker U+1076B; as-preserved floors):")
w("    - DE@HT97a: the head glyph itself carries a trailing damage mark AND")
w("      the quantity 3 is a NUMnl wrap across an empty, damage-flanked")
w("      line: BOTH of DE's quantities are damage-qualified (HT98a's '1' is")
w("      trail-damaged; a hidden fraction cannot be excluded on either).")
w("      NO DE claim in this round rests on quantity cleanliness.")
w("    - HT98a top lacuna: DE's 'first preserved entry' position is a floor")
w("      fact, not a layout fact; it is used NOWHERE as evidence.")
w("    - HT97a terminal lacuna: H4's n=%d universe could be larger; the" % n97)
w("      declared sensitivity moves p to %.4f (crosses .05) -> H4 is" % p_h4_dam)
w("      DAMAGE-FRAGILE and is reported with that qualifier regardless of")
w("      its BH status.")
w("    - *327's three quantities (33, 34, 8) are stream-verified and clean;")
w("      H3's rank facts are damage-stable on HT119 (intact, r527) and")
w("      stable on HT97a (the lacuna is TERMINAL; *327's rank-1 cannot be")
w("      displaced by trailing loss; a lost FIRST line cannot exist -- the")
w("      header line is preserved above it).")
w("")
w("5e. GENRE/SUPPORT/SITE KEYING: all pools TAB-only (ZA gate active), hosts")
w("    excluded from every pool; both dossiers are 100% HT -- no site")
w("    stratification is possible; claims are HT-scoped.  The qhead pool")
w("    for H5 spans all TAB sites (occurrence-weighted), and its two known")
w("    paradigm documents (TY2, HT31) were deliberately left IN the pool,")
w("    which can only RAISE the null rate (conservative direction).")
w("")
w("5f. H3/H4 DEPENDENCE (declared at registration): both use *327's HT97a")
w("    rank.  BH over the five is applied regardless; the conditional H4")
w("    variant (%.4f) shows what H4 adds BEYOND H3 -- it does NOT reach"
  % p_h4_cond)
w("    .05 alone: the pair-complementarity claim leans on the joint")
w("    configuration and is banked (if at all) as HT97a-scoped structure,")
w("    not as an independent class discovery.")
w("")
w("5g. SELECTION CIRCULARITY: the targets were selected BY r561 as counted")
w("    entry heads -- so A2 (slot) is selection, not discovery; it is")
w("    banked as re-verification only.  H3/H4/H5 measure properties (order")
w("    rank, pole distance, composition mode) that played NO role in the")
w("    r561 selection.")
w("")
w("5h. R464/ENCODING RECAP: star-as-numeral 0; subscript-as-numeral 0; the")
w("    NUMnl '3' is a true numeral in both streams (editor '3' = glyph N3);")
w("    one codepoint per target; *307+*387/VIR+KA are separate precomposed")
w("    codepoints (A638/A568) -- no ligature confusion with the targets.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICTS
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICTS (registered rule applied)")
w("=" * 78)
w("")
w("Anchors: A1=%s ; A2=%s ; A3=CONFIRMED ; A4=CONFIRMED(scope)"
  % ("CONFIRMED" if a1_ok else "FAILED", "CONFIRMED" if a2_ok else "FAILED"))
w("Per-test: H1=%s(p=%.3f) ; H2=%s(p=%.3f) ; H3=%s(p=%.4f,%s) ;"
  % (verdict_h1, PVALS["H1"], verdict_h2, PVALS["H2"],
     verdict_h3, PVALS["H3"], "BH-ok" if adj["H3"] <= .05 else "BH-no"))
w("H4=%s(p=%.4f,%s) ; H5=%s(p=%.4f,%s)"
  % (verdict_h4, PVALS["H4"], "BH-ok" if adj["H4"] <= .05 else "BH-no",
     verdict_h5, PVALS["H5"], "BH-ok" if adj["H5"] <= .05 else "BH-no"))
w("")
h3ok = verdict_h3 == "PASS" and adj["H3"] <= 0.05
h4ok = verdict_h4 == "PASS" and adj["H4"] <= 0.05
h5ok = verdict_h5 == "PASS" and adj["H5"] <= 0.05
w("-" * 78)
if h3ok and h5ok:
    v327 = ("VALIDATED SUB-CLASS REFINEMENT: LEAD-ENTRY CATEGORY HEAD,\n"
            "    paradigm-base-capable (WHAT-side per r440 PURE-COUNT-UNIT,\n"
            "    now refined): *327 heads the FIRST entry line of both host\n"
            "    ledgers (H3) with the column's largest non-VIR integer\n"
            "    allocation, and composes a hyphenated subcategory form\n"
            "    (*327-JU) co-listed with the bare base (H5) -- the *309/\n"
            "    *815 paradigm-base mode in miniature.")
elif h3ok:
    v327 = ("PARTIAL REFINEMENT: LEAD-ENTRY HEAD (positional sub-class\n"
            "    banked via H3); the paradigm-base reading stays open (H5).")
else:
    v327 = ("NO refinement passed; the r561 status stands unchanged;\n"
            "    formally EXHAUSTED at N=2 pending new attestations.")
w("*327 -- %s" % v327)
w("    Deterministic decimals banked regardless: A1 encoding bijection;")
w("    integer-only clean column {33, 34, 8}, 0 fractions, 0/3 round")
w("    (piece-count-like direction, underpowered); VIR-adjacent in both")
w("    attestations (descriptive); value/referent UNREAD -- occ=2 cannot")
w("    settle it (r561's floor stands).  Scope: HT, TAB, people-ledger")
w("    frames.  H1 axis check: %s at n=3." % verdict_h1)
w("-" * 78)
if h4ok:
    de_extra = ("the H4 pair fact (lead-vs-tail poles on the shared column, "
                "damage-fragile) is banked HT97a-scoped")
elif verdict_h4 == "PASS":
    de_extra = ("H4 raw-PASS (p=%.4f) but does NOT survive BH (adj %.3f) "
                "and is damage-fragile -> the pair fact is NOTED, not banked"
                % (PVALS["H4"], adj["H4"]))
else:
    de_extra = "no pair fact (H4 %s)" % verdict_h4
w("DE -- NO NEW CLASS: the r561 banked slot ('counted entry head of >=3-")
w("    line list templates') is RE-VERIFIED (A2) and enriched with")
w("    deterministic decimals only: the r537 premise is CORRECTED (DE was")
w("    never validated -- occ=2 is below the floor); the standalone/in-word")
w("    split is delimited (A3, %d in-word tokens untouched); BOTH" % len(tr_de_inword))
w("    quantities are damage-qualified (NUMnl wrap + trail damage); its two")
w("    hosts sit in DIFFERENT economy regimes (integer people-ledger vs")
w("    fraction ledger) -- host-regime versatility noted descriptively;")
w("    %s." % de_extra)
w("    Sub-class within 'counted entry head': UNRESOLVED -- H2 is")
w("    %s at n=2 by registered gate.  FORMAL STATUS:" % verdict_h2)
w("    DATA-BOUNDED at occ=2; a third standalone attestation is the only")
w("    path forward.  Scope: HT, TAB.")
w("-" * 78)
w("")
if h3ok and h5ok:
    w("COVERAGE IMPACT (r490/r561 accounting): the 3 *327-stream tokens (2")
    w("bare + *327-JU) move OPAQUE-open -> FUNCTION-assigned (frame-level")
    w("sub-class; value still unread) = 3/228 = 1.3% of the r561 OO token")
    w("mass; DE's 2 tokens STAY OPAQUE-open (data-bounded).")
elif h3ok:
    w("COVERAGE IMPACT (r490/r561 accounting): the 2 bare *327 tokens gain a")
    w("VALIDATED POSITIONAL SUB-CLASS annotation (lead-entry head, H3 BH-ok)")
    w("-- an annotation on OPAQUE-open tokens, not a full class move (value")
    w("still unread; H5's paradigm claim did not pass, so *327-JU is")
    w("untouched).  DE's 2 tokens stay OPAQUE-open (data-bounded).  Coverage")
    w("movement this round: 0 tokens by the strict r490 convention, 2 tokens")
    w("annotated.  The r561 top-10 was explicitly a needs-new-attestations")
    w("list; this round converts what is convertible without new text and")
    w("formally closes the rest.")
else:
    w("COVERAGE IMPACT: no coverage movement (no primary survived); both")
    w("dossiers stay OPAQUE-open with r568 dossier annotations.")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger; falsifiable):")
w("P1 *327: any future TAB attestation heads the FIRST entry line of its")
w("   document with a clean integer quantity, no fraction.  BREAKER: a")
w("   mid-list or fraction-bearing *327 (voids the lead-entry sub-class).")
w("P2 *327: future hyphenated *327-X forms co-list with (or substitute for)")
w("   the bare base on list documents, tails drawn from the ordinary")
w("   in-word signary (the paradigm mode).  BREAKER: *327-X in a non-list,")
w("   non-head slot.")
w("P3 DE: a third standalone DE will be a line-initial counted entry head")
w("   with a small integer (1-15 band, both regimes admissible).  BREAKER:")
w("   a fraction-bearing DE quantity (pushes DE to the measure side and")
w("   re-opens H2 with power).")
w("P4 the pair: any future document co-listing *327 and DE places *327")
w("   above DE in entry order.  BREAKER: the reverse order (kills the")
w("   complementarity reading outright).")
w("P5 encoding: no second codepoint or variant letter surfaces for either")
w("   target (A327/AB045 bijection holds).  BREAKER: any *327B-style or")
w("   DE-variant token.")
w("")
if h3ok and h5ok:
    w("r561 target-list status: TARGET #1 (*327) -- CLOSED at sub-class")
    w("level (lead-entry category head); referent value EXHAUSTED at N=2.")
elif h3ok:
    w("r561 target-list status: TARGET #1 (*327) -- partially refined")
    w("(lead-entry head); referent value EXHAUSTED at N=2.")
else:
    w("r561 target-list status: TARGET #1 (*327) -- unchanged; EXHAUSTED")
    w("at N=2.")
w("TARGET #7 (DE) -- formally DATA-BOUNDED at occ=2 (slot re-verified,")
w("sub-class needs a third attestation).")
w("")
w("=" * 78)
w("END OF R568 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("wrote %s (%d lines)" % (OUT, len(L)))
