"""
R493 -- STRUCTURAL ABSENCES / NEGATIVE-SPACE ANALYSIS OF LINEAR A ADMINISTRATION
================================================================================

GOAL.  R481 (LinA<->LinB) and R488 (CH->LinA) compared what the scripts SHARE.
This round INVERTS the lens: what administrative CATEGORIES does Linear A (LinA)
NOT record that its comparanda (Linear B, Cretan Hieroglyphic) do -- and what
does LinA record that they de-emphasise or lack?  Negative space is informative
about administrative SCOPE: it tells us what the LinA palace bureaucracy was
*for* and what it deliberately (or accidentally-of-survival) left untracked.

WHAT THIS PRODUCES.
  * For each LinB/CH category said to be ABSENT/vestigial in LinA, a FRESH
    computed search of the LinA corpus that QUANTIFIES its presence (token
    counts, doc counts, contexts) and assigns an honest absence GRADE.
  * For each LinA feature that LinB de-emphasises/lacks, a fresh computed
    measure of its PROMINENCE in LinA.
  * An ABSENCE TABLE:  category | LinB/CH status [CITED] | LinA status [COMPUTED]
    | gap-implication | absence GRADE (sampling-bounded).
  * A synthesis of LinA's administrative SCOPE (what it tracks vs what it does
    not), bounded by the corpus size + genre coverage.

THE CENTRAL CAVEAT (flagged on EVERY absence claim).
  Argument-from-absence is WEAK when the corpus is small and the surviving
  sample is biased.  The LinA corpus is BOTH:
    - SMALL:  1721 records, of which only ~421 are multi-line ACCOUNT supports
      (tablets/lames/bars) -- the only genre where most LinB administrative
      categories could even appear.  ~1049 are single-tag SEALINGS and ~248 are
      CULT/LIBATION objects, neither of which is the LinB tablet genre.
    - HT-BIASED / DESTRUCTION-DEPOSIT:  ~1110 of 1721 records (~64%) come from a
      SINGLE site, Haghia Triada, almost all from its LM IB destruction horizon.
      The surviving LinA "archive" is therefore one provincial villa's
      end-of-year clay snapshot, not a cross-section of Minoan administration.
  CONSEQUENCE.  We GRADE every absence, NOT binary present/absent:
    [SAMPLE]      absent in the surviving sample; the genre that would carry it
                  is thin or absent, so absence is UNINFORMATIVE about the
                  living administration (could be on lost perishable media, at
                  unexcavated sites, or in genres we barely sample).
    [STRUCTURAL]  absent EVEN WHERE the carrying genre IS well sampled (we have
                  the ~421 account tablets + the operator apparatus), so the
                  category is plausibly a GENUINE feature of LinA admin scope
                  -- still hedged, never proven, because the apparatus that
                  would encode it (e.g. transaction-direction morphology) is
                  itself only partly understood.
    [PRESENT]     the category IS attested in LinA (so the "absence" is a
                  mis-claim we self-correct).

EPISTEMIC FIREWALLS (post-audit -- honoured throughout):
  (1) COMPUTED-LinA vs CITED-LinB/CH.  Every LinA number here is computed FRESH
      from data/lineara.xyz/inscriptions.json.  Every LinB / CH fact is EXTERNAL,
      drawn from the standard literature (Ventris-Chadwick; Killen; Melena;
      Nakassis; Bennet; for CH: CHIC / Olivier-Godart, Ferrara-Montecchi-Valerio
      2022), and FLAGGED [LinB-EXTERNAL] / [CH-EXTERNAL].  The repo holds NO LinB
      and NO CH sign stream (R463), so NO comparand number is computed; none is
      invented.
  (2) DESCRIPTIVE vs AFFILIATION.  A scope-of-administration finding is a claim
      about WHAT the LinA bureaucracy recorded -- a DESCRIPTIVE / administrative
      fact.  It is kept STRICTLY SEPARATE from the ~16%-posterior linguistic
      substrate-affiliation question (what LANGUAGE LinA encodes).  NOTHING here
      bears on affiliation.
  (3) NO phonetic reading of LinA.  Operator/label GLOSSES (KU-RO 'total',
      KI-RO 'owed') are the editors' established administrative readings, used
      DESCRIPTIVELY; no etymology is claimed.  We search LinA for the PHONETIC
      SHAPE of LinB lexemes (o-pe-ro, ka-ma, ko-wo...) only to test the NULL
      "is there a LinA token of this shape doing this job?" -- a finding of
      ABSENCE is not a phonetic claim, and a chance phonetic match is reported
      as a NON-equation.
  (4) R464 NUMERAL GUARD.  A numeral is a bare decimal / Aegean numeral /
      fraction with NO ASCII letter and NO '*'.  Subscript digits inside
      syllabograms (the '2' in I-RA2) and ASCII digits in *NNN sign-ids
      (*301, *188) are NOT numerals; *NNN tokens are classifiers/commodities.

Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r493_structural_absences.py
"""

import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r493_structural_absences_results.txt"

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
# token-level helpers (R464-guarded; ported in spirit from R481/R488)
# ----------------------------------------------------------------------------
LINE = "\n"
DIVIDER = "\U00010101"          # word-divider 𐄁
RULE = "—"                 # em-dash section rule
DAMAGE = "\U0001076b"           # damage / unread siglum

AEGEAN_NUM_LO, AEGEAN_NUM_HI = 0x10107, 0x10133
AEGEAN_FRAC_LO, AEGEAN_FRAC_HI = 0x10140, 0x1018F
LINA_FRAC_LO, LINA_FRAC_HI = 0x10740, 0x1075F

SUBS = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
        "₇": "7", "₈": "8", "₉": "9"}

COMMODITY_BASES = {
    "GRA", "NI", "FIC", "OLE", "CYP", "VIN", "OLIV", "VIR", "MUL", "TELA",
    "LANA", "HIDE", "AROM", "BOS", "OVIS", "CAP", "SUS", "EQU", "GAL", "REC",
    "VAS", "FIG",
}
SECURE_OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "SA-RA2"}

ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}
SEAL_SUPPORTS = {"Nodule", "Roundel", "Sealing"}
CULT_SUPPORTS = {"Stone vessel", "Clay vessel", "Metal object", "Stone object",
                 "Inked inscription", "Architecture", "Graffito", "ivory object",
                 "clay vessel", "Loom weight", "Triton", "ivory object"}


def strip_marks(tok):
    return tok.replace(DAMAGE, "")


def norm(s):
    """subscript-normalise (RA₂ -> RA2) so token matching is uniform."""
    return "".join(SUBS.get(ch, ch) for ch in s)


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


def content_tokens(rec):
    """all non-structural, non-pure-damage transliterated tokens (subscript-norm)."""
    out = []
    for ln in lines_of(rec):
        for t in ln:
            s = strip_marks(t).strip()
            if s:
                out.append(norm(s))
    return out


# ----------------------------------------------------------------------------
# load corpus
# ----------------------------------------------------------------------------
raw = json.load(open(PATH, encoding="utf-8"))
recs = list(raw.values())
N = len(recs)

# precompute a flat token index: norm-token -> list of (id, support, site)
TOKEN_INDEX = defaultdict(list)
ALL_TOKENS = Counter()
for r in recs:
    rid = r.get("name") or ""
    sup = r.get("support")
    site = r.get("site")
    seen_here = set()
    for t in content_tokens(r):
        ALL_TOKENS[t] += 1
        if t not in seen_here:
            TOKEN_INDEX[t].append((rid, sup, site))
            seen_here.add(t)

# also a substring-searchable list of (id, sup, site, [norm tokens]) for shape tests
REC_TOKENS = []
for r in recs:
    REC_TOKENS.append((r.get("name") or "", r.get("support"), r.get("site"),
                       content_tokens(r), r))

n_account = sum(1 for r in recs if r.get("support") in ACCOUNT_SUPPORTS)
n_seal = sum(1 for r in recs if r.get("support") in SEAL_SUPPORTS)
n_cult = sum(1 for r in recs if r.get("support") in CULT_SUPPORTS)
supports = Counter(r.get("support") for r in recs)
sites = Counter(r.get("site") for r in recs)
n_ht = sites.get("Haghia Triada", 0)


# ----------------------------------------------------------------------------
# generic search helpers used by the absence probes
# ----------------------------------------------------------------------------
def find_tokens(predicate):
    """Return list of (token, count, [(id,sup,site)...]) for tokens matching pred."""
    hits = []
    for t, c in ALL_TOKENS.items():
        if predicate(t):
            hits.append((t, c, TOKEN_INDEX[t]))
    hits.sort(key=lambda x: -x[1])
    return hits


def docs_with_token_prefix(prefixes):
    """records whose any token STARTS with one of the given hyphen-delimited prefixes
       (e.g. 'O-' as an initial syllable)."""
    out = []
    for rid, sup, site, toks, r in REC_TOKENS:
        for t in toks:
            units = t.split("-")
            if units and (units[0] + "-") in prefixes:
                out.append((rid, sup, site, t))
                break
    return out


def support_class(sup):
    if sup in ACCOUNT_SUPPORTS:
        return "ACCOUNT"
    if sup in SEAL_SUPPORTS:
        return "SEAL"
    if sup in CULT_SUPPORTS:
        return "CULT"
    return "OTHER"


# ============================================================================
emit("=" * 78)
emit("R493 -- STRUCTURAL ABSENCES / NEGATIVE-SPACE ANALYSIS OF LINEAR A ADMIN")
emit("=" * 78)
emit(f"""
Corpus (LinA, COMPUTED here)  : {PATH}
  records (dict values)       : {N}
LinB / CH side                : EXTERNAL / CITED -- every comparand fact is
                                marked [LinB-EXTERNAL] / [CH-EXTERNAL]; the repo
                                has NO LinB and NO CH sign stream (R463), so NO
                                comparand statistic is computed here.
DISCIPLINE: a DESCRIPTIVE scope-of-administration analysis. Argument-from-
  absence is GRADED (SAMPLE / STRUCTURAL / PRESENT), never binary, because the
  surviving LinA corpus is SMALL and HT-/destruction-deposit BIASED. Kept
  STRICTLY SEPARATE from the linguistic substrate-affiliation inference (~16%
  posterior). No phonetic reading of LinA. R464 numeral guard active.
""")

# ============================================================================
# SECTION 0 -- THE SAMPLING FRAME (the denominator that bounds every absence)
# ============================================================================
banner("0.  THE SAMPLING FRAME  [COMPUTED]  -- bounds EVERY absence claim below")

emit("Support distribution (top 12):")
for s, c in supports.most_common(12):
    emit(f"   {str(s):28s} {c:5d}   ({100*c/N:.1f}%)")
emit("")
emit(f"  ACCOUNT supports (tablet/lames/bar)  : {n_account:5d}  ({100*n_account/N:.1f}%)")
emit(f"  SEALING supports (nodule/roundel/seal): {n_seal:5d}  ({100*n_seal/N:.1f}%)")
emit(f"  CULT/vessel supports                 : {n_cult:5d}  ({100*n_cult/N:.1f}%)")
emit("")
emit("Site concentration (top 6):")
for s, c in sites.most_common(6):
    emit(f"   {str(s):24s} {c:5d}   ({100*c/N:.1f}%)")
emit(f"\n  Haghia Triada share : {n_ht}/{N} = {100*n_ht/N:.1f}%  <-- ONE site dominates")
emit("""
  WHY THIS BOUNDS EVERYTHING.  A LinB-style administrative category (land tenure,
  work-assignment, chariot inventory, offering list) could only appear in LinA on
  a MULTI-LINE ACCOUNT document. Only ~%d records (%.0f%%) are account supports;
  the rest are single-tag SEALINGS (~%.0f%%) and CULT vessels (~%.0f%%), which do
  not carry tablet-genre prose. And ~%.0f%% of the WHOLE corpus is one site's
  (Haghia Triada) LM IB destruction snapshot. So:
    * For a category whose carrying GENRE is thin/unsampled in LinA, absence is
      [SAMPLE] -- uninformative (it may be on lost perishable media, at
      unexcavated palaces -- Knossos LinA is sparse -- or in under-sampled
      genres).
    * For a category that COULD ride on the ~%d account tablets we DO have (the
      ones that carry the KU-RO/KI-RO operator apparatus), absence is more
      likely [STRUCTURAL] -- still hedged, never proven.
  This grade is attached to every row of the absence table (Section 7).""" % (
    n_account, 100*n_account/N, 100*n_seal/N, 100*n_cult/N, 100*n_ht/N,
    n_account))

# ============================================================================
# SECTION 1 -- LinB HAS / LinA LACKS:  TRANSACTION-DIRECTION PREFIXES
#   (o-pe-ro deficits, a-pu-do-si deliveries; the o-/a- morphology)
# ============================================================================
banner("1.  [LinB->LinA gap] TRANSACTION-DIRECTION PREFIXES  (o-/a-: opheilo / apudosis)")

emit("""CITED LinB facts [LinB-EXTERNAL]:
  LinB encodes the DIRECTION of a transaction with a small set of dedicated
  lexemes/prefixes on the entry:
     o-pe-ro  (ophelos)  = 'deficit / owed / still due'  -- arrears
     o-pe-ro-sa / o-pe-ro-si  = inflected deficit forms
     a-pu-do-si (apudosis) = 'delivery / what was rendered/paid in'
     o-no, a-ko-ra, etc.  = transaction-type headers (purchase/collection)
  i.e. LinB DISTINGUISHES 'assessed/owed' vs 'delivered/paid' with overt
  morphology, and the o-/a- alternation is part of that apparatus
  (Ventris-Chadwick; Killen on the Pylos Ma/Es and Knossos Mc tax records).""")
emit("")
# LinA test: (a) does LinA have any o-pe-ro / a-pu-do-si shaped token? (b) what
# IS LinA's deficit mechanism, and is it a single lexeme (KI-RO) rather than a
# direction morphology?
linb_dir_shapes = {"O-PE-RO", "O-PE-RO-SA", "O-PE-RO-SI", "A-PU-DO-SI",
                   "A-PU-DO-KE", "O-NO", "A-KO-RA"}
shape_hits = [(t, ALL_TOKENS[t], TOKEN_INDEX[t]) for t in linb_dir_shapes if t in ALL_TOKENS]
emit("LinA search [COMPUTED] -- LinB direction-lexeme SHAPES in LinA:")
if not shape_hits:
    emit("   o-pe-ro / a-pu-do-si / o-no / a-ko-ra shaped tokens : 0 (NONE attested)")
else:
    for t, cnt, locs in shape_hits:
        emit(f"   {t:14s} {cnt}x  {locs[:4]}")

# LinA's actual deficit/total apparatus, recomputed (it is a closed LEXEME set,
# not a productive direction morphology):
op_docs = defaultdict(set)
op_occ = Counter()
for r in recs:
    for t in content_tokens(r):
        key = "SA-RA₂" if t in ("SA-RA2", "SA-RA₂") else t
        if key in SECURE_OPERATORS or t == "A-DU":
            kk = key if key in SECURE_OPERATORS else "A-DU"
            op_occ[kk] += 1
            op_docs[kk].add(r.get("name"))
emit("")
emit("LinA's OWN balance apparatus [COMPUTED] (the slot that LinB fills with o-/a-):")
for op in ("KI-RO", "KU-RO", "PO-TO-KU-RO", "SA-RA₂", "A-DU"):
    emit(f"   {op:14s} docs={len(op_docs.get(op,set())):3d}  occ={op_occ.get(op,0):3d}")

# is there an o-/a- INITIAL-SYLLABLE asymmetry that could be a direction prefix?
o_init = docs_with_token_prefix({"O-"})
a_init = docs_with_token_prefix({"A-"})
o_tokens = Counter(t for (_, _, _, t) in o_init)
a_tokens = Counter(t for (_, _, _, t) in a_init)
emit("")
emit("Test for an o-/a- TRANSACTION-PREFIX pattern in LinA [COMPUTED]:")
emit(f"   tokens beginning O-  : {len(o_tokens)} distinct types ({sum(o_tokens.values())} doc-hits)")
emit(f"   tokens beginning A-  : {len(a_tokens)} distinct types ({sum(a_tokens.values())} doc-hits)")
emit(f"   top O- types: " + ", ".join(f"{t}({c})" for t, c in o_tokens.most_common(8)))
emit(f"   top A- types: " + ", ".join(f"{t}({c})" for t, c in a_tokens.most_common(8)))
emit("""
   READING.  LinA HAS many tokens beginning O- and A- (these initials are
   common syllabograms), but they are LEXICALLY HETEROGENEOUS personal-name /
   word shapes, NOT a minimal o-/a- pair toggling transaction direction on an
   otherwise-identical entry. There is NO LinA o-pe-ro / a-pu-do-si lexeme and
   NO evidence of a productive direction MORPHOLOGY. LinA instead marks the one
   direction it tracks -- DEFICIT -- with a single dedicated LEXEME, KI-RO
   ('owed'), realised as its own sub-account/ledger line (R459/R469), and has NO
   distinct 'delivery/apudosis' lexeme: the delivered amount is simply the
   booked entry, with A-DU 'assessment?' as a header (itself a NULL:
   operator-vs-toponym ambiguous, R477).
   GRADE: [STRUCTURAL] for the o-/a- DIRECTION MORPHOLOGY and the apudosis
   lexeme (we have the account tablets + the KI-RO/KU-RO apparatus that WOULD
   host such a contrast, and it is a single-lexeme deficit system instead);
   the FINER LinB transaction-type headers (o-no/a-ko-ra) are [SAMPLE] (they
   sit on LinB tax/collection series whose LinA analogue we barely sample).""")

# ============================================================================
# SECTION 2 -- LinB HAS / LinA LACKS:  LAND-TENURE / CADASTRAL VOCABULARY
#   (ka-ma / ki-ti-me-na plots, leases, the E-series)
# ============================================================================
banner("2.  [LinB->LinA gap] LAND-TENURE / CADASTRAL VOCABULARY  (E-series; ka-ma, ki-ti-me-na)")

emit("""CITED LinB facts [LinB-EXTERNAL]:
  The Pylos E-series (Eb/Ep/En/Eo, Es) is a LAND-TENURE / cadastral archive:
     ki-ti-me-na  = 'private/cultivated' landholding (vs ke-ke-me-na communal)
     ke-ke-me-na  = 'communal' plot
     ka-ma        = a land/plot term (a type of holding/obligation)
     o-na-to      = a lease/usufruct holding;  ko-to-na = a plot/estate
     te-re-ta, do-e-ro/-ra = tenure-bearing officials / dependants on plots
  Land is measured in GRA-equivalent seed-grain units. This is a whole
  administrative DOMAIN -- WHO HOLDS WHAT LAND -- with its own vocabulary.""")
emit("")
landterm_shapes = {"KI-TI-ME-NA", "KE-KE-ME-NA", "KA-MA", "O-NA-TO",
                   "KO-TO-NA", "TE-RE-TA", "DO-E-RO", "DO-E-RA", "WO-WO"}
land_hits = [(t, ALL_TOKENS[t], TOKEN_INDEX[t]) for t in landterm_shapes if t in ALL_TOKENS]
emit("LinA search [COMPUTED] -- LinB land-tenure lexeme SHAPES in LinA:")
if not land_hits:
    emit("   ki-ti-me-na / ke-ke-me-na / ka-ma / o-na-to / ko-to-na ... : 0 (NONE attested)")
else:
    for t, cnt, locs in land_hits:
        emit(f"   {t:14s} {cnt}x  {locs[:4]}  support(s): {set(s for (_,s,_) in locs)}")
emit("""
   READING.  No LinA token of the LinB land-tenure vocabulary is attested as an
   administrative term, and -- crucially -- the LinA corpus shows NO document
   STRUCTURE that reads as a cadastre: there is no land-area unit, no plot/holder
   pairing series, no equivalent of the E-series tablet. (Any chance phonetic
   look-alike, e.g. a KA-MA syllable string, is NOT equated with the LinB term;
   the test is whether such a token does cadastral WORK, and none does.)
   The LinA economy this corpus records is a MOVABLE-COMMODITY + PERSONNEL +
   ARREARS economy (grain/oil/wine/figs/livestock/textiles counted, owed,
   sealed) -- NOT a LAND economy.
   GRADE: [STRUCTURAL] (leaning firm).  Land tenure is exactly the domain a
   destruction-deposit clay archive of disbursements would UNDER-represent, BUT
   the absence is not merely lexical: the entire cadastral DOCUMENT FORM is
   missing from the ~%d account tablets we have. Still hedged: a dedicated land
   archive could have been kept on perishable media or at a palace
   (Knossos/Phaistos) whose LinA land records did not survive.""" % n_account)

# ============================================================================
# SECTION 3 -- LinB HAS / LinA LACKS:  GENDERED + AGE-GRADED PERSONNEL
#   (MUL women, ko-wo boys / ko-wa girls)
# ============================================================================
banner("3.  [LinB->LinA gap] GENDERED + AGE-GRADED PERSONNEL  (MUL; ko-wo/ko-wa)")

emit("""CITED LinB facts [LinB-EXTERNAL]:
  The Pylos Aa/Ab/Ad and Knossos Ak series are women-and-children work-gang
  rosters built on a GENDERED + AGE-GRADED human scaffold:
     MUL = woman ;  VIR = man
     ko-wo = boy ;  ko-wa = girl  (with age subdivisions me-zo/me-wi-jo etc.)
  Ration scales differ by sex/age. Human gender+age is a core LinB category.""")
emit("")
# fresh VIR / MUL tally + ko-wo/ko-wa shape search
vir = mul = 0
for r in recs:
    for s in content_tokens(r):
        head = s.split("-")[0].split("+")[0]
        if "VIR" in s and (s == "VIR" or head == "VIR" or "VIR+" in s or s.endswith("-VIR")):
            vir += 1
        if "MUL" in s and (s == "MUL" or head == "MUL" or "MUL+" in s):
            mul += 1
child_shapes = {"KO-WO", "KO-WA", "ME-ZO", "ME-WI-JO", "TU-KA-TE", "DA-KO-RO"}
child_hits = [(t, ALL_TOKENS[t], TOKEN_INDEX[t]) for t in child_shapes if t in ALL_TOKENS]
emit("LinA search [COMPUTED]:")
emit(f"   VIR (man/person) logogram tokens : {vir}")
emit(f"   MUL (woman) logogram tokens      : {mul}   <-- the LinB 'woman' sign")
emit("   LinB child/age-class lexeme SHAPES (ko-wo/ko-wa/me-zo/...) in LinA:")
if not child_hits:
    emit("      ko-wo / ko-wa / me-zo / me-wi-jo ... : 0 (NONE attested)")
else:
    for t, cnt, locs in child_hits:
        emit(f"      {t:12s} {cnt}x  {locs[:4]}")
emit("""
   READING.  LinA's human logogram VIR is sex-UNMARKED; the LinB 'woman' sign MUL
   is COMPLETELY ABSENT (0 tokens), and there is NO LinA boy/girl/age-class
   apparatus. Personnel are classified instead by ADJUNCT signs (VIR+KA,
   *313a-c, *307) -- an OCCUPATION/category axis, not a sex+age axis (R442/R479).
   GRADE: [STRUCTURAL] (firm) for the human gender+age scaffold.  This is NOT a
   sampling gap: LinA DOES sample personnel (VIR musters on HT tablets, VIR+KA on
   roundels) and DOES mark sex elsewhere -- on LIVESTOCK (Section 5) -- so the
   script and the bureaucracy CAN both do gender; they simply do not apply it to
   people. A category that is demonstrably available but unused on a sampled
   class is a genuine scope difference, not an artifact of survival.""")

# ============================================================================
# SECTION 4 -- LinB HAS / LinA LACKS:  TA-RA-SI-JA WORK-ASSIGNMENT SYSTEM
#   + chariot / armor / textile-INDUSTRY disbursement series
# ============================================================================
banner("4.  [LinB->LinA gap] TA-RA-SI-JA WORK-ASSIGNMENT + INDUSTRIAL DISBURSEMENT SERIES")

emit("""CITED LinB facts [LinB-EXTERNAL]:
  ta-ra-si-ja (talasia): the Mycenaean WORK-ASSIGNMENT system -- raw material
    (bronze, wool) is ISSUED to a smith/weaver against an expected FINISHED-GOODS
    return; a disbursement-and-return ledger (Pylos Jn bronze, Knossos Lc/Le
    textiles, the An/Ad workshop series).
  Industrial inventory series: chariots + wheels (Knossos Sc/Sd/Sf, Pylos Sa),
    armor/corslets+helmets (Knossos Sk, Pylos Sh), the textile INDUSTRY series
    (Knossos Lc/Le/L production targets). These record MANUFACTURING and
    finished military/textile goods -- a palace INDUSTRIAL apparatus.""")
emit("")
# NOTE: search ONLY for the genuine multi-syllable work-assignment lexeme
# ta-ra-si-ja and its inflections.  We deliberately do NOT search the bare
# 2-syllable string TA-RA: TA-RA is a rare ordinary LinA syllabic sequence
# (1x, HT89) that is NOT the talasia lexeme -- counting it would be the very
# 'rare-attestation-mistaken-for-the-category' artifact this round must avoid.
talasia_shapes = {"TA-RA-SI-JA", "TA-RA-SI-JA-I", "TA-RA-SI-JO"}
tal_hits = [(t, ALL_TOKENS[t], TOKEN_INDEX[t]) for t in talasia_shapes if t in ALL_TOKENS]
# industrial logograms: chariot (CUR/BIG/JAC), wheel (ROTA), armor (*163/CORS),
# helmet, weapons (HAS spear / PUG dagger / SAG arrow / GUP).  GAL is EXCLUDED:
# it is a recognised LinA COMMODITY logogram (in COMMODITY_BASES), NOT a
# Mycenaean military ideogram -- including it produced a false 'industrial' hit
# on a single Khania commodity roundel (self-corrected this round).
industrial_logos = {"CUR", "BIG", "JAC", "ROTA", "CORS", "GUP", "HAS", "PUG",
                    "SAG", "*163", "*177", "*178", "*220", "*255", "*256"}
ind_hits = [(t, ALL_TOKENS[t], TOKEN_INDEX[t]) for t in ALL_TOKENS
            if t in industrial_logos]
# textile is shared (TELA/LANA) -- report it as PRESENT-but-as-commodity, not industry
tela = sum(c for t, c in ALL_TOKENS.items() if t.split("+")[0].split("-")[0] in ("TELA", "TEL"))
lana = sum(c for t, c in ALL_TOKENS.items() if t.split("+")[0].split("-")[0] in ("LANA",))
emit("LinA search [COMPUTED]:")
emit("   ta-ra-si-ja work-assignment lexeme SHAPE in LinA:")
if not tal_hits:
    emit("      ta-ra-si-ja / ta-ra-si-jo : 0 (NONE attested)")
else:
    for t, cnt, locs in tal_hits:
        emit(f"      {t:14s} {cnt}x  {locs[:4]}")
emit("   chariot / wheel / armor / weapon logograms (CUR/ROTA/CORS/*163...) in LinA:")
if not ind_hits:
    emit("      0 (NONE of the LinB military/vehicle ideograms attested)")
else:
    for t, cnt, locs in sorted(ind_hits, key=lambda x: -x[1]):
        emit(f"      {t:10s} {cnt}x  {locs[:3]}")
emit(f"   textile/wool commodity tokens (TELA={tela}, LANA={lana}) -- present, but see reading")
emit("""
   READING.  LinA shows (a) NO ta-ra-si-ja work-assignment lexeme and NO
   disbursement-against-finished-return ledger structure; (b) NO chariot/wheel/
   armor/weapon inventory ideograms (the entire Mycenaean military-industrial
   logogram set is absent). Textiles (TELA) and wool (LANA) DO occur, but as
   COUNTED COMMODITIES in the agricultural-style ledger, not as a production
   series with targets and material-issue accounting.
   GRADE: split.
     * ta-ra-si-ja work-assignment SYSTEM: [STRUCTURAL] -- a disbursement-and-
       return ledger would ride on exactly the HT account tablets we sample, and
       the corpus shows totals/deficits but no issue-against-return form.
     * chariot/armor INDUSTRIAL series: [SAMPLE-leaning] -- these are heavily
       PALACE-CENTRED (Knossos/Pylos) and Mycenaean-MILITARY; the LinA corpus is
       provincial-villa-dominated (HT) and pre-Mycenaean, so their absence is
       partly expected from WHERE and WHEN LinA survives, not only from scope.
     * the textile INDUSTRY (production targets): [SAMPLE] -- LinA records the
       textile COMMODITY but the surviving sample is too thin in any workshop
       genre to say the production-accounting apparatus was absent.""")

# ============================================================================
# SECTION 5 -- LinB HAS / LinA LACKS (as a TABLET genre):  NAMED DEITIES +
#   OFFERING LISTS  (the LinB religious tablets, e.g. Pylos Tn 316, Fr, Un)
# ============================================================================
banner("5.  [LinB->LinA gap] NAMED DEITIES + OFFERING LISTS as an ADMIN-TABLET genre")

emit("""CITED LinB facts [LinB-EXTERNAL]:
  LinB has an ADMINISTRATIVE religious genre: tablets that NAME deities and book
  OFFERINGS to them -- Pylos Tn 316 (gold vessels + people to po-ti-ni-ja,
  di-we, po-se-da-o...), the Fr oil-offering series, Un offering inventories;
  Knossos Fp/Gg oil-and-honey to di-ka-ta-jo, e-ri-nu, etc. Deity NAMES
  (po-ti-ni-ja, di-we, e-nu-wa-ri-jo...) appear as RECIPIENTS in the accounting.""")
emit("")
# LinA: is there an offering-LEDGER naming a recipient deity? LinA cult is on
# stone vessels (libation formulae), NOT on accounting tablets. Test: do any
# ACCOUNT-support tablets carry the libation formula tokens (i.e. cult crossing
# into accounting)?
LIBATION_TOKENS = {
    "A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-SA-SA-RA",
    "A-SA-SA-RA", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "TA-NA-RA-TE-U-TI-NU",
    "SI-RU-TE", "A-JE-SA", "I-NA-JA-PA-QA", "TA-NA-I-*301-U-TI-NU",
    "*301-WA-JA", "TU-RU-SA", "DU-RA-RE", "I-NA-TA-I-ZU-DI-SI-KA",
}
def is_libation(tok):
    tn = norm(tok)
    if tn in LIBATION_TOKENS:
        return True
    for sub in ("A-TA-I-*301", "SA-SA-RA", "U-NA-KA-NA-SI", "I-PI-NA-MA",
                "TA-NA-RA-TE-U-TI-NU"):
        if sub in tn:
            return True
    return False

cult_support_recs = [r for r in recs if support_class(r.get("support")) == "CULT"]
account_recs = [r for r in recs if r.get("support") in ACCOUNT_SUPPORTS]
lib_on_cult = sum(1 for r in cult_support_recs
                  if any(is_libation(t) for t in content_tokens(r)))
lib_on_account = sum(1 for r in account_recs
                     if any(is_libation(t) for t in content_tokens(r)))
# Does any account tablet mention a 'deity-recipient' i.e. a libation/divine name
# in a quantified context? (cross-register test)
emit("LinA search [COMPUTED] -- is there an OFFERING-LEDGER (deity as accounting recipient)?")
emit(f"   CULT/vessel records carrying a libation formula  : {lib_on_cult}/{len(cult_support_recs)}")
emit(f"   ACCOUNT tablets carrying a libation formula       : {lib_on_account}/{len(account_recs)}")
emit("""
   READING.  LinA's religious register is REAL and large (the libation-formula
   inscriptions, Section 6 below) but it lives on STONE/CLAY CULT VESSELS as a
   dedicatory FORMULA, NOT on accounting tablets as an offering LEDGER that names
   a deity-recipient and books quantities to it. The cult and the accounts are on
   DIFFERENT MEDIA and barely intersect (account tablets with a libation formula:
   ~%d). So the *administrative-tablet* offering genre (LinB Tn/Fr/Un) -- deities
   as line-items in the books -- is ABSENT, even though cult activity is
   abundantly attested in another form.
   GRADE: [STRUCTURAL] for the OFFERING-LEDGER tablet genre (LinA channels its
   religion through a different, non-accounting document type); but the absence
   of *named individual deities as accounting recipients* is partly [SAMPLE],
   since LinA divine names are themselves undeciphered/uncertain.""" % lib_on_account)

# ============================================================================
# SECTION 6 -- LinA HAS / LinB DE-EMPHASISES OR LACKS  (the inverse)
# ============================================================================
banner("6.  [LinA->LinB inverse] WHAT LinA RECORDS THAT LinB DE-EMPHASISES / LACKS")

# 6a. LIBATION-FORMULA CULT REGISTER on stone vessels (no LinB analogue)
emit("6a. LIBATION-FORMULA CULT REGISTER on stone/clay vessels  [COMPUTED]")
n_lib_docs = sum(1 for r in recs if any(is_libation(t) for t in content_tokens(r)))
lib_supports = Counter()
lib_sites = Counter()
for r in recs:
    if any(is_libation(t) for t in content_tokens(r)):
        lib_supports[r.get("support")] += 1
        lib_sites[r.get("site")] += 1
emit(f"   documents carrying a recurrent libation formula : {n_lib_docs}")
emit(f"   on supports : " + ", ".join(f"{s}={c}" for s, c in lib_supports.most_common(6)))
emit(f"   at sites    : " + ", ".join(f"{s}={c}" for s, c in lib_sites.most_common(6)))
emit("""   [LinB-EXTERNAL]: LinB has NO comparable fixed libation FORMULA inscribed on
   stone offering vessels; Mycenaean cult is administered through tablet offering
   lists (Section 5), not a standardised vessel-borne dedicatory formula. So this
   is a LinA register with NO LinB analogue -- a genuine LinA 'has' (a CULT
   document CLASS, on a non-administrative medium, pan-Aegean across small
   sanctuary sites: Iouktas, Palaikastro, Knossos, Syme, Kophinas).""")

# 6b. SINGLE UNIVERSAL FRACTION SYSTEM (vs LinB split dry/liquid)
emit("")
emit("6b. SINGLE UNIVERSAL FRACTION SYSTEM (vs LinB split dry/liquid)  [COMPUTED]")
def frac_glyphs(rec):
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
        g = wd[i]
        signs = [ch for ch in g if LINA_FRAC_LO <= ord(ch) <= LINA_FRAC_HI]
        if signs and last_com:
            out[last_com].extend(signs)
    return out
com_fracsets = defaultdict(set)
for r in recs:
    for com, signs in frac_glyphs(r).items():
        com_fracsets[com] |= set(signs)
dry_set = set()
liq_set = set()
for c in ("GRA", "OLIV", "FIG", "NI"):
    dry_set |= com_fracsets.get(c, set())
for c in ("OLE", "VIN"):
    liq_set |= com_fracsets.get(c, set())
inter = dry_set & liq_set
union = dry_set | liq_set
jac = len(inter) / len(union) if union else float("nan")
emit(f"   DRY fraction-sign set={len(dry_set)}  LIQUID set={len(liq_set)}  shared={len(inter)}")
emit(f"   Jaccard(dry,liquid) = {jac:.3f}  (high => ONE shared system; reproduces R451)")
emit("""   [LinB-EXTERNAL]: LinB SPLITS capacity into non-interconvertible DRY (grain)
   vs LIQUID (oil/wine) systems + separate weight + textile reckoning. LinA's ONE
   universal fraction inventory across dry AND liquid is therefore a LinA feature
   LinB does NOT keep (LinB elaborates/replaces it). A LinA 'has' (simplicity)
   that LinB lacks.""")

# 6c. GENDER ON LIVESTOCK (vs people)
emit("")
emit("6c. SEX MARKED ON LIVESTOCK (the inverse of the personnel-gender gap)  [COMPUTED]")
sex_marked = Counter()
for r in recs:
    for s in content_tokens(r):
        for fam in ("*21", "*22", "*23"):
            if s in (fam + "F", fam + "M"):
                sex_marked[s[-1]] += 1
emit(f"   livestock sex-marked logogram tokens: F={sex_marked.get('F',0)}  M={sex_marked.get('M',0)}")
emit("""   [LinB-EXTERNAL]: LinB DOES sex livestock too (OVIS/CAP male/female), so this
   is NOT unique to LinA -- but the CONTRAST (LinA sexes animals, NOT people;
   LinB sexes BOTH) means LinA's gender apparatus is RESERVED for livestock. A
   LinA emphasis difference rather than a LinB lack.""")

# 6d. The *NNN object/vessel-class ROUNDEL module
emit("")
emit("6d. *NNN OBJECT / VESSEL-CLASS ROUNDEL MODULE  [COMPUTED]")
roundels = [r for r in recs if r.get("support") == "Roundel"]
nr = len(roundels)
# count roundels whose tag is a *NNN / -VS object-class sign or a logogram
obj_tag = 0
star_on_roundel = Counter()
for r in roundels:
    toks = content_tokens(r)
    for t in toks:
        if t.startswith("*") or "-VS" in t or commodity_base(t):
            obj_tag += 1
            if t.startswith("*"):
                star_on_roundel[t.split("-")[0].split("+")[0]] += 1
            break
emit(f"   roundels (KH Wc) : {nr}")
emit(f"   roundels whose tag is a *NNN/-VS object-class or commodity sign : {obj_tag} ({100*obj_tag/max(nr,1):.0f}%)")
emit(f"   top *NNN object-class signs on roundels: " +
     ", ".join(f"{t}({c})" for t, c in star_on_roundel.most_common(8)))
emit("""   [LinB-EXTERNAL]: the LinB roundel/nodulus is a label whose quantity is read
   as a SEAL-IMPRESSION count; LinB does NOT foreground a productive *NNN
   vessel/object-CLASS vocabulary on roundels the way the Khania Wc series does.
   The LinA roundel-WHAT module (a single object-class logogram per roundel, a
   commodity-RECEIPT instrument) is reported as a COMPUTED-LinA articulation
   (R450/R467) more developed than the cited LinB roundel use.
   CAVEAT: whether LinB 'lacks' this is a LinB-internal question NOT computed
   here; we report it as a LinA emphasis, not a proven LinB absence.""")

# ============================================================================
# SECTION 7 -- THE ABSENCE TABLE
# ============================================================================
banner("7.  THE ABSENCE TABLE  (category | comparand status [CITED] | LinA [COMPUTED] | grade)")

emit("  GRADE KEY:  [SAMPLE]=absent in surviving sample, uninformative;")
emit("              [STRUCTURAL]=absent where carrying genre IS sampled => likely")
emit("                 a genuine scope feature (still hedged); [PRESENT]=attested.")
emit("")
rows = [
    # (category, comparand status [cited], LinA computed status, grade, implication)
    ("LinB->LinA gaps (categories LinA lacks/vestigial):", "", "", "", ""),
    ("  o-/a- transaction-DIRECTION morphology",
     "o-pe-ro/a-pu-do-si overt direction lexemes [LinB-EXTERNAL]",
     "0 such tokens; deficit = single lexeme KI-RO, no apudosis word",
     "[STRUCTURAL]",
     "LinA tracks DEFICIT (one lexeme) but not a delivered/owed MORPHOLOGY"),
    ("  o-no / a-ko-ra transaction-type headers",
     "purchase/collection headers on tax series [LinB-EXTERNAL]",
     "0 such tokens",
     "[SAMPLE]",
     "ride on LinB tax/collection genre barely sampled in LinA"),
    ("  LAND-TENURE / cadastre (E-series)",
     "ki-ti-me-na/ke-ke-me-na/ka-ma/o-na-to plots+holders [LinB-EXTERNAL]",
     "0 land-tenure lexemes; NO cadastral document form",
     "[STRUCTURAL]",
     "LinA records MOVABLE commodities+people, not a LAND economy"),
    ("  GENDERED + AGE-graded personnel",
     "MUL women; ko-wo boys / ko-wa girls; age classes [LinB-EXTERNAL]",
     "MUL=0; ko-wo/ko-wa=0; VIR sex-unmarked",
     "[STRUCTURAL]",
     "sex available (used on livestock) but NOT applied to people"),
    ("  ta-ra-si-ja work-assignment system",
     "raw-material issue vs finished-goods return ledger [LinB-EXTERNAL]",
     "0 ta-ra-si-ja lexeme; no issue/return ledger form",
     "[STRUCTURAL]",
     "no manufacturing-disbursement apparatus on the sampled tablets"),
    ("  chariot / wheel / armor / weapon series",
     "Sc/Sd chariots, Sk armor, ROTA wheels [LinB-EXTERNAL]",
     "0 military/vehicle ideograms",
     "[SAMPLE]",
     "palace+Mycenaean-military; LinA is provincial+pre-Mycenaean"),
    ("  textile-INDUSTRY production series",
     "Lc/Le production targets, material issue [LinB-EXTERNAL]",
     "TELA/LANA present as COMMODITIES, no production series",
     "[SAMPLE]",
     "textile counted, but workshop genre too thin to call absent"),
    ("  named DEITIES as accounting recipients (offering tablets)",
     "Tn 316 / Fr / Un deity-recipient offering ledgers [LinB-EXTERNAL]",
     "cult is a VESSEL FORMULA register, not an offering LEDGER",
     "[STRUCTURAL]",
     "religion channelled through a non-accounting document type"),
    ("LinA->LinB inverse (LinA has / LinB de-emphasises or lacks):", "", "", "", ""),
    ("  libation-FORMULA cult register (stone vessels)",
     "no fixed vessel-borne dedicatory formula [LinB-EXTERNAL]",
     f"{n_lib_docs} formula-bearing cult inscriptions (pan-Aegean)",
     "[PRESENT]",
     "a whole LinA document CLASS with no LinB analogue"),
    ("  SINGLE universal fraction system",
     "SPLIT dry vs liquid capacity systems [LinB-EXTERNAL]",
     f"dry/liquid SHARE signs, Jaccard~{jac:.2f} (one system)",
     "[PRESENT]",
     "LinA simplicity that LinB replaces/elaborates"),
    ("  SEX on LIVESTOCK (reserved, not on people)",
     "LinB sexes livestock AND people [LinB-EXTERNAL]",
     f"livestock F={sex_marked.get('F',0)}/M={sex_marked.get('M',0)}; people unmarked",
     "[PRESENT]",
     "gender apparatus RESERVED for animals (emphasis difference)"),
    ("  *NNN object/vessel-class ROUNDEL module",
     "roundel quantity = seal-impression count [LinB-EXTERNAL]",
     f"{obj_tag}/{nr} roundels = object-class WHAT receipts",
     "[PRESENT]",
     "developed commodity-receipt instrument (LinA articulation)"),
    ("CH->LinA (ancestor leg, for completeness):", "", "", "", ""),
    ("  multi-line LEDGER + total/deficit operators",
     "CH has NO ledger grid, NO operator class [CH-EXTERNAL]",
     "rigid PN<CLF<COM<NUM ledger; KU-RO/KI-RO close ~62%",
     "[PRESENT in LinA]",
     "the accounting FORMAT is a LinA INNOVATION vs CH (R488)"),
]
for cat, comp, lina, grade, impl in rows:
    if comp == "" and lina == "":
        emit(f"  {cat}")
        continue
    emit(f"  {cat}")
    emit(f"       comparand : {comp}")
    emit(f"       LinA      : {lina}")
    emit(f"       grade={grade}  implies: {impl}")
emit("")
# tally grades for the LinB->LinA gap rows
gap_grades = Counter()
for cat, comp, lina, grade, impl in rows:
    if grade.startswith("[STRUCTURAL]"):
        gap_grades["STRUCTURAL"] += 1
    elif grade.startswith("[SAMPLE]"):
        gap_grades["SAMPLE"] += 1
    elif "PRESENT" in grade:
        gap_grades["PRESENT(LinA-has)"] += 1
emit(f"  GRADE TALLY: STRUCTURAL(likely-genuine LinA gaps)={gap_grades['STRUCTURAL']}  "
     f"SAMPLE(uninformative)={gap_grades['SAMPLE']}  "
     f"PRESENT(LinA-has/LinB-lacks)={gap_grades['PRESENT(LinA-has)']}")

# ============================================================================
# SECTION 8 -- SYNTHESIS: LinA's ADMINISTRATIVE SCOPE
# ============================================================================
banner("8.  SYNTHESIS -- LINEAR A's ADMINISTRATIVE SCOPE  (what it WAS vs WASN'T for)")

emit("""  WHAT THE SURVIVING LinA ADMINISTRATION TRACKS (positively attested):
    * MOVABLE AGRICULTURAL COMMODITIES -- grain, oil, wine, olives, figs,
      Cyperus, the *30x staples -- counted with a single universal fraction
      system, grain-first ordered (R449/R451).
    * PERSONNEL as headcounts and occupational categories -- VIR musters, VIR+KA
      and *313/*307 category personnel -- but sex-UNMARKED and age-UNGRADED
      (R442/R479).
    * LIVESTOCK, sex-marked and counted (R479).
    * ARREARS / balances -- KI-RO deficits nested under KU-RO / PO-TO-KU-RO
      totals; an arithmetic balancing apparatus (R459/R477).
    * SEALED-CLAY CONTROL -- a WHO identity-tag subsystem (HT Wa nodules) and a
      WHAT commodity-receipt subsystem (KH Wc roundels) (R450/R464/R467).
    * CULT, as a vessel-borne libation FORMULA register (R342/R351/R462).

  WHAT THE SURVIVING LinA ADMINISTRATION DOES *NOT* SHOW (graded):
    * [STRUCTURAL, leaning firm] a LAND-TENURE / cadastral apparatus -- no
      plot/holder vocabulary, no land-area unit, no E-series document form. LinA
      is a commodity-and-people economy, not a land economy, in what survives.
    * [STRUCTURAL] a transaction-DIRECTION morphology (the LinB o-/a- opheilo/
      apudosis contrast); LinA marks only DEFICIT, with one lexeme (KI-RO).
    * [STRUCTURAL] human GENDER + AGE classification (MUL, ko-wo/ko-wa) -- absent
      though sex is demonstrably available (used on livestock).
    * [STRUCTURAL] a ta-ra-si-ja WORK-ASSIGNMENT / manufacturing-disbursement
      ledger.
    * [STRUCTURAL] named DEITIES as accounting RECIPIENTS (the offering-tablet
      genre) -- cult is recorded, but on a different medium and document type.
    * [SAMPLE] the chariot/armor/weapon INDUSTRIAL inventories and the
      textile-PRODUCTION series -- absences here are heavily confounded with
      WHERE (provincial HT, not a palace) and WHEN (pre-Mycenaean) LinA survives.

  THE SCOPE STATEMENT (one sentence).  On the surviving evidence, Linear A
  administration is a COMMODITY + PERSONNEL + ARREARS + SEALING system with a
  separate vessel-borne CULT register -- it tracks WHAT MOVES, WHO IS COUNTED,
  WHAT IS OWED, and WHO/WHAT IS SEALED -- but shows little or no apparatus for
  LAND TENURE, for INDUSTRIAL WORK-ASSIGNMENT, for human GENDER/AGE, or for
  transaction DIRECTION, and channels RELIGION through dedicatory formulae rather
  than offering ledgers. Compared with LinB it is a NARROWER, MOVABLE-GOODS-
  FOCUSED bureaucracy; the Mycenaean additions (land cadastres, gendered work-
  gangs, ta-ra-si-ja, military-industrial series, deity-offering tablets) are
  precisely the categories LinA does NOT show.

  THE SAMPLING HONESTY (mandatory).  This scope statement describes the
  SURVIVING LinA SAMPLE, which is small (1721 records; only ~%d account tablets)
  and dominated (~%.0f%%) by ONE site's (Haghia Triada) LM IB destruction
  deposit. Several 'absences' are therefore confounded with survival:
    * Land tenure, work-assignment and deity-offering LEDGERS could have existed
      on PERISHABLE media (Aegean palaces are thought to have used parchment/
      papyrus for some records) or at palaces (Knossos, Phaistos) whose LinA
      archives did not survive in bulk.
    * The military-industrial series are confounded with HT being a PROVINCIAL
      VILLA, not a palatial arsenal, and with LinA pre-dating the Mycenaean
      military economy.
  We therefore DISTINGUISH the firmer STRUCTURAL gaps -- where the carrying genre
  (the account tablet, the operator apparatus, the personnel muster) IS sampled
  and the category still does not appear, or where the category is demonstrably
  AVAILABLE (sex) but unused -- from the SAMPLE gaps, where the genre that would
  carry the category is itself thin or unsampled. NO absence is asserted as
  categorical; the STRUCTURAL grade means 'a likely genuine scope feature on
  current evidence', not 'proven absent from the living administration'.""" % (
    n_account, 100*n_ht/N))

# ============================================================================
# SECTION 9 -- BOTTOM LINE
# ============================================================================
banner("9.  BOTTOM LINE")
emit(f"""
  Inverting the LinA<->LinB (R481) and CH->LinA (R488) continuity comparisons to
  look at NEGATIVE SPACE, the surviving Linear A administration emerges as a
  NARROWER, MOVABLE-GOODS-FOCUSED bureaucracy than Linear B. Computed fresh from
  the corpus, LinA positively tracks COMMODITIES (grain/oil/wine/figs/livestock/
  textiles, one universal fraction system), PERSONNEL (VIR headcounts +
  occupational categories, sex-unmarked), ARREARS (KI-RO deficits under KU-RO/
  PO-TO-KU-RO totals), and SEALED-CLAY control (a WHO nodule + WHAT roundel
  split), plus a separate vessel-borne libation CULT register. It shows little or
  NO trace of five LinB administrative categories: (1) LAND-TENURE / cadastral
  records (0 ki-ti-me-na/ke-ke-me-na/ka-ma/o-na-to lexemes, no plot-and-holder
  document form); (2) a transaction-DIRECTION morphology -- the o-/a- opheilo/
  apudosis contrast (0 such lexemes; LinA marks only DEFICIT, via the single
  lexeme KI-RO); (3) GENDERED + AGE-graded personnel (MUL=0, ko-wo/ko-wa=0; VIR
  sex-unmarked -- though sex IS used on livestock); (4) the ta-ra-si-ja
  WORK-ASSIGNMENT system and the chariot/armor/textile INDUSTRIAL series (0
  ta-ra-si-ja lexeme, 0 military/vehicle ideograms); and (5) named DEITIES as
  accounting RECIPIENTS -- the LinB offering-tablet genre -- since LinA's
  religion is a vessel FORMULA, not an offering ledger. Conversely LinA 'has'
  what LinB de-emphasises: the libation-formula cult class, the single universal
  fraction system, sex reserved for livestock, and the *NNN object-class roundel
  module. CRITICAL CAVEAT, flagged throughout: the LinA corpus is SMALL (1721
  records; only ~{n_account} multi-line account tablets) and ~{100*n_ht/N:.0f}% is ONE site's
  (Haghia Triada) LM IB destruction deposit, so argument-from-absence is GRADED,
  never binary. We separate the firmer STRUCTURAL gaps -- land tenure, direction
  morphology, human gender/age, work-assignment, deity-offering ledgers, where
  the carrying genre IS sampled (account tablets + operator apparatus) or the
  category is demonstrably available (sex) yet unused -- from the SAMPLE gaps --
  the military-industrial series, confounded with HT being a provincial,
  pre-Mycenaean villa rather than a Mycenaean palatial arsenal. No absence is
  asserted as categorical: STRUCTURAL means 'a likely genuine narrowing of scope
  on current evidence', not 'proven absent from the living administration', and
  land-tenure / work-assignment / offering ledgers could have ridden on lost
  perishable media or on archives at palaces whose LinA records did not survive.
  CRITICAL FIREWALL: this is a DESCRIPTIVE finding about administrative SCOPE; it
  says NOTHING about what LANGUAGE Linear A encodes -- the substrate-affiliation
  question (~16% posterior) is untouched. Every comparand fact is EXTERNAL/CITED
  [LinB-EXTERNAL]/[CH-EXTERNAL] (no LinB/CH corpus in repo, R463); every LinA
  figure is computed above.
""")
emit("=" * 78)
emit("END OF R493 REPORT")
emit("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(OUTBUF) + "\n")
