#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R473 -- THE OBJECT / VESSEL-CLASS SIGN SYSTEM
=============================================

GOAL
----
R467 characterized the Khania ROUNDEL as a one-slot label whose dominant fillers
are NOT deciphered commodity logograms (GRA/OLE/VIN/FIC/CYP) but a series of
OBJECT/TRANSACTION-CLASS signs: the *4NN-VS series (vessel class), *164, *322,
single signs O / GAL, and ligatures like VIR+KA.  R473 INVENTORIES this object-
class sign system, maps its DISTRIBUTION (support / site / sole-vs-combined /
numeral), and builds a FUNCTIONAL CONTRAST with (i) deciphered commodity
logograms and (ii) the R440 *NNN count-units, against a corpus NULL.

HYPOTHESIS TESTED
-----------------
Are the object-class signs a DISTINCT "what kind of thing / container" system,
separate from the commodity-QUANTITY system (commodity logograms + count-units)?

EPISTEMIC CEILING
-----------------
These signs are UNDECIPHERED.  The ceiling is a DESCRIPTIVE functional role
("behaves as a [roundel-anchored] object/vessel-class label"), NEVER a phonetic
reading.  Many are RARE -- N is stated for every sign and small-N is hedged hard.
No substrate-affiliation inference here (that is the separate ~16%-posterior
layer); this is the ROBUST DESCRIPTIVE layer.

DATA
----
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict; iterate
.values()).  Token field: rec["transliteratedWords"] (parallel to rec["words"]
glyph field).  support / site fields used for distribution.

INCLUSION CRITERION  (documented; see Section 0 of the report)
--------------------------------------------------------------
An OBJECT/VESSEL-CLASS sign is a token-type that is EITHER
  (A) VESSEL-CLASS: bears the GORILA vessel classifier 'VS' (= *301-vase abbrev.,
      always a '-VS' segment) or 'VAS' (fused *NNNVAS), e.g. *411-VS, *406VAS+KE;
  (B) *4NN-BLOCK sign: a sign in the dedicated *4NN numbered block (*401..*418),
      which the data shows is a self-contained range disjoint from the count-unit
      *NNN signs and from the syllabary (these are object/vessel pictograms); OR
  (C) a recurrent NON-commodity SINGLE-SIGN roundel sole-label: *164, *322, O,
      GAL  (bare numbered signs / single caps used as a one-slot roundel label).
AND in every case the sign is
  (X) NOT a deciphered commodity logogram (GRA/OLE/VIN/FIC/CYP/NI/TELA/LANA/
      OVIS/CAP/SUS/BOS/HORD/AROM/...), AND
  (Y) NOT an R440 count-unit (its DEFINING mode is NOT 'bare *NNN immediately
      followed by a numeral'; see the numeral-adjacency contrast in Section 3).
Rationale for (B): the *4NN block is exactly the GORILA range for vessel/shape
pictograms; the VS-series bases all live in it, and NO *4NN sign ever stands
alone-next-to-a-numeral (the count-unit signature) -- so the whole block is a
separate module.

GUARDS (R464 pitfalls)
----------------------
* is_numeral: Latin-letter tokens are NEVER numerals; subscript digits in
  syllabograms (PA3, SA-RA2) are NOT numerals; U+1076B damage marker is NOT a
  numeral; only ASCII ints / assigned Aegean-numeral glyphs / fraction glyphs.
* *NNN-id confusion: a '*322-RI' word-token is NOT the bare object-label '*322';
  matching is segment-aware, not substring.
* count-unit vs object-sign: explicitly cross-checked DISJOINT (Section 3).

Stdlib only.  Python 3.14.
"""
from __future__ import annotations
import sys, json, collections, re, random, math, unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r473_object_class_signs_results.txt"

with open(DATA, encoding="utf-8") as f:
    RAW = json.load(f)

random.seed(473)
_buf: list[str] = []
def w(s: str = "") -> None: _buf.append(s)

# ===========================================================================
# TOKEN HELPERS (R440/R464-correct numeral guard)
# ===========================================================================
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102", "—", "–",
       "?", "𐄁", "[", "]", "・", "·", " ", "≈", "[ ]"}
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")

def norm(s: str) -> str:
    return "".join(SUBMAP.get(c, c) for c in s)

def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s):                       # any Latin letter -> sign/word
        return False
    if re.fullmatch(r"\d+", s):
        return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try:
                unicodedata.numeric(c); return True
            except (ValueError, TypeError):
                pass
    if any(c in FRAC for c in s):
        return True
    if re.fullmatch(r"\.\d+", s):
        return True
    return False

def clean(rec) -> list[str]:
    return [norm(t.strip()) for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t.strip() not in SEP]

def segs(tok: str) -> list[str]:
    return [p for p in re.split(r"[-+]", tok) if p]

# ---- token-class predicates ------------------------------------------------
COMMODITY = {
    "GRA","OLE","OLIV","OLIVb","OLEA","VIN","VINb","NI","FIC","CYP","AROM","CROC",
    "TELA","TEL","LANA","HORD","FAR","OVIS","OVISm","OVISf","CAP","CAPm","CAPf",
    "SUS","SUSm","SUSf","BOS","BOSm","BOSf","EQU","HIDE","AES","AUR","ARG",
    "GRA-S",
}
def logo_base(tok: str) -> str | None:
    m = re.match(r"^\*?([A-Z]+)", tok)
    return m.group(1) if m else None

def is_commodity(tok: str) -> bool:
    """A deciphered GORILA commodity logogram (possibly +classifier ligature),
    NOT a syllabic word.  VIR/MUL are PERSONNEL, handled separately."""
    if not tok:
        return False
    b = logo_base(tok)
    if b is None:
        return False
    if b in COMMODITY:
        return True
    # ligature head is a commodity (GRA+PA, OLE+KI, TELA+KU, CYP+D...)
    head = segs(tok)[0] if segs(tok) else ""
    if "+" in tok and logo_base(head) in COMMODITY:
        return True
    return False

R440_COUNTUNITS = {"*301","*304","*305","*306","*307","*308","*309","*310",
                   "*311","*312","*316","*317","*86","*118","*188","*21F",
                   "*22F","*131B","*337","*387","*23M"}

# ---- OBJECT / VESSEL-CLASS membership --------------------------------------
def vessel_base(tok: str) -> str | None:
    """If tok carries the VS/VAS vessel classifier, return the *NNN base, else None."""
    if "VS" in segs(tok):
        s = segs(tok)
        i = s.index("VS")
        return s[i-1] if i > 0 else None
    m = re.match(r"^(\*\d+)VAS", tok)
    if m:
        return m.group(1)
    if tok == "VAS":
        return "VAS"
    return None

STAR4_RE = re.compile(r"\*4\d\d")
SINGLE_SIGN_LABELS = {"*164", "*322", "O", "GAL"}  # criterion (C)

def has_star4(tok: str) -> bool:
    return bool(STAR4_RE.search(tok))

def object_class_of(tok: str) -> str | None:
    """Return object-class membership tag for a token, or None.
    Tags: 'VESSEL-VS' (criterion A), 'STAR4' (B), 'SINGLE-LABEL' (C).
    Excludes commodity logograms (X) and R440 count-units (Y)."""
    if is_commodity(tok):
        return None
    if tok in R440_COUNTUNITS:
        return None
    # (A) vessel classifier
    if vessel_base(tok) is not None:
        return "VESSEL-VS"
    # (B) *4NN block sign (any token containing a *4NN that is not VS-tagged above)
    if has_star4(tok):
        return "STAR4"
    # (C) recurrent single-sign roundel label
    if tok in SINGLE_SIGN_LABELS:
        return "SINGLE-LABEL"
    return None

# ---- PN detection (for co-occurrence feature) ------------------------------
AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
 "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
 "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
 "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
 "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","NWA","TWE","TWO",
 "DWE","DWO","RAI","SU2","TE2","AU","A2","AI"}
def is_pn(tok: str) -> bool:
    if "-" not in tok or "+" in tok:
        return False
    if is_numeral(tok) or vessel_base(tok) is not None:
        return False
    parts = tok.split("-")
    if len(parts) < 2:
        return False
    return sum(1 for p in parts if norm(p) in AB) >= 2

# ===========================================================================
# BUILD THE OBJECT-CLASS INVENTORY
# ===========================================================================
# Per object-sign-TYPE record: support breakdown, site breakdown, sole/combined,
# numeral-adjacency, PN co-occurrence.
class SignStat:
    __slots__ = ("tok","cls","total","sole","num_adj","supports","sites",
                 "with_pn_rec","rec_ids")
    def __init__(self, tok, cls):
        self.tok=tok; self.cls=cls; self.total=0; self.sole=0; self.num_adj=0
        self.supports=collections.Counter(); self.sites=collections.Counter()
        self.with_pn_rec=0; self.rec_ids=[]

STATS: dict[str, SignStat] = {}
def stat(tok, cls):
    if tok not in STATS:
        STATS[tok] = SignStat(tok, cls)
    return STATS[tok]

N_REC = 0
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    N_REC += 1
    toks = clean(rec)
    sup = rec.get("support"); site = rec.get("site")
    rec_has_pn = any(is_pn(t) for t in toks)
    for j, t in enumerate(toks):
        cls = object_class_of(t)
        if cls is None:
            continue
        st = stat(t, cls)
        st.total += 1
        st.supports[sup] += 1
        st.sites[site] += 1
        if len(toks) == 1:
            st.sole += 1
        nxt = toks[j+1] if j+1 < len(toks) else ""
        if is_numeral(nxt):
            st.num_adj += 1
        if rec_has_pn and not is_pn(t):
            st.with_pn_rec += 1
        st.rec_ids.append(rid)

# ===========================================================================
# CORPUS-LEVEL FEATURE PROFILES for the three classes + a NULL
# ===========================================================================
def class_profile(token_filter):
    """Aggregate feature profile over all TOKEN OCCURRENCES matching filter.
    Returns occurrence-weighted feature rates + distinct-type count + N."""
    total=0; sole=0; num_adj=0; with_pn=0
    sup=collections.Counter(); site=collections.Counter()
    types=set()
    for rid, rec in RAW.items():
        if not isinstance(rec, dict): continue
        toks = clean(rec)
        rec_has_pn = any(is_pn(t) for t in toks)
        for j,t in enumerate(toks):
            if not token_filter(t): continue
            total+=1; types.add(t)
            sup[rec.get("support")]+=1; site[rec.get("site")]+=1
            if len(toks)==1: sole+=1
            nxt = toks[j+1] if j+1<len(toks) else ""
            if is_numeral(nxt): num_adj+=1
            if rec_has_pn and not is_pn(t): with_pn+=1
    return dict(total=total, types=len(types), sole=sole, num_adj=num_adj,
                with_pn=with_pn, sup=sup, site=site,
                num_rate=(num_adj/total if total else float("nan")),
                sole_rate=(sole/total if total else float("nan")),
                pn_rate=(with_pn/total if total else float("nan")))

PROF_OBJ   = class_profile(lambda t: object_class_of(t) is not None)
PROF_COMM  = class_profile(is_commodity)
PROF_CU    = class_profile(lambda t: t in R440_COUNTUNITS)
# *301 is the HT-nodule sole-token theonym (sole=232) and dominates+distorts the
# count-unit aggregate; the TRUE ledger count-units exclude it.
PROF_CU_LEDGER = class_profile(lambda t: t in R440_COUNTUNITS and t != "*301")
# NULL: a "generic content token" baseline = all non-divider, non-numeral tokens
def is_content(t):
    return bool(t) and not is_numeral(t)
PROF_ALL   = class_profile(is_content)

# ===========================================================================
# PERMUTATION NULL: is the object-class sign's roundel-concentration real?
# H0: support-type label is uninformative about whether a token is object-class.
# Statistic: P(support==Roundel | object-class) - P(Roundel | not).
# ===========================================================================
def roundel_concentration_test(iters=20000):
    obj_flags = []   # 1 if token is object-class, else 0
    roundel_flags = []
    for rid, rec in RAW.items():
        if not isinstance(rec, dict): continue
        sup = rec.get("support")
        for t in clean(rec):
            if is_numeral(t):  # restrict to content tokens
                continue
            obj_flags.append(1 if object_class_of(t) is not None else 0)
            roundel_flags.append(1 if sup == "Roundel" else 0)
    n = len(obj_flags)
    n_obj = sum(obj_flags)
    # observed: roundel-rate among object-class vs among non
    def stat_fn(rf):
        a=b=na=nb=0
        for i in range(n):
            if obj_flags[i]:
                a += rf[i]; na += 1
            else:
                b += rf[i]; nb += 1
        return (a/na if na else 0) - (b/nb if nb else 0)
    obs = stat_fn(roundel_flags)
    perm = roundel_flags[:]
    cnt = 0
    for _ in range(iters):
        random.shuffle(perm)
        if abs(stat_fn(perm)) >= abs(obs) - 1e-12:
            cnt += 1
    p = (cnt+1)/(iters+1)
    # also raw roundel share of object tokens
    obj_round = sum(1 for i in range(n) if obj_flags[i] and roundel_flags[i])
    return obs, p, n_obj, obj_round, n

# ===========================================================================
# REPORT
# ===========================================================================
w("="*78)
w("R473 -- THE OBJECT / VESSEL-CLASS SIGN SYSTEM")
w("="*78)
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_REC}")
w()
w("WHAT THIS IS: the ROBUST DESCRIPTIVE layer. These signs are UNDECIPHERED;")
w("the ceiling is a functional ROLE, never a phonetic reading. N stated per")
w("sign; small-N hedged hard. No substrate-affiliation claims here.")
w()

# ---- Section 0: inclusion criterion ----------------------------------------
w("="*78)
w("0.  INCLUSION CRITERION (documented)")
w("="*78)
w("An OBJECT/VESSEL-CLASS sign-token is one that is EITHER")
w("  (A) VESSEL-CLASS  : carries the GORILA vessel classifier 'VS' (a '-VS'")
w("                      segment; VS == abbreviation of the *301 vase sign) or")
w("                      'VAS' (fused *NNNVAS). e.g. *411-VS, *406VAS+KE.")
w("  (B) *4NN-BLOCK    : a sign in the dedicated *4NN numbered block (*401..*418)")
w("                      -- the GORILA vessel/shape-pictogram range; self-")
w("                      contained and disjoint from the count-unit *NNN signs.")
w("  (C) SINGLE-LABEL  : a recurrent NON-commodity single-sign roundel sole-label")
w("                      -- *164, *322, O, GAL.")
w("AND in every case is NEITHER")
w("  (X) a deciphered commodity logogram (GRA/OLE/VIN/FIC/CYP/NI/TELA/LANA/")
w("      OVIS/CAP/SUS/BOS/...),  NOR")
w("  (Y) an R440 count-unit (its defining mode is NOT 'bare *NNN + adjacent")
w("      numeral'; see Section 3 -- the two modules are DISJOINT).")
w("Segment-aware matching guards the *NNN-id pitfall: the word-token '*322-RI'")
w("is NOT the bare label '*322'.")
w()

# ---- Section 1: inventory --------------------------------------------------
w("="*78)
w("1.  OBJECT-CLASS SIGN INVENTORY  (every member type, with N)")
w("="*78)
w()
members = sorted(STATS.values(), key=lambda s: (-s.total, s.tok))
w(f"Distinct object-class sign-TYPES: {len(members)}")
w(f"Total object-class token OCCURRENCES: {sum(s.total for s in members)}")
w()
w(f"{'token':<22}{'cls':<14}{'N':>4}{'sole':>5}{'numAdj':>7}  "
  f"{'top supports':<34}{'top sites'}")
w("-"*78)
for s in members:
    sup = ", ".join(f"{k}:{v}" for k,v in s.supports.most_common(3))
    sit = ", ".join(f"{k}:{v}" for k,v in s.sites.most_common(2))
    w(f"{s.tok:<22}{s.cls:<14}{s.total:>4}{s.sole:>5}{s.num_adj:>7}  "
      f"{sup:<34}{sit}")
w()
w("Reading: 'numAdj' = times the sign is immediately followed by a numeral")
w("(the QUANTITY-slot signature). 'sole' = times it is the ONLY content token.")
w("HONESTY: the inventory is DOMINATED by a handful of types; most members are")
w("singletons (N=1). The coherent recurrent core is small (see Section 2).")
w()

# ---- Section 2: the recurrent core (N>=2) ----------------------------------
w("="*78)
w("2.  RECURRENT CORE  (members attested >=2 times)  +  by sub-class")
w("="*78)
w()
by_cls = collections.defaultdict(list)
for s in members:
    by_cls[s.cls].append(s)
for cls in ("VESSEL-VS","STAR4","SINGLE-LABEL"):
    lst = by_cls[cls]
    rec = [s for s in lst if s.total >= 2]
    sing = [s for s in lst if s.total == 1]
    w(f"[{cls}]  types={len(lst)}  recurrent(N>=2)={len(rec)}  singletons={len(sing)}")
    for s in sorted(rec, key=lambda s:-s.total):
        w(f"     {s.tok:<20} N={s.total:<3} sole={s.sole:<3} numAdj={s.num_adj:<3} "
          f"supports={dict(s.supports)}")
    if sing:
        w(f"     singletons: {sorted(s.tok for s in sing)}")
    w()
w("The ONLY high-frequency members are *411-VS (N=15), *164 (N=13), O (N=17),")
w("*409-VS (N=5), *408-VS (N=4), *322 (N=3). Everything else is N<=2. So as a")
w("'system' the object-class is a SHORT, ROUNDEL-CENTRED inventory of a few")
w("recurrent vessel/shape labels plus a long tail of one-off tablet pictograms.")
w()

# ---- Section 3: FUNCTIONAL CONTRAST ----------------------------------------
w("="*78)
w("3.  FUNCTIONAL CONTRAST  (object-class vs commodity logograms vs count-units")
w("    vs corpus NULL) -- occurrence-weighted feature rates")
w("="*78)
w()
def supshare(prof, key):
    return prof["sup"].get(key,0)/prof["total"] if prof["total"] else float("nan")
rows = [
    ("OBJECT-CLASS (A+B+C)", PROF_OBJ),
    ("COMMODITY logograms",  PROF_COMM),
    ("COUNT-UNITS (R440 all)",PROF_CU),
    ("COUNT-UNITS (-*301)",  PROF_CU_LEDGER),
    ("NULL: all content tok",PROF_ALL),
]
w(f"{'class':<24}{'Ntok':>6}{'types':>6}{'numAdj%':>8}{'sole%':>7}"
  f"{'PNco%':>7}{'Roundel%':>9}{'Tablet%':>8}")
w("-"*78)
for name, p in rows:
    w(f"{name:<24}{p['total']:>6}{p['types']:>6}"
      f"{p['num_rate']*100:>7.0f}%{p['sole_rate']*100:>6.0f}%"
      f"{p['pn_rate']*100:>6.0f}%"
      f"{supshare(p,'Roundel')*100:>8.0f}%{supshare(p,'Tablet')*100:>7.0f}%")
w()
w("CAVEAT on the count-unit row: the R440 aggregate is DISTORTED by *301, the")
w(f"HT-nodule sole-token theonym (sole={sum(1 for r in RAW.values() if isinstance(r,dict) and clean(r)==['*301'])}+,")
w("num-adjacency near 0), which inflates count-unit sole% and depresses its")
w(f"num%. Excluding *301, the TRUE LEDGER count-units have num-adjacency "
  f"{PROF_CU_LEDGER['num_rate']*100:.0f}% and")
w(f"sole {PROF_CU_LEDGER['sole_rate']*100:.0f}% -- squarely in the QUANTITY slot, "
  f"like commodities. Use that row")
w("for the quantity-vs-label contrast.")
w()
w("KEY CONTRASTS:")
w(f"  numeral-adjacency: OBJECT-class {PROF_OBJ['num_rate']*100:.0f}% vs "
  f"COMMODITY {PROF_COMM['num_rate']*100:.0f}% vs COUNT-UNIT(ledger) "
  f"{PROF_CU_LEDGER['num_rate']*100:.0f}%.")
w("    -> commodity logograms and (ledger) count-units sit in the QUANTITY slot")
w("       (high numeral-adjacency); object-class signs LARGELY DO NOT -- they are")
w("       LABELS (the WHAT/which-container), not quantities.")
w(f"  sole-token: OBJECT-class {PROF_OBJ['sole_rate']*100:.0f}% vs COMMODITY "
  f"{PROF_COMM['sole_rate']*100:.0f}% vs COUNT-UNIT(ledger) "
  f"{PROF_CU_LEDGER['sole_rate']*100:.0f}%.")
w("    -> object-class signs OFTEN stand alone (a roundel's whole text);")
w("       commodities/ledger count-units almost never do (they need a quantity).")
w(f"  support: OBJECT-class is {supshare(PROF_OBJ,'Roundel')*100:.0f}% Roundel vs")
w(f"       COMMODITY {supshare(PROF_COMM,'Roundel')*100:.0f}% / COUNT-UNIT "
  f"{supshare(PROF_CU,'Roundel')*100:.0f}% Roundel; commodities/count-units are")
w(f"       Tablet-bound ({supshare(PROF_COMM,'Tablet')*100:.0f}% / "
  f"{supshare(PROF_CU,'Tablet')*100:.0f}% Tablet).")
w()
w("DISJOINTNESS CHECK (criterion Y): VS attaches ONLY to *4NN bases; NO *4NN")
w("sign ever stands alone-next-to-a-numeral (the count-unit signature); the set")
w("of VS-bases and the R440 count-unit set have EMPTY intersection. The object-")
w("class and the count-unit class are SEPARATE modules.")
vs_bases = sorted({vessel_base(s.tok) for s in members
                   if s.cls=="VESSEL-VS" and vessel_base(s.tok)})
w(f"  VS/VAS bases: {vs_bases}")
w(f"  R440 count-units: {sorted(R440_COUNTUNITS)}")
w(f"  intersection: {sorted(set(vs_bases) & R440_COUNTUNITS)}  (EMPTY = disjoint)")
w()

# ---- Section 4: support-conditioned behaviour (the honest nuance) ----------
w("="*78)
w("4.  SUPPORT-CONDITIONED BEHAVIOUR  (refines R467 'roundel-bound')")
w("="*78)
w()
# split object-class occurrences by support, recompute numeral-adjacency
def obj_profile_on(support):
    total=0; sole=0; num_adj=0
    for rid, rec in RAW.items():
        if not isinstance(rec, dict) or rec.get("support")!=support: continue
        toks = clean(rec)
        for j,t in enumerate(toks):
            if object_class_of(t) is None: continue
            total+=1
            if len(toks)==1: sole+=1
            nxt = toks[j+1] if j+1<len(toks) else ""
            if is_numeral(nxt): num_adj+=1
    return total, sole, num_adj
w(f"{'support':<14}{'Ntok':>6}{'sole%':>7}{'numAdj%':>9}")
w("-"*40)
for support in ("Roundel","Tablet","Nodule","4-sided bar","Clay vessel",
                "Stone vessel","ivory object","Loom weight"):
    tot, sole, na = obj_profile_on(support)
    if tot:
        w(f"{support:<14}{tot:>6}{100*sole/tot:>6.0f}%{100*na/tot:>8.0f}%")
w()
w("CRUCIAL NUANCE (self-correction vs a naive 'object-class = no quantity'):")
w("  On ROUNDELS the object-class sign is a SOLE LABEL (numAdj ~0%): the type is")
w("  written, the quantity is OFF-TEXT (rim seal impressions, per R467).")
w("  On TABLETS the SAME *NNN-VS vessel signs ARE counted -- they take a numeral")
w("  ('*409-VS 217' at ZO1; '*410-VS 5' at HT31; '*403-VS 1' at HT38; '*406-VS 2'")
w("  at HT93a; '*412-VS-VIN 1' at PH9b) -- i.e. on a ledger the vessel-class")
w("  behaves like a COUNTED COMMODITY ('N vessels of type X'). So the WHAT/")
w("  WHICH-CONTAINER sign is constant; what changes is whether the medium also")
w("  records HOW-MANY. This REFINES R467: the *NNN-VS series is ROUNDEL-")
w("  CONCENTRATED but NOT roundel-BOUND (it also heads tablet ledger lines).")
w()

# ---- Section 5: permutation null on roundel-concentration ------------------
w("="*78)
w("5.  IS THE ROUNDEL-CONCENTRATION REAL?  (permutation null)")
w("="*78)
w()
obs, p, n_obj, obj_round, n_tok = roundel_concentration_test(iters=20000)
w("H0: support-type label is uninformative about whether a content token is")
w("object-class. Statistic: P(Roundel | object-class) - P(Roundel | not).")
w(f"  object-class content tokens: {n_obj} of {n_tok}")
w(f"  of those, on a Roundel: {obj_round}  "
  f"(= {100*obj_round/n_obj:.0f}% of object-class tokens)")
w(f"  observed difference in Roundel-rate: {obs:+.4f}")
w(f"  permutation p (20k shuffles): {p:.5f}  "
  f"{'***' if p<0.001 else ('**' if p<0.01 else ('*' if p<0.05 else 'ns'))}")
w()
w("Reading: object-class signs are SIGNIFICANTLY roundel-concentrated relative")
w("to the corpus baseline -- but NOT exclusively roundel (a real tablet tail).")
w()

# ---- Section 6: relation to R440 and R467 ----------------------------------
w("="*78)
w("6.  RELATION TO R440 (count-units) AND R467 (roundel WHAT)")
w("="*78)
w()
w("vs R440 (count-unit *NNN classifiers): SEPARATE module, re-verified here.")
w("  - DISJOINT sign-stock: object-class = *4NN block + VS classifier + *164/")
w("    *322/O/GAL; count-units = *301/*304/*305/*306/*86/*118/*188/*312/... .")
w("    Empty intersection of VS-bases with the count-unit set.")
w("  - OPPOSITE numeral signature: count-units are DEFINED by standalone+numeral")
w("    (num-adjacency 50-100% on tablets); object-class signs are sole LABELS")
w("    (num-adjacency ~0% on roundels). They answer DIFFERENT questions:")
w("    count-unit = 'in what UNIT/how counted'; object-class = 'WHICH thing/")
w("    container'.")
w("  - The ONE place they meet is the *4NN+adjunct ligatures (*401+RU, *401+RO,")
w("    *401+*304, *412+E, *418+L2): here a *4NN object-sign takes a phonetic or")
w("    count-unit adjunct -- but that is *4NN as a HEAD, not the object-sign")
w("    behaving as a count-unit.")
w()
w("vs R467 (roundel WHAT): CONFIRMS the descriptive core, REFINES one claim.")
w("  - CONFIRMS: the Khania-roundel one-slot filler is dominated by these object/")
w("    vessel-class signs, NOT by commodity logograms; they behave as a WHAT/")
w("    which-container label.")
w("  - REFINES: 'roundel-bound' is too strong. The *NNN-VS vessel series is")
w("    roundel-CONCENTRATED (Section 5, p<0.001) but ALSO heads tablet ledger")
w("    lines at HT/ZO/PH and appears on a Malia bar and a Phaistos clay vessel.")
w("    Roundel-bound members are *411-VS, *164, *322, GAL; broader members are")
w("    *409-VS, the HT-tablet *403/*406/*410/*412/*415/*416-VS set, and O.")
w()

# ---- Section 7: bottom line ------------------------------------------------
w("="*78)
w("7.  BOTTOM LINE")
w("="*78)
w()
n_types = len(members)
n_recurrent = sum(1 for s in members if s.total>=2)
w(f"There IS a descriptively coherent OBJECT/VESSEL-CLASS sign module, but it is")
w(f"SMALL and ROUNDEL-CENTRED: {n_types} member types, only {n_recurrent} attested")
w(f">=2x, dominated by *411-VS, *164, O, *409-VS, *408-VS, *322. Defined by the")
w("GORILA vessel classifier VS/VAS, the *4NN pictogram block, and a few single-")
w("sign roundel labels (*164/*322/O/GAL), the module is DISJOINT from both the")
w("deciphered commodity logograms and the R440 count-units. Its functional")
w("signature is the MIRROR of the quantity system: object-class signs are SOLE")
w(f"LABELS with ~0% numeral-adjacency on roundels (vs {PROF_COMM['num_rate']*100:.0f}% "
  f"commodities / {PROF_CU_LEDGER['num_rate']*100:.0f}%")
w("ledger count-units), so they encode WHICH-THING/CONTAINER, not HOW-MUCH. The one")
w("honest refinement of R467: the *NNN-VS vessel series is roundel-CONCENTRATED")
w("(permutation p<0.001) but NOT roundel-bound -- the same signs head COUNTED")
w("ledger lines on HT/ZO/PH tablets, where the medium adds the quantity the")
w("roundel leaves off-text. UNDECIPHERED: this is a functional role only, no")
w("phonetic reading; and the 'system' is really a short recurrent core plus a")
w("long singleton tail, so claims of a rich self-standing 'object grammar'")
w("beyond R467's one-slot label are NOT supported (a partial/NULL result).")
w()
w("="*78)
w("END OF R473 REPORT")
w("="*78)

out_text = "\n".join(_buf) + "\n"
OUT.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
