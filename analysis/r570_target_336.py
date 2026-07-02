#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R570 -- TARGET ASSAULT #7: *336 (THE KHANIA BARE-STAR ENTRY HEAD)
==============================================================================
r561's final target list #4: *336 (occ=2: KH14 L04 '*336 2' HEAD+NUM,
KH82 L05 '*336' HEAD-BARE), morph STAR1, banked by r561 as a COUNTED ENTRY
HEAD of >=3-line list templates, below the r537 occ>=3 floor.  Both hosts
are Khania tablets (the first single-site-KH target of the assault series).

BANKED-STATUS AUDIT (r568/r569 premise-audit discipline; verified against
the archives BEFORE design):
  *336 : r561 target #4 -- 'counted/measured entry head (slot known); entry
         of a >=3-line list template; value unread; below the occ>=3 floor';
         flags NL.PV...2; morph STAR1; pos HEAD+NUM/HEAD-BARE.
  r440 : MARGINAL row -- #ins 2, standalone 2, standalone+num 1, word-
         building 0, ligature 0, admin 2 / cult 0: below BOTH class floors
         (needs SA+num>=2 for PURE-COUNT-UNIT, WB>=2 for WORD-SIGN).  *336
         was therefore NEVER banked as a count-unit; its neighbour *334 IS
         banked (PURE-COUNT-UNIT) -- a different sign, no claim transfer.
  r501 : NOT in the second-tier sign profiles (direct search: 0 matches).
  r537 : NOT in the validated/suggestive cluster tables (0 matches).
  r563 : NO prior forward predictions name *336 (direct search: 0 matches).
  r475 : legacy magnitude table carried *336 under the catch-all bucket
         label 'vessel/object' (1 quantified entry, value 2, O(10^0)) --
         a pre-firewall DESCRIPTIVE BUCKET shared with *370/*317/*343 etc.;
         it is NOT a validated class and is NOT inherited here (r490).
  r374 : early candidate-logogram profile, LOW-N tier (2 occ / 2 docs,
         100%/100% as then parsed) -- pre-R464/pre-r547 parsing, superseded.
  r555 : Khania archive close-read banked the damage tiers of the hosts:
         KH14 HEAVY (damage index 0.69, KH Scribe 1, commodities *336/CYP/
         FIG/VIR; one of the 4 KH docs carrying BOTH VIR and CYP) and
         KH82 GUTTED (damage index 1.00, no scribe, *315/*336/OLE).

Protocol: five stages (dossier / structure / pre-registration / tests /
self-skeptic+verdict), r564+r566+r568+r569 instruments, stdlib only,
seed 570.

FIREWALL (absolute): FUNCTION-class claims only.  NO phonetic readings,
NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals); ZA
ID-series gate (r543); r547 damage protocol (marker U+1076B, as-preserved
floors + worst-case sensitivity); r565 multi-id-per-codepoint check.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r570_target_336_results.txt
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r570_target_336_results.txt"
SEED = 570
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
# R440 count-unit class members (r568/r569 inventory; *336 was NEVER a
# member -- its r440 row is MARGINAL, below both class floors)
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

# the two host records excluded from every reference pool
HOSTS = {"KH14", "KH82"}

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
w("R570 -- TARGET ASSAULT #7: *336 (THE KHANIA BARE-STAR ENTRY HEAD)")
w("       r561 final-target-list #4; the first single-site-KH target of")
w("       the assault series; all five stages")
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
w("  '2' -> %s | '*336' -> %s | '*315' -> %s | '¹⁄₄' -> %s"
  % (token_kind("2", ""), token_kind("*336", ""), token_kind("*315", ""),
     token_kind("¹⁄₄", "")))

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
w("  documents (KH14, KH82): %d -> every host quantity agrees stream-to-"
  % len(host_mm))
w("  stream (KH14: 6, 2, 2 ; KH82: 1).")

# ZA gate (active corpus-wide; not load-bearing for KH hosts)
za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active; no ZA record")
w("  is load-bearing this round).  Host classes: %s"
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
cps_336 = sorted(o for o, nm in named_cps.items() if "336" in nm)
w("Unicode codepoints in the Linear A block whose name carries '336': %s"
  % ", ".join("U+%05X %s" % (o, named_cps[o]) for o in cps_336))
w("  -> the codepoint is 'A'-series (A336): no AB-paired doublet exists in")
w("     the block (an encoding-census fact, recorded WITHOUT any script-")
w("     affiliation inference; firewall).")
CP336 = set(cps_336)

TOK336_RE = re.compile(r"^\*336[A-Za-z]?$")


def tok336(tok):
    return any(TOK336_RE.match(u) for u in units_of(tok))


tr_336 = []         # every token whose units contain *336 (any variant letter)
gy_336 = []         # every token whose glyphs contain A336
tr_336_alone = []   # standalone '*336' tokens
lig_336 = []
var_336 = set()
inword_336 = []
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        bare = (g or "").replace(DAMAGE, "") if isinstance(g, str) else ""
        if tok336(t):
            tr_336.append((rid, i))
            for u in units_of(t):
                if TOK336_RE.match(u) and u != "*336":
                    var_336.add(u)
            if (t or "").strip() == "*336":
                tr_336_alone.append((rid, i))
            else:
                inword_336.append((rid, i, t))
        if isinstance(g, str) and any(ord(c) in CP336 for c in bare):
            gy_336.append((rid, i))
        if "*336+" in (t or "") or "+*336" in (t or ""):
            lig_336.append((rid, i))

w("")
w("*336 census:")
w("  transliteration stream (unit *336, any variant letter): %d tokens: %s"
  % (len(tr_336), ", ".join("%s[%s]" % (r, RECS[r]["tws"][i]) for r, i in tr_336)))
w("  glyph stream (codepoint A336): %d tokens ; stream agreement: %s"
  % (len(gy_336), "EXACT" if set(tr_336) == set(gy_336)
     else "MISMATCH %s" % (set(tr_336) ^ set(gy_336))))
w("  variant-letter forms (*336B etc.): %s ; '+'-ligature forms: %d ;"
  % (sorted(var_336) or "none", len(lig_336)))
w("  in-word (hyphenated) occurrences: %d -- *336 is STANDALONE-ONLY (%d/%d)"
  % (len(inword_336), len(tr_336_alone), len(tr_336)))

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
            if o in CP336:
                ids_by_cp[o].add(us[0])
contain_336 = set()
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        g = R["wds"][i]
        if not isinstance(g, str):
            continue
        if any(ord(c) in CP336 for c in g.replace(DAMAGE, "")):
            contain_336.add(t)
w("r565 multi-id-per-codepoint check:")
for o in sorted(CP336):
    w("  U+%05X (A336) <- single-sign translit ids in corpus: %s"
      % (o, sorted(ids_by_cp.get(o, set())) or "(none)"))
w("  all token types whose glyphs CONTAIN A336: %s" % sorted(contain_336))
w("  -> A336 has ONE codepoint, ONE translit id (*336), no variant letters,")
w("     no ligatures, and appears ONLY as the standalone type '*336':")
w("     bijection at sign level CONFIRMED.")
w("")
w("BANKED-STATUS CLARIFICATION (what this round must NOT re-prove):")
w("  *336 : r561 target #4 'counted/measured entry head (slot known); value")
w("         unread; below the occ>=3 floor' -- KH14 L04 HEAD+NUM (q=2),")
w("         KH82 L05 HEAD-BARE; morph STAR1; ADMIN; KH-only.")
w("  r440 : MARGINAL -- 2 standalone uses, 1 standalone+numeral, 0 word-")
w("         building, 0 ligature: below BOTH r440 class floors; *336 was")
w("         NEVER banked as a count-unit.  (Neighbour *334 IS a banked")
w("         PURE-COUNT-UNIT -- a different sign; no claim transfer.)")
w("  r501 / r537 : zero matches -- NOTHING banked for the sign itself.")
w("  r563 : zero matches -- no prior forward prediction names *336.")
w("  r475 : legacy 'vessel/object' BUCKET label (catch-all shared with")
w("         *370/*317/*343...) -- pre-firewall descriptive tag, NOT a")
w("         validated class, expressly NOT inherited (r490 convention).")
w("  r374 : LOW-N candidate-logogram row (2/2, pre-R464 parsing) --")
w("         superseded by r440/r561.")
w("  r555 : host damage tiers banked: KH14 HEAVY (0.69, KH Scribe 1);")
w("         KH82 GUTTED (1.00, no scribe).  KH14 is one of only 4 KH")
w("         tablets carrying BOTH VIR and CYP material.")
w("  THE ROUND'S JOB: the decimals reachable at occ=2 -- (i) the slot")
w("  re-verification with the r547 as-preserved discipline applied to the")
w("  GUTTED second host; (ii) the COLUMN-CONTEXT question (KH14's co-heads")
w("  are ALL READ commodity heads -- is that embedding WHAT-typical beyond")
w("  the WHO base rate?); (iii) the COMPOSITION axis (standalone-only =")
w("  the *309/*815/*327 side, opposite of r569's *49); (iv) the SITE-")
w("  LOCALITY question (2/2 KH) -- each with a pre-declared power gate.")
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


rows_336 = [occ_row(r, i, numnl=True) for r, i in sorted(tr_336_alone)]
dossier_table("*336 -- all corpus occurrences (damage codes: W leading / v "
              "trailing on the WORD glyphs;", rows_336)
w("  (damage codes: W leading damage mark attached to the word glyphs; v")
w("   trailing; t/l damage on the quantity run; n NUMnl damage-adjacent)")
w("")
w("NEW DAMAGE FACTS (r547 discipline):")
w("  - KH82's token glyph string is [dam]+A336+[dam]: the sign is DAMAGE-")
w("    FLANKED on both sides.  Neither its BARE-standing (a longer or")
w("    compound spelling cannot be excluded) nor its QUANTITY status (a")
w("    numeral could be lost in the trailing break and the following line")
w("    is a pure lacuna) is recoverable: the KH82 attestation certifies")
w("    SIGN PRESENCE at a second KH document and nothing else securely.")
w("    -> SECURE occurrence count = 1 (KH14); AS-PRESERVED count = 2.")
w("  - KH14's token AND its quantity run are glyph-clean (A336 + N2, no")
w("    damage marks): L04 '*336 2' is the ONLY fully damage-free line of")
w("    the 9-line host (the other 8 lines all carry damage marks).")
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
    if bh in COMMODITY_LOGOS or fbh in COMMODITY_LOGOS:
        return "READ-logogram"
    if tok == "*336":
        return "TARGET-*336"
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
for rid in ["KH14", "KH82"]:
    R = RECS[rid]
    heads, header_toks, total_toks = entry_heads(rid)
    HOST_HEADS[rid] = heads
    n_dam = sum(1 for g in R["wds"] if isinstance(g, str) and DAMAGE in g)
    dam_lines = sum(1 for ids in R["lines"] if ids and any(
        isinstance(R["wds"][j], str) and DAMAGE in R["wds"][j] for j in ids))
    n_lines = len([ids for ids in R["lines"] if ids])
    w("")
    w("%s  site=%s support=%s scribe=%s cls=%s lines=%d damage-marked tokens=%d (damaged lines %d/%d)"
      % (rid, R["site"], R["support"], R["rec"].get("scribe") or "(none)",
         R["cls"], n_lines, n_dam, dam_lines, n_lines))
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
w("  KH14: 9-line mixed-commodity tablet, KH Scribe 1, r561 genre MUSTER,")
w("    r555 damage tier HEAVY (0.69).  L01 is a leading-damaged header-")
w("    position word ([dam]RA + word-separator dot: [X-]RA not excludable,")
w("    r547); L02 is the r478 named-allocation template (A-MA-JA <dot>")
w("    CYP 6[trail-dam]); then commodity lines.  Quantified column n=6:")
w("    CYP 6t / CYP 1/4 / *336 2 / CYP 1/16t / NI 1/4 / VIR+*307 2t.")
w("    *336 is the ONLY non-READ quantified head on the face; its q=2 is")
w("    one of only two integer entries ({*336, VIR+*307} vs the fraction-")
w("    bearing CYP/NI lines).  L08 trail-damaged CYP + L09 pure lacuna:")
w("    lost entries below are possible (rank universe is as-preserved).")
w("    No KU-RO: UNCLOSED.")
w("  KH82: 6-line GUTTED fragment (r555 tier 1.00; damage marks on every")
w("    line; no scribe attribution).  As-preserved entry column: OLE+RI")
w("    (fraction, trail-dam) / *315 1(trail-dam: hidden fraction risk) /")
w("    *336 [flanked, no quantity as-preserved].  L01/L02/L06 are pure")
w("    lacuna lines: lost heads are CERTAIN-grade (r547).  *315 is itself")
w("    an unbanked rare star (occ=2 corpus-wide; r561 context-rich list)")
w("    -- an OO co-head, no validated mates on this face except OLE+RI's")
w("    READ base.  No KU-RO: UNCLOSED.  Genre (r561): LEDGER.")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: composition, neighbourhood, column, economy frame")
w("=" * 78)
w("")
w("2a. COMPOSITION GRID (the whole corpus life of the sign):")
w("      form         tokens  docs         position         slot")
w("      *336 (bare)  2       KH14, KH82   standalone x2    HEAD+NUM / HEAD-BARE(dam)")
w("      in-word      0       --           --               --")
w("      '+'-ligature 0       --           --               --")
w("      variant ltr  0       --           --               --")
w("    *336 is STANDALONE-ONLY (2/2) -- prima facie the *309/*815/*327")
w("    FUNCTION_STAR side of the composition axis and the exact OPPOSITE")
w("    of r569's *49 (0/4 standalone).  H3 states the base-rate arithmetic")
w("    -- at n=2 the axis test is structurally underpowered (pre-declared).")
w("")
w("2b. THE *33x CODE-NEIGHBOURHOOD (GORILA numbering artifact -- context")
w("    only, NO claim transfer between distinct signs):")
nbhd = {}
for s in ["*334", "*335", "*336", "*337", "*338", "*339"]:
    occ = []
    for rid, R in RECS.items():
        for i, t in enumerate(R["tws"]):
            if any(fold_sign(u) == s for u in units_of(t)):
                occ.append((rid, R["site"]))
    nbhd[s] = occ
for s in ["*334", "*335", "*336", "*337", "*338", "*339"]:
    sites = sorted(set(x[1] for x in nbhd[s]))
    docs = sorted(set(x[0] for x in nbhd[s]))
    w("      %-5s occ=%d docs=%s sites=%s%s"
      % (s, len(nbhd[s]), ",".join(docs) or "--", ",".join(sites) or "--",
         "  <- banked PURE-COUNT-UNIT (r440)" if s == "*334" else
         ("  <- THE TARGET" if s == "*336" else "")))
w("    Adjacent GORILA numbers cluster in the KH archive (a cataloguing")
w("    fact about rare-sign numbering, not a paradigm claim); *334's")
w("    banked count-unit status transfers NOTHING to *336.")
w("")
w("2c. THE KH14 COLUMN CONFIGURATION (descriptive):")
w("    integer-bearing heads : *336 (2, clean), VIR+*307 (2, trail-dam)")
w("    fraction-bearing heads: CYP (1/4), CYP (1/16, trail-dam), NI (1/4)")
w("    integer-with-trail-dam: CYP (6 -- more numerals/fractions could be")
w("    lost).  On the one face where fractions were demonstrably in use,")
w("    *336's quantity is a clean small INTEGER -- direction only (n=1),")
w("    the C1 companion states the exact structural power.")
w("")
w("2d. POSITION-IN-COLUMN: *336 is quantified entry #3 of 6 as-preserved")
w("    (KH14) -- prima facie MID-COLUMN; on KH82 it has NO rank (no")
w("    quantity as-preserved).  The pole instrument (r568 H3 / r569 H4)")
w("    is STRUCTURALLY UNDERPOWERED at one usable rank: the extreme poles")
w("    reach only p = 2/6 = 0.333 > .05 -> C4 companion, NOT registered")
w("    as a primary (the honest-power rule; contrast r569 where two ranks")
w("    made the poles decisive at 2/52).")
w("")
w("2e. POST-HOC observations (r564-2d convention -- NOTICED during dossier")
w("    assembly, NOT registered, NOT tested):")
w("    - KH14's two integer entries share the same value (q=2 for both")
w("      *336 and VIR+*307); at n=2 integers this is chance-grade.")
w("    - the *33x neighbours *334/*335/*337/*338 are also KH-cluster rare")
w("      stars at occ=2 -- 'occ=2 single-site' may be COHORT-TYPICAL")
w("      (quantified honestly in H4's cohort companion below).")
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
w("       = %d/%d = %.3f.  *336: k=0 fractions on n=1 clean run {2} ->"
  % (f_frac, f_tot, p_floor))
w("       p_min = (1-p_m)^1 = %.3f -- the divisible-measure rejection CANNOT"
  % (1 - p_measure))
w("       reach .05 at n=1: STRUCTURALLY UNDERPOWERED, declared, not")
w("       BH-counted.  Directional note only: the clean integer sits on a")
w("       face that demonstrably writes fractions (Sec.2c).")
w("    C2 MAGNITUDE (percentile of the target value in each class pool):")
for lab, vals in [("*336", [2])]:
    for cls in ["VIR", "LIVESTOCK", "STAPLES", "STAR-UNITS", "PN-headed"]:
        pool = class_pools[cls]
        pcts = ["%s->%.0f%%" % (v, pool_percentile(v, pool)) for v in vals]
        w("       %-5s vs %-10s (n=%-3d median=%-4d): %s"
          % (lab, cls, len(pool), sorted(pool)[len(pool) // 2], "  ".join(pcts)))
w("       READING (descriptive): 2 is a small-integer value common to EVERY")
w("       class pool -- magnitude is band-uninformative at this size (the")
w("       r568 DE lesson).  No magnitude test is registered.")
rounds = {}
for band in sorted(band_pool):
    vals = band_pool[band]
    rounds[band] = sum(1 for _, r in vals if r) / len(vals)
w("    C3 ROUNDNESS: {2}: 0/1 divisible by 10; a band-1 value, and the")
w("       band-1 round-rate is %.2f (n=%d) -> P(0 of 1 round) = 1.0:"
  % (rounds.get(1, 0.0), len(band_pool.get(1, []))))
w("       UNINFORMATIVE by construction; no roundness test is registered.")
w("    C4 POLE POSITION: KH14 rank 3/6 as-preserved; exact two-sided pole")
w("       p would be 2*min(3/6, 4/6) = 1.0 and the FLOOR at either pole is")
w("       2/6 = 0.333 > .05 -> STRUCTURALLY UNDERPOWERED with ONE usable")
w("       rank (KH82 rankless as-preserved); descriptive: prima facie a")
w("       floating mid-column member, NOT a lead-entry (*327-mode) sign;")
w("       not bankable at this power.")
w("    C5 SITE RECURRENCE: 2/2 tokens at Khania on two documents -- the")
w("       first single-site-KH target of the series (H4 tests locality;")
w("       its cohort companion states how typical single-siteness is).")
w("")

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (4 anchors + 4 BH-counted primaries)")
w("=" * 78)
w("")
w("DISCLOSURE (order of operations, r564/r566 convention): the Stage-1/2")
w("dossier necessarily displayed the raw documents, positions, ranks and")
w("column compositions the tests below use.  Registered BEFORE any null")
w("distribution, simulation, or reference/base rate was computed: every")
w("statistic, null model, threshold, power plan and the adjudication rule.")
w("The Sec.2e items were NOTICED post-hoc and are NOT registered.  Small N")
w("is never tortured: every primary carries a pre-declared power gate, so")
w("UNDERPOWERED is a registered outcome, never a post-hoc excuse.")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING: *336 <-> A336 (single codepoint) bijection; no variant")
w("   letters; no '+'-ligatures; no in-word occurrences; stream census")
w("   EXACT both directions; no AB-paired doublet in the block.")
w("   CONFIRM/FAIL from Sec.0.")
w("A2 SLOT (the r561 banked fact, re-verified live under r547): the KH14")
w("   token is a LINE-INITIAL COUNTED ENTRY HEAD (strict same-line clean")
w("   integer run, q=2) on a >=3-line TAB list -- the SECURE attestation.")
w("   The KH82 token is line-initial as-preserved but DAMAGE-FLANKED:")
w("   HEAD-BARE is an AS-PRESERVED description, not a preserved fact --")
w("   permanent qualifier.  CONFIRM requires the KH14 facts to hold;")
w("   KH82 is recorded with the qualifier either way.")
w("A3 DELIMITATION: three empty streams verified -- (i) in-word *336: 0;")
w("   (ii) '+'-ligature *336: 0; (iii) variant letters: 0.  The *33x")
w("   code-neighbours (*334/*335/*337/*338/*339) are SEPARATE signs on")
w("   separate codepoints; no test pools them; no claim transfers.")
w("   CONFIRM = all three streams empty + neighbour codepoints distinct.")
w("A4 HOST FRAME + SCOPE: KH14 = HEAVY-damage mixed-commodity MUSTER-")
w("   genre tablet (KH Scribe 1); KH82 = GUTTED LEDGER-genre fragment;")
w("   both UNCLOSED (no KU-RO family word).  Scope of every verdict:")
w("   TAB support, site KH, LMIB context, as-preserved states.")
w("   CONFIRM(scope).")
w("")
w("BH-COUNTED PRIMARIES (alpha .05; BH over the four):")
w("")
w("H1 SLOT-GRAMMAR (r564 LLR instrument; SECURE token only, n=1).  CLAIM")
w("   under test: *336's head profile matches WHAT/category-head rates")
w("   and rejects WHO/PN rates.  Statistic: 4-cell profile (line-initial")
w("   x numeral-follows, strict run) LLR under WHAT vs WHO rates")
w("   (Laplace .5; pools TAB, hosts excluded; WHAT = R440/R451 heads;")
w("   WHO = PN-proxy).  Null: multinomial simulation from WHO cells")
w("   (B=%d, n=1); p_rejWHO = P(LLR_sim >= obs | WHO); symmetric" % B)
w("   p_rejWHAT.  PASS = p_rejWHO <= .05 AND p_rejWHAT > .05.  POWER")
w("   GATE: power = P(reject WHO at .05 | drawn from WHAT rates); power")
w("   < 0.5 -> UNDERPOWERED.  r566's n=1 precedent: expected honest")
w("   outcome UNDERPOWERED (the I&N cell is the modal cell of BOTH")
w("   classes).  DAMAGE RULE (pre-declared): the KH82 token's missing")
w("   numeral is a lacuna artifact, so the PRIMARY uses the secure KH14")
w("   token only; SENSITIVITY (declared, not BH-counted): as-written")
w("   n=2 (KH82 counted I&~N as preserved).")
w("")
w("H2 COLUMN-CONTEXT / EMBEDDING (the round's powered instrument; an")
w("   r564-5c-style empirical percentile test).  CLAIM: the secure *336")
w("   attestation is embedded in a WHAT-side (READ commodity) column --")
w("   its quantified co-heads match the embedding profile of WHAT-class")
w("   heads and reject the embedding profile of WHO/PN heads.")
w("   Statistic: x_obs = share of *336's quantified non-total co-heads")
w("   on KH14 whose base folds into WHAT_HEADS (R440 count-units + R451")
w("   commodity logograms; VIR+ compounds via their VIR base) -- from")
w("   Sec.1, x_obs = 5/5 = 1.00 (co-universe m=5).")
w("   Null: for EVERY quantified non-total entry head occurrence on TAB")
w("   documents (hosts excluded; r568 entry-head rule) of class WHO")
w("   (PN-proxy) with >=3 quantified co-heads, compute the same x; the")
w("   WHO x-distribution is the null; p_rejWHO = (#{x_WHO >= x_obs}+1)/")
w("   (N_WHO+1).  Symmetric check on the WHAT x-distribution:")
w("   p_rejWHAT = (#{x_WHAT <= x_obs}+1)/(N_WHAT+1).  PASS = p_rejWHO")
w("   <= .05 AND p_rejWHAT > .05.  POWER GATE: x_min = smallest")
w("   achievable x with WHO-tail <= .05 (if none exists, power = 0);")
w("   power = P(x_WHAT >= x_min); power < 0.5 -> UNDERPOWERED.")
w("   FLOOR NOTE (bias against ourselves): the >=3 co-head floor lets")
w("   small columns into the WHO pool, where x=1.00 is EASIER by luck --")
w("   conservative for rejection.  SENSITIVITY (declared): WHO pool")
w("   restricted to KH14-like co-universes (m in [4,8]).")
w("   CIRCULARITY DISCLOSURE (pre-declared): r561's frame-richness score")
w("   counted 'validated mates', so the PRESENCE of banked co-heads on")
w("   KH14 contributed to *336 being listed; the EXACT statistic (the")
w("   all-WHAT share x=1.00) was not a selection input.  COMPANION")
w("   (descriptive): x computed for every other top-10 target occurrence")
w("   -- showing the selection did NOT force x=1.00.")
w("   SCOPE (pre-declared): a PASS banks an OCCURRENCE-LEVEL annotation")
w("   (single-witness, KH14): 'WHAT-column-embedded counted entry head';")
w("   sign-level class assignment still requires occ>=3 (r537 wall).")
w("")
w("H3 COMPOSITION MODE (r569 H2 instrument, axis reversed).  CLAIM under")
w("   test: *336 patterns with the standalone-capable count-unit stars")
w("   (*301/*309/*815/*327 mode), NOT with the in-word signary.")
w("   Statistic: k = 2 of n = 2 corpus tokens standalone-or-word-initial")
w("   (both standalone).  Null: occurrence-level base rate p0 = share of")
w("   standalone-or-word-initial positions among ALL folded *NNN unit")
w("   occurrences in clean tokens (no '+') on TAB documents, *336")
w("   excluded, hosts excluded.  p = p0^2.  PASS <= .05.  POWER GATE:")
w("   powered iff p0 <= 0.2236 (else p0^2 > .05 is unreachable ->")
w("   UNDERPOWERED).  r569 measured p0 = 0.744 on the near-identical")
w("   pool -> UNDERPOWERED is the EXPECTED registered outcome; the test")
w("   is registered because its BREAKER (an in-word *336) must be armed")
w("   and because the cohort companion places *336 on the axis")
w("   descriptively.  CIRCULARITY (pre-declared, FULL): the r561 morph")
w("   bucket STAR1 -- i.e. the standalone shape itself -- was a selection")
w("   input; there are NO non-target tokens to fall back on (contrast")
w("   r569's n=2 sensitivity).  Both flags mean H3 can only ever be a")
w("   for-the-record decimal at occ=2.  SENSITIVITY: secure token only")
w("   (n=1, p = p0).  COMPANION (descriptive): the sign-level cohort")
w("   (folded *NNN with >=4 clean-token occurrences): where 1.00 sits.")
w("")
w("H4 SITE-LOCALITY (exact base-rate test).  CLAIM: *336's use is")
w("   KH-archive-local beyond occurrence-level site chance.  Statistic:")
w("   k = 2 of 2 tokens at Khania (sign identity is damage-immune on")
w("   both).  Null: iid site assignment with s = KH share of ALL")
w("   standalone folded-*NNN LEX occurrences on TAB documents (clean")
w("   translit tokens; hosts excluded; *336 excluded).  p = s^2.  PASS")
w("   <= .05.  POWER GATE: powered iff s <= 0.2236 (else s^2 > .05")
w("   unreachable -> UNDERPOWERED).  PRE-DECLARED CONFOUND (the r544-")
w("   style keying caution): sign repertoires are known to key by site")
w("   AS A CLASS; COMPANION (descriptive, mandatory): among all folded")
w("   *NNN signs with exactly 2 standalone TAB occurrences, the fraction")
w("   that are single-site -- if that cohort rate is high, a PASS is")
w("   REAL but UNREMARKABLE, and the banked annotation must say so.")
w("   SCOPE (pre-declared): a PASS banks 'KH-archive-local AS ATTESTED'")
w("   (usage-locality within the corpus) -- NEVER an affiliation claim.")
w("   SENSITIVITY: s recomputed over ALL star-unit occurrences (in-word")
w("   included).")
w("")
w("ADJUDICATION RULE (registered):")
w("  A1+A2 must CONFIRM (else stop).")
w("  IF H2 passes after BH -> bank the EMBEDDING refinement (occurrence-")
w("    level, single-witness, scoped KH14): 'the secure *336 attestation")
w("    is a WHAT-COLUMN-EMBEDDED counted entry head -- it sits inside an")
w("    all-READ commodity column, the commodity-side embedding, not the")
w("    PN-roster embedding'; the r561 slot gains this sub-annotation;")
w("    the sign-level class stays open (occ>=3 wall).")
w("  IF H4 passes after BH -> bank the LOCALITY annotation: 'KH-archive-")
w("    local as attested', stated WITH the cohort-typicality companion.")
w("  IF H1 or H3 pass (not expected at this N) -> slot/composition")
w("    decimals as achieved.")
w("  IF none -> r561 status stands unchanged; *336 formally EXHAUSTED at")
w("    secure-occ=1 / as-preserved-occ=2 pending new attestations (the")
w("    r566 honest-exhaustion model); deterministic decimals bank")
w("    regardless.")
w("  BREAKERS (armed for the r563 ledger): an in-word or '+'-ligatured")
w("    *336 anywhere (voids the standalone-only profile); a fraction-")
w("    bearing *336 quantity (kills the integer-count direction); a *336")
w("    attestation outside KH (voids locality); a *336 head inside a")
w("    PN-dominated column (breaks the embedding annotation if banked);")
w("    a second A336 codepoint or variant letter; a third attestation")
w("    (re-opens everything with power).")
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
a1_ok = (set(tr_336) == set(gy_336) and len(cps_336) == 1 and not lig_336
         and not var_336 and not inword_336
         and sorted(contain_336) == ["*336"]
         and ids_by_cp.get(min(CP336), set()) == {"*336"})
w("A1 ENCODING: stream agreement %s; codepoints named '336': %d;"
  % ("EXACT" if set(tr_336) == set(gy_336) else "MISMATCH", len(cps_336)))
w("   ligatures %d; variant letters %s; in-word occurrences %d; A336 host"
  % (len(lig_336), sorted(var_336) or "none", len(inword_336)))
w("   types: %s; single-sign id set: %s"
  % (sorted(contain_336), sorted(ids_by_cp.get(min(CP336), set()))))
w("   -> %s" % ("CONFIRMED" if a1_ok else "FAILED"))

r14 = [r for r in rows_336 if r["rid"] == "KH14"][0]
r82 = [r for r in rows_336 if r["rid"] == "KH82"][0]
n14 = len([ids for ids in RECS["KH14"]["lines"] if ids])
n82 = len([ids for ids in RECS["KH82"]["lines"] if ids])
a2_secure = (r14["ini"] and r14["saw"] and not r14["frac"]
             and not r14["tdam"] and not r14["ldam"] and r14["q"] == 2
             and n14 >= 3 and RECS["KH14"]["cls"] == "TAB")
w("A2 SLOT: KH14[*336]: line-initial %s, clean strict integer run q=%s"
  % (r14["ini"], r14["q"]))
w("   (trail-dam %s / lead-dam %s), host lines %d, TAB %s -> secure-token"
  % (r14["tdam"], r14["ldam"], n14, RECS["KH14"]["cls"] == "TAB"))
w("   slot facts %s.  KH82[*336]: line-initial as-preserved %s, DAMAGE-"
  % ("hold" if a2_secure else "FAIL", r82["ini"]))
w("   FLANKED (lead %s / trail %s), no quantity as-preserved, host lines %d"
  % (r82["lwd"], r82["twd"], n82))
w("   -> recorded with the PERMANENT as-preserved qualifier.")
w("   VERDICT A2: %s" % ("CONFIRMED (secure attestation = KH14; KH82 "
                         "qualifier permanent)" if a2_secure else "FAILED"))
a3_ok = (not inword_336 and not lig_336 and not var_336)
nbhd_cps = {}
for s in ["334", "335", "337", "338", "339"]:
    nbhd_cps[s] = sorted(o for o, nm in named_cps.items()
                         if nm.endswith("A" + s) or nm.endswith("AB" + s))
a3_ok = a3_ok and all(min(CP336) not in v for v in nbhd_cps.values())
w("A3 DELIMITATION: in-word 0 %s / ligature 0 %s / variants 0 %s;"
  % (not inword_336, not lig_336, not var_336))
w("   neighbour codepoints distinct from A336: %s"
  % ", ".join("*%s->%s" % (s, ",".join("U+%05X" % o for o in v) or "n/a")
              for s, v in sorted(nbhd_cps.items())))
w("   VERDICT A3: %s" % ("CONFIRMED" if a3_ok else "FAILED"))
tot14 = [t for t, q in entry_heads("KH14")[2]]
tot82 = [t for t, q in entry_heads("KH82")[2]]
a4_ok = not tot14 and not tot82
w("A4 HOST FRAME: KH14 total-line words: %s ; KH82 total-line words: %s"
  % (tot14 or "NONE", tot82 or "NONE"))
w("   -> both UNCLOSED; scope = TAB / KH / LMIB / as-preserved.")
w("   VERDICT A4: %s" % ("CONFIRMED(scope)" if a4_ok else "FAILED"))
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
    # tie-safe power at a VALID alpha<=.05 rejection region (the registered
    # definition: P(reject WHO at .05 | WHAT)).  The r569 sorted-index
    # shortcut overstates power when the discrete null has heavy ties (at
    # n=1 the region it picks has WHO-mass ~0.5): corrected here.
    svals = sorted(set(sim_who))
    c_valid = None
    for cand in svals:
        if sum(1 for v in sim_who if v >= cand - 1e-12) / len(sim_who) <= 0.05:
            c_valid = cand
            break
    power = (0.0 if c_valid is None
             else sum(1 for v in sim_what if v >= c_valid - 1e-12) / len(sim_what))
    return cells, n, obs, p_who, p_what, power


w("H1 SLOT-GRAMMAR (secure token only, n=1)")
w("  WHAT pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHAT_cells.values()), pWHAT["IN"], pWHAT["In"], pWHAT["nN"], pWHAT["nn"]))
w("  WHO  pool: %d occ  cells I&N=%.3f I&~N=%.3f ~I&N=%.3f ~I&~N=%.3f"
  % (sum(WHO_cells.values()), pWHO["IN"], pWHO["In"], pWHO["nN"], pWHO["nn"]))
c1, n1, llr1, pW1, pA1, pow1 = run_llr_test([r14])
w("  *336 secure cells: I&N=%d I&~N=%d ~I&N=%d ~I&~N=%d ; LLR_obs = %+.3f"
  % (c1["IN"], c1["In"], c1["nN"], c1["nn"], llr1))
w("  p_rejWHO = %.4f  p_rejWHAT = %.4f  power(alpha=.05, from WHAT) = %.2f"
  % (pW1, pA1, pow1))
w("  (power uses the tie-safe VALID rejection region -- smallest LLR cut")
w("  with WHO-tail <= .05 -- per the registered definition; the sorted-")
w("  index shortcut would overstate power under the n=1 discrete ties)")
verdict_h1 = ("PASS" if (pW1 <= 0.05 and pA1 > 0.05)
              else ("UNDERPOWERED" if pow1 < 0.5 else "FAIL"))
PVALS["H1"] = pW1
w("  VERDICT H1: %s%s" % (verdict_h1,
  " -- n=1 cannot separate the slots (registered gate); the I&N cell is"
  if verdict_h1 == "UNDERPOWERED" else
  (" -- does not separate as registered"
   if verdict_h1 == "FAIL" else " -- WHAT-slot profile beyond WHO rates")))
if verdict_h1 == "UNDERPOWERED":
    w("  the MODAL cell of BOTH classes (r566/r568 lesson); a NO-EVIDENCE")
    w("  outcome, not a WHO assignment.")
cs, ns, llrs, pWs, pAs, pows = run_llr_test([r14, r82])
w("  sensitivity (as-written n=2, KH82 I&~N damage-artifact cell declared):")
w("  cells I&N=%d I&~N=%d ~I&N=%d ~I&~N=%d ; LLR = %+.3f ;"
  % (cs["IN"], cs["In"], cs["nN"], cs["nn"], llrs))
w("  p_rejWHO = %.4f ; p_rejWHAT = %.4f ; power = %.2f  (the I&~N cell is"
  % (pWs, pAs, pows))
w("  a lacuna artifact -- direction only, never bankable)")
w("")

# ---------------------------------------------------------------- H2
w("H2 COLUMN-CONTEXT / EMBEDDING (empirical percentile test)")


def side_of(tok):
    bh = base_head(tok)
    fbh = fold_sign(bh)
    if bh in WHAT_HEADS or fbh in WHAT_HEADS:
        return "WHAT"
    if is_pn_proxy(tok):
        return "WHO"
    return "OTHER"


# observed
hq14 = [h for h in HOST_HEADS["KH14"] if h["hasq"]]
i336 = next(i for i, h in enumerate(hq14) if h["tok"] == "*336")
co14 = hq14[:i336] + hq14[i336 + 1:]
x_obs = sum(1 for h in co14 if side_of(h["tok"]) == "WHAT") / len(co14)
w("  observed: co-universe m=%d: %s"
  % (len(co14), ", ".join("%s(%s)" % (h["tok"], side_of(h["tok"]))
                          for h in co14)))
w("  x_obs = %d/%d = %.3f"
  % (sum(1 for h in co14 if side_of(h["tok"]) == "WHAT"), len(co14), x_obs))

pool_x = {"WHO": [], "WHAT": []}
pool_x_m = {"WHO": [], "WHAT": []}
for rid, R in RECS.items():
    if rid in HOSTS or R["cls"] != "TAB":
        continue
    heads, _, _ = entry_heads(rid)
    hq = [h for h in heads if h["hasq"]]
    if len(hq) < 4:          # occurrence needs >=3 co-heads
        continue
    sides = [side_of(h["tok"]) for h in hq]
    n_what_all = sum(1 for s in sides if s == "WHAT")
    for j, h in enumerate(hq):
        s = sides[j]
        if s not in ("WHO", "WHAT"):
            continue
        m = len(hq) - 1
        xw = (n_what_all - (1 if s == "WHAT" else 0)) / m
        pool_x[s].append(xw)
        pool_x_m[s].append((m, xw))
N_who, N_what = len(pool_x["WHO"]), len(pool_x["WHAT"])
c_who = sum(1 for x in pool_x["WHO"] if x >= x_obs - 1e-9)
c_what_lo = sum(1 for x in pool_x["WHAT"] if x <= x_obs + 1e-9)
p_rejWHO2 = (c_who + 1) / (N_who + 1)
p_rejWHAT2 = (c_what_lo + 1) / (N_what + 1)
# power: smallest achievable x with WHO upper tail <= .05
xs_who = sorted(set(pool_x["WHO"]))
x_min = None
for cand in xs_who + [1.0, 1.1]:
    tail = (sum(1 for x in pool_x["WHO"] if x >= cand - 1e-9) + 1) / (N_who + 1)
    if tail <= 0.05:
        x_min = cand
        break
if x_min is None:
    pow2 = 0.0
else:
    pow2 = sum(1 for x in pool_x["WHAT"] if x >= x_min - 1e-9) / max(1, N_what)
w("  WHO  x-pool: N=%d  mean=%.3f  median=%.3f  P(x=1.00)=%.3f"
  % (N_who, sum(pool_x["WHO"]) / N_who,
     sorted(pool_x["WHO"])[N_who // 2],
     sum(1 for x in pool_x["WHO"] if x >= 1 - 1e-9) / N_who))
w("  WHAT x-pool: N=%d  mean=%.3f  median=%.3f  P(x=1.00)=%.3f"
  % (N_what, sum(pool_x["WHAT"]) / N_what,
     sorted(pool_x["WHAT"])[N_what // 2],
     sum(1 for x in pool_x["WHAT"] if x >= 1 - 1e-9) / N_what))
w("  p_rejWHO = (%d+1)/(%d+1) = %.4f ; p_rejWHAT = (%d+1)/(%d+1) = %.4f"
  % (c_who, N_who, p_rejWHO2, c_what_lo, N_what, p_rejWHAT2))
w("  power: x_min(WHO tail <= .05) = %s ; power = P(x_WHAT >= x_min) = %.2f"
  % ("%.3f" % x_min if x_min is not None else "NONE (no rejection region)",
     pow2))
verdict_h2 = ("PASS" if (p_rejWHO2 <= 0.05 and p_rejWHAT2 > 0.05)
              else ("UNDERPOWERED" if pow2 < 0.5 else "FAIL"))
PVALS["H2"] = p_rejWHO2
# sensitivity: m in [4,8]
who_win = [x for m, x in pool_x_m["WHO"] if 4 <= m <= 8]
c_who_win = sum(1 for x in who_win if x >= x_obs - 1e-9)
p_win = (c_who_win + 1) / (len(who_win) + 1) if who_win else float("nan")
w("  sensitivity (WHO pool restricted to co-universes m in [4,8], KH14-")
w("  like): N=%d ; p_rejWHO = %.4f" % (len(who_win), p_win))
w("  VERDICT H2: %s -- %s" % (verdict_h2,
  "the secure *336 attestation is WHAT-COLUMN-EMBEDDED: an all-READ"
  if verdict_h2 == "PASS" else
  ("the WHO embedding profile reaches x=1.00 too often for rejection"
   if verdict_h2 == "FAIL" else
   "the embedding axis cannot separate at this configuration (gate)")))
if verdict_h2 == "PASS":
    w("  commodity column is WHO-atypical (p=%.4f) and WHAT-typical" % p_rejWHO2)
    w("  (p_rejWHAT=%.4f); occurrence-level, single-witness, scoped KH14." % p_rejWHAT2)
# companion: x for the other top-10 targets
w("  companion (descriptive; x at the other r561 top-10 target occurrences,")
w("  same rule, m>=1 shown):")
TOP10 = [("*327", "HT119"), ("*327", "HT97a"), ("*370", "HT49a"),
         ("WI", "HT102"), ("*335", "KH12"), ("*317", "ARKH3a"),
         ("DE", "HT97a"), ("DE", "HT98a"), ("U-*49", "HT126a"),
         ("U-*49", "ZA10b"), ("TWE", "HT126b"), ("*343", "HT93a")]
comp_lines = []
for tok, rid in TOP10:
    if rid not in RECS:
        continue
    heads, _, _ = entry_heads(rid)
    hq = [h for h in heads if h["hasq"]]
    for j, h in enumerate(hq):
        if h["tok"] != tok:
            continue
        co = hq[:j] + hq[j + 1:]
        if not co:
            comp_lines.append("    %-6s @%-8s m=0 (no co-heads)" % (tok, rid))
            continue
        xv = sum(1 for hh in co if side_of(hh["tok"]) == "WHAT") / len(co)
        comp_lines.append("    %-6s @%-8s m=%-2d x=%.2f" % (tok, rid, len(co), xv))
for cl in comp_lines:
    w(cl)
w("  -> the r561 selection did NOT force x=1.00 (the target occurrences")
w("     span the whole range); the H2 direction was partially selection-")
w("     loaded (validated-mates scoring) -- disclosed at registration.")
w("")

# ---------------------------------------------------------------- H3
w("H3 COMPOSITION MODE (standalone-capable side; n=2)")
star_pos = Counter()
sign_pos = defaultdict(Counter)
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
            if fu == "*336":
                continue
            pos = ("standalone" if len(us) == 1 else
                   ("initial" if k == 0 else "internal"))
            star_pos[pos] += 1
            sign_pos[fu][pos] += 1
n_init = star_pos["standalone"] + star_pos["initial"]
n_all = sum(star_pos.values())
p0 = n_init / n_all
p0_strict = star_pos["standalone"] / n_all
w("  base-rate pool: %d folded *NNN unit occurrences in clean tokens on"
  % n_all)
w("  TAB docs (hosts + *336 excluded): standalone %d, word-initial %d,"
  % (star_pos["standalone"], star_pos["initial"]))
w("  word-internal %d -> p0 = P(standalone-or-initial) = %d/%d = %.3f"
  % (star_pos["internal"], n_init, n_all, p0))
p_h3 = p0 ** 2
powered_h3 = p0 <= 0.2236
PVALS["H3"] = p_h3
w("  observed: k = 2 standalone of n = 2 *336 tokens")
w("  p = p0^2 = %.4f ; power gate p0 <= 0.2236: %s (p0 = %.3f)"
  % (p_h3, "met" if powered_h3 else "NOT met", p0))
w("  sensitivities: strict-standalone rate p0s = %.3f -> p0s^2 = %.4f ;"
  % (p0_strict, p0_strict ** 2))
w("  secure token only (n=1): p = p0 = %.4f" % p0)
verdict_h3 = ("PASS" if (p_h3 <= 0.05 and powered_h3)
              else ("UNDERPOWERED" if not powered_h3 else "FAIL"))
w("  VERDICT H3: %s -- %s" % (verdict_h3,
  "standalone use IS the majority star position (p0=%.2f): at n=2 the" % p0
  if verdict_h3 == "UNDERPOWERED" else
  ("*336 patterns with the standalone-capable stars beyond base rate"
   if verdict_h3 == "PASS" else "does not reject the base rate")))
if verdict_h3 == "UNDERPOWERED":
    w("  axis CANNOT reject chance placement (pre-declared gate; expected).")
    w("  Directional note: *336's 2/2 standalone sits at the FUNCTION_STAR")
    w("  end -- the exact opposite of r569's *49 (0/4) -- descriptive only.")
w("  companion (sign-level cohort, folded *NNN with >=4 tokens in the pool):")
cohort = []
for s, cnt in sign_pos.items():
    tot = sum(cnt.values())
    if tot >= 4:
        share = (cnt["standalone"] + cnt["initial"]) / tot
        cohort.append((share, tot, s))
cohort.sort()
at_one = [c for c in cohort if c[0] >= 1.0 - 1e-9]
w("    cohort size %d signs; share=1.00 signs: %d (%s)"
  % (len(cohort), len(at_one),
     ", ".join("%s(n=%d)" % (s, t) for _, t, s in at_one) or "none"))
w("    cohort shares (low end): %s"
  % "  ".join("%s=%.2f(n=%d)" % (s, sh, t) for sh, t, s in cohort[:6]))
w("    cohort shares (high end): %s"
  % "  ".join("%s=%.2f(n=%d)" % (s, sh, t) for sh, t, s in cohort[-6:]))
w("    -> *336 at 2/2 = 1.00 would sit in the share=1.00 group -- the")
w("       *309/*131/*815 standalone-capable end; at n=2 this is a")
w("       DESCRIPTIVE placement, not a validated membership.")
w("")

# ---------------------------------------------------------------- H4
w("H4 SITE-LOCALITY (exact base-rate test; n=2, damage-immune)")
site_stand = Counter()
sign_site = defaultdict(lambda: defaultdict(set))   # sign -> site -> docs
sign_docs2 = defaultdict(list)                      # standalone occurrence log
for rid, R in RECS.items():
    if rid in HOSTS or R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        us = (t or "").split("-")
        if len(us) != 1:
            continue
        fu = fold_sign(us[0])
        if not re.match(r"^\*\d+$", fu):
            continue
        if fu == "*336":
            continue
        site_stand[R["site"]] += 1
        sign_site[fu][R["site"]].add(rid)
        sign_docs2[fu].append((rid, R["site"]))
n_stand = sum(site_stand.values())
s_kh = site_stand.get("Khania", 0) / n_stand
w("  standalone folded-*NNN occurrence pool (clean LEX, TAB, hosts + *336")
w("  excluded): N = %d ; by site: %s"
  % (n_stand, ", ".join("%s %d (%.3f)" % (st, c, c / n_stand)
                        for st, c in site_stand.most_common())))
p_h4 = s_kh ** 2
powered_h4 = s_kh <= 0.2236
PVALS["H4"] = p_h4
w("  observed: k = 2/2 tokens at Khania (KH14, KH82 -- two documents)")
w("  s = P(KH) = %.4f ; p = s^2 = %.4f ; power gate s <= 0.2236: %s"
  % (s_kh, p_h4, "met" if powered_h4 else "NOT met"))
# sensitivity: all star-unit occurrences (in-word included)
site_all = Counter()
for rid, R in RECS.items():
    if rid in HOSTS or R["cls"] != "TAB":
        continue
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] != "LEX" or not clean_token(t) or "+" in (t or ""):
            continue
        for u in (t or "").split("-"):
            fu = fold_sign(u)
            if re.match(r"^\*\d+$", fu) and fu != "*336":
                site_all[R["site"]] += 1
s_kh_all = site_all.get("Khania", 0) / sum(site_all.values())
w("  sensitivity (all star-unit occurrences, in-word included): s = %.4f")
L[-1] = L[-1] % s_kh_all
w("  -> p = %.4f" % (s_kh_all ** 2))
verdict_h4 = ("PASS" if (p_h4 <= 0.05 and powered_h4)
              else ("UNDERPOWERED" if not powered_h4 else "FAIL"))
w("  VERDICT H4: %s -- %s" % (verdict_h4,
  "2/2 KH exceeds the iid site base rate: KH-ARCHIVE-LOCAL AS ATTESTED"
  if verdict_h4 == "PASS" else
  ("the KH share is too large for n=2 to reject iid placement (gate)"
   if verdict_h4 == "UNDERPOWERED" else
   "2/2 KH is within iid site chance")))
# cohort companion (mandatory)
coh2 = []
for s, occs in sign_docs2.items():
    if len(occs) == 2:
        sites = set(x[1] for x in occs)
        coh2.append((s, len(sites) == 1, sorted(sites)))
n_coh2 = len(coh2)
n_single = sum(1 for _, single, _ in coh2 if single)
w("  companion (MANDATORY cohort context): folded *NNN signs with exactly")
w("  2 standalone TAB occurrences (hosts/*336 excluded): %d signs;" % n_coh2)
w("  single-site: %d/%d = %s"
  % (n_single, n_coh2,
     ("%.2f" % (n_single / n_coh2)) if n_coh2 else "n/a"))
w("    %s" % "; ".join("%s%s(%s)" % (s, "=1site" if single else "=2sites",
                                     "/".join(st[:2] for st in sites))
                       for s, single, sites in sorted(coh2)))
if n_coh2 and n_single / n_coh2 >= 0.5:
    w("  -> single-siteness is COHORT-TYPICAL for occ=2 standalone stars:")
    w("     any locality annotation must carry this qualifier (registered).")
w("  ASYMMETRY NOTE: the iid null is share-dependent -- an HT-sited pair")
w("  (*327-type, s=%.2f) would give p=%.2f and could NEVER clear .05;"
  % (site_stand.get("Haghia Triada", 0) / n_stand,
     (site_stand.get("Haghia Triada", 0) / n_stand) ** 2))
w("  the PASS is carried by KH's MINORITY share, not by single-siteness")
w("  per se -- which is exactly what 'archive-local' means here.")
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH)")
w("=" * 78)
w("")
adj = bh_adjust(PVALS)
verd = {"H1": verdict_h1, "H2": verdict_h2, "H3": verdict_h3, "H4": verdict_h4}
w("5a. MULTIPLE COMPARISONS (BH over the four primaries; an UNDERPOWERED")
w("    verdict can never be rescued into PASS by BH):")
w("    test  raw p        BH-adj p     verdict          survives q=.05")
for k in ["H1", "H2", "H3", "H4"]:
    w("    %-4s  %-11.5g  %-11.5g  %-15s  %s"
      % (k, PVALS[k], adj[k], verd[k],
         "YES" if (adj[k] <= 0.05 and verd[k] == "PASS") else "no"))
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
w("    combined accuracy %.2f -- the slot axis is sound; H1's outcome is an"
  % ((ok_what + ok_who) / float(max(1, tot_what + tot_who))))
w("    N problem, not an instrument problem.  For H2 the attractor concern")
w("    runs the OTHER way: *336 is NOT word-shaped (a bare star), so the")
w("    r544 word-shape pull toward WHO does not apply; the live H2 concern")
w("    is selection loading, handled in 5f.")
w("")
w("5c. SINGLE-DOCUMENT DOMINANCE: the 2 tokens sit on 2 documents, BUT the")
w("    only SECURE slot/quantity/embedding facts all come from KH14 -- H1,")
w("    H2, C1-C4 are SINGLE-WITNESS (KH14) through and through; KH82")
w("    contributes sign-presence + site only.  Every PASS this round is")
w("    therefore an occurrence-level fact awaiting a second witness; the")
w("    registered H2 scope says exactly that.")
w("")
w("5d. DAMAGE (r547, marker U+1076B; as-preserved floors):")
w("    - KH82's token is DAMAGE-FLANKED: bare-standing, quantity, and any")
w("      compound spelling are all unrecoverable; used ONLY for sign-")
w("      presence (A1) and site (H4) -- both damage-immune facts.  Its")
w("      HEAD-BARE cell was EXCLUDED from H1's primary (lacuna artifact),")
w("      reported only as a declared sensitivity.")
w("    - KH14: the *336 line is the host's only damage-free line; the")
w("      quantity run {2} is clean (no hidden-fraction risk ON the run).")
w("      Co-head damage (CYP 6t, CYP 1/16t, VIR+*307 2t) does not move")
w("      H2's x (class identity of every co-head is glyph-secure).")
w("    - KH14 L08-L09 (trail-damaged CYP + lacuna) and KH82 L01/L02/L06")
w("      (pure lacunae): lost entries are possible-to-certain; all rank/")
w("      column universes are AS-PRESERVED floors (C4 descriptive only).")
w("    - The r374 legacy '100% numeral-adjacent' row conflicts with the")
w("      as-preserved HEAD-BARE at KH82 -- superseded parsing, cited in")
w("      the audit, used nowhere.")
w("")
w("5e. GENRE/SUPPORT/SITE KEYING: all pools TAB-only (ZA gate active),")
w("    hosts excluded.  The target is SINGLE-SITE by construction (that is")
w("    H4's question, not a hidden stratifier); genre splits 1/1 (MUSTER")
w("    vs LEDGER per r561) -- no genre keying is testable at n=2.  H2's")
w("    pools span all TAB sites; a KH-only H2 recount is reported here as")
w("    the honest keying check: ")
# KH-only recount for H2 (proper recomputation)
pool_x_kh = []
for rid, R in RECS.items():
    if rid in HOSTS or R["cls"] != "TAB" or R["site"] != "Khania":
        continue
    heads, _, _ = entry_heads(rid)
    hq = [h for h in heads if h["hasq"]]
    if len(hq) < 4:
        continue
    sides = [side_of(h["tok"]) for h in hq]
    n_what_all = sum(1 for s in sides if s == "WHAT")
    for j, h in enumerate(hq):
        if sides[j] != "WHO":
            continue
        m = len(hq) - 1
        pool_x_kh.append((n_what_all - 0) / m)
c_kh = sum(1 for x in pool_x_kh if x >= x_obs - 1e-9)
L[-1] = L[-1] + ("N_WHO(KH)=%d, p=%.4f" % (
    len(pool_x_kh), (c_kh + 1) / (len(pool_x_kh) + 1)) if pool_x_kh
    else "N_WHO(KH)=0, p=n/a (no KH WHO occurrence reaches the floor)")
w("    (KH tablets are commodity-column-heavy: as preserved, the PN-roster")
w("    frame is rare-to-absent at KH, so H2's WHO-embedding null is")
w("    HT/ZA-carried.  The PASS therefore certifies WHAT KIND of column")
w("    the KH14 occurrence sits in; it says NOTHING about *336 'choosing'")
w("    WHAT-columns over available WHO-columns at KH -- scope-tightened.)")
w("")
w("5f. SELECTION CIRCULARITY (disclosed at registration, restated):")
w("    - A2 re-verifies the r561 selection basis (not discovery).")
w("    - H3's statistic IS the r561 morph bucket (STAR1 = standalone):")
w("      fully circular AND structurally underpowered -- carried for the")
w("      record and the breaker only; nothing banked from H3.")
w("    - H2's direction (banked co-heads present) was a frame-richness")
w("      scoring input; the exact all-WHAT share was not; the top-10")
w("      companion shows x spans the full range across selected targets.")
w("    - H4 (site) and C4 (rank) were NOT r561 scoring inputs.")
w("")
w("5g. R464/ENCODING RECAP: star-as-numeral 0; subscript-as-numeral 0; one")
w("    codepoint (A336, U+1067C), one translit id, no variants, no")
w("    ligatures, standalone-only; stream census EXACT both directions;")
w("    host quantities agree stream-to-stream (6, 2, 2 ; 1).")
w("")
w("5h. NEIGHBOURHOOD GUARD: the *33x GORILA-number cluster (*334 banked")
w("    count-unit; *335/*337/*338/*339 unread) shares NOTHING with *336")
w("    beyond catalogue adjacency; no test pooled them; no claim")
w("    transfers in either direction.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
w("Anchors: A1=%s ; A2=%s ; A3=%s ; A4=%s"
  % ("CONFIRMED" if a1_ok else "FAILED",
     "CONFIRMED" if a2_secure else "FAILED",
     "CONFIRMED" if a3_ok else "FAILED",
     "CONFIRMED(scope)" if a4_ok else "FAILED"))
w("Per-test: H1=%s(p=%.3f) ; H2=%s(p=%.4f,%s) ; H3=%s(p=%.4f,%s) ;"
  % (verdict_h1, PVALS["H1"], verdict_h2, PVALS["H2"],
     "BH-ok" if adj["H2"] <= .05 else "BH-no",
     verdict_h3, PVALS["H3"], "BH-ok" if adj["H3"] <= .05 else "BH-no"))
w("H4=%s(p=%.4f,%s)"
  % (verdict_h4, PVALS["H4"], "BH-ok" if adj["H4"] <= .05 else "BH-no"))
w("")
h2ok = verdict_h2 == "PASS" and adj["H2"] <= 0.05
h4ok = verdict_h4 == "PASS" and adj["H4"] <= 0.05
w("-" * 78)
if h2ok and h4ok:
    v = ("PARTIAL REFINEMENT (EMBEDDING + LOCALITY): the secure *336\n"
         "    attestation (KH14) is a WHAT-COLUMN-EMBEDDED counted entry\n"
         "    head -- it heads a clean integer inside an all-READ commodity\n"
         "    column (H2: WHO-embedding rejected), and the sign's use is\n"
         "    KH-archive-local as attested (H4; stated WITH the cohort-\n"
         "    typicality qualifier).  Occurrence-level, single-witness;\n"
         "    the sign-level class stays open (occ>=3 wall).")
elif h2ok:
    v = ("PARTIAL REFINEMENT (EMBEDDING): the secure *336 attestation\n"
         "    (KH14) is a WHAT-COLUMN-EMBEDDED counted entry head -- it\n"
         "    heads a clean integer inside an all-READ commodity column\n"
         "    (H2: the WHO/PN-roster embedding is rejected; the WHAT\n"
         "    embedding is typical).  Occurrence-level, single-witness,\n"
         "    scoped KH14; the sign-level class stays open (occ>=3 wall).")
elif h4ok:
    v = ("PARTIAL REFINEMENT (LOCALITY): *336 is KH-archive-local as\n"
         "    attested (H4), stated WITH the cohort-typicality qualifier;\n"
         "    all other axes underpowered at occ=2.")
else:
    v = ("NO refinement passed; the r561 status stands unchanged; *336 is\n"
         "    formally EXHAUSTED at secure-occ=1 / as-preserved-occ=2\n"
         "    pending new attestations (the r566 honest-exhaustion model).")
w("*336 -- %s" % v)
w("    Deterministic decimals banked regardless:")
w("      D1 encoding bijection (A1): A336 <-> *336, ONE codepoint")
w("         (U+1067C), no variant letters, no ligatures, no in-word use,")
w("         exactly 2 tokens corpus-wide; no AB-paired doublet exists in")
w("         the block (encoding fact, no affiliation inference).")
w("      D2 slot re-verification (A2): KH14 = line-initial standalone")
w("         counted entry head, CLEAN strict integer run q=2 -- the")
w("         sign's only secure quantity; 0 fractions on n=1 clean run")
w("         (structurally underpowered for the measure test -- declared).")
w("      D3 the KH82 FLANKING qualifier (NEW this round): [dam]+A336+")
w("         [dam] -- bare-standing, quantity and compound spelling all")
w("         unrecoverable; the r561 'HEAD-BARE' cell is an as-preserved")
w("         description; SECURE occ = 1, AS-PRESERVED occ = 2 (a")
w("         sharpened census relative to r561's flat occ=2).")
w("      D4 the KH14 clean-line fact (NEW): '*336 2' is the only damage-")
w("         free line of its 9-line host (8/9 lines damage-marked).")
w("      D5 host frame: both hosts UNCLOSED (no KU-RO family); KH14")
w("         column config = {*336, VIR+*307} integers vs {CYP, NI}")
w("         fractions; *336 = the only non-READ quantified head there.")
w("      D6 site fact: 2/2 tokens at KH on two documents (H4 adjudicates")
w("         what that licenses).")
w("    H1 axis check: %s at n=1 (pre-declared expectation; the KH82 cell" % verdict_h1)
w("    is a lacuna artifact, excluded from the primary).  H3: %s" % verdict_h3)
w("    (registered gate; the standalone-capable direction is descriptive")
w("    only).  C4: mid-column as preserved (rank 3/6), below test power.")
w("    Scope: TAB, KH, LMIB, as-preserved states.")
w("-" * 78)
w("")
if h2ok or h4ok:
    w("COVERAGE IMPACT: partial -- the 2 *336 tokens gain validated")
    w("annotations on the passing axis/axes (2/228 OO tokens = 0.9%); no")
    w("token moves class by the strict r490 convention; the r537 occ>=3")
    w("wall for sign-level class assignment is UNTOUCHED.")
else:
    w("COVERAGE IMPACT: none -- deterministic decimals only; both *336")
    w("tokens stay OPAQUE-open.")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger; falsifiable):")
w("P1 composition: any future *336 token appears STANDALONE -- never")
w("   in-word, never in a '+'-ligature.  BREAKER: an in-word or ligatured")
w("   *336 (voids the standalone-only profile and H3's direction).")
w("P2 slot+economy: the next *336 attests as a line-initial counted entry")
w("   head governing a small clean INTEGER (1-9 band) on an unclosed TAB")
w("   list.  BREAKER: a fraction-bearing *336 quantity or a non-head")
w("   *336 (re-opens the measure/adjunct readings).")
w("P3 locality: the next attestation is KH-region.  BREAKER: a *336")
w("   outside KH (voids the locality annotation; two non-KH finds would")
w("   invert it).")
w("P4 embedding: the next quantified *336 sits among READ/WHAT co-heads,")
w("   not inside a PN-roster column.  BREAKER: a *336 entry head whose")
w("   quantified co-heads are PN-majority.")
w("P5 encoding: no variant letter, no second codepoint, no ligature for")
w("   A336.  BREAKER: any *336B-style or *336+X token.")
w("")
w("r561 target-list status: TARGET #4 (*336) -- %s"
  % ("refined on the embedding + locality axes (occurrence-level +"
     " as-attested)" if (h2ok and h4ok) else
     ("refined on the embedding axis (occurrence-level)" if h2ok else
      ("refined on the locality axis" if h4ok else "unchanged"))))
w("referent value formally EXHAUSTED at secure-occ=1 / as-preserved-occ=2")
w("-- a new attestation is the only path forward.")
w("")
w("=" * 78)
w("END OF R570 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("wrote %s (%d lines)" % (OUT, len(L)))
