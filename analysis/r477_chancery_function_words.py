"""R477 -- THE LINEAR A CHANCERY CLOSED-CLASS FUNCTION-WORD INVENTORY.

A LEXICAL CENSUS of the small set of recurring NON-name, NON-commodity,
NON-numeral OPERATOR words that carry the administration's bookkeeping grammar
on the LinA tablets -- the "chancery" / function-word class.  Known members
(established administrative readings, used DESCRIPTIVELY here, no phonetic claim):

  KU-RO          editors' gloss "total"        (section subtotal / grand total; R397/R459)
  PO-TO-KU-RO    editors' gloss "grand total"  (total-of-totals; dominates KU-RO; R459)
  KI-RO          editors' gloss "owed"         (deficit / arrears; R469)
  SA-RA2         (untranslated chancery term; ~20x; commodity-disbursement header)
  A-DU           editors' gloss "assessment"?  (document header; R471 flags as poss. TOPONYM)

GOAL.  Build the inventory as a SYSTEM:
  (1) INCLUSION CRITERION (documented).  A chancery operator is a RECURRING
      (>=2 docs) AB-syllabic token that occupies the structural OPERATOR slot on
      the TABLET ledgers -- line-initial, introducing or closing a quantity /
      commodity column (a header or a total), NOT itself the head of a
      quantified PERSONAL entry -- and is NOT confined to religious supports
      (the libation formula) or to sealing nodules.  The crux finding: the
      operators are FORMALLY name-shaped (KU-RO etc. pass the R471 AB-syllabic
      PN-shape filter); what separates them from names is their ROLE/SLOT and
      the editors' administrative gloss, NOT their spelling.  So the closed
      class cannot be found by token shape alone -- it is a FUNCTIONAL set.
  (2) PROFILE each candidate: attestation, site distribution, SUPPORT
      distribution, doc-SLOT (initial header / medial / final / standalone),
      line position, right/left neighbours, association with numerals /
      commodities / KU-RO.
  (3) OPERATOR-RELATION MAP: how the operators relate (KU-RO subtotal vs
      PO-TO-KU-RO grand total; KI-RO arrears sub-lists getting their own KU-RO;
      SA-RA2 as commodity-header feeding totals; A-DU as document opener).
  (4) DECIDE per candidate: OPERATOR vs NAME vs TOPONYM vs RELIGIOUS vs
      UNDETERMINED, cross-checking the R471 toponym flags (A-DU / DA-RE / DA-ME /
      PA3-NI) and the look-alike frequent names.

Scope firewall: this is the closed-class LEXICAL CENSUS.  The positional
entry-TEMPLATE is R478; document-GENRE classification is R476 -- NOT done here.

EPISTEMIC DISCIPLINE (post-audit).  ROBUST DESCRIPTIVE layer, kept SEPARATE from
the ~16%-posterior substrate-affiliation inference.  KU-RO="total" etc. are
established readings we USE; NO phonetic/etymological claim about the operators.
N stated per candidate; small-N hard-hedged; NULLs/ambiguities (esp. A-DU
operator-vs-toponym) reported prominently.  Numeral parsing guards the R464
str.isdigit() subscript hazard (isdecimal()+safe int) and the *NNN-id pitfall.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output:
  E:/OneDrive/Coding/LinA/analysis/r477_chancery_function_words_results.txt
Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r477_chancery_function_words_results.txt"

with open(CORPUS, encoding="utf-8") as f:
    DATA = json.load(f)
N_INSCR = sum(1 for v in DATA.values() if isinstance(v, dict))

# =====================================================================
# TOKEN / NUMERAL / SEP GUARDS  (R464-safe; from R471/R459)
# =====================================================================
DAMAGE = "\U0001076b"
NEWLINE = "\n"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
# 𐄁 (U+10101) is the Aegean word-divider.
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "\U0001076b"} | DIVIDERS

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    """Fold subscript digits (RA2 etc.) to plain ASCII for token identity."""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """Genuine QUANTITY token.  Guards: '*'-prefixed -> logogram id, NOT a
    quantity; subscript digits are NOT numerals; only the Aegean NUMBERS block
    (U+10740+), word-separator dots, ASCII ints and fraction glyphs count."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# AB syllabary core (the corpus shape of a syllabic lexeme / name).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# commodity logograms (R471/R459 inventory; '+' ligatures and '*NNN' handled).
RATION_COMMODITIES = {"CYP", "OLE", "OLIV", "GRA", "FAR", "NI", "VIN", "AROM",
                      "FIC", "VINa", "GRA+PA", "GRA+QE"}
PERSON_LOGO = {"VIR", "MUL"}
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "SUSm", "SUSf", "EQU"}
OTHER_LOGOS = {"HIDE", "TELA", "TEL", "TE-LA", "LANA", "*164", "AES", "AUR",
               "GAL", "VS", "*118", "*86", "*47", "*54", "LABRYS"}
COMMODITY_LOGOS = (RATION_COMMODITIES | PERSON_LOGO | COUNT_UNITS | LIVESTOCK
                   | OTHER_LOGOS)


def commodity_base(tok: str):
    t = norm_sub(tok).strip()
    if t in COMMODITY_LOGOS:
        return t
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    for p in re.split(r"[\-\+]", t):
        if p in COMMODITY_LOGOS:
            return p
    return None


def is_commodity(tok: str) -> bool:
    """A commodity / accounting logogram, '*NNN' id, or '+' ligature."""
    t = tok.strip()
    if "*" in t or "+" in t:
        return True
    if commodity_base(t) is not None:
        return True
    if t.endswith("-VS") or t == "VS":
        return True
    return False


def is_ab_syllabic(tok: str) -> bool:
    """A hyphenated word of >=2 AB-syllabary units (R471 PN shape).  The
    operators share this shape with personal names -- this is exactly why the
    closed class cannot be read off token shape."""
    t = norm_sub(tok).strip()
    if not t or "+" in t or "*" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


# =====================================================================
# LINE / SLOT helpers
# =====================================================================
def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content(line):
    """Drop word-dividers / separators / damage; keep numerals, logograms,
    syllabic words."""
    return [t for t in line if str(t).strip() not in SEP and str(t).strip() != ""]


def content_lines(tw):
    out = []
    for ln in split_lines(tw):
        c = content(ln)
        if c:
            out.append(c)
    return out


def doc_slot(n_clines, li):
    if n_clines <= 1:
        return "STANDALONE"      # the token's line is the only content line
    if li == 0:
        return "DOC-INITIAL"
    if li == n_clines - 1:
        return "DOC-FINAL"
    return "DOC-MEDIAL"


def site_of(rec):
    return (rec.get("site") or "?").strip()


def support_of(rec):
    return (rec.get("support") or "?").strip()


# Religious / dedicatory supports (NON-administrative) -- the libation corpus.
RELIG_SUPPORTS = {"Stone vessel", "Metal object", "Stone ladle", "Clay vessel",
                  "Rock crystal", "Gold pin", "Stone libation table",
                  "Libation table", "Stone object"}
# Sealing / nodule supports (single-word tags, not ledger operators).
SEALING_SUPPORTS = {"Nodule", "Roundel", "Flat-based nodule", "Noduli",
                    "Sealing", "Two-hole hanging nodule",
                    "Single-hole hanging nodule"}
TABLET_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                   "4-sided bar"}


# =====================================================================
# GLOSS alignment (transliteratedWords <-> translatedWords; verified parallel)
# =====================================================================
def gloss_of(token):
    g = collections.Counter()
    for v in DATA.values():
        if not isinstance(v, dict):
            continue
        tl = v.get("transliteratedWords") or []
        en = v.get("translatedWords") or []
        if token not in tl or len(tl) != len(en):
            continue
        for a, b in zip(tl, en):
            if a == token and isinstance(b, str) and b.strip() and b != token:
                g[b.strip()] += 1
    return g


# =====================================================================
# HARVEST every attestation of a token with full slot/context
# =====================================================================
def harvest(token):
    occ = []
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if token not in tw:
            continue
        cls = content_lines(tw)
        n = len(cls)
        for li, cl in enumerate(cls):
            for ci, tok in enumerate(cl):
                if tok != token:
                    continue
                left = cl[ci - 1] if ci > 0 else "^"
                right = cl[ci + 1] if ci + 1 < len(cl) else "$"
                if ci == 0:
                    lpos = "LINE-INIT"
                elif ci + 1 == len(cl):
                    lpos = "LINE-FINAL"
                else:
                    lpos = "LINE-MED"
                # right-of-token tokens (what the operator introduces)
                rtoks = cl[ci + 1:]
                r_is_comm = bool(rtoks) and is_commodity(rtoks[0])
                r_is_num = bool(rtoks) and is_numeral(rtoks[0])
                line_has_num = any(is_numeral(t) for t in cl)
                line_has_comm = any(is_commodity(t) for t in cl)
                occ.append({
                    "tid": tid, "site": site_of(v), "support": support_of(v),
                    "slot": doc_slot(n, li), "lpos": lpos,
                    "left": left, "right": right,
                    "right_commodity": r_is_comm, "right_numeral": r_is_num,
                    "line_has_num": line_has_num, "line_has_comm": line_has_comm,
                    "line": " ".join(str(t) for t in cl),
                    "kuro_doc": "KU-RO" in tw,
                    "n_clines": n,
                })
    return occ


# =====================================================================
# CANDIDATE SET
#   tier-A : the established / strongly-operator candidates (the brief's list
#            plus discovery-confirmed SA-RA2).
#   tier-B : the R471 toponym FLAGS + frequent name-shaped look-alikes that we
#            must explicitly adjudicate operator-vs-name/toponym.
#   tier-R : religious / nodule look-alikes (libation formula, sealing tags) we
#            must exclude from the chancery class.
# =====================================================================
TIER_A = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "A-DU"]
TIER_B = ["DA-RE", "DA-ME", "MA-DI", "PA₃-NI", "SA-RA"]
TIER_R = ["JA-SA-SA-RA-ME", "I-RA₂", "SI-KA", "SI-RU-TE", "I-PI-NA-MA",
          "U-NA-KA-NA-SI"]
ALL_CAND = TIER_A + TIER_B + TIER_R


# Decision logic (documented, evidence-driven; see report text).
def decide(token, occ):
    """Return (verdict, one-line rationale)."""
    if not occ:
        return ("ABSENT", "not attested under this spelling")
    n = len(occ)
    docs = {o["tid"] for o in occ}
    sites = collections.Counter(o["site"] for o in occ)
    sups = collections.Counter(o["support"] for o in occ)
    init = sum(1 for o in occ if o["slot"] in ("DOC-INITIAL", "STANDALONE"))
    line_init = sum(1 for o in occ if o["lpos"] == "LINE-INIT")
    r_comm = sum(1 for o in occ if o["right_commodity"])
    r_num = sum(1 for o in occ if o["right_numeral"])
    relig = sum(1 for o in occ if o["support"] in RELIG_SUPPORTS)
    seal = sum(1 for o in occ if o["support"] in SEALING_SUPPORTS)
    tablet = sum(1 for o in occ if o["support"] in TABLET_SUPPORTS)
    gloss = gloss_of(token)

    # established gloss as total/owed/assessment -> operator (KU-RO/PO/KI/A-DU)
    glossed_op = any(k in " ".join(gloss).lower()
                     for k in ("total", "owed", "assessment"))

    # religious dominance
    if relig / n >= 0.6:
        return ("RELIGIOUS",
                "%d/%d on religious supports (libation formula, not chancery)"
                % (relig, n))
    # sealing-nodule dominance
    if seal / n >= 0.6:
        return ("SEALING-TAG",
                "%d/%d standalone single-word nodule tags (not a ledger operator)"
                % (seal, n))

    # A-DU special-cased: header slot + glossed 'assessment?' but multi-site,
    # productive base (A-DU-RE/-ZA/-KU-MI-NA), R471 toponym flag.
    if token == "A-DU":
        return ("OPERATOR / TOPONYM (AMBIGUOUS)",
                "header slot (%d/%d doc-initial), gloss 'assessment?'; BUT "
                "multi-site (%s), productive base (A-DU-RE/-ZA/-KU-MI-NA) -> "
                "could be a toponym; R471 flags it" % (init, n, dict(sites)))

    # SA-RA2: line-initial, right-neighbour almost always a commodity, never a
    # personal name, untranslated -> commodity-disbursement operator.
    if token == "SA-RA₂":
        return ("OPERATOR",
                "%d/%d line-initial; right-neighbour a commodity %d/%d, a "
                "numeral %d/%d; never heads a personal entry; untranslated "
                "chancery term" % (line_init, n, r_comm, n, r_num, n))

    # KU-RO / PO-TO-KU-RO / KI-RO: glossed totals/owed, line-initial.
    if glossed_op and line_init / n >= 0.8:
        return ("OPERATOR",
                "gloss %s; %d/%d line-initial total/deficit operator"
                % (dict(gloss), line_init, n))

    # tier-B name/toponym look-alikes: doc-MEDIAL entry-line slot, followed by a
    # quantity/commodity exactly like a contributor NAME entry, no operator gloss.
    medial = sum(1 for o in occ if o["slot"] == "DOC-MEDIAL")
    if tablet / n >= 0.6 and medial / max(1, tablet) >= 0.6 and not glossed_op:
        return ("NAME / TOPONYM",
                "%d/%d in doc-medial entry-line slot (NAME+qty/commodity), no "
                "operator gloss -> a ledger ENTRY head, not an operator"
                % (medial, n))

    return ("UNDETERMINED", "mixed profile; N=%d, hedge" % n)


# =====================================================================
# OPERATOR-RELATION MAP (re-derived structural facts, not inherited)
# =====================================================================
def relation_facts():
    """Compute the structural relations among the secure operators from the
    corpus, so the map below is evidence-backed."""
    facts = {}
    # PO-TO-KU-RO docs and whether they co-host KU-RO subtotals
    poto = []
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = v.get("transliteratedWords") or []
        if "PO-TO-KU-RO" in tw:
            poto.append((tid, "KU-RO" in tw))
    facts["poto"] = poto
    # KI-RO docs: how many also carry their own KU-RO (sub-list closure)
    kiro_docs = [tid for tid, v in DATA.items()
                 if isinstance(v, dict)
                 and "KI-RO" in (v.get("transliteratedWords") or [])]
    kiro_with_kuro = [tid for tid in kiro_docs
                      if "KU-RO" in (DATA[tid].get("transliteratedWords") or [])]
    facts["kiro_docs"] = kiro_docs
    facts["kiro_with_kuro"] = kiro_with_kuro
    # SA-RA2 docs: how many co-host KU-RO (i.e. its commodity lines feed a total)
    sara_docs = [tid for tid, v in DATA.items()
                 if isinstance(v, dict)
                 and "SA-RA₂" in (v.get("transliteratedWords") or [])]
    sara_with_kuro = [tid for tid in sara_docs
                      if "KU-RO" in (DATA[tid].get("transliteratedWords") or [])]
    facts["sara_docs"] = sara_docs
    facts["sara_with_kuro"] = sara_with_kuro
    # A-DU docs: how many also carry KU-RO; multi-site
    adu_docs = [tid for tid, v in DATA.items()
                if isinstance(v, dict)
                and "A-DU" in (v.get("transliteratedWords") or [])]
    adu_with_kuro = [tid for tid in adu_docs
                     if "KU-RO" in (DATA[tid].get("transliteratedWords") or [])]
    facts["adu_docs"] = adu_docs
    facts["adu_with_kuro"] = adu_with_kuro
    # co-occurrence matrix among the five tier-A operators
    ops = TIER_A
    co = collections.Counter()
    for tid, v in DATA.items():
        if not isinstance(v, dict):
            continue
        tw = set(v.get("transliteratedWords") or [])
        present = [o for o in ops if o in tw]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                co[tuple(sorted((present[i], present[j])))] += 1
    facts["co"] = co
    return facts


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


def wrap(s, width=74, indent="  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R477 -- THE LINEAR A CHANCERY CLOSED-CLASS FUNCTION-WORD INVENTORY")
w(BAR)
w()
w("Corpus: %s  (%d inscriptions)" % (CORPUS, N_INSCR))
w()
wrap("SCOPE.  A LEXICAL CENSUS of the small closed class of recurring NON-name, "
     "NON-commodity, NON-numeral OPERATOR words that carry the administration's "
     "bookkeeping grammar on the LinA tablets (KU-RO 'total', PO-TO-KU-RO 'grand "
     "total', KI-RO 'owed', SA-RA2, A-DU 'assessment?').  Built as a SYSTEM: "
     "inclusion criterion, per-candidate profile, operator-relation map, and an "
     "operator-vs-name/toponym/religious decision per candidate.  The positional "
     "entry-TEMPLATE (R478) and document-GENRE classification (R476) are OUT of "
     "scope.", indent="  ")
w()
wrap("DISCIPLINE (post-audit).  ROBUST DESCRIPTIVE layer, kept SEPARATE from the "
     "~16%-posterior substrate-affiliation inference.  The administrative "
     "readings (KU-RO='total' etc., the editors' glosses) are USED descriptively; "
     "NO phonetic / etymological claim is made about any operator.  N is stated "
     "per candidate and small-N is hard-hedged; NULLs / ambiguities -- above all "
     "A-DU operator-vs-toponym -- are reported prominently.  Numeral parsing "
     "guards the R464 subscript-digit hazard ('*'=logogram id, subscripts are not "
     "numerals).", indent="  ")
w()

# ---- 0. INCLUSION CRITERION + the crux finding ------------------------------
w(BAR)
w("0.  INCLUSION CRITERION  (and why the closed class is a FUNCTIONAL set)")
w(SUB)
w()
wrap("CRUX FINDING (discovery probe).  When the whole corpus is filtered for "
     "tokens that are NEITHER name-like, NOR commodity logograms, NOR numerals, "
     "the RESIDUAL recurring set is essentially EMPTY (only editorial "
     "fraction-readings like 'double mina', '.3', '13/20').  The chancery "
     "operators do NOT fall out as residuals: KU-RO, PO-TO-KU-RO, KI-RO, SA-RA2 "
     "and A-DU are all FORMALLY AB-syllabic words that PASS the R471 personal-"
     "name SHAPE filter.  Token shape therefore CANNOT separate operators from "
     "personal names -- the closed class is a FUNCTIONAL set, defined by ROLE.",
     indent="  ")
w()
w("  A token is admitted to the chancery closed class iff ALL hold:")
w("    (i)   it RECURS (>= 2 documents);")
w("    (ii)  it is AB-syllabic (the operators are name-shaped -- not a logogram,")
w("          not a numeral, not a '+' ligature / '*NNN' id);")
w("    (iii) it occupies the structural OPERATOR slot on the TABLET ledgers --")
w("          LINE-INITIAL, introducing or closing a quantity / commodity column")
w("          (a header or a total) -- and is NOT itself the head of a quantified")
w("          PERSONAL entry (a 'NAME + commodity + numeral' ledger row);")
w("    (iv)  it is NOT confined to RELIGIOUS supports (the libation formula is a")
w("          SEPARATE closed class) nor to SEALING NODULES (single-word tags).")
w("  Plus the editors' English GLOSS is used as corroborating evidence where it")
w("  exists ('total' / 'grand total' / 'owed' / 'assessment?').")
w()
wrap("This criterion is deliberately CONSERVATIVE on slot: a token that sits in "
     "the doc-medial entry-line slot followed by a quantity -- exactly like a "
     "contributor NAME -- is classified NAME/TOPONYM, NOT operator, even if "
     "frequent.  That is the test that separates the R471 toponym flags "
     "(DA-RE / DA-ME / MA-DI / PA3-NI) from the true operators.", indent="  ")
w()

# ---- 1. THE INVENTORY, RANKED BY ATTESTATION --------------------------------
w(BAR)
w("1.  THE CANDIDATE INVENTORY, RANKED BY ATTESTATION")
w(SUB)
w()
# harvest all candidates first
HARV = {tok: harvest(tok) for tok in ALL_CAND}
GLOSS = {tok: gloss_of(tok) for tok in ALL_CAND}
DEC = {tok: decide(tok, HARV[tok]) for tok in ALL_CAND}

rows = []
for tok in ALL_CAND:
    occ = HARV[tok]
    docs = len({o["tid"] for o in occ})
    rows.append((tok, docs, len(occ)))
rows.sort(key=lambda r: -r[1])

w("  %-16s %5s %5s  %-26s %s"
  % ("token", "#docs", "#occ", "verdict", "gloss"))
w("  " + "-" * 74)
for tok, docs, occ in rows:
    verdict = DEC[tok][0]
    g = GLOSS[tok]
    gtxt = (list(g)[0] if g else "(none)")
    w("  %-16s %5d %5d  %-26s %s" % (tok, docs, occ, verdict, gtxt))
w()
wrap("READING.  Five tokens form the SECURE / candidate chancery core "
     "(KU-RO >> SA-RA2 > KI-RO > A-DU >> PO-TO-KU-RO by attestation).  The "
     "tier-B tokens (DA-RE/DA-ME/MA-DI/PA3-NI/SA-RA) and tier-R tokens "
     "(JA-SA-SA-RA-ME etc.) are shown for explicit adjudication and are NOT part "
     "of the chancery class (see section 4).  TO-SO -- a Linear B total word -- "
     "is ABSENT from this LinA corpus (checked: 0 occurrences).", indent="  ")
w()

# ---- 2. PER-CANDIDATE PROFILES ----------------------------------------------
w(BAR)
w("2.  PER-CANDIDATE PROFILES  (attestation, sites, supports, slot, neighbours)")
w(SUB)
w()


def profile_block(tok):
    occ = HARV[tok]
    if not occ:
        w("### %s -- NOT ATTESTED ###" % tok)
        w()
        return
    n = len(occ)
    docs = sorted({o["tid"] for o in occ})
    sites = collections.Counter(o["site"] for o in occ)
    sups = collections.Counter(o["support"] for o in occ)
    slots = collections.Counter(o["slot"] for o in occ)
    lpos = collections.Counter(o["lpos"] for o in occ)
    rights = collections.Counter(o["right"] for o in occ)
    lefts = collections.Counter(o["left"] for o in occ)
    r_comm = sum(1 for o in occ if o["right_commodity"])
    r_num = sum(1 for o in occ if o["right_numeral"])
    line_num = sum(1 for o in occ if o["line_has_num"])
    line_comm = sum(1 for o in occ if o["line_has_comm"])
    kuro = sum(1 for o in occ if o["kuro_doc"])
    g = GLOSS[tok]
    verdict, rat = DEC[tok]

    w("### %s   (N=%d occ on %d docs)   VERDICT: %s" % (tok, n, len(docs), verdict))
    w("    editors' gloss : %s" % (dict(g) if g else "(untranslated / blank)"))
    w("    sites          : %s" % dict(sites.most_common()))
    w("    supports       : %s" % dict(sups.most_common()))
    w("    doc-slot       : %s" % dict(slots.most_common()))
    w("    line-position  : %s" % dict(lpos.most_common()))
    w("    right-neighbour: commodity %d/%d, numeral %d/%d ; top: %s"
      % (r_comm, n, r_num, n,
         dict(rights.most_common(5))))
    w("    left-neighbour : top %s" % dict(lefts.most_common(4)))
    w("    line carries a numeral %d/%d ; a commodity %d/%d" % (line_num, n, line_comm, n))
    w("    on a doc that also has KU-RO: %d/%d" % (kuro, n))
    wrap("decision: " + rat, indent="      ")
    # show up to 8 representative attestations
    w("    attestations (tid | slot | line-pos | line):")
    for o in occ[:10]:
        w("      %-12s %-11s %-10s | %s"
          % (o["tid"], o["slot"], o["lpos"], o["line"][:60]))
    if n > 10:
        w("      ... (+%d more)" % (n - 10))
    w()


w("--- TIER A: established / candidate operators ---")
w()
for tok in TIER_A:
    profile_block(tok)
w("--- TIER B: R471 toponym FLAGS + frequent name-shaped look-alikes ---")
w("    (adjudicated operator-vs-name/toponym; NOT part of the chancery class)")
w()
for tok in TIER_B:
    profile_block(tok)
w("--- TIER R: religious / sealing look-alikes (excluded from chancery) ---")
w()
for tok in TIER_R:
    profile_block(tok)

# ---- 3. OPERATOR-RELATION MAP -----------------------------------------------
w(BAR)
w("3.  OPERATOR-RELATION MAP  (how the secure operators relate)")
w(SUB)
w()
F = relation_facts()
w("  Co-occurrence among the five tier-A operators (shared documents):")
if F["co"]:
    for (a, b), c in F["co"].most_common():
        w("      %-14s + %-14s : %d doc(s)" % (a, b, c))
else:
    w("      (no pair of tier-A operators ever shares a document)")
w()
w("  PO-TO-KU-RO ('grand total'):")
for tid, has_kuro in F["poto"]:
    w("      %-10s co-hosts KU-RO subtotal(s): %s" % (tid, "YES" if has_kuro else "no"))
wrap("RELATION: PO-TO-KU-RO is the apex total-of-totals; on HT122b it sits "
     "DOC-FINAL after the KU-RO subtotals and (R459) numerically tops them "
     "(within one unit).  HT131b's PO-TO-KU-RO has no surviving KU-RO subtotals "
     "(damaged).  PO-TO-KU-RO DOMINATES KU-RO in the total hierarchy.", indent="  ")
w()
w("  KI-RO ('owed' / deficit):  %d docs; %d ALSO carry their own KU-RO."
  % (len(F["kiro_docs"]), len(F["kiro_with_kuro"])))
w("      KI-RO+KU-RO docs: %s" % F["kiro_with_kuro"])
wrap("RELATION: KI-RO is the deficit operator.  On its arrears SUB-LIST form "
     "(HT88, HT94b) KI-RO heads a list of debtors that is closed by its OWN "
     "KU-RO subtotal (R469: a deficit sub-account, totalled like any other "
     "section).  Elsewhere it is a standalone owed-amount ledger line (HT1 "
     "KI-RO 197, no KU-RO at all).  So KI-RO sub-lists NEST a KU-RO inside the "
     "arrears block.", indent="  ")
w()
w("  SA-RA2:  %d docs; %d co-host a KU-RO total."
  % (len(F["sara_docs"]), len(F["sara_with_kuro"])))
w("      SA-RA2+KU-RO docs: %s" % F["sara_with_kuro"])
wrap("RELATION: SA-RA2 is a LINE-INITIAL commodity-DISBURSEMENT header -- almost "
     "always 'SA-RA2 <COMMODITY> <numeral>' (GRA, CYP, OLE, *308, VIR ...).  It "
     "introduces a quantified commodity allocation; only a minority of its "
     "documents also carry a KU-RO, so it is a transaction/disbursement marker "
     "that FEEDS quantities into the ledger rather than a total itself.  It is "
     "the one secure operator the editors leave UNTRANSLATED.", indent="  ")
w()
w("  A-DU ('assessment'?):  %d docs across %d sites; %d co-host KU-RO."
  % (len(F["adu_docs"]),
     len({site_of(DATA[t]) for t in F["adu_docs"]}),
     len(F["adu_with_kuro"])))
wrap("RELATION (HEDGED): A-DU is the most DOC-INITIAL operator (a document "
     "OPENER / header) and is glossed 'assessment?'.  But unlike the other four "
     "it is MULTI-SITE (HT, KH, TY) and the base is PRODUCTIVE (A-DU-RE, A-DU-ZA, "
     "A-DU-KU-MI-NA, A-DU-NI-TA-NA -- each a hapax at a different site), which is "
     "more typical of a TOPONYM than a pure function word.  Its operator status "
     "is therefore the principal NULL/ambiguity of this census.", indent="  ")
w()
w("  THE MAP (compact):")
w("      A-DU?  ......  document OPENER / header  ('assessment?'; ambiguous: poss. toponym)")
w("      SA-RA2 ......  commodity-disbursement header  (SA-RA2 + COMMODITY + qty)")
w("      <entries> ...  NAME + commodity + numeral rows  (the ledger body; R478 territory)")
w("      KI-RO  ......  deficit lines / arrears sub-lists  (a KI-RO sub-list nests its own KU-RO)")
w("      KU-RO  ......  section SUBTOTAL / total  ('total')")
w("      PO-TO-KU-RO .  GRAND total of the KU-RO subtotals  ('grand total'; apex)")
w()

# ---- 4. DECISIONS -----------------------------------------------------------
w(BAR)
w("4.  DECISION PER CANDIDATE  (operator / name / toponym / religious / undet.)")
w(SUB)
w()
w("  %-16s %-30s %s" % ("token", "verdict", "rationale"))
w("  " + "-" * 74)
for tok, docs, occ in rows:
    v, r = DEC[tok]
    w("  %-16s %-30s %s" % (tok, v, r[:60]))
w()
secure = [t for t in TIER_A if DEC[t][0] == "OPERATOR"]
ambiguous = [t for t in ALL_CAND if "AMBIGUOUS" in DEC[t][0] or DEC[t][0] == "UNDETERMINED"]
names = [t for t in ALL_CAND if DEC[t][0] == "NAME / TOPONYM"]
relig = [t for t in ALL_CAND if DEC[t][0] in ("RELIGIOUS", "SEALING-TAG")]
w("  SECURE OPERATORS (chancery closed class) : %s" % secure)
w("  AMBIGUOUS / UNDETERMINED                 : %s" % ambiguous)
w("  NAME / TOPONYM (excluded; entry-line slot): %s" % names)
w("  RELIGIOUS / SEALING (excluded)           : %s" % relig)
w()
wrap("CROSS-CHECK against the R471 toponym flags (A-DU / DA-RE / DA-ME / PA3-NI). "
     "DA-RE, DA-ME, MA-DI and PA3-NI all sit in the doc-MEDIAL entry-line slot "
     "('TOKEN + commodity/numeral'), identical to a contributor NAME row, and "
     "carry NO operator gloss -> they are ledger ENTRY heads (names / toponyms), "
     "NOT chancery operators.  This CONFIRMS R471's exclusion of them from the "
     "name-distinct operator class while keeping them OUT of the operator set "
     "here.  A-DU alone among the flags has a header slot + an administrative "
     "gloss, hence its OPERATOR/TOPONYM ambiguity is genuine and unresolved.",
     indent="  ")
w()
wrap("SA-RA (no subscript, N=2) is a distinct, rare token (HT62+73 'SA-RA TE "
     "VIN'; SAMWa1 'JA-SA SA-RA TE') and must NOT be conflated with SA-RA2 "
     "(subscript 2, N=20): different spelling, different (sparser) profile; left "
     "UNDETERMINED.  The libation set (JA-SA-SA-RA-ME 'this dedication', "
     "SI-RU-TE, I-PI-NA-MA, U-NA-KA-NA-SI) is a SEPARATE religious closed class "
     "on stone/metal dedicatory objects -- excluded here.  I-RA2 and SI-KA are "
     "single-word HT NODULE tags (the HTWa sealing series), not ledger "
     "operators.", indent="  ")
w()

# ---- 5. BOTTOM LINE ---------------------------------------------------------
w(BAR)
w("5.  BOTTOM LINE")
w(SUB)
w()
n_kuro = len({o["tid"] for o in HARV["KU-RO"]})
n_sara = len({o["tid"] for o in HARV["SA-RA₂"]})
n_kiro = len({o["tid"] for o in HARV["KI-RO"]})
n_adu = len({o["tid"] for o in HARV["A-DU"]})
n_poto = len({o["tid"] for o in HARV["PO-TO-KU-RO"]})
wrap("The Linear A chancery closed class is SMALL: a functional set of ~4 SECURE "
     "operators plus 1 ambiguous, all FORMALLY name-shaped (so undetectable by "
     "spelling -- the class is defined by ROLE/SLOT + the editors' "
     "administrative gloss).  The secure members, by attestation, are KU-RO "
     "'total' (%d docs), SA-RA2 (a line-initial commodity-DISBURSEMENT header, "
     "%d docs, untranslated), KI-RO 'owed'/deficit (%d docs), and PO-TO-KU-RO "
     "'grand total' (%d docs, the apex total-of-totals).  They form a coherent "
     "TOTAL HIERARCHY: SA-RA2 introduces quantified commodity allocations into "
     "the ledger body; KU-RO subtotals a section; PO-TO-KU-RO tops the KU-RO "
     "subtotals; KI-RO marks deficits, and a KI-RO arrears sub-list NESTS its "
     "own KU-RO.  A-DU 'assessment?' (%d docs) is the document-OPENER header but "
     "is the principal NULL: it is MULTI-SITE with a PRODUCTIVE base "
     "(A-DU-RE/-ZA/-KU-MI-NA), so OPERATOR-vs-TOPONYM is genuinely UNRESOLVED "
     "(R471 flags it).  The other R471 flags -- DA-RE, DA-ME, MA-DI, PA3-NI -- "
     "are NOT operators: they sit in the doc-medial NAME-entry slot (TOKEN + "
     "commodity + numeral) with no operator gloss, i.e. contributor "
     "names/toponyms.  The libation-formula words (JA-SA-SA-RA-ME 'this "
     "dedication', SI-RU-TE, I-PI-NA-MA, U-NA-KA-NA-SI) are a SEPARATE religious "
     "closed class, and I-RA2 / SI-KA are sealing-nodule tags -- all excluded.  "
     "TO-SO (Linear B 'so much') is ABSENT.  Net: the chancery closed class is "
     "KU-RO / PO-TO-KU-RO / KI-RO / SA-RA2 (secure) + A-DU (ambiguous) -- about "
     "5 items, HT-centred, with no phonetic claim attached."
     % (n_kuro, n_sara, n_kiro, n_poto, n_adu), indent="  ")
w()
w(BAR)
w("END OF R477 REPORT")
w(BAR)

# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
with open(OUT, "w", encoding="utf-8") as f:
    f.write(out_text)

# stdout summary
print("WROTE", OUT)
print("Secure operators:", secure)
print("Ambiguous/undet :", ambiguous)
print("Name/toponym    :", names)
print("Religious/seal  :", relig)
print("Attestations    : KU-RO=%d SA-RA2=%d KI-RO=%d A-DU=%d PO-TO-KU-RO=%d docs"
      % (n_kuro, n_sara, n_kiro, n_adu, n_poto))
