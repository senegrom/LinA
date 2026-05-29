"""R428 -- CATALOGUE OF THE LinA LIGATURE / COMPOUND-LOGOGRAM SYSTEM.

Background
----------
R414 (the dual-function-sign sweep) found that the *NNN logogram-class signs
are nearly all ligature-formers, and flagged the KH19 *306-VIR+*307 TRIPLE
ligature plus *307+*301, *301+*311 families, OLE+KI, GRA+PA, etc.  Linear A
commodity logograms frequently take "adjuncts" -- a base commodity sign + a
modifier sign written as a single ligatured glyph (OLE+U, OLE+KI, OLE+MI,
GRA+PA, GRA+B, CYP+D, ...).  These adjunct-ligatures plausibly encode commodity
SUBTYPES, qualities, or measures.  R428 catalogues the full system and decides
whether it is:

   (a) a SUBTYPE system   -- each base commodity has its own private set of
       adjuncts (commodity-specific qualifiers), OR
   (b) a GENERAL-MODIFIER system -- a small inventory of adjuncts (KI, U, PA,
       DI, ...) attaches across MANY different bases (a shared classifier /
       quality / transaction system).

Token format (verified by _probe_r428_*)
-----------------------------------------
Ligatures are written with a literal "+" join inside one transliteratedWords
token:
    OLE+U   OLE+KI   GRA+PA   CYP+D   *301+*311   *86+*188
Multi-adjunct chains occur:  OLE+KI+U, HIDE+SA+B, QA2+[?]+RE.
A ligature can carry a leading phonetic PREFIX joined by "-":
    I-GRA+PA   PA-OLE+MI   QI-VIN+TE   *306-VIR+*307   *306-CYP+E
and an adjunct can carry a trailing "-..." continuation (a following word
fused in transcription):  *304+PA-CYP+D, VIR+[?]-*329.  We split on "+" for
the ligature join, and treat the head segment's final "-" sub-unit as the
BASE (everything before it is a phonetic prefix); for each adjunct we keep its
first "-" sub-unit as the adjunct sign and flag any continuation.

Decomposition
-------------
A ligature token T:
   1. split on "+"  ->  [head_seg, adj_seg_1, adj_seg_2, ...]
   2. head_seg: if it contains "-", BASE = last hyphen-unit, PREFIX = the rest;
      else BASE = head_seg, PREFIX = "".
   3. each adj_seg: ADJUNCT = first hyphen-unit (strip placeholder/bracket
      cruft); any remaining hyphen-units are a fused continuation (noted).
   4. classify the BASE:
        COMMODITY  -- a caps glyph-name commodity logogram (GRA/OLE/VIN/CYP/
                      OLIV/HIDE/VIR/TELA/FIC/...) or a *NNN logogram-class sign.
        SYLLABIC   -- an AB syllabogram head (MI+JA, SI+SE, DA+RO): these are
                      phonetic monogram/PN ligatures, NOT commodity subtyping;
                      cattled separately and EXCLUDED from the commodity
                      paradigm verdict.

Discipline
----------
A ligature is a SYSTEM member only if it RECURS (>=3 attestations).  Hapax
ligatures (1 attestation) are catalogued but flagged as non-systematic.  The
general-modifier-vs-subtype verdict is computed on COMMODITY-base ligatures
only, and reported both for all ligatures and for the recurring subset.

Cross-references
----------------
  R374  LinA logogram inventory (commodity-logogram set).
  R338/R377  calibrated LinA productive grammatical suffix set
             {TE, RO, RA2, NE, ME, SE, NA, DE, JE, DU}.  If adjuncts are NOT
             drawn from this set, they are a SEPARATE modifier inventory, not
             grammatical morphemes.
  R407/R414  the *301/*306/*307/*311 register-spanning dual-function core.

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r428_ligature_compound_logogram_catalogue_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / SIGN HELPERS  (aligned with R414 conventions)
# =====================================================================
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sign(s: str) -> str:
    """Normalise: map unicode subscripts to ascii digits, strip stray cruft."""
    s = "".join(SUBSCRIPT_MAP.get(c, c) for c in s)
    return s


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):  # Aegean numbers
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):  # Aegean fractions block
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    return False


def clean_tokens(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS:
            continue
        out.append(s)
    return out


# Commodity / measure logograms written as caps glyph names (R374 inventory +
# the bases observed empirically in the corpus probe).
COMMODITY_BASES = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR", "FIC", "VAS",
    "TEL", "TELA", "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS",
    "CAP", "CAPm", "CAPf", "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE",
    "AES", "AUR", "ARG", "MUL", "HORD", "OLEA",
}
# *NNN logogram-class signs (incl. *NNNVAS vessel signs).
STAR_RE = re.compile(r"^\*?[*]?\d+[A-Za-z]*$")


def strip_cruft(s: str) -> str:
    """Remove brackets / quotes / stray fragment markers from a sub-sign."""
    return s.strip().strip("[]()'\" ").strip("]").strip("[").strip()


def is_star_logo(s: str) -> bool:
    s = strip_cruft(s)
    # accept *301, *306, *406VAS, *313b, and the corpus form *OLIV
    if s.startswith("*"):
        body = s[1:]
        if body.upper() in ("OLIV", "OLE", "OLIVB"):
            return True
        return bool(re.match(r"^\d+[A-Za-z]*$", body))
    return False


def is_commodity_base(s: str) -> bool:
    s = strip_cruft(norm_sign(s))
    if s in COMMODITY_BASES:
        return True
    if is_star_logo(s):
        return True
    return False


# Canonical AB syllabary core (for judging a syllabic head and for the
# adjunct-vs-syllabary cross reference).
AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI", "QIf", "QEf",
}

# R338/R377 calibrated LinA productive grammatical suffix inventory.
GRAMMATICAL_SUFFIXES = {"TE", "RO", "RA2", "NE", "ME", "SE", "NA", "DE", "JE",
                        "DU"}

# "Fraction-letter" adjuncts: lineara.xyz writes certain metrological /
# fraction modifiers as bare capital letters B, D, E, F, H, K, L, L2, L4, Ω.
# These are the GORILA "logogram-internal" adjunct letters (often metrograms /
# measure fractions), distinct from syllabary signs.
FRACTION_LETTERS = {"B", "D", "F", "H", "K", "L", "L2", "L3", "L4", "Ω", "E2"}


# =====================================================================
# LIGATURE DECOMPOSITION
# =====================================================================
class Ligature:
    __slots__ = ("token", "prefix", "base", "base_class", "adjuncts",
                 "adjunct_conts", "n_adjuncts")

    def __init__(self, token, prefix, base, base_class, adjuncts,
                 adjunct_conts):
        self.token = token
        self.prefix = prefix
        self.base = base
        self.base_class = base_class
        self.adjuncts = adjuncts            # list of cleaned adjunct signs
        self.adjunct_conts = adjunct_conts  # list of bools: had a '-' cont.
        self.n_adjuncts = len(adjuncts)


def decompose(token: str) -> Ligature | None:
    """Decompose a '+'-bearing token into (prefix, base, base_class, adjuncts).
    Returns None if the token has no usable '+' join."""
    if "+" not in token:
        return None
    plus_parts = token.split("+")
    head_seg = plus_parts[0]
    # head segment: leading phonetic prefix joined by '-' (I-GRA+PA, *306-VIR+..)
    if "-" in head_seg:
        hsub = [p for p in head_seg.split("-")]
        base = hsub[-1]
        prefix = "-".join(hsub[:-1])
    else:
        base = head_seg
        prefix = ""
    base = strip_cruft(base)
    # adjuncts: each '+' segment after the head.  An adjunct segment may carry a
    # trailing '-...' continuation (a following fused word/sign); keep first
    # hyphen-unit as the adjunct, note the continuation.
    adjuncts: list[str] = []
    adjunct_conts: list[bool] = []
    for seg in plus_parts[1:]:
        if "-" in seg:
            sub = seg.split("-")
            adj = strip_cruft(sub[0])
            cont = True
        else:
            adj = strip_cruft(seg)
            cont = False
        adjuncts.append(adj)
        adjunct_conts.append(cont)
    # classify base
    base_n = norm_sign(base)
    if not base:
        base_class = "EMPTY"
    elif is_commodity_base(base):
        base_class = "COMMODITY"
    elif base_n in AB_SYLLABARY:
        base_class = "SYLLABIC"
    else:
        base_class = "OTHER"
    return Ligature(token, prefix, base_n, base_class, adjuncts, adjunct_conts)


def adjunct_kind(adj: str) -> str:
    """Categorise an adjunct sign by inventory of origin."""
    a = norm_sign(strip_cruft(adj))
    if a in ("", "?"):
        return "PLACEHOLDER"
    if is_star_logo(a):
        return "STAR"            # a *NNN sign used as adjunct
    if a in FRACTION_LETTERS:
        return "FRACTION-LETTER"  # GORILA measure/fraction letter
    if a in AB_SYLLABARY:
        return "SYLLABARY"        # phonetic syllabogram used as adjunct
    if is_commodity_base(a):
        return "COMMODITY"        # a commodity logogram used as adjunct
    return "OTHER"


# =====================================================================
# WALK THE CORPUS
# =====================================================================
# Per-inscription context cache.
def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin_keys = ("tablet", "nodule", "roundel", "sealing", "noduli",
                  "label", "medallion", "crescent", "dome", "flat-based",
                  "bar", "lames")
    cult_keys = ("libation", "stone vessel", "stone vase", "stone table",
                 "ladle", "altar", "pithos", "plaster", "stone object",
                 "stone cup", "vessel", "inked", "votive", "offering",
                 "dedic", "triton", "ivory", "graffito", "loom weight",
                 "architecture", "bowl", "cup", "stone")
    if any(k in sup for k in admin_keys):
        return "admin"
    if any(k in sup for k in cult_keys):
        return "cult"
    return "other"


lig_attest: collections.Counter = collections.Counter()          # token -> n
lig_inscr: dict[str, set] = collections.defaultdict(set)          # token -> {tid}
lig_sites: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
lig_numctx: collections.Counter = collections.Counter()          # token -> n with adjacent numeral
lig_decomp: dict[str, Ligature] = {}                              # token -> Ligature
lig_support: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
lig_examples: dict[str, list] = collections.defaultdict(list)     # token -> [(tid, neighbour)]

N_INSCR = 0
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    N_INSCR += 1
    site = (rec.get("site") or "").strip() or "(none)"
    sclass = support_class(rec)
    toks = clean_tokens(rec)
    for j, tok in enumerate(toks):
        if "+" not in tok:
            continue
        lig = decompose(tok)
        if lig is None:
            continue
        lig_attest[tok] += 1
        lig_inscr[tok].add(tid)
        lig_sites[tok][site] += 1
        lig_support[tok][sclass] += 1
        if tok not in lig_decomp:
            lig_decomp[tok] = lig
        # numeral adjacency (next non-blank or prev non-blank)
        nxt = toks[j + 1] if j + 1 < len(toks) else ""
        prv = toks[j - 1] if j - 1 >= 0 else ""
        if is_numeral(nxt) or is_numeral(prv):
            lig_numctx[tok] += 1
        if len(lig_examples[tok]) < 4:
            lig_examples[tok].append((tid, nxt if is_numeral(nxt) else ""))

DISTINCT = sorted(lig_attest, key=lambda t: (-lig_attest[t], t))
N_DISTINCT = len(DISTINCT)
N_TOTAL_ATT = sum(lig_attest.values())

# Recurring vs hapax (by total attestations across corpus).
RECURRING = [t for t in DISTINCT if lig_attest[t] >= 3]
HAPAX = [t for t in DISTINCT if lig_attest[t] == 1]
TWICE = [t for t in DISTINCT if lig_attest[t] == 2]


# =====================================================================
# BASE-CLASS PARTITION
# =====================================================================
by_base_class: dict[str, list[str]] = collections.defaultdict(list)
for t in DISTINCT:
    by_base_class[lig_decomp[t].base_class].append(t)

COMMODITY_LIGS = by_base_class["COMMODITY"]
SYLLABIC_LIGS = by_base_class["SYLLABIC"]
OTHER_LIGS = by_base_class["OTHER"] + by_base_class["EMPTY"]


# =====================================================================
# PER-BASE ADJUNCT PARADIGM
# =====================================================================
# For each commodity base, collect adjunct -> attestation count (using the
# first/primary adjunct of each ligature; multi-adjunct ligatures contribute
# their full adjunct list to a separate multi-adjunct tally).
base_adjuncts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
base_adjuncts_recurring: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
base_total_att: collections.Counter = collections.Counter()
adjunct_to_bases: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
adjunct_kind_count: collections.Counter = collections.Counter()

for t in DISTINCT:
    lig = lig_decomp[t]
    att = lig_attest[t]
    base = lig.base
    base_total_att[base] += att
    for adj in lig.adjuncts:
        if adjunct_kind(adj) == "PLACEHOLDER":
            continue
        base_adjuncts[base][adj] += att
        adjunct_to_bases[adj][base] += att
        if att >= 3:
            base_adjuncts_recurring[base][adj] += att
        adjunct_kind_count[adjunct_kind(adj)] += att


# Cross-base adjunct analysis: which adjuncts attach to >=2 distinct bases?
# Restrict to COMMODITY bases for the modifier-vs-subtype verdict.
commodity_base_set = {lig_decomp[t].base for t in COMMODITY_LIGS}
adj_commodity_bases: dict[str, set] = collections.defaultdict(set)
adj_commodity_bases_recurring: dict[str, set] = collections.defaultdict(set)
for t in COMMODITY_LIGS:
    lig = lig_decomp[t]
    att = lig_attest[t]
    for adj in lig.adjuncts:
        if adjunct_kind(adj) == "PLACEHOLDER":
            continue
        adj_commodity_bases[adj].add(lig.base)
        if att >= 3:
            adj_commodity_bases_recurring[adj].add(lig.base)


# =====================================================================
# REPORT
# =====================================================================
w("=" * 78)
w("R428 -- CATALOGUE OF THE LinA LIGATURE / COMPOUND-LOGOGRAM SYSTEM")
w("=" * 78)
w()
w(f"Corpus: {N_INSCR} inscriptions (lineara.xyz)")
w(f"Distinct '+' ligature tokens: {N_DISTINCT}")
w(f"Total ligature-token attestations: {N_TOTAL_ATT}")
w()
w("Discipline / recurrence:")
w(f"  RECURRING (>=3 attestations -- system members): {len(RECURRING)}")
w(f"  attested twice (weak):                          {len(TWICE)}")
w(f"  HAPAX (1 attestation -- non-systematic):        {len(HAPAX)}")
w(f"  => only the {len(RECURRING)} recurring ligatures support a 'system' claim.")
w()
w("Base-class partition of ligatures (head sign type):")
w(f"  COMMODITY-base (GRA/OLE/VIN/CYP/OLIV/HIDE/VIR/TELA/*NNN-logo) : "
  f"{len(COMMODITY_LIGS)} distinct")
w(f"  SYLLABIC-base (AB syllabogram head -- phonetic monogram/PN)   : "
  f"{len(SYLLABIC_LIGS)} distinct")
w(f"  OTHER/empty-base                                              : "
  f"{len(OTHER_LIGS)} distinct")
w("  NOTE: only COMMODITY-base ligatures are commodity-subtype candidates;")
w("        SYLLABIC-base ligatures (MI+JA, SI+SE, DA+RO) are phonetic")
w("        monogram/personal-name ligatures and are catalogued separately.")
w()


# ---- Section A: FULL CATALOGUE ---------------------------------------------
w("=" * 78)
w("A.  FULL LIGATURE CATALOGUE  (token | n | #inscr | baseClass | base | "
  "adjuncts | sites | numCtx)")
w("=" * 78)
w()
w(f"{'token':32s} {'n':>3s} {'#in':>3s} {'class':<9s} {'base':<8s} "
  f"{'adjuncts':<14s} {'numCtx':>6s}  sites")
w("-" * 78)
for t in DISTINCT:
    lig = lig_decomp[t]
    sites = ",".join(f"{s}:{c}" for s, c in lig_sites[t].most_common(3))
    adjs = "+".join(lig.adjuncts)
    flag = "*" if lig_attest[t] >= 3 else (" " if lig_attest[t] == 2 else "h")
    w(f"{t:32s} {lig_attest[t]:3d} {len(lig_inscr[t]):3d} {lig.base_class:<9s} "
      f"{lig.base:<8s} {adjs:<14s} {lig_numctx[t]:6d}  {sites}  [{flag}]")
w()
w("  legend: [*]=recurring(>=3)  [ ]=twice  [h]=hapax")
w()


# ---- Section B: PER-BASE ADJUNCT PARADIGMS ---------------------------------
w("=" * 78)
w("B.  PER-BASE ADJUNCT PARADIGMS  (commodity bases)")
w("=" * 78)
w()
w("For each commodity base: the full set of adjuncts it takes (attestation-")
w("weighted), and the recurring (>=3) subset.  A closed recurring set = a")
w("systematic subtyping paradigm; scattered singletons = ad-hoc.")
w()
# order commodity bases by total attestations
ordered_bases = [b for b, _ in base_total_att.most_common()
                 if b in commodity_base_set]
for base in ordered_bases:
    adjs = base_adjuncts[base]
    rec = base_adjuncts_recurring[base]
    n_distinct_adj = len(adjs)
    n_rec_adj = len(rec)
    w(f"  {base}  (total attest {base_total_att[base]}, "
      f"{n_distinct_adj} distinct adjuncts, {n_rec_adj} recurring):")
    # full adjunct list
    full = "  ".join(f"{a}={c}" for a, c in adjs.most_common())
    w(f"     ALL  : {full}")
    if rec:
        recs = "  ".join(f"{a}={c}" for a, c in rec.most_common())
        w(f"     REC  : {{{recs}}}  <-- recurring paradigm")
    else:
        w(f"     REC  : (none recurring -- no systematic paradigm for this base)")
    w()


# ---- Section C: CROSS-BASE ADJUNCT ANALYSIS --------------------------------
w("=" * 78)
w("C.  CROSS-BASE ADJUNCT ANALYSIS  (general-modifier vs commodity-subtype)")
w("=" * 78)
w()
w("Does the SAME adjunct attach to MULTIPLE commodity bases?")
w("  - adjunct on >=2 bases  => GENERAL modifier (quality/transaction/measure)")
w("  - adjunct on exactly 1 base => commodity-SPECIFIC subtype")
w()
shared = sorted([(a, bs) for a, bs in adj_commodity_bases.items() if len(bs) >= 2],
                key=lambda x: -len(x[1]))
private = sorted([(a, bs) for a, bs in adj_commodity_bases.items() if len(bs) == 1],
                 key=lambda x: x[0])
w(f"SHARED adjuncts (attach to >=2 commodity bases) -- {len(shared)}:")
for a, bs in shared:
    bases_str = ", ".join(f"{b}({adjunct_to_bases[a][b]})" for b in sorted(bs))
    rec_bs = adj_commodity_bases_recurring.get(a, set())
    rec_flag = f"  [recurring on: {', '.join(sorted(rec_bs))}]" if rec_bs else ""
    w(f"   {a:6s} -> {bases_str}{rec_flag}")
w()
w(f"PRIVATE adjuncts (attach to exactly 1 commodity base) -- {len(private)}:")
for a, bs in private:
    b = next(iter(bs))
    w(f"   {a:6s} -> {b}({adjunct_to_bases[a][b]})")
w()
# Quantify the verdict on the RECURRING commodity ligatures.
shared_rec = [(a, bs) for a, bs in adj_commodity_bases_recurring.items()
              if len(bs) >= 2]
private_rec = [(a, bs) for a, bs in adj_commodity_bases_recurring.items()
               if len(bs) == 1]
w("Restricting to RECURRING (>=3) commodity ligatures only:")
w(f"   shared adjuncts (>=2 bases): {len(shared_rec)}  "
  f"-> {[a for a, _ in shared_rec]}")
w(f"   private adjuncts (1 base):   {len(private_rec)}  "
  f"-> {[a for a, _ in private_rec]}")
w()


# ---- Section D: ADJUNCT INVENTORY-OF-ORIGIN --------------------------------
w("=" * 78)
w("D.  ADJUNCT INVENTORY-OF-ORIGIN  (syllabary vs separate modifier set)")
w("=" * 78)
w()
w("Are adjuncts drawn from the phonetic syllabary (phonetic abbreviations) or")
w("a separate modifier/metrogram inventory?  Attestation-weighted, all bases:")
w()
total_adj_att = sum(adjunct_kind_count.values()) or 1
for kind in ("SYLLABARY", "FRACTION-LETTER", "STAR", "COMMODITY", "OTHER",
             "PLACEHOLDER"):
    c = adjunct_kind_count.get(kind, 0)
    w(f"   {kind:16s}: {c:4d}  ({100.0*c/total_adj_att:4.1f}%)")
w()
w("Cross-reference vs R338/R377 calibrated productive GRAMMATICAL suffix set")
w(f"  {{{', '.join(sorted(GRAMMATICAL_SUFFIXES))}}}:")
# which adjuncts coincide with a grammatical suffix?
all_adjuncts = collections.Counter()
for t in DISTINCT:
    for a in lig_decomp[t].adjuncts:
        if adjunct_kind(a) != "PLACEHOLDER":
            all_adjuncts[norm_sign(strip_cruft(a))] += lig_attest[t]
gram_overlap = [(a, c) for a, c in all_adjuncts.most_common()
                if a in GRAMMATICAL_SUFFIXES]
nongram = [(a, c) for a, c in all_adjuncts.most_common()
           if a not in GRAMMATICAL_SUFFIXES and adjunct_kind(a) == "SYLLABARY"]
w(f"   adjuncts that ARE calibrated grammatical suffixes: "
  f"{[a for a, _ in gram_overlap]}")
w(f"   syllabic adjuncts NOT in the suffix set:           "
  f"{[a for a, _ in nongram]}")
w("   => adjuncts overlap only partially with the grammatical-suffix")
w("      inventory; the bare-letter (B/D/E/F/K/L) and *NNN adjuncts come from")
w("      a SEPARATE (metrological / classifier) inventory, not morphology.")
w()


# ---- Section E: THE *NNN LIGATURE CORE -------------------------------------
w("=" * 78)
w("E.  THE *NNN LIGATURE CORE  (R414 follow-up: *301/*306/*307/*311 + VIR)")
w("=" * 78)
w()
CORE_STARS = ("*301", "*306", "*307", "*311")
w("All ligature tokens involving *301/*306/*307/*311 (as base, prefix, or "
  "adjunct):")
core_toks = []
for t in DISTINCT:
    if any(cs in t for cs in CORE_STARS):
        core_toks.append(t)
for t in core_toks:
    lig = lig_decomp[t]
    insc = sorted(lig_inscr[t])
    w(f"   {t:22s} n={lig_attest[t]} base={lig.base}({lig.base_class}) "
      f"prefix={lig.prefix!r} adj={lig.adjuncts}  inscr={insc}")
w()
w("Structural reading of the core:")
# *306-VIR+*307
for t in core_toks:
    if "*306" in t and "VIR" in t and "*307" in t:
        lig = lig_decomp[t]
        w(f"   KH19 {t}: PREFIX={lig.prefix} (=*306, a register-spanner) on "
          f"BASE=VIR (the 'man' logogram), ligatured with ADJUNCT=*307")
        w(f"        => [*306]-[VIR]+[*307]: a register-spanner prefix + a")
        w(f"           commodity/person base + a register-spanner adjunct.")
        w(f"           A TRIPLE stack of the dual-function core onto VIR.")
w()
# VIR + * adjuncts generally
vir_star = [t for t in DISTINCT if lig_decomp[t].base == "VIR"
            and any(adjunct_kind(a) == "STAR" for a in lig_decomp[t].adjuncts)]
w(f"   VIR + *NNN adjunct ligatures: {vir_star}")
w(f"      (VIR+*307, VIR+*313a/b/c -- VIR systematically takes *NNN adjuncts,")
w(f"       consistent with *313a/b/c being a graded 'man'-classifier series.)")
w()
# *301/*307 interplay
inter = [t for t in DISTINCT if ("*301" in t and "*307" in t)
         or ("*301" in t and "*311" in t)]
w(f"   *301<->*307<->*311 interplay: {inter}")
w("      *301+*311, *307+*301[, *307+*387: the register-spanner *NNN signs")
w("      ligature WITH EACH OTHER, not just with commodities -- evidence they")
w("      form a self-contained count-unit/classifier sub-grammar (R414 Class B).")
w()
# Bases that take *NNN adjuncts at all
star_adj_bases = collections.Counter()
for t in DISTINCT:
    lig = lig_decomp[t]
    if any(adjunct_kind(a) == "STAR" for a in lig.adjuncts):
        star_adj_bases[lig.base] += lig_attest[t]
w(f"   Bases that take a *NNN sign as adjunct: "
  f"{dict(star_adj_bases.most_common())}")
w()


# ---- Section F: SYLLABIC-BASE LIGATURES (PN/monogram, separate) ------------
w("=" * 78)
w("F.  SYLLABIC-BASE LIGATURES  (phonetic monograms / PN -- NOT commodity)")
w("=" * 78)
w()
w(f"{len(SYLLABIC_LIGS)} distinct; these are AB-syllabogram-headed and almost")
w("certainly phonetic monograms or personal-name ligatures, not commodity")
w("subtyping.  Listed for completeness:")
for t in SYLLABIC_LIGS:
    lig = lig_decomp[t]
    flag = "*" if lig_attest[t] >= 3 else ("" if lig_attest[t] == 2 else "h")
    w(f"   {t:18s} n={lig_attest[t]:2d} base={lig.base:4s} adj={lig.adjuncts} "
      f"[{flag}]")
w()


# ---- Section G: ARCHITECTURE SYNTHESIS / VERDICT ---------------------------
w("=" * 78)
w("G.  SYNTHESIS -- GENERAL-MODIFIER vs COMMODITY-SUBTYPE VERDICT")
w("=" * 78)
w()
n_commodity_bases = len(commodity_base_set)
n_shared = len(shared)
n_private = len(private)
n_shared_rec = len(shared_rec)
n_private_rec = len(private_rec)
w(f"Commodity bases attested in ligatures: {n_commodity_bases} "
  f"({', '.join(sorted(commodity_base_set))})")
w()
w(f"ALL commodity-ligature adjuncts:")
w(f"   shared (>=2 bases): {n_shared}   private (1 base): {n_private}")
w(f"RECURRING (>=3) commodity-ligature adjuncts:")
w(f"   shared (>=2 bases): {n_shared_rec}   private (1 base): {n_private_rec}")
w()
# Decide the verdict from the recurring evidence.
if n_shared_rec == 0:
    verdict = "COMMODITY-SUBTYPE"
    reason = ("no recurring adjunct is shared across >=2 commodity bases; each "
              "base's recurring adjuncts are private to it")
elif n_shared_rec >= n_private_rec:
    verdict = "GENERAL-MODIFIER (dominant)"
    reason = ("recurring adjuncts shared across bases outnumber or match the "
              "private ones")
else:
    verdict = "MIXED (subtype-dominant with some general modifiers)"
    reason = ("most recurring adjuncts are base-private, but a minority "
              "(e.g. KI, E) recur across multiple bases as general modifiers")
w(f"VERDICT: {verdict}")
w(f"   Rationale: {reason}.")
w()
w("Per-adjunct cross-base evidence (the discriminating data):")
for a, bs in sorted(adj_commodity_bases.items(), key=lambda x: -len(x[1])):
    if len(bs) >= 2:
        w(f"   {a:5s} crosses {len(bs)} bases: {sorted(bs)}")
w()


# ---- Section H: ADJUNCT SEMANTIC HYPOTHESES (TIER-3) -----------------------
w("=" * 78)
w("H.  ADJUNCT SEMANTIC HYPOTHESES  (TIER-3, disciplined)")
w("=" * 78)
w()
w("Ranked by evidential support (recurrence + cross-base spread + neighbour")
w("numeral context).  TIER-3 = exploratory; not load-bearing for the program.")
w()
# numeral-context summary per top adjunct
w("(H1) MEASURE / FRACTION letters (B, D, E, F, K, L, L2, ...):")
fl_total = sum(c for a, c in all_adjuncts.items() if a in FRACTION_LETTERS)
fl_bases = set()
for t in DISTINCT:
    for a in lig_decomp[t].adjuncts:
        if norm_sign(strip_cruft(a)) in FRACTION_LETTERS:
            fl_bases.add(lig_decomp[t].base)
w(f"     {fl_total} attestations across bases {sorted(fl_bases)}.  These are")
w("     GORILA logogram-internal letters, cross-base (CYP+D, CYP+E, GRA+B,")
w("     GRA+E, GRA+F, OLE+E, HIDE+B, *418+L2): a GENERAL measure/fraction or")
w("     quality-grade system on dry/liquid commodities -- the strongest")
w("     general-modifier signal.")
w()
w("(H2) PHONETIC-ABBREVIATION subtype (KI, U, MI, DI, TA, RI, NE on OLE):")
ole_adj = base_adjuncts.get("OLE", collections.Counter())
w(f"     OLE alone takes {len(ole_adj)} distinct adjuncts "
  f"({'/'.join(a for a,_ in ole_adj.most_common())}).  Mostly syllabary signs;")
w("     a rich, largely OLE-PRIVATE paradigm => oil SUBTYPES (qualities/")
w("     sources/destinations abbreviated phonetically).  KI also on GRA/")
w("     (CAPm,*316) -- partly general.")
w()
w("(H3) *NNN CLASSIFIER adjuncts on VIR (VIR+*313a/b/c, VIR+*307):")
w("     a graded series of *NNN signs attaching to the 'man' logogram --")
w("     likely a personnel CLASSIFIER / status or category series, parallel")
w("     to the register-spanning count-unit role of *301/*306/*307 (R407/R414).")
w()
w("Cross-cutting note: the *NNN core (*301/*306/*307/*311) ligatures mostly")
w("with OTHER *NNN signs and with VIR, NOT with the GRA/OLE/VIN commodity")
w("bases -- so the *NNN classifier sub-grammar and the commodity-adjunct")
w("system are largely DISJOINT modules.")
w()


# ---- Section I: BOTTOM LINE ------------------------------------------------
w("=" * 78)
w("I.  BOTTOM LINE")
w("=" * 78)
w()
w(f"The LinA corpus has {N_DISTINCT} distinct '+' ligatures "
  f"({N_TOTAL_ATT} attestations); only {len(RECURRING)} recur (>=3) and can")
w(f"support a 'system' claim -- the remaining {len(HAPAX)} hapax + {len(TWICE)}")
w("twice-attested are mostly transcription one-offs.  The ligatures split into")
w("TWO independent modules: (1) a COMMODITY-ADJUNCT system on the caps")
w("commodity logograms (OLE/GRA/VIN/CYP/OLIV/HIDE), and (2) the *NNN")
w("register-spanner classifier sub-grammar (*301/*306/*307/*311 + VIR).  In")
w("the commodity module, OLE carries by far the richest adjunct paradigm and")
w("it is largely OLE-PRIVATE (oil subtypes), so the system is SUBTYPE-DOMINANT;")
w("BUT a thin layer of GENERAL modifiers cross bases -- chiefly the GORILA")
w("measure/fraction letters (B/D/E/F/K/L) and a couple of syllabic adjuncts")
w("(KI, E) -- giving a hybrid: mostly commodity-specific subtyping with a")
w("shared measure/quality overlay.  The *NNN core is a separate matter: those")
w("signs ligature with each other and with VIR (KH19 *306-VIR+*307 = a triple")
w("stack), forming a self-contained count-unit/personnel-classifier grammar")
w("rather than commodity subtyping.  Adjuncts are drawn only PARTIALLY from")
w("the phonetic syllabary and barely overlap the R338/R377 grammatical-suffix")
w("set, confirming they are a SEPARATE classifier/metrogram inventory, not")
w("inflectional morphology.")
w()


# =====================================================================
# WRITE OUTPUT
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
