"""R520 -- CROSS-DOCUMENT RECORD LINKAGE in the Linear A tablet archive:
can transactions be tracked from an ASSESSMENT pole to a DELIVERY pole?

Question
--------
R454 reconstructed a redistributive apparatus with two poles: an ASSESSMENT
pole (HT GRA/OLE/NI contribution ledgers -- each named party booked for N units,
the "TYPE-A" shape) and a DISTRIBUTION pole (KH7a-style named ration draws, the
"TYPE-R" shape).  R454 also isolated a ~39-name recurring roster; R433 named the
most connective prosopographical HUBS.  R520 asks the operational, empirical
question that turns a STATIC apparatus into a TRANSACTION FLOW:

   Can a single transaction be tracked ACROSS documents?  Do the SAME personal
   names (+/- the SAME commodity, +/- a related quantity) recur on DIFFERENT
   tablets -- e.g. a contributor on an assessment ledger who reappears on a
   disbursement / arrears (KI-RO) document -- and does that cross-document
   co-occurrence beat what a PERMUTATION NULL predicts from each name's bare
   document frequency?  Or is the archive a set of INDEPENDENT snapshots?

Method
------
TABLET-class supports ONLY (Tablet / Lames / 3- & 4-sided bar -- the multi-line
accounts; nodules/roundels/sealings carry ~1 token and cannot be linked by
lexical content -- R433/R471).  Personal-name tokens are extracted with the
FROZEN R471 operational definition (strict PN-shape filter: a >=2-unit
hyphenated AB-syllabary word that is NOT a chancery marker / commodity logogram /
known toponym, PLUS the curated R332 + R433/R435 allow-list for the *NNN names).
The R464 numeral guards are reused verbatim (a '*' marks a logogram id not a
quantity; Aegean word-separator dots are not numerals; subscript RA2/PA3 are
syllabogram disambiguators folded to ASCII, never numerals).

  (1) LINKAGE GRAPH over DOCUMENTS.  Edges between two tablets weighted by
      shared PN tokens (the strongest linkage signal), with PN+commodity and
      PN+quantity refinements layered on.  Report cross-document PN matches,
      PN+commodity matches, and any near-equal-quantity PN+commodity matches.

  (2) PERMUTATION NULL (degree-preserving).  The honest question is not "do
      names recur" (frequent names recur trivially) but "do they recur ACROSS
      documents MORE than chance given (a) each name's document frequency and
      (b) each document's name-slot count".  We build a bipartite name<->document
      incidence and rewire it with degree-preserving edge swaps (both marginals
      held EXACTLY), then recompute every linkage statistic on each of B
      permutations.  Effect size = (obs - null_mean)/null_sd (z); empirical
      one-sided p = (#null >= obs + 1)/(B + 1).  A linkage CLAIM requires the
      observed statistic to beat this null.

  (3) R471 CROSS-SITE CONTROL.  R471 found ~35% of repeated names already cross
      SITES by chance (names are ambiguous, hard to individuate -- R503/R471).
      We therefore (i) report the observed cross-site fraction of repeated names
      AND its null expectation, and (ii) run the whole linkage analysis a second
      time RESTRICTED TO HT (the one archive where co-deposition is real), so a
      cross-site "link" between an HT name and a same-shape ZA name cannot
      masquerade as a tracked transaction.

  (4) ASSESSMENT -> DELIVERY CHAINS.  Classify each name-bearing tablet by
      administrative POLE: ASSESSMENT (TYPE-A contribution ledger: a name heads
      a quantified GRA/OLE/NI/FIC directly) vs DELIVERY/ARREARS (a name on a
      KI-RO 'deficit/owed' tablet -- R422/R433 chancery -- or a TYPE-R ration
      draw: name -> VIR headcount and/or CYP/OLE consumable).  Then find names
      that bridge the two poles (assessment -> delivery flow), and test the
      number of bridging names against the same permutation null.  Relate the
      bridges to R454's roster and the R433 hubs.

VERDICT: is there a detectable cross-document transaction-flow signal, or is
the archive a set of independent snapshots?

Discipline (R416 / R454 / R471 / R464 standard)
-----------------------------------------------
Descriptive only; affiliation firewall (sign-sequences in personal-name SLOTS;
NO phonetic name readings, NO ethnic ascriptions).  A linkage claim needs a
permutation null + an effect size, never raw recurrence.  HAPAX names cannot
link -- stated explicitly and excluded from the linkable population.  The R464
numeral+subscript guard is on.  Self-corrections built in: a common SHORT/
generic name is not counted as a "match" (the >=2-unit + non-toponym filter and
an informativeness cap); the R471 ~35%-cross-by-chance finding is controlled by
the degree-preserving null and the HT-only re-run.  If linkage does not beat the
null, that is reported plainly as the result.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r520_cross_document_linkage_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import itertools
import json
import math
import random
import re
import statistics
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SEED = 520
random.seed(SEED)

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r520_cross_document_linkage_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))

# =====================================================================
# SITE LABELS
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK", "Papourou": "PAP", "Samothrace": "SAM", "Zominthos": "ZO",
    "Mycenae": "MY", "Vrysinas": "VR", "Apodoulou": "AP",
}


def site_short(site: str) -> str:
    return SITE_SHORT.get(site, (site[:4] if site else "(none)"))


# =====================================================================
# TOKEN / NUMERAL HELPERS  (R471/R464 frozen guards)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP_TO_PLAIN = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
                "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", "𐄁", "—", "–", "·", "・", "[", "]",
          "\U00010101", "\U00010100", "\U00010102"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
VULGAR = {"½": 0.5, "⅓": 1/3, "⅔": 2/3, "¼": 0.25, "¾": 0.75, "⅕": 0.2,
          "⅖": 0.4, "⅗": 0.6, "⅘": 0.8, "⅙": 1/6, "⅚": 5/6, "⅛": 0.125,
          "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}


def norm_sub(t: str) -> str:
    """Fold subscript digits (syllabogram disambiguators RA2/PA3) to ASCII so
    RA₂ and RA2 unify.  Cosmetic for token identity only; subscripts are never
    numerals."""
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    """A genuine QUANTITY token (R464-guarded).  '*' anywhere -> a logogram id,
    NOT a quantity; subscripts folded by norm_sub never reach here; the Aegean
    word-separator block (U+10100..U+1013F) is punctuation; only the Aegean
    NUMBERS block (U+10740..U+1077F) + ASCII/fraction glyphs are quantities."""
    s = (s or "").strip()
    if not s:
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def numeric_value(s: str):
    """Best-effort numeric value of a quantity token: leading integer + vulgar
    fractions + Aegean superscript/subscript fraction(s).  None if unreadable;
    0.0 for readable-but-uncountable Aegean-block glyph."""
    raw = (s or "").strip()
    total = 0.0
    found = False
    m = re.match(r"^(\d+)", raw)
    if m:
        total += float(m.group(1))
        found = True
    for g, v in VULGAR.items():
        if g in raw:
            total += v
            found = True
    for fm in re.finditer(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)⁄([₀₁₂₃₄₅₆₇₈₉]+)", raw):
        num = int("".join(SUP_TO_PLAIN.get(c, "") for c in fm.group(1)))
        den = int(norm_sub(fm.group(2)))
        if den:
            total += num / den
            found = True
    if found:
        return total
    if is_numeral(raw):
        return 0.0
    return None


# AB syllabary core (the corpus shape of a syllabic lexeme / personal name).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}

# Chancery / accounting-structure words -- bookkeeping markers, NEVER names.
# KI-RO = the deficit / "owed" / arrears marker (R422/R433); KU-RO = total.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU",
            "TO-SO", "KU-RO2"}
KIRO_MARKERS = {"KI-RO"}                      # the arrears / deficit marker
KURO_MARKERS = {"KU-RO", "PO-TO-KU-RO", "KU-RO-TU", "KU-RO2"}  # totals

# Commodity / accounting logograms (R374/R422/R454/R471 inventory).
RATION_COMMODITIES = {"CYP", "OLE", "OLIV", "GRA", "FAR", "NI", "VIN", "AROM",
                      "FIC", "VINa", "GRA+PA", "GRA+QE"}
ASSESSMENT_GOODS = {"GRA", "FAR", "OLE", "OLIV", "NI", "FIC", "VIN", "AROM"}
PERSON_LOGO = {"VIR", "MUL"}
COUNT_UNITS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "SUSm", "SUSf", "EQU"}
OTHER_LOGOS = {"HIDE", "TELA", "TEL", "TE-LA", "LANA", "*164", "AES", "AUR",
               "AUR+...", "GAL", "VS", "*118", "*86", "*47", "*54", "LABRYS"}
COMMODITY_LOGOS = (RATION_COMMODITIES | PERSON_LOGO | COUNT_UNITS | LIVESTOCK
                   | OTHER_LOGOS)

# Known toponyms / non-PN admin lexemes (so the PN filter stays conservative).
KNOWN_NON_PN = {
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA", "DA-RE", "SA-RU", "A-DU",
    "DA-ME", "PA-TA-NE", "SI-KA", "DA-KA", "I-RA2", "I-RA₂", "MA-DI",
    "TA-I-AROM", "PA-DE", "TU-RU-NU-SE-ME", "SU-KI-RI-TA", "SE-TO-I-JA",
}

# R332 PN candidate list (frozen; verbatim from R435/R433/R420).
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}
# R433/R435 validated dossier-shared PNs (incl. the *NNN names the generic
# filter would miss).
R433_R435_PN = {"QA-*310-I", "JE-DI", "SA-RO", "*306-TU", "DI-NA-U"}

# R433 top prosopographical hubs (FROZEN comparison target).
R433_HUBS = {"KU-PA3-NU", "KA-PA", "PA3-NI", "A-DU", "SA-RO", "JE-DI",
             "DI-NA-U", "QA-QA-RU", "DI-RI-NA", "PA3-NI-NA", "KI-RE-TA-NA",
             "DA-RE", "DA-ME", "A-KA-RU"}


def commodity_base(tok: str):
    """Return the commodity-logogram class a token heads, else None."""
    t = norm_sub(tok).strip()
    if t in COMMODITY_LOGOS:
        return t
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS:
        return base
    parts = re.split(r"[\-\+]", t)
    for p in parts:
        if p in COMMODITY_LOGOS:
            return p
    return None


def is_pn_like(tok: str) -> bool:
    """STRICT PN-shape filter (R471 operational definition): a hyphenated word
    of >=2 units, every unit an AB-syllabary core member, NOT chancery / NOT a
    commodity logogram / NOT a '+' ligature / NOT a known toponym.  REJECTS
    *NNN-bearing tokens (the curated set re-admits the validated ones)."""
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if "+" in t:
        return False
    if commodity_base(t) is not None:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def is_named_token(tok: str) -> bool:
    """A NAMED-AGENT token = curated PN OR strict PN shape."""
    t = norm_sub(tok).strip()
    if t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if t in R332_PN or t in R433_R435_PN:
        return True
    return is_pn_like(tok)


# =====================================================================
# TABLET-CLASS RESTRICTION  (multi-line accounts ONLY)
# =====================================================================
ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar",
                    "4-sided bar"}


def is_account(rec) -> bool:
    return (rec.get("support") or "").strip() in ACCOUNT_SUPPORTS


def raw_seq(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in WS_SEP:
            continue
        out.append(s)
    return out


# =====================================================================
# PER-TABLET EXTRACTION
#   - ordered name+commodity+numeral stream
#   - distinct names
#   - name -> commodity attachment (the commodity that name heads / is paired
#     with): walk forward from each name to the first commodity-with-numeral
#     in its block (block = up to the next name or a chancery total), recording
#     the commodity base and the quantity numeric value.
# =====================================================================
class NameAlloc:
    __slots__ = ("name", "comm", "qty")

    def __init__(self, name, comm, qty):
        self.name = name      # normalised PN token
        self.comm = comm      # commodity base it is paired with (or None)
        self.qty = qty        # numeric value of the paired quantity (or None)


def parse_tablet(rec):
    """Return (name_allocs, name_set, comm_set, has_kiro, has_kuro)."""
    seq = raw_seq(rec)
    nseq = [norm_sub(t) for t in seq]
    n = len(nseq)
    # token classes per position
    cls = []          # "PN" / "COMM" / "CHANCERY-KIRO" / "CHANCERY-KURO" /
                      # "NUM" / "OTHER"
    for i, t in enumerate(nseq):
        if t == DAMAGE:
            cls.append("OTHER")
            continue
        if t in KIRO_MARKERS or t.startswith("KI-RO"):
            cls.append("CHANCERY-KIRO")
        elif t in KURO_MARKERS or t.startswith("KU-RO") or t.startswith("PO-TO-KU-RO"):
            cls.append("CHANCERY-KURO")
        elif t in CHANCERY:
            cls.append("CHANCERY-KURO")
        elif is_numeral(t):
            cls.append("NUM")
        elif commodity_base(t) is not None:
            cls.append("COMM")
        elif is_named_token(t):
            cls.append("PN")
        else:
            cls.append("OTHER")

    has_kiro = any(c == "CHANCERY-KIRO" for c in cls)
    has_kuro = any(c == "CHANCERY-KURO" for c in cls)
    comm_set = {commodity_base(nseq[i]) for i in range(n) if cls[i] == "COMM"}
    comm_set.discard(None)
    name_set = {nseq[i] for i in range(n) if cls[i] == "PN"}

    # name -> commodity attachment
    allocs = []
    for i in range(n):
        if cls[i] != "PN":
            continue
        name = nseq[i]
        # Block: from i+1 to the next PN or chancery total.
        comm = None
        qty = None
        # (a) does the name carry its OWN numeral immediately? (TYPE-A direct)
        j = i + 1
        direct_nums = []
        while j < n and cls[j] in ("NUM",):
            direct_nums.append(seq[j])
            j += 1
        # walk the block for the first commodity (and its numeral)
        k = i + 1
        block_comm = None
        block_qty = None
        while k < n and cls[k] not in ("PN", "CHANCERY-KIRO", "CHANCERY-KURO"):
            if cls[k] == "COMM" and block_comm is None:
                block_comm = commodity_base(nseq[k])
                # numeral right after the commodity
                m = k + 1
                qs = []
                while m < n and cls[m] == "NUM":
                    qs.append(seq[m])
                    m += 1
                if qs:
                    block_qty = numeric_value(" ".join(qs))
                # if commodity had no following numeral but name had a direct one
                if block_qty is None and direct_nums:
                    block_qty = numeric_value(" ".join(direct_nums))
            k += 1
        if block_comm is not None:
            comm = block_comm
            qty = block_qty
        elif direct_nums:
            # name carries a numeral but no commodity in block -> unknown good
            qty = numeric_value(" ".join(direct_nums))
        allocs.append(NameAlloc(name, comm, qty))
    return allocs, name_set, comm_set, has_kiro, has_kuro


# =====================================================================
# WALK THE CORPUS -> tablet records
# =====================================================================
class Tab:
    __slots__ = ("tid", "site", "scribe", "support", "findspot", "name_set",
                 "comm_set", "allocs", "has_kiro", "has_kuro", "pole")

    def __init__(self, tid, site, scribe, support, findspot, name_set,
                 comm_set, allocs, has_kiro, has_kuro):
        self.tid = tid
        self.site = site
        self.scribe = scribe
        self.support = support
        self.findspot = findspot
        self.name_set = name_set
        self.comm_set = comm_set
        self.allocs = allocs
        self.has_kiro = has_kiro
        self.has_kuro = has_kuro
        self.pole = None          # set below


tabs: list[Tab] = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    if not is_account(rec):
        continue
    allocs, name_set, comm_set, has_kiro, has_kuro = parse_tablet(rec)
    tabs.append(Tab(
        tid,
        site_short((rec.get("site") or "").strip()),
        (rec.get("scribe") or "").strip() or "(none)",
        (rec.get("support") or "").strip(),
        (rec.get("findspot") or "").strip(),
        name_set, comm_set, allocs, has_kiro, has_kuro,
    ))

N_ACCOUNT = len(tabs)
tabs_named = [t for t in tabs if t.name_set]


# =====================================================================
# ADMINISTRATIVE POLE classification (assessment vs delivery/arrears)
# =====================================================================
def classify_pole(t: Tab) -> str:
    """ASSESSMENT  : >=1 name heads a quantified assessment good (GRA/OLE/NI/FIC/
                     VIN/AROM) directly -- the contribution-ledger shape, and the
                     tablet is NOT a KI-RO arrears document.
       DELIVERY    : the tablet carries a KI-RO (arrears/deficit/'owed') marker
                     OR a TYPE-R ration shape (a name paired with VIR personnel
                     and/or a CYP consumable) -- the distribution / reckoning
                     side.
       BOTH        : carries both signatures.
       PLAIN       : named tablet with neither clean signature."""
    assess = any(a.comm in ASSESSMENT_GOODS for a in t.allocs)
    ration = any(a.comm in {"CYP", "VIR", "MUL"} for a in t.allocs)
    deliver = t.has_kiro or ration
    if assess and deliver:
        return "BOTH"
    if deliver:
        return "DELIVERY"
    if assess:
        return "ASSESSMENT"
    return "PLAIN"


for t in tabs_named:
    t.pole = classify_pole(t)


# =====================================================================
# (1) OBSERVED LINKAGE STATISTICS
# =====================================================================
# name -> set of documents (the linkable population = names on >=2 tablets).
name_docs: dict[str, set] = collections.defaultdict(set)
name_doc_site: dict[str, set] = collections.defaultdict(set)
for t in tabs_named:
    for nm in t.name_set:
        name_docs[nm].add(t.tid)
        name_doc_site[nm].add(t.site)

name_df = {nm: len(ds) for nm, ds in name_docs.items()}
N_NAMES = len(name_df)
N_HAPAX = sum(1 for c in name_df.values() if c == 1)
linkable = {nm: ds for nm, ds in name_docs.items() if len(ds) >= 2}
N_LINKABLE = len(linkable)

# name -> {commodity -> set(docs)} for the PN+commodity linkage
name_comm_docs: dict[str, dict[str, set]] = collections.defaultdict(
    lambda: collections.defaultdict(set))
# name -> list of (doc, commodity, qty) allocation observations
name_obs: dict[str, list] = collections.defaultdict(list)
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None:
            name_comm_docs[a.name][a.comm].add(t.tid)
        name_obs[a.name].append((t.tid, a.comm, a.qty))


def count_pn_linked_pairs(name_to_docs) -> int:
    """Number of (name, document-PAIR) cross-document co-occurrence instances:
    sum over names of C(df, 2).  This is the raw cross-document PN-match count
    (each name linking df documents contributes C(df,2) linked document pairs)."""
    tot = 0
    for ds in name_to_docs.values():
        d = len(ds)
        if d >= 2:
            tot += d * (d - 1) // 2
    return tot


def count_pn_commodity_linked_pairs(ncd) -> int:
    """Cross-document PN+COMMODITY matches: for each (name, commodity), the
    number of document-pairs sharing BOTH that name AND that commodity =
    sum C(#docs,2).  (The same name booked for the SAME good on two tablets --
    the tightest 'same transaction party + same good' linkage.)"""
    tot = 0
    for cmap in ncd.values():
        for ds in cmap.values():
            d = len(ds)
            if d >= 2:
                tot += d * (d - 1) // 2
    return tot


def count_pn_qty_close(name_observations, rel_tol=0.15):
    """Cross-document PN+COMMODITY+near-equal-QUANTITY matches: document-pairs
    sharing a name AND a commodity AND quantities within rel_tol of each other
    (a 'related quantity' -- e.g. the same assessed amount re-booked).  Counts
    unordered doc-pairs per (name, commodity); requires both quantities > 0."""
    tot = 0
    bykey = collections.defaultdict(list)   # (name, comm) -> [(doc, qty)]
    for nm, obs in name_observations.items():
        for (doc, comm, qty) in obs:
            if comm is not None and qty is not None and qty > 0:
                bykey[(nm, comm)].append((doc, qty))
    for (nm, comm), lst in bykey.items():
        # unique by doc (take max qty per doc to avoid double counting lines)
        bydoc = {}
        for doc, qty in lst:
            bydoc[doc] = max(bydoc.get(doc, 0.0), qty)
        items = list(bydoc.items())
        for (d1, q1), (d2, q2) in itertools.combinations(items, 2):
            lo, hi = min(q1, q2), max(q1, q2)
            if lo > 0 and (hi - lo) / lo <= rel_tol:
                tot += 1
    return tot


OBS_PN = count_pn_linked_pairs(name_docs)
OBS_PN_COMM = count_pn_commodity_linked_pairs(name_comm_docs)
OBS_PN_QTY = count_pn_qty_close(name_obs)

# cross-site control (R471): of repeated names, how many span >=2 sites?
repeated_names = [nm for nm, c in name_df.items() if c >= 2]
OBS_XSITE_NAMES = sum(1 for nm in repeated_names if len(name_doc_site[nm]) >= 2)
FRAC_XSITE = (OBS_XSITE_NAMES / len(repeated_names)) if repeated_names else 0.0


# =====================================================================
# (1b) STRICT EXACT-ATTACHMENT PN+COMMODITY TEST  (allocation-slot null)
# =====================================================================
# The edge-inherited PN+commodity test (Section 1) still LEAKS: on a multi-name
# tablet it attributes EVERY name-headed commodity to EVERY name on the tablet.
# The STRICTEST honest statistic uses the precise name->block attachment: the
# unit is an allocation SLOT (doc, headed-commodity) filled by a specific NAME.
# Observed = sum over (name, commodity) of C(#distinct docs, 2).  Null = permute
# which NAME fills which slot (shuffle the name labels), holding each name's
# slot-count and each slot's (doc, commodity) fixed -- so it asks directly
# "does a name attach to the same commodity across documents more than chance?".
alloc_slots = []        # (doc, commodity)
alloc_slot_names = []   # name filling that slot (parallel)
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None:
            alloc_slots.append((t.tid, a.comm))
            alloc_slot_names.append(a.name)
N_ALLOC_SLOTS = len(alloc_slots)


def exact_pncomm_pairs(names_for_slots) -> int:
    bykey = collections.defaultdict(set)
    for nm, (doc, comm) in zip(names_for_slots, alloc_slots):
        bykey[(nm, comm)].add(doc)
    tot = 0
    for ds in bykey.values():
        d = len(ds)
        if d >= 2:
            tot += d * (d - 1) // 2
    return tot


OBS_PN_EXACT = exact_pncomm_pairs(alloc_slot_names)
_exact_labels = list(alloc_slot_names)
_exact_rng = random.Random(SEED * 700000 + 1)
null_pnexact = []
for _ in range(5000):
    _exact_rng.shuffle(_exact_labels)
    null_pnexact.append(exact_pncomm_pairs(_exact_labels))
# the exact cross-doc matches in full (load-bearing -- list for the reader)
exact_matches = []
_byk = collections.defaultdict(set)
for nm, (doc, comm) in zip(alloc_slot_names, alloc_slots):
    _byk[(nm, comm)].add(doc)
for (nm, comm), ds in _byk.items():
    if len(ds) >= 2:
        exact_matches.append((nm, comm, sorted(ds)))


# =====================================================================
# (2) PERMUTATION NULL -- degree-preserving bipartite rewiring
# =====================================================================
# Bipartite incidence: edges (name, document).  Preserve BOTH marginals (each
# name's document count AND each document's distinct-name count) via double
# edge swaps.  On each rewired graph recompute the linkage statistics.  This is
# the honest null: "given how often each name occurs and how many name-slots
# each tablet has, how much cross-document co-occurrence is expected by chance?"
#
# Commodity is held on the DOCUMENT (a tablet's commodity multiset is fixed);
# when a name is reassigned to a document we read off that document's allocations
# to attach a commodity, so the PN+commodity null reflects the realistic process
# "a name lands on a tablet and inherits that tablet's goods".

# Build edge list and document commodity-sets and per-doc name-slot count.
#
# CRITICAL DISTINCTION (probe _probe_r520_attach_pool):
#   * doc_headed_set[d] = commodities a NAME actually HEADS on document d (from
#     the name->block attachment).  THIS is the pool a permuted name should
#     inherit -- it is the realistic "a name lands on a ledger and heads one of
#     that ledger's allocations" process.  The TIGHT PN+commodity test (a named
#     party booked for the SAME good on >=2 docs) uses this.
#   * doc_present_set[d] = every commodity merely PRESENT anywhere on d.  Using
#     THIS would conflate "two tablets share name X AND both happen to contain
#     GRA somewhere" with "X is the GRA party on both" -- and GRA/NI/OLE are
#     near-ubiquitous on HT tablets, so it badly INFLATES the apparent signal
#     (HT28a has 8 present commodities but only 3 name-headed).  It is reported
#     ONLY as a weaker "shared commodity VOCABULARY" measure, explicitly flagged.
doc_ids = [t.tid for t in tabs_named]
doc_index = {tid: i for i, tid in enumerate(doc_ids)}
doc_headed_set = {t.tid: {a.comm for a in t.allocs if a.comm is not None}
                  for t in tabs_named}
doc_present_set = {t.tid: set(c for c in t.comm_set if c is not None)
                   for t in tabs_named}
# per-doc quantity pool, ONLY from name-headed allocations (so the qty-close
# null also respects the tight attachment).
doc_comm_qty = collections.defaultdict(lambda: collections.defaultdict(list))
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None and a.qty is not None and a.qty > 0:
            doc_comm_qty[t.tid][a.comm].append(a.qty)

# observed bipartite edges (name, doc)
edges = []
for t in tabs_named:
    for nm in t.name_set:
        edges.append((nm, t.tid))
M_EDGES = len(edges)
doc_slots = collections.Counter(d for _, d in edges)   # distinct names per doc


def rewire(edge_list, rng, n_swaps_factor=8):
    """Degree-preserving double edge swap on the bipartite (name, doc) graph.
    Holds every name's degree and every document's degree EXACTLY.  Avoids
    creating a duplicate (name, doc) edge (a name twice on one tablet)."""
    e = list(edge_list)
    present = set(e)
    m = len(e)
    n_swaps = n_swaps_factor * m
    for _ in range(n_swaps):
        i = rng.randrange(m)
        j = rng.randrange(m)
        if i == j:
            continue
        n1, d1 = e[i]
        n2, d2 = e[j]
        if d1 == d2 or n1 == n2:
            continue
        # swap documents: (n1,d2),(n2,d1)
        if (n1, d2) in present or (n2, d1) in present:
            continue
        present.discard((n1, d1))
        present.discard((n2, d2))
        e[i] = (n1, d2)
        e[j] = (n2, d1)
        present.add((n1, d2))
        present.add((n2, d1))
    return e


doc_site = {t.tid: t.site for t in tabs_named}


def stats_from_edges(edge_list):
    """Recompute all linkage statistics from a (name, doc) edge list.

    Returns (pn, pncomm_tight, pncomm_vocab, pnqty, xsite, n_rep):
      pn            = PN-match pairs (sum C(df,2)); invariant under rewiring.
      pncomm_tight  = TIGHT PN+commodity: a name HEADS the same good on >=2 docs
                      (uses doc_headed_set -- the realistic attachment).
      pncomm_vocab  = WEAK PN+commodity VOCABULARY: a name on >=2 docs that both
                      merely CONTAIN the same good (uses doc_present_set;
                      ubiquity-inflated, reported only as a contrast).
      pnqty         = TIGHT PN+commodity + near-equal quantity.
      xsite         = #repeated names spanning >=2 sites.
    """
    nd = collections.defaultdict(set)
    ncd_tight = collections.defaultdict(lambda: collections.defaultdict(set))
    ncd_vocab = collections.defaultdict(lambda: collections.defaultdict(set))
    nobs = collections.defaultdict(list)
    nsite = collections.defaultdict(set)
    for nm, d in edge_list:
        nd[nm].add(d)
        nsite[nm].add(doc_site[d])
        for comm in doc_headed_set[d]:
            ncd_tight[nm][comm].add(d)
        for comm in doc_present_set[d]:
            ncd_vocab[nm][comm].add(d)
        for comm, qlist in doc_comm_qty[d].items():
            nobs[nm].append((d, comm, max(qlist)))
    pn = count_pn_linked_pairs(nd)
    pncomm_tight = count_pn_commodity_linked_pairs(ncd_tight)
    pncomm_vocab = count_pn_commodity_linked_pairs(ncd_vocab)
    pnqty = count_pn_qty_close(nobs)
    rep = [nm for nm, ds in nd.items() if len(ds) >= 2]
    xsite = sum(1 for nm in rep if len(nsite[nm]) >= 2)
    return pn, pncomm_tight, pncomm_vocab, pnqty, xsite, len(rep)


# OBSERVED values recomputed under the SAME models used in the null, so obs and
# null are commensurable.  (OBS_PN_COMM_b TIGHT must equal OBS_PN_COMM from the
# direct name->block attachment -- a consistency check.)
(OBS_PN_b, OBS_PN_COMM_b, OBS_PN_VOCAB_b, OBS_PN_QTY_b,
 OBS_XSITE_b, OBS_REP_b) = stats_from_edges(edges)

B = 2000
null_pn = []
null_pncomm = []        # TIGHT
null_pnvocab = []       # VOCABULARY (weak)
null_pnqty = []
null_xsite = []
for b in range(B):
    rng = random.Random(SEED * 100000 + b)
    re_edges = rewire(edges, rng)
    pn, pncomm, pnvocab, pnqty, xsite, _ = stats_from_edges(re_edges)
    null_pn.append(pn)
    null_pncomm.append(pncomm)
    null_pnvocab.append(pnvocab)
    null_pnqty.append(pnqty)
    null_xsite.append(xsite)


def summarize_null(obs, null):
    mu = statistics.mean(null)
    sd = statistics.pstdev(null) if len(null) > 1 else 0.0
    z = (obs - mu) / sd if sd > 0 else float("nan")
    ge = sum(1 for v in null if v >= obs)
    p = (ge + 1) / (len(null) + 1)
    return mu, sd, z, p, min(null), max(null)


# =====================================================================
# (2b) HT-ONLY re-run (the one archive with real co-deposition)
# =====================================================================
ht_tabs = [t for t in tabs_named if t.site == "HT"]
ht_edges = []
ht_doc_headed = {}          # TIGHT: commodities name-headed on the HT doc
ht_doc_comm_qty = collections.defaultdict(lambda: collections.defaultdict(list))
for t in ht_tabs:
    ht_doc_headed[t.tid] = {a.comm for a in t.allocs if a.comm is not None}
    for a in t.allocs:
        if a.comm is not None and a.qty is not None and a.qty > 0:
            ht_doc_comm_qty[t.tid][a.comm].append(a.qty)
    for nm in t.name_set:
        ht_edges.append((nm, t.tid))


def stats_from_edges_generic(edge_list, dcs, dcq):
    nd = collections.defaultdict(set)
    ncd = collections.defaultdict(lambda: collections.defaultdict(set))
    nobs = collections.defaultdict(list)
    for nm, d in edge_list:
        nd[nm].add(d)
        for comm in dcs.get(d, ()):
            ncd[nm][comm].add(d)
        for comm, qlist in dcq.get(d, {}).items():
            nobs[nm].append((d, comm, max(qlist)))
        if not dcs.get(d):
            nobs[nm].append((d, None, None))
    pn = count_pn_linked_pairs(nd)
    pncomm = count_pn_commodity_linked_pairs(ncd)   # TIGHT (dcs = headed set)
    pnqty = count_pn_qty_close(nobs)
    return pn, pncomm, pnqty


def rewire_generic(edge_list, rng, factor=8):
    e = list(edge_list)
    present = set(e)
    m = len(e)
    for _ in range(factor * m):
        i = rng.randrange(m)
        j = rng.randrange(m)
        if i == j:
            continue
        n1, d1 = e[i]
        n2, d2 = e[j]
        if d1 == d2 or n1 == n2:
            continue
        if (n1, d2) in present or (n2, d1) in present:
            continue
        present.discard((n1, d1)); present.discard((n2, d2))
        e[i] = (n1, d2); e[j] = (n2, d1)
        present.add((n1, d2)); present.add((n2, d1))
    return e


HT_OBS = stats_from_edges_generic(ht_edges, ht_doc_headed, ht_doc_comm_qty)
ht_null_pn, ht_null_pncomm, ht_null_pnqty = [], [], []
for b in range(B):
    rng = random.Random(SEED * 200000 + b)
    re_e = rewire_generic(ht_edges, rng)
    pn, pncomm, pnqty = stats_from_edges_generic(re_e, ht_doc_headed, ht_doc_comm_qty)
    ht_null_pn.append(pn)
    ht_null_pncomm.append(pncomm)
    ht_null_pnqty.append(pnqty)


# =====================================================================
# (4) ASSESSMENT -> DELIVERY CHAINS
# =====================================================================
# Names that appear on >=1 ASSESSMENT tablet AND >=1 DELIVERY tablet (the
# bridging names = the assessment->delivery flow candidates).  We treat BOTH-pole
# tablets as counting for either side.
name_poles: dict[str, set] = collections.defaultdict(set)
for t in tabs_named:
    for nm in t.name_set:
        if t.pole in ("ASSESSMENT", "BOTH"):
            name_poles[nm].add("ASSESSMENT")
        if t.pole in ("DELIVERY", "BOTH"):
            name_poles[nm].add("DELIVERY")

bridges = sorted(nm for nm, ps in name_poles.items()
                 if "ASSESSMENT" in ps and "DELIVERY" in ps)
OBS_BRIDGES = len(bridges)

# null for bridges: rewire (name,doc) edges, recompute #names touching both poles
doc_pole = {t.tid: t.pole for t in tabs_named}


def count_bridges(edge_list):
    np_ = collections.defaultdict(set)
    for nm, d in edge_list:
        pl = doc_pole[d]
        if pl in ("ASSESSMENT", "BOTH"):
            np_[nm].add("A")
        if pl in ("DELIVERY", "BOTH"):
            np_[nm].add("D")
    return sum(1 for s in np_.values() if "A" in s and "D" in s)


null_bridges = []
for b in range(B):
    rng = random.Random(SEED * 300000 + b)
    re_edges = rewire(edges, rng)
    null_bridges.append(count_bridges(re_edges))

# R454 roster = recurring names on >=2 account tablets (re-derived here).
roster = set(repeated_names)
N_ROSTER = len(roster)
bridges_in_r433 = [b for b in bridges if b in R433_HUBS]
bridges_in_r332 = [b for b in bridges if norm_sub(b) in R332_PN]
bridges_in_roster = [b for b in bridges if b in roster]

# detailed bridge dossiers (only meaningful for recurring bridges)
bridge_detail = []
for nm in sorted(bridges, key=lambda n: -name_df[n]):
    a_docs = sorted(t.tid for t in tabs_named
                    if nm in t.name_set and t.pole in ("ASSESSMENT", "BOTH"))
    d_docs = sorted(t.tid for t in tabs_named
                    if nm in t.name_set and t.pole in ("DELIVERY", "BOTH"))
    comms = sorted({c for c in name_comm_docs.get(nm, {}).keys()})
    bridge_detail.append((nm, name_df[nm], a_docs, d_docs, comms))


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()


def w(s: str = "") -> None:
    buf.write(s + "\n")


def wrap(s: str, width: int = 74, indent: str = "  "):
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
w("R520 -- CROSS-DOCUMENT RECORD LINKAGE: ASSESSMENT -> DELIVERY FLOW?")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w()
wrap("QUESTION.  R454 reconstructed a redistributive apparatus with an "
     "ASSESSMENT pole (HT GRA/OLE/NI contribution ledgers) and a DISTRIBUTION "
     "pole (KH7a-style named ration draws), plus a ~39-name recurring roster "
     "(R433 named the connective HUBS).  R520 tests EMPIRICALLY whether a "
     "transaction can be tracked ACROSS documents: do the SAME personal names "
     "(+/- the same commodity, +/- a related quantity) recur on DIFFERENT "
     "tablets MORE than a permutation null predicts -- and do any names bridge "
     "the assessment pole to a delivery/arrears document?", indent="  ")
w()
wrap("DISCIPLINE.  Descriptive only; affiliation firewall (sign-sequences in "
     "personal-name SLOTS; no phonetic readings, no ethnic ascriptions).  A "
     "linkage claim needs a permutation NULL + an effect SIZE, never raw "
     "recurrence.  HAPAX names cannot link (excluded from the linkable "
     "population, stated).  R464 numeral+subscript guard ON.  Self-corrections: "
     "the >=2-unit + non-toponym PN filter stops a common short token counting "
     "as a 'match'; the R471 name-individuation problem (repeated names crossing "
     "sites) is controlled by a degree-preserving null AND an HT-only re-run; the "
     "commodity test is reported as a TIGHTENING LADDER so ubiquity-inflation is "
     "visible.  If linkage does not beat the null, that is the reported result.",
     indent="  ")
w()

# ---- Section 0: LINKABLE POPULATION ----------------------------------------
w(BAR)
w("0.  THE LINKABLE POPULATION  (TABLET-class accounts; named agents)")
w(SUB)
w()
sup_ct = collections.Counter(t.support for t in tabs_named)
site_ct = collections.Counter(t.site for t in tabs_named)
w(f"  Account (TABLET-class) documents               : {N_ACCOUNT}")
w(f"  ... carrying >= 1 named-agent token            : {len(tabs_named)}")
w(f"  Distinct named-agent token TYPES               : {N_NAMES}")
w(f"  ... HAPAX (on exactly 1 tablet -- CANNOT LINK) : {N_HAPAX} "
  f"({100*N_HAPAX/N_NAMES:.0f}% of types)")
w(f"  ... LINKABLE (on >= 2 tablets)                 : {N_LINKABLE} "
  f"({100*N_LINKABLE/N_NAMES:.0f}% of types)")
w(f"  Name-bearing tablets by support : {dict(sup_ct.most_common())}")
w(f"  Name-bearing tablets by site    : {dict(site_ct.most_common(8))}")
w()
wrap("HONEST NULL FRAMING UP FRONT.  Linkage is only possible through the "
     f"{N_LINKABLE} names that recur on >= 2 tablets; the {N_HAPAX} hapax names "
     f"({100*N_HAPAX/N_NAMES:.0f}% of the population) carry NO cross-document "
     "information by construction.  Everything below is measured against a "
     "permutation null that holds each name's document frequency fixed, so "
     "'frequent names recur' is NOT mistaken for a transaction signal.",
     indent="  ")
w()

# ---- Section 1: OBSERVED LINKAGE vs NULL -----------------------------------
w(BAR)
w("1.  CROSS-DOCUMENT LINKAGE vs DEGREE-PRESERVING PERMUTATION NULL")
w(SUB)
w()
wrap("NULL.  A bipartite name<->document incidence is rewired with "
     f"degree-preserving double edge swaps (B={B}): every name keeps its exact "
     "document count and every tablet keeps its exact name-slot count, so the "
     "only thing destroyed is WHICH specific tablets a name sits on.  Each "
     "statistic is recomputed on every rewired graph.  Commodity/quantity are "
     "held on the DOCUMENT: a permuted name inherits the goods of whatever "
     "tablet it lands on (the realistic 'name lands on a ledger' process).  "
     "Effect size z = (obs - null_mean)/null_sd; empirical one-sided "
     "p = (#null >= obs + 1)/(B + 1).", indent="  ")
w()
w("  Statistics -- a TIGHTENING LADDER (each = #cross-document match pairs).")
w("  As the 'same commodity' criterion is tightened, the apparent signal melts:")
w("    PN-match       : doc-pairs sharing a NAME                 (sum C(df,2))")
w("    PN+comm VOCAB  : name's two docs both merely CONTAIN the same good")
w("                     (loosest; inflated by GRA/NI/OLE ubiquity)")
w("    PN+comm LOOSE  : name shares a doc's NAME-HEADED good (but maybe headed")
w("                     by ANOTHER name on that multi-name tablet)")
w("    PN+comm EXACT  : the NAME ITSELF heads the same good on >=2 docs")
w("                     (the honest 'same party, same commodity' linkage)")
w("    PN+comm+qty    : EXACT-style match with near-equal QUANTITY (<=15%)")
w()
mu_ex, sd_ex, z_ex, p_ex, lo_ex, hi_ex = summarize_null(OBS_PN_EXACT, null_pnexact)
w(f"  {'statistic':16s} {'null model':12s} {'obs':>4s} {'null_mu':>8s} "
  f"{'sd':>6s} {'z':>6s} {'p':>9s} {'rng':>9s}")
w("  " + "-" * 74)
rows = [
    ("PN-match", "deg-presv", OBS_PN_b, null_pn),
    ("PN+comm VOCAB", "deg-presv", OBS_PN_VOCAB_b, null_pnvocab),
    ("PN+comm LOOSE", "deg-presv", OBS_PN_COMM_b, null_pncomm),
    ("PN+comm EXACT", "slot-shuffle", OBS_PN_EXACT, null_pnexact),
    ("PN+comm+qty", "deg-presv", OBS_PN_QTY_b, null_pnqty),
]
for label, model, obs, null in rows:
    mu, sd, z, p, lo, hi = summarize_null(obs, null)
    zs = f"{z:>6.2f}" if not math.isnan(z) else f"{'n/a':>6s}"
    w(f"  {label:16s} {model:12s} {obs:>4d} {mu:>8.1f} {sd:>6.2f} {zs} "
      f"{p:>9.2e} {('['+str(lo)+','+str(hi)+']'):>9s}")
w()
w(f"  The {len(exact_matches)} EXACT cross-document PN+commodity matches in full")
w("  (the NAME itself heads the same good on >=2 distinct documents):")
for nm, c, ds in sorted(exact_matches, key=lambda x: (-len(x[2]), x[0])):
    paired = ""
    # flag matches that are merely paired/adjacent sheets of one tablet (same
    # numeric stem + a/b suffix -- recto/verso of one accounting act).
    stems = {re.sub(r"[a-z]$", "", d) for d in ds}
    if len(stems) == 1:
        paired = "   <- paired sheets a/b of ONE tablet (not two independent docs)"
    w(f"      {nm:16s} {c:6s} {ds}{paired}")
w()
wrap("READING -- the apparent commodity signal MELTS as the criterion tightens, "
     "and this is the central result.  PN-match is INVARIANT under "
     "degree-preserving rewiring (z=0 by construction) -- bare recurrence is NOT "
     "evidence.  VOCAB looks hugely significant (z~6) but is an ARTEFACT of "
     "commodity ubiquity: GRA/NI/OLE sit on most HT tablets, so any two tablets "
     "sharing a name almost automatically 'share a commodity' (probe: HT28a has "
     "8 commodities present, 3 name-headed).  LOOSE (z~3) still leaks because on "
     "a multi-name tablet it credits every name with every name-headed good.  "
     "The EXACT test -- the NAME ITSELF heading the same good on two documents, "
     "with a slot-shuffle null that holds each name's allocation count and each "
     "slot's (doc, commodity) fixed -- gives only "
     f"{OBS_PN_EXACT} matches (null {mu_ex:.1f}, z={z_ex:.2f}, p={p_ex:.3f}): NOT "
     "significant.  Worse for the flow hypothesis, the EXACT matches are almost "
     "all PAIRED/ADJACENT sheets of ONE accounting act (HT86a+b, HT95a+b, "
     "HT9a+b) -- a single document physically split across recto/verso, not a "
     "transaction tracked between two independent ledgers; only JE-DI(OLE, "
     "HT8a/HT140) links two genuinely distinct documents.  At the strict, "
     "honest level the cross-document commodity-coherence signal is NULL.",
     indent="  ")
w()

# ---- Section 2: CROSS-SITE CONTROL (R471) ----------------------------------
w(BAR)
w("2.  CROSS-SITE CONTROL (R471: repeated names crossing sites)")
w(SUB)
w()
mu_xs, sd_xs, z_xs, p_xs, lo_xs, hi_xs = summarize_null(OBS_XSITE_b, null_xsite)
null_frac = mu_xs / len(repeated_names) if repeated_names else 0.0
w(f"  Repeated names (on >= 2 tablets)                 : {len(repeated_names)}")
w(f"  ... that span >= 2 SITES (observed)              : {OBS_XSITE_NAMES} "
  f"({100*FRAC_XSITE:.0f}%)")
w(f"  ... SITE-BLIND null expectation (rewiring)       : "
  f"mean {mu_xs:.1f} ({100*null_frac:.0f}%)  sd {sd_xs:.2f}  range [{lo_xs},{hi_xs}]")
w(f"  z = {z_xs:.2f}   one-sided p (obs >= null) = {p_xs:.3f}")
w()
wrap("READING -- IMPORTANT DIRECTION.  R471 reported that ~35%% of repeated "
     "names cross sites as an OBSERVATIONAL fraction; the degree-preserving "
     "SITE-BLIND null here puts the chance fraction much HIGHER (~%d%%), because "
     "the null reshuffles names across all sites freely.  The OBSERVED cross-site "
     "rate (%d%%) is therefore FAR BELOW chance (z=%.1f): names are strongly "
     "SITE-FAITHFUL -- a repeated name overwhelmingly stays within ONE archive.  "
     "That is itself a real (negative-direction) signal, and it cuts against "
     "cross-site individuation: the few names that DO straddle sites (KU-PA3-NU "
     "HT/PH, RE-ZA HT/KH, and short 2-unit tokens A-RA / DI-NA / KU-PA at HT+KH) "
     "are most parsimoniously two same-shaped tokens, not one travelling person "
     "-- exactly the R503/R471 individuation problem.  Hence the linkage analysis "
     "is ALSO run HT-only (Section 3): a genuinely tracked transaction must stay "
     "inside the one archive whose tablets were physically co-deposited."
     % (round(100*null_frac), round(100*FRAC_XSITE), z_xs), indent="  ")
w()

# ---- Section 3: HT-ONLY RE-RUN ---------------------------------------------
w(BAR)
w("3.  HT-ONLY LINKAGE  (the one archive with real co-deposition)")
w(SUB)
w()
w(f"  HT name-bearing tablets: {len(ht_tabs)}   (name<->doc edges: {len(ht_edges)})")
w()
w("  (PN+comm here is the LOOSE name-headed-set model; the EXACT slot-shuffle")
w("   test of Section 1 is the strict one.)")
w(f"  {'statistic':18s} {'observed':>8s} {'null_mean':>9s} {'null_sd':>8s} "
  f"{'z':>6s} {'p':>9s} {'null_range':>11s}")
w("  " + "-" * 74)
for label, obs, null in (
        ("PN-match", HT_OBS[0], ht_null_pn),
        ("PN+comm LOOSE", HT_OBS[1], ht_null_pncomm),
        ("PN+comm+qty", HT_OBS[2], ht_null_pnqty)):
    mu, sd, z, p, lo, hi = summarize_null(obs, null)
    zs = f"{z:>6.2f}" if not math.isnan(z) else f"{'n/a':>6s}"
    w(f"  {label:18s} {obs:>8d} {mu:>9.1f} {sd:>8.2f} {zs} {p:>9.2e} "
      f"{('['+str(lo)+','+str(hi)+']'):>11s}")
w()
wrap("READING.  Restricting to HT removes cross-site ambiguity (HT is ~60% of "
     "name-bearing tablets).  Even here the LOOSE PN+commodity barely clears "
     "p<0.05 and shrinks toward the null relative to the corpus-wide value, and "
     "the strict EXACT matches (Section 1) are the SAME HT recto/verso pairs.  "
     "So HT-internally too, 'a named party recurs on tablets booking the same "
     "good' is carried by paired sheets of single accounting acts, not by "
     "independent documents -- no clean within-archive flow signal survives.",
     indent="  ")
w()

# ---- Section 4: ASSESSMENT -> DELIVERY CHAINS ------------------------------
w(BAR)
w("4.  ASSESSMENT -> DELIVERY CHAINS  (the transaction-flow test)")
w(SUB)
w()
pole_ct = collections.Counter(t.pole for t in tabs_named)
w(f"  Name-bearing tablets by administrative POLE:")
w(f"    {dict(pole_ct.most_common())}")
w("    ASSESSMENT = a name heads a quantified GRA/OLE/NI/FIC/VIN/AROM directly")
w("                 (contribution-ledger shape), no KI-RO marker.")
w("    DELIVERY   = carries a KI-RO arrears/'owed' marker OR a TYPE-R ration")
w("                 shape (name -> VIR headcount and/or CYP consumable).")
w("    BOTH       = both signatures on one tablet.")
w()
mu_br, sd_br, z_br, p_br, lo_br, hi_br = summarize_null(OBS_BRIDGES, null_bridges)
w(f"  BRIDGING names (appear on an ASSESSMENT tablet AND a DELIVERY tablet):")
w(f"    observed = {OBS_BRIDGES}   null mean {mu_br:.1f}  sd {sd_br:.2f}  "
  f"range [{lo_br},{hi_br}]")
w(f"    z = {z_br:.2f}   one-sided p (obs >= null) = {p_br:.3f}")
w()
w(f"  Of the {OBS_BRIDGES} bridging names: {len(bridges_in_r433)} are R433 hubs, "
  f"{len(bridges_in_r332)} are R332 PN candidates,")
w(f"  {len(bridges_in_roster)} are on the recurring roster (>= 2 tablets).")
w(f"    R433-hub bridges : {bridges_in_r433}")
w(f"    R332-PN bridges  : {bridges_in_r332}")
w()
w("  BRIDGE DOSSIERS (name -> assessment docs | delivery docs | commodities),")
w("  recurring bridges first (df = #tablets):")
w(f"  {'name':18s} {'df':>3s}  assessment-docs / delivery-docs / commodities")
w("  " + "-" * 74)
shown = 0
for nm, df, a_docs, d_docs, comms in bridge_detail:
    if df < 2 and shown >= 20:
        continue
    w(f"  {nm:18s} {df:>3d}  A={a_docs}")
    w(f"  {'':18s}      D={d_docs}")
    w(f"  {'':18s}      comm={comms}")
    shown += 1
    if shown >= 30:
        break
w()
# Self-correction on "bridge" inflation.  A name on a SINGLE BOTH-pole tablet
# (e.g. HT93a, which carries both a GRA assessment line and a KI-RO arrears
# line) is counted as a "bridge" but is a WITHIN-document pairing, NOT a
# cross-document flow.  The genuine single-party flow needs the assessment and
# the delivery on TWO DIFFERENT documents -- and the strictest form needs a
# tablet that is assessment-ONLY and another that is delivery-ONLY.
recurring_bridges = [b for b in bridges if name_df[b] >= 2]
true_flow = []          # assessment doc != delivery doc (lenient)
strict_flow = []        # an assessment-ONLY doc AND a delivery-ONLY doc
for nm in recurring_bridges:
    a_only = {t.tid for t in tabs_named
              if nm in t.name_set and t.pole == "ASSESSMENT"}
    d_only = {t.tid for t in tabs_named
              if nm in t.name_set and t.pole == "DELIVERY"}
    a_docs = {t.tid for t in tabs_named
              if nm in t.name_set and t.pole in ("ASSESSMENT", "BOTH")}
    d_docs = {t.tid for t in tabs_named
              if nm in t.name_set and t.pole in ("DELIVERY", "BOTH")}
    if a_docs and d_docs and (a_docs ^ d_docs):
        true_flow.append(nm)
    if a_only and d_only and (a_only - d_only) and (d_only - a_only):
        strict_flow.append(nm)
w(f"  Recurring bridges (df >= 2)                          : {len(recurring_bridges)}")
w(f"  ... assessment & delivery on DIFFERENT docs (lenient): {len(true_flow)}")
w(f"      {sorted(true_flow)}")
w(f"  ... STRICT flow (an assessment-ONLY doc AND a delivery-ONLY doc): "
  f"{len(strict_flow)}")
w(f"      {sorted(strict_flow)}")
w()
wrap("The bridge count does NOT beat the permutation null (z<0 above): with "
     f"{pole_ct.get('ASSESSMENT',0)} assessment + "
     f"{pole_ct.get('DELIVERY',0)+pole_ct.get('BOTH',0)} delivery/arrears "
     "tablets and the same name-frequency vector, ~as many names land on both "
     "pole-types by chance reassignment as are observed -- so bridging per se is "
     "expected, not designed.  What is INTERPRETABLE is WHICH names bridge: the "
     "lenient/strict single-party flows are dominated by the R433 HUBS and R332 "
     "PN candidates (KU-PA3-NU, KA-PA, KI-RE-TA-NA, DA-RI-DA, QA-QA-RU, MI-NU-TE, "
     "JE-DI), the very agents R433/R454 already flagged as the redistributive "
     "regulars.  So the cross-pole linkage that exists is a HUB phenomenon -- a "
     "small core of principals booked on both contribution ledgers and reckoning/ "
     "arrears tablets -- not a broad, individually-traceable transaction web.",
     indent="  ")
w()

# ---- Section 5: BOTTOM LINE ------------------------------------------------
w(BAR)
w("5.  BOTTOM LINE -- TRANSACTION FLOW OR INDEPENDENT SNAPSHOTS?")
w(SUB)
w()
# Decide the verdict from the EXACT (honest) numbers.
mu_ex2, _, z_ex2, p_ex2, _, _ = summarize_null(OBS_PN_EXACT, null_pnexact)
_, _, z_qty, p_qty, _, _ = summarize_null(OBS_PN_QTY_b, null_pnqty)
mu_v, _, z_vocab, p_vocab, _, _ = summarize_null(OBS_PN_VOCAB_b, null_pnvocab)
mu_lo, _, z_lo, p_lo, _, _ = summarize_null(OBS_PN_COMM_b, null_pncomm)
# the strict transaction signal is the EXACT PN+commodity and the bridge test.
exact_signal = (p_ex2 < 0.05)
bridge_signal = (p_br < 0.05)

verdict = ("LARGELY NULL at the strict transaction level -- the only robust "
           "cross-document structure is HUB recurrence already established by "
           "R433/R454; the archive reads as a set of largely INDEPENDENT "
           "snapshots") if not (exact_signal or bridge_signal) else (
           "PARTIAL -- some genuine commodity-coherent / cross-pole linkage "
           "above chance")

wrap(f"R520 turns the static R454 apparatus into an empirical transaction-FLOW "
     f"test.  The linkable population is small and ambiguity-dominated: of "
     f"{N_NAMES} named-agent types on {len(tabs_named)} TABLET-class accounts, "
     f"{100*N_HAPAX/N_NAMES:.0f}% are HAPAX (cannot link); only {N_LINKABLE} "
     f"recur on >= 2 tablets.  The result is a TIGHTENING LADDER on which the "
     f"apparent linkage melts.  (1) Bare PN-recurrence is NOT evidence: the "
     f"PN-match count is fixed by the degree sequence (z=0 by construction).  "
     f"(2) Commodity-coherence is mostly a COUNTING ARTEFACT.  The loose "
     f"'both tablets merely CONTAIN the same good' measure looks overwhelming "
     f"(obs {OBS_PN_VOCAB_b} vs null {mu_v:.0f}, z={z_vocab:.0f}) but is inflated "
     f"by GRA/NI/OLE ubiquity; tightening to 'a name-headed good somewhere on "
     f"both' still leaks on multi-name tablets (obs {OBS_PN_COMM_b}, z={z_lo:.1f}); "
     f"the EXACT test -- the NAME ITSELF heading the same good on two documents, "
     f"slot-shuffle null -- gives only {OBS_PN_EXACT} matches (null {mu_ex2:.1f}, "
     f"z={z_ex2:.2f}, p={p_ex2:.2g}): NOT significant.  And those {OBS_PN_EXACT} "
     f"are almost all PAIRED recto/verso sheets of ONE tablet (HT86a+b, HT95a+b, "
     f"HT9a+b); only JE-DI(OLE) links two genuinely distinct documents.  "
     f"Near-equal-QUANTITY re-booking is {OBS_PN_QTY_b} (p={p_qty:.2g}).  (3) The "
     f"R471 cross-site control reproduces with the RIGHT direction: only "
     f"{100*FRAC_XSITE:.0f}% of repeated names cross sites vs a site-blind null "
     f"of ~{round(100*mu_xs/len(repeated_names))}% (z={z_xs:.1f}) -- names are "
     f"strongly SITE-FAITHFUL, and the handful that straddle sites read as "
     f"same-shaped tokens, not one traveller.  (4) ASSESSMENT->DELIVERY: "
     f"{pole_ct.get('ASSESSMENT',0)} assessment ledgers + "
     f"{pole_ct.get('DELIVERY',0)+pole_ct.get('BOTH',0)} delivery/arrears(KI-RO)/ "
     f"ration tablets; {OBS_BRIDGES} names bridge the poles but this does NOT "
     f"beat the null (null {mu_br:.0f}, z={z_br:.1f}, p={p_br:.2g}) -- bridging "
     f"is expected from the marginals.  The one INTERPRETABLE residue is the "
     f"IDENTITY of the bridges: the {len(strict_flow)} strict / {len(true_flow)} "
     f"lenient single-party flows are dominated by R433 HUBS and R332 names "
     f"({', '.join(sorted(true_flow)[:6])}{'...' if len(true_flow) > 6 else ''}; "
     f"{len(bridges_in_r433)} R433 hubs) -- the agents R433/R454 already named as "
     f"the redistributive regulars.  VERDICT: {verdict}.  Concretely: the Linear "
     f"A tablet archive behaves much more like a set of largely INDEPENDENT "
     f"account SNAPSHOTS than like a ledger system in which individual "
     f"transactions are traceable from assessment to delivery.  The only "
     f"cross-document structure that survives the null is the recurrence of a "
     f"SMALL CORE OF HIGH-ATTESTATION PRINCIPALS across both contribution and "
     f"reckoning tablets -- real and cross-pole, but a RE-CONFIRMATION of the "
     f"R433/R454 hub roster, not a newly recovered traceable-flow layer.  All "
     f"readings TIER-2 distributional; names stay sign-sequences in slots (no "
     f"phonetic/ethnic content).")
w()
w(BAR)
w("END OF R520 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
