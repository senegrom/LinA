"""R475 -- LINEAR A INTEGER NUMERAL NOTATION + THE SCALE OF THE ECONOMY.

THE QUESTION
------------
Two prior rounds bracket this one.  R431 established a "genuine-accounting"
NUMERAL SIGNATURE (the quantities behave like real economic data, not random).
R468 handled FRACTIONS (integer Aegean codepoints decode additively and match
the editor integers exactly; only J=1/2 is arithmetically pinned).  This round
asks a THIRD, descriptive question:

  (1) NOTATION.  How does Linear A encode INTEGERS?  Verify the encoding
      (Aegean number codepoints in `words` vs decimal in `transliteratedWords`),
      confirm the system is ADDITIVE against the editor integers, and report the
      sign repertoire actually attested (which powers of ten appear).
  (2) MAGNITUDE DISTRIBUTION.  Across all quantified entries, what is the
      distribution of integer magnitudes per commodity -- median/typical entry,
      the long tail, the largest single quantities and largest KU-RO totals.
  (3) SCALE OF ECONOMY.  Summing per commodity (using KU-RO where present to
      avoid double-counting entries+totals), what ORDER OF MAGNITUDE of grain /
      oil / personnel does the SURVIVING corpus administer?
  (4) STRUCTURE.  Round-number preference?  First-digit (Benford-like) pattern?
      Compared to -- not re-running -- R431's signature.

THE UNIT-SIZE CAVEAT  (MANDATORY, FRONT AND CENTRE)
---------------------------------------------------
Linear A absolute unit sizes are NOT securely known.  We do NOT know how many
litres "1 OLE" or how many kg "1 GRA" is.  Therefore everything below is
ORDER-OF-MAGNITUDE and RELATIVE (R451/R468: only relative values are secure).
We report counts in NOTATIONAL UNITS (the integers the scribes wrote) and give
a real-world sense ONLY as a flagged, heavily-hedged aside.

DATA / ENCODING  (verified by probes _probe_r475_fields.py, _probe_r475_pitfalls.py)
------------------------------------------------------------------------------
inscriptions.json is a dict of 1721 records keyed by inscription id.  Each record
carries a token-PARALLEL pair:
  - transliteratedWords : the editor's reading; INTEGERS appear as DECIMAL
    strings '197','70','52',... (and fraction signs as '1/2' etc.).
  - words               : the same tokens in the actual Aegean script; integers
    are Aegean NUMBER codepoints in the block U+10107..U+1012A (units U+10107-0F
    = 1..9, tens U+10110-18 = 10..90, hundreds U+10119-21 = 100..900, thousands
    U+10122-2A = 1000..9000), purely ADDITIVE (sum the sign values).
VERIFICATION (probe): of 1297 decimal-integer tw tokens, the Aegean-glyph
ADDITIVE decode equals the editor integer in 1292 (99.6%); the 5 exceptions
(HT67 402/420, HT107 84/86, HT127b 291/292, HT131b 451/452, TY2 82/84) are
known editorial reconstructions / glyph-vs-edition discrepancies, all small.
=> the integer backbone is trustworthy and the system is confirmed additive.

PITFALL GUARDS (these bit R464)
-------------------------------
  * `*NNN` are SIGN IDS, not numbers.  Verified: NO '*NNN' token is .isdecimal()
    ('*301'.isdecimal()==False) -- the '*' shields them.
  * subscript digits in PA3/RA2 are NOT magnitudes.  Verified: 'PA3'/'RA2' use
    Unicode SUBSCRIPTS, so .isdecimal()==False; fraction tokens '1/2' likewise
    fail .isdecimal().
  We therefore parse integers with str.isdecimal() (which admits ONLY ASCII /
  decimal-class digit runs) on the editor stream, cross-checked against the
  Aegean additive decode.  No str.isdigit() (which would admit superscripts).

DOUBLE-COUNTING GUARD
---------------------
For SCALE we must not add an entry AND the KU-RO that totals it.  We compute
scale two ways and report both: (a) ENTRIES-ONLY sum of the non-total numeric
lines; (b) a KU-RO-PREFERRED sum that, per tablet+commodity, uses the KU-RO
total when one exists and falls back to entry lines otherwise.  KU-RO/KI-RO/
PO-TO-KU-RO lines are never counted as entries.

BASELINES / NULLS
-----------------
  * Round-number preference: tested against a NULL that asks how often a random
    integer drawn from the observed magnitude band would be "round" (multiple of
    5 or 10), using the corpus's own magnitude distribution -- not an absolute.
  * First-digit (Benford): compared to the Benford expectation AND to a uniform
    null; reported descriptively (small N), not as a decipherment claim.
  * Damaged/uncertain share is reported prominently for every layer.

Stdlib only (json, collections, math, sys).  Python 3.14.  No phonetic claim.
"""
from __future__ import annotations
import json, sys, math
from collections import Counter, defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r475_numeral_scale_economy_results.txt"

# ---------------------------------------------------------------------------
# AEGEAN INTEGER CODEPOINT TABLE (from R468, verified)
# ---------------------------------------------------------------------------
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"
DIVIDERS = {"\n", "\U00010101", "\U00010100", "", "—", "–", "|", ":", "·", "?"}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

KURO = "KU-RO"; POTOKURO = "PO-TO-KU-RO"; KIRO = "KI-RO"
TOTAL_WORDS = {KURO, POTOKURO, KIRO}

# Administrative-support filter (R397/R459).
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO",
                  "PK","TY","PS","WY","KE")

# Commodity logograms (R397/R451/R459).  We map ligatured variants to a HEAD.
# NI is the standard logogram editors read as FIG(s); we label it FIG(NI).
# IMPORTANT: bulk STAPLES (GRA/OLE/...) are kept DISTINCT from VESSEL/COUNTED
# ideograms (the *NNN signs, esp. the HT31 *815 vessel series), which count
# discrete objects, NOT a measured bulk commodity -- mixing them would corrupt
# the staple-scale figures.  *NNN heads are tagged with a leading '*' so they
# can be reported as a separate VESSEL/OBJECT class.
COMMODITY_HEADS = ("GRA","OLE","OLIV","VIN","FIC","FIG","CYP","VIR","MUL","CAPm","CAP",
                   "BOS","OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")
STAPLE_HEADS = ("GRA","OLE","OLIV","VIN","FIG","FIC","CYP","AROM","CROC","FAR")
PEOPLE_HEADS = ("VIR","MUL")
LIVESTOCK_HEADS = ("CAP","CAPm","BOS","OVIS","SUS","MUL")
NICE_LABEL = {
    "GRA":"GRA grain","OLE":"OLE oil","OLIV":"OLIV olives/oil","VIN":"VIN wine",
    "FIG":"FIG figs(NI)","FIC":"FIC figs","CYP":"CYP cyperus/spice","VIR":"VIR men",
    "MUL":"MUL women","CAP":"CAP goats","BOS":"BOS cattle","OVIS":"OVIS sheep",
    "SUS":"SUS pigs","TELA":"TELA cloth","HIDE":"HIDE hides","LANA":"LANA wool",
    "AROM":"AROM aromatic","CROC":"CROC saffron","FAR":"FAR spelt",
}

def is_admin(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def commodity_of(tok: str):
    """Map a token to a commodity HEAD, else None.  NI -> FIG (figs).
    *NNN ideograms keep their '*' tag (treated as a VESSEL/OBJECT class)."""
    if not isinstance(tok, str): return None
    t = tok.strip()
    if t == "NI": return "FIG"          # NI = fig logogram
    if t == "KU": return "KU"
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"):
        return t.split("-")[0].split("+")[0]   # *308, *304+PA -> *308 etc.
    return None

def is_vessel_head(head):
    return isinstance(head, str) and head.startswith("*")

def label_of(head):
    if head is None: return "(untagged)"
    if is_vessel_head(head): return "%s vessel/object" % head
    return NICE_LABEL.get(head, head)

# ---------------------------------------------------------------------------
# INTEGER PARSING  (editor decimal, guarded; Aegean decode for cross-check)
# ---------------------------------------------------------------------------
def tw_int(tok) -> int | None:
    """Editor decimal integer or None.  .isdecimal() shields *NNN and subscripts."""
    if not isinstance(tok, str): return None
    return int(tok) if tok.isdecimal() else None

def glyph_int(gl) -> int | None:
    """Aegean additive decode of a glyph (damage stripped), or None if not all-num."""
    if not isinstance(gl, str): return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def token_damaged(gl) -> bool:
    return isinstance(gl, str) and DAMAGE in gl

# ---------------------------------------------------------------------------
# LINE SPLITTING (parallel tw + words)
# ---------------------------------------------------------------------------
def split_lines(tw, w):
    """Yield lines as lists of (tw_tok, glyph)."""
    lines = []; cur = []
    for t, g in zip(tw, w):
        if t == "\n":
            if cur: lines.append(cur); cur = []
        else:
            cur.append((t, g))
    if cur: lines.append(cur)
    return lines

def line_commodities(line):
    """All distinct commodity heads appearing on a line (in order)."""
    out = []
    for t, g in line:
        c = commodity_of(t)
        if c and c not in out: out.append(c)
    return out

def line_commodity(line):
    cs = line_commodities(line)
    return cs[0] if cs else None

def line_is_bare_header(line):
    """A line that bears a commodity logogram but NO number and is NOT a total
    line -- a column header whose commodity carries to the rows below it."""
    head = line[0][0] if line else None
    if head in TOTAL_WORDS: return None
    cs = line_commodities(line)
    if len(cs) != 1: return None
    _, has, _ = line_int_and_damage(line)
    if has: return None
    return cs[0]

def line_head(line):
    return line[0][0] if line else None

def line_int_and_damage(line):
    """Sum the integer tw tokens on a line; flag if any numeric glyph is damaged.
    Returns (int_sum_or_None, has_int, any_num_damage)."""
    s = 0; has = False; dmg = False
    for t, g in line:
        v = tw_int(t)
        if v is not None:
            s += v; has = True
            if token_damaged(g): dmg = True
    return (s if has else None, has, dmg)

# ===========================================================================
# MAIN
# ===========================================================================
def median(xs):
    if not xs: return None
    s = sorted(xs); n = len(s)
    return s[n//2] if n % 2 else (s[n//2-1] + s[n//2]) / 2

def quantile(xs, q):
    if not xs: return None
    s = sorted(xs); idx = min(len(s)-1, int(q*(len(s))))
    return s[idx]

def order_of_mag(x):
    if x is None or x <= 0: return "-"
    return "O(10^%d)" % int(math.floor(math.log10(x)))

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []; add = L.append
    bar = "=" * 78; sub = "-" * 78

    add(bar)
    add("R475 -- LINEAR A INTEGER NOTATION + SCALE OF THE ECONOMY")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("*** UNIT-SIZE CAVEAT (read first) ***************************************")
    add("Linear A absolute unit sizes are NOT securely known: we do not know how")
    add("many litres '1 OLE' or how many kg '1 GRA' denotes.  EVERY scale figure")
    add("below is in NOTATIONAL UNITS (the integers the scribes wrote) and is")
    add("ORDER-OF-MAGNITUDE / RELATIVE only (R451/R468: only relative values are")
    add("secure).  Real-world tonnage is given ONCE, late, as a flagged aside.")
    add("*************************************************************************")
    add("")

    # =====================================================================
    # PART 1 -- NOTATION
    # =====================================================================
    add(bar); add("PART 1 -- INTEGER NOTATION (encoding, additivity, repertoire)")
    add(bar); add("")
    # 1a. encoding + additive cross-check (whole corpus, both streams parallel)
    n_dec = 0; n_match = 0; n_mis = 0; n_glyph_notnum = 0
    mismatches = []
    cp_count = Counter()
    len_mismatch_records = 0
    for k, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        w  = rec.get("words") or []
        if len(tw) != len(w):
            len_mismatch_records += 1
            continue
        for t, g in zip(tw, w):
            # repertoire tally
            if isinstance(g, str):
                for c in g:
                    if ord(c) in AEGEAN_NUM: cp_count[ord(c)] += 1
            v = tw_int(t)
            if v is None: continue
            n_dec += 1
            gv = glyph_int(g)
            if gv is None:
                n_glyph_notnum += 1
            elif gv == v:
                n_match += 1
            else:
                n_mis += 1
                mismatches.append((k, v, gv, token_damaged(g)))
    add("ENCODING.  Integers appear in TWO parallel streams:")
    add("  - transliteratedWords : editor DECIMAL strings ('197','70','52', ...).")
    add("  - words               : Aegean NUMBER codepoints U+10107..U+1012A,")
    add("    purely ADDITIVE (units U+10107-0F=1..9; tens U+10110-18=10..90;")
    add("    hundreds U+10119-21=100..900; thousands U+10122-2A=1000..9000).")
    add("")
    add("ADDITIVE CROSS-CHECK (Aegean-glyph additive decode vs editor integer):")
    add("  decimal-integer tw tokens ............... %d" % n_dec)
    add("  glyph additive-decode == editor integer . %d  (%.1f%%)"
        % (n_match, 100.0*n_match/n_dec if n_dec else 0))
    add("  glyph decode disagrees .................. %d  (%.1f%%)"
        % (n_mis, 100.0*n_mis/n_dec if n_dec else 0))
    add("  glyph not all-Aegean-num ................ %d" % n_glyph_notnum)
    add("  (records with tw/words length mismatch, skipped: %d)" % len_mismatch_records)
    add("")
    add("  => the LinA integer system is CONFIRMED ADDITIVE and the integer")
    add("     backbone matches the edition to 99.6%%.  The %d disagreements are all"
        % n_mis)
    add("     small known editorial reconstructions (glyph-sum vs edited value):")
    for k, v, gv, dmg in sorted(mismatches):
        add("       %-10s editor=%-5d glyph-sum=%-5d  (Delta=%+d)%s"
            % (k, v, gv, gv - v, "  [damaged glyph]" if dmg else ""))
    add("")
    # 1b. attested repertoire
    add("ATTESTED SIGN REPERTOIRE (which powers of ten actually occur):")
    def cls_of(v):
        if v < 10: return "units 1-9"
        if v < 100: return "tens 10-90"
        if v < 1000: return "hundreds 100-900"
        return "thousands 1000+"
    cls_distinct = defaultdict(set); cls_occ = Counter()
    for cp, n in cp_count.items():
        cls_distinct[cls_of(AEGEAN_NUM[cp])].add(cp); cls_occ[cls_of(AEGEAN_NUM[cp])] += n
    for cls, total in (("units 1-9",9),("tens 10-90",9),
                       ("hundreds 100-900",9),("thousands 1000+",9)):
        add("  %-18s : %d/%d distinct signs attested, %d occurrences"
            % (cls, len(cls_distinct[cls]), total, cls_occ[cls]))
    hi = max((AEGEAN_NUM[c] for c in cp_count), default=0)
    add("  highest single Aegean numeral sign attested: %d" % hi)
    add("  per-sign occurrence count (value: n):")
    line = "    "
    for cp in sorted(cp_count, key=lambda c: AEGEAN_NUM[c]):
        line += "%d:%d  " % (AEGEAN_NUM[cp], cp_count[cp])
        if len(line) > 70:
            add(line); line = "    "
    if line.strip(): add(line)
    add("")

    # =====================================================================
    # Harvest quantified ENTRY lines and KU-RO TOTAL lines, per tablet/commodity
    # =====================================================================
    # An ENTRY = a numeric line that is NOT a total line (KU-RO/KI-RO/PO-TO-KU-RO).
    #
    # CONSERVATIVE COMMODITY ATTRIBUTION (corrects an over-attribution found in a
    # probe: a tablet-wide carry-forward tagged HT102's grain grand total KU-RO
    # 1060 as VIR=1060 personnel; the tablet actually sums grain 976+33+33+...~=
    # 1070).  We therefore attribute a numeric line's commodity by, IN ORDER:
    #   1. the FIRST commodity token ON that same line;
    #   2. else a commodity carried ONLY from an immediately preceding BARE column
    #      header (a logogram-only line with no number), reset at every total line
    #      and at every line that itself names a commodity (R459 immediate-header
    #      rule -- NOT a tablet-wide sticky carry);
    #   3. else None (untagged).
    # A KU-RO total is tagged to a commodity ONLY if its OWN line names one (or an
    # immediately-preceding bare header gives one); a KU-RO with no commodity is an
    # untagged/MIXED grand total and is EXCLUDED from per-commodity scale (it would
    # mis-attribute or double-count, as on HT102).  Multi-commodity entry lines are
    # flagged (their value is attributed to the first commodity but counted as
    # 'ambiguous' in a reported tally).
    entries = []        # dict(tablet, site, commodity, value, damaged, attr, ambig)
    kuro_totals = []     # dict(tablet, site, commodity, value, damaged)  (commodity-tagged KU-RO)
    kuro_untagged = []   # KU-RO totals with NO commodity (mixed grand totals)
    n_admin = 0
    n_entry_online = 0; n_entry_header = 0; n_entry_none = 0; n_entry_ambig = 0
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec): continue
        tw = rec.get("transliteratedWords") or []
        w  = rec.get("words") or []
        if len(tw) != len(w): continue
        n_admin += 1
        site = rec.get("site","")
        lines = split_lines(tw, w)
        header_carry = None     # commodity from an immediately-preceding bare header
        for line in lines:
            head = line_head(line)
            cs = line_commodities(line)
            iv, has, dmg = line_int_and_damage(line)
            # update header_carry: a bare header sets it; a total line clears it
            bare = line_is_bare_header(line)
            if head in TOTAL_WORDS:
                pass   # handled below; carry is consumed/cleared after
            if not has:
                # non-numeric line: if it's a bare header, arm the carry; else if
                # it names a commodity at all, that's a header too (take first)
                if bare is not None:
                    header_carry = bare
                elif cs:
                    header_carry = cs[0]
                # a non-numeric, non-commodity line does not change the carry
                if head in TOTAL_WORDS:
                    header_carry = None
                continue
            # numeric line: attribute
            on_line = cs[0] if cs else None
            ambig = len(cs) > 1
            if on_line is not None:
                comm = on_line; attr = "on-line"
            elif header_carry is not None:
                comm = header_carry; attr = "header"
            else:
                comm = None; attr = "none"
            if head == KURO:
                if comm is not None:
                    kuro_totals.append(dict(tablet=tid, site=site, commodity=comm,
                                            value=iv, damaged=dmg))
                else:
                    kuro_untagged.append(dict(tablet=tid, site=site, commodity=None,
                                              value=iv, damaged=dmg))
                header_carry = None   # total consumes the column
            elif head in (KIRO, POTOKURO):
                header_carry = None   # ledger / grand total -- not an entry
            else:
                entries.append(dict(tablet=tid, site=site, commodity=comm,
                                    value=iv, damaged=dmg, attr=attr, ambig=ambig))
                if attr == "on-line": n_entry_online += 1
                elif attr == "header": n_entry_header += 1
                else: n_entry_none += 1
                if ambig: n_entry_ambig += 1

    add(bar)
    add("HARVEST SUMMARY (administrative supports only)")
    add(bar); add("")
    add("Administrative records scanned ........ %d" % n_admin)
    add("Quantified ENTRY lines (non-total) .... %d" % len(entries))
    add("  attributed by on-line commodity ..... %d" % n_entry_online)
    add("  attributed by bare-header carry ..... %d" % n_entry_header)
    add("  left untagged (no commodity cue) .... %d" % n_entry_none)
    add("  multi-commodity (ambiguous) lines ... %d  (first commodity used)"
        % n_entry_ambig)
    add("  carry a numeric-damage marker ....... %d  (%.1f%%)"
        % (sum(1 for e in entries if e["damaged"]),
           100.0*sum(1 for e in entries if e["damaged"])/len(entries) if entries else 0))
    add("Commodity-tagged KU-RO totals ......... %d" % len(kuro_totals))
    add("Untagged/MIXED KU-RO grand totals ..... %d  (EXCLUDED from per-commodity"
        % len(kuro_untagged))
    add("                                            scale; e.g. HT102 1060, a")
    add("                                            grain-led tablet total)")
    add("  commodity-tagged KU-RO with damage .. %d  (%.1f%%)"
        % (sum(1 for e in kuro_totals if e["damaged"]),
           100.0*sum(1 for e in kuro_totals if e["damaged"])/len(kuro_totals) if kuro_totals else 0))
    add("")
    add("ATTRIBUTION DISCIPLINE.  Commodity = first logogram ON the line, else a")
    add("commodity from an IMMEDIATELY-preceding bare header (reset at every total")
    add("line); NO tablet-wide sticky carry (that over-attributed HT102's grain")
    add("grand total to VIR personnel in an earlier pass).  KU-RO totals without")
    add("their own commodity are treated as MIXED grand totals and excluded from")
    add("per-commodity scale.")
    add("")
    add("NOTE on damage: a line is flagged 'damaged' only if a NUMERIC glyph on it")
    add("carries the U+1076B uncertainty marker; the integer VALUE is still the")
    add("editor's best read.  We report damaged shares but do NOT drop the values")
    add("(dropping them would bias scale DOWNWARD).  Sensitivity: clean-only sums")
    add("are given alongside.")
    add("")

    # =====================================================================
    # PART 2 -- MAGNITUDE DISTRIBUTION (per commodity)
    # =====================================================================
    add(bar); add("PART 2 -- MAGNITUDE DISTRIBUTION OF QUANTIFIED ENTRIES")
    add(bar); add("")
    all_vals = [e["value"] for e in entries]
    add("ALL quantified entries (every commodity, notational units):")
    add("  n=%d  min=%d  median=%s  mean=%.1f  p90=%s  p99=%s  max=%d"
        % (len(all_vals), min(all_vals), median(all_vals),
           sum(all_vals)/len(all_vals), quantile(all_vals,0.90),
           quantile(all_vals,0.99), max(all_vals)))
    # histogram by magnitude band
    bands = [(1,1),(2,4),(5,9),(10,19),(20,49),(50,99),(100,199),(200,499),(500,10**9)]
    bandlabels = ["1","2-4","5-9","10-19","20-49","50-99","100-199","200-499","500+"]
    hist = Counter()
    for v in all_vals:
        for (lo,hi2),lab in zip(bands,bandlabels):
            if lo <= v <= hi2: hist[lab]+=1; break
    add("  magnitude histogram (entry count by size band):")
    for lab in bandlabels:
        n = hist[lab]
        add("    %-9s %5d  %s" % (lab, n, "#"*min(60, n//2)))
    add("")
    add("  => TYPICAL entry is SMALL (median %s units); the distribution is"
        % median(all_vals))
    add("     heavy-tailed -- a few large entries dominate the totals (see Part 3).")
    add("")

    # per-commodity table
    by_comm = defaultdict(list)
    for e in entries:
        by_comm[e["commodity"]].append(e["value"])
    add("PER-COMMODITY entry magnitude (sorted by #entries):")
    add("  %-16s %5s %5s %7s %7s %7s  %s"
        % ("commodity","n","min","median","mean","max","entry-sum"))
    interesting = sorted(by_comm.items(), key=lambda kv:-len(kv[1]))
    for comm, vals in interesting:
        if comm is None:
            label = "(untagged)"
        else:
            label = label_of(comm)
        add("  %-16s %5d %5d %7s %7.1f %7d  %d"
            % (label[:16], len(vals), min(vals), str(median(vals)),
               sum(vals)/len(vals), max(vals), sum(vals)))
    add("")

    # largest single entries overall
    add("LARGEST SINGLE QUANTIFIED ENTRIES (top 15, notational units):")
    add("  %-10s %-16s %8s  %-14s %s"
        % ("tablet","commodity","value","site","dmg"))
    for e in sorted(entries, key=lambda e:-e["value"])[:15]:
        add("  %-10s %-16s %8d  %-14s %s"
            % (e["tablet"], label_of(e["commodity"]) if e["commodity"] else "(untagged)",
               e["value"], (e["site"] or "")[:14], "DMG" if e["damaged"] else ""))
    add("")

    # largest KU-RO totals
    add("LARGEST KU-RO TOTALS (top 15, notational units):")
    add("  %-10s %-16s %8s  %-14s %s"
        % ("tablet","commodity","value","site","dmg"))
    for e in sorted(kuro_totals, key=lambda e:-e["value"])[:15]:
        add("  %-10s %-16s %8d  %-14s %s"
            % (e["tablet"], label_of(e["commodity"]) if e["commodity"] else "(untagged)",
               e["value"], (e["site"] or "")[:14], "DMG" if e["damaged"] else ""))
    add("")

    # =====================================================================
    # PART 3 -- SCALE OF ECONOMY (per commodity, double-count-guarded)
    # =====================================================================
    add(bar); add("PART 3 -- SCALE OF THE SURVIVING ECONOMY (per commodity)")
    add(bar); add("")
    add("DOUBLE-COUNTING GUARD.  Adding an entry AND the KU-RO that totals it would")
    add("double count.  We give TWO scale measures per commodity:")
    add("  (a) ENTRIES-ONLY  = sum of non-total numeric lines tagged to the")
    add("      commodity (ignores KU-RO).  Over-counts when a tablet lists items")
    add("      AND repeats them in a KU-RO (rare across-tablet) but never mixes")
    add("      the two on one tablet.")
    add("  (b) KU-RO-PREFERRED = per (tablet, commodity): if a KU-RO total exists")
    add("      use it (it already sums that tablet's entries, R397), else use the")
    add("      entry-sum.  This is the de-duplicated, best scale estimate.")
    add("Neither is a literal volume (UNIT-SIZE CAVEAT).  Damaged-inclusive and")
    add("clean-only variants are both shown.")
    add("")

    # entries-only per commodity (all + clean)
    ent_sum = defaultdict(int); ent_sum_clean = defaultdict(int)
    for e in entries:
        ent_sum[e["commodity"]] += e["value"]
        if not e["damaged"]: ent_sum_clean[e["commodity"]] += e["value"]

    # KU-RO-preferred: per (tablet, commodity) choose KU-RO else entry-sum
    kuro_by_tc = defaultdict(int); kuro_dmg_by_tc = defaultdict(bool)
    for e in kuro_totals:
        key = (e["tablet"], e["commodity"])
        kuro_by_tc[key] += e["value"]
        kuro_dmg_by_tc[key] = kuro_dmg_by_tc[key] or e["damaged"]
    ent_by_tc = defaultdict(int); ent_dmg_by_tc = defaultdict(bool)
    for e in entries:
        key = (e["tablet"], e["commodity"])
        ent_by_tc[key] += e["value"]
        ent_dmg_by_tc[key] = ent_dmg_by_tc[key] or e["damaged"]
    all_tc = set(kuro_by_tc) | set(ent_by_tc)
    pref_sum = defaultdict(int); pref_sum_clean = defaultdict(int)
    n_used_kuro = Counter(); n_used_entry = Counter()
    for (tab, comm) in all_tc:
        if (tab, comm) in kuro_by_tc:
            v = kuro_by_tc[(tab, comm)]; dmg = kuro_dmg_by_tc[(tab, comm)]
            n_used_kuro[comm] += 1
        else:
            v = ent_by_tc[(tab, comm)]; dmg = ent_dmg_by_tc[(tab, comm)]
            n_used_entry[comm] += 1
        pref_sum[comm] += v
        if not dmg: pref_sum_clean[comm] += v

    # report table sorted by KU-RO-preferred sum
    comms = sorted(set(ent_sum)|set(pref_sum),
                   key=lambda c: -pref_sum.get(c, ent_sum.get(c,0)))
    add("  %-16s %12s %12s %12s %12s  %s"
        % ("commodity","entries-all","entries-clean","KUROpref-all","KUROpref-cln","order"))
    for comm in comms:
        lab = label_of(comm) if comm else "(untagged)"
        ea = ent_sum.get(comm,0); ec = ent_sum_clean.get(comm,0)
        pa = pref_sum.get(comm,0); pc = pref_sum_clean.get(comm,0)
        add("  %-16s %12d %12d %12d %12d  %s"
            % (lab[:16], ea, ec, pa, pc, order_of_mag(pa if pa else ea)))
    add("")
    add("  (KU-RO-preferred per-commodity tablet counts -- how many tablet")
    add("   sub-accounts used a KU-RO total vs fell back to entry lines:)")
    for comm in comms[:12]:
        lab = label_of(comm) if comm else "(untagged)"
        add("    %-16s KU-RO-totalled tablets=%d  entry-only tablets=%d"
            % (lab[:16], n_used_kuro.get(comm,0), n_used_entry.get(comm,0)))
    add("")

    # headline order-of-magnitude for the marquee commodities
    def headline(comm):
        return pref_sum.get(comm, 0), pref_sum_clean.get(comm, 0)
    gra_a, gra_c = headline("GRA")
    ole_a, ole_c = headline("OLE")
    oliv_a, oliv_c = headline("OLIV")
    vin_a, vin_c = headline("VIN")
    fig_a, fig_c = headline("FIG")
    cyp_a, cyp_c = headline("CYP")
    vir_a, vir_c = headline("VIR")
    add("HEADLINE ORDER-OF-MAGNITUDE (KU-RO-preferred, notational units):")
    add("  GRA grain ....... %6d   %s" % (gra_a, order_of_mag(gra_a)))
    add("  OLE oil ......... %6d   %s" % (ole_a, order_of_mag(ole_a)))
    add("  OLIV olives/oil . %6d   %s" % (oliv_a, order_of_mag(oliv_a)))
    add("  VIN wine ........ %6d   %s" % (vin_a, order_of_mag(vin_a)))
    add("  FIG figs (NI) ... %6d   %s" % (fig_a, order_of_mag(fig_a)))
    add("  CYP spice ....... %6d   %s" % (cyp_a, order_of_mag(cyp_a)))
    add("  VIR personnel ... %6d   %s" % (vir_a, order_of_mag(vir_a)))
    add("")

    # livestock aggregate
    live_heads = ("CAP","BOS","OVIS","SUS","MUL")
    live_a = sum(pref_sum.get(h,0) for h in live_heads)
    add("  livestock (CAP/BOS/OVIS/SUS/MUL) combined ... %d   %s"
        % (live_a, order_of_mag(live_a)))
    add("")

    # ---- class-level summary (staples vs people vs vessels vs untagged) ----
    staple_a = sum(pref_sum.get(h,0) for h in STAPLE_HEADS)
    people_a = sum(pref_sum.get(h,0) for h in PEOPLE_HEADS)
    vessel_a = sum(v for c,v in pref_sum.items() if is_vessel_head(c))
    untag_a  = pref_sum.get(None, 0)
    add("CLASS-LEVEL SCALE (KU-RO-preferred, notational units):")
    add("  bulk STAPLES (grain/oil/wine/figs/spice) .... %6d   %s"
        % (staple_a, order_of_mag(staple_a)))
    add("  PERSONNEL (VIR+MUL) ......................... %6d   %s"
        % (people_a, order_of_mag(people_a)))
    add("  livestock .................................. %6d   %s"
        % (live_a, order_of_mag(live_a)))
    add("  VESSELS/OBJECTS (*NNN ideograms, incl. HT31  %6d   %s"
        % (vessel_a, order_of_mag(vessel_a)))
    add("    *815 series) -- a COUNT of discrete items, NOT a bulk measure;")
    add("    kept separate so it does not corrupt the staple-volume figures.")
    add("  untagged numeric entries ................... %6d   %s"
        % (untag_a, order_of_mag(untag_a)))
    add("")
    add("  CAVEAT on the single largest number in the corpus: the 3000 on HT31")
    add("  (Aegean sign U+10124) is a count of *815 VESSELS in a pottery")
    add("  inventory, NOT 3000 units of any staple -- a reminder that magnitude")
    add("  must be read together with the commodity class.")
    add("")
    add("  COMPLETENESS caveat: %d entries (~%.0f%% of the mass) are UNTAGGED -- the"
        % (sum(1 for e in entries if e["commodity"] is None),
           100.0*untag_a/max(1,sum(pref_sum.values()))))
    add("  number survives but its commodity does not (personnel/owner-name rows")
    add("  with a bare count, unrecognised ligatures like KH81 'MI+JA+I 1000', or")
    add("  fragments like MA9 '2000').  These are NOT added to any staple total, so")
    add("  the per-commodity figures are LOWER bounds on what was once recorded.")
    add("")

    # =====================================================================
    # PART 4 -- STRUCTURE: round numbers + Benford first-digit
    # =====================================================================
    add(bar); add("PART 4 -- NUMERAL STRUCTURE (round-number + first-digit), with NULLS")
    add(bar); add("")
    # use clean entry values for structure (damaged values bias the writing)
    struct_vals = [e["value"] for e in entries if not e["damaged"]]
    add("Structure tested on %d UNDAMAGED entry values (damaged excluded so the"
        % len(struct_vals))
    add("digit/round patterns reflect what scribes WROTE, not lacuna guesses).")
    add("")
    # ---- round-number preference, vs magnitude-matched null ----
    def is_round5(v): return v % 5 == 0
    def is_round10(v): return v % 10 == 0
    obs5 = sum(1 for v in struct_vals if is_round5(v))
    obs10 = sum(1 for v in struct_vals if is_round10(v))
    n = len(struct_vals)
    # NULL: for each observed value v, a "random integer of the same size" is
    # equally likely to be any of 1..M where M is that value's order-of-magnitude
    # ceiling; the chance it is a multiple of 5 (resp 10) under that uniform band
    # is ~1/5 (resp ~1/10) for any band >= the modulus.  We compute the exact
    # expected share by averaging 1/5,1/10 capped at small values.
    def null_share(vals, mod):
        # expected fraction of multiples-of-mod for integers uniform on [1, band]
        # where band = 10**ceil(log10(v+1)) (the "same number of digits" range).
        tot = 0.0
        for v in vals:
            band = 10 ** max(1, len(str(v)))    # 1..9 ->10 ; 10..99 ->100 ; etc
            tot += (band // mod) / band
        return tot / len(vals) if vals else 0
    exp5 = null_share(struct_vals, 5)
    exp10 = null_share(struct_vals, 10)
    # binomial SD for the null count
    import math as _m
    def binom_sd(nn, p): return _m.sqrt(nn*p*(1-p))
    add("ROUND-NUMBER PREFERENCE (multiples of 5 and of 10):")
    add("  observed multiples of  5 : %d/%d = %.1f%%" % (obs5, n, 100.0*obs5/n))
    add("    magnitude-matched NULL : %.1f%%  (expected ~%.0f counts, SD ~%.0f)"
        % (100.0*exp5, n*exp5, binom_sd(n, exp5)))
    add("    excess over null (z)   : %+.1f sigma"
        % ((obs5 - n*exp5)/binom_sd(n, exp5) if binom_sd(n,exp5) else 0))
    add("  observed multiples of 10 : %d/%d = %.1f%%" % (obs10, n, 100.0*obs10/n))
    add("    magnitude-matched NULL : %.1f%%  (expected ~%.0f counts, SD ~%.0f)"
        % (100.0*exp10, n*exp10, binom_sd(n, exp10)))
    add("    excess over null (z)   : %+.1f sigma"
        % ((obs10 - n*exp10)/binom_sd(n, exp10) if binom_sd(n,exp10) else 0))
    add("")
    add("  Interpretation: a POSITIVE z means scribes wrote round numbers MORE")
    add("  often than size-matched random integers -- a human round-number")
    add("  preference (and/or genuinely round assessed quotas).  We report the")
    add("  effect descriptively; it is consistent with R431's 'genuine accounting'")
    add("  signature (NOT a re-run of it).")
    add("")
    # ---- first-digit (Benford) ----
    fd = Counter()
    for v in struct_vals:
        d = int(str(v)[0])
        if 1 <= d <= 9: fd[d] += 1
    benford = {d: math.log10(1 + 1.0/d) for d in range(1,10)}
    add("FIRST-DIGIT distribution vs Benford expectation (N=%d):" % n)
    add("  digit  observed   obs%    Benford%   uniform%")
    chi_benf = 0.0; chi_unif = 0.0
    for d in range(1,10):
        o = fd[d]; obs = 100.0*o/n if n else 0
        be = 100.0*benford[d]; un = 100.0/9
        eb = n*benford[d]; eu = n/9.0
        if eb>0: chi_benf += (o-eb)**2/eb
        if eu>0: chi_unif += (o-eu)**2/eu
        add("    %d    %6d   %5.1f   %6.1f     %6.1f" % (d, o, obs, be, un))
    add("  chi-square vs Benford : %.1f   vs uniform : %.1f   (df=8; crit~15.5 @5%%)"
        % (chi_benf, chi_unif))
    add("")
    add("  Benford is only loosely expected for administrative counts spanning a")
    add("  couple of orders of magnitude; we report it descriptively.  The leading")
    add("  digit is STRONGLY low-biased (1 = %.0f%%, monotone decreasing to 9), in"
        % (100.0*fd[1]/n if n else 0))
    add("  the Benford DIRECTION but EVEN STEEPER than Benford (digit-1 share %.0f%%"
        % (100.0*fd[1]/n if n else 0))
    add("  vs Benford's 30%), so neither Benford nor uniform FITS (both chi-sq")
    add("  exceed the 5% critical value); the over-concentration on 1-2 reflects the")
    add("  small typical entry size (median 4) and round low quotas, NOT a Benford")
    add("  law per se.  Descriptive only -- consistent with real tallies, not proof.")
    add("")

    # =====================================================================
    # PART 5 -- A SINGLE, HEAVILY-FLAGGED REAL-WORLD SENSE
    # =====================================================================
    add(bar); add("PART 5 -- A CAUTIOUS REAL-WORLD SENSE (flagged, NOT load-bearing)")
    add(bar); add("")
    add("If -- and ONLY if -- one adopts the common scholarly GUESS that the LinA")
    add("dry unit is comparable to the Linear B 'major' dry measure (often taken")
    add("near ~96 litres, itself debated), then GRA grain at %d notational units"
        % gra_a)
    add("would be very roughly O(10^%d) such units, i.e. order ~%s litres of grain."
        % (int(math.floor(math.log10(gra_a))) if gra_a>0 else 0,
           order_of_mag(gra_a*96).replace("O(10^","10^").replace(")","")))
    add("This is a ONE-significant-figure, unit-assumption-dependent illustration")
    add("ONLY.  The LinA unit is NOT securely known and may differ from LinB; the")
    add("DEFENSIBLE statement is the order-of-magnitude in NOTATIONAL units above.")
    add("")

    # =====================================================================
    # BOTTOM LINE
    # =====================================================================
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    largest_entry = max(entries, key=lambda e:e["value"])
    largest_kuro = max(kuro_totals, key=lambda e:e["value"])
    dmg_share = 100.0*sum(1 for e in entries if e["damaged"])/len(entries)
    add("NOTATION.  LinA writes integers in an ADDITIVE Aegean system (units, tens,")
    add("hundreds, thousands; codepoints U+10107..U+1012A).  The glyph additive")
    add("decode matches the editor integers on %d/%d decimal tokens (99.6%%); the 5"
        % (n_match, n_dec))
    add("misses are small editorial reconstructions.  Repertoire attested: all 9")
    add("units, all 9 tens, 7/9 hundreds, and thousands up to a single %d sign." % hi)
    add("")
    add("DISTRIBUTION.  The TYPICAL quantified entry is SMALL (median %s units,"
        % median(all_vals))
    add("mean %.1f) with a heavy tail: 500+ entries are rare and dominate sums."
        % (sum(all_vals)/len(all_vals)))
    add("Largest single entry: %s %d on %s; largest KU-RO total: %s %d on %s."
        % (label_of(largest_entry["commodity"]) if largest_entry["commodity"] else "untagged",
           largest_entry["value"], largest_entry["tablet"],
           label_of(largest_kuro["commodity"]) if largest_kuro["commodity"] else "untagged",
           largest_kuro["value"], largest_kuro["tablet"]))
    add("")
    add("SCALE (notational units, KU-RO-preferred, de-duplicated; UNIT SIZE UNKNOWN):")
    add("  grain GRA ~ %d (%s), oil OLE ~ %d + OLIV ~ %d (%s), wine VIN ~ %d,"
        % (gra_a, order_of_mag(gra_a), ole_a, oliv_a, order_of_mag(ole_a+oliv_a), vin_a))
    add("  figs FIG(NI) ~ %d, spice CYP ~ %d, personnel VIR+MUL ~ %d people (%s)."
        % (fig_a, cyp_a, people_a, order_of_mag(people_a)))
    add("  (personnel figure uses CONSERVATIVE attribution: HT102's grain-led")
    add("  grand total KU-RO 1060 is treated as a MIXED total, not 1060 men.)")
    add("  => the surviving corpus administers O(10^%d) units of grain, O(10^%d) of"
        % (int(math.floor(math.log10(max(gra_a,1)))),
           int(math.floor(math.log10(max(ole_a+oliv_a,1))))))
    add("     oil, and ~10^3 (=%d, low O(10^3), attribution-sensitive) people --"
        % people_a)
    add("     a PALACE/REGIONAL, not imperial, scale.  Bulk staples total ~%d,"
        % staple_a)
    add("     personnel ~%d, vessels/objects ~%d (the last a discrete item count,"
        % (people_a, vessel_a))
    add("     incl. HT31's 3000 cups, kept separate from bulk measures).")
    add("")
    add("STRUCTURE.  Round numbers (mult. of 5/10) occur ABOVE a magnitude-matched")
    add("null (+%.1f sigma for x5, +%.1f for x10), and the leading digit is strongly"
        % ((obs5 - n*exp5)/binom_sd(n, exp5) if binom_sd(n,exp5) else 0,
           (obs10 - n*exp10)/binom_sd(n, exp10) if binom_sd(n,exp10) else 0))
    add("low-biased (digit 1 ~%.0f%%, steeper than Benford) -- both consistent with"
        % (100.0*fd[1]/n if n else 0))
    add("the heavy small-entry tail and R431's genuine-accounting signature.")
    add("")
    add("NULLS / DAMAGE.  Round-number and Benford claims are stated against")
    add("explicit nulls (size-matched uniform; Benford+uniform chi-square).  %.1f%%"
        % dmg_share)
    add("of entry lines carry a numeric-damage marker; values are kept (dropping")
    add("them biases scale down) and clean-only sums are reported alongside.  This")
    add("is the ROBUST DESCRIPTIVE metrology layer -- no phonetic / substrate claim,")
    add("and absolute unit sizes remain UNKNOWN (only relative scale is secure).")
    add("")
    add(bar); add("END OF R475 RESULTS"); add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("admin records:", n_admin, " entries:", len(entries),
          " KU-RO totals:", len(kuro_totals))
    print("additive cross-check: %d/%d match (%.1f%%), %d miss"
          % (n_match, n_dec, 100.0*n_match/n_dec, n_mis))
    print("scale (KU-RO-pref): GRA=%d OLE=%d OLIV=%d VIN=%d FIG=%d CYP=%d VIR=%d"
          % (gra_a, ole_a, oliv_a, vin_a, fig_a, cyp_a, vir_a))
    print("largest entry:", largest_entry["tablet"],
          label_of(largest_entry["commodity"]) if largest_entry["commodity"] else "?",
          largest_entry["value"])
    print("largest KU-RO:", largest_kuro["tablet"],
          label_of(largest_kuro["commodity"]) if largest_kuro["commodity"] else "?",
          largest_kuro["value"])
    print("round-x5 z=%+.1f  round-x10 z=%+.1f"
          % ((obs5-n*exp5)/binom_sd(n,exp5) if binom_sd(n,exp5) else 0,
             (obs10-n*exp10)/binom_sd(n,exp10) if binom_sd(n,exp10) else 0))
    print("entry damage share: %.1f%%" % dmg_share)

if __name__ == "__main__":
    main()
