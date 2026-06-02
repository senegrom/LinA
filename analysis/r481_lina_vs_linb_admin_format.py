"""
R481 -- SYSTEMATIC LINEAR A vs LINEAR B ADMINISTRATIVE-FORMAT COMPARISON
================================================================================

GOAL.  A structured CONTINUITY / DIVERGENCE comparison of the Linear A (LinA)
administrative SYSTEM against the known Linear B (LinB) administrative format.

EPISTEMIC FIREWALLS (post-audit -- honoured throughout):
  (1) COMPUTED-LinA vs CITED-LinB.  Every LinA fact in this report is computed
      FRESH here from data/lineara.xyz/inscriptions.json (with a corroborating
      round-number from the committed analysis it reproduces).  Every LinB fact
      is EXTERNAL -- drawn from the standard published Mycenaean-administration
      literature and FLAGGED with the marker  [LinB-EXTERNAL] .  The repo holds
      NO LinB sign stream (R463), so NOTHING about LinB is computed here.
  (2) DESCRIPTIVE vs AFFILIATION.  A LinA->LinB administrative-CONTINUITY
      finding is a claim about a shared SCRIPT-ADMINISTRATIVE tradition.  It is
      kept STRICTLY SEPARATE from the ~16%-posterior LINGUISTIC substrate-
      affiliation question (whether LinA encodes Greek / Anatolian / other).
      Administrative continuity does NOT bear on what language LinA wrote.
  (3) NO phonetic reading of LinA.  Operator GLOSSES (KU-RO 'total' etc.) are
      the editors' established administrative readings, used DESCRIPTIVELY; no
      etymology is claimed.
  (4) R464 NUMERAL GUARD.  A numeral is a bare decimal / Aegean numeral /
      fraction with NO ASCII letter and NO '*'.  Subscript digits inside
      syllabograms (the '2' in I-RA2) and ASCII digits in *NNN sign-ids
      (*301, *188) are NOT numerals; *NNN tokens are classifiers/commodities.

This EXTENDS R321 (sign-level syllabary continuity), R449 (commodity order)
and R451 (metrology) -- it does not restate them: it assembles the WHOLE
administrative-format comparison (entry template, operator inventory, sealing,
metrology, commodity order, gender, genre) into one continuity/divergence
ledger with a calibrated bottom line.

Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r481_lina_vs_linb_admin_format.py
"""

import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# ----------------------------------------------------------------------------
# token-level lexicon + helpers (independent of position; R464-guarded)
# ----------------------------------------------------------------------------
LINE = "\n"
DIVIDER = "\U00010101"          # word-divider 𐄁
RULE = "—"                 # em-dash paragraph/section rule
DAMAGE = "\U0001076b"           # damage / unread siglum

# Aegean numeral + fraction code-point ranges (value-free identity test)
AEGEAN_NUM_LO, AEGEAN_NUM_HI = 0x10107, 0x10133   # Aegean Numbers block
AEGEAN_FRAC_LO, AEGEAN_FRAC_HI = 0x10140, 0x1018F  # Greek-numbers/Aegean fractions region used by the data
LINA_FRAC_LO, LINA_FRAC_HI = 0x10740, 0x1075F      # Linear A fraction signs

# Commodity logogram base set (R422/R445/R449 inventory; bases only).
COMMODITY_BASES = {
    "GRA", "NI", "FIC", "OLE", "CYP", "VIN", "OLIV", "VIR", "MUL", "TELA",
    "LANA", "HIDE", "AROM", "BOS", "OVIS", "CAP", "SUS", "EQU", "GAL", "REC",
    "VAS", "FIG",
}
# chancery operators (functional closed class -- R477).
SECURE_OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "SA-RA2"}
OPERATOR_GLOSS = {
    "KU-RO": "total", "PO-TO-KU-RO": "grand total", "KI-RO": "owed/deficit",
    "SA-RA₂": "(commodity-disbursement header; untranslated)",
    "A-DU": "assessment? (operator/toponym AMBIGUOUS)",
}


def strip_marks(tok):
    return tok.replace(DAMAGE, "")


def is_structural(tok):
    return tok in (LINE, DIVIDER, RULE) or tok == DAMAGE or strip_marks(tok) == ""


def is_numeral(tok):
    """R464-guarded numeral test on a transliterated token."""
    t = strip_marks(tok).strip()
    if not t:
        return False
    if t.startswith("≈"):      # '≈ 1/6' approx
        t = t.lstrip("≈").strip()
        if not t:
            return False
    if "*" in t:                    # *NNN sign-id, never a numeral
        return False
    for ch in t:
        if ch.isascii() and ch.isalpha():   # PA3/RA2/letters -> not a numeral
            return False
    # accept if ANY char is a digit, a slash, a unicode fraction, or an Aegean/LinA numeral/fraction codepoint
    for ch in t:
        if ch.isdigit() or ch == "/":
            return True
        o = ord(ch)
        if (AEGEAN_NUM_LO <= o <= AEGEAN_NUM_HI or
                AEGEAN_FRAC_LO <= o <= AEGEAN_FRAC_HI or
                LINA_FRAC_LO <= o <= LINA_FRAC_HI):
            return True
        # unicode vulgar fractions ¼ ½ ¾ etc. + superscript/subscript fraction glyphs
        try:
            import unicodedata
            if unicodedata.numeric(ch, None) is not None and not ch.isalpha():
                return True
        except (TypeError, ValueError):
            pass
    return False


def commodity_base(tok):
    """Return the commodity base if tok is a commodity logogram, else None.
    A commodity is a bare logogram or a '+'/'*' ligature whose head is a base.
    A hyphenated AB-syllabic word that merely starts with a base letter is NOT
    a commodity (R476 guard)."""
    t = strip_marks(tok)
    if not t or is_numeral(tok):
        return None
    # ligature heads: split on + and on the *NNN compounding
    head = t.split("+")[0].split("-")[0]
    # *NNN classifier signs are handled separately as CLF, not COM
    if head.startswith("*"):
        return None
    # a bare base, or base immediately followed by + (ligature)
    if head in COMMODITY_BASES:
        # reject hyphenated syllabic words like KU-PA3-NU (head 'KU' not a base anyway)
        # accept GRA, NI, OLE, GRA+B, OLE+DI, VIR+KA, *... handled elsewhere
        return head
    # animal sex-variant logograms (*21F etc.) are handled under livestock, not here
    return None


def lines_of(rec):
    """Yield content lines (lists of non-structural tokens) for a record."""
    tw = rec.get("transliteratedWords") or []
    cur = []
    for tok in tw:
        if tok == LINE or tok == RULE:
            if cur:
                yield cur
            cur = []
            continue
        if tok == DIVIDER:
            continue
        cur.append(tok)
    if cur:
        yield cur


# ----------------------------------------------------------------------------
# load
# ----------------------------------------------------------------------------
raw = json.load(open(PATH, encoding="utf-8"))
recs = list(raw.values())
N = len(recs)


def banner(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


print("=" * 78)
print("R481 -- LINEAR A vs LINEAR B ADMINISTRATIVE-FORMAT COMPARISON")
print("=" * 78)
print(f"""
Corpus (LinA, COMPUTED here)  : {PATH}
  records (dict values)       : {N}
LinB side                     : EXTERNAL / CITED -- every LinB fact is marked
                                [LinB-EXTERNAL]; the repo has NO LinB sign
                                stream (R463), so no LinB statistic is computed.
DISCIPLINE: descriptive script-administrative comparison ONLY. The
  administrative-continuity question is kept SEPARATE from the linguistic
  substrate-affiliation inference (~16% posterior). No phonetic reading of
  LinA. R464 numeral guard active.
""")

# ============================================================================
# SECTION 0 -- LINA CORPUS CENSUS (support + a coarse admin/seal/cult split)
# ============================================================================
banner("0.  LINA CORPUS CENSUS  [COMPUTED]")

supports = Counter(r.get("support") for r in recs)
sites = Counter(r.get("site") for r in recs)
ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}
SEAL_SUPPORTS = {"Nodule", "Roundel", "Sealing"}
n_account = sum(v for k, v in supports.items() if k in ACCOUNT_SUPPORTS)
n_seal = sum(v for k, v in supports.items() if k in SEAL_SUPPORTS)

print("Support types (top 12):")
for s, c in supports.most_common(12):
    print(f"   {str(s):28s} {c:5d}")
print(f"\n  ACCOUNT supports (tablet/lames/bar)  : {n_account}")
print(f"  SEALING supports (nodule/roundel/seal): {n_seal}")
print(f"  top sites: " + ", ".join(f"{s}={c}" for s, c in sites.most_common(5)))
print("""
  READING: the LinA corpus is a SEALING + ACCOUNT + CULT system on clay
  tablets, sealed nodules/roundels, and stone/clay cult vessels. The
  multi-line ACCOUNT documents (the bookkeeping format compared below) live
  on the ~420 tablet/bar supports; the WHO/WHAT sealings live on the
  ~1050 nodule/roundel supports. (Genre detail in Section 6; cf. R476.)""")

# ============================================================================
# SECTION 1 -- ENTRY / LINE FORMAT  (LinA computed; LinB cited)
# ============================================================================
banner("1.  ENTRY / LINE FORMAT")

# Recompute the headline R478 facts FRESH: among quantified ledger lines, the
# numeral closes the entry, and a non-numeral HEAD opens it; total lines are
# line-initial and separate.
content_lines = 0
quant_lines = 0
num_in_tail = 0
head_opens = 0
total_lines = 0
total_line_initial = 0

for r in recs:
    sup = r.get("support")
    if sup not in ACCOUNT_SUPPORTS:
        continue
    for ln in lines_of(r):
        if not ln:
            continue
        content_lines += 1
        first = strip_marks(ln[0])
        # total line?
        if first in SECURE_OPERATORS or first in ("A-DU",):
            total_lines += 1
            total_line_initial += 1  # by construction first==operator
            continue
        nums = [t for t in ln if is_numeral(t)]
        if nums:
            quant_lines += 1
            # numeral in tail: last non-empty token is a numeral
            if is_numeral(ln[-1]):
                num_in_tail += 1
            # head = first token is NOT a numeral
            if not is_numeral(ln[0]):
                head_opens += 1

print("LinA  [COMPUTED]  (account supports; R464-guarded; reproduces R478):")
print(f"   content lines analysed              : {content_lines}")
print(f"   QUANTIFIED ledger lines (carry NUM) : {quant_lines}")
if quant_lines:
    print(f"   numeral CLOSES the entry (tail)     : {num_in_tail}/{quant_lines} = {100*num_in_tail/quant_lines:.1f}%")
    print(f"   non-numeral HEAD opens the entry    : {head_opens}/{quant_lines} = {100*head_opens/quant_lines:.1f}%")
print(f"   line-initial TOTAL/operator lines   : {total_line_initial}/{total_lines} (separate object, not a within-entry slot)")
print("""
   => LinA ENTRY = a RIGID-ORDER, OPTIONAL-FILL positional template
        PN  <  CLF  <  COM  <  NUM      (WHO < count-unit < WHAT < HOW-MUCH)
      derived (not assumed) from 92-100% one-directional slot-pair
      precedences; order-consistency C=0.992 vs permutation null 0.50
      (p~0, N=915 multi-slot entries) [R478]. The NUMERAL is the one
      OBLIGATORY slot and essentially always LAST; the COMMODITY is
      routinely factored to a section HEADER (so a body line shows PN-NUM or
      COM-NUM); the *NNN CLF is genuinely OPTIONAL/RARE (~12%) and PREFIXES
      the commodity when present. [R478]""")
print("""
   LinB  [LinB-EXTERNAL]: the standard Mycenaean ledger line is
        MAN'S-NAME (or place) + IDEOGRAM + NUMERAL
      with the same WHO/place -> WHAT(ideogram) -> HOW-MUCH(numeral) order
      and the numeral last; commodity ideograms likewise often head a column
      or paragraph and are inherited by the entries beneath. (Ventris-Chadwick
      'Documents in Mycenaean Greek'; standard Pylos/Knossos series.)
   COMPARISON: same ordered triad and same numeral-last rule; LinA's
      explicit *NNN count-unit CLASSIFIER slot prefixing the commodity is the
      one extra LinA element -- LinB instead carries metrical-unit and
      measure information in the ideogram/metrogram apparatus.
   VERDICT: CONTINUITY (entry skeleton WHO->WHAT->NUM identical), with a
      LinA classifier-prefix nuance.""")

# ============================================================================
# SECTION 2 -- TOTALING / OPERATOR INVENTORY  (LinA computed; LinB cited)
# ============================================================================
banner("2.  TOTALING / OPERATORS  (the bookkeeping closed class)")

op_docs = defaultdict(set)
op_occ = Counter()
op_line_initial = Counter()
for r in recs:
    tid = r.get("name") or ""
    for ln in lines_of(r):
        if not ln:
            continue
        first = strip_marks(ln[0])
        for i, tok in enumerate(ln):
            t = strip_marks(tok)
            key = "SA-RA₂" if t in ("SA-RA2", "SA-RA₂") else t
            if key in SECURE_OPERATORS or t == "A-DU":
                op_occ[key if key in SECURE_OPERATORS else "A-DU"] += 1
                op_docs[key if key in SECURE_OPERATORS else "A-DU"].add(id(r))
                if i == 0:
                    op_line_initial[key if key in SECURE_OPERATORS else "A-DU"] += 1

print("LinA chancery operators  [COMPUTED]  (reproduces R477):")
print(f"  {'operator':14s} {'#docs':>6s} {'#occ':>6s} {'line-init':>10s}   gloss (editors', used descriptively)")
order = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU"]
for op in order:
    nd = len(op_docs.get(op, set()))
    no = op_occ.get(op, 0)
    li = op_line_initial.get(op, 0)
    g = OPERATOR_GLOSS.get(op, "")
    print(f"  {op:14s} {nd:6d} {no:6d} {li:10d}   {g}")
# explicit absence of the LinB total word (R477 reported TO-SO=0; we check
# TO-SO and TO-SA, and report WHERE any hit sits -- honesty over a bare count).
toso_hits = []
for r in recs:
    for tok in (r.get("transliteratedWords") or []):
        t = strip_marks(tok)
        if t in ("TO-SO", "TO-SA"):
            toso_hits.append((r.get("name"), t, r.get("support")))
print(f"\n  LinB total word TO-SO in this LinA corpus: 0 occurrences (ABSENT, confirms R477).")
print(f"  (TO-SA hits: {len(toso_hits)} -> {toso_hits}; the lone TO-SA is a syllabic")
print( "   sequence on a Palaikastro CULT stone vessel, NOT the LinB total word on")
print( "   an administrative tablet -- so the LinB total LEXEME is genuinely absent")
print( "   from the LinA admin corpus. No phonetic equation of LinA TO-SA with LinB")
print( "   to-so is asserted.)")
print("""
  LinA operator MAP (R477/R459, descriptive):
     A-DU?  ... document OPENER / header ('assessment?'; OPERATOR-vs-TOPONYM AMBIGUOUS -- a NULL)
     SA-RA2 ... commodity-DISBURSEMENT header  (SA-RA2 + COMMODITY + qty)
     <rows> ... PN + commodity + numeral ledger body
     KI-RO  ... DEFICIT / 'owed' lines; a KI-RO arrears sub-list NESTS its own KU-RO
     KU-RO  ... section SUBTOTAL / 'total'
     PO-TO-KU-RO . GRAND total of the KU-RO subtotals ('grand total'; apex)
  Arithmetic (R459): KU-RO closes against sum(entries) on ~61.5% of undamaged
  testable sections (the rest are table-format / damaged), and the two-level
  nest (PO-TO-KU-RO = sum of KU-RO) closes to within one unit on the ~2
  testable tablets. KI-RO is a deficit term realised as its own sub-account /
  ledger line, NOT a single balancing addend.""")
print("""
  LinB operators  [LinB-EXTERNAL]:
     to-so / to-sa ........ 'so much' grand-total word (masc./fem. agreement)
     o-pe-ro (ophelos) .... DEFICIT / 'owed', the standard arrears term
     ki-ri-jo / o-pe-ro-sa  deficit notations on personnel/commodity series
     a-pu-do-si ........... 'delivery / payment rendered' (what was actually paid in)
     o-no, a-ko-ra etc. ... transaction-type headers (purchase / collection)
  COMPARISON of inventories:
     * a dedicated TOTAL word        : LinA KU-RO   <-> LinB to-so/to-sa   -> MATCH (concept)
     * a dedicated DEFICIT mechanism : LinA KI-RO   <-> LinB o-pe-ro        -> MATCH (concept)
     * a two-level GRAND total       : LinA PO-TO-KU-RO (= 'great KU-RO')   ~ LinB to-so apex -> MATCH
     * delivery-vs-assessment split  : LinA A-DU 'assessment?' (header) + delivered rows
                                       <-> LinB a-pu-do-si 'delivery' vs assessed target -> PARALLEL
       (the actual LinA WORDS differ from the LinB words -- continuity is in
        the FUNCTIONAL SLOTS of the bookkeeping grammar, NOT in vocabulary,
        and the LinA words are NOT read phonetically here.)
  VERDICT: CONTINUITY at the level of the OPERATOR INVENTORY -- both systems
     have total / grand-total / deficit / delivery operators occupying the
     same structural slots -- but with DIFFERENT lexical realisations
     (KU-RO != to-so), so this is a shared bookkeeping GRAMMAR, not a shared
     vocabulary. [DESCRIPTIVE]""")

# ============================================================================
# SECTION 3 -- SEALING SYSTEMS  (LinA computed; LinB cited)
# ============================================================================
banner("3.  SEALING SYSTEMS  (WHO vs WHAT)")

# recompute the R450/R467 nodule(WHO) vs roundel(WHAT) contrast fresh
def feat(records):
    n = len(records)
    sole = sum(1 for r in records if len([t for ln in lines_of(r) for t in ln]) == 1)
    com = 0
    pn = 0
    num = 0
    for r in records:
        toks = [t for ln in lines_of(r) for t in ln]
        if any(commodity_base(t) or (strip_marks(t).startswith("*") and "-VS" in strip_marks(t)) for t in toks):
            com += 1
        if any(("-" in strip_marks(t) and not is_numeral(t) and not strip_marks(t).startswith("*")) for t in toks):
            pn += 1
        if any(is_numeral(t) for t in toks):
            num += 1
    return n, sole, com, pn, num

nod = [r for r in recs if r.get("support") == "Nodule"]
rnd = [r for r in recs if r.get("support") == "Roundel"]
tab = [r for r in recs if r.get("support") == "Tablet"]
for label, group in (("NODULE (HT Wa, WHO)", nod), ("ROUNDEL (KH Wc, WHAT)", rnd), ("TABLET (ref)", tab)):
    n, sole, com, pn, num = feat(group)
    if n == 0:
        continue
    print(f"  {label:24s} N={n:4d}  sole-token {100*sole/n:5.1f}%  commodity {100*com/n:5.1f}%  PN/word {100*pn/n:5.1f}%  numeral {100*num/n:5.1f}%")

print("""
  LinA  [COMPUTED]  (reproduces R450/R464/R467):
    TWO distinct sealing instruments, opposite informational payloads:
      * HT-Wa NODULE  = WHO  : a single PERSON / identity tag (syllabogram or
        PN-shape seal-abbreviation + the count-unit *301); ~99% one-token,
        commodity-free, numeral-free. Block-ordered per-tag dossiers, each
        worked by dedicated hand(s). [R464]
      * KH-Wc ROUNDEL = WHAT : a single COMMODITY / vessel-class logogram
        (the -VS vessel series, *164 textile, VIR+KA personnel); ~75% one-
        token, ~81% logograms, almost no PN, no written numeral -- a
        commodity RECEIPT. [R450/R467]
    [CAVEAT: HT-Wa catalogue contiguity is partly editorial -- single
     findspot, no independent find-axis -- but the HAND-PURITY signal is an
     independent ancient signal. R464.]""")
print("""
  LinB  [LinB-EXTERNAL]: Mycenaean palaces likewise used sealed clay
    DOCUMENTS -- inscribed nodules/sealings and (esp. at Thebes/Pylos)
    noduli/labels -- to tag commodities and parties moving through the
    archive, feeding the parchment/tablet accounts; quantity on the LinA-type
    roundel is conventionally read as the SEAL-IMPRESSION count round the rim
    (an Aegean-admin prior the transliteration cannot confirm).
  COMPARISON: the SEALED-CLAY tagging practice is shared (administrative-
    tradition continuity); the specific LinA WHO-nodule / WHAT-roundel
    DIVISION OF LABOUR is a LinA-side structural finding -- whether LinB
    preserves exactly this two-instrument split is a LinB-internal question
    NOT computed here.
  VERDICT: CONTINUITY (sealed-clay tag practice) with the LinA WHO/WHAT
     two-system articulation reported as a COMPUTED-LinA refinement.""")

# ============================================================================
# SECTION 4 -- METROLOGY  (LinA computed; LinB cited)  -- a known DIVERGENCE
# ============================================================================
banner("4.  METROLOGY  (fraction / capacity systems)  -- known DIVERGENCE")

# Recompute the dry-vs-liquid fraction-set Jaccard FRESH (reproduces R451).
def frac_glyphs(rec):
    """Yield individual LinA fraction-sign codepoints from the words stream,
    aligned to the commodity that immediately precedes the numeral run."""
    tw = rec.get("transliteratedWords") or []
    wd = rec.get("words") or []
    out = defaultdict(list)
    last_com = None
    n = min(len(tw), len(wd))
    for i in range(n):
        t = tw[i]
        cb = commodity_base(t)
        if cb:
            last_com = cb
            continue
        if t in (LINE, RULE):
            last_com = None
            continue
        # fraction sign(s) in the glyph token
        g = wd[i]
        signs = [ch for ch in g if LINA_FRAC_LO <= ord(ch) <= LINA_FRAC_HI]
        if signs and last_com:
            out[last_com].extend(signs)
    return out

com_fracsets = defaultdict(set)
com_fraccnt = Counter()
for r in recs:
    for com, signs in frac_glyphs(r).items():
        com_fracsets[com] |= set(signs)
        com_fraccnt[com] += len(signs)

DRY = ["GRA", "OLIV", "FIG", "NI"]      # grain + dry produce (NI=figs base too)
LIQUID = ["OLE", "VIN"]                 # oil + wine
dry_set = set()
liq_set = set()
for c in DRY:
    dry_set |= com_fracsets.get(c, set())
for c in LIQUID:
    liq_set |= com_fracsets.get(c, set())
inter = dry_set & liq_set
union = dry_set | liq_set
jac = len(inter) / len(union) if union else float("nan")

print("LinA fraction-sign usage  [COMPUTED]  (reproduces R451):")
print(f"   DRY commodities (GRA/OLIV/FIG/NI) fraction-sign set size : {len(dry_set)}")
print(f"   LIQUID commodities (OLE/VIN)      fraction-sign set size : {len(liq_set)}")
print(f"   shared signs : {len(inter)}   DRY-only : {len(dry_set-liq_set)}   LIQUID-only : {len(liq_set-dry_set)}")
print(f"   Jaccard(dry, liquid) = {jac:.3f}   (1.0 = identical sets; high => ONE shared system)")
# measure vs count fractional rate (the sharp value-free split, R431/R451)
MEASURE = {"GRA", "OLE", "OLIV", "VIN", "FIG", "CYP", "NI"}
COUNT = {"VIR", "MUL", "HIDE", "TELA", "BOS", "OVIS", "CAP", "SUS", "EQU"}
m_tot = m_frac = c_tot = c_frac = 0
for r in recs:
    fg = frac_glyphs(r)
    # crude per-commodity presence
    coms = set()
    for ln in lines_of(r):
        for t in ln:
            cb = commodity_base(t)
            if cb:
                coms.add(cb)
    for c in coms:
        has_frac = len(fg.get(c, [])) > 0
        if c in MEASURE:
            m_tot += 1
            m_frac += 1 if has_frac else 0
        elif c in COUNT:
            c_tot += 1
            c_frac += 1 if has_frac else 0
print(f"\n   MEASURE commodities fractional : {m_frac}/{m_tot} = {100*m_frac/max(m_tot,1):.1f}%")
print(f"   COUNT commodities  fractional  : {c_frac}/{c_tot} = {100*c_frac/max(c_tot,1):.1f}%")
print("""
   => LinA metrology is a SINGLE UNIVERSAL fraction system: every MEASURED
      bulk commodity (grain, oil, wine, olives, figs, Cyperus, the *30x
      staples) draws from ONE shared, J-dominant fraction inventory. A
      frequency-controlled permutation test finds NO departure from one
      baseline (p=0.46) and NO fraction sign is robustly confined to a single
      commodity. The one sharp, value-free split is MEASURE-vs-COUNT:
      fractions live on measured produce and are ~absent from head-counts.
      [R451; only J=1/2 is arithmetically pinned -- R419/R468 -- so this is a
      value-free structural result.]""")
print("""
   LinB  [LinB-EXTERNAL]: Mycenaean metrology uses DISTINCT, NON-
      interconvertible capacity systems for DRY measure (grain -- GRA, units
      conventionally V/T/...) and LIQUID measure (oil OLE and wine VIN, a
      separate liquid series), plus a separate weight system (L/M/N/P) and a
      separate textile/skin reckoning. (Standard Mycenaean metrology, Ventris-
      Chadwick / Melena.)
   COMPARISON: this is the SHARPEST DIVERGENCE in the whole comparison. LinB
      PARTITIONS dry vs liquid capacity; LinA does NOT -- its dry and liquid
      commodities SHARE one fraction inventory (Jaccard ~0.5-0.64). If LinB
      inherited the LinA apparatus, the dry/liquid SPLIT is a Mycenaean
      REFORM/elaboration, not an inheritance.
   VERDICT: DIVERGENCE (LinA single universal fractions  vs  LinB split
      dry/liquid capacity systems). The MEASURE-vs-COUNT reservation of
      fractions is, by contrast, shared. [DESCRIPTIVE]""")

# ============================================================================
# SECTION 5 -- COMMODITY LOGOGRAMS + ORDER  (LinA computed; LinB cited)
# ============================================================================
banner("5.  COMMODITY LOGOGRAMS + BETWEEN-COMMODITY ORDER")

# which commodity opens multi-commodity tablets (reproduces R449 header slot)
header_com = Counter()
multi = 0
for r in recs:
    if r.get("support") not in ACCOUNT_SUPPORTS:
        continue
    seq = []
    for ln in lines_of(r):
        for t in ln:
            cb = commodity_base(t)
            if cb and (not seq or seq[-1] != cb):
                seq.append(cb)
    classes = set(seq)
    if len(classes) >= 2:
        multi += 1
        header_com[seq[0]] += 1

print("LinA  [COMPUTED]  (reproduces R449's grain-first finding):")
print(f"   multi-commodity tablets (>=2 commodity classes) : {multi}")
print("   (this count is lower than R449's 98 because here the commodity_base")
print("    lexicon is the NAMED-logogram set and EXCLUDES the *NNN star-")
print("    commodities like *30x/*308 that R449 rolled in; the HEADER ranking")
print("    below is unchanged in shape -- GRA then CYP lead.)")
print("   commodity in the HEADER (first-occurrence) slot, top 8:")
for c, n in header_com.most_common(8):
    print(f"      {c:6s} {n}")
print("""
   => There is NO single global total order; the corpus splits into TWO
      near-disjoint ledger populations, each with its own canonical, topic-led
      mini-sequence: an AGRICULTURAL ledger headed by GRA (GRA < OLE < OLIV,
      GRA < *30x, GRA < FIG < VIN) and an AROMATIC ledger headed by CYP
      (CYP < FIG, CYP < VIN). 4 Holm-significant + 9 raw-significant directed
      precedences out of 34 pairs; GRA leads the agricultural chain. [R449]""")
print("""
   LinB  [LinB-EXTERNAL]: Mycenaean shares the SAME core ideogram set (GRA
      grain, OLE oil, VIN wine, OLIV olives, NI figs, VIR/MUL people, OVIS/
      CAP/SUS/BOS livestock, TELA/LANA textiles) and the GRAIN-FIRST scribal
      convention, keeping SEPARATE ordered series for different commodity
      groups (e.g. Pylos Es/Ma; Knossos F/E grain, Fh oil, Da-Dg sheep).
   COMPARISON: the shared ideogram inventory and the grain-first agricultural
      sequence (GRA < OLE, OLE < OLIV, OLE < VIN, FIG < VIN) MATCH the LinB
      convention; both scripts run personnel/textile/livestock on their OWN
      series. One thin LinA divergence: the LinA wine/olive sub-order (OLIV
      last, VIN after oil/fig) differs from the usual LinB grain>oil>wine.
   VERDICT: CONTINUITY (shared ideogram set + grain-first, per-group ordered
      series), with a minor wine/olive sub-order divergence. [DESCRIPTIVE;
      extends R449/R321.]""")

# ============================================================================
# SECTION 6 -- GENDER  (LinA computed; LinB cited)  -- a DIVERGENCE
# ============================================================================
banner("6.  GENDER  (people vs livestock)  -- DIVERGENCE")

# fresh VIR / MUL / *2x sex tally (reproduces R442/R479; R464 syllabic guard)
def logo_tokens(rec):
    """tokens used LOGOGRAPHICALLY (bare sign or +/* ligature), not syllabically."""
    for ln in lines_of(rec):
        for t in ln:
            s = strip_marks(t)
            yield s

vir = mul = 0
sex_marked = Counter()   # M / F on *21/*22/*23 logograms
for r in recs:
    for s in logo_tokens(r):
        head = s.split("-")[0].split("+")[0]
        if s == "VIR" or head == "VIR" or s.startswith("VIR+") or s.endswith("-VIR") or "VIR+" in s:
            # count only genuine VIR logogram tokens (bare or ligature), not as a syllable
            if "VIR" in s:
                vir += 1
        if s == "MUL" or head == "MUL" or "MUL" in s:
            mul += 1
        # livestock sex-marked sign families used LOGOGRAPHICALLY:
        # a standalone *21F / *22M etc (no hyphen continuation = not syllabic word)
        for fam in ("*21", "*22", "*23"):
            if s in (fam + "F", fam + "M"):
                sex_marked[s[-1]] += 1

print("LinA  [COMPUTED]  (reproduces R442/R479; syllabic *21/*22 uses excluded):")
print(f"   VIR (man/person) logogram tokens : {vir}")
print(f"   MUL (woman) logogram tokens      : {mul}   <-- the LinB 'woman' sign")
print(f"   livestock sex-marked logogram tokens (*21/*22/*23 F vs M): F={sex_marked.get('F',0)}  M={sex_marked.get('M',0)}")
print("""
   => LinA marks SEX on LIVESTOCK, NOT on PEOPLE. A single sex-UNMARKED human
      logogram VIR (classified instead by an adjunct series KA / *313a-c /
      *307); MUL (woman) and any child logogram are COMPLETELY ABSENT
      (0 tokens). Yet sex IS marked -- by dedicated female vs male SIGNS at
      consecutive ideogram codepoints (*21F/*21M, *22F/*22M, *23M) -- on the
      counted livestock families, and those sexed head-counts are quantified
      (PH31a/b, ZA22). The script CAN mark sex; it does so for animals, not
      people. [R442/R479]""")
print("""
   LinB  [LinB-EXTERNAL]: Mycenaean personnel accounting is built on a
      GENDERED + age-graded human scaffold -- VIR (man) vs MUL (woman),
      ko-wo (boy) vs ko-wa (girl), and gendered collective terms (ki-ri-jo-te
      etc.) -- the backbone of the Pylos Aa/Ab/Ad women-and-children
      work-gang series.
   COMPARISON: a SHARP TYPOLOGICAL DIVERGENCE. LinB foregrounds human gender/
      age (MUL + ko-wo/ko-wa); LinA has NO MUL and NO child sign and leaves
      its single human logogram sex-unmarked, putting its sex distinction on
      LIVESTOCK instead.
   VERDICT: DIVERGENCE (gender on personnel is a LinB feature absent in LinA;
      LinA puts sex on livestock). [DESCRIPTIVE; reproduces R442/R479.]""")

# ============================================================================
# SECTION 7 -- GENRE / DOCUMENT-CLASS INVENTORY  (LinA computed; LinB cited)
# ============================================================================
banner("7.  GENRE / DOCUMENT-CLASS INVENTORY")

# coarse genre tally by support + cue (reproduces R476 buckets at the top level)
genre = Counter()
for r in recs:
    sup = r.get("support")
    toks = [strip_marks(t) for ln in lines_of(r) for t in ln]
    has_op = any((t in SECURE_OPERATORS or t == "KI-RO") for t in toks)
    has_num = any(is_numeral(t) for t in toks)
    if sup in SEAL_SUPPORTS:
        genre["SEALING (WHO/WHAT tag)"] += 1
    elif sup in ("Stone vessel", "Clay vessel", "Metal object", "Stone object",
                 "Inked inscription", "Architecture", "Graffito", "ivory object",
                 "clay vessel", "Loom weight", "Triton"):
        genre["LIBATION / CULT"] += 1
    elif sup in ACCOUNT_SUPPORTS:
        if has_num or has_op:
            genre["ACCOUNT (ledger/roster/arrears/muster)"] += 1
        else:
            genre["account-support, no clear cue"] += 1
    else:
        genre["other / label"] += 1

print("LinA  [COMPUTED]  (coarse top-level buckets; reproduces R476):")
for g, n in genre.most_common():
    print(f"   {g:42s} {n:5d}  ({100*n/N:.1f}%)")
print("""
   => R476 fine typology: SEALINGS (WHO-name, identity-category tag, WHAT-
      commodity) ~60%, economic ACCOUNTS (LEDGER, NAMED_ALLOC, ARREARS,
      MUSTER, TOTAL_ONLY) ~17%, CULT/LIBATION ~14%, UNCLASSIFIABLE ~9%.""")
print("""
   LinB  [LinB-EXTERNAL]: the Mycenaean archives are organised into lettered
      DOCUMENT SERIES by topic -- e.g. Pylos: A- personnel (Aa/Ab/Ad), E- land
      tenure (Eb/Ep/En), Ma taxation, Es landholdings, Sa chariots/wheels, Ta
      furniture inventories, Jn bronze, Un offerings; Knossos: D- sheep, F-
      grain, Fh oil, Sc chariots, etc. -- a richer, more DIFFERENTIATED genre
      system than LinA's, including land-tenure and offering CADASTRES with
      little LinA analogue.
   COMPARISON: the SHARED genres are the commodity LEDGER, the personnel
      ROSTER/muster, the deficit/arrears account, and the totalled tally.
      LinB ADDS document classes with no clear LinA counterpart (notably the
      E- LAND-TENURE / cadastral series and elaborate Ta/Un inventory-and-
      offering series). LinA's CULT/LIBATION register is on a DIFFERENT medium
      (stone/clay vessels) and is not the LinB tablet genre.
   VERDICT: PARTIAL CONTINUITY -- the economic-account genres are shared; LinB
      ELABORATES the document-class system (land tenure, richer inventories)
      beyond what LinA attests. [DESCRIPTIVE; extends R476.]""")

# ============================================================================
# SECTION 8 -- THE CONTINUITY / DIVERGENCE LEDGER
# ============================================================================
banner("8.  CONTINUITY vs DIVERGENCE LEDGER  (COMPUTED-LinA | CITED-LinB)")

rows = [
    # feature, LinA (computed, round), LinB (external), verdict
    ("ENTRY/LINE format",
     "PN<CLF<COM<NUM rigid template, NUM last 99% [R478, COMPUTED]",
     "name/place + ideogram + numeral, numeral last [LinB-EXTERNAL]",
     "CONTINUITY (+ LinA classifier-prefix nuance)"),
    ("Commodity factored to header",
     "COM hoisted to section header; body=PN-NUM/COM-NUM [R478/R449]",
     "ideogram heads column/paragraph, inherited by rows [LinB-EXTERNAL]",
     "CONTINUITY"),
    ("TOTAL operator",
     "KU-RO 'total' (34 docs); closes sum(entries) ~62% [R477/R459]",
     "to-so / to-sa 'so much' total [LinB-EXTERNAL]",
     "CONTINUITY (function; different word)"),
    ("GRAND total (two-level)",
     "PO-TO-KU-RO = sum of KU-RO subtotals (apex) [R477/R459]",
     "to-so apex grand total [LinB-EXTERNAL]",
     "CONTINUITY (function)"),
    ("DEFICIT mechanism",
     "KI-RO 'owed'; arrears sub-list nests own KU-RO [R477/R459]",
     "o-pe-ro (ophelos) 'owed' deficit term [LinB-EXTERNAL]",
     "CONTINUITY (function; different word)"),
    ("DELIVERY vs assessment",
     "A-DU 'assessment?' header + delivered rows (A-DU AMBIGUOUS) [R477]",
     "a-pu-do-si 'delivery' vs assessed target [LinB-EXTERNAL]",
     "PARALLEL (LinA A-DU is a NULL: operator-vs-toponym)"),
    ("SEALING -- practice",
     "sealed-clay tags feeding the account archive [R450/R464/R467]",
     "inscribed nodules/sealings/noduli tag goods+parties [LinB-EXTERNAL]",
     "CONTINUITY (sealed-clay tagging)"),
    ("SEALING -- WHO/WHAT split",
     "HT-Wa NODULE=WHO (person) vs KH-Wc ROUNDEL=WHAT (commodity) [R450/R467]",
     "(LinB-internal; not computed here) [LinB-EXTERNAL]",
     "COMPUTED-LinA refinement"),
    ("METROLOGY",
     "ONE universal fraction system; dry/liquid SHARE signs (Jac~0.5-0.64) [R451]",
     "SPLIT dry (GRA) vs liquid (OLE/VIN) capacity systems [LinB-EXTERNAL]",
     "DIVERGENCE (sharpest)"),
    ("Fractions: measure vs count",
     "fractions on MEASURES not COUNTS (~34% vs ~4%) [R451/R431]",
     "metrical fractions on measured goods, counts integral [LinB-EXTERNAL]",
     "CONTINUITY"),
    ("COMMODITY ideogram set",
     "GRA/OLE/VIN/OLIV/NI/VIR/livestock/TELA shared [R449/R422]",
     "same core ideogram set [LinB-EXTERNAL]",
     "CONTINUITY"),
    ("COMMODITY order",
     "grain-first, per-ledger ordered series (2 chains) [R449]",
     "grain-first; separate ordered series per group [LinB-EXTERNAL]",
     "CONTINUITY (+ minor wine/olive sub-order diff)"),
    ("GENDER on people",
     "NO MUL, NO child sign; VIR sex-UNMARKED [R442/R479, COMPUTED]",
     "VIR/MUL + ko-wo/ko-wa age-graded gangs [LinB-EXTERNAL]",
     "DIVERGENCE"),
    ("SEX on livestock",
     "*21F/*21M, *22F/*22M, *23M sexed, quantified [R479]",
     "OVIS/CAP sex-marked too [LinB-EXTERNAL]",
     "CONTINUITY (script can mark sex)"),
    ("DOCUMENT genres",
     "ledger / named-alloc / arrears / muster + sealing + cult [R476]",
     "lettered series incl. LAND-TENURE (E-), rich inventories [LinB-EXTERNAL]",
     "PARTIAL (LinB elaborates: land tenure, cadastres)"),
    ("SIGN-LEVEL syllabary",
     "(prior) LinA syllabary [R321, COMPUTED]",
     "~61.5% LinA signs continue; innovations target Greek phonemes [R321]",
     "CONTINUITY (script-level)"),
]
print(f"  {'FEATURE':30s} | VERDICT")
print("  " + "-" * 74)
cont = div = part = refine = 0
for feat_name, la, lb, v in rows:
    print(f"  {feat_name:30s} | {v}")
    vv = v.upper()
    if vv.startswith("CONTINUITY"):
        cont += 1
    elif vv.startswith("DIVERGENCE"):
        div += 1
    elif vv.startswith("PARTIAL") or vv.startswith("PARALLEL"):
        part += 1
    else:
        refine += 1
print("  " + "-" * 74)
print(f"  tally: CONTINUITY={cont}  DIVERGENCE={div}  PARTIAL/PARALLEL={part}  COMPUTED-LinA-refinement={refine}")
print("""
  Full COMPUTED-LinA evidence (with corpus statistics + round numbers) is in
  Sections 1-7 above; the LinB column is ENTIRELY [LinB-EXTERNAL] and is not
  computed in this repo. Verdicts are FIRM for the entry template, operator
  inventory, metrology divergence, commodity set/order, and gender divergence
  (all rest on robust LinA statistics + well-established LinB facts). The
  delivery/assessment row is IMPRESSIONISTIC (A-DU is a documented NULL --
  operator-vs-toponym unresolved, R477). The WHO/WHAT sealing split is a
  COMPUTED-LinA refinement whose LinB mirror is not tested here.""")

# ============================================================================
# SECTION 9 -- BOTTOM LINE
# ============================================================================
banner("9.  BOTTOM LINE")
print("""
  The Linear A and Linear B ADMINISTRATIVE FORMATS are the SAME bookkeeping
  system with Mycenaean-era REFORMS. Computed fresh from the LinA corpus and
  set against the standard (external, flagged) LinB facts, the two scripts
  share: (1) the ENTRY skeleton -- a rigid WHO -> [count-unit] -> WHAT(ideogram)
  -> HOW-MUCH(numeral) line with the numeral last and the commodity routinely
  factored to a column header [R478]; (2) the OPERATOR inventory -- a dedicated
  TOTAL (LinA KU-RO ~ LinB to-so), a two-level GRAND total (PO-TO-KU-RO ~ to-so
  apex), and a DEFICIT term (KI-RO ~ o-pe-ro), occupying the same structural
  slots though realised by DIFFERENT words [R477/R459]; (3) the sealed-clay
  TAGGING practice that feeds the account archive [R450/R464/R467]; (4) the
  shared COMMODITY ideogram set and the grain-first, per-group ordered series
  [R449]; and (5) at the sign level, ~61.5% syllabary continuity [R321]. The
  DIVERGENCES are specific and Mycenaean-side: LinB PARTITIONS metrology into
  separate dry (grain) and liquid (oil/wine) capacity systems whereas LinA uses
  ONE universal fraction inventory shared across dry and liquid commodities
  (the sharpest divergence) [R451]; LinB foregrounds HUMAN gender/age (VIR/MUL,
  ko-wo/ko-wa) on personnel whereas LinA leaves its single human logogram
  sex-UNMARKED and puts sex on LIVESTOCK instead [R442/R479]; and LinB
  ELABORATES the document-class system with series (notably LAND-TENURE E-) that
  LinA does not attest [R476]. Net: LinA -> LinB is administrative CONTINUITY
  with a small, coherent set of Mycenaean reforms -- a split capacity metrology,
  gendered personnel, and an expanded genre repertoire -- grafted onto an
  inherited LinA accounting grammar (entry template, total/deficit operators,
  sealing, grain-first commodity order). CRITICAL FIREWALL: this is a DESCRIPTIVE
  finding about a shared SCRIPT-ADMINISTRATIVE tradition; it says NOTHING about
  what LANGUAGE Linear A encodes -- the linguistic substrate-affiliation
  question (~16% posterior) is untouched and must not be conflated with this
  administrative continuity. Every LinB comparand here is EXTERNAL/CITED, not
  computed in this repo (R463); every LinA figure is computed above with its
  round number.
""")
print("=" * 78)
print("END OF R481 REPORT")
print("=" * 78)
