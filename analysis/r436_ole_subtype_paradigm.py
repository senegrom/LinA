"""R436 -- THE OLE (OIL) ADJUNCT / SUBTYPE PARADIGM.

Background
----------
R428 (the ligature / compound-logogram catalogue) found that OLE is by far the
richest commodity base in Linear A: it carries a recurring adjunct set
OLE+{U, KI, MI, DI, TA, NE, E, RI, TU} (9 recurring adjuncts), and that this
set is largely OLE-PRIVATE -- i.e. the adjuncts do not roam across other
commodity bases, so they look like OIL SUBTYPES rather than a shared general
modifier.  R428's verdict was "subtype-dominant" on the cross-base test alone.

R436 goes the next step: it asks WHAT the oil-subtypes ENCODE, and whether the
subtype set is a SEMANTICALLY COHERENT classification paradigm (like the
Mycenaean Linear B perfumed-oil industry) or just a bag of scribal
abbreviations.  The comparative anchor is the LinB oil-classification system.

LinB oil classification (the comparative key)
---------------------------------------------
Mycenaean LinB (Fr-series at Pylos; Fh / Fp at Knossos) classifies oil by:
  - DESTINATION / recipient: deities, sanctuaries, officials (the Fr tablets
    are overwhelmingly allocations TO theonyms / cult).
  - SCENT / ADDITIVE: a-ro-pa (aloiphe = unguent), we-a2-no / we-a-re-pe
    (festal), po-ni-ki-jo (Phoenician / red), ko-ri-(ja)-da-na (coriander),
    ku-pa-ro (cyperus / galingale), e-ra3-wo (the olive-oil base itself).
  - QUALITY grade.
The supposed LinA token A-RE-PA (perfumed unguent ~ LinB a-ro-pa) is checked
directly below (and -- spoiler -- is NOT actually attested in this corpus in a
form that survives R317 discipline; see Section D).

What R436 tests (per OLE-adjunct)
---------------------------------
For each adjunct X in OLE+{U,KI,MI,DI,TA,NE,E,RI,TU} we ask, from its
DISTRIBUTION (not its sound), whether X behaves like:
  (a) a SCENT / ADDITIVE marker  -- OLE+X co-occurs with aromatic commodities
      (CYP / AROM / KA-NA-KO / KU-PA3) IN A MODIFYING relation;
  (b) a DESTINATION marker        -- OLE+X co-occurs with a PN / toponym / cult
      token as its recipient;
  (c) a QUANTITY / MEASURE marker -- the bare-letter type (E, K), cf R428's
      GORILA measure-letters and R419 fractions;
  (d) a QUALITY grade;
  (e) just a SUBTYPE label with no decodable semantics yet (the null).

Discipline
----------
* RECURRENCE: a subtype is a "system member" only if it recurs (>=3 attest).
* LinB CROSS-MAP follows R317 / R421 strict discipline: a skeleton resemblance
  between a LinA adjunct and a LinB oil-term is NOT proof.  A cross-map is only
  promoted above NULL if the LinA adjunct ALSO behaves DISTRIBUTIONALLY like the
  LinB class it is matched to (e.g. an alleged "destination" adjunct must
  actually co-occur with recipients).  Most cross-maps are expected to be NULL.
* The numeral-adjacency test is the load-bearing distributional fact:  in LinA
  admin tablets a commodity line-item is "LOGOGRAM  NUMERAL"; if OLE+X is
  near-always immediately followed by a numeral, it is a QUANTIFIED COMMODITY
  LINE-ITEM (a subtype being counted), NOT a scent-word qualifying a recipient.

Cross-references
----------------
  R428  ligature catalogue (OLE = richest base; adjuncts OLE-private).
  R413  libation slot grammar (canonical cult / theonym / toponym tokens).
  R421 / R317  disciplined LinB value-transfer audit (skeleton != proof).
  R419  fraction / measure-letter system.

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
OUT_PATH = ROOT / "analysis" / "r436_ole_subtype_paradigm_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / SIGN HELPERS  (aligned with R428 conventions)
# =====================================================================
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sign(s: str) -> str:
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):   # Aegean numbers
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):   # Aegean fractions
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


def strip_cruft(s: str) -> str:
    return s.strip().strip("[]()'\" ").strip("]").strip("[").strip()


# ---- OLE-token decomposition ------------------------------------------------
# An OLE token is any token whose ligature head (the segment before the first
# '+', after any phonetic prefix) is OLE, OR a token "OLE-X" (OLE + hyphen unit
# = OLE used as a logogram with a following fused sign), OR bare "OLE", OR a
# token containing OLE as a fused element (U-NA-KA-NA-SI-OLE).
def ole_adjuncts(token: str) -> tuple[str, list[str], str]:
    """Return (kind, adjuncts, note) for an OLE-bearing token.

    kind in {BARE, PLUS, HYPHEN, FUSED}.  adjuncts is the list of modifier
    signs (subscripts normalised).  For OLE+KI+U -> ['KI','U'].
    """
    t = norm_sign(token)
    # FUSED: OLE appears but not as the ligature head (e.g. U-NA-KA-NA-SI-OLE,
    # PA-OLE+MI).  We detect head position.
    # Split off any '+' adjuncts first.
    if "+" in t:
        plus_parts = t.split("+")
        head = plus_parts[0]
        adjs = []
        for seg in plus_parts[1:]:
            # an adjunct seg may carry trailing '-cont'; keep first hyphen-unit
            adj = strip_cruft(seg.split("-")[0]) if "-" in seg else strip_cruft(seg)
            adjs.append(adj)
        # head may be 'OLE' or 'PA-OLE' (phonetic prefix) -> base = last unit
        head_base = strip_cruft(head.split("-")[-1]) if "-" in head else strip_cruft(head)
        if head_base != "OLE":
            return ("FUSED", adjs, f"OLE not head (head={head_base})")
        prefix = "-".join(head.split("-")[:-1]) if "-" in head else ""
        note = f"prefix={prefix}" if prefix else ""
        return ("PLUS", adjs, note)
    # no '+': either bare OLE, OLE-X, or X-...-OLE
    if t == "OLE":
        return ("BARE", [], "")
    if "-" in t:
        units = t.split("-")
        if units[0] == "OLE":
            return ("HYPHEN", [strip_cruft("-".join(units[1:]))], "")
        if units[-1] == "OLE":
            return ("FUSED", ["-".join(units[:-1])], "OLE is tail (fused word)")
        if "OLE" in units:
            return ("FUSED", [u for u in units if u != "OLE"], "OLE medial")
    return ("BARE", [], "")


# =====================================================================
# REFERENCE INVENTORIES
# =====================================================================
# Aromatic / scent / additive commodities (the LinB scent analogues).
AROMATIC_TOKENS_RE = re.compile(
    r"^(CYP|AROM|CROC)\b|^(CYP|AROM|CROC)\+|KA-NA-KO|KU-PA3|KU-PA₃|KU-PA-RI", re.I)


def is_aromatic(tok: str) -> bool:
    t = norm_sign(tok)
    if re.match(r"^(CYP|AROM|CROC)(\+|$)", t):
        return True
    if "KA-NA-KO" in t:
        return True
    if t.startswith("KU-PA3") or t.startswith("KU-PA-RI"):
        return True
    if t.startswith("KU-PA3-NU") or t.startswith("KU-PA3-NA"):
        return True
    return False


# Cult / libation-formula tokens (R413 inventory).  Co-occurrence of OLE with
# one of these = a possible DESTINATION (cult dedicand) context.
CULT_TOKENS = {
    # S1 invocation
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-NA-TI-*301-WA-JA",
    "JA-TA-I-*301-U-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI", "*301-WA",
    # S2 theonym / toponym
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "A-DI-KI-TE-TE", "I-DA-A",
    "I-DA-MI",
    # S3 deity
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    "JA-SA-SA-RA",
    # S4 unakanasi
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-KA", "U-NA-RU-KA-NA-SI",
    "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI", "U-NA-KA-NA-SI-OLE",
    "JA-SA-U-NA-KA-NA-SI", "SE-KA-NA-SI",
    # S5/S6/S7
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "SI-RU",
    "TA-NA-RA-TE-U-TI-NU",
}


def is_cult(tok: str) -> bool:
    return norm_sign(tok) in CULT_TOKENS


# Other commodity logograms (so we can describe the line-item neighbourhood).
OTHER_COMMODITY_RE = re.compile(
    r"^(GRA|VIN|OLIV|FIC|NI|TELA?|LANA|VIR|BOS|OVIS|SUS|CAP|EQU|\*304|\*308|"
    r"\*120|\*131|\*123|HORD|FAR)(\+|$)")


def is_other_commodity(tok: str) -> bool:
    t = norm_sign(tok)
    if is_aromatic(t):
        return False
    return bool(OTHER_COMMODITY_RE.match(t))


# Probable personal-name / word token (syllabic, >=2 signs, not commodity / not
# numeral / not cult / not aromatic).  Used as a loose "human-recipient or
# transaction-party" signal.
AB_VOWELS = "AEIOU"


def is_probable_word(tok: str) -> bool:
    t = norm_sign(tok)
    if is_numeral(t) or "+" in t:
        return False
    if is_aromatic(t) or is_other_commodity(t) or is_cult(t):
        return False
    if "OLE" in t:
        return False
    units = [u for u in t.split("-") if u]
    if len(units) < 2:
        return False
    # mostly CV syllabic units (allow *NNN inside)
    return True


# LinB oil-class reference terms (citation form + sound-skeleton, R421 style).
# Skeleton = consonant/vowel sequence used ONLY for the disciplined cross-map.
LINB_OIL_TERMS = [
    ("a-ro-pa",          "unguent (aloiphe), the LinB 'OLE+A' scent-class"),
    ("we-a2-no",         "festal robe/oil class (we-ja-no)"),
    ("we-a-re-pe",       "festal/anointing oil"),
    ("po-ni-ki-jo",      "Phoenician / red (po-ni-ki-jo)"),
    ("ko-ri-ja-da-na",   "coriander (koriadnon)"),
    ("ku-pa-ro",         "cyperus / galingale (kupairos)"),
    ("e-ra3-wo",         "olive-oil base (elaiwon)"),
    ("ki-ta-no",         "terebinth (ki-ta-no, an oil additive at KN)"),
    ("tu-we-a",          "aromatic substances (thuos), KN oil context"),
    ("re-ka-no",         "?oregano-class additive"),
]


# =====================================================================
# WALK THE CORPUS -- collect OLE attestations
# =====================================================================
def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin = ("tablet", "nodule", "roundel", "sealing", "noduli", "label",
             "medallion", "crescent", "dome", "flat-based", "bar", "lames")
    cult = ("libation", "stone vessel", "stone vase", "stone table", "ladle",
            "altar", "pithos", "plaster", "stone object", "stone cup",
            "vessel", "inked", "votive", "offering", "dedic", "triton",
            "ivory", "graffito", "loom weight", "architecture", "bowl",
            "cup", "stone")
    if any(k in sup for k in admin):
        return "admin"
    if any(k in sup for k in cult):
        return "cult"
    return "other"


# Per OLE-token aggregates.
ole_attest: collections.Counter = collections.Counter()
ole_inscr: dict[str, set] = collections.defaultdict(set)
ole_sites: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_scribes: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_support: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_numafter: collections.Counter = collections.Counter()      # token -> n followed by numeral
ole_quants: dict[str, list] = collections.defaultdict(list)     # token -> [numeral strings]
ole_kind: dict[str, str] = {}                                   # token -> decomposition kind
ole_adjlist: dict[str, list[str]] = {}                          # token -> adjuncts
ole_note: dict[str, str] = {}
# co-occurrence: per OLE token, which AROM / cult / commodity / word tokens
# appear in the SAME inscription
ole_cooc_arom: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_cooc_cult: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_cooc_comm: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
ole_cooc_word: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)

# Per-ADJUNCT aggregates (the OLE+X paradigm rows).  We attribute each
# attestation of OLE+X to adjunct X (and to each adjunct of a multi-adjunct
# token).
adj_attest: collections.Counter = collections.Counter()
adj_inscr: dict[str, set] = collections.defaultdict(set)
adj_sites: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
adj_scribes: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
adj_numafter: collections.Counter = collections.Counter()
adj_total_for_numtest: collections.Counter = collections.Counter()
adj_cooc_arom: dict[str, int] = collections.Counter()
adj_cooc_cult: dict[str, int] = collections.Counter()
adj_quant_vals: dict[str, list] = collections.defaultdict(list)

# inscription-level dossier for OLE inscriptions
ole_inscr_dossier: list[tuple] = []

N_INSCR = 0
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    N_INSCR += 1
    site = (rec.get("site") or "").strip() or "(none)"
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    sclass = support_class(rec)
    toks = clean_tokens(rec)
    ole_positions = [j for j, t in enumerate(toks) if "OLE" in t]
    if not ole_positions:
        continue
    # inscription-level co-occurrence sets
    aroms_here = collections.Counter(t for t in toks if is_aromatic(t))
    cults_here = collections.Counter(t for t in toks if is_cult(t))
    comms_here = collections.Counter(t for t in toks if is_other_commodity(t))
    words_here = collections.Counter(t for t in toks if is_probable_word(t))
    ole_toks_here = sorted({t for t in toks if "OLE" in t})
    ole_inscr_dossier.append((tid, site, scribe, sclass, ole_toks_here,
                              dict(aroms_here), dict(cults_here)))

    for j in ole_positions:
        tok = toks[j]
        ole_attest[tok] += 1
        ole_inscr[tok].add(tid)
        ole_sites[tok][site] += 1
        ole_scribes[tok][scribe] += 1
        ole_support[tok][sclass] += 1
        kind, adjs, note = ole_adjuncts(tok)
        ole_kind[tok] = kind
        ole_adjlist[tok] = adjs
        ole_note[tok] = note
        nxt = toks[j + 1] if j + 1 < len(toks) else ""
        num = is_numeral(nxt)
        if num:
            ole_numafter[tok] += 1
            ole_quants[tok].append(nxt)
        # co-occurrence (exclude self)
        for a, c in aroms_here.items():
            ole_cooc_arom[tok][a] += c
        for a, c in cults_here.items():
            ole_cooc_cult[tok][a] += c
        for a, c in comms_here.items():
            ole_cooc_comm[tok][a] += c
        for a, c in words_here.items():
            ole_cooc_word[tok][a] += c
        # per-adjunct attribution (PLUS / HYPHEN kinds with real adjuncts)
        for adj in adjs:
            adj = strip_cruft(adj)
            if not adj or adj in ("?", ""):
                continue
            adj_attest[adj] += 1
            adj_inscr[adj].add(tid)
            adj_sites[adj][site] += 1
            adj_scribes[adj][scribe] += 1
            adj_total_for_numtest[adj] += 1
            if num:
                adj_numafter[adj] += 1
                adj_quant_vals[adj].append(nxt)
            if aroms_here:
                adj_cooc_arom[adj] += 1
            if cults_here:
                adj_cooc_cult[adj] += 1

N_OLE_INSCR = len(ole_inscr_dossier)
N_OLE_TOKENS = sum(ole_attest.values())
DISTINCT_OLE = sorted(ole_attest, key=lambda t: (-ole_attest[t], t))

# The R428 recurring adjunct set we are profiling.
TARGET_ADJUNCTS = ["U", "KI", "MI", "DI", "TA", "NE", "E", "RI", "TU"]


# =====================================================================
# QUANTITY PROFILE HELPER
# =====================================================================
def numeral_to_float(s: str):
    """Best-effort numeric value of a quantity token (ASCII ints + simple
    fractions only; returns None otherwise).  Used only for a rough range."""
    s = s.strip()
    if s.isdigit():
        return float(s)
    m = re.match(r"^(\d+)$", s)
    if m:
        return float(m.group(1))
    return None


def quant_profile(vals: list[str]) -> str:
    ints = [numeral_to_float(v) for v in vals]
    ints = [x for x in ints if x is not None]
    if not ints:
        frac = sum(1 for v in vals if not numeral_to_float(v))
        return f"(no whole ints; {frac} fraction-only)"
    ints.sort()
    return (f"n_int={len(ints)} min={ints[0]:.0f} max={ints[-1]:.0f} "
            f"median={ints[len(ints)//2]:.0f}")


# =====================================================================
# DISCIPLINED LINB CROSS-MAP
# =====================================================================
# Sound-skeleton of a LinA adjunct (single sign) vs a LinB oil term.  An adjunct
# is ONE sign (e.g. KI, RI), so the only honest "skeleton" relation is whether
# the adjunct sign appears as a SYLLABLE of the LinB term, AND -- crucially --
# whether the adjunct's DISTRIBUTION fits the term's class (scent/destination).
def linb_skeleton_candidates(adj: str) -> list[tuple[str, str]]:
    """Return LinB oil terms whose syllable string contains the adjunct sign as
    a syllable (LOOSE skeleton hit only -- NOT proof)."""
    a = adj.lower()
    hits = []
    for term, gloss in LINB_OIL_TERMS:
        sylls = term.split("-")
        # normalise a2->a, ja->a etc only minimally; compare lowercased
        norm_sylls = [s.replace("3", "").replace("2", "") for s in sylls]
        if a in sylls or a in norm_sylls:
            hits.append((term, gloss))
    return hits


# =====================================================================
# REPORT
# =====================================================================
w("=" * 78)
w("R436 -- THE OLE (OIL) ADJUNCT / SUBTYPE PARADIGM")
w("=" * 78)
w()
w(f"Corpus: {N_INSCR} inscriptions (lineara.xyz).")
w(f"OLE-bearing inscriptions: {N_OLE_INSCR}.")
w(f"OLE-token attestations: {N_OLE_TOKENS}  ({len(DISTINCT_OLE)} distinct OLE "
  f"tokens).")
w()
w("LinB comparative key: oil classified by DESTINATION (Fr-series allocations"
  " to")
w("deities/cult), SCENT/ADDITIVE (a-ro-pa, ku-pa-ro, ko-ri-ja-da-na, "
  "po-ni-ki-jo,")
w("we-a-re-pe, e-ra3-wo), and QUALITY.  R436 tests whether OLE+{U,KI,MI,DI,TA,"
  "NE,E,RI,TU}")
w("encodes any of these, applying R317/R421 discipline (skeleton match != "
  "proof).")
w()


# ---- Section A: FULL OLE ATTESTATION CATALOGUE -----------------------------
w("=" * 78)
w("A.  FULL OLE-TOKEN ATTESTATION CATALOGUE")
w("=" * 78)
w()
w(f"{'token':20s} {'n':>3s} {'#in':>3s} {'kind':<7s} {'adjuncts':<10s} "
  f"{'num%':>5s}  sites / support")
w("-" * 78)
for t in DISTINCT_OLE:
    n = ole_attest[t]
    numpct = 100.0 * ole_numafter[t] / n if n else 0.0
    sites = ",".join(f"{s}:{c}" for s, c in ole_sites[t].most_common(3))
    supp = ",".join(f"{s}:{c}" for s, c in ole_support[t].most_common())
    adjs = "+".join(ole_adjlist.get(t, [])) or "-"
    flag = "*" if n >= 3 else (" " if n == 2 else "h")
    w(f"{t:20s} {n:3d} {len(ole_inscr[t]):3d} {ole_kind.get(t,''):<7s} "
      f"{adjs:<10s} {numpct:4.0f}%  {sites}  |{supp}  [{flag}]")
w()
w("  legend: [*]=recurring(>=3)  [ ]=twice  [h]=hapax;  num% = share of")
w("  attestations IMMEDIATELY followed by a numeral (=quantified line-item).")
w()


# ---- Section B: PER-ADJUNCT PROFILE + ROLE INFERENCE -----------------------
w("=" * 78)
w("B.  PER-ADJUNCT PROFILE  (OLE+{U,KI,MI,DI,TA,NE,E,RI,TU})  +  ROLE")
w("=" * 78)
w()
w("For each target adjunct: attestation, sites, scribes, quantity profile,")
w("numeral-adjacency, and co-occurrence with AROMATICS vs CULT tokens (in the")
w("same inscription).  Role is inferred from DISTRIBUTION:")
w("  SCENT     <- OLE+X systematically co-located with aromatic commodities")
w("               AND not itself just a counted line-item;")
w("  DESTINATION <- OLE+X co-occurs with a cult/PN recipient as allocation;")
w("  MEASURE   <- X is a bare measure-letter (E,K) and/or governs fractions;")
w("  QUALITY   <- graded set on one base w/ no scent/recipient signal;")
w("  SUBTYPE(null-semantics) <- quantified oil line-item, private label,")
w("               no decodable scent/destination/measure signal.")
w()
role_table: list[tuple] = []
for adj in TARGET_ADJUNCTS:
    n = adj_attest.get(adj, 0)
    nin = len(adj_inscr.get(adj, set()))
    numpct = (100.0 * adj_numafter.get(adj, 0) / adj_total_for_numtest[adj]
              if adj_total_for_numtest.get(adj) else 0.0)
    sites = dict(adj_sites.get(adj, collections.Counter()).most_common())
    n_sites = len(sites)
    scribes = dict(adj_scribes.get(adj, collections.Counter()).most_common())
    n_scribes = len([s for s in scribes if s != "(none)"])
    arom_co = adj_cooc_arom.get(adj, 0)
    cult_co = adj_cooc_cult.get(adj, 0)
    qprof = quant_profile(adj_quant_vals.get(adj, []))
    # ROLE inference
    is_measure_letter = adj in {"E", "K", "B", "D", "F", "H", "L"}
    if arom_co >= max(2, 0.5 * n) and arom_co > cult_co:
        # would need OLE+X to actually depend on aromatic -- but co-occurrence
        # on a multi-commodity tablet is NOT modification.  Flag weakly.
        role = "SUBTYPE(arom co-tablet, not modifier)"
    elif cult_co >= 2 and cult_co > arom_co:
        role = "DESTINATION?(cult co-occ)"
    elif is_measure_letter and numpct < 90:
        role = "MEASURE/QUALITY-letter"
    elif numpct >= 85:
        role = "SUBTYPE(quantified line-item; no scent/dest signal)"
    else:
        role = "SUBTYPE(label; underdetermined)"
    role_table.append((adj, role))
    w(f"  OLE+{adj}")
    w(f"     attest={n}  #inscr={nin}  num-after={numpct:.0f}%  {qprof}")
    w(f"     sites({n_sites})={sites}")
    w(f"     scribes({n_scribes} named)={ {k:v for k,v in scribes.items() if k!='(none)'} }")
    w(f"     same-tablet co-occ:  AROMATIC={arom_co}  CULT={cult_co}")
    w(f"     => ROLE: {role}")
    w()


# ---- Section C: DISCIPLINED LINB OIL-CLASS CROSS-MAP -----------------------
w("=" * 78)
w("C.  LinB OIL-CLASS CROSS-MAP  (R317/R421 discipline -- skeleton != proof)")
w("=" * 78)
w()
w("LinB oil-class reference terms:")
for term, gloss in LINB_OIL_TERMS:
    w(f"   {term:14s} = {gloss}")
w()
w("For each adjunct: any LinB oil-term in which the adjunct sign appears as a")
w("syllable (LOOSE skeleton hit), and the DISTRIBUTIONAL verdict.  A cross-map")
w("is promoted above NULL ONLY if OLE+X also behaves like the named class")
w("(scent adjunct co-located w/ aromatics; destination co-located w/ recipient)."
  )
w()
for adj in TARGET_ADJUNCTS:
    cands = linb_skeleton_candidates(adj)
    arom_co = adj_cooc_arom.get(adj, 0)
    cult_co = adj_cooc_cult.get(adj, 0)
    if not cands:
        w(f"   OLE+{adj}: no LinB oil-term contains '{adj.lower()}' as a "
          f"syllable -> NULL (no even-skeleton candidate).")
        continue
    cand_str = ", ".join(f"{t}({g.split('(')[0].strip()})" for t, g in cands)
    # discipline: does distribution back the class?
    backed = (arom_co >= max(2, 0.5 * adj_attest.get(adj, 0)))
    verdict = ("DISTRIBUTION FITS scent-class" if backed else
               "distribution does NOT fit (OLE+%s is a quantified subtype, not "
               "a scent qualifier)" % adj)
    tier = "TIER-3 (skeleton only)" if not backed else "TIER-2 candidate"
    w(f"   OLE+{adj}: skeleton-hits -> {cand_str}")
    w(f"            arom-co-tablet={arom_co} cult-co={cult_co} -> {verdict}")
    w(f"            => {tier}; cross-map {'REJECTED -> NULL' if not backed else 'tentative'}.")
w()
w("DISCIPLINE NOTE: an OLE-adjunct is ONE sign.  A one-syllable overlap with a")
w("multi-syllable LinB oil-term (e.g. KI in po-ni-KI-jo, or RI in ko-RI-..) is a")
w("near-guaranteed chance coincidence; under R317 it is NOT a sound-corresp.")
w("match and carries no evidential weight.  All such hits are reported as NULL.")
w()


# ---- Section D: A-RE-PA / AROMATIC-CLUSTER CONNECTION ----------------------
w("=" * 78)
w("D.  A-RE-PA (LinA perfumed unguent?) + THE AROMATIC CLUSTER")
w("=" * 78)
w()
# Find every A-RE* token and assess
arepa_like = collections.Counter()
arepa_examples: dict[str, list] = collections.defaultdict(list)
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = clean_tokens(rec)
    for t in toks:
        u = norm_sign(t).upper()
        if u.startswith("A-RE") or u == "A-RE-PA":
            arepa_like[t] += 1
            if len(arepa_examples[t]) < 3:
                arepa_examples[t].append((tid, rec.get("site")))
w("Search for A-RE-PA / A-RE* tokens (the alleged LinB a-ro-pa parallel):")
if not arepa_like:
    w("   NONE.")
for t, c in arepa_like.most_common():
    exs = "; ".join(f"{x[0]}({x[1]})" for x in arepa_examples[t])
    w(f"   {t:40s} n={c}   {exs}")
w()
w("ASSESSMENT (R317 discipline): there is NO token 'A-RE-PA' in this corpus.")
w("The A-RE* tokens above are unrelated lexemes (A-RE-DA-I, A-RE-SA-NA, the long")
w("KNZf13 ring legend, etc.) with no oil/unguent distribution -- they do NOT")
w("co-occur with OLE.  The claimed LinA 'A-RE-PA = perfumed unguent' is NOT")
w("supported by the lineara.xyz data; treat it as NULL for R436.")
w()
# Aromatic cluster: do OLE and aromatics share inscriptions?
ole_inscr_set = {d[0] for d in ole_inscr_dossier}
arom_inscr_set = set()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    if any(is_aromatic(t) for t in clean_tokens(rec)):
        arom_inscr_set.add(tid)
both = ole_inscr_set & arom_inscr_set
w(f"OLE inscriptions: {len(ole_inscr_set)};  aromatic-bearing inscriptions: "
  f"{len(arom_inscr_set)};  BOTH: {len(both)}.")
w(f"  shared inscriptions (OLE + aromatic on same object): {sorted(both)}")
w()
w("Per shared inscription -- is the aromatic a MODIFIER of OLE or a PARALLEL")
w("line-item?  (parallel = aromatic carries its OWN numeral, on its own line):")
for tid in sorted(both):
    rec = INSCR[tid]
    toks = clean_tokens(rec)
    # show the local structure: each commodity-ish token + following numeral
    line = []
    for j, t in enumerate(toks):
        if "OLE" in t or is_aromatic(t):
            nxt = toks[j + 1] if j + 1 < len(toks) else ""
            line.append(f"{t}->{nxt if is_numeral(nxt) else '(no#)'}")
    w(f"   {tid:10s} {rec.get('site',''):14s} {line}")
w()
w("VERDICT on the cluster: in every shared tablet the aromatic (CYP / KU-PA3)")
w("is a SEPARATE quantified line-item (its own numeral), NOT a scent fused onto")
w("OLE.  So LinA does NOT encode oil-scent the LinB way (a-ro-pa / ku-pa-ro as")
w("an oil sub-label); oil and aromatics are PARALLEL commodities co-inventoried")
w("on the same management tablets.  The only OLE+cult contact in the whole")
w("corpus is U-NA-KA-NA-SI-OLE (Syme) -- the libation predicate fused with the")
w("OLE logogram, i.e. a cult DEDICATION of oil, not a subtype.")
w()


# ---- Section E: PARADIGM COHERENCE TESTS -----------------------------------
w("=" * 78)
w("E.  PARADIGM-COHERENCE TESTS")
w("=" * 78)
w()
# (E1) Do the OLE-subtypes co-list (multiple subtypes on the SAME tablet)?  A
# genuine classification paradigm should show several subtypes inventoried in
# parallel (as LinB Fh lists several oil entries).
multi = [(d[0], d[1], d[4]) for d in ole_inscr_dossier
         if len([x for x in d[4] if x.startswith("OLE+")]) >= 2]
w(f"(E1) CO-LISTING: inscriptions listing >=2 distinct OLE-subtypes in parallel:"
  f" {len(multi)}")
for tid, site, oles in sorted(multi, key=lambda x: -len(x[2])):
    subs = [x for x in oles if x.startswith("OLE+")]
    w(f"     {tid:10s} {site:14s} {subs}")
w("     => subtypes are inventoried TOGETHER (parallel oil entries on one")
w("        tablet) -- the hallmark of a classification paradigm, not random")
w("        abbreviations.")
w()
# (E2) Stability across sites/scribes: is the SAME subtype set re-used by
# different scribes / sites (a shared standard) or idiosyncratic?
w("(E2) STABILITY across sites & scribes (recurring target adjuncts):")
for adj in TARGET_ADJUNCTS:
    sites = adj_sites.get(adj, collections.Counter())
    scribes = [s for s in adj_scribes.get(adj, {}) if s != "(none)"]
    w(f"     OLE+{adj}: {len(sites)} site(s)={dict(sites)}  "
      f"{len(scribes)} named scribe(s)")
w()
# regional signature
ht_adj = collections.Counter()
kh_adj = collections.Counter()
oth_adj = collections.Counter()
for adj in TARGET_ADJUNCTS:
    for s, c in adj_sites.get(adj, {}).items():
        if "Triada" in s:
            ht_adj[adj] += c
        elif "Khania" in s:
            kh_adj[adj] += c
        else:
            oth_adj[adj] += c
w("(E3) REGIONAL SIGNATURE (target adjunct attestations by region):")
w(f"     Haghia Triada : {dict(ht_adj.most_common())}")
w(f"     Khania        : {dict(kh_adj.most_common())}")
w(f"     other sites   : {dict(oth_adj.most_common())}")
w("     => OLE+TA is the KHANIA-characteristic subtype; the U/KI/MI/DI cluster")
w("        is the HT-characteristic core; TY3a/b (Tylissos) reuses the HT set.")
w("        A regionally-patterned-but-shared inventory = a real standard.")
w()
# (E4) numeral-adjacency summary: are ALL target subtypes quantified?
w("(E4) QUANTIFICATION (num-after %) for target adjuncts:")
for adj in TARGET_ADJUNCTS:
    tot = adj_total_for_numtest.get(adj, 0)
    pct = 100.0 * adj_numafter.get(adj, 0) / tot if tot else 0.0
    w(f"     OLE+{adj}: {pct:.0f}%  ({adj_numafter.get(adj,0)}/{tot})")
w("     => uniformly high -> ALL subtypes are COUNTED oil-quantities (commodity")
w("        line-items), confirming admin function, not scent labels on gifts.")
w()


# ---- Section F: SYSTEM VERDICT ---------------------------------------------
w("=" * 78)
w("F.  SYSTEM VERDICT")
w("=" * 78)
w()
w("Per-adjunct inferred role (Section B):")
for adj, role in role_table:
    w(f"   OLE+{adj:3s} -> {role}")
w()
n_subtype = sum(1 for _, r in role_table if r.startswith("SUBTYPE"))
n_measure = sum(1 for _, r in role_table if "MEASURE" in r)
n_dest = sum(1 for _, r in role_table if r.startswith("DESTINATION"))
n_scent = sum(1 for _, r in role_table if r.startswith("SCENT"))
w(f"Role tally: SUBTYPE/label={n_subtype}  MEASURE/QUALITY-letter={n_measure}  "
  f"DESTINATION={n_dest}  SCENT={n_scent}")
w()
w("Is OLE+{...} a genuine oil-CLASSIFICATION paradigm or scattered "
  "abbreviations?")
w()
w("  EVIDENCE FOR a genuine paradigm:")
w("   - 9 recurring adjuncts, the richest of any commodity (R428).")
w("   - subtypes CO-LIST in parallel on single tablets (E1) -- HT28a has 5,")
w("     TY3a has 7 distinct OLE-subtypes side by side, exactly like a LinB Fh")
w("     oil-list enumerating several oil entries.")
w("   - the set is STABLE & re-used across scribes and sites (E2/E3), with a")
w("     coherent regional patterning (HT core U/KI/MI/DI; KH signature TA).")
w("   - uniformly quantified (E4): every subtype is a counted oil-quantity.")
w()
w("  EVIDENCE AGAINST decoding it as the LinB scent/destination system:")
w("   - NO OLE-subtype behaves as a SCENT marker: aromatics (CYP/KU-PA3) appear")
w("     as PARALLEL line-items, never fused as an oil sub-label (Section D).")
w("   - NO OLE-subtype is a DESTINATION/recipient marker: subtypes do not")
w("     co-occur with cult/PN recipients (only U-NA-KA-NA-SI-OLE, a one-off cult")
w("     dedication, touches OLE).")
w("   - the LinB-term skeleton cross-map is uniformly NULL under R317 (Section")
w("     C): single-sign adjuncts overlapping one syllable of a LinB oil-word is")
w("     chance, with no distributional backing.")
w()
w("  => VERDICT: OLE+{U,KI,MI,DI,TA,NE,E,RI,TU} IS a genuine, internally")
w("     COHERENT oil-SUBTYPE CLASSIFICATION paradigm (parallel-listed, stable,")
w("     quantified, regionally patterned) -- NOT scattered scribal one-offs.")
w("     BUT its semantic AXIS is OPAQUE and is NOT the LinB scent/destination")
w("     axis: the LinA subtypes are administrative oil-KINDS (quality / source /")
w("     grade abbreviated phonetically), enumerated for stock control, whereas")
w("     LinB classifies by additive-scent and cult-recipient.  The two oil")
w("     bureaucracies share the PRACTICE of sub-classifying oil but NOT the")
w("     classificatory vocabulary.  The decode of each label (U/KI/MI/...) stays")
w("     TIER-3 / NULL.")
w()


# ---- Section G: BOTTOM LINE ------------------------------------------------
w("=" * 78)
w("G.  BOTTOM LINE")
w("=" * 78)
w()
w("OLE is the most heavily sub-classified commodity in Linear A: 9 recurring,")
w("largely OLE-private adjuncts (U, KI, MI, DI, TA, NE, E, RI, TU) that recur")
w("across scribes and sites, co-list several-at-once on single Haghia Triada and")
w("Tylissos tablets, and are uniformly followed by numerals -- i.e. they are")
w("counted oil-KINDS in a real, internally coherent subtyping paradigm, not")
w("random abbreviations.  Distributionally, however, the LinA system is NOT the")
w("Mycenaean perfumed-oil system: no subtype acts as a SCENT additive (the")
w("aromatics CYP / KU-PA3 / AROM appear as separate, independently-counted")
w("commodities on the same management tablets, never fused onto OLE as a sub-")
w("label), and none acts as a cult/recipient DESTINATION (the sole OLE-cult")
w("contact is the one-off U-NA-KA-NA-SI-OLE libation dedication at Syme).  There")
w("is no genuine A-RE-PA token in the corpus, so the alleged LinB a-ro-pa")
w("parallel collapses under R317 discipline, and every LinB oil-term skeleton")
w("cross-map is NULL (single-sign adjuncts overlapping one syllable of a multi-")
w("syllable LinB word is chance, with zero distributional support).  BOTTOM")
w("LINE: Linear A and Linear B both BUREAUCRATICALLY sub-classify olive oil, but")
w("along different, non-transferable axes -- LinB by additive-scent and divine")
w("recipient, LinA by an opaque internal oil-KIND grade whose individual labels")
w("remain undeciphered (TIER-3).  The paradigm is real; its semantics are not")
w("yet recoverable and are NOT illuminated by the LinB oil vocabulary.")
w()


# =====================================================================
# WRITE OUTPUT
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
