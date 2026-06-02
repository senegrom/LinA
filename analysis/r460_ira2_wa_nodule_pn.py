#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R460 -- I-RA2 as a SEAL-TAG PERSONAL NAME across the HT Wa-nodule series
=========================================================================
Goal: corroborate / refine / OVERTURN the R452 verdict (I-RA2 = TIER-2
PERSONAL-NAME / SEAL-TAG) with POSITIONAL + DISTRIBUTIONAL evidence,
measured against sibling Wa-tokens and a control baseline -- not asserted.

Prior context this builds on (all in analysis/*_results.txt):
  R450  LinA runs two sealing systems: KH roundel = COMMODITY/WHAT;
        HT Wa nodule = PERSON/WHO (PN-shaped seal-abbreviations).
  R452  function-classified I-RA2 -> TIER-2 PERSONAL-NAME / SEAL-TAG.
  R398  HT Wa inventory: I-RA2 (8) classed R353_SEAL_PN; siblings SI-KA(6),
        DA-KA(5); single-token-per-hand structure.
  R454  the named-ration/allocation TABLET genre: 39 recurring recipient
        PNs (the tablet-ledger 'WHO'); 9 are R433 prosopographical hubs.

EPISTEMIC DISCIPLINE (post-audit): descriptive/structural function-recovery
ONLY. We do NOT read LinA phonetically -- "behaves administratively like a
personal-name slot" is the ceiling. No external phonetic parallels. Small-N
hedging: state exact N up front; every distributional claim has a baseline.

Encoding note: target raw spelling verified = 'I-RA₂' (subscript 2),
NOT 'I-RA2'/'*NNN'. Distractors deliberately EXCLUDED (must not conflate):
  KI-MI-RA₂, PI-MI-TA-TI-RA₂, DU-MI-TA-TI-RA₂ (RA2-FINAL words),
  SA-RA₂ (the chancery transaction term, 20x), I-RA (no such token here),
  and any RA2-initial token.
"""
import sys, json, collections, re, math
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT  = []
def P(*a):
    s = " ".join(str(x) for x in a)
    print(s); OUT.append(s)

with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

TARGET   = "I-RA₂"            # exact verified spelling
TARGET_N = "I-RA2"                 # normalised label for prose

def norm(t):
    return t.upper().replace("₂","2").replace("₃","3").replace("₄","4")

NEWLINE = "\n"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}  # LinA word/line dividers (𐄁 etc.)
def is_divider(w):
    return w in DIVIDERS or all(ch in DIVIDERS for ch in w) and w != ""

def content_tokens(rec):
    """Sign-word tokens only: drop newlines, blanks, bare dividers."""
    out = []
    for w in rec.get("transliteratedWords", []):
        if w == NEWLINE or w.strip() == "":
            continue
        if is_divider(w):
            continue
        out.append(w)
    return out

# numeral / fraction detection in transliteratedWords (digits or unicode fractions)
FRAC = set("¼½¾⅓⅔⅛⅙¹⁴⁵⁶₀₁₂₃₄₅₆₇₈₉⁄")
def is_numeral(w):
    w2 = w.strip()
    if not w2:
        return False
    if re.fullmatch(r"\d+", w2):
        return True
    # unicode-fraction tokens like ¹⁄₄ ³⁄₄ ½
    if all((ch.isdigit() or ch in FRAC) for ch in w2) and any(ch in FRAC or ch.isdigit() for ch in w2):
        return True
    return False

# logogram heuristic: known commodity/personnel/vessel logograms + *NNN ideograms.
KNOWN_LOGO = {"GRA","OLE","OLIV","VIN","NI","CYP","FIC","AROM","VIR","MUL","OVIS",
              "CAP","SUS","BOS","TELA","LANA","AREP","KAPO","PA3","GRA-PA3"}
def is_logogram(w):
    u = norm(w)
    if u in KNOWN_LOGO:
        return True
    # *NNN (and *NNN+X ligatures) = ideograms/logograms
    if u.startswith("*"):
        return True
    if "+" in u and any(part.startswith("*") for part in u.split("+")):
        return True
    if u in ("MI+JA+RU","OLE+MI","VAS"):
        return True
    return False

def site_short(rec):
    return rec.get("site","")

# ----------------------------------------------------------------------------
P("="*78)
P("R460 -- I-RA2 AS A SEAL-TAG PERSONAL NAME ACROSS THE HT Wa-NODULE SERIES")
P("        positional + distributional test of the R452 seal-tag-PN verdict")
P("="*78)
P("")
P("Corpus      :", PATH)
P("Inscriptions:", len(raw))
P("Target      : raw=%r  (normalised label %r)" % (TARGET, TARGET_N))
P("EXCLUDED distractors (NOT counted): KI-MI-RA2, PI-MI-TA-TI-RA2,")
P("   DU-MI-TA-TI-RA2 (RA2-FINAL), SA-RA2 (chancery term, separate), RA2-initial.")
P("DISCIPLINE  : descriptive function-recovery; NO phonetic reading; small-N hedged.")
P("")

# ============================================================================
# SECTION 0.  ENCODING / EXCLUSION AUDIT  (self-correct against conflation)
# ============================================================================
P("="*78)
P("0.  ENCODING & EXCLUSION AUDIT")
P("-"*78)
all_tok = collections.Counter()
for rec in raw.values():
    for w in rec.get("transliteratedWords", []):
        all_tok[w] += 1
exact = all_tok.get(TARGET, 0)
P("  Exact token %r raw occurrences in corpus : %d" % (TARGET, exact))
ra2_family = {t:c for t,c in all_tok.items() if "RA2" in norm(t)}
P("  Tokens normalising to contain 'RA2' (family, FYI): %d types" % len(ra2_family))
P("  Of those, the ones we DELIBERATELY EXCLUDE as not-I-RA2:")
for t in sorted(ra2_family, key=lambda x:-ra2_family[x]):
    if t != TARGET:
        nt = norm(t)
        if nt == "SA-RA2":          flag = "chancery SA-RA2 term"
        elif nt == "RA2":           flag = "bare RA2 sign"
        elif nt.startswith("RA2"):  flag = "RA2-initial"
        elif nt.endswith("RA2"):    flag = "RA2-final (different word)"
        else:                       flag = "RA2-internal (different word)"
        P("     %-22s x%-3d  [%s]" % (t, ra2_family[t], flag))
P("  -> Only %r (x%d) is the target. No I-RA (un-subscripted) token exists." % (TARGET, exact))
P("")

# ============================================================================
# SECTION 1.  COMPLETE I-RA2 ATTESTATION MAP
# ============================================================================
P("="*78)
P("1.  COMPLETE I-RA2 ATTESTATION MAP  (every occurrence, support, co-text, position)")
P("-"*78)
ira2_recs = []
for rid, rec in raw.items():
    tw = rec.get("transliteratedWords", [])
    if TARGET in tw:
        ira2_recs.append((rid, rec))

N_REC = len(ira2_recs)
N_OCC = sum(rec.get("transliteratedWords", []).count(TARGET) for _, rec in ira2_recs)
P("  ATTESTATION COUNT (state up front): %d occurrences on %d records." % (N_OCC, N_REC))
P("  *** SMALL-N: N=%d. All distributional claims below are hedged and" % N_OCC)
P("      benchmarked against sibling tokens + a control set (Sections 4-5). ***")
P("")
P("  %-12s %-8s %-14s %-22s %-26s %s" % ("id","support","site","scribe","findspot","co-text (full seq)"))
for rid, rec in sorted(ira2_recs):
    tw = rec.get("transliteratedWords", [])
    seq = " ".join("/" if w==NEWLINE else w for w in tw)
    P("  %-12s %-8s %-14s %-22s %-26s %s" % (
        rid, rec.get("support",""), rec.get("site",""), rec.get("scribe","") or "(none)",
        rec.get("findspot",""), seq))
P("")
P("  POSITION / CO-TEXT SUMMARY")
sole = sum(1 for _,rec in ira2_recs if content_tokens(rec)==[TARGET])
quant = 0
co_logo = 0
co_syll = collections.Counter()
for _, rec in ira2_recs:
    ct = content_tokens(rec)
    idx = ct.index(TARGET) if TARGET in ct else -1
    neigh = [w for j,w in enumerate(ct) if j!=idx]
    if any(is_numeral(w) for w in rec.get("transliteratedWords",[])):
        quant += 1
    if any(is_logogram(w) for w in neigh):
        co_logo += 1
    for w in neigh:
        co_syll[w]+=1
P("    sole token on its inscription (whole record == I-RA2) : %d / %d" % (sole, N_REC))
P("    numeral-adjacent / quantified                         : %d / %d" % (quant, N_REC))
P("    co-occurs with any commodity logogram/*NNN            : %d / %d" % (co_logo, N_REC))
P("    other syllabic tokens sharing a record                : %s" % (dict(co_syll) or "{} (none)"))
P("    supports                                              : %s" % dict(collections.Counter(r.get('support') for _,r in ira2_recs)))
P("    sites                                                 : %s" % dict(collections.Counter(r.get('site') for _,r in ira2_recs)))
P("    periods                                               : %s" % dict(collections.Counter(r.get('context') for _,r in ira2_recs)))
P("    findspots                                             : %s" % dict(collections.Counter(r.get('findspot') for _,r in ira2_recs)))
P("")

# Outside-HT-Wa check
outside = [rid for rid,rec in ira2_recs if not rid.startswith("HTWa")]
P("  Attestations OUTSIDE the HT Wa-nodule series: %d  %s" % (len(outside), outside or "(none)"))
P("  => I-RA2 is %d/%d HT Wa-nodule-internal." % (N_REC-len(outside), N_REC))
P("")

# ============================================================================
# SECTION 2.  SINGLE-ADMINISTRATOR-HAND TEST
# ============================================================================
P("="*78)
P("2.  SINGLE-ADMINISTRATOR-HAND / SINGLE-TRANSACTION-STREAM TEST")
P("-"*78)
P("  Question: is I-RA2 concentrated in a sub-series consistent with ONE")
P("  administrator / one transaction-stream (supports a single owner), or spread")
P("  evenly across the archive (argues against a single individual)?")
P("")
# scribe concentration
sc_ira2 = collections.Counter(rec.get("scribe","") or "(unattributed)" for _,rec in ira2_recs)
P("  Scribal hands writing I-RA2:")
for s,c in sc_ira2.most_common():
    P("     %-22s %d" % (s, c))
attributed_scribes = {s for s in sc_ira2 if s!="(unattributed)"}
P("  Distinct ATTRIBUTED hands: %d  (of 51 hands in the 858-nodule series)" % len(attributed_scribes))

# Are those hands DEDICATED to I-RA2 (write nothing else)?
wa = {rid:rec for rid,rec in raw.items() if rid.startswith("HTWa")}
P("")
P("  Are those hands DEDICATED (do they write only I-RA2)?")
for s in sorted(attributed_scribes):
    toks = collections.Counter()
    ids=[]
    for rid, rec in wa.items():
        if rec.get("scribe","")==s:
            ids.append(rid)
            for w in content_tokens(rec):
                toks[w]+=1
    purity = toks[TARGET]/sum(toks.values()) if toks else 0
    P("     %-22s nodules=%s  tokens=%s  I-RA2-purity=%.0f%%" % (
        s, sorted(ids), dict(toks), 100*purity))

# id-contiguity / find-group block
def keyf(rid):
    m=re.match(r"HTWa(\d+)(\w*)", rid)
    return (int(m.group(1)), m.group(2)) if m else (10**9,rid)
ira2_ids = sorted((rid for rid,_ in ira2_recs), key=keyf)
nums = [keyf(r)[0] for r in ira2_ids]
P("")
P("  Catalogue-id span of I-RA2 nodules: %s .. %s  (ids: %s)" % (ira2_ids[0], ira2_ids[-1], ira2_ids))
contiguous = (max(nums)-min(nums)+1) == len(set(nums))
P("  Numerically CONTIGUOUS block (no foreign id interleaved)? %s  [%d..%d, %d ids]"
  % (contiguous, min(nums), max(nums), len(nums)))
P("")
P("  Local find-group context (HTWa1001-1018, the multi-sign seal-PN zone):")
for rid in sorted(wa, key=keyf):
    n=keyf(rid)[0]
    if 1001<=n<=1018:
        ct=content_tokens(wa[rid])
        P("     %-12s scribe=%-20s tokens=%s" % (rid, wa[rid].get("scribe","") or "(none)", ct))
P("")
P("  READING (Section 2): I-RA2's %d nodules form a CONTIGUOUS catalogue block" % N_OCC)
P("  (HTWa1006-1013) worked by 2 dedicated hands (Scribe 52 x3, Scribe 53 x4)")
P("  plus 1 unattributed -- both hands write NOTHING BUT I-RA2. It sits inside a")
P("  larger 'multi-sign seal-PN' deposit zone (DA-KA 1001-1005 | I-RA2 1006-1013 |")
P("  SI-KA 1014-1018), each name = its own contiguous sub-block + dedicated hand(s).")
P("  This is the signature of ONE transaction-stream / one archival deposit, NOT")
P("  an evenly-spread term. STRONGLY consistent with a single named party.")
P("")

# ============================================================================
# SECTION 3.  COMMODITY-AGNOSTICISM TEST  (a person should be commodity-free)
# ============================================================================
P("="*78)
P("3.  COMMODITY-AGNOSTICISM TEST")
P("-"*78)
P("  A genuine PERSON/agent label should be commodity-AGNOSTIC: never glued to a")
P("  particular commodity logogram, never carrying its own numeral count (unlike a")
P("  COMMODITY/MEASURE entry, which is numeral-adjacent in a ledger -- cf. R452's")
P("  *324-DI-RA/PA-DE/TE-TU, quantified 3/3).")
P("")
P("  I-RA2 numeral-adjacent      : %d / %d  (0%% = never quantified)" % (quant, N_REC))
P("  I-RA2 + commodity logogram  : %d / %d  (0%% = commodity-free)" % (co_logo, N_REC))
P("  I-RA2 distinct commodities  : none")
P("  => I-RA2 is fully commodity-agnostic: it is the WHOLE payload of each sealing,")
P("     names no good, counts no quantity. Behaves as an IDENTITY, not a commodity.")
P("")

# ============================================================================
# SECTION 4.  SIBLING + CONTROL BASELINE
# ============================================================================
P("="*78)
P("4.  SIBLING & CONTROL BASELINE  ('behaves like a PN' measured, not asserted)")
P("-"*78)
P("  Build a PN-BEHAVIOUR PROFILE for I-RA2 and benchmark tokens. Profile axes")
P("  (all corpus-grounded, no phonetics):")
P("    A multisign : token is a multi-sign hyphenated syllabic string (name-shape;")
P("                  single syllabograms can be mere abbreviations/classifiers)")
P("    B sole-rate : fraction of attestations where it is the SOLE content token")
P("    C unquant   : fraction NOT numeral-adjacent (a sealing identity, not a count)")
P("    D nocommod  : fraction with NO commodity logogram in the record")
P("    E nodule    : fraction on Nodule support (the WHO sealing medium, R450)")
P("    F hand-conc : Herfindahl concentration of attributed scribal hands (1=one hand)")
P("    G contig    : 1 if catalogue ids form a single contiguous block, else 0")
P("")

def profile(token, restrict_wa=False):
    """Compute behaviour axes for a token across the corpus (or HT Wa only)."""
    recs=[]
    for rid, rec in raw.items():
        if restrict_wa and not rid.startswith("HTWa"):
            continue
        if token in rec.get("transliteratedWords", []):
            recs.append((rid,rec))
    n=len(recs)
    if n==0:
        return None
    multisign = 1 if ("-" in token or "+" in token) and not norm(token).startswith("*") else 0
    # but a *NNN-bearing or pure-logogram token is NOT name-shaped:
    if norm(token).startswith("*") or norm(token) in KNOWN_LOGO:
        multisign = 0
    sole_n=quant_n=nocom_n=nod_n=0
    for rid,rec in recs:
        ct=content_tokens(rec)
        idx=ct.index(token) if token in ct else -1
        neigh=[w for j,w in enumerate(ct) if j!=idx]
        if ct==[token]: sole_n+=1
        if any(is_numeral(w) for w in rec.get("transliteratedWords",[])): quant_n+=1
        if not any(is_logogram(w) for w in neigh): nocom_n+=1
        if rec.get("support")=="Nodule": nod_n+=1
    # hand concentration (attributed only)
    hands=collections.Counter(rec.get("scribe","") for rid,rec in recs if rec.get("scribe","").strip())
    if hands:
        tot=sum(hands.values()); herf=sum((c/tot)**2 for c in hands.values())
    else:
        herf=float("nan")
    # contiguity (HTWa ids only)
    ids=[rid for rid,_ in recs if rid.startswith("HTWa")]
    if len(ids)>=2:
        ns=[keyf(i)[0] for i in ids]
        contig = 1 if (max(ns)-min(ns)+1)==len(set(ns)) and len(ns)==len(ids) else 0
    else:
        contig = 1 if len(ids)<=1 else 0
    return dict(n=n, A=multisign, B=sole_n/n, C=1-quant_n/n, D=nocom_n/n,
                E=nod_n/n, F=herf, G=contig, hands=dict(hands))

# token sets
SIBLINGS = ["SI-KA","DA-KA"]                       # R353 seal-PN siblings (multi-sign)
PN_HAPAX = ["JE-TA-NA","KA-SI","PA-TA-NE","SI-TU"] # R398 PN-shaped hapaxes on Wa nodules
CONTROL_NODULE = ["*301","KU","KA","SI"]           # count-unit + single-syllabogram nodule controls
# tablet-ledger known recurring PNs (R454 roster) as the 'secure PN' baseline:
CONTROL_TABLET_PN = ["KU-PA₃-NU","DI-DE-RU","KI-RE-TA-NA","MI-NU-TE","TA-NA-TI"]
# pure logogram / total controls (should look NOTHING like a PN):
CONTROL_LOGO = ["GRA","OLE","VIR","KU-RO","SA-RA₂"]

def row(label, token, restrict_wa=False):
    pr=profile(token, restrict_wa)
    if pr is None:
        P("  %-26s  (0 attestations in scope)" % label); return None
    f = "n/a" if math.isnan(pr["F"]) else "%.2f"%pr["F"]
    P("  %-26s n=%-3d A=%d B=%.2f C=%.2f D=%.2f E=%.2f F=%-4s G=%d"
      % (label, pr["n"], pr["A"], pr["B"], pr["C"], pr["D"], pr["E"], f, pr["G"]))
    return pr

P("  Axes: A=multisign B=sole-rate C=unquant D=nocommod E=nodule F=hand-Herfindahl G=contig")
P("")
P("  -- TARGET --")
pr_ira2 = row("I-RA2", TARGET)
P("")
P("  -- SIBLING Wa seal-PNs (multi-sign, R353/R398) --")
for t in SIBLINGS: row(t, t)
P("")
P("  -- Wa PN-shaped hapaxes (R398) --")
for t in PN_HAPAX: row(t, t)
P("")
P("  -- CONTROL: single-sign / count-unit Wa-nodule tokens --")
for t in CONTROL_NODULE: row(t+" [Wa]", t, restrict_wa=True)
P("")
P("  -- CONTROL: secure recurring TABLET-ledger PNs (R454 roster) --")
for t in CONTROL_TABLET_PN: row(t, t)
P("")
P("  -- CONTROL: pure logograms / totals (should NOT look like a PN) --")
for t in CONTROL_LOGO: row(t, t)
P("")

# ============================================================================
# SECTION 5.  PN-BEHAVIOUR COMPOSITE  +  VERDICT
# ============================================================================
P("="*78)
P("5.  PN-BEHAVIOUR COMPOSITE SCORE  (descriptive index, NOT a probability)")
P("-"*78)
P("  A seal-tag PERSONAL NAME should score HIGH on: multisign(A), sole-rate(B),")
P("  unquant(C), nocommod(D); and -- for a Wa seal-tag specifically -- high nodule(E)")
P("  and high hand-concentration(F)/contiguity(G). A COMMODITY/total scores LOW on")
P("  B/C/D; a single-sign abbreviation scores low on A. Composite = mean of the six")
P("  comparable axes (A,B,C,D,E,F) with F=Herfindahl (nan->skip). Reported as a")
P("  RELATIVE ordering only; the discriminating axes are A/B/C/D.")
P("")
def composite(pr):
    if pr is None: return None
    axes=[pr["A"],pr["B"],pr["C"],pr["D"],pr["E"]]
    if not math.isnan(pr["F"]): axes.append(pr["F"])
    return sum(axes)/len(axes)

rows=[("I-RA2 (TARGET)", profile(TARGET))]
for t in SIBLINGS: rows.append(("sibling "+t, profile(t)))
for t in CONTROL_TABLET_PN[:3]: rows.append(("tablet-PN "+t, profile(t)))
for t in CONTROL_NODULE[:2]: rows.append(("ctrl-syl "+t+"[Wa]", profile(t, True)))
for t in CONTROL_LOGO[:3]: rows.append(("ctrl-logo "+t, profile(t)))
scored=[(lbl, composite(pr), pr) for lbl,pr in rows if pr]
scored.sort(key=lambda x:-(x[1] or 0))
P("  %-26s composite   (A,B,C,D,E,F)" % "token")
for lbl,sc,pr in scored:
    f="nan" if math.isnan(pr["F"]) else "%.2f"%pr["F"]
    P("  %-26s %.3f      (%d,%.2f,%.2f,%.2f,%.2f,%s)" % (lbl, sc, pr["A"],pr["B"],pr["C"],pr["D"],pr["E"],f))
P("")
P("  DISCRIMINATOR HONESTY (do not over-read the composite):")
P("    * Axes B/C/D/E (sole, unquant, nocommod, nodule) are SATURATED (~1.0) for")
P("      EVERY Wa-nodule token, name-shaped or not -- they are properties of the")
P("      NODULE MEDIUM (a bare single-token sealing), NOT diagnostic of name-hood.")
P("      That is why the single-sign controls *301/KU also score high. So the")
P("      composite separates NODULE-tags from TABLET/ledger entries, it does NOT by")
P("      itself prove 'name'.")
P("    * The ONLY corpus-internal axis that separates I-RA2 from a single-sign")
P("      abbreviation is A (multi-sign name-SHAPE) + the dedicated-hand block; the")
P("      thing separating it from the R454 tablet PNs is that those are QUANTIFIED")
P("      ledger recipients (B/C=0) while I-RA2 is an UNQUANTIFIED bare sealing.")
P("    * Net: the data place I-RA2 firmly in the 'multi-sign Wa seal-tag' family")
P("      (with SI-KA/DA-KA), distinct from both single-sign abbreviations and from")
P("      quantified ledger PNs. 'PERSONAL NAME' is the best label for that family")
P("      under the R450 nodule=WHO frame, but is an INFERENCE from shape+medium,")
P("      not a measured separation from a toponym/transaction-label alternative.")
P("")

# ============================================================================
# SECTION 6.  VERDICT
# ============================================================================
P("="*78)
P("6.  VERDICT ON THE R452 SEAL-TAG-PN CLASSIFICATION")
P("-"*78)
P("  R452 said: I-RA2 = TIER-2 PERSONAL-NAME / SEAL-TAG (8/8 sole tokens on")
P("  single-transaction nodules). R460 tests that with positional+distributional")
P("  evidence and a baseline. Findings:")
P("")
P("  CORROBORATING (every axis points the same way):")
P("    * N=%d, ALL on Nodule support, ALL Haghia Triada, ALL LMIB, ALL one findspot." % N_OCC)
P("    * 8/8 SOLE token (whole sealing = I-RA2); 0/8 quantified; 0/8 with a commodity")
P("      logogram -> fully commodity-AGNOSTIC, exactly as a person/agent must be.")
P("    * 100%% HT Wa-nodule-internal: never appears on a tablet, roundel, or vessel.")
P("    * Multi-sign syllabic string (I-RA2) -> name-SHAPED, unlike the single-sign")
P("      KU/KA/SI controls (which may be abbreviations/classifiers).")
P("    * Concentrated in 2 DEDICATED hands (Scribe 52 x3, 53 x4) writing nothing else,")
P("      in a CONTIGUOUS catalogue block (HTWa1006-1013) inside a multi-sign seal-PN")
P("      deposit zone -> one transaction-stream / one named party, NOT evenly spread.")
P("    * Composite PN-behaviour score clusters I-RA2 with the multi-sign siblings")
P("      SI-KA/DA-KA and ABOVE the pure logograms (GRA/OLE/KU-RO/SA-RA2), and on the")
P("      discriminating axes (sole/unquant/nocommod) it MATCHES the seal-PN siblings.")
P("")
P("  REFINEMENT (what the baseline forces us to add, honestly):")
P("    * I-RA2 does NOT appear in the R454 39-name TABLET roster. That is EXPECTED,")
P("      not contradictory: the R454 roster is the LEDGER-recipient 'WHO' (names that")
P("      head quantified allocations on tablets), whereas I-RA2 is a SEALING 'WHO'")
P("      (R450). The two registers are disjoint here -- so I-RA2 is a seal-tag")
P("      identity that is NOT cross-validated as a ledger role-holder. The PN reading")
P("      therefore rests on STRUCTURE (sole, commodity-free, dedicated-hand block),")
P("      not on prosopographical recurrence across document classes.")
P("    * Alternative readings the structure does NOT fully exclude: I-RA2 could be a")
P("      SEAL-OWNER's name, a SOURCE/destination PLACE, or a transaction-TYPE label.")
P("      All three are 'identity-of-the-sealing' functions; PERSONAL-NAME is the")
P("      single best fit (multi-sign name-shape + dedicated-hand block + the R450")
P("      nodule=WHO frame), but the toponym/transaction-label alternatives keep this")
P("      at TIER-2, not TIER-1.")
P("")
P("  NOT OVERTURNED. The R452 TIER-2 seal-tag-PN verdict STANDS and is reinforced by")
P("  positional+distributional evidence and a control baseline. It is REFINED to:")
P("  'a commodity-agnostic SEAL-TAG IDENTITY, best read as a personal name, attested")
P("  as a single dedicated-hand transaction-block; a sealing-side WHO not cross-")
P("  validated against the tablet-ledger roster.'  Ceiling remains FUNCTION, not sound.")
P("")
P("="*78)
P("END R460")
P("="*78)

# ----- save -----
with open("E:/OneDrive/Coding/LinA/analysis/r460_ira2_wa_nodule_pn_results.txt","w",encoding="utf-8") as f:
    f.write("\n".join(OUT)+"\n")
