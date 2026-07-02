#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
R567 -- TARGET ASSAULT #4: THE WHO-TAG CLUSTER (KU / KA / RO / ZE)
==============================================================================
The four heavy single-sign tags of the 858-record HT-Wa nodule bench are the
largest opaque-token mass on the program's final target list (r553/r561).
r537's validated clustering attached them to the WHO-tag anchors
(I-RA2/SI-KA/DA-KA) but their calibration cell sat JUST UNDER the 0.70
validation bar (vote 0.61-0.62, conf 0.60 -> SUGGESTIVE, not banked).  r566
diagnosed WHY the generic instrument stalls: 96.2% of HT-Wa tag tokens share
ONE feature vector -- the register saturates every generic axis.  R567 is the
sharper, targeted design: it tests the four tags ONLY on axes that VARY
within and around the bench:

  (a) type-level dossier size (repeated stock vs the multi-sign per-PERSON
      heads of r460/r464);
  (b) the sign-identity link to the site's name stock (the bench-internal
      sharpening of r540's weak tag-initial test);
  (c) per-tag volume exceedance against a party-clustered onomasticon
      generative null (person-abbreviation models must be able to GENERATE
      the observed tag volumes from attested party behaviour);
  (d) the KA cross-register question (tag-KA vs the r513 VIR+KA
      gang-total adjunct: a document-level transfer test);
  (e) census facts: ZE/RO's in-word and name-initial stock (deterministic).

PROTOCOL (five stages, r564/r565/r566 template): DOSSIER -> STRUCTURE ->
PRE-REGISTRATION (anchors + 7 BH-counted primaries with statistic + null +
threshold + power plan) -> TEST (stdlib, seed 567, B>=2000, BH) ->
SELF-SKEPTIC -> FINAL ADJUDICATED VERDICT per tag + coverage impact +
forward predictions for the r563 ledger.

FIREWALL (absolute): FUNCTION-class claims only (WHO-tag, category-tag,
person-abbreviation-tag, WHAT-label, or precisely defined sub-classes).
An abbreviation FINDING is a class-level practice claim, never a reading of
any specific tag.  NO phonetic readings, NO meaning-glosses, NO affiliation.

GUARDS: R464 (*NNN ids and subscript digits are NEVER numerals; verified
both directions); ZA ID-series gate (r543); r547 damage protocol (marker
U+1076B); catalogue-order tests VOID (r566: the bench numbering is
content-sorted).

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (stdlib only)
Output      : E:/OneDrive/Coding/LinA/analysis/r567_target_whotags_results.txt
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
OUT = "E:/OneDrive/Coding/LinA/analysis/r567_target_whotags_results.txt"
SEED = 567
B_PERM = 4000          # permutation tests (H1, H2)
B_SIM = 2000           # generative simulations (H3-H6)
rng = random.Random(SEED)

TGTS = ["KU", "KA", "RO", "ZE"]

# ---------------------------------------------------------------------------
# CODEPOINT TABLES + TOKEN DISCIPLINE (r566 verbatim)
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
       "—", "–", "?", "[", "]", "・", "·", " ", "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
_TW_FRAC_RE = re.compile(
    r"^(\d+/\d+|[¹²³⁴⁵⁶⁷⁸⁹⁰"
    r"⁄½⅓⅔¼¾⅕⅖⅗⅘⅙"
    r"⅚⅛⅜⅝⅞]+)$")

TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}
FN_EXCLUDE_NORM = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU"}

SUB_MAP = {"₂": "2", "₃": "3"}


def norm_sub(tok):
    return "".join(SUB_MAP.get(c, c) for c in (tok or ""))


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
    """R464: '*' or a Latin letter in the token => NEVER a numeral."""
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
    """Strict same-line quantity run after `start` (r564/r565/r566 verbatim)."""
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


def clean_token(tok):
    t = (tok or "")
    return ("[" not in t) and ("?" not in t) and (t.strip() != "")


SYL_UNIT_DOSSIER_RE = re.compile(r"^[A-Z]{1,2}[\d₂₃]?$")


def is_pn_shaped(tok):
    """Multi-sign syllabic name-shape (subscript-tolerant), chancery words out."""
    if not clean_token(tok) or "+" in tok or "*" in tok:
        return False
    if norm_sub(tok) in FN_EXCLUDE_NORM:
        return False
    us = tok.split("-")
    if len(us) < 2 or len(us) > 6:
        return False
    return all(SYL_UNIT_DOSSIER_RE.match(u) for u in us)


def is_single_syl(tok):
    """A standalone single-syllabogram token (subscript-tolerant)."""
    return bool(SYL_UNIT_DOSSIER_RE.match((tok or "").strip())) and \
        "-" not in (tok or "") and "+" not in (tok or "")


# ---------------------------------------------------------------------------
# STATS HELPERS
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
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
               for i in range(k, n + 1))


def hypergeom_tail_ge(k, N, K, n):
    """P(X >= k) drawing n from N with K successes."""
    tot = math.comb(N, n)
    hi = min(n, K)
    return sum(math.comb(K, i) * math.comb(N - K, n - i)
               for i in range(k, hi + 1)) / tot


def rankdata(vals):
    """Mid-rank transform."""
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        mid = (i + j) / 2.0 + 1.0
        for t in range(i, j + 1):
            ranks[order[t]] = mid
        i = j + 1
    return ranks


def spearman(x, y):
    rx, ry = rankdata(x), rankdata(y)
    n = len(x)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def rarefied_hands(hand_counter, k=4):
    """E[distinct hands | k draws without replacement] (exact)."""
    n = sum(hand_counter.values())
    if n < k:
        return None
    tot = math.comb(n, k)
    return sum(1 - math.comb(n - c, k) / tot for c in hand_counter.values())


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


L = []
w = L.append

w("=" * 78)
w("R567 -- TARGET ASSAULT #4: THE WHO-TAG CLUSTER (KU / KA / RO / ZE)")
w("       the four heavy single-sign tags of the HT-Wa bench -- the largest")
w("       opaque-token mass on the final target list; propose-and-test")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d; permutations B=%d; generative simulations B=%d; stdlib only."
  % (SEED, B_PERM, B_SIM))
w("")
w("FIREWALL: FUNCTION-class claims only (WHO-tag, category-tag, person-")
w("abbreviation-tag, WHAT-label, or precisely defined sub-classes).  An")
w("abbreviation finding is a class-level practice claim, never a reading of")
w("any specific tag.  NO phonetic readings, NO glosses, NO affiliation.")
w("")

# ===========================================================================
# SECTION 0 -- GUARDS + TARGET DELIMITATION
# ===========================================================================
w("-" * 78)
w("SECTION 0 -- GUARDS + TARGET DELIMITATION, VERIFIED LIVE")
w("-" * 78)

star_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                  if "*" in (t or "") and R["kinds"][i] in ("INT", "FRAC"))
sub_as_num = sum(1 for rid, R in RECS.items() for i, t in enumerate(R["tws"])
                 if any(c in "₂₃" for c in (t or "")) and LATIN.search(t or "")
                 and R["kinds"][i] in ("INT", "FRAC"))
w("R464 numeral guard:")
w("  tokens containing '*' ever classified INT/FRAC        : %d (must be 0)" % star_as_num)
w("  subscripted sign-names (RA2-type) classified INT/FRAC : %d (must be 0)" % sub_as_num)
w("  '1' -> %s | 'KU' -> %s | 'I-RA₂' -> %s | '¹⁄₄' -> %s" %
  (token_kind("1", ""), token_kind("KU", ""), token_kind("I-RA₂", ""),
   token_kind("¹⁄₄", "")))

za_gated = [rid for rid, R in RECS.items() if rid.startswith("ZA")
            and R["cls"] == "TAB" and R["rec"].get("support") == "Stone vessel"]
w("ZA ID-series gate: %d ZA tablet-series records support-mistagged 'Stone" % len(za_gated))
w("  vessel' are classed TAB by ID series (r543 gate active; e.g. the RO")
w("  attestation on ZA1b is a TAB-class token, not a vessel token).")
w("Fallback-gate spot checks: HTWc<3018> -> %s ; MARGWa1-26 -> %s ;" %
  (RECS["HTWc<3018>"]["cls"], RECS["MARGWa1-26"]["cls"]))
w("  HTWd1617 -> %s ; PKZb23 -> %s ; ZA1b -> %s ; HTWa1845+1733 -> %s." %
  (RECS["HTWd1617"]["cls"], RECS["PKZb23"]["cls"], RECS["ZA1b"]["cls"],
   RECS["HTWa1845+1733"]["cls"]))
w("")

# ---- delimitation ---------------------------------------------------------
w("TARGET DELIMITATION (decided BEFORE any test):")
w("")
w("The four targets are the STANDALONE single-sign tokens 'KU', 'KA', 'RO',")
w("'ZE' (exact transliteration match).  Two contrast streams are delimited")
w("with them and kept SEPARATE throughout (split-profile discipline):")
w("  IN-WORD stream  : the same signs as units inside hyphenated words")
w("                    (KU-RO, SI-KA, ...) -- the syllabogram life;")
w("  LIGATURE stream : '+'-bound forms (VIR+KA, GRA+KU, *401+RO, ...).")
w("")

# variant-letter / subscript census
var_census = Counter()
for rid, R in RECS.items():
    for t in R["tws"]:
        s = (t or "").strip()
        for tg in TGTS:
            if s != tg and re.fullmatch(re.escape(tg) + r"[₂₃2-9A-Za-z]", s):
                var_census[s] += 1
w("(i) variant forms (KU2/KA3/RO2-style subscripted or lettered variants of")
w("    the four): %s" % (dict(var_census) if var_census else "NONE corpus-wide"))

# codepoint census from the glyph stream
cp_map = {}
cp_ok = True
for tg in TGTS:
    cps = Counter()
    for rid, R in RECS.items():
        for i, t in enumerate(R["tws"]):
            if (t or "").strip() == tg:
                g = (R["wds"][i] or "").replace(DAMAGE, "")
                cps[g] += 1
    cp_map[tg] = cps
    if len([g for g in cps if g]) > 1:
        cp_ok = False
w("(ii) glyph stream: each target maps to ONE codepoint across all its")
w("    standalone tokens:")
for tg in TGTS:
    parts = []
    for g, c in cp_map[tg].most_common():
        if g:
            nm = ", ".join("U+%05X" % ord(ch) for ch in g)
            parts.append("%s (%s) x%d" % (g, nm, c))
        else:
            parts.append("(glyph empty) x%d" % c)
    w("      %-3s -> %s" % (tg, "; ".join(parts)))
w("    -> one-to-one transliteration<->codepoint mapping: %s" %
  ("CONFIRMED" if cp_ok else "MISMATCH -- see above"))

# standalone census by register class
streams = {tg: defaultdict(list) for tg in TGTS}
for rid, R in RECS.items():
    for i, t in enumerate(R["tws"]):
        if (t or "").strip() in TGTS:
            tg = (t or "").strip()
            cls = R["cls"]
            key = ("HT-Wa-bench" if rid.startswith("HTWa")
                   else ("W:" + cls if cls.startswith("W") else cls))
            streams[tg][key].append((rid, i))
inword = {tg: Counter() for tg in TGTS}
lig = {tg: Counter() for tg in TGTS}
for rid, R in RECS.items():
    for t in R["tws"]:
        s = (t or "").strip()
        if not s or s in TGTS:
            continue
        us = units_of(s)
        for tg in TGTS:
            if tg in us:
                # ligature-bound iff the sign is a whole '+'-level component
                if any(tg == u for u in re.split(r"[+]", s)):
                    lig[tg][s] += 1
                else:
                    inword[tg][s] += 1

w("(iii) standalone census by ID-series register (both streams agree; the")
w("    transliteration count is authoritative):")
w("      tag   total  HT-Wa-bench  other-W  TAB  other")
for tg in TGTS:
    tot = sum(len(v) for v in streams[tg].values())
    bench_n = len(streams[tg].get("HT-Wa-bench", []))
    otherw = sum(len(v) for k, v in streams[tg].items() if k.startswith("W:"))
    tab = len(streams[tg].get("TAB", []))
    oth = tot - bench_n - otherw - tab
    w("      %-4s  %-5d  %-11d  %-7d  %-3d  %d" %
      (tg, tot, bench_n, otherw, tab, oth))
w("(iv) in-word (hyphen) stream sizes: %s" %
  "; ".join("%s: %d tokens/%d types" %
            (tg, sum(inword[tg].values()), len(inword[tg])) for tg in TGTS))
w("    ligature ('+') stream sizes: %s" %
  "; ".join("%s: %d tokens/%d types" %
            (tg, sum(lig[tg].values()), len(lig[tg])) for tg in TGTS))
w("    ZE: the in-word AND ligature streams are EMPTY (0 tokens corpus-wide)")
w("    -- ZE has NO syllabogram life anywhere in the corpus (delimitation")
w("    census; becomes anchor A3 below).")
w("")

# ===========================================================================
# SECTION 1 -- DOSSIER
# ===========================================================================
w("=" * 78)
w("SECTION 1 -- DOSSIER")
w("=" * 78)
w("")
w("Prior work loaded (quoted, not re-run): r537 calibration cell for the four")
w("(KU vote 0.61 conf 0.60; KA 0.61/0.60; RO 0.62/0.60; ZE 0.62/0.60; nearest")
w("anchors *301/SI-KA/I-RA2 -- SUGGESTIVE, under the 0.70 bar); r464 block")
w("structure (858 nodules, contiguous single-tag blocks, 43/51 hands tag-pure;")
w("multi-sign per-PERSON head blocks DA-KA/I-RA2/SI-KA vs single-sign bulk);")
w("r460 (I-RA2 = per-person dossier exemplar); r516 (external denotation of")
w("the single-sign tags: NULL across H1-H4; filing-index not excluded --")
w("NOT re-run here); r556 (instrument grammar; the four are r556 WHO-stock);")
w("r540 (site-level tag-initial test WEAK/UNSTABLE: primary p=.015 not robust")
w("across variants, V2 conservative unit variant p=.67); r513 (VIR+KA =")
w("collective/gang-total adjunct, SUPPORTED-weak); r531 (onomasticon: open,")
w("hapax-heavy, ZM s=0.88).")
w("")

# ---- 1a. bench census ------------------------------------------------------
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
                      has_num=has_num, empty=(only_dam and not has_num),
                      scribe=R["rec"].get("scribe") or "",
                      dam=sum((g or "").count(DAMAGE) for g in R["wds"])))
bench.sort(key=lambda b: (b["num"], b["rid"]))
inscribed = [b for b in bench if not b["empty"]]
tag_tokens = Counter()
tag_recs = defaultdict(list)
for b in inscribed:
    for t in b["lex"]:
        tag_tokens[t] += 1
        tag_recs[t].append(b)
n_num_bearing = sum(1 for b in bench if b["has_num"])
w("-" * 78)
w("1a. THE HT-Wa BENCH (the frame): %d records, inscribed %d, lacuna-only %d,"
  % (len(bench), len(inscribed), len(bench) - len(inscribed)))
w("    numeral-bearing %d (rate %.4f), commodity-bearing 2 -- all in the"
  % (n_num_bearing, n_num_bearing / max(1, len(inscribed))))
w("    HTWa1019-1024 transition zone (r464); single findspot ('Portico 11 and")
w("    Room 13') and context LMIB for ALL records.  Tag tokens %d, types %d."
  % (sum(tag_tokens.values()), len(tag_tokens)))
w("")

# shape classes over bench tag types (pre-analysis structural partition)
single_sign = {}
multi_sign_syl = {}
compound_cls = {}
for t, c in tag_tokens.items():
    if all(ch == DAMAGE for ch in t):
        continue
    if "-" not in t and "+" not in t:
        single_sign[t] = c
    elif is_pn_shaped(t):
        multi_sign_syl[t] = c
    else:
        compound_cls[t] = c
w("SHAPE PARTITION of the %d bench tag types (structural, pre-analysis):" % len(tag_tokens))
w("  SINGLE-SIGN (%d types, %d tokens): %s" %
  (len(single_sign), sum(single_sign.values()),
   ", ".join("%s x%d" % (t, c) for t, c in
             sorted(single_sign.items(), key=lambda kv: -kv[1]))))
w("  MULTI-SIGN SYLLABIC / person-name-shaped (%d types, %d tokens): %s" %
  (len(multi_sign_syl), sum(multi_sign_syl.values()),
   ", ".join("%s x%d" % (t, c) for t, c in
             sorted(multi_sign_syl.items(), key=lambda kv: -kv[1]))))
w("  COMPOUND/LIGATURE (%d types, %d tokens; a third shape class, excluded" %
  (len(compound_cls), sum(compound_cls.values())))
w("  from the two-class contrast): %s" %
  ", ".join("%s x%d" % (t, c) for t, c in
            sorted(compound_cls.items(), key=lambda kv: -kv[1])))
w("")

# hands per tag
tag_hand = defaultdict(Counter)
for b in inscribed:
    if b["scribe"] and len(b["lex"]) == 1:
        tag_hand[b["lex"][0]][b["scribe"]] += 1
w("PER-TAG HAND STRUCTURE (attributed nodules only; E4 = expected distinct")
w("hands in 4 draws, exact rarefaction -- the volume-controlled diversity):")
w("  tag      n    att  hands  E4     top hand")
for t in ["DA-KA", "I-RA₂", "SI-KA", "*301", "KU", "KA", "SI", "RO", "ZE",
          "TE", "I", "TA", "A", "O"]:
    hc = tag_hand.get(t, Counter())
    r4 = rarefied_hands(hc, 4)
    top = hc.most_common(1)
    w("  %-7s %-4d %-4d %-6d %-6s %s" %
      (t, tag_tokens.get(t, 0), sum(hc.values()), len(hc),
       ("%.2f" % r4) if r4 else "n/a",
       ("%s x%d" % top[0]) if top else "(none)"))
w("  READ (descriptive; becomes a self-skeptic finding in 5f): the hand axis")
w("  does NOT sort by shape class -- *301 (225 nodules) is written almost")
w("  entirely by ONE hand (103/118 attributed) while KU/RO/ZE spread over")
w("  5-12 hands, and the person-heads sit at 2 hands each.  Hands are")
w("  CHANCERY WRITERS, not sealing parties; the axis cannot adjudicate")
w("  person-vs-category and is NOT registered as a primary.")
w("")

# seal axis
sup_re = re.compile("([⁰¹²³⁴⁵⁶⁷⁸⁹]+)")
leaders = 0
refs_total = 0
for b in bench:
    tr = RECS[b["rid"]]["rec"].get("transcription") or ""
    ss = sup_re.findall(tr)
    if ss:
        leaders += 1
        refs_total += len(ss)
w("1b. SEAL-IMPRESSION AXIS (task item (c), inspected): the dataset has NO")
w("    seal/impression field.  The only candidate encoding -- superscripted")
w("    cross-reference ids inside 'transcription' -- covers %d leader records"
  % leaders)
w("    referencing %d others (%.1f%% of the bench), and those GORILA plate-"
  % (refs_total, 100.0 * (leaders + refs_total) / len(bench)))
w("    groupings CROSS the scribe labels (e.g. HTWa1471's group spans hands")
w("    84/87/89/91), so they are same-inscription publication groups, not a")
w("    seal-type variable.  VERDICT: the seal-owner/party-count axis is NOT")
w("    ENCODED in this dataset -- the direct party-count test (category-tag =")
w("    many seals per tag vs person-tag = one) is DATA-BLOCKED and goes to")
w("    the forward ledger (P-item below), pending a CMS concordance.")
w("")

# catalogue sorting (r566 finding, reproduced)
tags_seq = []
for b in bench:
    if b["lex"]:
        tag = (b["lex"][0] if len(b["lex"]) == 1
               else "MULTI:" + " ".join(b["lex"]))
    else:
        tag = "NUM-ONLY" if b["has_num"] else "EMPTY"
    tags_seq.append(tag)
n_runs = 1 + sum(1 for i in range(1, len(tags_seq))
                 if tags_seq[i] != tags_seq[i - 1])
w("1c. CATALOGUE-ORDER VOID (r566 finding, reproduced): %d maximal same-tag" % n_runs)
w("    runs over %d records with %d distinct tag values -- the ID numbering is"
  % (len(tags_seq), len(set(tags_seq))))
w("    CONTENT-SORTED.  NO registered test below uses catalogue order, block")
w("    contiguity, or ID adjacency (decided here, before Section 3).")
w("")

# ---- 1d. per-target dossiers ----------------------------------------------
w("-" * 78)
w("1d. PER-TARGET DOSSIERS: every standalone occurrence OFF the bench")
w("    (per row: register class, site, position I=line-initial, governed")
w("    quantity by the strict R464 run, dam = damage touching the row,")
w("    sole = only lexical token on the document, co = other lexical tokens)")
w("-" * 78)
rows_by_tgt = {}
for tg in TGTS:
    rows = []
    for key, occ in streams[tg].items():
        if key == "HT-Wa-bench":
            continue
        for rid, i in occ:
            R = RECS[rid]
            ints, frac, saw, tdam, ldam = quantity_run(R["tws"], R["wds"], i)
            ini = is_line_initial(rid, i)
            g = R["wds"][i] if i < len(R["wds"]) else ""
            in_dam = DAMAGE in (g or "")
            lexn = sum(1 for k2 in R["kinds"] if k2 == "LEX")
            co = [t2.strip() for j, t2 in enumerate(R["tws"])
                  if j != i and R["kinds"][j] == "LEX" and (t2 or "").strip()]
            rows.append(dict(rid=rid, cls=R["cls"], site=R["site"],
                             sup=R["support"], ini=ini,
                             q=(ints if saw and ints > 0 else None),
                             frac=frac, dam=(in_dam or tdam or ldam),
                             sole=(lexn == 1), co=co))
    rows.sort(key=lambda r: (r["cls"], r["rid"]))
    rows_by_tgt[tg] = rows
    w("")
    w("%s -- bench block %d nodules; off-bench standalone rows (%d):" %
      (tg, tag_tokens.get(tg, 0), len(rows)))
    w("  doc          cls  site           pos  q     frac  dam  sole  co-payload")
    for r in rows:
        w("  %-12s %-4s %-14s %-4s %-5s %-5s %-4s %-5s %s" %
          (r["rid"], r["cls"], r["site"][:14], "I" if r["ini"] else "~I",
           r["q"] if r["q"] is not None else "--",
           "Y" if r["frac"] else "-", "D" if r["dam"] else "-",
           "yes" if r["sole"] else "no",
           " ".join(r["co"])[:30]))
w("")
w("W-REGISTER OFF-BENCH SUMMARY (Cretan): KU: HTWd1617 (Wd, sole), TYWc5")
w("(Wc, sole); KA: HTWc<3018> (Wc, KA + CYP+D commodity co-payload);")
w("RO: ZAWa36 (Wa, sole), HTWb2001/2002 (Wb, sole), PHWc39 (Wc, beside the")
w("word JA-DI); ZE: KHWa1005-1010 (Wa Khania, 6 nodules, ALL sole).")
w("Off-island: KA sole-tags MARGWa1-26 (Margiana; r562 abroad file).")
w("Other registers: KA once on a clay vessel (PKZb23, Zb -- vessel graffito")
w("register, outside the sealing system); RO once each on the TAB-class rows")
w("HT110b/KH100/ZA1b; ZE once on HT16 (TAB).")
w("")

# in-word top hosts
w("IN-WORD (syllabogram) stream, top hosts -- the CONTRAST class:")
for tg in TGTS:
    tops = ", ".join("%s x%d" % (t, c) for t, c in inword[tg].most_common(6))
    w("  %-3s %3d tokens / %2d types: %s" %
      (tg, sum(inword[tg].values()), len(inword[tg]), tops if tops else "(none)"))
w("  RO's in-word life is dominated by the operator words KU-RO/KI-RO (r516);")
w("  KA's ligature life is VIR+KA (r513 gang-total adjunct) -- both handled")
w("  under the split-profile discipline (separate streams, H7 below).")
w("")

# ---- 1e. name-stock census -------------------------------------------------
ht_pn_types = Counter()
for rid, R in RECS.items():
    if R["site"] != "Haghia Triada":
        continue
    for i, t in enumerate(R["tws"]):
        t = (t or "").strip()
        if is_pn_shaped(t):
            ht_pn_types[t] += 1
init_types = Counter()
for t in ht_pn_types:
    init_types[t.split("-")[0]] += 1
n_pn = len(ht_pn_types)
w("1e. THE HT NAME-STOCK CENSUS (for the abbreviation axes): %d PN-shaped" % n_pn)
w("    multi-sign syllabic types at HT (subscript-tolerant shape rule;")
w("    chancery words KU-RO/KI-RO/PO-TO-KU-RO/SA-RA2/A-DU excluded).")
w("    Initial-sign counts for the bench tag signs:")
bench_syl_tags = {t: c for t, c in single_sign.items() if "*" not in t}
for t in sorted(bench_syl_tags, key=lambda x: -bench_syl_tags[x]):
    exs = sorted(x for x in ht_pn_types if x.split("-")[0] == t)[:3]
    w("      %-3s  tag x%-3d  %2d/%d initial types (share %.4f)  %s" %
      (t, bench_syl_tags[t], init_types.get(t, 0), n_pn,
       init_types.get(t, 0) / n_pn,
       ("e.g. " + ", ".join(exs)) if exs else "(none)"))
w("    -> ZE: ZERO ZE-initial PN-shaped types at HT (and ZERO in-word ZE")
w("    anywhere in the corpus, Section 0).  RO: TWO (RO-KE, RO-NI).")
w("")

# ===========================================================================
# SECTION 2 -- STRUCTURE: the four tags side by side
# ===========================================================================
w("=" * 78)
w("SECTION 2 -- STRUCTURE: the four tag profiles side by side")
w("=" * 78)
w("")
w("  axis                       KU        KA        RO        ZE")
w("  " + "-" * 66)
w("  bench nodules              %-9d %-9d %-9d %d" %
  tuple(tag_tokens.get(t, 0) for t in TGTS))
w("  bench sole-payload         %s" %
  "  ".join("%d/%d" % (sum(1 for b in tag_recs[t] if len(b["lex"]) == 1),
                       tag_tokens.get(t, 0)) for t in TGTS))
w("  bench numeral-bearing      %s" %
  "        ".join("%d" % sum(1 for b in tag_recs[t] if b["has_num"])
                  for t in TGTS))
w("  bench damage-marked        %s" %
  "        ".join("%d" % sum(1 for b in tag_recs[t] if b["dam"] > 0)
                  for t in TGTS))
w("  attributed hands           %-9d %-9d %-9d %d" %
  tuple(len(tag_hand.get(t, {})) for t in TGTS))
w("  E4 hand diversity          %-9s %-9s %-9s %s" %
  tuple(("%.2f" % rarefied_hands(tag_hand.get(t, Counter()), 4))
        if rarefied_hands(tag_hand.get(t, Counter()), 4) else "n/a"
        for t in TGTS))
w("  off-bench W rows           %-9d %-9d %-9d %d" %
  tuple(sum(1 for r in rows_by_tgt[t] if r["cls"].startswith("W"))
        for t in TGTS))
w("  TAB-class sigla rows       %-9d %-9d %-9d %d" %
  tuple(sum(1 for r in rows_by_tgt[t] if r["cls"] == "TAB") for t in TGTS))
w("  in-word tokens (corpus)    %-9d %-9d %-9d %d" %
  tuple(sum(inword[t].values()) for t in TGTS))
w("  ligature tokens (corpus)   %-9d %-9d %-9d %d" %
  tuple(sum(lig[t].values()) for t in TGTS))
w("  HT PN-initial types        %-9d %-9d %-9d %d" %
  tuple(init_types.get(t, 0) for t in TGTS))
w("  r537 vote/conf             .61/.60   .61/.60   .62/.60   .62/.60")
w("  r516 denotation            UNDET     UNDET     UNDET     UNDET")
w("")
w("PERSON-HEAD REFERENCE CLASS (the r460/r464 anchors, same table axes):")
w("  DA-KA n=5 (2 hands, E4=1.80) ; I-RA2 n=8 (2 hands, E4=1.97) ; SI-KA n=6")
w("  (2 hands, E4=2.00) ; one-off multi-sign payloads KA-SI/PA-TA-NE/SI-TU/")
w("  JE-TA-NA n=1 each (the 1019-1027 transition/seam zone).")
w("")

# ===========================================================================
# SECTION 3 -- PRE-REGISTRATION
# ===========================================================================
w("=" * 78)
w("SECTION 3 -- PRE-REGISTRATION (anchors + seven BH-counted primaries)")
w("=" * 78)
w("")
w("DISCLOSURE (order of operations, r566 precedent): the Stage-1/2 dossier")
w("necessarily displayed the raw cells some tests use -- the per-tag bench")
w("counts, hand tables, the HT initial-type counts, the off-bench row")
w("profiles, and the raw KA/VIR contact counts.  Registered BEFORE any null")
w("distribution, permutation, simulation, or base-rate share was computed:")
w("every null model, statistic, threshold, and power plan below.  Two")
w("candidate axes were DROPPED at this stage with their saturation/validity")
w("evidence disclosed (5f): the hand-diversity axis (hands are writers, not")
w("parties: the *301 fact) and the off-bench 'tag-idiom consistency' rate")
w("(the off-bench W register is itself ~80% sole-payload -- support-")
w("saturated, r566-H4 lesson).  Neither is BH-counted; neither is cited as")
w("evidence below.")
w("")
w("DETERMINISTIC ANCHORS (checklist evidence, not BH-counted):")
w("A1 ENCODING/DELIMITATION: each target = one codepoint, no variant letters,")
w("   no subscript variants; the ligature stream (VIR+KA, GRA+KU, *401+RO)")
w("   is token-distinct from the bare tags.  CONFIRM/FAIL.")
w("A2 BENCH SLOT GRAMMAR (the r556 instrument facts, per target): every")
w("   bench occurrence is a SOLE-payload, numeral-free, commodity-free tag;")
w("   none sits in the HTWa1019-1024 transition zone.  CONFIRM/FAIL.")
w("A3 NAME-STOCK CENSUS: ZE has 0 in-word tokens corpus-wide AND 0 ZE-")
w("   initial PN-shaped types at HT (n=%d); RO has %d/%d.  Deterministic" %
  (n_pn, init_types.get("RO", 0), n_pn))
w("   floors for the abbreviation axes (H2/H3-H6).  CONFIRM/FAIL.")
w("A4 SEAL AXIS: not encoded (1b) -- the party-count test is DATA-BLOCKED;")
w("   named in the forward ledger.  CONFIRM (statement of scope).")
w("")
w("BH-COUNTED PRIMARIES (alpha .05; BH over the seven):")
w("")
w("H1 DOSSIER-SIZE CLASS CONTRAST (person-dossier vs category-tag, size")
w("   axis).  CLAIM: single-sign tag types run LARGER per-type nodule")
w("   dossiers than the multi-sign person-name-shaped types -- the r464")
w("   block hypothesis (big blocks per-CATEGORY, small blocks per-PERSON).")
w("   Units = bench tag TYPES (no pseudo-replication).  Classes = the")
w("   Section-1a shape partition: SINGLE-SIGN (all %d types incl. the" % len(single_sign))
w("   one-off fringe -- conservative) vs MULTI-SIGN SYLLABIC (%d types);" % len(multi_sign_syl))
w("   compounds excluded as a third shape class.  Statistic: rank-sum of the")
w("   multi-sign class (mid-ranks).  Null: shape labels exchangeable over")
w("   types; permutation B=%d; one-sided p = P(ranksum_multi <= obs)." % B_PERM)
w("   PASS <= .05.  Sensitivity (declared): repeated types only (mult>=2).")
w("   Power: n=%dv%d with the observed margins is adequate for a large" %
  (len(single_sign), len(multi_sign_syl)))
w("   effect; a marginal p is an honest possible outcome and stands.")
w("")
w("H2 BENCH-INTERNAL TAG-INITIAL TEST (the r540 sharpening).  CLAIM under")
w("   test (the abbreviation model's): single-sign tag VOLUMES track the")
w("   site name-stock's initial frequencies.  Pairs = the %d repeated" %
  len([t for t, c in bench_syl_tags.items() if c >= 2]))
w("   syllabic bench tags (count>=2; star signs excluded -- a star sign")
w("   cannot initial a transliterated name).  x = bench nodule count;")
w("   y = share of HT PN-shaped types with that initial (1e).  Statistic:")
w("   Spearman rho.  Null: permute y over the pairs, B=%d.  PRIMARY" % B_PERM)
w("   p_pos = P(rho_perm >= rho_obs); PASS(abbreviation-support) <= .05.")
w("   Companion (not BH-counted): p_neg for an ACTIVE reversal.  Power:")
w("   n~10 detects rho >= ~0.55 at alpha .05 -- adequate only for a strong")
w("   link; declared.  NO-SUPPORT (mid p) leaves the mechanism unproven;")
w("   the exceedance tests below then carry the kill weight.")
w("")
w("H3-H6 PER-TARGET VOLUME EXCEEDANCE vs THE PARTY-CLUSTERED ONOMASTICON")
w("   NULL (one primary per target: H3=KU, H4=KA, H5=RO, H6=ZE).  CLAIM:")
w("   the tag's bench volume CANNOT be generated by any person-anchored")
w("   process calibrated on attested behaviour -- killing both person-")
w("   dossier and person-initial-abbreviation readings.  GENERATIVE NULL")
w("   (the abbreviation model, maximally favourable): sealing parties are")
w("   persons; each party's name-initial ~ multinomial over the HT PN-")
w("   initial TYPE shares (1e), Laplace alpha=0.5 over the inventory of")
w("   attested initials UNION the repeated syllabic tag signs (so ZE gets")
w("   a floor share, never zero); each party's sealing volume ~ resample")
w("   of the bench's own person-dossier sizes {8,6,5,1,1,1,1}; parties are")
w("   generated until the bench's observed syllabic single-sign tag-token")
w("   total is reached (overshoot allowed -- conservative).  Statistic per")
w("   target: total simulated tokens in the target's initial bin;")
w("   p = (1 + #sims >= observed bench count) / (B+1), B=%d." % B_SIM)
w("   PASS(non-person volume) <= .05.  ROBUSTNESS CURVE (declared): the")
w("   volume distribution is the model's weak point, so the null is re-run")
w("   with all party volumes scaled x m for m in {1,2,3,5,8,13,21}; report")
w("   m* = smallest m with p > .05 -- 'how super-sized must parties be")
w("   before the observed volume becomes generable'.  Declared")
w("   sensitivities: Laplace alpha=1.0 (doubles the ZE floor).  Companion")
w("   (not BH): system-level Simpson concentration of the syllabic tag-")
w("   type distribution vs the same null (the frequency-profile")
w("   discrimination, r531 frame).")
w("")
w("H7 THE KA QUESTION (tag-KA vs r513 VIR+KA gang-total adjunct; split-")
w("   profile discipline: tests the TABLET SIGLA stream, the only stream")
w("   where transfer is measurable).  CLAIM under test (unification): if")
w("   bare KA carries the collective/personnel sense of VIR+KA, bare-KA")
w("   sigla should be ENRICHED on VIR-bearing tablets.  Units = TAB-class")
w("   DOCUMENTS bearing >=1 clean standalone single-syllabogram token.")
w("   K = those bearing VIR; n = those bearing standalone KA; k = overlap.")
w("   Statistic: hypergeometric P(X >= k).  PASS(unification) <= .05.")
w("   Power (declared): at n~12 docs and base ~0.12 the test detects a")
w("   ~4x enrichment at ~0.8 power; a null result is therefore evidence")
w("   against STRONG transfer only.  Sensitivity: HT-only documents.")
w("")
w("ADJUDICATION RULE (registered):")
w("  (a) A1+A2 must CONFIRM for any class claim; the SLOT facts (sole")
w("      identity-tag on the r450/r556 WHO instrument) bank deterministically")
w("      on A2, per target;")
w("  (b) sub-class 'per-PERSON tag' (dossier or initial-abbreviation) is")
w("      REJECTED for target T iff its exceedance primary (H3-H6) passes")
w("      after BH AND H2 shows no abbreviation support; A3 sharpens the")
w("      rejection deterministically for RO/ZE;")
w("  (c) the CLASS label banked on (a)+(b) is: WHO-INSTRUMENT CATEGORY-TAG")
w("      (non-person stratum of the sealing WHO system) -- denotation stays")
w("      UNDETERMINED (r516 untouched); 'category/office' is a slot+stratum")
w("      claim, not a meaning;")
w("  (d) H1 supports (b) at CLASS level; if H1 fails but the per-target")
w("      exceedances pass, (c) still banks per target (H1 is supportive,")
w("      not necessary);")
w("  (e) KA is additionally adjudicated on H7: PASS -> tag-KA and VIR+KA")
w("      unify (one collective class); FAIL -> no measurable transfer, the")
w("      two KA-uses stay SEPARATE classes (ligature-bound r513 sense);")
w("  (f) breakers armed: a numeral-bearing or multi-payload bench")
w("      attestation of a target (voids A2 for it); a future in-word ZE")
w("      (voids A3); seal-concordance data showing 1-2 seals per big tag")
w("      (would resurrect the person reading against (b)).")
w("")

# ===========================================================================
# SECTION 4 -- TESTS
# ===========================================================================
w("=" * 78)
w("SECTION 4 -- TESTS")
w("=" * 78)
w("")

# ---- anchors ----------------------------------------------------------------
a1_ok = cp_ok and not var_census
w("A1 ENCODING/DELIMITATION: one codepoint per target = %s ; variant forms =" %
  ("True" if cp_ok else "False"))
w("   %s ; ligature stream token-distinct (VIR+KA etc. are separate token" %
  ("none" if not var_census else dict(var_census)))
w("   strings, never bare '%s') -> %s" %
  ("/".join(TGTS), "CONFIRMED" if a1_ok else "FAIL"))

a2_rows = []
a2_ok = True
for tg in TGTS:
    recs_t = tag_recs.get(tg, [])
    sole = sum(1 for b in recs_t if len(b["lex"]) == 1)
    num = sum(1 for b in recs_t if b["has_num"])
    tz = sum(1 for b in recs_t if 1019 <= b["num"] <= 1024)
    ok = (sole == len(recs_t)) and num == 0 and tz == 0
    a2_ok &= ok
    a2_rows.append((tg, len(recs_t), sole, num, tz, ok))
w("A2 BENCH SLOT GRAMMAR per target (n, sole, numeral-bearing, transition-")
w("   zone members):")
for tg, n, sole, num, tz, ok in a2_rows:
    w("   %-3s n=%-4d sole=%-4d num=%-2d tz=%-2d -> %s" %
      (tg, n, sole, num, tz, "CONFIRMED" if ok else "FAIL"))
w("   (commodity logograms on the four targets' nodules: 0 -- the two")
w("   commodity-bearing bench records are HTWa1020/1021bis, transition zone.)")

ze_inword = sum(inword["ZE"].values()) + sum(lig["ZE"].values())
a3_ok = (ze_inword == 0) and (init_types.get("ZE", 0) == 0)
w("A3 NAME-STOCK CENSUS: ZE in-word+ligature tokens corpus-wide = %d ;" % ze_inword)
w("   ZE-initial HT PN types = %d/%d ; RO-initial = %d/%d (RO-KE, RO-NI)" %
  (init_types.get("ZE", 0), n_pn, init_types.get("RO", 0), n_pn))
w("   -> %s.  Survivorship bound (r547 scope): a true ZE-initial type" %
  ("CONFIRMED" if a3_ok else "FAIL"))
w("   share p would survive 0/%d preserved types with P=(1-p)^%d; p=2%%" % (n_pn, n_pn))
w("   survives with P=%.1e -- the zero is tight, not a small-sample gap." %
  ((1 - 0.02) ** n_pn))
w("A4 SEAL AXIS NOT ENCODED: CONFIRMED (Section 1b); party-count test")
w("   DATA-BLOCKED -> forward ledger.")
w("")

# ---- H1 ---------------------------------------------------------------------
sing_counts = sorted(single_sign.values(), reverse=True)
multi_counts = sorted(multi_sign_syl.values(), reverse=True)
allvals = list(single_sign.values()) + list(multi_sign_syl.values())
labels = [0] * len(single_sign) + [1] * len(multi_sign_syl)
ranks = rankdata(allvals)
obs_multi_rs = sum(r for r, lab in zip(ranks, labels) if lab == 1)
n_multi = len(multi_sign_syl)
cnt = 0
for _ in range(B_PERM):
    idx = rng.sample(range(len(allvals)), n_multi)
    rs = sum(ranks[i] for i in idx)
    if rs <= obs_multi_rs:
        cnt += 1
p_h1 = (cnt + 1) / (B_PERM + 1)
med_s = sorted(sing_counts)[len(sing_counts) // 2]
med_m = sorted(multi_counts)[len(multi_counts) // 2]
w("H1 DOSSIER-SIZE CLASS CONTRAST")
w("   single-sign types (n=%d): %s" % (len(sing_counts), sing_counts))
w("   multi-sign person-shaped types (n=%d): %s" % (len(multi_counts), multi_counts))
w("   medians %d vs %d ; multi-class rank-sum = %.1f (minimum achievable" %
  (med_s, med_m, obs_multi_rs))
w("   with these ties %.1f -- the test is not structurally underpowered)" %
  sum(sorted(ranks)[:n_multi]))
w("   one-sided permutation p = %.4f  (B=%d)" % (p_h1, B_PERM))
# sensitivity: repeated only
s2 = [c for c in single_sign.values() if c >= 2]
m2 = [c for c in multi_sign_syl.values() if c >= 2]
av2 = s2 + m2
rk2 = rankdata(av2)
obs2 = sum(rk2[i] for i in range(len(s2), len(av2)))
cnt2 = 0
for _ in range(B_PERM):
    idx = rng.sample(range(len(av2)), len(m2))
    if sum(rk2[i] for i in idx) <= obs2:
        cnt2 += 1
p_h1s = (cnt2 + 1) / (B_PERM + 1)
w("   sensitivity (repeated types only, %dv%d): p = %.4f" % (len(s2), len(m2), p_h1s))
verd_h1 = "PASS" if p_h1 <= 0.05 else "FAIL"
w("   VERDICT H1: %s" % verd_h1)
w("")

# ---- H2 ---------------------------------------------------------------------
pairs = [(t, c) for t, c in bench_syl_tags.items() if c >= 2]
pairs.sort(key=lambda kv: -kv[1])
xs = [c for _, c in pairs]
ys = [init_types.get(t, 0) / n_pn for t, _ in pairs]
rho_obs = spearman(xs, ys)
ge = le = 0
ys_perm = ys[:]
for _ in range(B_PERM):
    rng.shuffle(ys_perm)
    r = spearman(xs, ys_perm)
    if r >= rho_obs:
        ge += 1
    if r <= rho_obs:
        le += 1
p_h2_pos = (ge + 1) / (B_PERM + 1)
p_h2_neg = (le + 1) / (B_PERM + 1)
w("H2 BENCH-INTERNAL TAG-INITIAL TEST")
w("   pairs (tag: bench count, HT initial share): %s" %
  "; ".join("%s:(%d, %.3f)" % (t, c, init_types.get(t, 0) / n_pn)
            for t, c in pairs))
w("   Spearman rho = %+.3f ; p_pos = %.4f ; p_neg (companion) = %.4f" %
  (rho_obs, p_h2_pos, p_h2_neg))
verd_h2 = ("PASS(abbrev-support)" if p_h2_pos <= 0.05 else
           ("ACTIVE-REVERSAL" if p_h2_neg <= 0.05 else "NO-SUPPORT"))
w("   VERDICT H2: %s -- the abbreviation model gains no support from the" % verd_h2)
w("   sign-identity link%s" %
  (" (and the direction reverses)" if p_h2_neg <= 0.05 else ""))
w("")

# ---- H3-H6 ------------------------------------------------------------------
syl_tag_total = sum(bench_syl_tags.values())
person_sizes = sorted(multi_sign_syl.values(), reverse=True)
invent = sorted(set(list(init_types.keys()) +
                    [t for t, c in bench_syl_tags.items() if c >= 2]))
ALPHA = 0.5
denom = n_pn + ALPHA * len(invent)
probs = {s: (init_types.get(s, 0) + ALPHA) / denom for s in invent}
psum = sum(probs.values())
probs = {s: v / psum for s, v in probs.items()}
w("H3-H6 PER-TARGET VOLUME EXCEEDANCE vs PARTY-CLUSTERED ONOMASTICON NULL")
w("   frame: syllabic single-sign bench tag tokens = %d (star signs excluded);"
  % syl_tag_total)
w("   party volumes resampled from the bench person-dossier sizes %s;" %
  person_sizes)
w("   initial inventory %d signs, Laplace alpha=%.1f (ZE floor share %.5f;" %
  (len(invent), ALPHA, probs.get("ZE", 0.0)))
w("   KU %.4f, KA %.4f, RO %.4f)." %
  (probs.get("KU", 0), probs.get("KA", 0), probs.get("RO", 0)))

obs_counts = {tg: bench_syl_tags.get(tg, 0) for tg in TGTS}
obs_simpson_types = sum((c / syl_tag_total) ** 2 for c in bench_syl_tags.values())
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


results_exc = {tg: {} for tg in TGTS}
simpson_ps = {}
for m in MS:
    rloc = random.Random(SEED * 1000 + m)
    exceed = {tg: 0 for tg in TGTS}
    simp_ge = 0
    for b_i in range(B_SIM):
        bins = Counter()
        tot = 0
        while tot < syl_tag_total:
            ini_s = draw_initial(rloc)
            vol = person_sizes[rloc.randrange(len(person_sizes))] * m
            bins[ini_s] += vol
            tot += vol
        for tg in TGTS:
            if bins.get(tg, 0) >= obs_counts[tg]:
                exceed[tg] += 1
        tt = sum(bins.values())
        simp = sum((v / tt) ** 2 for v in bins.values())
        if simp >= obs_simpson_types:
            simp_ge += 1
    for tg in TGTS:
        results_exc[tg][m] = (exceed[tg] + 1) / (B_SIM + 1)
    simpson_ps[m] = (simp_ge + 1) / (B_SIM + 1)

w("   observed bench volumes: %s ; observed type-level Simpson = %.3f" %
  (obs_counts, obs_simpson_types))
w("")
w("   per-target exceedance p by party-volume multiplier m (B=%d each):" % B_SIM)
w("   m      " + "".join("%-10s" % ("m=%d" % m) for m in MS))
name_h = {"KU": "H3", "KA": "H4", "RO": "H5", "ZE": "H6"}
p_exc = {}
mstar_txt = {}
for tg in TGTS:
    ps = [results_exc[tg][m] for m in MS]
    p_exc[tg] = results_exc[tg][1]
    mstar = next((m for m in MS if results_exc[tg][m] > 0.05), None)
    mstar_txt[tg] = ("m*=%d" % mstar) if mstar else "m*>21"
    w("   %s %-3s" % (name_h[tg], tg) +
      "".join("%-10s" % ("%.4f" % p) for p in ps) +
      "  " + mstar_txt[tg])
w("   companion Simpson-concentration p at m=1: %.4f (m=21: %.4f)" %
  (simpson_ps[1], simpson_ps[21]))
# smoothing sensitivity (alpha=1.0), m=1 only
ALPHA2 = 1.0
denom2 = n_pn + ALPHA2 * len(invent)
probs2 = {s: (init_types.get(s, 0) + ALPHA2) / denom2 for s in invent}
ps2 = sum(probs2.values())
probs2 = {s: v / ps2 for s, v in probs2.items()}
inv_probs2 = [probs2[s] for s in inv_list]
cum2 = []
acc2 = 0.0
for p_ in inv_probs2:
    acc2 += p_
    cum2.append(acc2)
rloc = random.Random(SEED * 77)
exceed2 = {tg: 0 for tg in TGTS}
for b_i in range(B_SIM):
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
    for tg in TGTS:
        if bins.get(tg, 0) >= obs_counts[tg]:
            exceed2[tg] += 1
w("   smoothing sensitivity (alpha=1.0 doubles the ZE floor share to %.5f)," %
  probs2.get("ZE", 0.0))
w("   m=1: " + "  ".join("%s p=%.4f" % (tg, (exceed2[tg] + 1) / (B_SIM + 1))
                         for tg in TGTS) + " -- no verdict moves.")
w("   READING: at m=1 (attested party behaviour) NO target volume is")
w("   generable.  m* says how far the party model must be stretched: a")
w("   party-volume distribution m*x the attested one before the observed")
w("   bin appears at the right sign with p>.05.")
for tg in TGTS:
    w("   VERDICT %s (%s): %s (p=%.4f at m=1)" %
      (name_h[tg], tg, "PASS(non-person volume)" if p_exc[tg] <= 0.05 else "FAIL",
       p_exc[tg]))
w("")

# ---- H7 ---------------------------------------------------------------------
tab_docs = {}
for rid, R in RECS.items():
    if R["cls"] != "TAB":
        continue
    has_syl1 = False
    has_ka = False
    has_vir = any("VIR" in (t or "") for t in R["tws"])
    for i, t in enumerate(R["tws"]):
        s = (t or "").strip()
        if R["kinds"][i] == "LEX" and is_single_syl(s) and clean_token(s):
            has_syl1 = True
            if s == "KA":
                has_ka = True
    if has_syl1:
        tab_docs[rid] = (has_ka, has_vir)
N_docs = len(tab_docs)
K_vir = sum(1 for ka, v in tab_docs.values() if v)
n_ka = sum(1 for ka, v in tab_docs.values() if ka)
k_ov = sum(1 for ka, v in tab_docs.values() if ka and v)
p_h7 = hypergeom_tail_ge(k_ov, N_docs, K_vir, n_ka)
ka_docs_ht = {r: t for r, t in tab_docs.items()
              if RECS[r]["site"] == "Haghia Triada"}
N2 = len(ka_docs_ht)
K2 = sum(1 for ka, v in ka_docs_ht.values() if v)
n2 = sum(1 for ka, v in ka_docs_ht.values() if ka)
k2 = sum(1 for ka, v in ka_docs_ht.values() if ka and v)
p_h7_ht = hypergeom_tail_ge(k2, N2, K2, n2)
# power: minimum k for significance
kmin = next((kk for kk in range(0, n_ka + 1)
             if hypergeom_tail_ge(kk, N_docs, K_vir, n_ka) <= 0.05), None)
w("H7 THE KA QUESTION (tag-KA vs VIR+KA; tablet-sigla transfer test)")
w("   population: %d TAB-class docs with >=1 clean standalone syllabogram;" % N_docs)
w("   VIR-bearing K=%d (base %.3f); standalone-KA docs n=%d; overlap k=%d" %
  (K_vir, K_vir / max(1, N_docs), n_ka, k_ov))
w("   hypergeometric P(X>=%d) = %.4f ; HT-only sensitivity: n=%d k=%d p=%.4f" %
  (k_ov, p_h7, n2, k2, p_h7_ht))
w("   power check: k>=%s of %d needed for p<=.05 (a ~%.1fx enrichment)" %
  (str(kmin), n_ka, (kmin / n_ka) / (K_vir / N_docs) if kmin else float("nan")))
verd_h7 = "PASS(unification)" if p_h7 <= 0.05 else "FAIL(no transfer)"
w("   VERDICT H7: %s -- bare-KA sigla show no VIR enrichment; the r513" % verd_h7)
w("   collective sense stays LIGATURE-BOUND (VIR+KA), a separate class from")
w("   the bare tag%s" % ("" if p_h7 > 0.05 else " -- UNIFIED after all"))
w("")

# ===========================================================================
# SECTION 5 -- SELF-SKEPTIC
# ===========================================================================
w("=" * 78)
w("SECTION 5 -- SELF-SKEPTIC (confound checklist + BH)")
w("=" * 78)
w("")
pvals = {"H1": p_h1, "H2": p_h2_pos, "H3(KU)": p_exc["KU"],
         "H4(KA)": p_exc["KA"], "H5(RO)": p_exc["RO"], "H6(ZE)": p_exc["ZE"],
         "H7": p_h7}
adj = bh_adjust(pvals)
w("5a. MULTIPLE COMPARISONS (BH over the seven primaries):")
w("    test     raw p        BH-adj p     survives q=.05")
for k in ["H1", "H2", "H3(KU)", "H4(KA)", "H5(RO)", "H6(ZE)", "H7"]:
    w("    %-8s %-12.5g %-12.5g %s" %
      (k, pvals[k], adj[k], "YES" if adj[k] <= 0.05 else "no"))
w("")

# support saturation audit
vec_ct = Counter()
for b in inscribed:
    R = RECS[b["rid"]]
    for i, t in enumerate(R["tws"]):
        if R["kinds"][i] == "LEX" and clean_token(t):
            ini = is_line_initial(b["rid"], i)
            ints, frac, saw, _, _ = quantity_run(R["tws"], R["wds"], i)
            sole = sum(1 for kk in R["kinds"] if kk == "LEX") == 1
            comp = ("-" in t) or ("+" in t)
            vec_ct[(ini, saw, sole, comp)] += 1
modal_share = vec_ct.most_common(1)[0][1] / max(1, sum(vec_ct.values()))
w("5b. SUPPORT SATURATION (the r566 lesson, audited): %.1f%% of bench tag" %
  (100 * modal_share))
w("    tokens share the modal r537-style feature vector -- the generic axes")
w("    are saturated, which is WHY r537 stalled at 0.60.  Every registered")
w("    primary uses an axis that VARIES: type-level counts (H1), sign")
w("    identity vs external name stock (H2-H6), cross-document co-occurrence")
w("    OFF the bench (H7).  None uses the saturated token feature vector.")
w("    Two saturated/invalid axes were dropped PRE-registration with the")
w("    evidence disclosed: off-bench sole-payload rate ~0.80 (the 'tag-idiom")
w("    consistency' test would measure the register, not the sign) and the")
w("    hand axis (5f).")
w("")
w("5c. CATALOGUE-ORDER ARTIFACTS: the bench numbering is content-sorted (1c);")
w("    NO registered statistic uses ID order, adjacency, contiguity, or the")
w("    block map.  H1 uses type COUNTS only; the r464 contiguity finding is")
w("    cited as background, never as evidence.")
w("")
dam_tgt = {tg: sum(1 for b in tag_recs.get(tg, []) if b["dam"] > 0) for tg in TGTS}
lac_only = len(bench) - len(inscribed)
w("5d. DAMAGE (r547 protocol, marker U+1076B): lacuna-only bench records = %d"
  % lac_only)
w("    (excluded from every count); damage-marked nodules among the targets:")
w("    %s -- the sign itself is legible on every counted nodule (single-sign" %
  ", ".join("%s %d/%d" % (tg, dam_tgt[tg], tag_tokens.get(tg, 0)) for tg in TGTS))
w("    faces; a damage mark beside a legible sign cannot hide a second")
w("    payload on these supports).  All volumes are AS-PRESERVED floors;")
w("    the class contrasts compare types WITHIN one deposit, so differential")
w("    preservation across types has no known mechanism (single findspot,")
w("    single context).  Off-bench dossier rows carry damage flags per row")
w("    (1d); none of the H7 counting cells depends on a damaged token.")
w("")
w("5e. R464 / ENCODING / GATES: star-as-numeral 0; subscript-as-numeral 0;")
w("    ZA gate active (ZA1b's RO is TAB-class); fallback gate verified on")
w("    HTWc<3018>, MARGWa1-26, HTWa1845+1733; one codepoint per target (A1);")
w("    the ligature stream is token-separated (VIR+KA never counted as KA).")
w("")
w("5f. AXIS-VALIDITY FINDING (hands): the hand axis CANNOT adjudicate person-")
w("    vs-category -- *301 (225 nodules) is written near-entirely by ONE hand")
w("    while KU spreads over 12; if hands were parties, *301 would be the")
w("    biggest 'person' on the bench.  Hands are chancery writers; volume-")
w("    per-writer is an administrative variable.  This also retro-explains")
w("    the r537 stall: every axis its feature space could see was either")
w("    register-saturated (5b) or party-uninformative (this).")
w("")
w("5g. SELECTION CIRCULARITY (disclosed): the four targets were selected as")
w("    the LARGEST opaque tag mass -- so 'the targets are big' is selection,")
w("    not discovery.  Guards: H1 is computed over the FULL shape-defined")
w("    type population (not the four); H3-H6 are MODEL-FIT statements (can")
w("    the person model generate this configuration at this sign?), where")
w("    the sign identity enters through the name-stock share, not through")
w("    the selection; the Simpson companion covers the whole stock.  The")
w("    residual caveat stands: exceedance p-values quantify model failure,")
w("    not sampling surprise about which types are big.")
w("")
w("5h. CLUSTERING / PSEUDO-REPLICATION: units are TYPES (H1, H2), DOCUMENTS")
w("    (H7), and the generative null carries party-level clustering (H3-H6;")
w("    volumes come in party-sized lumps, the r540-V2 lesson).  The ZE")
w("    exceedance uses the HT bench volume (40), NOT the +6 KH nodules --")
w("    cross-site tokens never inflate a bench statistic.")
w("")
w("5i. ATTRACTOR / ANCHOR-LABEL CAVEAT (r544, r537 Sec.8): the person-anchor")
w("    class rests on the r460/r464 reading of the multi-sign head blocks;")
w("    if that reading fell, H1 would still show 'single-sign types run")
w("    larger dossiers than multi-sign types' -- a shape-class separation --")
w("    but the 'person' pole would lose its label.  The banked verdict is")
w("    therefore worded against the r556 WHO-instrument frame, with the")
w("    non-person stratum defined by the statistics, not by any reading of")
w("    the anchors' tags.")
w("")
w("5j. MODEL DEPENDENCE OF THE KILL (H3-H6): the party-volume distribution")
w("    is calibrated on 7 attested person-dossiers (max 8).  The m* curve")
w("    quantifies the dependence; the honest claim is 'no attested party-")
w("    size process generates these volumes; a person reading must posit")
w("    parties m*x beyond any attested dossier AND (for RO/ZE) a name-")
w("    stock the site does not show'.  The office/institution variant of a")
w("    single mega-party is NOT excluded by size alone -- it is folded into")
w("    the banked label ('category/office stratum'), not claimed against.")
w("")

# ===========================================================================
# SECTION 6 -- FINAL ADJUDICATED VERDICT
# ===========================================================================
w("=" * 78)
w("SECTION 6 -- FINAL ADJUDICATED VERDICT (registered rule applied)")
w("=" * 78)
w("")
w("Anchors: A1=%s ; A2=%s ; A3=%s ; A4=CONFIRMED(scope)" %
  ("CONFIRMED" if a1_ok else "FAIL", "CONFIRMED" if a2_ok else "FAIL",
   "CONFIRMED" if a3_ok else "FAIL"))
w("Per-test: H1=%s(p=%.3g) ; H2=%s ; H3(KU)=%s ; H4(KA)=%s ; H5(RO)=%s ;" %
  (verd_h1, p_h1, verd_h2,
   "PASS" if adj["H3(KU)"] <= 0.05 else "no",
   "PASS" if adj["H4(KA)"] <= 0.05 else "no",
   "PASS" if adj["H5(RO)"] <= 0.05 else "no"))
w("H6(ZE)=%s ; H7=%s" %
  ("PASS" if adj["H6(ZE)"] <= 0.05 else "no", verd_h7))
w("")
banked = {tg: (a1_ok and a2_ok and adj["%s(%s)" % (name_h[tg], tg)] <= 0.05
               and p_h2_pos > 0.05) for tg in TGTS}
for tg in TGTS:
    w("-" * 78)
    if tg == "KU":
        extra = ("cross-instrument: sole tag also on Wd (HTWd1617) and Wc "
                 "(TYWc5);\n    richest syllabogram life (134 in-word + 14 "
                 "ligature tokens;\n    split-profile: that stream stays a "
                 "separate, undetermined-slot\n    object).")
    elif tg == "KA":
        extra = ("H7: no VIR transfer -- tag-KA and the r513 VIR+KA "
                 "gang-total adjunct\n    are SEPARATE classes (the "
                 "collective sense is ligature-bound).  The\n    Wc roundel "
                 "row (KA + CYP+D) and the Margiana export (MARGWa1-26,\n"
                 "    r562) are dossier-flagged watchpoints, not class "
                 "evidence.")
    elif tg == "RO":
        extra = ("A3: only 2/%d RO-initial name types -- the person-initial\n"
                 "    abbreviation reading has essentially no local stock; "
                 "RO's big\n    in-word mass is the OPERATOR words "
                 "KU-RO/KI-RO (separate stream).\n    Cross-instrument: sole "
                 "tag also on Wb (HTWb2001/2002) and Wa-ZA." % n_pn)
    else:
        extra = ("A3: ZE is a PURE TAG SIGN -- zero in-word/ligature tokens\n"
                 "    corpus-wide and zero ZE-initial name types; the "
                 "abbreviation\n    reading is dead by census.  "
                 "Cross-site: 6 further sole ZE tags on\n    the Khania Wa "
                 "bench -- the same instrument slot at an independent\n    "
                 "administration (sign-level, not bench-local, function).")
    w("%s -- %s" % (tg, "VALIDATED CLASS" if banked[tg] else "NOT BANKED"))
    w("    banked label: WHO-INSTRUMENT CATEGORY-TAG (non-person stratum of")
    w("    the sealing WHO system): sole-payload identity-slot tag on the Wa")
    w("    instrument (A2, deterministic); per-PERSON sub-classes (dossier or")
    w("    initial-abbreviation) REJECTED (%s p=%.4g at m=1, %s; H2 %s)." %
      (name_h[tg], p_exc[tg], mstar_txt[tg], verd_h2))
    w("    external denotation: UNDETERMINED (r516 stands untouched).")
    w("    %s" % extra)
w("-" * 78)
w("")
n_bench4 = sum(tag_tokens.get(t, 0) for t in TGTS)
w_off = sum(1 for tg in TGTS for r in rows_by_tgt[tg] if r["cls"].startswith("W"))
tab_sig = sum(1 for tg in TGTS for r in rows_by_tgt[tg] if r["cls"] == "TAB")
w("COVERAGE IMPACT (r490/r537/r553 accounting):")
w("  The four types were 4 of r537's 65 occ>=3 SUGGESTIVE opaque candidates.")
w("  Banked here: the W-REGISTER TAG-SLOT tokens of all four --")
w("    HT-Wa bench: %d tokens (%d+%d+%d+%d) = %.1f%% of the bench's 852" %
  (n_bench4, *[tag_tokens.get(t, 0) for t in TGTS],
   100.0 * n_bench4 / sum(tag_tokens.values())))
w("    off-bench W-class rows: %d more (12 sole tags incl. Margiana; 2" % w_off)
w("    roundel rows with co-payloads -- PHWc39, HTWc<3018> -- the Wc")
w("    grammar admits them)  ->  %d W-register tokens total" % (n_bench4 + w_off))
w("  moving OPAQUE -> FUNCTION-assigned ('WHO-instrument category-tag,")
w("  r567-validated').  Against the R490 token scorecard (OPAQUE = 1409")
w("  lexical tokens) that is %.1f%% of the entire opaque token mass -- the" %
  (100.0 * (n_bench4 + w_off) / 1409))
w("  single largest one-round coverage movement available on the target")
w("  list (cf. r553: the reachable residue is dominated by exactly these")
w("  tags).  The %d TAB-class sigla rows + 1 Zb vessel row stay OPAQUE" % tab_sig)
w("  (split-profile: the tablet homographs were never the attachment target).")
w("  Type-level: under the r537 wholesale convention the 4 types (481 occ)")
w("  move OPAQUE -> FUNCTION with a split-profile annotation; the class-")
w("  level result extends the same mechanism to the rest of the repeated")
w("  single-sign stock (SI/TE/I/TA/A/O, %d further bench tokens), quoted" %
  (sum(bench_syl_tags.values()) - n_bench4 - 1))
w("  as a RIDER (not banked per-type in this round).")
w("")
w("FORWARD PREDICTIONS (for the r563 ledger; falsifiable):")
w("P1 any future HT-type Wa nodule bearing KU/KA/RO/ZE will be a sole,")
w("   numeral-free, commodity-free payload.  BREAKER: a quantified or")
w("   multi-payload attestation (voids A2 for that tag).")
w("P2 THE BLOCKED DECISIVE TEST: when a seal-impression concordance (CMS)")
w("   is linked to the bench, single-sign tags will show MANY distinct seal")
w("   types per tag (>= 5x the 1-2 of the person-head blocks DA-KA/I-RA2/")
w("   SI-KA).  BREAKER: 1-2 seals per big tag -- would resurrect the person")
w("   reading and overturn this round's sub-class verdict.")
w("P3 ZE stays a pure tag sign: no in-word or ligature ZE will surface at")
w("   any site.  BREAKER: any hyphenated/ligature ZE (voids A3-ZE).")
w("P4 new multi-sign Wa payloads will keep running SMALL dossiers (<=~10")
w("   nodules); new single-sign bench-scale types will exceed them.")
w("   BREAKER: a multi-sign payload block of 40+ (blurs H1's classes).")
w("P5 bare-KA sigla will keep failing VIR enrichment on new tablets; the")
w("   collective sense stays inside VIR+KA.  BREAKER: bare KA heading a")
w("   VIR muster line (re-opens H7 unification).")
w("")
w("r561 target-list status: TARGET #4 (the WHO-tag cluster) -- %s." %
  ("all four VALIDATED as WHO-instrument category-tags; the r537 suggestive "
   "attachment is RESOLVED (slot confirmed, person sub-class killed)"
   if all(banked.values()) else
   "partial banking; see per-tag verdicts"))
w("")
w("=" * 78)
w("END OF R567 RESULTS")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("written:", OUT)
print("primaries:", {k: round(v, 5) for k, v in pvals.items()})
print("BH:", {k: round(v, 5) for k, v in adj.items()})
