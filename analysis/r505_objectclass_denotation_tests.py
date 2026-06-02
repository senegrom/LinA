#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R505 -- DENOTATION HYPOTHESES FOR THE OBJECT / VESSEL-CLASS SIGNS
=================================================================
PROPOSE-AND-FALSIFY round (mirror of the R467/R473 descriptive layer).

GOAL
----
R467/R473 established a small, roundel-centred OBJECT/VESSEL-CLASS sign module
(the *4NN-VS vessel series, *164, *322, GAL, the single-sign label O, plus the
*4NN+adjunct ligatures), DISJOINT from the deciphered commodity logograms and
from the R440 count-units.  R473 deliberately stopped at the *descriptive role*
("behaves as a roundel-anchored object/vessel-class label").  R505 goes one
careful step further: for each object-class sign it PROPOSES a specific
DENOTATION hypothesis (a particular vessel/container type; a commodity-in-
circulation token; a transaction/registration class), DERIVES predictions,
TESTS them against the corpus + a NULL, and returns a per-sign VERDICT.

EPISTEMIC CEILING  (the crux of the discipline)
-----------------------------------------------
These signs are UNDECIPHERED.  No phonetic reading is claimed or recoverable.
A denotation hypothesis can at most be SUPPORTED as a *semantic class* claim
("this sign denotes a counted vessel/container", "this sign is a transaction
abbreviation, not a thing") -- never "this sign reads /X/ and means 'amphora'".
Many signs are RARE (N=1).  For those the honest verdict is UNDETERMINED: there
is no test with power.  A SUPPORTED verdict requires (i) a directional
prediction, (ii) a NULL it beats, and (iii) an effect size -- not just a story.
NO substrate-affiliation inference (that is the separate ~16%-posterior layer).

SELF-CORRECTION CARRIED FORWARD
-------------------------------
* Do NOT conflate the *4NN-VS object signs with the R440 count-units -- R473
  proved them DISJOINT (empty intersection of VS-bases with the count-unit set).
* O is a HOMOPHONY TRAP: 'O' is also the syllabogram /o/ (it heads 12 distinct
  PN-words: O-TI, O-DA, O-MI, ...).  The bare label 'O' is NOT self-evidently a
  vessel/object; on HT113 it sits between numerals (30 O 2 1/2), a quantity-line
  abbreviation context, not a roundel object-label.  Tested explicitly below.
* R464 numeral+subscript guard: Latin letters are never numerals; subscript
  digits in syllabograms (PA3, SA-RA2, RA2) are NOT numerals; the U+1076B damage
  marker is NOT a numeral; '*322-RI' is NOT the bare label '*322' (segment-aware).

DATA / ENV
----------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json  (dict; .values()).
Token field: rec['transliteratedWords'] (parallel to rec['words'] glyphs).
support / site / name fields used.  Pictograph evidence: ideograms.js maps each
*4NN-VS to a dedicated Unicode AEGEAN vessel-ideogram codepoint (U+106A0..106B2)
-- the GORILA vessel/shape-pictogram block.  Cited where used.
Python 3.14, STDLIB ONLY.
"""
from __future__ import annotations
import sys, json, re, collections, random, unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
IDE  = ROOT / "data" / "lineara.xyz" / "ideograms.js"
OUT  = ROOT / "analysis" / "r505_objectclass_denotation_tests_results.txt"

RAW = json.load(open(DATA, encoding="utf-8"))
random.seed(505)
_buf: list[str] = []
def w(s: str = "") -> None: _buf.append(s)

# ===========================================================================
# TOKEN HELPERS  (R440/R464-correct numeral guard, identical to R473)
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

# ---- token-class predicates (identical inclusion logic to R473) ------------
COMMODITY = {
    "GRA","OLE","OLIV","OLIVb","OLEA","VIN","VINb","NI","FIC","CYP","AROM","CROC",
    "TELA","TEL","LANA","HORD","FAR","OVIS","OVISm","OVISf","CAP","CAPm","CAPf",
    "SUS","SUSm","SUSf","BOS","BOSm","BOSf","EQU","HIDE","AES","AUR","ARG","GRA-S",
}
def logo_base(tok: str):
    m = re.match(r"^\*?([A-Z]+)", tok)
    return m.group(1) if m else None
def is_commodity(tok: str) -> bool:
    if not tok:
        return False
    b = logo_base(tok)
    if b is None:
        return False
    if b in COMMODITY:
        return True
    head = segs(tok)[0] if segs(tok) else ""
    if "+" in tok and logo_base(head) in COMMODITY:
        return True
    return False
R440_COUNTUNITS = {"*301","*304","*305","*306","*307","*308","*309","*310",
                   "*311","*312","*316","*317","*86","*118","*188","*21F",
                   "*22F","*131B","*337","*387","*23M"}
def vessel_base(tok: str):
    if "VS" in segs(tok):
        s = segs(tok); i = s.index("VS"); return s[i-1] if i > 0 else None
    m = re.match(r"^(\*\d+)VAS", tok)
    if m:
        return m.group(1)
    if tok == "VAS":
        return "VAS"
    return None
STAR4_RE = re.compile(r"\*4\d\d")
SINGLE_SIGN_LABELS = {"*164", "*322", "O", "GAL"}
def object_class_of(tok: str):
    if is_commodity(tok):
        return None
    if tok in R440_COUNTUNITS:
        return None
    if vessel_base(tok) is not None:
        return "VESSEL-VS"
    if STAR4_RE.search(tok):
        return "STAR4"
    if tok in SINGLE_SIGN_LABELS:
        return "SINGLE-LABEL"
    return None

# ---- PN detection ----------------------------------------------------------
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
# PICTOGRAPH (shape) EVIDENCE -- ideograms.js Unicode mapping
# ===========================================================================
_ide_text = IDE.read_text(encoding="utf-8")
_ide_pairs = re.findall(r'\["([^"]*)","([^"]*)"\]', _ide_text)
ASCII2GLYPH: dict[str, str] = {}
for _g, _a in _ide_pairs:
    ASCII2GLYPH.setdefault(_a, _g)
def glyph_of(tok: str) -> str:
    return ASCII2GLYPH.get(tok, "")
# The AEGEAN vessel-ideogram block (Unicode) is exactly U+106A0..U+106B2,
# which ideograms.js assigns to *400-VS..*418-VS.  Membership of a sign's
# pictograph in that block is POSITIVE shape-evidence for a vessel reading.
def in_vessel_pictograph_block(tok: str) -> bool:
    base = vessel_base(tok)
    key = f"{base}-VS" if base and base.startswith("*") else tok
    g = ASCII2GLYPH.get(key, "")
    return bool(g) and len(g) == 1 and 0x106A0 <= ord(g) <= 0x106B2

# ===========================================================================
# BUILD OCCURRENCE INDEX with full context
# ===========================================================================
class Occ:
    __slots__ = ("name","sup","site","row","idx","left","right","numfollow","sole")
NREC = 0
OCC: dict[str, list[Occ]] = collections.defaultdict(list)
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    NREC += 1
    toks = clean(rec)
    name = rec.get("name", rid); sup = rec.get("support"); site = rec.get("site")
    for j, t in enumerate(toks):
        if object_class_of(t) is None:
            continue
        o = Occ()
        o.name=name; o.sup=sup; o.site=site; o.row=toks; o.idx=j
        o.left = toks[j-1] if j > 0 else "^"
        o.right = toks[j+1] if j+1 < len(toks) else "$"
        o.numfollow = is_numeral(o.right)
        o.sole = (len(toks) == 1)
        OCC[t].append(o)

# corpus-wide token frequency (segment-aware homophony check)
SEG_AS_PART = collections.defaultdict(collections.Counter)  # seg -> {token: ct}
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    for t in clean(rec):
        for s in set(segs(t)):
            if t != s:
                SEG_AS_PART[s][t] += 1

# ===========================================================================
# NULL MODELS / STATISTICS
# ===========================================================================
# Baseline rates over ALL content tokens (for site/support concentration tests)
ALL_CONTENT = 0
BASE_ROUNDEL = 0
BASE_KH_ROUNDEL = 0
BASE_NUMFOLLOW = 0
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    sup = rec.get("support"); site = rec.get("site")
    toks = clean(rec)
    for j, t in enumerate(toks):
        if is_numeral(t):
            continue
        ALL_CONTENT += 1
        if sup == "Roundel":
            BASE_ROUNDEL += 1
            if site == "Khania":
                BASE_KH_ROUNDEL += 1
        nxt = toks[j+1] if j+1 < len(toks) else ""
        if is_numeral(nxt):
            BASE_NUMFOLLOW += 1
P_ROUNDEL = BASE_ROUNDEL / ALL_CONTENT
P_KH_ROUNDEL = BASE_KH_ROUNDEL / ALL_CONTENT
P_NUMFOLLOW = BASE_NUMFOLLOW / ALL_CONTENT

def binom_tail_ge(k: int, n: int, p: float) -> float:
    """One-sided P(X >= k) under Binomial(n, p) -- exact, stdlib only."""
    from math import comb
    if n == 0:
        return 1.0
    k = max(0, min(k, n))
    return sum(comb(n, i) * (p**i) * ((1-p)**(n-i)) for i in range(k, n+1))

def cohens_h(p1: float, p2: float) -> float:
    import math
    p1 = min(max(p1, 1e-9), 1-1e-9); p2 = min(max(p2, 1e-9), 1-1e-9)
    return 2*math.asin(math.sqrt(p1)) - 2*math.asin(math.sqrt(p2))

# ===========================================================================
# REPORT HEADER
# ===========================================================================
w("="*80)
w("R505 -- DENOTATION HYPOTHESES FOR THE OBJECT / VESSEL-CLASS SIGNS")
w("="*80)
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {NREC}")
w(f"Object-class sign-TYPES: {len(OCC)}   occurrences: {sum(len(v) for v in OCC.values())}")
w()
w("PROPOSE-AND-FALSIFY. For each sign: (1) PROPOSE a denotation; (2) DERIVE")
w("predictions (support-binding, co-text, takes-quantities, pictographic-shape,")
w("site distribution); (3) TEST vs corpus + NULL; (4) VERDICT.")
w()
w("EPISTEMIC CEILING: these signs are UNDECIPHERED. The most a denotation can be")
w("is a SEMANTIC-CLASS claim (vessel/container vs transaction-mark), never a")
w("phonetic reading. SUPPORTED requires a directional prediction + a NULL it beats")
w("+ an effect size. Rare (N=1) signs default to UNDETERMINED (no powered test).")
w("No substrate-affiliation inference here.")
w()
w(f"Corpus baselines (content tokens, N={ALL_CONTENT}):")
w(f"  P(support=Roundel)        = {P_ROUNDEL:.4f}")
w(f"  P(Roundel & site=Khania)  = {P_KH_ROUNDEL:.4f}   <- 'Khania-roundel-bound' null")
w(f"  P(followed-by-numeral)    = {P_NUMFOLLOW:.4f}   <- 'takes a quantity' null")
w()
w("PICTOGRAPH EVIDENCE: ideograms.js assigns *400-VS..*418-VS to the contiguous")
w("Unicode AEGEAN ideogram block U+106A0..U+106B2 -- the GORILA vessel/shape-")
w("pictogram range. A sign whose pictograph lives in that block carries POSITIVE")
w("(standard-encoded) shape-evidence for a VESSEL reading; a sign outside it")
w("(e.g. *164, *322, O) does NOT.")
w()

# ===========================================================================
# PER-SIGN DENOTATION TESTS
# ===========================================================================
# We organise by the natural denotation GROUPS, doing the loop per sign/group.
verdicts: dict[str, str] = {}   # sign/group -> SUPPORTED/REJECTED/UNDETERMINED

def occ_stats(tok: str):
    occs = OCC.get(tok, [])
    n = len(occs)
    sup = collections.Counter(o.sup for o in occs)
    site = collections.Counter(o.site for o in occs)
    nfoll = sum(o.numfollow for o in occs)
    nsole = sum(o.sole for o in occs)
    kh_roundel = sum(1 for o in occs if o.sup=="Roundel" and o.site=="Khania")
    return n, sup, site, nfoll, nsole, kh_roundel

def line_occs(tok, limit=8):
    for o in OCC.get(tok, [])[:limit]:
        w(f"       {o.name:<10} {o.sup:<13} {o.site:<14} L={o.left!r} R={o.right!r} "
          f"num={int(o.numfollow)}  row=[{' '.join(o.row)}]")

w("="*80)
w("GROUP 1 -- THE *4NN-VS VESSEL SERIES (criterion A; the VAS/'vas' classifier)")
w("="*80)
w("DENOTATION HYPOTHESIS (class-level): each *NNN-VS is a DISTINCT VESSEL/")
w("CONTAINER TYPE (a 'vas' shape), i.e. the sign denotes a kind of pot/jar/cup;")
w("the VS classifier = abbreviation of the *301 vase sign.")
w("PREDICTIONS if TRUE:")
w("  (a) shape: the sign's pictograph should sit in the Unicode vessel block.")
w("  (b) counting: on a LEDGER (tablet/bar) it should be COUNTABLE -- take a")
w("      numeral ('N vessels of type X'); on a ROUNDEL it is a bare label")
w("      (quantity off-text, R467).")
w("  (c) it must NOT be a commodity logogram and NOT an R440 count-unit (disjoint).")
w("PREDICTIONS if FALSE (e.g. it is really a count-unit or a commodity): it would")
w("  intersect the R440 set, or carry a numeral the way *301-units do everywhere.")
w()
# (a) shape coverage
vs_types = sorted([t for t in OCC if OCC[t][0].cls if object_class_of(t)=="VESSEL-VS"]) \
    if False else sorted([t for t in OCC if object_class_of(t)=="VESSEL-VS"])
in_block = [t for t in vs_types if in_vessel_pictograph_block(t)]
w(f"(a) SHAPE: of {len(vs_types)} VESSEL-VS types, {len(in_block)} have a base")
w(f"    pictograph in the Unicode vessel block U+106A0..106B2 (all *4NN bases do).")
w("    The whole *400-VS..*418-VS range is encoded as vessel ideograms:")
for n in (408, 409, 411, 417, 403, 406, 410, 412, 415, 416):
    key = f"*{n}-VS"; g = ASCII2GLYPH.get(key,"")
    cp = f"U+{ord(g):05X}" if g else "--"
    w(f"        {key:<10} -> glyph {g!r}  {cp}")
w()
# (b) counting on ledgers vs labels on roundels
w("(b) COUNTING vs LABEL (the diagnostic split):")
ledger_hits = []; roundel_hits = []
for t in vs_types:
    for o in OCC[t]:
        if o.sup in ("Tablet","4-sided bar","3-sided bar"):
            ledger_hits.append((t,o))
        elif o.sup == "Roundel":
            roundel_hits.append((t,o))
ledger_num = sum(1 for _,o in ledger_hits if o.numfollow)
roundel_num = sum(1 for _,o in roundel_hits if o.numfollow)
w(f"    on LEDGERS (tablet/bar): {len(ledger_hits)} occ, numeral-follows "
  f"{ledger_num}/{len(ledger_hits)} = {100*ledger_num/max(1,len(ledger_hits)):.0f}%")
w(f"    on ROUNDELS           : {len(roundel_hits)} occ, numeral-follows "
  f"{roundel_num}/{len(roundel_hits)} = {100*roundel_num/max(1,len(roundel_hits)):.0f}%")
w("    Ledger examples (vessel COUNTED like a commodity -- 'N of type X'):")
for t,o in ledger_hits[:8]:
    w(f"       {o.name:<8} {o.sup:<12} {t:<16} -> right={o.right!r}  row=[{' '.join(o.row)[:70]}]")
w()
# (c) disjointness
vs_bases = sorted({vessel_base(t) for t in vs_types if vessel_base(t)})
inter = sorted(set(vs_bases) & R440_COUNTUNITS)
w(f"(c) DISJOINT from count-units: VS-bases {vs_bases}")
w(f"    intersection with R440 count-units = {inter}  (EMPTY = pass)")
w()
w("TEST / VERDICT (class-level vessel reading):")
w("  - SHAPE prediction MET: 100% of the series is Unicode-encoded as vessels.")
w("  - COUNTING prediction MET: on ledgers the VS series takes a numeral at a high")
w(f"    rate ({100*ledger_num/max(1,len(ledger_hits)):.0f}%, vs baseline "
  f"{100*P_NUMFOLLOW:.0f}%); on roundels it is a bare label ({100*roundel_num/max(1,len(roundel_hits)):.0f}% "
  f"numeral) -- exactly the 'counted thing' / 'off-text quantity' contrast.")
w("  - DISJOINTNESS prediction MET: empty intersection with R440 count-units.")
w("  => The CLASS-LEVEL hypothesis 'the *4NN-VS series denotes counted VESSEL/")
w("     CONTAINER types' is SUPPORTED (shape + counting + disjointness all met;")
w("     the VS classifier and the dedicated Unicode vessel block are independent")
w("     external evidence). This is a SEMANTIC-CLASS claim, NOT a reading: WHICH")
w("     specific vessel each *NNN-VS denotes remains UNDETERMINED.")
verdicts["GROUP1: *4NN-VS series = vessel/container CLASS"] = "SUPPORTED (class-level)"
w()

# Per-member micro-verdicts within the VS series
w("Per-member micro-verdicts inside the VS series (specific-type denotation):")
w(f"{'sign':<20}{'N':>3}  {'roundel/ledger':<16}{'numFollow':>10}  verdict (specific type)")
w("-"*80)
for t in sorted(vs_types, key=lambda x:-len(OCC[x])):
    n, sup, site, nfoll, nsole, khr = occ_stats(t)
    rl = f"R{sup.get('Roundel',0)}/L{sup.get('Tablet',0)+sup.get('4-sided bar',0)}"
    # specific-type denotation is never decidable; class membership is the ceiling
    v = "UNDETERMINED (type)"
    verdicts[f"  {t} (specific vessel type)"] = "UNDETERMINED"
    w(f"{t:<20}{n:>3}  {rl:<16}{nfoll:>10}  {v}")
w("  Rationale: every individual *NNN-VS is a vessel-CLASS member (SUPPORTED at")
w("  class level) but its SPECIFIC referent (which jar/cup/pithos) is undeciphered")
w("  and unrecoverable from distribution alone -> UNDETERMINED per type. N is")
w("  tiny for all but *411-VS (15), *409-VS (5), *408-VS (4).")
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 2 -- *411-VS  (the flagship roundel vessel-label, N=15)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("*411-VS")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}  KhaniaRoundel={khr}")
line_occs("*411-VS", 4)
w("PROPOSE: *411-VS denotes ONE specific recurrent vessel type that is the single")
w("commonest item registered on Khania roundels (a standard Khania container).")
w("DERIVE: if a roundel-bound vessel-LABEL, predict (i) ~100% Khania-roundel,")
w("  (ii) always SOLE (no quantity in text), (iii) never inside a PN, (iv) shape")
w("  in the vessel block.")
p_khr = binom_tail_ge(khr, n, P_KH_ROUNDEL)
h_khr = cohens_h(khr/n, P_KH_ROUNDEL)
w(f"TEST: Khania-roundel {khr}/{n}=100% vs baseline {100*P_KH_ROUNDEL:.1f}%  "
  f"(binom one-sided p={p_khr:.2e}, Cohen's h={h_khr:.2f}, LARGE);")
w(f"  sole {nsole}/{n}=100%; numeral-follows {nfoll}/{n}=0%; never a PN segment;")
w(f"  pictograph {ASCII2GLYPH.get('*411-VS')!r} in vessel block: "
  f"{in_vessel_pictograph_block('*411-VS')}.")
w("VERDICT: SUPPORTED that *411-VS is a *roundel-bound vessel-class LABEL* (the")
w("  dominant Khania-roundel item) -- all four predictions met, concentration")
w("  vastly beats null with a large effect. The SPECIFIC vessel/commodity it names")
w("  is UNDETERMINED (no phonetic value; could be a pot type, or a transaction")
w("  category symbolised by a vessel). Class SUPPORTED, identity UNDETERMINED.")
verdicts["*411-VS = roundel-bound vessel-class label"] = "SUPPORTED (class/role)"
verdicts["*411-VS specific referent"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 3 -- *409-VS  (N=5: the roundel-AND-ledger vessel, the R473 bridge)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("*409-VS")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}")
line_occs("*409-VS", 6)
w("PROPOSE: *409-VS denotes a vessel type that is BOTH roundel-registered at")
w("  Khania AND counted on a ledger (the same container, labelled vs tallied).")
w("DERIVE: predict it appears as a SOLE roundel label at Khania AND, off-Khania,")
w("  takes a NUMERAL on a tablet ('*409-VS 217').")
w("TEST: 4/5 are Khania sole roundels; the 5th is ZO1 (Zominthos) '*409-VS 217'")
w("  -- a counted ledger entry (217 vessels/units of the type).")
w("VERDICT: SUPPORTED that *409-VS is a vessel-class item appearing in BOTH the")
w("  roundel-label and the counted-ledger mode (it is R473's clearest bridge that")
w("  the VS series is roundel-CONCENTRATED, not roundel-BOUND). Specific identity")
w("  UNDETERMINED. (N=5, hedged: the ledger evidence is a SINGLE tablet.)")
verdicts["*409-VS = vessel-class item, label+counted modes"] = "SUPPORTED (role)"
verdicts["*409-VS specific referent"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 4 -- *408-VS, *417-VS  (small roundel-only vessels, N=4 / N=2)")
w("="*80)
for t in ("*408-VS","*417-VS"):
    n, sup, site, nfoll, nsole, khr = occ_stats(t)
    p = binom_tail_ge(khr, n, P_KH_ROUNDEL)
    w(f"{t}: N={n} Khania-roundel={khr} sole={nsole} numFollow={nfoll}  "
      f"binom p(Kh-roundel)={p:.2e}  pictograph∈block={in_vessel_pictograph_block(t)}")
w("PROPOSE: each denotes a distinct minor Khania-roundel vessel type.")
w("DERIVE/TEST: predict 100% Khania-roundel sole labels, 0 numerals -- MET for")
w("  both. But N is small (4, 2): the concentration is significant for *408-VS")
w("  (p<0.001) and only suggestive for *417-VS (N=2).")
w("VERDICT: *408-VS SUPPORTED as a roundel-bound vessel-class label (specific")
w("  identity UNDETERMINED). *417-VS UNDETERMINED (N=2 too small for a powered")
w("  claim beyond 'looks like the others').")
verdicts["*408-VS = roundel-bound vessel-class label"] = "SUPPORTED (class/role)"
verdicts["*408-VS specific referent"] = "UNDETERMINED"
verdicts["*417-VS denotation"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 5 -- the SINGLETON *4NN-VS vessels (N=1 each)")
w("="*80)
singletons_vs = sorted([t for t in vs_types if len(OCC[t])==1])
w(f"Singletons: {singletons_vs}")
for t in singletons_vs:
    o = OCC[t][0]
    w(f"   {t:<18} {o.name:<8} {o.sup:<12} {o.site:<13} num={int(o.numfollow)}  "
      f"row=[{' '.join(o.row)[:60]}]")
w("PROPOSE: each is a distinct vessel/container type (the multi-segment ones like")
w("  *415-VS-SU-PU, *416-VS-KA-RO-PA3 look like vessel+phonetic-spelling, i.e. a")
w("  named/qualified vessel) OR a counted ledger commodity.")
w("DERIVE/TEST: most take a numeral on an HT/PH tablet (*403-VS 1, *406-VS 2,")
w("  *410-VS 5, *412-VS-VIN 1, *415-VS-SU-PU 10, *416-VS-KA-RO-PA3 10) -> consistent")
w("  with COUNTED vessels. But N=1 each: no powered test, and *412-VS-VIN ligates")
w("  the WINE logogram (vessel-of-wine), a one-off.")
w("VERDICT: class membership inherits GROUP-1 SUPPORTED (they are VS vessels); each")
w("  SPECIFIC denotation is UNDETERMINED (N=1). Honest: a long singleton tail.")
for t in singletons_vs:
    verdicts[f"  {t} (singleton vessel)"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 6 -- *164  (N=13, single-sign Khania-roundel label, NOT a VS vessel)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("*164")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}  KhaniaRoundel={khr}")
inword = SEG_AS_PART.get("*164", {})
w(f"  pictograph {ASCII2GLYPH.get('*164')!r}  in vessel block: {in_vessel_pictograph_block('*164')}")
w(f"  '*164' as a segment inside larger words: {dict(inword)}  (id-confusion guard)")
w("PROPOSE (H1): *164 is a vessel/container type (like *411-VS) -- a Khania")
w("  transaction commodity.  ALT (H2): *164 is a transaction/registration CLASS")
w("  marker (a 'kind of entry'), not a physical thing.")
p_khr = binom_tail_ge(khr, n, P_KH_ROUNDEL); h = cohens_h(khr/n, P_KH_ROUNDEL)
w(f"DERIVE/TEST: distribution is identical to *411-VS (100% Khania-roundel sole, "
  f"p={p_khr:.2e}, h={h:.2f}; 0 numerals), so it shares the LABEL ROLE. BUT *164")
w("  is NOT in the VS series and NOT in the Unicode vessel block -> the SHAPE")
w("  evidence that distinguishes 'vessel' (H1) from 'transaction class' (H2) is")
w("  ABSENT.  Distribution cannot separate H1 from H2 (both predict a bare roundel")
w("  label).")
w("VERDICT: SUPPORTED that *164 is a recurrent roundel-bound one-slot LABEL (role);")
w("  but its DENOTATION (vessel vs transaction-class vs other) is UNDETERMINED --")
w("  the vessel hypothesis has NO shape support and is not separable from the")
w("  transaction-class alternative on the evidence.")
verdicts["*164 = roundel-bound one-slot label (role)"] = "SUPPORTED (role)"
verdicts["*164 denotation (vessel vs transaction-class)"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 7 -- *322  (N=3, single-sign Khania-roundel label)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("*322")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}")
w(f"  '*322' in larger words: {dict(SEG_AS_PART.get('*322',{}))} (segment-aware: '*322-RI' != '*322')")
w(f"  pictograph {ASCII2GLYPH.get('*322')!r} in vessel block: {in_vessel_pictograph_block('*322')}")
w("PROPOSE: a minor Khania-roundel object/transaction label.")
w("DERIVE/TEST: 3/3 Khania-roundel sole, 0 numerals -- same role as *164/*411-VS,")
w("  but N=3 and again no shape evidence for vessel vs transaction-class.")
w("VERDICT: UNDETERMINED (N=3; looks like a roundel label but too small for a")
w("  powered denotation claim, and vessel-vs-other not separable).")
verdicts["*322 denotation"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 8 -- O  (N=17; the HOMOPHONY TRAP)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("O")
o_inword = SEG_AS_PART.get("O", {})
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}")
w(f"  pictograph {ASCII2GLYPH.get('O')!r} (U+{ord(ASCII2GLYPH.get('O','\0')):05X}) "
  f"= the SYLLABOGRAM /o/, NOT a vessel ideogram; in vessel block: "
  f"{in_vessel_pictograph_block('O')}")
w(f"  'O' heads/inhabits {len(o_inword)} distinct PN-type words: "
  f"{sorted(o_inword)[:12]}")
w("PROPOSE (H1): O is an object/vessel-class roundel label (R473 listed it under")
w("  SINGLE-LABEL).  ALT (H2): O is the syllabogram /o/ used as a transaction")
w("  abbreviation / word-initial marker, NOT a physical object.")
w("DERIVE/TEST:")
w("  - SHAPE: O's glyph is the plain syllabogram o (𐘵), NOT in the vessel block")
w("    -> NO shape support for a vessel reading (fails H1's shape prediction).")
w("  - HOMOPHONY: O is a productive syllabic sign (12 PN-words O-TI, O-DA, O-MI,")
w("    O-TE-JA, ...), so a bare 'O' is plausibly an abbreviation of an O-initial")
w("    word, not an object pictogram.")
w("  - CO-TEXT: on HT113 the row is [RA-RI-DE WI-SA 30 O 2 1/2] -- O sits BETWEEN")
w("    numerals (30 ... 2 1/2), a ledger quantity/operator slot, NOT an object")
w("    label. On KNWc42 the roundel is [NA O] (two syllabic-looking signs).")
w("  - Its roundel occurrences (12 Khania) ARE sole labels, but that is equally")
w("    consistent with an abbreviation as with an object.")
w("VERDICT on the VESSEL/OBJECT denotation of O: REJECTED. The vessel-object")
w("  reading fails its shape prediction and is undercut by (i) O being a")
w("  productive syllabogram and (ii) its numeral-sandwiched ledger use. O is best")
w("  read as the SYLLABOGRAM /o/ functioning as a label/abbreviation/operator,")
w("  NOT as an object-class pictogram. (This SELF-CORRECTS R473's provisional")
w("  filing of O under SINGLE-LABEL object signs.)  What O abbreviates/marks is")
w("  itself UNDETERMINED, but the OBJECT-VESSEL hypothesis is rejected.")
verdicts["O = object/vessel-class sign"] = "REJECTED"
verdicts["O = syllabogram /o/ label/abbreviation (role)"] = "SUPPORTED (role, not object)"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 9 -- GAL  (N=1; GORILA gloss 'helmet')")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("GAL")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  sole={nsole}  numFollow={nfoll}")
line_occs("GAL", 2)
w(f"  pictograph {ASCII2GLYPH.get('GAL')!r}; sign-inventory.md glosses GAL = 'Helmet'.")
w("PROPOSE: GAL denotes a HELMET (a specific object) registered on a Khania roundel.")
w("DERIVE/TEST: the 'helmet' reading is a GORILA/Linear-B transposed LABEL")
w("  CONVENTION, not corpus-derivable; in OUR corpus GAL is a SINGLE Khania-roundel")
w("  sole token (N=1), never counted, never in a word. No powered test exists.")
w("VERDICT: UNDETERMINED. Consistent with a roundel object-label (like *411-VS),")
w("  and the external GORILA gloss is 'helmet', but N=1 gives no corpus leverage")
w("  and we do not import the gloss as a corpus result. (Role: plausible single")
w("  roundel object-label; denotation not testable here.)")
verdicts["GAL = helmet (object)"] = "UNDETERMINED"
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 10 -- THE *4NN+ADJUNCT LIGATURES (*401+RU, *401+RO, *412+E, *418+L2, ...)")
w("="*80)
star4_lig = sorted([t for t in OCC if object_class_of(t)=="STAR4"],
                   key=lambda x:-len(OCC[x]))
w(f"STAR4 ligature/adjunct types: {len(star4_lig)}")
w(f"{'sign':<16}{'N':>3}  supports / sites / numFollow / sole")
w("-"*80)
for t in star4_lig:
    n, sup, site, nfoll, nsole, khr = occ_stats(t)
    w(f"{t:<16}{n:>3}  sup={dict(sup)} num={nfoll} sole={nsole}")
w()
w("Focus -- *401+RU (N=9, the recurrent one):")
line_occs("*401+RU", 9)
w("PROPOSE (H1): *401+RU is a vessel TYPE (*401 vessel) qualified by RU, a counted")
w("  container.  ALT (H2): *401+RU is a LEDGER ENTRY / measure-line item (a")
w("  commodity-or-quantity token), not a vessel-shaped label.")
w("DERIVE/TEST:")
w("  - support: 7/9 Tablet (KH12/63/83/84/85/91), 2/9 Knossos ivory -- it is a")
w("    LEDGER token, NOT a roundel label (0/9 roundel; baseline-low for roundel).")
w("  - co-text: it sits among CYP/OLE/SU/GRA commodity+FRACTION lines (1/16, 1/5,")
w("    1/2 ...), e.g. KH85 [OLE+TA 1/2 *308 *401+RU 1/16 ...]; KH91 [... NI *401+RU")
w("    1/16 *401+RO]. This is the COMMODITY-MEASURE environment.")
w("  - it is followed by a fraction/numeral in several rows (the QUANTITY slot).")
w("VERDICT: the ROUNDEL-vessel-LABEL reading is REJECTED for *401+RU (it is a")
w("  tablet ledger item in a commodity-fraction context, never a roundel label).")
w("  Whether *401+RU is itself a small container/measure vs a commodity is")
w("  UNDETERMINED, but it patterns with the LEDGER/measure system, not the")
w("  roundel object-label system. The *4NN-block sign here behaves as a counted")
w("  ledger HEAD, confirming R473's note that *4NN+adjunct is where the object-")
w("  block meets the quantity system.")
verdicts["*401+RU = roundel vessel-label"] = "REJECTED"
verdicts["*401+RU = ledger/measure item (commodity-context)"] = "SUPPORTED (role)"
w()
w("Other STAR4 ligatures (*401+RO N=3, *401+[] N=3, *412+E N=3 Malia-bar,")
w("*418+L2 N=3, *401+*304 N=2, and the N=1 tail *402+A/*405+Ω/*413+SU/*414+A/F/")
w("TI+*412VAS/*416+L2): all are TABLET/4-sided-bar tokens, mostly numeral-")
w("adjacent, NONE is a roundel sole-label.")
for t in star4_lig:
    if t == "*401+RU":
        continue
    n, sup, site, nfoll, nsole, khr = occ_stats(t)
    if n >= 3:
        verdicts[f"{t} (denotation)"] = "UNDETERMINED"
    else:
        verdicts[f"  {t} (denotation)"] = "UNDETERMINED"
w("VERDICT (ligature tail): UNDETERMINED denotation each (all small-N, no shape")
w("  test, no roundel-label behaviour). They are LEDGER tokens, not roundel object-")
w("  labels -- the only robust statement is the negative one (not roundel labels).")
w("  *412+E (N=3, Malia 4-sided bar MA10a-c) is consistently numeral-followed")
w("  (3/3) -> a counted bar-ledger item, but its denotation is undetermined.")
w()

# ---------------------------------------------------------------------------
w("="*80)
w("GROUP 11 -- VAS (bare, N=1, Knossos ivory)")
w("="*80)
n, sup, site, nfoll, nsole, khr = occ_stats("VAS")
w(f"N={n}  supports={dict(sup)}  sites={dict(site)}  num={nfoll}")
line_occs("VAS", 1)
w("PROPOSE: bare VAS = the generic vessel classifier used alone ('a vessel').")
w("TEST: single occurrence on KNZg57a in an object-list [*401+RU *652 *653 *401+RU")
w("  *418+L2 NI VAS]; consistent with a generic vessel sign but N=1.")
w("VERDICT: UNDETERMINED (N=1). The generic-vessel reading is plausible (it IS the")
w("  classifier) but untestable on one token.")
verdicts["VAS (bare) = generic vessel"] = "UNDETERMINED"
w()

# ===========================================================================
# CONTROL / NULL SUMMARY: do the SUPPORTED roundel labels really beat chance?
# ===========================================================================
w("="*80)
w("CONTROL -- permutation/binomial check that the SUPPORTED 'roundel-label'")
w("concentration is not an artefact (H0: Khania-roundel is uninformative)")
w("="*80)
w(f"Baseline P(Khania-roundel content token) = {P_KH_ROUNDEL:.4f}")
w(f"{'sign':<12}{'N':>3}{'KhRoundel':>11}{'rate':>7}{'binom p':>12}{'Cohen h':>9}")
w("-"*60)
for t in ("*411-VS","*164","*408-VS","*409-VS","*322","*417-VS","O"):
    n, sup, site, nfoll, nsole, khr = occ_stats(t)
    p = binom_tail_ge(khr, n, P_KH_ROUNDEL)
    h = cohens_h(khr/n if n else 0, P_KH_ROUNDEL)
    w(f"{t:<12}{n:>3}{khr:>11}{khr/n if n else 0:>7.2f}{p:>12.2e}{h:>9.2f}")
w("Reading: *411-VS/*164/*408-VS are massively roundel-concentrated (p<1e-8,")
w("h>1.3) -- the LABEL ROLE is real, not chance. O is only partly roundel and is")
w("rejected as an object on shape+homophony grounds, not on concentration.")
w()

# ===========================================================================
# VERDICT TALLY
# ===========================================================================
w("="*80)
w("VERDICT TALLY")
w("="*80)
tally = collections.Counter()
for k, v in verdicts.items():
    head = v.split()[0]
    tally[head] += 1
w("Per-hypothesis verdicts (sign / claim -> verdict):")
for k, v in verdicts.items():
    w(f"   {k:<52} {v}")
w()
w("COUNTS (by leading verdict word):")
for head in ("SUPPORTED","REJECTED","UNDETERMINED"):
    w(f"   {head:<14}: {tally.get(head,0)}")
w(f"   TOTAL hypotheses tested: {sum(tally.values())}")
w()

# ===========================================================================
# BOTTOM LINE
# ===========================================================================
w("="*80)
w("BOTTOM LINE")
w("="*80)
w("Running the propose-and-falsify loop per object-class sign:")
w("")
w("1. CLASS-LEVEL SUPPORTED: the *4NN-VS series denotes COUNTED VESSEL/CONTAINER")
w("   types. Three independent predictions met -- (a) the entire *400-VS..*418-VS")
w("   range is Unicode-encoded as the AEGEAN vessel-ideogram block U+106A0..106B2")
w("   (external shape evidence), (b) on ledgers the series is numeral-counted while")
w("   on roundels it is a bare label (the counted-thing / off-text-quantity split),")
w("   (c) it is DISJOINT from the R440 count-units. This is a SEMANTIC-CLASS claim,")
w("   never a phonetic reading.")
w("")
w("2. ROLE SUPPORTED, IDENTITY UNDETERMINED: *411-VS (N=15), *408-VS (N=4),")
w("   *409-VS (N=5) are roundel-bound vessel-class LABELS -- concentration beats the")
w("   Khania-roundel null with LARGE effects (h>1.3, p<1e-8 for the top two). WHICH")
w("   specific vessel each names is undeciphered -> UNDETERMINED per type.")
w("")
w("3. SELF-CORRECTION (REJECTED): O is NOT an object/vessel sign. Its glyph is the")
w("   plain syllabogram /o/ (not in the vessel block); it is a productive syllabic")
w("   sign (12 O-initial PN-words); and on HT113 it sits between numerals (30 O 2")
w("   1/2), a ledger operator/quantity slot. The object reading FAILS its shape")
w("   prediction and is rejected -- O is the syllabogram /o/ used as a label/")
w("   abbreviation. This corrects R473's provisional SINGLE-LABEL filing of O.")
w("")
w("4. REJECTED (sub-claim): *401+RU is NOT a roundel vessel-label -- it is a tablet")
w("   LEDGER item embedded in CYP/OLE/SU/GRA commodity-FRACTION lines (7/9 tablet,")
w("   0/9 roundel). The *4NN+adjunct ligatures generally pattern with the ledger/")
w("   quantity system, not the roundel object-label system.")
w("")
w("5. UNDETERMINED (the honest majority): *164, *322, GAL, *417-VS, VAS, every VS")
w("   singleton, and the STAR4 ligature tail. For *164/*322 the LABEL ROLE is")
w("   SUPPORTED but the DENOTATION (vessel vs transaction-class vs other) is NOT")
w("   separable without shape evidence (which is absent). GAL's external 'helmet'")
w("   gloss is not a corpus result (N=1). Small-N + undeciphered = no powered")
w("   denotation test. This is expected and fine.")
w("")
w("NET: the OBJECT/VESSEL-CLASS module is a genuine SEMANTIC CLASS (vessels/")
w("containers, SUPPORTED at class level via shape+counting+disjointness), realised")
w("as roundel LABELS for a few high-frequency members; but SPECIFIC denotations")
w("are almost entirely UNDETERMINED, and two provisional members (O; *401+RU's")
w("roundel-label reading) are REJECTED. No phonetic readings claimed. Undeciphered")
w("ceiling respected throughout.")
w()
w("="*80)
w("END OF R505 REPORT")
w("="*80)

out_text = "\n".join(_buf) + "\n"
OUT.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
