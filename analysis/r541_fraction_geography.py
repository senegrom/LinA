"""
==============================================================================
R541 -- FRACTION GEOGRAPHY: is the metrological system pan-Cretan like the
        syllabary (R524), or HT-local like the operator chancery (R529)?
==============================================================================

WHAT IS NEW.  The fraction system has NEVER been mapped geographically:
  * R451 mapped fractions x COMMODITY (one universal sign-set) -- no sites.
  * R468/R507/R521 reconstructed VALUES and the SYSTEM (J=1/2 pinned, 1/8
    firm, 1/4 + 3/20 weak; binary spine 1/2->1/4->1/8 + /20 refinement,
    additive ligatures) -- no geography.
  * R524 mapped the SYLLABARY x site (pan-Cretan) but EXCLUDED the 410
    fraction tokens by the R464 guard.
  * R526 banded fractionality RATES for 6 coarse site bins (plain entries
    only; KH's raw 50% shown to be magnitude/commodity COMPOSITION) -- no
    repertoire, no system attestation, no per-sign geography.
  * R529 mapped the OPERATOR chancery geographically (HT house system) and
    found the Zakros support mistag -- fractions were not examined.
This round: (a) full fraction inventory by site & support from BOTH streams
(+ encoding mismatches), (b) repertoire geography with R524's sampling
nulls, (c) rate geography with R526's magnitude/class stratification,
(d) SYSTEM attestation tiers (binary-spine co-use, ligatures/compounds),
(e) cross-tab with the chancery (separability), (f) verdict.

FIREWALL: metrological-practice claims only; no language affiliation and no
phonetic readings.  'Younger letters' (J, E, F, ...) are DISPLAY labels for
codepoints (R451 convention); editor decimals are external attributions.
R464 GUARD: fractions ONLY from `words` glyph tokens wholly inside the
klasmatogram block; integers ONLY from .isdecimal() editor tokens (every
one glyph-backed by Aegean numerals); *NNN ids and subscript digits can
never leak into either.

ZAKROS GATE (R529 correction): all 44 ZA tablet-series records (ZA\\d+[ab])
are support-mistagged 'Stone vessel'.  Gate A = established support gate
(R478/R489); gate B = corrected (+ ZA tablet series).  Gate B is MAIN here;
gate A deltas reported (they matter ONLY for Zakros).

Corpus : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output : E:/OneDrive/Coding/LinA/analysis/r541_fraction_geography_results.txt
Stdlib only.  Seed=541.  Permutations >=10000 (rates), sims 2000
(rarefaction / token-deal nulls).
==============================================================================
"""
import sys, json, re, math, random
from collections import Counter, defaultdict
from statistics import mean, pstdev

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r541_fraction_geography_results.txt"
SEED = 541
NPERM_RATE = 10000      # site-rate permutation tests  (req >= 2000)
NSIM = 2000             # rarefaction / deal-null / line-draw sims

_L = []
def w(s=""):
    _L.append(s)

BAR = "=" * 78
SUB = "-" * 78

# ---------------------------------------------------------------------------
# CODEPOINT TABLES  (R468/R521/R526 conventions, verified there)
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F     # R521/R526 block (see range note in §0)
AEGEAN_NUM = {}
for i in range(9): AEGEAN_NUM[0x10107 + i] = i + 1
for i in range(9): AEGEAN_NUM[0x10110 + i] = 10 * (i + 1)
for i in range(9): AEGEAN_NUM[0x10119 + i] = 100 * (i + 1)
for i in range(9): AEGEAN_NUM[0x10122 + i] = 1000 * (i + 1)

# Younger-letter display key (R451; DISPLAY ONLY -- no phonetic claim)
YOUNGER = {0x10740:"A",0x10741:"B",0x10742:"D",0x10743:"E",0x10744:"F",
           0x10745:"H",0x10746:"J",0x10747:"K",0x10748:"L",0x10749:"L2",
           0x1074A:"L3",0x1074B:"L4",0x1074C:"L6",0x1074D:"W",0x1074E:"X",
           0x1074F:"Y",0x10750:"OMEGA",0x10751:"ABB",0x10752:"BB",
           0x10753:"DD",0x10754:"EYYY",0x10755:"JE"}
def yname(cp): return YOUNGER.get(cp, "U+%04X" % cp)

# value security per R468/R507/R521 (display annotation only)
VALNOTE = {0x10746:"1/2 PINNED",0x10744:"1/8 firm",0x10743:"1/4 weak",
           0x10749:"3/20 weak",0x10740:"ed.~1/6",0x10741:"ed.1/3",
           0x10742:"ed.1/5",0x10745:"ed.~1/6",0x10747:"ed.1/16",
           0x10748:"(none)",0x1074A:"(none)",0x1074B:"(none)",
           0x1074C:"(none)",0x1074D:"(none)",0x1074E:"ed.3/10",
           0x1074F:"ed.~1/4",0x10753:"(none)",0x10755:"ed.3/4"}

SPINE = (0x10746, 0x10743, 0x10744)          # J=1/2, E=1/4, F=1/8 (R521 spine)
SPINE_SET = set(SPINE)
# the three priced additive ligatures (R521 -- the entire additive evidence)
PRICED = {(0x10743, 0x10744): "3/8 (=1/4+1/8)",
          (0x10744, 0x10746): "5/8 (=1/2+1/8)",
          (0x10746, 0x10749): "13/20 (=1/2+3/20)"}

SITE_SHORT = {"Haghia Triada":"HT","Khania":"KH","Phaistos":"PH",
              "Zakros":"ZA","Petras":"PE","Tylissos":"TY","Knossos":"KN",
              "Arkhalkhori":"ARKH","Gournia":"GO","Kea":"KEA",
              "Palaikastro":"PK","Pyrgos":"PYR","Samothrace":"SAM",
              "Malia":"MA","Iouktas":"IOU","Syme":"SY","Thera":"THE",
              "Psykhro":"PSY","Kophinas":"KOP","Apodoulou":"APO",
              "Vrysinas":"VRY","Troullos":"TRL","Platanos":"PLT",
              "Prassa":"PRS","Crete":"CR?","Troy":"TROY","Larani":"LAR",
              "Poros Herakleiou":"POR","(none)":"(?)"}
def ssite(s): return SITE_SHORT.get(s, s[:4].upper())

ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO",
                  "PK","TY","PS","WY","KE")
ZA_TAB_RE = re.compile(r"^ZA\d+[ab]?$")

# commodity classification (R499/R526)
BASE_CLASS = {"GRA":"GRA","FAR":"GRA","OLE":"OLE","OLIV":"OLIV","VIN":"VIN",
              "NI":"NI","FIC":"NI","FIG":"NI","CYP":"CYP","AROM":"AROM",
              "CROC":"AROM","VIR":"VIR","MUL":"VIR","HIDE":"HIDE",
              "TELA":"TELA","TEL":"TELA","LANA":"TELA","MA-RU":"TELA"}
LIVESTOCK_PREFIX = ("*21","*22","*23","BOS","OVIS","CAP","SUS","EQU")
MEASURE_CLS = {"GRA","OLE","OLIV","VIN","NI","CYP","AROM","VESSEL"}
COUNT_CLS = {"VIR","LIVESTOCK","HIDE","TELA"}

OPSET = {"KU-RO","KI-RO","PO-TO-KU-RO","SA-RA2","A-DU"}   # R529 exact tokens
SUBS = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₀":"0","₁":"1",
        "₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBS.get(ch, ch) for ch in s)

FRAC_MARK = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄≈½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞⅐⅑⅒")
KLASMA_LABELS = {"L","L2","L3","L4","L6","B","D","F","H","K","W","X","Y"}

# ---------------------------------------------------------------------------
# token helpers
# ---------------------------------------------------------------------------
def frac_cps(gl):
    """Damage-stripped codepoints iff the glyph token is wholly klasmatogram."""
    if not isinstance(gl, str): return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []

def tw_int(tok):
    if not isinstance(tok, str): return None
    return int(tok) if tok.isdecimal() else None

def glyph_int(gl):
    if not isinstance(gl, str): return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def tw_fraction_spelled(tok):
    """R524-style transliteration-side fraction classifier (approximation of
    R524's classify_sign == FRACTION).  'double mina' and '?' are NOT
    fraction spellings (weight label / query)."""
    if not isinstance(tok, str): return False
    core = tok.strip()
    if not core: return False
    if core == "double mina" or core == "?": return False
    if any(ch in FRAC_MARK for ch in core) and not re.search(r"[A-Z]", core):
        return True
    if "/" in core or ("." in core and not core.isdecimal()): return True
    body = core.replace(DAMAGE, "")
    if body and all(FRAC_LO <= ord(c) <= FRAC_HI for c in body):
        return True                                   # glyph echo
    if norm(core) in KLASMA_LABELS: return True       # klasma letter label
    return False

def commodity_of(tok):
    if not isinstance(tok, str): return None
    t = tok.strip()
    if t == "": return None
    head = t.split("+")[0]
    base = head.split("-")[0]
    if base in BASE_CLASS: return BASE_CLASS[base]
    if t == "NI": return "NI"
    if any(base.startswith(p) for p in LIVESTOCK_PREFIX): return "LIVESTOCK"
    if base.startswith("*"): return "VESSEL"
    return None

def is_admin_a(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def is_admin_b(tid, rec):
    if is_admin_a(tid, rec): return True
    return (rec.get("site") == "Zakros") and bool(ZA_TAB_RE.match(tid))

def band_of(iv):
    if iv <= 0: return "0"
    if iv < 5: return "1-4"
    if iv < 10: return "5-9"
    if iv < 20: return "10-19"
    if iv < 50: return "20-49"
    if iv < 100: return "50-99"
    if iv < 200: return "100-199"
    if iv < 500: return "200-499"
    return "500+"
BANDS = ["0","1-4","5-9","10-19","20-49","50-99","100-199","200-499","500+"]

# ---------------------------------------------------------------------------
# hypergeometric / binomial / FDR (R524 machinery, verbatim logic)
# ---------------------------------------------------------------------------
def _logcomb(n, k):
    if k < 0 or k > n: return float("-inf")
    return math.lgamma(n+1) - math.lgamma(k+1) - math.lgamma(n-k+1)

def hyper_pmf(k, M, K, n):
    if k < max(0, n-(M-K)) or k > min(K, n): return 0.0
    return math.exp(_logcomb(K,k) + _logcomb(M-K,n-k) - _logcomb(M,n))

def hyper_two_sided(k, M, K, n):
    lo, hi = max(0, n-(M-K)), min(K, n)
    p_obs = hyper_pmf(k, M, K, n)
    if p_obs == 0.0: return 0.0
    tol = p_obs * (1+1e-9)
    return min(1.0, sum(hyper_pmf(x,M,K,n) for x in range(lo,hi+1)
                        if hyper_pmf(x,M,K,n) <= tol))

def hyper_exp(M, K, n): return n*K/M if M else 0.0

def binom_log10_all(K, f):
    if f <= 0: return float("-inf")
    if f >= 1: return 0.0
    return K * math.log10(f)

def bh_fdr(pvals):
    m = len(pvals)
    if m == 0: return {}, set()
    order = sorted(range(m), key=lambda i: pvals[i][1])
    qsorted = [0.0]*m
    for rp, idx in enumerate(order, 1):
        qsorted[rp-1] = pvals[idx][1]*m/rp
    running = 1.0
    qfinal = [0.0]*m
    for rp in range(m-1, -1, -1):
        running = min(running, qsorted[rp]); qfinal[rp] = running
    qmap, sig = {}, set()
    for rp, idx in enumerate(order):
        key = pvals[idx][0]; qmap[key] = qfinal[rp]
        if qfinal[rp] < 0.05: sig.add(key)
    return qmap, sig

def fmt_p(p):
    if p != p: return "nan"
    if p < 1e-4: return "%.1e" % p
    return "%.4f" % p

def hyper_x(rng, m_ones, n_tot, a_draws):
    """One hypergeometric variate by sequential urn draw (exact)."""
    x = 0; k = m_ones; n = n_tot
    for _ in range(a_draws):
        if n <= 0: break
        if rng.random() < k/n:
            x += 1; k -= 1
        n -= 1
    return x

# ===========================================================================
# LOAD + PASS A: glyph-stream fraction inventory (words-only; tw aligned
# where lengths match -- mirrors R521 which needed no alignment)
# ===========================================================================
DATA = json.loads(open(CORPUS, encoding="utf-8").read())

TOK = []            # every PURE fraction glyph token (metrological inventory)
MIXED = []          # tokens mixing a fraction codepoint with other glyphs
len_mismatch_ids = []
no_tw_frac = 0
for tid, rec in DATA.items():
    if not isinstance(rec, dict): continue
    words = rec.get("words") or []
    tw = rec.get("transliteratedWords") or []
    aligned = (len(tw) == len(words)) and len(words) > 0
    if words and tw and len(tw) != len(words):
        len_mismatch_ids.append(tid)
    site = rec.get("site") or "(none)"
    sup = rec.get("support") or "(none)"
    for i, g in enumerate(words):
        if not isinstance(g, str): continue
        t = tw[i] if aligned else None
        cps = frac_cps(g)
        if not cps:
            # mixed token? (fraction codepoint embedded among other glyphs)
            bare = g.replace(DAMAGE, "")
            fr = [ord(c) for c in bare if FRAC_LO <= ord(c) <= FRAC_HI]
            if fr:
                MIXED.append(dict(tid=tid, site=site, sup=sup, cps=fr, tw=t,
                                  other=[ord(c) for c in bare
                                         if not (FRAC_LO <= ord(c) <= FRAC_HI)]))
            continue
        if t is None: no_tw_frac += 1
        TOK.append(dict(tid=tid, site=site, sup=sup, cps=cps, tw=t,
                        dmg=(DAMAGE in g),
                        admin_a=is_admin_a(tid, rec),
                        admin_b=is_admin_b(tid, rec)))

# aggregates
site_tok = Counter(); site_comp = Counter(); site_signs = defaultdict(Counter)
doc_signs = defaultdict(set); doc_site = {}; doc_sup = {}; doc_comp = Counter()
doc_admin_b = {}
sign_tot = Counter(); sign_undmg = Counter(); sign_docs = defaultdict(set)
sign_sites = defaultdict(Counter)
multi_tok = []      # compound tokens
for tk in TOK:
    s = tk["site"]
    site_tok[s] += 1
    site_comp[s] += len(tk["cps"])
    doc_signs[tk["tid"]].update(tk["cps"])
    doc_site[tk["tid"]] = s; doc_sup[tk["tid"]] = tk["sup"]
    doc_comp[tk["tid"]] += len(tk["cps"])
    doc_admin_b[tk["tid"]] = tk["admin_b"]
    for cp in tk["cps"]:
        site_signs[s][cp] += 1
        sign_tot[cp] += 1
        if not tk["dmg"]: sign_undmg[cp] += 1
        sign_docs[cp].add(tk["tid"])
        sign_sites[cp][s] += 1
    if len(tk["cps"]) > 1:
        multi_tok.append(tk)

ALL_SIGNS = sorted(sign_tot, key=lambda cp: (-sign_tot[cp], cp))
M_COMP = sum(sign_tot.values())
SITES_F = [s for s, _ in site_tok.most_common()]        # fraction-bearing sites

# tw-side corpus count (all records with tw)
tw_frac_total = 0
tw_frac_glyph_not = []     # tw fraction-spelled, glyph NOT wholly fraction
for tid, rec in DATA.items():
    if not isinstance(rec, dict): continue
    tw = rec.get("transliteratedWords") or []
    words = rec.get("words") or []
    aligned = len(tw) == len(words)
    for i, t in enumerate(tw):
        if tw_fraction_spelled(t):
            tw_frac_total += 1
            if aligned and not frac_cps(words[i]):
                tw_frac_glyph_not.append((tid, t, words[i]))

# tw spelling classes at glyph-fraction positions
def tw_class(t):
    if t is None: return "no-tw"
    core = t.strip()
    if core == "double mina": return "weight-label 'double mina'"
    if core == "?": return "query '?'"
    body = core.replace(DAMAGE, "")
    if body and all(FRAC_LO <= ord(c) <= FRAC_HI for c in body):
        return "glyph echo"
    if any(ch in FRAC_MARK for ch in core) and not re.search(r"[A-Z]", core):
        return "decimal/fraction notation"
    if "/" in core or ("." in core and not core.isdecimal()):
        return "decimal/fraction notation"
    if norm(core) in KLASMA_LABELS: return "klasma letter label"
    return "SIGN-SEQUENCE (MISMATCH)"
twcls = Counter(tw_class(tk["tw"]) for tk in TOK)
mismatch_toks = [tk for tk in TOK if tw_class(tk["tw"]) == "SIGN-SEQUENCE (MISMATCH)"]

# ===========================================================================
# PASS B: line harvest (aligned records, admin gates) -- R526 primitives
# ===========================================================================
LINES = []          # admin gate-B quantity-bearing lines
ops_by_doc = defaultdict(set)
skipped_misalign = 0
for tid, rec in DATA.items():
    if not isinstance(rec, dict): continue
    tw = rec.get("transliteratedWords") or []
    words = rec.get("words") or []
    if not tw: continue
    if len(tw) != len(words):
        skipped_misalign += 1
        continue
    # operator scan (any record with aligned tw; doc level)
    for t in tw:
        if isinstance(t, str) and norm(t) in OPSET:
            ops_by_doc[tid].add(norm(t))
    if not is_admin_b(tid, rec): continue
    site = rec.get("site") or "(none)"
    # split lines
    lines = []; cur = []
    for t, g in zip(tw, words):
        if t == "\n":
            if cur: lines.append(cur); cur = []
        else:
            cur.append((t, g))
    if cur: lines.append(cur)
    carry = None
    for line in lines:
        toks = [t for t, _ in line]
        has_op = any(isinstance(t, str) and norm(t) in OPSET for t in toks)
        ints = []; fr = []; dmg = False
        for t, g in line:
            v = tw_int(t)
            if v is not None:
                ints.append(v)
                gi = glyph_int(g)
                if (isinstance(g, str) and DAMAGE in g) or (gi is not None and gi != v):
                    dmg = True
            cps = frac_cps(g)
            if cps:
                fr.extend(cps)
                if DAMAGE in g: dmg = True
        cs = []
        for t, _ in line:
            c = commodity_of(t)
            if c and c not in cs: cs.append(c)
        if not ints and not fr:
            # number-less line: header carry logic (R526)
            if not has_op and cs: carry = cs[0]
            if has_op: carry = None
            continue
        cls = (cs[0] if cs else carry) or "untag"
        LINES.append(dict(tid=tid, site=site, ints=ints, frac=fr,
                          dmg=dmg, cls=cls, hasop=has_op,
                          band=band_of(max(ints) if ints else 0),
                          gate_a=is_admin_a(tid, rec)))
        if has_op: carry = None

LINES_UD = [ln for ln in LINES if not ln["dmg"]]

# ===========================================================================
# EMIT 0 -- HEADER + HARVEST AUDIT
# ===========================================================================
w(BAR); w("R541 -- FRACTION GEOGRAPHY: pan-Cretan metrology or an HT house system?"); w(BAR)
w("")
w("Corpus : %s  (%d records)" % (CORPUS, len(DATA)))
w("Seed=%d; rate permutations=%d; rarefaction/deal sims=%d." % (SEED, NPERM_RATE, NSIM))
w("")
w("QUESTION.  R524: the SYLLABARY is pan-Cretan (0/59 signs site-restricted")
w("beyond sampling).  R529/R533: the OPERATOR CHANCERY (KU-RO/KI-RO/")
w("PO-TO-KU-RO/SA-RA2) is a Hagia Triada house system.  Which side does")
w("METROLOGY fall on?  The fraction signs (klasmatograms) have never been")
w("mapped geographically (R451 mapped commodity, R468/R507/R521 values and")
w("system structure, R526 coarse rate bins; R524 excluded fractions).")
w("")
w("FIREWALL: metrological-practice / distributional claims only; Younger")
w("letters are DISPLAY labels (R451); editor decimals external; only J=1/2")
w("(pinned), F=1/8 (firm), E=1/4 + L2=3/20 (weak) carry corpus support")
w("(R468/R507/R521).  R464 guard in force (see header of this script).")
w("")
w(BAR); w("0.  HARVEST AUDIT"); w(BAR)
w("")
w("  fraction GLYPH tokens (words stream, whole-token klasmatograms): %d" % len(TOK))
w("    component signs (multi-sign tokens split additively, R451):    %d" % M_COMP)
w("    distinct signs attested:                                       %d" % len(ALL_SIGNS))
w("    damaged tokens (carry U+1076B):                                %d" % sum(1 for t in TOK if t["dmg"]))
w("    tokens on records without aligned transliteration:             %d" % no_tw_frac)
w("    tw/words length-mismatch records (tokens kept, tw=None):       %s" % (len_mismatch_ids or "none"))
w("  MIXED tokens (fraction codepoint embedded among other glyphs):   %d" % len(MIXED))
w("    (R521's inventory counted their fraction components too -- its 418-")
w("     token basis = these %d pure + %d mixed.  All %d are editor SIGN-" %
  (len(TOK), len(MIXED), len(MIXED)))
w("     SEQUENCE readings, i.e. NON-metrological uses of fraction-block")
w("     codepoints; this round keeps them OUT of the metrological matrix")
w("     and lists them verbatim in §1.3.)")
w("  transliteration-side fraction-spelled tokens (R524-style):       %d" % tw_frac_total)
w("")
w("  RANGE NOTE (encoding): the round brief named U+10740-U+1074F, but the")
w("  attested klasmatogram inventory runs to U+10755 (R521): DD=U+10753")
w("  (%d sign tokens) and JE=U+10755 (%d) lie ABOVE U+1074F and would be" %
  (sign_tot.get(0x10753, 0), sign_tot.get(0x10755, 0)))
w("  silently lost under the narrow range.  This round uses the R521/R526")
w("  block U+10740..U+1075F throughout.")
w("")
w("  Zakros gate: ALL Zakros fraction tokens (%d) sit on the 44 support-" %
  sum(1 for t in TOK if t["site"] == "Zakros"))
w("  mistagged ZA tablet-series records ('Stone vessel'; R529).  Under the")
w("  established gate A, Zakros contributes ZERO fraction tokens to any")
w("  admin population; gate B (corrected) restores all of them.  admin")
w("  fraction tokens: gate A=%d, gate B=%d (of %d corpus-wide)." %
  (sum(1 for t in TOK if t["admin_a"]), sum(1 for t in TOK if t["admin_b"]), len(TOK)))

# ===========================================================================
# EMIT 1 -- (a) INVENTORY by site and support; encoding mismatches
# ===========================================================================
w("")
w(BAR); w("1.  (a) INVENTORY -- the fraction repertoire by site and support"); w(BAR)
w("")
w("1.1  SIGN x SITE matrix (component-level counts; damage-stripped glyphs;")
w("     Younger letters = display only; 'value' = corpus-security note)")
w("")
hdr = "  %-4s %-10s %5s %5s" % ("sign", "value", "K", "docs")
for s in SITES_F: hdr += "%6s" % ssite(s)
w(hdr)
w("  " + "-" * (len(hdr) - 2))
for cp in ALL_SIGNS:
    row = "  %-4s %-10s %5d %5d" % (yname(cp), VALNOTE.get(cp, "?"),
                                    sign_tot[cp], len(sign_docs[cp]))
    for s in SITES_F:
        c = sign_sites[cp].get(s, 0)
        row += "%6s" % (c if c else ".")
    w(row)
tot_row = "  %-4s %-10s %5d %5d" % ("ALL", "", M_COMP, len(doc_signs))
for s in SITES_F: tot_row += "%6d" % site_comp[s]
w(tot_row)
w("")
w("  Reading: rows = the %d attested klasmatogram signs; columns = the %d" % (len(ALL_SIGNS), len(SITES_F)))
w("  fraction-bearing sites (KEA=Kea and SAM=Samothrace are OFF-CRETE --")
w("  the fraction notation travels with the script overseas).")
ht_absent = [cp for cp in ALL_SIGNS if sign_sites[cp].get("Haghia Triada", 0) == 0]
w("  Signs UNATTESTED at HT: %s -- the rare tail is NOT HT-centric;" %
  (", ".join("%s(K=%d)" % (yname(cp), sign_tot[cp]) for cp in ht_absent) or "none"))
w("  see §2.3/§2.5 for whether any absence/concentration beats sampling.")
w("")
w("1.2  FRACTION TOKENS by (site, support)")
w("")
supp_cells = Counter(((t["site"], t["sup"]) for t in TOK))
for (s, sup), n in sorted(supp_cells.items(), key=lambda kv: -kv[1]):
    note = ""
    if s == "Zakros" and sup == "Stone vessel":
        note = "  <- MISTAGGED ZA tablet series (R529); treated as tablets (gate B)"
    w("  %-15s %-28s %4d%s" % (ssite(s), sup, n, note))
w("")
w("  Non-admin supports carrying fractions (outside both gates): Phaistos")
w("  'Lames' lamellae, Pyrgos 'Lames', HT graffito/stone object, Petras")
w("  stone object, Palaikastro clay vessel, Samothrace nodule (SAM-prefix")
w("  fails the established id gate; kept out of rate tests, in inventory).")
w("")
w("1.3  ENCODING CROSS-CHECK (glyph stream vs transliteration, aligned positions)")
w("")
w("  tw spelling class at the %d glyph-fraction positions:" % len(TOK))
for cls, n in twcls.most_common():
    w("    %-32s %4d" % (cls, n))
w("")
w("  TRUE MISMATCHES -- fraction-block codepoints in NON-metrological use")
w("  (glyph mixes a klasmatogram codepoint with other signs; the editor")
w("  reads a sign sequence, not a number).  All %d, verbatim:" % (len(MIXED) + len(mismatch_toks)))
for tk in MIXED:
    w("    %-12s %-5s %-22s frac-cp=%-3s + %s   tw=%r" %
      (tk["tid"], ssite(tk["site"]), tk["sup"],
       "+".join(yname(c) for c in tk["cps"]),
       "+".join("U+%04X" % c for c in tk["other"]), tk["tw"]))
for tk in mismatch_toks:
    w("    %-12s %-5s %-22s glyph=%s  tw=%r  (whole-token)" %
      (tk["tid"], ssite(tk["site"]), tk["sup"],
       "+".join(yname(c) for c in tk["cps"]), tk["tw"]))
w("  NOTE: MAZb15 means Malia's ONLY fraction-block codepoint in the whole")
w("  corpus is a sign-sequence reading on a clay vessel -- Malia has zero")
w("  metrological fraction tokens (see §3).  R521's singles J=122/E=57/")
w("  K=27/JE=28 each included one of these non-metrological components;")
w("  the matrix above (J=%d single+compound, ...) excludes them." % sign_tot.get(0x10746, 0))
w("  REVERSE (tw fraction-spelled, glyph NOT a klasmatogram): %d --" % len(tw_frac_glyph_not))
rev_kinds = Counter(t for _, t, _ in tw_frac_glyph_not)
for t, n in rev_kinds.most_common():
    w("    tw=%r x%d  (standalone approximation marker, not a fraction sign)" % (t, n))
w("  'double mina' (x%d) and '?' (x%d) at fraction-glyph positions are the" %
  (twcls.get("weight-label 'double mina'", 0), twcls.get("query '?'", 0)))
w("  R521 weight-label / query readings of DOUBLED signs, not new values.")

# ===========================================================================
# EMIT 2 -- (b) REPERTOIRE GEOGRAPHY (R524 mirror)
# ===========================================================================
w("")
w(BAR); w("2.  (b) REPERTOIRE GEOGRAPHY -- R524's sampling nulls on the fraction signs"); w(BAR)
w("")
w("2.0  PER-SITE SAMPLE SIZE (the confound, stated FIRST -- R524 discipline)")
w("")
w("  site            frac-tok  comp-sign  share   distinct  frac-docs  tier")
w("  " + SUB[:72])
tiers = {}
for s in SITES_F:
    n = site_comp[s]
    tier = "MAJOR" if n >= 30 else ("minor" if n >= 4 else "tiny")
    tiers[s] = tier
    w("  %-15s %8d %10d %6.1f%% %9d %10d  %s" %
      (ssite(s), site_tok[s], n, 100.0*n/M_COMP, len(site_signs[s]),
       sum(1 for d, st in doc_site.items() if st == s), tier))
w("  " + SUB[:72])
w("  %-15s %8d %10d %6.1f%% %9d %10d" %
  ("TOTAL", len(TOK), M_COMP, 100.0, len(ALL_SIGNS), len(doc_signs)))
f_ht = site_comp["Haghia Triada"]/M_COMP
w("")
w("  HT carries %.1f%% of fraction sign tokens (vs 53.6%% of syllabogram" % (100*f_ht))
w("  tokens, R524): the fraction corpus is LESS HT-dominated than the")
w("  syllabary, because Khania books fractions heavily (R499/R526).  Under")
w("  blind sampling a K-token sign is all-HT with prob ~%.2f^K." % f_ht)
MAJORS = [s for s in SITES_F if tiers[s] == "MAJOR"]
w("")
w("2.1  CORE-SIGN PRESENCE at the major sites (core = signs covering 90%")
w("     of component tokens; '!' = absence unlikely under sampling,")
w("     hypergeometric P(0)<0.05 -- R524 §2 mirror)")
w("")
cum = 0; CORE = []
for cp in ALL_SIGNS:
    if cum >= 0.90 * M_COMP: break
    CORE.append(cp); cum += sign_tot[cp]
w("  core signs (%d, %.1f%% of tokens): %s" %
  (len(CORE), 100.0*cum/M_COMP, " ".join(yname(c) for c in CORE)))
w("")
core_absent_sig = {}
for s in MAJORS:
    n = site_comp[s]
    absent = []
    sigs = []
    for cp in CORE:
        if site_signs[s].get(cp, 0) == 0:
            p0 = hyper_pmf(0, M_COMP, sign_tot[cp], n)
            absent.append(yname(cp) + ("!" if p0 < 0.05 else ""))
            if p0 < 0.05: sigs.append(cp)
    core_absent_sig[s] = sigs
    w("  %-15s comp=%4d  core seen %2d/%2d   absent: %s" %
      (ssite(s), n, len(CORE)-len(absent), len(CORE),
       ", ".join(absent) if absent else "(none)"))
w("")
w("  UNLIKE the syllabary core (R524 §2: mostly sampling-expected gaps),")
w("  several core-sign absences here BEAT sampling: F=1/8 and H at Khania,")
w("  D and B at Phaistos ('!' above; F and H at KH also survive BH-FDR in")
w("  §2.4).  The spine head {J=1/2, E=1/4} is present at every major site;")
w("  the deeper rungs/tail have real per-site gaps -- a regionally TEXTURED")
w("  shared inventory, not the syllabary's near-uniform one.")
w("")
w("2.2  RAREFACTION (expected distinct signs at each site's token depth;")
w("     %d draws without replacement from the corpus component bag)" % NSIM)
w("")
BAG = []
for cp, k in sign_tot.items(): BAG.extend([cp]*k)
rng_rar = random.Random(SEED + 1)
w("  site            comp-tok   observed expected(sd)        z")
w("  " + SUB[:60])
for s in SITES_F:
    n = site_comp[s]
    if n < 3: continue
    sims = []
    for _ in range(NSIM):
        sims.append(len(set(rng_rar.sample(BAG, n))))
    mu, sd = mean(sims), pstdev(sims)
    obs = len(site_signs[s])
    z = (obs-mu)/sd if sd > 0 else float("nan")
    w("  %-15s %8d %10d %8.1f(%.1f) %8s" %
      (ssite(s), n, obs, mu, sd, ("%+.2f" % z)))
w("")
w("  |z|<2 => repertoire size fully explained by sample depth.  PH and ZA")
w("  sit in band; HT and KH sit BELOW band -- each of the two big archives")
w("  lacks signs the other side holds (HT lacks L,W,Y,L3,L6; KH lacks")
w("  F,H,DD,L3,Y).  CAVEAT: rare signs cluster within documents and sites")
w("  (W's 6 tokens = 5 KH docs; L3's 2 = one KN doc), so token-exchangeable")
w("  bands are too tight/high and negative z is overstated.  The direction")
w("  is still informative: repertoire breadth is POLYCENTRIC -- HT is NOT")
w("  the home of the full inventory, the opposite of an HT-centric system.")
w("")
w("2.3  APPARENT SITE-RESTRICTED SIGNS vs the SAMPLING NULL (binomial f^K,")
w("     R524 §4 mirror; f = site share of component tokens; call requires")
w("     f^K < 0.01.  Doc-level f^K added as a clustering guard: fraction")
w("     tokens cluster on documents, so K independent-token trials OVERSTATE")
w("     the evidence; f_doc = site share of fraction-bearing docs, K_doc =")
w("     docs bearing the sign.)")
w("")
single_site = [cp for cp in ALL_SIGNS if len(sign_sites[cp]) == 1]
NDOCS = len(doc_signs)
fdoc_share = {s: sum(1 for d, st in doc_site.items() if st == s)/NDOCS for s in SITES_F}
w("  Single-site signs: %d of %d." % (len(single_site), len(ALL_SIGNS)))
w("")
w("  sign  only-site        K   P(all@site)  K_doc  P_doc      verdict")
w("  " + SUB[:74])
beyond = []
for cp in single_site:
    s = list(sign_sites[cp])[0]
    K = sign_tot[cp]
    f = site_comp[s]/M_COMP
    p = 10**binom_log10_all(K, f)
    Kd = len(sign_docs[cp])
    pd = 10**binom_log10_all(Kd, fdoc_share[s])
    if p < 0.01:
        if Kd >= 2 and pd < 0.01:
            verdict = "BEYOND-SAMPLING (doc-level holds)"
        elif Kd == 1:
            verdict = "BEYOND-SAMPLING (token) / SINGLE DOC: no doc-level evidence"
        else:
            verdict = "BEYOND-SAMPLING (token) / doc-level weak"
        beyond.append(cp)
    else:
        verdict = "sampling-expected (NOT a signal)"
    w("  %-4s  %-15s %2d   %9.3g    %2d   %7.3g   %s" %
      (yname(cp), ssite(s), K, p, Kd, pd, verdict))
if beyond:
    w("")
    w("  Manual context for beyond-sampling signs (R524 §6 mirror):")
    for cp in beyond:
        for d in sorted(sign_docs[cp]):
            tws = [tk["tw"] for tk in TOK if tk["tid"] == d and cp in tk["cps"]]
            w("    %-4s %-12s %-22s tw=%s" % (yname(cp), d, doc_sup[d], tws))
w("")
w("2.4  SIGN ENRICHMENT / DEPLETION per major site (hypergeometric vs the")
w("     corpus bag, signs with K>=10; BH-FDR q<0.05 across all cells --")
w("     usage-frequency skew on a shared inventory, NOT absence elsewhere)")
w("")
test_signs = [cp for cp in ALL_SIGNS if sign_tot[cp] >= 10]
cells = []
for s in MAJORS:
    n = site_comp[s]
    for cp in test_signs:
        obs = site_signs[s].get(cp, 0)
        p = hyper_two_sided(obs, M_COMP, sign_tot[cp], n)
        cells.append(((s, cp), p))
qmap, sig = bh_fdr(cells)
for s in MAJORS:
    n = site_comp[s]
    hits = [(cp, qmap[(s, cp)]) for cp in test_signs if (s, cp) in sig]
    w("  %-15s (comp=%4d)  %d/%d cells significant after BH-FDR" %
      (ssite(s), n, len(hits), len(test_signs)))
    for cp, q in sorted(hits, key=lambda x: x[1]):
        obs = site_signs[s].get(cp, 0)
        e = hyper_exp(M_COMP, sign_tot[cp], n)
        tag = "ENRICHED" if obs > e else "DEPLETED"
        w("     %-8s %-4s obs=%-3d exp=%6.1f fold=%4.2f  q=%s" %
          (tag, yname(cp), obs, e, (obs/e if e else float('nan')), fmt_p(q)))
w("")
w("2.5  PER-SIGN GEOGRAPHY VERDICTS")
w("")
w("  sign  value       K  sites  top-site(share)   verdict")
w("  " + SUB[:74])
n_pan = n_under = n_restr = 0
for cp in ALL_SIGNS:
    ns = len(sign_sites[cp])
    top_s, top_k = sign_sites[cp].most_common(1)[0]
    if ns >= 2:
        verdict = "PAN-CRETAN (shared, %d sites)" % ns
        n_pan += 1
    elif cp in beyond:
        verdict = "SITE-RESTRICTED beyond sampling"
        n_restr += 1
    else:
        verdict = "single-site, sampling-expected: UNDERPOWERED"
        n_under += 1
    w("  %-4s  %-9s %3d  %5d  %-17s %s" %
      (yname(cp), VALNOTE.get(cp, "?"), sign_tot[cp], ns,
       "%s(%d/%d)" % (ssite(top_s), top_k, sign_tot[cp]), verdict))
w("")
w("  => %d/%d signs multi-site; %d single-site sampling-expected;" %
  (n_pan, len(ALL_SIGNS), n_under))
w("     %d beyond-sampling site-restricted (see clustering guard above)." % n_restr)
# HT-absence sampling check
w("")
w("  HT-absence check (multi-site signs with zero HT tokens): ")
for cp in ht_absent:
    p0 = hyper_pmf(0, M_COMP, sign_tot[cp], site_comp["Haghia Triada"])
    w("    %-4s K=%-3d  hypergeom P(absent at HT under sampling)=%.3f%s" %
      (yname(cp), sign_tot[cp], p0,
       "  <- unlikely" if p0 < 0.05 else "  (sampling-plausible)"))

# ---------------------------------------------------------------------------
# 2.6 expected repertoire given the site's QUANTITY-LINE count
# ---------------------------------------------------------------------------
w("")
w("2.6  REPERTOIRE EXPECTED FROM LEDGER VOLUME (sampling expectation given")
w("     each site's quantity-bearing line count; admin gate B; draw the")
w("     site's N lines from the corpus line pool %dx -- unstratified and" % NSIM)
w("     class-stratified (R526's composition lesson: control WHAT is booked)")
w("")
pool = LINES                      # all admin gate-B quantity lines (damage kept: sign identity survives)
pool_by_cls = defaultdict(list)
for ln in pool: pool_by_cls[ln["cls"]].append(ln)
rng_line = random.Random(SEED + 2)
site_lines = defaultdict(list)
for ln in pool: site_lines[ln["site"]].append(ln)
RATE_SITES = sorted(site_lines, key=lambda s: -len(site_lines[s]))
w("  site            qlines  obs-distinct   exp(sd) unstrat   exp(sd) class-strat")
w("  " + SUB[:76])
for s in RATE_SITES:
    Ls = site_lines[s]
    NA = len(Ls)
    obs_d = len(set().union(*[set(ln["frac"]) for ln in Ls])) if Ls else 0
    # unstratified
    sims_u = []
    for _ in range(NSIM):
        seen = set()
        for i in rng_line.sample(range(len(pool)), NA):
            seen.update(pool[i]["frac"])
        sims_u.append(len(seen))
    # class-stratified
    need = Counter(ln["cls"] for ln in Ls)
    sims_c = []
    for _ in range(NSIM):
        seen = set()
        for c, k in need.items():
            pl = pool_by_cls[c]
            for i in rng_line.sample(range(len(pl)), k):
                seen.update(pl[i]["frac"])
        sims_c.append(len(seen))
    mu_u, sd_u = mean(sims_u), pstdev(sims_u)
    mu_c, sd_c = mean(sims_c), pstdev(sims_c)
    zu = (obs_d-mu_u)/sd_u if sd_u else float("nan")
    zc = (obs_d-mu_c)/sd_c if sd_c else float("nan")
    w("  %-15s %6d %10d %12.1f(%.1f) z=%+5.2f %8.1f(%.1f) z=%+5.2f" %
      (ssite(s), NA, obs_d, mu_u, sd_u, zu, mu_c, sd_c, zc))
w("")
w("  Negative z = the site shows FEWER distinct fraction signs than its")
w("  ledger volume predicts; class stratification corrects for count-")
w("  commodity ledgers (head-counts take no fractions, R451/R431).")
w("  Reading: HT's deficit repeats §2.2 (the tail lives elsewhere); the")
w("  MA/PK/ARKH/TY deficits are RATE-driven (few or zero fraction lines,")
w("  see §3), not narrow per-line repertoires; KH/PH/ZA/KN/PE/GO sit in")
w("  band once composition is controlled.  Same clustering caveat as §2.2.")

# ===========================================================================
# EMIT 3 -- (c) RATE GEOGRAPHY (R526 banding mirror)
# ===========================================================================
w("")
w(BAR); w("3.  (c) RATE GEOGRAPHY -- fraction-bearing share of quantity lines per site"); w(BAR)
w("")
w("  Unit = quantity-bearing LINE (>=1 integer token or bare fraction) on an")
w("  admin gate-B record.  Stratification: (commodity class x magnitude band")
w("  of the line's largest integer; band '0' = bare-fraction lines, which")
w("  are fraction-bearing BY CONSTRUCTION and so contribute nothing to the")
w("  stratified statistic).  R526's cautionary tale (KH's raw 50% was")
w("  composition) is the reason for the stratification.  MAIN sample =")
w("  undamaged lines; sensitivities below.  %d permutations." % NPERM_RATE)
w("")
w("3.0  DESCRIPTIVE TABLE (all lines incl. damaged)")
w("")
w("  site            qlines  frac-lines  raw%   bare-frac  count-cls%  gateA-qlines")
w("  " + SUB[:76])
for s in RATE_SITES:
    Ls = site_lines[s]
    nf = sum(1 for ln in Ls if ln["frac"])
    bare = sum(1 for ln in Ls if ln["frac"] and not ln["ints"])
    cnt_cls = sum(1 for ln in Ls if ln["cls"] in COUNT_CLS)
    ga = sum(1 for ln in Ls if ln["gate_a"])
    w("  %-15s %6d %9d %7.1f%% %8d %9.1f%% %10d" %
      (ssite(s), len(Ls), nf, 100.0*nf/len(Ls), bare,
       100.0*cnt_cls/len(Ls), ga))
tot_f = sum(1 for ln in LINES if ln["frac"])
w("  " + SUB[:76])
w("  %-15s %6d %9d %7.1f%%" % ("TOTAL", len(LINES), tot_f, 100.0*tot_f/len(LINES)))
w("")
w("3.1  STRATIFIED PERMUTATION TEST per site (undamaged main sample; site")
w("     vs rest; strata = class x band; excess = obs - stratified")
w("     expectation, in lines and rate points; centred two-sided p)")
w("")
def site_rate_test(lines, site, key_fn, nperm, rng):
    packed = {}
    for ln in lines:
        k = key_fn(ln)
        e = packed.setdefault(k, [0, 0, 0, 0])
        v = 1 if ln["frac"] else 0
        e[0] += 1; e[1] += v
        if ln["site"] == site:
            e[2] += 1; e[3] += v
    NA = sum(e[2] for e in packed.values())
    obs = sum(e[3] for e in packed.values())
    if NA == 0: return None
    sims = []
    plist = [e for e in packed.values() if e[2] > 0 and 0 < e[1]]
    for _ in range(nperm):
        t = 0
        for e in plist:
            if e[1] == e[0]: t += e[2]
            else: t += hyper_x(rng, e[1], e[0], e[2])
        sims.append(t)
    mu, sd = mean(sims), pstdev(sims)
    dev = abs(obs - mu)
    pc = (1 + sum(1 for x in sims if abs(x - mu) >= dev - 1e-9)) / (nperm + 1)
    ple = (1 + sum(1 for x in sims if x <= obs)) / (nperm + 1)
    pge = (1 + sum(1 for x in sims if x >= obs)) / (nperm + 1)
    return dict(NA=NA, obs=obs, mu=mu, sd=sd, p=pc, ple=ple, pge=pge)

rng_rate = random.Random(SEED + 3)
w("  site               N   obs   raw%   exp(strat)  excess(pts)     p     flags")
w("  " + SUB[:76])
rate_res = {}
for s in RATE_SITES:
    NA = sum(1 for ln in LINES_UD if ln["site"] == s)
    if NA < 5:
        w("  %-15s %4d   -- pooled into TINY below --" % (ssite(s), NA))
        continue
    r = site_rate_test(LINES_UD, s, lambda ln: (ln["cls"], ln["band"]), NPERM_RATE, rng_rate)
    rate_res[s] = r
    flags = []
    if r["NA"] < 20: flags.append("UNDERPOWERED N<20")
    exc_pts = 100.0 * (r["obs"] - r["mu"]) / r["NA"]
    w("  %-15s %4d %5d %6.1f%% %7.1f(%.1f) %+9.1f %9s  %s" %
      (ssite(s), r["NA"], r["obs"], 100.0*r["obs"]/r["NA"], r["mu"], r["sd"],
       exc_pts, fmt_p(r["p"]), " ".join(flags)))
# tiny pooled
tiny_sites = [s for s in RATE_SITES if sum(1 for ln in LINES_UD if ln["site"] == s) < 5]
if tiny_sites:
    for ln in LINES_UD:
        ln["_tiny"] = ln["site"] in tiny_sites
    packedlines = [dict(ln, site=("TINY" if ln["_tiny"] else ln["site"])) for ln in LINES_UD]
    r = site_rate_test(packedlines, "TINY", lambda ln: (ln["cls"], ln["band"]), NPERM_RATE, rng_rate)
    if r:
        exc_pts = 100.0 * (r["obs"] - r["mu"]) / r["NA"]
        w("  %-15s %4d %5d %6.1f%% %7.1f(%.1f) %+9.1f %9s  UNDERPOWERED (pooled: %s)" %
          ("TINY(pooled)", r["NA"], r["obs"], 100.0*r["obs"]/r["NA"], r["mu"], r["sd"],
           exc_pts, fmt_p(r["p"]), ",".join(ssite(x) for x in tiny_sites)))
w("")
# zero-fraction sites special note
for s in RATE_SITES:
    r = rate_res.get(s)
    if r and r["obs"] == 0:
        w("  ZERO-CELL %s: P(frac-lines <= 0 | stratified null) = %s  (expected %.1f)" %
          (ssite(s), fmt_p(r["ple"]), r["mu"]))
w("")
w("  GUARDS.  (i) Multiple comparisons: ~%d sites tested; a Bonferroni-" % len(rate_res))
w("  style strong-claim bar is ~p<0.005, so the TY/PE excesses (p~0.01)")
w("  are SUGGESTIVE only.  (ii) Doc clustering: lines within a document")
w("  are not independent.  Fraction lines per site sit on this many docs:")
fdoc_conc = []
for s in RATE_SITES:
    fl = [ln for ln in LINES_UD if ln["site"] == s and ln["frac"]]
    if fl:
        fdoc_conc.append("%s %d lines/%d docs" % (ssite(s), len(fl), len({ln["tid"] for ln in fl})))
w("    " + ";  ".join(fdoc_conc))
w("  TY's whole excess rides on ONE tablet (TY3a) and PE's on two (PE1,")
w("  PE2) -- read both as single-archive habits, not site-level rates.")
w("  Malia: note that MA's only fraction-block codepoint corpus-wide is")
w("  the NON-metrological MAZb15 sign-sequence (§1.3).")
w("")
w("3.2  SENSITIVITIES (same test, key sites; excess pts | centred p)")
w("")
rng_sens = random.Random(SEED + 4)
sens_sites = [s for s in RATE_SITES if sum(1 for ln in LINES_UD if ln["site"] == s) >= 10]
def sens_row(label, lines, key_fn):
    parts = []
    for s in sens_sites:
        if not any(ln["site"] == s for ln in lines):
            parts.append("%s: --" % ssite(s)); continue
        r = site_rate_test(lines, s, key_fn, 4000, rng_sens)
        if r is None or r["NA"] == 0:
            parts.append("%s: --" % ssite(s)); continue
        exc = 100.0*(r["obs"]-r["mu"])/r["NA"]
        parts.append("%s %+.1f|%s" % (ssite(s), exc, fmt_p(r["p"])))
    w("  %-26s %s" % (label, "  ".join(parts)))
sens_row("band-only strata (undmg):", LINES_UD, lambda ln: ln["band"])
sens_row("damaged-inclusive:", LINES, lambda ln: (ln["cls"], ln["band"]))
entry_only = [ln for ln in LINES_UD if not ln["hasop"]]
sens_row("ENTRY-only (no operator):", entry_only, lambda ln: (ln["cls"], ln["band"]))
gate_a_lines = [ln for ln in LINES_UD if ln["gate_a"]]
sens_row("gate A (ZA drops out):", gate_a_lines, lambda ln: (ln["cls"], ln["band"]))
w("")
w("  (4000 perms in sensitivities; main table %d.)" % NPERM_RATE)

# ===========================================================================
# EMIT 4 -- (d) SYSTEM ATTESTATION
# ===========================================================================
w("")
w(BAR); w("4.  (d) SYSTEM ATTESTATION -- the binary spine {1/2,1/4,1/8} and compounds"); w(BAR)
w("")
w("  R521: the corpus-secure SYSTEM is the binary-halving spine J=1/2 ->")
w("  E=1/4 -> F=1/8 plus the /20 refinement L2=3/20, joined additively")
w("  (three priced ligatures).  'System in use' at a site = spine signs")
w("  CO-OCCUR within one document (the halving series deployed together),")
w("  or a priced additive ligature is attested.  'Sign known, system")
w("  unattested' = spine signs appear only in isolation.")
w("")
w("4.1  SPINE CO-USE per site (document = corpus record/side, as in prior")
w("     rounds), with a token-deal null: %d reps; per rep the corpus bag" % NSIM)
w("     of %d component tokens is redealt to the %d fraction-bearing docs" % (M_COMP, len(doc_signs)))
w("     at their real sizes; cell = docs with >=2 DISTINCT spine signs.")
w("")
# observed
site_docs_list = defaultdict(list)
for d, st in doc_site.items():
    site_docs_list[st].append(d)
obs_pair = {}; obs_s1 = {}; obs_s3 = {}
for st, ds in site_docs_list.items():
    obs_pair[st] = sum(1 for d in ds if len(doc_signs[d] & SPINE_SET) >= 2)
    obs_s1[st] = sum(1 for d in ds if len(doc_signs[d] & SPINE_SET) >= 1)
    obs_s3[st] = sum(1 for d in ds if len(doc_signs[d] & SPINE_SET) == 3)
# deal null
rng_deal = random.Random(SEED + 5)
doc_order = sorted(doc_signs)          # fixed order
doc_k = [doc_comp[d] for d in doc_order]
doc_st = [doc_site[d] for d in doc_order]
deal_sims = defaultdict(list)
bag = list(BAG)
for _ in range(NSIM):
    rng_deal.shuffle(bag)
    pos = 0
    cnt = Counter()
    for i, kd in enumerate(doc_k):
        seen = set(bag[pos:pos+kd]); pos += kd
        if len(seen & SPINE_SET) >= 2:
            cnt[doc_st[i]] += 1
    for st in site_docs_list:
        deal_sims[st].append(cnt.get(st, 0))
w("  site            fdocs  spine>=1  PAIR(>=2)  triple   exp-pair(sd)    p(two-sided)")
w("  " + SUB[:78])
deal_p = {}
for s in SITES_F:
    sims = deal_sims[s]
    mu, sd = mean(sims), pstdev(sims)
    obs = obs_pair[s]
    ple = (1 + sum(1 for x in sims if x <= obs)) / (NSIM + 1)
    pge = (1 + sum(1 for x in sims if x >= obs)) / (NSIM + 1)
    p2 = min(1.0, 2*min(ple, pge))
    deal_p[s] = p2
    w("  %-15s %5d %8d %9d %7d %10.1f(%.1f) %12s" %
      (ssite(s), len(site_docs_list[s]), obs_s1[s], obs, obs_s3[s], mu, sd, fmt_p(p2)))
w("")
w("  NULL-BIAS CAVEAT: the deal null breaks within-document sign REPETITION")
w("  (real ledgers repeat J=1/2 row after row), which inflates expected")
w("  distinct-sign mixing -- expected pair counts are biased HIGH and every")
w("  observed deficit (HT 16 vs 20.7, KH 6 vs 10.1, PH 0 vs 2.7) is an")
w("  UPPER bound on surprise; none is significant anyway (all p>=0.07).")
w("  The POSITIVE result needs no null: spine co-use is OBSERVED at six")
w("  sites, and Phaistos' 0/16 is the only major-site absence (suggestive")
w("  at best; PH's fraction docs are small -- Lames/labels/roundels).")
w("")
w("  Non-HT documents with spine CO-USE (verbatim):")
for d in sorted(doc_signs):
    if doc_site[d] != "Haghia Triada" and len(doc_signs[d] & SPINE_SET) >= 2:
        w("    %-12s %-6s %-24s signs={%s}" %
          (d, ssite(doc_site[d]), doc_sup[d],
           ",".join(sorted(yname(c) for c in doc_signs[d]))))
w("")
w("4.2  LIGATURES / COMPOUND FRACTIONS by site")
w("")
def combo_kind(cps):
    if len(set(cps)) == 1: return "doubling"
    if tuple(sorted(cps)) in PRICED: return "PRICED"
    return "hetero"
site_combo = defaultdict(Counter)
combo_sites = defaultdict(Counter)
combo_docs = defaultdict(set)
for tk in multi_tok:
    kind = combo_kind(tk["cps"])
    site_combo[tk["site"]][kind] += 1
    key = tuple(sorted(tk["cps"]))
    combo_sites[key][tk["site"]] += 1
    combo_docs[key].add(tk["tid"])
w("  site            multi-tok  doubling  hetero  PRICED")
w("  " + SUB[:56])
for s in SITES_F:
    sc = site_combo.get(s)
    if not sc: continue
    w("  %-15s %8d %9d %7d %7d" %
      (ssite(s), sum(sc.values()), sc.get("doubling", 0),
       sc.get("hetero", 0), sc.get("PRICED", 0)))
w("")
w("  PRICED additive ligatures (R521's whole additive evidence base) by site:")
for key, label in PRICED.items():
    sc = combo_sites.get(tuple(sorted(key)), Counter())
    if not sc:
        w("    %-18s unattested" % label); continue
    w("    %-18s %s" % (label,
      "  ".join("%s x%d" % (ssite(st), c) for st, c in sc.most_common())))
w("")
w("  Repeated compounds (n>=2) and their geography:")
for key, sc in sorted(combo_sites.items(), key=lambda kv: -sum(kv[1].values())):
    n = sum(sc.values())
    if n < 2: continue
    nm = "+".join(yname(c) for c in key)
    kind = combo_kind(list(key))
    extra = ""
    if len(sc) == 1:
        st = list(sc)[0]
        f = site_comp[st]/M_COMP
        p_tok = 10**binom_log10_all(n, f)
        kd = len(combo_docs[key])
        p_doc = 10**binom_log10_all(kd, fdoc_share[st])
        extra = "  single-site: f^K=%.3g (docs=%d, doc-level %.3g)%s" % (
            p_tok, kd, p_doc,
            "  <- BEYOND-SAMPLING" if p_tok < 0.01 else "")
    w("    %-14s n=%-2d %-9s %s%s" %
      (nm, n, kind, "  ".join("%s x%d" % (ssite(st), c) for st, c in sc.most_common()), extra))
w("")
# doubling geography test
n_multi = len(multi_tok)
n_dbl = sum(1 for tk in multi_tok if combo_kind(tk["cps"]) == "doubling")
phza = [tk for tk in multi_tok if tk["site"] in ("Phaistos", "Zakros", "Kea")]
k_dbl_phza = sum(1 for tk in phza if combo_kind(tk["cps"]) == "doubling")
p_dbl = hyper_two_sided(k_dbl_phza, n_multi, n_dbl, len(phza))
w("  COMPOUND-PRACTICE GEOGRAPHY: of %d multi-sign tokens corpus-wide, %d are" % (n_multi, n_dbl))
w("  homogeneous DOUBLINGS (multiplicity notation, not fraction addition --")
w("  R521 §5).  PH+ZA(+KEA) hold %d multi-sign tokens of which %d are" % (len(phza), k_dbl_phza))
w("  doublings; hypergeometric two-sided p = %s." % fmt_p(p_dbl))
w("  (Doc-clustering caveat: ZA8/ZA18a and the PH13 series carry several")
w("  each; and D+D 'double mina' is a GRA-tied weight label, so part of")
w("  this is commodity composition.  Read as a PRACTICE LEAN, not a wall:")
w("  additive heterogeneous ligatures cluster at HT+KH, doublings at PH+ZA.)")
w("")
w("4.3  PER-SITE SYSTEM-ATTESTATION TIERS")
w("")
w("  T1+ = PRICED additive ligature attested;  T1 = spine co-use within a")
w("  document;  T2 = fraction signs present, spine system unattested;")
w("  T3 = quantity lines but NO fraction signs at all.  (fdocs<5 or")
w("  qlines<20 => UNDERPOWERED tier call.)")
w("")
priced_sites = set()
for key in PRICED:
    for st in combo_sites.get(tuple(sorted(key)), {}):
        priced_sites.add(st)
all_rate_sites = sorted(set(SITES_F) | set(RATE_SITES),
                        key=lambda s: -(site_comp.get(s, 0)*1000 + len(site_lines.get(s, []))))
w("  site            tier  basis")
w("  " + SUB[:74])
tier_of = {}
for s in all_rate_sites:
    fd = len(site_docs_list.get(s, []))
    ql = len(site_lines.get(s, []))
    if s in priced_sites:
        t = "T1+"; basis = "priced ligature(s); pair-docs=%d/%d" % (obs_pair.get(s, 0), fd)
    elif obs_pair.get(s, 0) >= 1:
        t = "T1"; basis = "spine co-use in %d/%d fraction docs" % (obs_pair[s], fd)
    elif fd >= 1:
        t = "T2"; basis = "%d fraction docs, 0 spine pairs (deal-null exp %.1f)" % (
            fd, mean(deal_sims[s]) if deal_sims.get(s) else 0.0)
    else:
        t = "T3"; basis = "0 fraction signs on %d quantity lines" % ql
    up = (fd < 5) if fd >= 1 else (ql < 20)
    tier_of[s] = t
    w("  %-15s %-4s  %s%s" % (ssite(s), t, basis, "   [UNDERPOWERED]" if up else ""))
w("")
t1_sites = [s for s, t in tier_of.items() if t in ("T1+", "T1")]
w("  => system (spine co-use / priced ligature) attested at %d sites: %s" %
  (len(t1_sites), ", ".join(ssite(s) for s in sorted(t1_sites, key=lambda x: -site_comp.get(x, 0)))))
w("")
w("  GRANULARITY NOTES.  (i) The FULL 3-rung triple {1/2,1/4,1/8} within")
w("  one document: HT (%d docs) + Petras (PE2) only.  (ii) Khania's co-use" % obs_s3.get("Haghia Triada", 0))
w("  is the {1/2,1/4} spine head + the /20 refinement (L2 enriched 2.2x,")
w("  §2.4): F=1/8 is UNATTESTED at KH beyond sampling (§2.1/§2.4) -- the")
w("  1/8 rung is the system's least-travelled part.  (iii) The priced-")
w("  ligature corpus is 8 tokens on HT(7)+KH(1); 3/8 and 5/8 are HT-only,")
w("  13/20 is HT+KH.  Tier calls at PE/TY/GO ride on 1-4 documents.")

# ===========================================================================
# EMIT 5 -- (e) CHANCERY CROSS-TAB
# ===========================================================================
w("")
w(BAR); w("5.  (e) METROLOGY vs CHANCERY -- are fractions separable from the operators?"); w(BAR)
w("")
w("  Operators (R529 exact tokens, subscripts normalised): KU-RO, KI-RO,")
w("  PO-TO-KU-RO, SA-RA2, A-DU.  R529: KI-RO/PO-TO-KU-RO/SA-RA2 are 100%")
w("  HT; KU-RO has 2 non-HT docs; A-DU 3.  Question: do fraction-USING")
w("  documents outside HT carry operators at all?")
w("")
frac_docs_admin = [d for d in doc_signs if doc_admin_b.get(d)]
w("  site            frac-docs(admin-B)  w/ ANY operator  w/ KU-RO  operator-less")
w("  " + SUB[:76])
for s in SITES_F:
    ds = [d for d in frac_docs_admin if doc_site[d] == s]
    if not ds: continue
    wop = [d for d in ds if ops_by_doc.get(d)]
    wkuro = [d for d in ds if "KU-RO" in ops_by_doc.get(d, set())]
    w("  %-15s %12d %16d %10d %12d" %
      (ssite(s), len(ds), len(wop), len(wkuro), len(ds)-len(wop)))
w("")
w("  (admin-B fraction docs = %d of the %d fraction docs corpus-wide; the" %
  (len(frac_docs_admin), len(doc_signs)))
w("   rest sit on non-admin supports: HT graffito/stone object, PH/PYR")
w("   Lames, PE stone object, PK clay vessel, SAM nodule -- §1.2.)")
w("")
nonht_admin = [d for d in frac_docs_admin if doc_site[d] != "Haghia Triada"]
nonht_wop = [d for d in nonht_admin if ops_by_doc.get(d)]
w("  Non-HT fraction-using admin docs carrying an operator (verbatim):")
for d in sorted(nonht_wop):
    w("    %-10s %-6s ops=%s  signs={%s}" %
      (d, ssite(doc_site[d]), sorted(ops_by_doc[d]),
       ",".join(sorted(yname(c) for c in doc_signs[d]))))
w("")
# tablet-level merge for cross-face cases (ZA15a frac / ZA15b KU-RO)
def tab_id(d):
    m = re.match(r"^(.*\d)[ab]$", d)
    return m.group(1) if m else d
tab_frac = defaultdict(set); tab_ops = defaultdict(set); tab_site = {}
for d in doc_signs:
    tab_frac[tab_id(d)].update(doc_signs[d]); tab_site[tab_id(d)] = doc_site[d]
for d, os_ in ops_by_doc.items():
    tab_ops[tab_id(d)].update(os_)
    tab_site.setdefault(tab_id(d), doc_site.get(d, "?"))
nonht_tab_cross = [t for t in tab_frac
                   if tab_site.get(t) != "Haghia Triada" and tab_ops.get(t)]
w("  Tablet-level merge (faces a/b joined): non-HT physical tablets with")
w("  BOTH fractions and an operator: %d" % len(nonht_tab_cross))
for t in sorted(nonht_tab_cross):
    w("    %-10s %-6s ops=%s" % (t, ssite(tab_site[t]), sorted(tab_ops[t])))
w("")
ht_frac = [d for d in frac_docs_admin if doc_site[d] == "Haghia Triada"]
ht_wop = [d for d in ht_frac if ops_by_doc.get(d)]
w("  SEPARABILITY:")
w("    non-HT: %d/%d fraction-using admin docs carry NO operator (%.0f%%)." %
  (len(nonht_admin)-len(nonht_wop), len(nonht_admin),
   100.0*(len(nonht_admin)-len(nonht_wop))/len(nonht_admin) if nonht_admin else float("nan")))
w("    HT    : %d/%d fraction docs carry an operator (%.0f%%) -- even in the" %
  (len(ht_wop), len(ht_frac), 100.0*len(ht_wop)/len(ht_frac) if ht_frac else float("nan")))
w("    chancery's own house, fractions live mostly on operator-less entry")
w("    lines.  Fractions WITHOUT KU-RO are the norm everywhere outside HT")
w("    (%d of %d non-HT fraction docs have KU-RO on the same record; %d on" %
  (sum(1 for d in nonht_admin if "KU-RO" in ops_by_doc.get(d, set())), len(nonht_admin),
   sum(1 for t in nonht_tab_cross if "KU-RO" in tab_ops[t])))
w("    the same physical tablet) => metrological practice TRAVELS")
w("    INDEPENDENTLY of the chancery layer.")

# ===========================================================================
# EMIT 6 -- (f) VERDICT
# ===========================================================================
w("")
w(BAR); w("6.  (f) VERDICT"); w(BAR)
w("")
kh_r = rate_res.get("Khania")
ma_r = rate_res.get("Malia")
pk_r = rate_res.get("Palaikastro")
w("  SIGN LEVEL (R524 mirror): %d/%d signs are multi-site, and the spine" %
  (n_pan, len(ALL_SIGNS)))
w("  head {J=1/2, E=1/4} is present at every major site.  But the tail is")
w("  MORE regionally textured than the syllabary's (0/59 restricted, R524):")
w("  %d signs beat the token-level f^K null (W=KH-only across 5 docs is" % n_restr)
w("  solid; Y=PH rests on 2 docs; L3=KN on ONE doc -- no doc-level")
w("  evidence), and core-sign absences beat sampling at KH (F=1/8, H) and")
w("  PH (D, B).  Rarefaction (§2.2): PH/ZA in band; HT and KH BELOW band --")
w("  HT itself lacks %d of the %d signs (L absent beyond sampling, P=0.001)." %
  (len(ht_absent), len(ALL_SIGNS)))
w("  The texture is POLYCENTRIC, orthogonal to HT-vs-rest: no site, least")
w("  of all HT, owns the full inventory.")
w("")
w("  SYSTEM LEVEL: the binary spine co-occurs within single documents at")
w("  %d sites (%s); the full" %
  (len(t1_sites), ", ".join(ssite(s) for s in sorted(t1_sites, key=lambda x: -site_comp.get(x, 0)))))
w("  3-rung triple at HT + Petras (PE2); a PRICED additive ligature (13/20")
w("  = 1/2+3/20) is attested at Khania (KH91) as well as HT.  Compound")
w("  practice has a geography (additive ligatures HT+KH; doublings lean")
w("  PH+ZA, hypergeom p=%s; K+L2 is KH-only at token level) -- local" % fmt_p(p_dbl))
w("  HABITS on one system, not local systems.  Caveats: priced-ligature")
w("  corpus = 8 tokens; KH lacks the 1/8 rung; PE/TY/GO calls ride on 1-4")
w("  docs; PH (0/16 docs, deal-p=%s vs a high-biased null) is the one" % fmt_p(deal_p.get("Phaistos", float("nan"))))
w("  major site with signs but no observed co-use.")
w("")
if kh_r:
    w("  RATE LEVEL: raw fraction shares differ wildly (KH %.0f%% vs HT %.0f%%" %
      (100.0*kh_r["obs"]/kh_r["NA"],
       100.0*rate_res["Haghia Triada"]["obs"]/rate_res["Haghia Triada"]["NA"]))
    w("  of quantity lines) but after class x band stratification KH's excess")
    w("  is %+.1f pts (p=%s) -- R526's composition lesson generalises to" %
      (100.0*(kh_r["obs"]-kh_r["mu"])/kh_r["NA"], fmt_p(kh_r["p"])))
    w("  the line level and to all sites with N>=20 except two suggestive")
    w("  single-archive excesses (TY3a; PE1/PE2 -- p~0.01, under a ~0.005")
    w("  multiple-comparison bar).")
if ma_r:
    w("  Malia's ZERO fractions on %d undamaged quantity lines: stratified" % ma_r["NA"])
    w("  P(<=0)=%s (expected %.1f) -- %s." %
      (fmt_p(ma_r["ple"]), ma_r["mu"],
       "a real local avoidance beyond composition" if ma_r["ple"] < 0.05
       else "compatible with composition (hide/count ledgers) + small N"))
if pk_r:
    w("  Palaikastro 0/%d: stratified P(<=0)=%s (expected %.1f) -- %s." %
      (pk_r["NA"], fmt_p(pk_r["ple"]), pk_r["mu"],
       "beyond composition" if pk_r["ple"] < 0.05 else "underpowered/composition"))
w("")
w("  CHANCERY SEPARABILITY: %.0f%% of non-HT fraction-using admin docs have" %
  (100.0*(len(nonht_admin)-len(nonht_wop))/len(nonht_admin) if nonht_admin else float("nan")))
w("  no operator token at all -- the fraction system runs at full strength")
w("  precisely where KU-RO/KI-RO/SA-RA2 do not exist (Khania above all).")
w("")
w(BAR); w("BOTTOM LINE"); w(BAR)
w("")
w("VERDICT: PAN-CRETAN -- metrology sides with the syllabary, not the")
w("chancery.  Fraction signs appear at %d sites (two off-Crete: Kea," % len(SITES_F))
w("Samothrace); HT holds only %.0f%% of sign tokens (below its 53.6%% of" % (100*f_ht))
w("syllabogram tokens, R524); the spine head {1/2, 1/4} is present at every")
w("major site; and the SYSTEM -- not just the signs -- is attested beyond")
w("HT: spine signs are co-deployed within single documents at Khania,")
w("Zakros, Petras (the full 1/2+1/4+1/8 triple, PE2), Gournia (1/4+1/8),")
w("Tylissos, and one of R521's three priced additive ligatures (13/20) sits")
w("on KH91.  Fractions are also everywhere DECOUPLED from the operators:")
w("%.0f%% of non-HT fraction-using admin docs carry no operator token, so" %
  (100.0*(len(nonht_admin)-len(nonht_wop))/len(nonht_admin) if nonht_admin else float("nan")))
w("metrological practice travelled with the script and the entry template,")
w("not with the HT chancery that merely consumed it (KI-RO/PO-TO-KU-RO/")
w("SA-RA2: 0 non-HT docs, R529).  The serious two-tier candidate (signs")
w("pan-Cretan / SYSTEM HT-bound) is therefore REJECTED in its strong form.")
w("BUT the geography is not the syllabary's near-uniform sharing either:")
w("the texture that exists is POLYCENTRIC rather than HT-centric.  HT")
w("itself lacks 5 of the 18 signs (L beyond sampling, P=0.001) and sits")
w("BELOW its rarefaction band; Khania lacks the 1/8 rung (F absent beyond")
w("sampling) while being 3/20-heavy (L2 2.2x) and W-exclusive (5 docs,")
w("beyond f^K -- the one solid restricted sign vs the syllabary's 0/59);")
w("Phaistos shows signs but no spine co-use (0/16 docs) and, with Zakros,")
w("leans on doublings where HT+KH ligate additively (p~1e-4, composition-")
if kh_r:
    w("caveated).  Rates: raw fraction shares (KH %.0f%% vs HT %.0f%%) collapse" %
      (100.0*kh_r["obs"]/kh_r["NA"],
       100.0*rate_res["Haghia Triada"]["obs"]/rate_res["Haghia Triada"]["NA"]))
    w("under class x band stratification (KH excess %+.1f pts, p=%.2f -- R526's" %
      (100.0*(kh_r["obs"]-kh_r["mu"])/kh_r["NA"], kh_r["p"]))
w("composition lesson at line level); Malia's zero is composition+power")
w("(P(0)=%.2f), TY/PE excesses are single-archive and sub-bar.  Power:" %
  (ma_r["ple"] if ma_r else float("nan")))
w("non-HT evidence is thin everywhere (4 majors carry %.0f%% of sign tokens;" %
  (100.0*sum(site_comp[s] for s in MAJORS)/M_COMP))
w("minor-site tiers ride on 1-4 docs) -- the pan-Cretan verdict is firm at")
w("sign and co-use level, UNDERPOWERED for the full additive ligature")
w("apparatus (8 priced tokens, HT+KH only).  Descriptive throughout; no")
w("phonetic or affiliation claim.")
w("")
w(BAR); w("END OF R541 RESULTS"); w(BAR)

text = "\n".join(_L) + "\n"
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("WROTE", OUT)
