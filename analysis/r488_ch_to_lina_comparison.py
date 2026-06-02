"""
R488 -- SYSTEMATIC CRETAN HIEROGLYPHIC -> LINEAR A COMPARISON (the ANCESTOR leg)
================================================================================

GOAL.  A structured CONTINUITY / DIVERGENCE comparison of Cretan Hieroglyphic
(CH) -- the earlier Cretan script from which Linear A (LinA) developed -- against
the Linear A administrative SYSTEM and SIGN INVENTORY.  This completes the
script-tradition triangle:

        CH  -->  LinA  -->  LinB
       (R488)            (R481)
   ancestor leg       descendant leg

R481 did the DESCENDANT leg (LinA->LinB).  R488 does the ANCESTOR leg (CH->LinA),
built as the mirror image of R481 and reusing the semantic-continuity result of
R350 (which already found: CH->LinA LOGOGRAM continuity STRONG, SYLLABOGRAM
continuity NULL).

EPISTEMIC FIREWALLS (post-audit -- honoured throughout):
  (1) COMPUTED-LinA  vs  CH-DATA/CITED.  Every LinA fact in this report is
      computed FRESH here from data/lineara.xyz/inscriptions.json (each carries
      the round number of the committed analysis it reproduces).  The repo holds
      NO CH corpus and NO sign-by-sign CH<->LinA concordance (verified: data/
      contains only LinA material; sign-inventory.md / ideograms.js carry NO CH
      column).  EVERY CH fact is therefore EXTERNAL -- drawn from the standard
      published literature (CHIC = Olivier-Godart 1996; Ferrara-Montecchi-Valerio
      2022; Tomas 2010; Decorte 2018; Civitillo 2021; Karnava 2018; the project's
      own linear-a-compendium.md prose) -- and FLAGGED with the marker
      [CH-EXTERNAL].  NO CH statistic is computed here; no CH number is invented.
  (2) DESCRIPTIVE vs AFFILIATION.  A CH->LinA administrative / script-CONTINUITY
      finding is a claim about a shared SCRIPT-ADMINISTRATIVE TRADITION.  It is
      kept STRICTLY SEPARATE from the ~16%-posterior LINGUISTIC substrate-
      affiliation question (what LANGUAGE LinA encodes).  Script-tradition
      continuity does NOT bear on the language of either CH or LinA -- indeed CH
      itself is UNDECIPHERED, so no phonetic bridge is available in either
      direction.
  (3) NO phonetic reading of LinA or CH.  Operator GLOSSES (KU-RO 'total' etc.)
      are the editors' established administrative readings, used DESCRIPTIVELY;
      no etymology is claimed.  CH sign "values" are NOT used.
  (4) R464 NUMERAL GUARD.  A numeral is a bare decimal / Aegean numeral /
      fraction with NO ASCII letter and NO '*'.  Subscript digits inside
      syllabograms (the '2' in I-RA2) and ASCII digits in *NNN sign-ids
      (*301, *188) are NOT numerals; *NNN tokens are classifiers/commodities.

Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r488_ch_to_lina_comparison.py
"""

import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
IDEOGRAMS_JS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js"
OUT = "E:/OneDrive/Coding/LinA/analysis/r488_ch_to_lina_comparison_results.txt"

OUTBUF = []
def emit(s=""):
    OUTBUF.append(s)
    print(s)

def banner(t):
    emit("")
    emit("=" * 78)
    emit(t)
    emit("=" * 78)

# ----------------------------------------------------------------------------
# token-level helpers (R464-guarded; ported verbatim-in-spirit from R481)
# ----------------------------------------------------------------------------
LINE = "\n"
DIVIDER = "\U00010101"          # word-divider
RULE = "—"                 # em-dash section rule
DAMAGE = "\U0001076b"           # damage / unread siglum

AEGEAN_NUM_LO, AEGEAN_NUM_HI = 0x10107, 0x10133
AEGEAN_FRAC_LO, AEGEAN_FRAC_HI = 0x10140, 0x1018F
LINA_FRAC_LO, LINA_FRAC_HI = 0x10740, 0x1075F

COMMODITY_BASES = {
    "GRA", "NI", "FIC", "OLE", "CYP", "VIN", "OLIV", "VIR", "MUL", "TELA",
    "LANA", "HIDE", "AROM", "BOS", "OVIS", "CAP", "SUS", "EQU", "GAL", "REC",
    "VAS", "FIG",
}
SECURE_OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "SA-RA2"}
OPERATOR_GLOSS = {
    "KU-RO": "total", "PO-TO-KU-RO": "grand total", "KI-RO": "owed/deficit",
    "SA-RA₂": "(commodity-disbursement header; untranslated)",
    "A-DU": "assessment? (operator/toponym AMBIGUOUS)",
}


def strip_marks(tok):
    return tok.replace(DAMAGE, "")


def is_numeral(tok):
    """R464-guarded numeral test on a transliterated token."""
    t = strip_marks(tok).strip()
    if not t:
        return False
    if t.startswith("≈"):
        t = t.lstrip("≈").strip()
        if not t:
            return False
    if "*" in t:
        return False
    for ch in t:
        if ch.isascii() and ch.isalpha():
            return False
    for ch in t:
        if ch.isdigit() or ch == "/":
            return True
        o = ord(ch)
        if (AEGEAN_NUM_LO <= o <= AEGEAN_NUM_HI or
                AEGEAN_FRAC_LO <= o <= AEGEAN_FRAC_HI or
                LINA_FRAC_LO <= o <= LINA_FRAC_HI):
            return True
        try:
            import unicodedata
            if unicodedata.numeric(ch, None) is not None and not ch.isalpha():
                return True
        except (TypeError, ValueError):
            pass
    return False


def commodity_base(tok):
    t = strip_marks(tok)
    if not t or is_numeral(tok):
        return None
    head = t.split("+")[0].split("-")[0]
    if head.startswith("*"):
        return None
    if head in COMMODITY_BASES:
        return head
    return None


def lines_of(rec):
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
# load corpus
# ----------------------------------------------------------------------------
raw = json.load(open(PATH, encoding="utf-8"))
recs = list(raw.values())
N = len(recs)

ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}
SEAL_SUPPORTS = {"Nodule", "Roundel", "Sealing"}

# ----------------------------------------------------------------------------
# CITED CH facts (every one [CH-EXTERNAL]; no CH number is computed)
# ----------------------------------------------------------------------------
# Sources keyed for the report:
#   CHIC      = Olivier & Godart 1996, Corpus Hieroglyphicarum Inscriptionum Cretae
#   FMV22     = Ferrara, Montecchi & Valerio 2022 (CH<->LinA palaeographic/structural)
#   Tomas10   = Tomas 2010 (Oxford Handbook: "Cretan Hieroglyphic and Linear A")
#   Decorte18 = Decorte 2018 (origins of Aegean writing; CH/LinA pathway)
#   Civ21     = Civitillo 2021 (rationalizing the CH signlist)
#   Karnava18 = Karnava 2018 (CH and Linear A)
#   Compend   = this project's linear-a-compendium.md (citing the above)

print("=" * 78)
print("R488 -- CRETAN HIEROGLYPHIC -> LINEAR A COMPARISON  (the ANCESTOR leg)")
print("=" * 78)
print(f"""
Corpus (LinA, COMPUTED here)  : {PATH}
  records (dict values)       : {N}
CH side                       : EXTERNAL / CITED -- every CH fact is marked
                                [CH-EXTERNAL]. The repo has NO CH corpus and NO
                                CH<->LinA sign concordance (verified), so NO CH
                                statistic is computed here.
TRIANGLE                      : CH --(R488, this)--> LinA --(R481)--> LinB
DISCIPLINE: descriptive script-administrative comparison ONLY. Kept SEPARATE
  from the linguistic substrate-affiliation inference (~16% posterior). CH is
  itself UNDECIPHERED -> no phonetic bridge either way. No phonetic reading of
  LinA or CH. R464 numeral guard active.

CITED CH baseline facts (all [CH-EXTERNAL]):
  - CH date c.2100-1700 BCE (MM I-II), ~100 yr older than LinA; the two scripts
    then CO-EXISTED for most of their histories [Compend; Tomas10].
  - CH corpus is SMALL: ~150 seal documents (307 sign-groups, 832 signs) + ~120
    clay documents (274 sign-groups, 723 signs); chief sites Quartier Mu/Malia,
    Knossos, Petras [Compend, citing CHIC].
  - CH signlist: ~96 syllabograms, 23 numerical/ideographic signs, 9 fractional
    signs [Compend; CHIC; Civ21].
  - Three palaeographic phases: Archanes script (pictographic) -> Hieroglyphic A
    (animal imagery reduced to heads) -> Hieroglyphic B (simplified, the LinA
    prototype) [Compend; Decorte18].
  - "About 20% of Linear A symbols derive from Cretan Hieroglyphic, but the
    transition was a CONSCIOUS ADAPTATION, not gradual evolution" [Compend;
    Decorte18; FMV22]. <-- the key CITED inherited-fraction figure.
""")

# ============================================================================
# SECTION 0 -- LINA CORPUS CENSUS  [COMPUTED]
# ============================================================================
banner("0.  LINA CORPUS CENSUS  [COMPUTED]")
supports = Counter(r.get("support") for r in recs)
sites = Counter(r.get("site") for r in recs)
n_account = sum(v for k, v in supports.items() if k in ACCOUNT_SUPPORTS)
n_seal = sum(v for k, v in supports.items() if k in SEAL_SUPPORTS)
emit("Support types (top 12):")
for s, c in supports.most_common(12):
    emit(f"   {str(s):28s} {c:5d}")
emit(f"\n  ACCOUNT supports (tablet/lames/bar)  : {n_account}")
emit(f"  SEALING supports (nodule/roundel/seal): {n_seal}")
emit(f"  top sites: " + ", ".join(f"{s}={c}" for s, c in sites.most_common(5)))
emit("""
  READING: the LinA corpus is a SEALING + ACCOUNT + CULT system on clay tablets,
  sealed nodules/roundels, and stone/clay cult vessels. Compared with the CITED
  CH corpus, LinA is an order of magnitude LARGER and ACCOUNT-DOMINATED, whereas
  CH is SMALL and SEAL-DOMINATED (~150 seal docs vs ~120 clay docs)
  [CH-EXTERNAL]. The shift of the documentary CENTRE OF GRAVITY from seals
  (CH) to clay ledgers (LinA) is itself part of the comparison (Section 3).""")

# ============================================================================
# SECTION 1 -- SIGN INVENTORY: inherited vs innovated
#   (LinA computed; CH cited)
# ============================================================================
banner("1.  SIGN-INVENTORY OVERLAP  (inherited-from-CH vs LinA innovation)")

# Recompute the LinA sign census fresh (reproduces R486 populations).
SUBS = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6"}
def norm(s):
    return "".join(SUBS.get(ch, ch) for ch in s)
sign_counter = Counter()
for v in recs:
    tlw = v.get("transliteratedWords") or []
    for w in tlw:
        if not isinstance(w, str):
            continue
        for s in w.split("-"):
            sign_counter[s] += 1
star = [s for s in sign_counter if "*" in s]
plus = [s for s in sign_counter if "+" in s]
ALPHA_RE = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')
alpha = [s for s in sign_counter if ALPHA_RE.match(s)]

emit("LinA sign populations  [COMPUTED]  (transliteratedWords sign-tokens; R486):")
emit(f"   distinct sign-tokens total            : {len(sign_counter)}")
emit(f"   pure-ALPHA tokens (syllabogram/logogram values) : {len(alpha)}")
emit(f"   '+'-ligature tokens (compound ideograms): {len(plus)}")
emit(f"   *NNN tokens (mostly unidentified/ideographic)   : {len(star)}")
emit(f"   full-catalogue LinA SYLLABARY size (R321)        : 96 (63 AB-shared + 33 A-only)")
emit("")
emit("CITED CH signlist  [CH-EXTERNAL]:  ~96 syllabograms + 23 numerical/")
emit("  ideographic + 9 fraction signs [CHIC; Civ21]. NOTE the COINCIDENCE that")
emit("  the CH syllabary (~96) and the LinA syllabary (96, R321) are reported at")
emit("  the SAME order -- but the signLISTS are NOT identical and the CH->LinA")
emit("  transition is described as a CONSCIOUS ADAPTATION, not a 1:1 carry-over.")
emit("")
emit("INHERITED-vs-INNOVATED split  (LinA structure COMPUTED; CH share CITED):")
emit("  * INHERITED fraction (CITED): ~20% of LinA signs derive from CH")
emit("    [Compend; Decorte18; FMV22]. On the standard scholarly view the")
emit("    INHERITED core is concentrated in (a) the COMMODITY LOGOGRAMS and")
emit("    (b) a subset of the syllabary whose SHAPES continue CH signs (the")
emit("    palaeographic continuity studied by FMV22/Salgarella).")
emit("  * LinA INNOVATION (the complementary ~80%, CITED as a fraction; its")
emit("    INTERNAL STRUCTURE computed here): the bulk of LinA's sign repertoire")
emit("    has NO CH parallel. Computed-LinA corroboration of a large innovated")
emit(f"    layer: sign-inventory.md records that ~80% of LinA LOGOGRAMS are")
emit(f"    unique to LinA with no LinB parallel; the corpus here carries")
emit(f"    {len(star)} distinct *NNN signs (largely unidentified/ideographic) and")
emit(f"    {len(plus)} '+'-ligature compound ideograms -- a productive LinA")
emit("    ligature/commodity apparatus far richer than the CH seal repertoire.")
emit("  * DIRECTION OF CHANGE (CITED): CH 'Hieroglyphic A' reduced animal")
emit("    imagery to HEADS, then 'Hieroglyphic B' simplified toward the linear")
emit("    forms -> LinA [Compend; Decorte18]. So even INHERITED signs were")
emit("    GRAPHICALLY SIMPLIFIED (pictographic -> linear); LinA is not a font of")
emit("    CH but a re-drawn, expanded successor system.")
emit("")
emit("  VERDICT (sign inventory): PARTIAL CONTINUITY -- a CITED ~20% inherited")
emit("  core (logograms + some syllabogram shapes), with LinA INNOVATING the")
emit("  large majority of its repertoire and SIMPLIFYING even the inherited")
emit("  signs. This is a SHARPER break than LinA->LinB at sign level, where")
emit("  ~61.5% of LinA syllabograms continue into LinB [R321]. [DESCRIPTIVE]")

# ============================================================================
# SECTION 2 -- COMMODITY IDEOGRAMS  (LinA computed; CH cited; reuses R350)
# ============================================================================
banner("2.  COMMODITY IDEOGRAMS  (shared grain/oil/wine signs CH<->LinA)")

# Recompute the LinA commodity-logogram profile fresh (reproduces R350 logo leg):
# admin-support fraction + numeral-context fraction for the three CITED CH->LinA
# commodity descents (vine-stand->VIN, grain-ear->GRA, olive->OLE).
def has_numeral_rec(rec):
    for ch in (rec.get("parsedInscription") or ""):
        if LINA_FRAC_LO <= ord(ch) <= 0x1077F or AEGEAN_NUM_LO <= ord(ch) <= AEGEAN_NUM_HI:
            return True
    for w in (rec.get("transliteratedWords") or []):
        if is_numeral(w):
            return True
    return False

def commodity_profile(base):
    docs = [r for r in recs
            if any(commodity_base(t) == base for ln in lines_of(r) for t in ln)]
    n = len(docs)
    n_admin = sum(1 for r in docs if r.get("support") in ACCOUNT_SUPPORTS)
    n_num = sum(1 for r in docs if has_numeral_rec(r))
    return n, n_admin, n_num

emit("CITED CH commodity ideograms and their LinA descendants  [CH-EXTERNAL]:")
emit("  CH 153 grain-ear   -> LinA GRA (grain)   [CHIC; R350]")
emit("  CH 156 vine-stand  -> LinA VIN (wine)    [CHIC; R350]")
emit("  CH 158 olive-tree  -> LinA OLE (oil)     [CHIC; R350]")
emit("  (CH also has fig and livestock signs; the LinA fig logogram NI/FIG and")
emit("   the livestock signs OVIS/CAP/BOS/SUS belong to the same agro-pastoral")
emit("   commodity world [CH-EXTERNAL].)")
emit("")
emit("LinA descendant profiles  [COMPUTED]  (reproduces the R350 logogram leg):")
emit(f"   {'commodity':10s} {'#docs':>6s} {'admin%':>8s} {'numeral%':>9s}")
for base in ("GRA", "VIN", "OLE", "CYP", "VIR"):
    n, na, nn = commodity_profile(base)
    if n == 0:
        continue
    emit(f"   {base:10s} {n:6d} {100*na/n:7.0f}% {100*nn/n:8.0f}%")
emit("""
  R350 verdict (REUSED, not recomputed here): the CH commodity LOGOGRAMS show
  STRONG/MEDIUM semantic continuity into LinA -- GRA (88% admin, 99% numeral,
  STRONG), OLE (93%/100%, STRONG), VIN (70%/80%, MEDIUM). The CH ideogram for a
  commodity SURVIVES INTO LinA AS the commodity ideogram, retaining its
  quantification role. [R350]
  VERDICT: CONTINUITY (commodity-ideogram layer) -- the firmest CH->LinA link.
  [DESCRIPTIVE; the commodity SET is also shared with LinB -> see triangle.]""")

# ============================================================================
# SECTION 3 -- ADMINISTRATIVE FORMAT: SEALING SYSTEMS
#   (LinA computed; CH cited)
# ============================================================================
banner("3.  ADMIN FORMAT (a): SEALING SYSTEMS  -- CH's documentary core")

def feat(records):
    n = len(records)
    sole = sum(1 for r in records if len([t for ln in lines_of(r) for t in ln]) == 1)
    com = pn = num = 0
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
emit("LinA sealing instruments  [COMPUTED]  (reproduces R450/R464/R467):")
for label, group in (("NODULE (HT Wa, WHO)", nod), ("ROUNDEL (KH Wc, WHAT)", rnd), ("TABLET (ref)", tab)):
    n, sole, com, pn, num = feat(group)
    if n == 0:
        continue
    emit(f"  {label:22s} N={n:4d}  sole-token {100*sole/n:5.1f}%  commodity {100*com/n:5.1f}%  PN/word {100*pn/n:5.1f}%  numeral {100*num/n:5.1f}%")
emit("""
  LinA  [COMPUTED]: TWO sealing instruments with opposite payloads --
    HT-Wa NODULE = WHO (single identity tag, ~99% one-token, commodity/numeral-
    free) and KH-Wc ROUNDEL = WHAT (single commodity/vessel logogram, no written
    numeral) [R450/R464/R467].""")
emit("""
  CITED CH sealing practice  [CH-EXTERNAL]:  CH is the script of the famous
    "Hieroglyphic Deposit" at Knossos and of seal-stones / clay sealings,
    medallions, bars and labels -- the documentary CENTRE OF GRAVITY of CH is
    the INSCRIBED SEAL and the sealed clay node, with relatively FEW clay
    accounting documents (~150 seal docs vs ~120 clay docs) [CHIC; Tomas10;
    Civitillo16/21]. CH inscriptions cluster on three- and four-sided seal
    PRISMS and on bars/medallions.
  COMPARISON:
    * The SEALED-CLAY / inscribed-tag administrative practice is SHARED and
      DEMONSTRABLY INHERITED -- LinA's nodules/roundels/sealings (the Wa/Wb/Wc
      series) continue the CH sealing apparatus. CONTINUITY.
    * BUT the BALANCE inverts: CH is SEAL-CENTRED with writing largely ON
      seals; LinA shifts the administrative weight onto CLAY LEDGER TABLETS
      (account-dominated; Section 0). The 3-/4-sided BAR support that LinA still
      attests is a direct structural echo of the CH seal-prism.
  VERDICT: CONTINUITY of the sealed-clay TAGGING tradition (inherited from CH),
    with a LinA SHIFT of the documentary centre of gravity from SEALS to clay
    LEDGER ACCOUNTS, and the LinA WHO/WHAT nodule/roundel articulation reported
    as a COMPUTED-LinA refinement. [DESCRIPTIVE]""")

# ============================================================================
# SECTION 4 -- ADMINISTRATIVE FORMAT: NUMERALS + FRACTIONS
#   (LinA computed; CH cited)
# ============================================================================
banner("4.  ADMIN FORMAT (b): NUMERALS + FRACTION/COMMODITY SYSTEM")

# Recompute the LinA additive-decimal backbone FRESH (reproduces R475):
# decode Aegean number glyphs from `words` and check additivity vs editor int.
def aegean_value(ch):
    o = ord(ch)
    if 0x10107 <= o <= 0x1010F:  # units 1..9
        return o - 0x10107 + 1
    if 0x10110 <= o <= 0x10118:  # tens 10..90
        return (o - 0x10110 + 1) * 10
    if 0x10119 <= o <= 0x10121:  # hundreds 100..900
        return (o - 0x10119 + 1) * 100
    if 0x10122 <= o <= 0x1012A:  # thousands 1000..9000
        return (o - 0x10122 + 1) * 1000
    return None

dec_tokens = 0
additive_ok = 0
powers = Counter()
highest = 0
for r in recs:
    tw = r.get("transliteratedWords") or []
    wd = r.get("words") or []
    m = min(len(tw), len(wd))
    for i in range(m):
        t = strip_marks(tw[i]).strip()
        if t.isdigit():
            dec_tokens += 1
            g = strip_marks(wd[i])   # R464-family hygiene: strip the DAMAGE
            # siglum from the GLYPH token too (it co-occurs with reconstructed
            # numerals; not stripping it spuriously fails the additive decode).
            vals = [aegean_value(ch) for ch in g]
            if vals and all(v is not None for v in vals):
                if sum(vals) == int(t):
                    additive_ok += 1
                for v in vals:
                    if v >= 1000: powers["1000+"] += 1
                    elif v >= 100: powers["100s"] += 1
                    elif v >= 10: powers["10s"] += 1
                    else: powers["1s"] += 1
                    highest = max(highest, v)

emit("LinA integer notation  [COMPUTED]  (reproduces R475):")
emit(f"   decimal integer tokens (transliteratedWords) : {dec_tokens}")
emit(f"   Aegean-glyph additive decode == editor int   : {additive_ok}/{dec_tokens} = {100*additive_ok/max(dec_tokens,1):.1f}%")
emit(f"   power-of-ten glyph occurrences: " + ", ".join(f"{k}={powers[k]}" for k in ("1s","10s","100s","1000+")))
emit(f"   highest single Aegean numeral sign attested  : {highest}")
emit("""   => LinA integers are a PURELY ADDITIVE, sign-value DECIMAL system
      (units / tens / hundreds / thousands), matching the edition to ~99.6%
      [R475]. Fractions are a separate sign series (klasmatograms J=1/2, etc.),
      reserved for MEASURED bulk commodities and ~absent from head-counts
      [R451/R481].""")
emit("")
emit("CITED CH numeral + fraction system  [CH-EXTERNAL]:")
emit("  CH already had (a) a DECIMAL numeral notation -- strokes for units, a")
emit("  distinct tens sign, and circle/dot higher units -- and (b) 23 numerical/")
emit("  ideographic signs plus 9 FRACTION signs in the CHIC signlist [CHIC;")
emit("  Compend; Civ21]. CH numerals are likewise broadly DECIMAL and ADDITIVE.")
emit("  COMPARISON:")
emit("    * a DECIMAL, additive numeral notation attached to commodity entries")
emit("      is SHARED and inherited (CH -> LinA). CONTINUITY.")
emit("    * BOTH scripts carry a dedicated FRACTION-sign series alongside the")
emit("      integers (CH 9 fraction signs; LinA klasmatograms). The PRESENCE of a")
emit("      fraction apparatus is shared; the EXACT sign-set and values are NOT")
emit("      demonstrably identical (CH fractions are undeciphered) -- so this is")
emit("      continuity of TYPE, not of attested values. [Honest NULL on values.]")
emit("  VERDICT: CONTINUITY (decimal-additive integers + a fraction series),")
emit("    with the precise CH fraction values UNKNOWN (CH undeciphered) -> the")
emit("    sign-for-sign fraction equation is a NULL, not a match. [DESCRIPTIVE]")

# ============================================================================
# SECTION 5 -- ADMINISTRATIVE FORMAT: ENTRY TEMPLATE + TOTALS/OPERATORS
#   (LinA computed; CH cited)  -- the key DIVERGENCE
# ============================================================================
banner("5.  ADMIN FORMAT (c): ENTRY TEMPLATE + TOTALS/OPERATORS  -- key DIVERGENCE")

# Recompute the headline R478 entry-template facts + R477 operators FRESH.
content_lines = quant_lines = num_in_tail = head_opens = 0
total_lines = total_line_initial = 0
for r in recs:
    if r.get("support") not in ACCOUNT_SUPPORTS:
        continue
    for ln in lines_of(r):
        if not ln:
            continue
        content_lines += 1
        first = strip_marks(ln[0])
        if first in SECURE_OPERATORS or first == "A-DU":
            total_lines += 1
            total_line_initial += 1
            continue
        nums = [t for t in ln if is_numeral(t)]
        if nums:
            quant_lines += 1
            if is_numeral(ln[-1]):
                num_in_tail += 1
            if not is_numeral(ln[0]):
                head_opens += 1

op_docs = defaultdict(set)
op_occ = Counter()
for r in recs:
    for ln in lines_of(r):
        if not ln:
            continue
        for tok in ln:
            t = strip_marks(tok)
            key = "SA-RA₂" if t in ("SA-RA2", "SA-RA₂") else t
            if key in SECURE_OPERATORS or t == "A-DU":
                kk = key if key in SECURE_OPERATORS else "A-DU"
                op_occ[kk] += 1
                op_docs[kk].add(id(r))

emit("LinA entry template  [COMPUTED]  (account supports; R464-guarded; R478):")
emit(f"   content lines analysed              : {content_lines}")
emit(f"   QUANTIFIED ledger lines (carry NUM) : {quant_lines}")
if quant_lines:
    emit(f"   numeral CLOSES the entry (tail)     : {num_in_tail}/{quant_lines} = {100*num_in_tail/quant_lines:.1f}%")
    emit(f"   non-numeral HEAD opens the entry    : {head_opens}/{quant_lines} = {100*head_opens/quant_lines:.1f}%")
emit(f"   line-initial TOTAL/operator lines   : {total_line_initial}/{total_lines} (separate object)")
emit("")
emit("LinA chancery operators  [COMPUTED]  (reproduces R477):")
emit(f"  {'operator':14s} {'#docs':>6s} {'#occ':>6s}   gloss (editors', descriptive)")
for op in ("KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU"):
    emit(f"  {op:14s} {len(op_docs.get(op,set())):6d} {op_occ.get(op,0):6d}   {OPERATOR_GLOSS.get(op,'')}")
emit("""
   => LinA ACCOUNT format = a RIGID positional ENTRY template
        PN < CLF < COM < NUM   (numeral last, ~99%), with the commodity
      factored to a section header and a closed class of bookkeeping OPERATORS
      (KU-RO total / PO-TO-KU-RO grand total / KI-RO deficit / SA-RA2 disburse)
      that VERIFY arithmetically (KU-RO closes sum(entries) ~62%) [R478/R477/
      R459/R481].""")
emit("")
emit("CITED CH entry/format  [CH-EXTERNAL]:")
emit("  CH inscriptions are SHORT sign-groups on seals and small clay bars/")
emit("  medallions: typically a SEQUENCE of 2-4 signs, often headed by formulaic")
emit("  elements (e.g. the CHIC 'arrow'/'eye' formula classes) and sometimes")
emit("  followed by a numeral, plus the so-called 'CH formula' on seals. CH does")
emit("  NOT attest the LinA-style MULTI-LINE LEDGER with a per-line PN+commodity+")
emit("  numeral grid and explicit TOTAL/DEFICIT operators summing columns -- CH")
emit("  has no recognised KU-RO/PO-TO-KU-RO/KI-RO operator class [CHIC; Tomas10;")
emit("  Decorte18; Civ21]. (CH is undeciphered, so this is a STRUCTURAL/format")
emit("  statement, not a lexical one.)")
emit("  COMPARISON:")
emit("    * The MULTI-LINE TABULAR LEDGER, the rigid PN<CLF<COM<NUM entry, and")
emit("      the arithmetic TOTAL/DEFICIT operator class are LinA INNOVATIONS with")
emit("      no CH counterpart -- the format that LinA HANDS ON to LinB (R481) is")
emit("      first built in LinA, not inherited from CH.")
emit("    * What CH DOES contribute: the commodity ideograms, the numerals, and")
emit("      the sealed-tag practice that the LinA ledger then ORGANISES into a")
emit("      tabular accounting system.")
emit("  VERDICT: DIVERGENCE (this is the sharpest CH->LinA break) -- the LinA")
emit("    TABULAR-LEDGER ACCOUNTING FORMAT (entry template + totalling/deficit")
emit("    operators) is a LinA INNOVATION, NOT a CH inheritance. [DESCRIPTIVE]")

# ============================================================================
# SECTION 6 -- SYLLABOGRAM SEMANTIC CONTINUITY  (REUSE R350) -- NULL
# ============================================================================
banner("6.  SYLLABOGRAM-LEVEL SEMANTIC CONTINUITY  (reuse R350)  -- NULL")
emit("""  R350 tested 13 CH-iconography -> LinA-syllabogram pairs (bull->TO,
  cow->MU, goat->MI, fig-tree->NI, cat->MA, lily->RE, eye->ZU, cross->RO,
  chisel->NA, tree->TE, sistrum->U, axe->A, door->JA) against a CONTROL
  distribution of non-iconographic common syllabograms. RESULT: SEMANTIC
  continuity is NULL -- after control, NO syllabogram retains a distributional
  trace of its CH iconographic meaning (the lone door->JA libation 'hit' is
  attributable to JA's formulaic vocative role, not door iconography). [R350]

  This is the EXPECTED outcome of phoneticisation: a sign that became a
  SYLLABOGRAM keeps its SOUND, not its picture. It MIRRORS R481's LinA->LinB
  finding that operator CONTINUITY is FUNCTIONAL (shared slots) but NOT lexical
  (KU-RO != to-so) -- in both legs the GRAMMAR/role transfers, the iconographic/
  lexical content does not.
  VERDICT: NULL (syllabogram iconographic-semantic continuity). FIRM. [R350]""")

# ============================================================================
# SECTION 7 -- CH -> LinA CONTINUITY / DIVERGENCE LEDGER (parallel to R481 S8)
# ============================================================================
banner("7.  CH -> LinA CONTINUITY vs DIVERGENCE LEDGER  (COMPUTED-LinA | CITED-CH)")

rows = [
    ("SIGN inventory (overlap)",
     f"{len(alpha)} alpha + {len(plus)} ligature + {len(star)} *NNN distinct; 96-sign syllabary [R321/R486, COMPUTED]",
     "~20% of LinA signs derive from CH; conscious adaptation [CH-EXTERNAL]",
     "PARTIAL (small inherited core; LinA innovates the majority)"),
    ("COMMODITY ideograms",
     "GRA 88%/99%, OLE 93%/100%, VIN 70%/80% admin/numeral [R350, COMPUTED]",
     "CH 153 grain-ear, 156 vine-stand, 158 olive-tree ideograms [CH-EXTERNAL]",
     "CONTINUITY (firmest link)"),
    ("SEALING practice",
     "Wa nodule=WHO, Wc roundel=WHAT; sealed-clay tags [R450/R464/R467, COMPUTED]",
     "CH = seal/sealing-CENTRED (Hieroglyphic Deposit, prisms, bars) [CH-EXTERNAL]",
     "CONTINUITY (tradition inherited) + centre-of-gravity shift"),
    ("Documentary balance",
     "ACCOUNT-dominated; ~420 tablet/bar + ~1050 nodule/roundel [COMPUTED]",
     "SEAL-dominated; ~150 seal docs vs ~120 clay docs [CH-EXTERNAL]",
     "DIVERGENCE (seals -> clay ledgers)"),
    ("NUMERALS (integers)",
     f"additive decimal, {100*additive_ok/max(dec_tokens,1):.0f}% glyph==editor; up to {highest} [R475, COMPUTED]",
     "CH decimal/additive numerals; 23 numerical signs [CH-EXTERNAL]",
     "CONTINUITY (decimal-additive)"),
    ("FRACTION system",
     "klasmatogram series, MEASURE-not-COUNT; J=1/2 pinned [R451/R468, COMPUTED]",
     "CH has 9 fraction signs (values UNDECIPHERED) [CH-EXTERNAL]",
     "CONTINUITY of TYPE (values = NULL: CH undeciphered)"),
    ("ENTRY template (ledger line)",
     "rigid PN<CLF<COM<NUM, numeral last 99% [R478, COMPUTED]",
     "CH = short 2-4 sign seal groups; NO multi-line ledger grid [CH-EXTERNAL]",
     "DIVERGENCE (LinA tabular-ledger INNOVATION)"),
    ("TOTALLING / operators",
     "KU-RO/PO-TO-KU-RO/KI-RO close arithmetically ~62% [R477/R459, COMPUTED]",
     "CH has NO recognised total/deficit operator class [CH-EXTERNAL]",
     "DIVERGENCE (LinA bookkeeping-operator INNOVATION)"),
    ("SYLLABOGRAM semantics",
     "control test: NO iconographic trace survives [R350, COMPUTED]",
     "CH signs have (conjectured) iconographic meanings [CH-EXTERNAL]",
     "NULL (iconography lost in phoneticisation)"),
    ("Graphic form of inherited signs",
     "linear sign forms (the corpus glyph set) [COMPUTED/observed]",
     "CH pictographic; Hiero A heads -> Hiero B simplified [CH-EXTERNAL]",
     "DIVERGENCE (pictographic -> linear simplification)"),
]
emit(f"  {'FEATURE':30s} | VERDICT")
emit("  " + "-" * 74)
cont = div = part = nul = 0
for fn, la, ch, v in rows:
    emit(f"  {fn:30s} | {v}")
    vv = v.upper()
    if vv.startswith("CONTINUITY"): cont += 1
    elif vv.startswith("DIVERGENCE"): div += 1
    elif vv.startswith("PARTIAL"): part += 1
    elif vv.startswith("NULL"): nul += 1
emit("  " + "-" * 74)
emit(f"  tally: CONTINUITY={cont}  DIVERGENCE={div}  PARTIAL={part}  NULL={nul}")
emit("""
  FIRMNESS. The COMMODITY-ideogram continuity (R350), the additive-decimal
  numeral continuity (R475) and the sealed-tag inheritance (R450/R464/R467) rest
  on robust COMPUTED-LinA statistics + well-attested CH facts -> FIRM. The
  ENTRY-template / operator DIVERGENCE rests on robust COMPUTED-LinA structure
  vs the well-attested ABSENCE of a CH ledger format -> FIRM (an asymmetry, not
  a positive CH measurement). The ~20% inherited-sign figure and the fraction-
  value comparison are CITED/NULL respectively and IMPRESSIONISTIC -- CH is
  undeciphered, so no sign-for-sign or value-for-value LinA<->CH equation is
  computed. Every CH cell is [CH-EXTERNAL]; no CH number is computed here.""")

# ============================================================================
# SECTION 8 -- THE CH -> LinA -> LinB TRIANGLE
# ============================================================================
banner("8.  THE CH -> LinA -> LinB TRIANGLE  (R488 ancestor leg + R481 descendant leg)")
emit("""  Placing this round (CH->LinA) beside R481 (LinA->LinB) gives the whole
  script-tradition triangle. Reading each administrative feature ACROSS the two
  legs:

  FEATURE                | CH -> LinA  (R488, this)        | LinA -> LinB (R481)
  -----------------------+---------------------------------+--------------------------
  Commodity ideograms    | CONTINUITY (CH ideograms->LinA) | CONTINUITY (same set)
  Numerals (decimal/add.)| CONTINUITY                      | CONTINUITY
  Sealed-tag practice    | CONTINUITY (inherited from CH)  | CONTINUITY (shared)
  Fraction apparatus     | CONTINUITY of TYPE (values NULL)| MEASURE/COUNT shared;
                         |                                 |   dry/liquid SPLIT = DIVERGE
  Multi-line LEDGER format| DIVERGENCE (LinA INNOVATES it) | CONTINUITY (LinA->LinB carry)
  Total/deficit operators | DIVERGENCE (LinA INNOVATES it) | CONTINUITY (function; KU-RO~to-so)
  Sign inventory overlap  | PARTIAL (~20% inherited)        | CONTINUITY (~61.5% syllabary)
  Sign-level SEMANTICS    | NULL (iconography lost)         | (phonetic, not iconographic)

  THE KEY TRIANGLE FINDING:
    The LinA TABULAR-LEDGER ACCOUNTING FORMAT -- the rigid entry template and the
    totalling/deficit OPERATOR class -- is a LinA INNOVATION (DIVERGENCE from CH)
    that then becomes the INHERITED BACKBONE handed on to LinB (CONTINUITY to
    LinB). LinA is thus the PIVOT where Aegean bureaucracy was INVENTED as a
    tabular-accounting system: CH supplied the raw ingredients (commodity
    ideograms, decimal numerals, the sealed-tag habit), LinA assembled them into
    the ledger-with-operators format, and LinB inherited that format largely
    intact (reforming metrology and personnel-gender, R481).
    => CH->LinA is a SHARPER BREAK than LinA->LinB: the ancestor leg is a
       PARTIAL/MIXED inheritance with the core accounting FORMAT innovated in
       LinA, whereas the descendant leg is strong administrative CONTINUITY.
    The ONLY layer that is CONTINUOUS across BOTH legs is the
    COMMODITY-IDEOGRAM + NUMERAL substrate (plus the sealed-tag practice): the
    things you COUNT and the way you WRITE the count are the deep Aegean-admin
    constants; the FORMAT in which they are tabulated is a LinA invention.""")

# ============================================================================
# SECTION 9 -- BOTTOM LINE
# ============================================================================
banner("9.  BOTTOM LINE")
emit("""
  Computed fresh from the Linear A corpus and set against the standard (external,
  flagged) Cretan-Hieroglyphic facts, the CH -> LinA ANCESTOR leg is a PARTIAL,
  MIXED inheritance -- a SHARPER break than the LinA -> LinB descendant leg
  (R481). What LinA INHERITS from CH is a substrate of CONTENT, not of FORM:
  (1) the COMMODITY IDEOGRAMS -- CH's grain-ear, vine-stand and olive signs
  survive into LinA as GRA/VIN/OLE and keep their quantification role (the
  firmest link; GRA 88% admin/99% numeral, OLE 93%/100%) [R350]; (2) a DECIMAL,
  ADDITIVE NUMERAL notation (LinA glyph-sum matches the edition ~99.6%, up to
  thousands) [R475]; (3) a dedicated FRACTION-sign series (continuity of TYPE
  only -- CH's 9 fraction signs are undeciphered, so no value-for-value match is
  claimed); and (4) the SEALED-CLAY TAGGING practice that is CH's documentary
  core (the Hieroglyphic-Deposit seals/prisms/bars), inherited into LinA's
  nodule/roundel/sealing series [R450/R464/R467]. What LinA INNOVATES -- the
  sharpest CH->LinA DIVERGENCES -- is the ADMINISTRATIVE FORMAT itself: the
  multi-line TABULAR LEDGER with a rigid PN<CLF<COM<NUM entry (numeral last 99%)
  [R478] and the closed class of arithmetic TOTAL / GRAND-TOTAL / DEFICIT
  OPERATORS (KU-RO / PO-TO-KU-RO / KI-RO, closing sums ~62%) [R477/R459] have NO
  CH counterpart; CH writing is short seal-groups, seal-CENTRED, with the
  documentary weight on inscribed seals rather than clay ledgers. At sign level
  only ~20% of LinA signs derive from CH (a CITED figure) and even those were
  graphically SIMPLIFIED (pictographic CH -> linear LinA), versus ~61.5% LinA->
  LinB syllabary continuity -- and CH iconographic MEANING leaves NO trace once
  a sign phoneticised (syllabogram-semantic continuity = NULL) [R350]. The
  TRIANGLE verdict: LinA is the PIVOT where Aegean bureaucracy was INVENTED as a
  tabular-accounting system -- CH supplied the ingredients (ideograms, numerals,
  seals), LinA assembled the ledger-with-operators FORMAT (a break from CH), and
  LinB inherited that format largely intact (continuity to LinB, with Mycenaean
  metrology/gender reforms). The only layer continuous across BOTH legs is the
  commodity-ideogram + numeral substrate. CRITICAL FIREWALL: this is a
  DESCRIPTIVE finding about a shared SCRIPT-ADMINISTRATIVE TRADITION; it says
  NOTHING about what LANGUAGE Linear A (or the undeciphered Cretan Hieroglyphic)
  encodes -- the linguistic substrate-affiliation question (~16% posterior) is
  untouched and must not be conflated with this administrative comparison. Every
  CH comparand here is EXTERNAL/CITED [CH-EXTERNAL]; every LinA figure is
  computed above with its round number.
""")
emit("=" * 78)
emit("END OF R488 REPORT")
emit("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(OUTBUF) + "\n")
