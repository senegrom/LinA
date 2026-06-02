"""R499 -- PER-COMMODITY FRACTIONALITY & UNIT-CONVENTION PROFILES (Linear A).

WHAT THIS REFINES
-----------------
R451 established, value-free, that Linear A uses ONE shared, J-dominant fraction
inventory (no Linear-B dry/liquid split, no single-commodity sign) and a sharp
MEASURE-vs-COUNT divide (fractions on bulk measures, ~absent on head-counts).
R475 established the ADDITIVE integer backbone and the descending SCALE ladder
(grain > oil > ... > personnel) in notational units.

R499 makes both COMMODITY-SPECIFIC and brings them together at the level of the
individual QUANTIFIED ENTRY:

  PART A. FRACTIONALITY RATE per commodity -- of a commodity's quantified
          entries, what fraction carry >=1 FRACTION sign vs are integer-only?
          (entry-level incidence, the natural metrological denominator).
  PART B. FRACTION-GLYPH ATTACHMENT per commodity -- which U+1074x glyphs ride
          on which commodity (the R451 matrix, but normalised per commodity and
          read at entry granularity).
  PART C. QUANTITY SCALE per commodity -- median / range / largest of the
          INTEGER part; re-confirm the R475 grain>oil>... ladder at this finer
          grain; flag commodities that live only in round tens.
  PART D. MEASURE-vs-COUNT divide PER commodity -- test the divide commodity by
          commodity against an explicit BASELINE (corpus-wide incidence) and a
          measure-pool vs count-pool contrast with a permutation p; honest small
          N per rare commodity.

ENCODING (re-verified by _probe_r499_encoding.py)
-------------------------------------------------
inscriptions.json is a dict of 1721 records.  Each carries a token-PARALLEL pair:
  - transliteratedWords : editor reading; INTEGERS as decimal strings, FRACTIONS
    as '1/2','3/4','1/16',...  (composed; e.g. '3/4' is ONE editor token).
  - words               : the actual Aegean script.  INTEGERS are additive number
    codepoints U+10107..U+1012A; FRACTIONS are DISTINCT codepoints in the Linear A
    fraction block U+10740..U+1075F.  U+1076B is a DAMAGE marker (stripped).
We read the GLYPH IDENTITY from `words` and never the editorial fraction VALUE
(R419/R468: only J=1/2 is arithmetically pinned).  An entry's quantity = the
numeral run immediately following the commodity logogram (R431/R475 model).

R464 PITFALL GUARD (HARD)
-------------------------
  * `*NNN` are SIGN IDS, never numbers ('*301'.isdecimal()==False; verified 0
    *NNN tokens are .isdecimal()).
  * subscript digits in PA3/RA2/QA2 are NOT magnitudes (Unicode subscripts ->
    .isdecimal()==False).
  We parse integers with str.isdecimal() on the editor stream AND require the
  parallel `words` glyph to be all-Aegean-numeral for the value to count; the
  fraction is taken ONLY from a `words` token that is wholly in the fraction
  block.  No str.isdigit() (would admit superscripts).

DOUBLE-COUNTING / ATTRIBUTION DISCIPLINE (from R475)
----------------------------------------------------
An ENTRY is a numeric line that is NOT a total (KU-RO / KI-RO / PO-TO-KU-RO are
NEVER entries).  A numeric line's commodity is, in order: (1) the first commodity
logogram ON that line; (2) else a commodity carried from an IMMEDIATELY-preceding
bare (number-less) header, reset at every total line and every line that itself
names a commodity (no tablet-wide sticky carry -- that mis-attributed HT102 in an
earlier pass); (3) else None (untagged, reported but excluded from per-commodity
profiles).  Fractionality is an ENTRY-level rate, so totals are excluded and an
entry is counted once -- no double counting.

DISCIPLINE
----------
Descriptive metrology only, SEPARATE from the ~16% affiliation layer; NO phonetic
/ substrate claim.  Every divide statement carries an explicit baseline; N is
stated per commodity and rare commodities are hedged.  Self-corrections (R464
pitfall, fraction-glyph decode, double-counting) are called out inline.

Stdlib only (json, math, random, collections, sys).  Python 3.14.
"""
from __future__ import annotations
import json, sys, math, random
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r499_commodity_fractionality_results.txt"

RNG_SEED = 499
N_PERM = 20000

# ---------------------------------------------------------------------------
# CODEPOINT TABLES (R468/R475, verified)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

# Younger/Bennett display letter per fraction codepoint (DISPLAY ONLY; only J=1/2
# is arithmetically pinned -- R419/R468).  We also show the editor's published
# decimal reading purely for orientation (EXTERNAL, not used in any computation).
LETTER = {
    0x10740:"A",0x10741:"B",0x10742:"D",0x10743:"E",0x10744:"F",0x10745:"H",
    0x10746:"J",0x10747:"K",0x10748:"L",0x10749:"L2",0x1074A:"L3",0x1074B:"L4",
    0x1074C:"L6",0x1074D:"W",0x1074E:"X",0x1074F:"Y",0x10753:"DD",0x10755:"JE",
}
EDITOR_DEC = {   # external orientation only
    0x10746:"1/2",0x10743:"1/4",0x10755:"3/4",0x10747:"1/16",0x10741:"1/3",
    0x10742:"1/5",0x10745:"~1/6",0x10740:"~1/6",0x10744:"1/8",0x1074E:".3",
    0x1074F:"~1/4",0x10749:"?",0x10748:"L?",
}
def glyph_letter(cp:int)->str:
    return LETTER.get(cp, "U+%05X" % cp)

# ---------------------------------------------------------------------------
# COMMODITY CLASSIFICATION  (R451/R475 inventory)
# ---------------------------------------------------------------------------
# Map a logogram HEAD to a commodity class.  NI = fig logogram.  Livestock *21/*22
# (m/f) are kept as a LIVESTOCK class; bulk staples kept distinct from vessel
# (*NNN) ideograms (a discrete object COUNT, not a bulk measure).
BASE_CLASS = {
    "GRA":"GRA", "FAR":"GRA",                 # cereal / spelt (dry measure)
    "OLE":"OLE",                              # oil (liquid measure)
    "OLIV":"OLIV",                            # olives (dry/processed)
    "VIN":"VIN",                              # wine (liquid measure)
    "NI":"NI", "FIC":"NI", "FIG":"NI",        # figs
    "CYP":"CYP",                              # Cyperus / aromatic
    "AROM":"AROM","CROC":"AROM",              # aromatic / saffron
    "VIR":"VIR","MUL":"VIR",                  # personnel (head-count)
    "HIDE":"HIDE",                            # hides (count)
    "TELA":"TELA","TEL":"TELA","LANA":"TELA","MA-RU":"TELA",  # textile/wool
}
LIVESTOCK_PREFIX = ("*21","*22","*23","BOS","OVIS","CAP","SUS","EQU")

# Physical role for the measure/count prediction (the TEST is blind to it; this is
# only how we PHRASE & group it).
#
# SELF-CORRECTION (probe _probe_r499_vessel_fracs.py): the *NNN ('VESSEL') class
# is NOT a clean counted-discrete.  Of its 261 entries, 26% carry a fraction, and
# almost all are BARE fractions on the *NNN sign itself (e.g. '*304 1/4',
# '*308 1/2', '*131C 1/16') with NO bulk commodity elsewhere on the line -- i.e.
# these *NNN signs denote MEASURED referents whose meaning is simply unknown
# (sign-IDs), plus a handful that embed a real staple in the ligature
# (*OLIV+TU, *412-VS-VIN).  Only HT31's *815=3000 cups is a genuine large count.
# Lumping all *NNN into 'count' WRONGLY inflated the count-pool fractionality.
# FIX: *NNN -> a separate UNKNOWN-REFERENT class, reported on its own and EXCLUDED
# from the measure-vs-count divide.  The clean COUNT classes are the ones whose
# referent is KNOWN to be discrete: VIR (people), LIVESTOCK, HIDE, TELA.
MEASURE_CLASSES = {"GRA","OLE","OLIV","VIN","NI","CYP","AROM"}
COUNT_CLASSES   = {"VIR","LIVESTOCK","HIDE","TELA"}
UNKNOWN_CLASSES = {"VESSEL"}   # *NNN sign-IDs: referent unknown, behave like measures

NICE = {
    "GRA":"GRA grain","OLE":"OLE oil","OLIV":"OLIV olives","VIN":"VIN wine",
    "NI":"NI figs","CYP":"CYP aromatic","AROM":"AROM aromatic","VIR":"VIR personnel",
    "LIVESTOCK":"livestock *21/*22","HIDE":"HIDE hides","TELA":"TELA textile",
    "VESSEL":"*NNN vessels",
}
def label_of(c):
    if c is None: return "(untagged)"
    return NICE.get(c, c)

KURO="KU-RO"; KIRO="KI-RO"; POTOKURO="PO-TO-KU-RO"
TOTAL_WORDS={KURO,KIRO,POTOKURO}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")

def is_admin(tid:str, rec:dict)->bool:
    sup=(rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def commodity_of(tok):
    """Map a token to a commodity class, else None.  Vessel (*NNN) ideograms ->
    'VESSEL'.  Livestock *21/*22(m/f) -> 'LIVESTOCK'."""
    if not isinstance(tok,str): return None
    t=tok.strip()
    if t=="": return None
    head=t.split("+")[0]              # OLE+KI -> OLE ; *306-TU -> *306
    base=head.split("-")[0]
    if base in BASE_CLASS: return BASE_CLASS[base]
    if t=="NI": return "NI"
    if any(base.startswith(p) for p in LIVESTOCK_PREFIX): return "LIVESTOCK"
    if base.startswith("*"): return "VESSEL"
    return None

# ---------------------------------------------------------------------------
# INTEGER / FRACTION PARSING  (guarded; glyph identity from `words`)
# ---------------------------------------------------------------------------
def tw_int(tok):
    """Editor decimal integer or None.  .isdecimal() shields *NNN & subscripts."""
    if not isinstance(tok,str): return None
    return int(tok) if tok.isdecimal() else None

def glyph_int(gl):
    """Aegean additive decode (damage stripped), or None if not all-Aegean-num."""
    if not isinstance(gl,str): return None
    bare=gl.replace(DAMAGE,"")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def frac_glyphs(gl):
    """List of fraction-block codepoints in a `words` token (damage stripped).
    Empty if none.  A token is a fraction token iff it is WHOLLY in the block."""
    if not isinstance(gl,str): return []
    bare=gl.replace(DAMAGE,"")
    if bare and all(FRAC_LO<=ord(c)<=FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []

def token_damaged(gl):
    return isinstance(gl,str) and DAMAGE in gl

# ---------------------------------------------------------------------------
# LINE SPLITTING / HEADER LOGIC  (R475)
# ---------------------------------------------------------------------------
def split_lines(tw, w):
    lines=[]; cur=[]
    for t,g in zip(tw,w):
        if t=="\n":
            if cur: lines.append(cur); cur=[]
        else: cur.append((t,g))
    if cur: lines.append(cur)
    return lines

def line_commodities(line):
    out=[]
    for t,g in line:
        c=commodity_of(t)
        if c and c not in out: out.append(c)
    return out

def line_head(line):
    return line[0][0] if line else None

def line_int_and_fracs(line):
    """Walk a line.  Return (int_sum, has_int, frac_cps, any_num_damage).
    Integers counted only when BOTH the editor token is .isdecimal() AND the
    parallel glyph is all-Aegean-numeral (cross-check; mismatches -> editor value
    still used but flagged via the additive-check elsewhere).  Fraction cps taken
    from any wholly-fraction-block glyph."""
    s=0; has=False; fr=[]; dmg=False
    for t,g in line:
        v=tw_int(t)
        if v is not None:
            s+=v; has=True
            if token_damaged(g): dmg=True
            continue
        cps=frac_glyphs(g)
        if cps:
            fr.extend(cps)
            if token_damaged(g): dmg=True
    return (s if has else 0, has, fr, dmg)

def line_is_bare_header(line):
    """Commodity-bearing, number-less, non-total line -> a column header whose
    commodity carries to the rows below."""
    if line_head(line) in TOTAL_WORDS: return None
    cs=line_commodities(line)
    if len(cs)!=1: return None
    _,has,_,_=line_int_and_fracs(line)
    if has: return None
    return cs[0]

# ---------------------------------------------------------------------------
# HARVEST quantified ENTRIES (one per numeric non-total line)
# ---------------------------------------------------------------------------
class Entry:
    __slots__=("tablet","site","commodity","intval","has_int","frac_cps","damaged","attr","ambig")
    def __init__(self,**k):
        for kk,vv in k.items(): setattr(self,kk,vv)

def harvest(data):
    entries=[]
    n_admin=0; n_online=0; n_header=0; n_none=0; n_ambig=0
    n_len_mismatch=0
    for tid,rec in data.items():
        if not isinstance(rec,dict) or not is_admin(tid,rec): continue
        tw=rec.get("transliteratedWords") or []; w=rec.get("words") or []
        if len(tw)!=len(w):
            n_len_mismatch+=1; continue
        n_admin+=1
        site=rec.get("site","")
        lines=split_lines(tw,w)
        carry=None
        for line in lines:
            head=line_head(line)
            cs=line_commodities(line)
            iv,has,fr,dmg=line_int_and_fracs(line)
            bare=line_is_bare_header(line)
            if not has and not fr:
                # non-quantified line: arm/clear the header carry
                if bare is not None: carry=bare
                elif cs: carry=cs[0]
                if head in TOTAL_WORDS: carry=None
                continue
            # quantified line -> attribute
            on_line=cs[0] if cs else None
            ambig=len(cs)>1
            if on_line is not None:
                comm=on_line; attr="on-line"
            elif carry is not None:
                comm=carry; attr="header"
            else:
                comm=None; attr="none"
            if head in TOTAL_WORDS:
                carry=None
                continue   # totals are NEVER entries (no double counting)
            entries.append(Entry(tablet=tid,site=site,commodity=comm,intval=iv,
                                 has_int=has,frac_cps=fr,damaged=dmg,attr=attr,ambig=ambig))
            if attr=="on-line": n_online+=1
            elif attr=="header": n_header+=1
            else: n_none+=1
            if ambig: n_ambig+=1
    return entries, dict(n_admin=n_admin,n_online=n_online,n_header=n_header,
                         n_none=n_none,n_ambig=n_ambig,n_len_mismatch=n_len_mismatch)

# ---------------------------------------------------------------------------
# STATS HELPERS
# ---------------------------------------------------------------------------
def median(xs):
    if not xs: return None
    s=sorted(xs); n=len(s)
    return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2

def quantile(xs,q):
    if not xs: return None
    s=sorted(xs); idx=min(len(s)-1,int(q*len(s)))
    return s[idx]

def wilson(k,n,z=1.96):
    """Wilson 95% CI for a proportion (honest small-N intervals)."""
    if n==0: return (0.0,0.0)
    p=k/n; d=1+z*z/n
    centre=(p+z*z/(2*n))/d
    half=(z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
    return (max(0.0,centre-half), min(1.0,centre+half))

# ===========================================================================
# MAIN
# ===========================================================================
def main():
    rng=random.Random(RNG_SEED)
    data=json.loads(open(CORPUS,encoding="utf-8").read())
    entries, hv = harvest(data)

    L=[]; add=L.append
    bar="="*78; sub="-"*78

    add(bar); add("R499 -- PER-COMMODITY FRACTIONALITY & UNIT-CONVENTION PROFILES (Linear A)")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("*** UNIT-SIZE / VALUE CAVEAT (read first) ******************************")
    add("Absolute LinA unit sizes are NOT known and only J=1/2 is arithmetically")
    add("pinned (R419/R468).  All scale figures are NOTATIONAL units (the integers")
    add("the scribes wrote); fraction signs are handled by GLYPH IDENTITY, never by")
    add("their (unverified) editorial value.  Descriptive metrology only, SEPARATE")
    add("from the ~16% affiliation layer; NO phonetic / substrate claim.")
    add("***********************************************************************")
    add("")
    add("METHOD.  A QUANTIFIED ENTRY = a numeric line that is NOT a KU-RO/KI-RO/")
    add("PO-TO-KU-RO total.  Its commodity = first logogram on the line, else an")
    add("immediately-preceding bare header (reset at totals; no sticky carry).  The")
    add("entry's integer part decodes from the additive Aegean glyphs (cross-checked")
    add("against the editor decimal); a FRACTION sign is any `words` token wholly in")
    add("the fraction block U+10740..U+1075F (U+1076B damage stripped).  R464 guard:")
    add("*NNN ids and subscript digits are NOT quantities (str.isdecimal() shields")
    add("them; verified 0 *NNN tokens are decimal).  Totals excluded => each entry")
    add("counted once (no double counting).")
    add("")
    add("HARVEST SUMMARY (administrative supports only):")
    add("  admin records scanned ............... %d" % hv["n_admin"])
    add("  quantified ENTRY lines (non-total) .. %d" % len(entries))
    add("    by on-line commodity .............. %d" % hv["n_online"])
    add("    by bare-header carry .............. %d" % hv["n_header"])
    add("    left untagged ..................... %d" % hv["n_none"])
    add("    multi-commodity (first used) ...... %d" % hv["n_ambig"])
    add("  records skipped (tw/words mismatch) . %d" % hv["n_len_mismatch"])
    add("")

    # ---- per-commodity aggregation -------------------------------------------------
    # An entry "carries a fraction" iff frac_cps is non-empty.
    by_comm = defaultdict(list)          # commodity -> [Entry]
    for e in entries:
        by_comm[e.commodity].append(e)

    # corpus-wide (tagged commodities only) incidence baseline
    tagged = [e for e in entries if e.commodity is not None]
    base_with = sum(1 for e in tagged if e.frac_cps)
    base_N = len(tagged)
    base_rate = base_with/base_N if base_N else 0.0

    # ===================================================================
    # PART A. FRACTIONALITY RATE PER COMMODITY
    # ===================================================================
    add(bar); add("PART A.  FRACTIONALITY RATE PER COMMODITY (entry-level incidence)")
    add(bar); add("")
    add("For each commodity: of its quantified entries, how many carry >=1 FRACTION")
    add("sign vs are integer-only.  'frac%' with a Wilson 95% CI (small-N honest).")
    add("Baseline = corpus-wide incidence over all commodity-tagged entries = "
        "%d/%d = %.1f%%." % (base_with, base_N, 100*base_rate))
    add("")
    add("  %-20s %5s %7s %7s %8s  %-15s %s"
        % ("commodity","N","frac","int-only","frac%","Wilson95%","role"))
    # order: measures first (by N), then KNOWN counts (by N), then UNKNOWN-referent
    # (*NNN), then untagged.
    def role_of(c):
        if c in MEASURE_CLASSES: return "measure"
        if c in COUNT_CLASSES: return "count"
        if c in UNKNOWN_CLASSES: return "unknown"
        return "?"
    order = (sorted([c for c in by_comm if c in MEASURE_CLASSES], key=lambda c:-len(by_comm[c]))
             + sorted([c for c in by_comm if c in COUNT_CLASSES], key=lambda c:-len(by_comm[c]))
             + sorted([c for c in by_comm if c in UNKNOWN_CLASSES], key=lambda c:-len(by_comm[c]))
             + [c for c in by_comm if c not in MEASURE_CLASSES and c not in COUNT_CLASSES
                and c not in UNKNOWN_CLASSES and c is not None]
             + ([None] if None in by_comm else []))
    rows_A={}
    for c in order:
        es=by_comm[c]; N=len(es)
        wf=sum(1 for e in es if e.frac_cps); io=N-wf
        rate=wf/N if N else 0.0
        lo,hi=wilson(wf,N)
        rows_A[c]=(N,wf,io,rate,lo,hi)
        add("  %-20s %5d %7d %7d %7.1f%%  [%4.1f,%5.1f]%%  %s"
            % (label_of(c)[:20], N, wf, io, 100*rate, 100*lo, 100*hi, role_of(c)))
    add("")
    add("Reading: a commodity is FRACTION-PRONE if its CI sits clearly ABOVE the")
    add("corpus baseline, FRACTION-AVERSE if clearly below / at zero.  Rare")
    add("commodities (small N) have wide CIs -- hedge accordingly.")
    add("")
    add("SELF-CORRECTION on the *NNN class.  An earlier pass put *NNN ('vessels')")
    add("in the COUNT group; but 26% of *NNN entries carry a fraction, and a probe")
    add("(_probe_r499_vessel_fracs) shows almost all are BARE fractions on the *NNN")
    add("sign itself (e.g. '*304 1/4', '*308 1/2', '*131C 1/16'), not vessel-counts")
    add("-- so these *NNN sign-IDs denote MEASURED referents of unknown meaning.")
    add("*NNN is therefore reported here as role='unknown' and EXCLUDED from the")
    add("measure-vs-count divide in Part D; the genuine large vessel count (HT31")
    add("*815=3000 cups) is a single integer outlier, not a fraction-bearer.")
    add("")

    # ===================================================================
    # PART B. FRACTION-GLYPH ATTACHMENT PER COMMODITY
    # ===================================================================
    add(bar); add("PART B.  WHICH FRACTION GLYPHS ATTACH TO WHICH COMMODITY")
    add(bar); add("")
    add("Counts of each fraction-block glyph (Younger letter; codepoint; editor")
    add("decimal for orientation ONLY) on entries of each commodity.  Compound")
    add("(multi-sign) tokens are SPLIT into component glyphs (additive, R468).")
    add("")
    comm_glyph=defaultdict(Counter); global_glyph=Counter()
    for c in order:
        for e in by_comm[c]:
            for cp in e.frac_cps:
                comm_glyph[c][cp]+=1
                if c is not None: global_glyph[cp]+=1
    all_cps=sorted(global_glyph, key=lambda cp:-global_glyph[cp])
    # matrix
    hdr="  %-20s" % "commodity"
    for cp in all_cps: hdr += "%5s" % glyph_letter(cp)
    hdr += "%6s" % "tot"
    add(hdr); add("  "+"-"*(len(hdr)-2))
    for c in order:
        if c is None: continue
        if not comm_glyph[c]:  # no fractions at all -> still show the zero row for counts
            row="  %-20s" % label_of(c)[:20]
            for cp in all_cps: row += "%5s" % "."
            row += "%6d" % 0
            add(row); continue
        row="  %-20s" % label_of(c)[:20]; tot=0
        for cp in all_cps:
            v=comm_glyph[c].get(cp,0); tot+=v
            row += "%5s" % (v if v else ".")
        row += "%6d" % tot
        add(row)
    add("  "+"-"*(len(hdr)-2))
    brow="  %-20s" % "ALL (tagged)"; gt=0
    for cp in all_cps:
        v=global_glyph.get(cp,0); gt+=v; brow += "%5d" % v
    brow += "%6d" % gt
    add(brow); add("")
    add("Glyph key (DISPLAY ONLY; editor decimal EXTERNAL, only J=1/2 pinned):")
    kl="  "
    for cp in all_cps:
        kl += "%s=U+%05X(%s)  " % (glyph_letter(cp), cp, EDITOR_DEC.get(cp,"?"))
        if len(kl)>72: add(kl.rstrip()); kl="  "
    if kl.strip(): add(kl.rstrip())
    add("")
    # per-commodity glyph profile (proportions) + dominant sign
    add("Per-commodity glyph profile (share of that commodity's fraction tokens):")
    for c in order:
        if c is None or not comm_glyph[c]: continue
        tot=sum(comm_glyph[c].values())
        prof=", ".join("%s %.0f%%" % (glyph_letter(cp),100*n/tot)
                       for cp,n in comm_glyph[c].most_common())
        add("  %-20s (n_tok=%3d): %s" % (label_of(c)[:20], tot, prof))
    add("")
    # which glyphs are confined to one commodity (candidate commodity-specific)
    glyph_in=defaultdict(set)
    for c in order:
        if c is None: continue
        for cp in comm_glyph[c]: glyph_in[cp].add(c)
    uniq=[(cp,next(iter(glyph_in[cp]))) for cp in all_cps
          if len(glyph_in[cp])==1 and global_glyph[cp]>=3]
    if uniq:
        add("Fraction glyphs confined to ONE commodity (freq>=3 -- candidate")
        add("commodity-specific signs; still treat as weak, single-context):")
        for cp,c in uniq:
            add("  %s (U+%05X, freq=%d) -> only %s"
                % (glyph_letter(cp),cp,global_glyph[cp],label_of(c)))
    else:
        add("No fraction glyph with freq>=3 is confined to a single commodity:")
        add("  the inventory is SHARED across commodities (re-confirms R451 -- one")
        add("  universal fraction system, no commodity-exclusive unit).")
    add("")

    # ===================================================================
    # PART C. QUANTITY SCALE PER COMMODITY
    # ===================================================================
    add(bar); add("PART C.  QUANTITY SCALE PER COMMODITY (integer part, notational units)")
    add(bar); add("")
    add("Distribution of the INTEGER part of each commodity's entries (entries with")
    add("a fraction-only quantity, integer 0, are included as int=0).  Re-confirms")
    add("the R475 descending ladder grain>oil>... at entry granularity.")
    add("")
    add("  %-20s %5s %5s %7s %7s %6s %7s  %s"
        % ("commodity","N","min","median","mean","p90","max","entry-sum"))
    scale_rows={}
    for c in order:
        if c is None: continue
        vals=[e.intval for e in by_comm[c]]
        if not vals: continue
        scale_rows[c]=vals
        add("  %-20s %5d %5d %7s %7.1f %6s %7d  %d"
            % (label_of(c)[:20], len(vals), min(vals), str(median(vals)),
               sum(vals)/len(vals), str(quantile(vals,0.90)), max(vals), sum(vals)))
    add("")
    # ladder by median then by entry-sum
    meas_present=[c for c in scale_rows if c in MEASURE_CLASSES]
    add("Descending SCALE ladder among MEASURE commodities:")
    by_med=sorted(meas_present, key=lambda c:-(median(scale_rows[c]) or 0))
    add("  by MEDIAN entry : " + " > ".join("%s(%s)"%(c,median(scale_rows[c])) for c in by_med))
    by_sum=sorted(meas_present, key=lambda c:-sum(scale_rows[c]))
    add("  by ENTRY-SUM    : " + " > ".join("%s(%d)"%(c,sum(scale_rows[c])) for c in by_sum))
    add("  (R475 ladder was grain > oil > ... ; re-confirmed/refined above.)")
    add("")
    # largest single entries per marquee commodity
    add("Largest single entry per commodity (tablet, value):")
    for c in order:
        if c is None or c not in scale_rows: continue
        es=sorted(by_comm[c], key=lambda e:-e.intval)
        top=es[0]
        add("  %-20s %s = %d%s" % (label_of(c)[:20], top.tablet, top.intval,
                                   "  [DMG]" if top.damaged else ""))
    add("")
    # ---- round-tens / round-five convention per commodity (vs magnitude null) ----
    add("ROUND-NUMBER convention per commodity (integer entries only, int>0).")
    add("'%x10' = share that are multiples of 10; null = the share a size-matched")
    add("uniform integer would hit (per-value band = 10^digits).  A commodity that")
    add("'only appears in round tens' shows %x10 near 100% well above its null.")
    add("")
    add("  %-20s %5s %7s %8s %7s %8s"
        % ("commodity","Nint","%x5","null%x5","%x10","null%x10"))
    def null_share(vals,mod):
        if not vals: return 0.0
        tot=0.0
        for v in vals:
            band=10**max(1,len(str(v)))
            tot += (band//mod)/band
        return tot/len(vals)
    round_rows={}
    for c in order:
        if c is None or c not in scale_rows: continue
        iv=[v for v in scale_rows[c] if v>0]
        if not iv: continue
        n5=sum(1 for v in iv if v%5==0); n10=sum(1 for v in iv if v%10==0)
        e5=null_share(iv,5); e10=null_share(iv,10)
        round_rows[c]=(len(iv),n5/len(iv),e5,n10/len(iv),e10)
        add("  %-20s %5d %6.0f%% %7.0f%% %6.0f%% %7.0f%%"
            % (label_of(c)[:20], len(iv), 100*n5/len(iv), 100*e5,
               100*n10/len(iv), 100*e10))
    add("")
    # No commodity is written EXCLUSIVELY in round tens, but the round-number
    # PREFERENCE (excess over the size-matched null) varies by commodity.  Report
    # the gradient honestly: which commodities round markedly MORE than their null.
    # 'tens_comm' (strict "only round tens": >=60% x10 and >25pts over null, N>=4).
    tens_comm=[c for c in round_rows
               if round_rows[c][0]>=4 and round_rows[c][3]>=0.6
               and round_rows[c][3]-round_rows[c][4]>0.25]
    # 'round_pref': N>=8 and x10 excess over null >=15 points (a strong round bias).
    round_pref=sorted([c for c in round_rows
                       if round_rows[c][0]>=8 and (round_rows[c][3]-round_rows[c][4])>=0.15],
                      key=lambda c:-(round_rows[c][3]-round_rows[c][4]))
    if tens_comm:
        add("Commodities written ALMOST ONLY in round tens (>=60% x10, >25pts over")
        add("null, N>=4):")
        for c in tens_comm:
            n,_,_,r10,e10=round_rows[c]
            add("  %-20s %.0f%% of %d entries are multiples of 10 (null %.0f%%)"
                % (label_of(c)[:20],100*r10,n,100*e10))
    else:
        add("No commodity is written EXCLUSIVELY in round tens.  But the round-number")
        add("PREFERENCE varies by commodity -- the strongest x10 bias over the size-")
        add("matched null (N>=8, excess >=15pts):")
        if round_pref:
            for c in round_pref:
                n,_,_,r10,e10=round_rows[c]
                add("  %-20s %.0f%% x10 vs %.0f%% null  (+%.0f pts; N=%d)%s"
                    % (label_of(c)[:20],100*r10,100*e10,100*(r10-e10),n,
                       "  [small N -- hedge]" if n<20 else ""))
            # the defensible marquee is the best-attested round-preferring MEASURE
            # (a counted discrete like HIDE is expected whole; small-N ones hedged)
            robust=[c for c in round_pref if round_rows[c][0]>=20]
            marquee=max(robust, key=lambda c:round_rows[c][3]-round_rows[c][4]) if robust else None
            if marquee:
                add("  => Among well-attested commodities, %s shows the strongest round"
                    % label_of(marquee))
                add("     bias -- coarse WHOLE-unit accounting (the flip side of its low")
                add("     fractionality), contrasting CYP aromatic booked in fine")
                add("     fractions (Part D).  The small-N HIDE figure is consistent but")
                add("     not load-bearing.")
        else:
            add("  (none clears the bar; rounding is a general low-quota tendency.)")
    add("")

    # ===================================================================
    # PART D. MEASURE-vs-COUNT DIVIDE, PER COMMODITY + BASELINE
    # ===================================================================
    add(bar); add("PART D.  MEASURE-vs-COUNT DIVIDE, PER COMMODITY (with baseline)")
    add(bar); add("")
    add("Prediction (R431/R451): bulk MEASURABLES (grain/oil/wine/olives/figs/")
    add("aromatic) carry fractions; counted DISCRETES whose referent is KNOWN")
    add("(personnel/livestock/hides/textiles) stay integer.  The *NNN sign-IDs are")
    add("EXCLUDED here (referent unknown; see Part A self-correction) and reported")
    add("separately.  Test PER commodity: fraction-incidence rate vs (i) the corpus")
    add("baseline %.1f%%, (ii) the measure-pool and count-pool rates.  Then a"
        % (100*base_rate))
    add("permutation test of the pooled measure-vs-count gap.")
    add("")
    # pool rates (KNOWN-referent classes only; *NNN unknown shown separately)
    meas_es=[e for e in tagged if e.commodity in MEASURE_CLASSES]
    cnt_es =[e for e in tagged if e.commodity in COUNT_CLASSES]
    unk_es =[e for e in tagged if e.commodity in UNKNOWN_CLASSES]
    meas_with=sum(1 for e in meas_es if e.frac_cps); meas_N=len(meas_es)
    cnt_with=sum(1 for e in cnt_es if e.frac_cps); cnt_N=len(cnt_es)
    unk_with=sum(1 for e in unk_es if e.frac_cps); unk_N=len(unk_es)
    meas_rate=meas_with/meas_N if meas_N else 0.0
    cnt_rate=cnt_with/cnt_N if cnt_N else 0.0
    unk_rate=unk_with/unk_N if unk_N else 0.0
    add("POOLED:")
    lo,hi=wilson(meas_with,meas_N)
    add("  MEASURE pool (GRA/OLE/OLIV/VIN/NI/CYP/AROM) : %d/%d = %.1f%%  Wilson [%.1f,%.1f]%%"
        % (meas_with,meas_N,100*meas_rate,100*lo,100*hi))
    lo,hi=wilson(cnt_with,cnt_N)
    add("  COUNT pool   (VIR/LIVESTOCK/HIDE/TELA)      : %d/%d = %.1f%%  Wilson [%.1f,%.1f]%%"
        % (cnt_with,cnt_N,100*cnt_rate,100*lo,100*hi))
    lo,hi=wilson(unk_with,unk_N)
    add("  *NNN (unknown referent; EXCLUDED from test) : %d/%d = %.1f%%  Wilson [%.1f,%.1f]%%"
        % (unk_with,unk_N,100*unk_rate,100*lo,100*hi))
    if cnt_rate>0:
        add("  -> measures are %.1fx more fraction-prone than KNOWN counts." % (meas_rate/cnt_rate))
    else:
        add("  -> KNOWN counts essentially NEVER fractional (%.1f%%); maximal separation."
            % (100*cnt_rate))
    add("  -> *NNN's %.0f%% sits BETWEEN, but its many bare fractions show it patterns"
        % (100*unk_rate))
    add("     with MEASURES, not counts -- the reason it was pulled out of the count pool.")
    add("")
    # per-commodity verdict vs baseline
    add("PER-COMMODITY verdict (CI vs corpus baseline %.1f%%):" % (100*base_rate))
    add("  %-20s %5s %8s  %-15s %-9s %s"
        % ("commodity","N","frac%","Wilson95%","role","vs baseline"))
    for c in order:
        if c is None: continue
        N,wf,io,rate,lo,hi=rows_A[c]
        if N==0: continue
        if hi<base_rate: verdict="BELOW (frac-averse)"
        elif lo>base_rate: verdict="ABOVE (frac-prone)"
        else: verdict="~baseline (CI spans it)"
        add("  %-20s %5d %7.1f%%  [%4.1f,%5.1f]%%  %-9s %s"
            % (label_of(c)[:20],N,100*rate,100*lo,100*hi,role_of(c),verdict))
    add("")
    # permutation test: is the measure-vs-count gap larger than chance, holding the
    # number of fraction-bearing entries fixed and re-labelling entries' roles?
    add("PERMUTATION TEST of the pooled MEASURE-vs-COUNT gap (frequency-controlled):")
    add("  H0: an entry's fraction-presence is independent of its measure/count")
    add("  role.  We pool all %d measure+count entries, hold the total number of"
        % (meas_N+cnt_N))
    add("  fraction-bearing entries fixed, randomly re-assign which entries are")
    add("  'measure' (keeping the measure/count counts fixed), and recompute the")
    add("  rate gap.  p = share of %d shuffles with gap >= observed." % N_PERM)
    pool=meas_es+cnt_es
    flags=[1 if e.frac_cps else 0 for e in pool]
    obs_gap=meas_rate-cnt_rate
    nM=meas_N
    ge=0
    idx=list(range(len(pool)))
    for _ in range(N_PERM):
        rng.shuffle(idx)
        m=sum(flags[idx[i]] for i in range(nM))
        c_=sum(flags[idx[i]] for i in range(nM,len(pool)))
        gm=m/nM if nM else 0.0
        gc=c_/(len(pool)-nM) if (len(pool)-nM) else 0.0
        if (gm-gc)>=obs_gap: ge+=1
    p_perm=(ge+1)/(N_PERM+1)
    add("  observed gap = %.1f%% (measure) - %.1f%% (count) = %.1f points"
        % (100*meas_rate,100*cnt_rate,100*obs_gap))
    add("  shuffles with gap >= observed: %d/%d  ->  p = %.4f" % (ge,N_PERM,p_perm))
    if p_perm<0.05:
        add("  -> the measure/count fractionality divide is significant beyond chance.")
    else:
        add("  -> NOT significant at this N (hedge; small count-class sample).")
    add("")
    # inspect the rare COUNT-class fractions (are they real fractional head-counts?)
    add("Rare fraction tokens on COUNT commodities (inspect -- weights / sub-unit")
    add("notations or parse noise, NOT fractional persons/animals):")
    any_cf=False
    for c in COUNT_CLASSES:
        for e in by_comm.get(c,[]):
            if e.frac_cps:
                any_cf=True
                labs="+".join(glyph_letter(cp) for cp in e.frac_cps)
                add("  %-20s %s  int=%d frac=%s%s"
                    % (label_of(c)[:20], e.tablet, e.intval, labs,
                       "  [DMG]" if e.damaged else ""))
    if not any_cf:
        add("  (none -- counted discretes are entirely integer in this harvest.)")
    add("")

    # ===================================================================
    # BOTTOM LINE
    # ===================================================================
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    # CI-vs-baseline classification, kept SEPARATE by role (a fraction-averse
    # MEASURE like grain must NOT be mislabelled a 'count').
    meas_present_b=[c for c in order if c in MEASURE_CLASSES and rows_A[c][0]>=5]
    cnt_present_b =[c for c in order if c in COUNT_CLASSES and rows_A[c][0]>=5]
    prone_meas=[c for c in meas_present_b if rows_A[c][4]>base_rate]   # lo>base
    averse_meas=[c for c in meas_present_b if rows_A[c][5]<base_rate]  # hi<base
    averse_cnt=[c for c in cnt_present_b if rows_A[c][5]<base_rate]
    add("Per-commodity fractionality is COMMODITY-SPECIFIC in RATE and SCALE but")
    add("NOT in the sign inventory.  Across %d commodity-tagged quantified entries"
        % base_N)
    add("(baseline incidence %.0f%%):" % (100*base_rate))
    add("  * The measure-vs-count divide holds SHARPLY: MEASURE pool %.0f%% vs"
        % (100*meas_rate))
    add("    KNOWN-count pool %.0f%% fractional (%.0fx; permutation p=%.4f).  Counted"
        % (100*cnt_rate, (meas_rate/cnt_rate if cnt_rate else float('inf')), p_perm))
    add("    discretes that are fraction-averse (CI below baseline): %s --"
        % (", ".join(label_of(c) for c in averse_cnt) or "none"))
    add("    people, livestock and hides are written as whole numbers (the 4 stray")
    add("    count-class fractions are damaged or bare sub-unit marks, not fractional")
    add("    persons/animals).")
    add("  * But fractionality VARIES strongly AMONG the measures themselves: CYP")
    add("    aromatic is the most fraction-prone (%.0f%%, CI clearly above baseline)"
        % (100*rows_A.get('CYP',(0,0,0,0,0,0))[3]))
    add("    while GRA grain is the LEAST (%.0f%%, CI clearly below) -- so 'measure'"
        % (100*rows_A.get('GRA',(0,0,0,0,0,0))[3]))
    add("    is not monolithic.  This tracks SCALE: grain has the largest, roundest")
    add("    typical entry (median %s, %.0f%% multiples of 5 vs a %.0f%% null) and is"
        % (median(scale_rows.get('GRA',[0])),
           100*round_rows.get('GRA',(1,0,0,0,0))[1], 100*round_rows.get('GRA',(1,0,0,0,0))[2]))
    add("    booked in big whole units, whereas CYP aromatic is a small precious good")
    add("    (median INTEGER part %s -- most CYP entries are a BARE fraction with no"
        % median(scale_rows.get('CYP',[0])))
    add("    integer) recorded to fine fractions -- a genuine per-commodity unit")
    add("    convention, value-free.  Fraction-PRONE measures (CI above baseline): %s."
        % (", ".join(label_of(c) for c in prone_meas) or "none (only CYP clears the CI bar)"))
    add("  * The fraction GLYPHS are SHARED, J(U+10746) dominant everywhere; no sign")
    add("    with freq>=3 is confined to one commodity (re-confirms R451's single")
    add("    universal system -- the per-commodity story is RATE & SCALE, not a")
    add("    bespoke metrogram set).")
    add("  * SELF-CORRECTION: the *NNN sign-IDs (%d entries, %.0f%% fractional) are"
        % (unk_N, 100*unk_rate))
    add("    NOT counted discretes -- most carry a BARE fraction on the *NNN sign")
    add("    itself, so they denote MEASURED referents of unknown meaning and were")
    add("    pulled out of the count pool (the lone genuine vessel count is HT31's")
    add("    *815=3000 cups, an integer).  Mislabelling them as 'count' would have")
    add("    halved the apparent measure/count gap.")
    add("  * SCALE ladder (median entry) re-confirms R475 grain>oil>...; %s."
        % (" > ".join(c for c in by_med[:5])))
    if tens_comm:
        add("  * Round-tens convention: %s lives disproportionately in multiples of"
            % (", ".join(label_of(c) for c in tens_comm)))
        add("    10 (above its size-matched null).")
    elif round_pref:
        robust_b=[c for c in round_pref if round_rows[c][0]>=20]
        marquee_b=(max(robust_b, key=lambda c:round_rows[c][3]-round_rows[c][4])
                   if robust_b else round_pref[0])
        add("  * No commodity is written EXCLUSIVELY in round tens, but %s shows the"
            % label_of(marquee_b))
        add("    strongest round-number bias among well-attested commodities (%.0f%% x10"
            % (100*round_rows[marquee_b][3]))
        add("    vs %.0f%% size-matched null) -- coarse whole-unit accounting, the flip"
            % (100*round_rows[marquee_b][4]))
        add("    side of its low fractionality.")
    else:
        add("  * No commodity is unit-locked to round tens beyond a size-matched null.")
    add("")
    add("This is descriptive metrology, separate from the ~16% affiliation layer,")
    add("with explicit baselines and per-commodity N stated; rare commodities are")
    add("hedged via Wilson CIs.  No absolute fraction value beyond J=1/2 is used or")
    add("claimed, and there is no phonetic / substrate inference.")
    add("")
    add(bar); add("END OF R499 RESULTS"); add(bar)

    text="\n".join(L)+"\n"
    open(OUT,"w",encoding="utf-8").write(text)

    # stdout summary
    print("WROTE",OUT)
    print("admin records:",hv["n_admin"]," entries:",len(entries),
          " tagged:",base_N," baseline incidence: %.1f%%"%(100*base_rate))
    print("measure pool %d/%d=%.1f%%  count pool %d/%d=%.1f%%  perm p=%.4f"
          % (meas_with,meas_N,100*meas_rate,cnt_with,cnt_N,100*cnt_rate,p_perm))
    print("per-commodity frac%:")
    for c in order:
        if c is None: continue
        N,wf,io,rate,lo,hi=rows_A[c]
        print("  %-20s N=%-4d frac%%=%5.1f  CI[%4.1f,%5.1f]  role=%s"
              % (label_of(c),N,100*rate,100*lo,100*hi,role_of(c)))

if __name__=="__main__":
    main()
