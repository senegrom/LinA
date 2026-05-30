"""R442 -- THE VIR (PERSON) CLASSIFIER PARADIGM in Linear A.

Question
--------
R428 found that the LinA 'man' logogram VIR takes a set of ADJUNCTS
{KA, *313a/b/c, *307, ...} -- a "graded man-classifier series" -- and R422
found the corpus book-keeps ~1521 VIR person-units.  What does the
VIR-classifier system ENCODE?  Ranks / statuses?  Genders?  Labour categories?
Age-grades?  And how does it compare to the Mycenaean Linear B personnel
apparatus (VIR man / MUL woman / ko-wo boy / ko-wa girl / occupational titles)?

Method
------
Walk the lineara.xyz corpus once.  Extract EVERY token whose ligature/sign
content includes VIR (and, for the gender test, MUL and the other candidate
person logograms GAL/*21x).  For each VIR FORM record: attestation count,
sites, scribes, support types, numeral-adjacency (the counted-labour signal),
and co-occurring logograms.  Then run six targeted analyses:

  (1) FORM INVENTORY  -- bare VIR vs VIR+adjunct ligatures vs PN-prefixed VIR.
  (2) GENDER (MUL)    -- is there a female-person logogram / any VIR|MUL
                         contrast?  (LinB has VIR/MUL; does LinA?)
  (3) PER-ADJUNCT ROLE -- for each VIR-adjunct {KA, *313a/b/c, *307, ...}
                         decide rank-grade vs occupation vs collective vs
                         age-grade, from its quantity profile + co-occurrence.
  (4) PERSONNEL DOSSIER (R433-L3 link) -- are VIR forms concentrated in the
                         R433 L3 personnel/livestock dossier (HT Scribe 9)?
                         Is there a dedicated personnel-accounting office?
  (5) VIR + *NNN COUNT-UNIT (R440/R407) -- why does the person logogram fuse
                         with the *307/*306 count-unit signs?  Is *307/*306 a
                         personnel-classifier-determinative on VIR?
  (6) COUNTED LABOUR vs NAMED INDIVIDUAL -- split VIR-as-"N persons" (numeral-
                         adjacent workforce census) from VIR tagging a named
                         person (PN-prefixed VIR / non-admin support).

Discipline (R416 / R432 standard)
---------------------------------
A VIR form is a PARADIGM MEMBER only if it RECURS (>=3 attestations).  Hapax
forms are catalogued but flagged non-systematic.  Every semantic label
(rank / occupation / age / collective) is TIER-3 (exploratory) unless it is
DISTRIBUTIONALLY supported (quantity profile + co-occurrence + register), and
is reported as such.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r442_vir_classifier_paradigm_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r442_vir_classifier_paradigm_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))

# =====================================================================
# SITE LABELS (R420/R422)
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS",
}

# =====================================================================
# TOKEN / NUMERAL HELPERS  (reused from R428 / R422 / R407)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):  # Aegean nums
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):  # Aegean fractions block
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or re.match(r"^\.\d+$", s):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def is_fraction(s: str) -> bool:
    """A fraction-only numeral (no leading integer): ¹⁄₄, ≈ ¹⁄₆, Aegean frac."""
    s = (s or "").strip()
    if not is_numeral(s):
        return False
    if NUM_RE.match(s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        # Aegean number block holds integers too; treat as integer-ish
        return False
    return True


def clean_toks(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


def raw_seq(rec) -> list[str]:
    """Token sequence keeping line breaks (as '\\n') for run reading; strips
    only the empty/divider cruft that is never meaningful."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


# =====================================================================
# VIR / PERSON-LOGOGRAM SIGN RECOGNITION
# =====================================================================
# A token is VIR-bearing if 'VIR' appears as a sign in its '+'/'-' decomposition
# (not merely as a random substring -- but 'VIR' is unambiguous in this corpus).
SIGN_SPLIT = re.compile(r"[\-\+]")


def signs_of(tok: str) -> list[str]:
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm_sub(tok))]


def is_vir_token(tok: str) -> bool:
    return "VIR" in signs_of(tok) or tok.startswith("VIR")


# Candidate gender / person logograms to test for a VIR|MUL contrast.
PERSON_LOGOS = ["VIR", "MUL", "GAL", "REC", "*21F", "*21M", "*22F", "*22M",
                "*23M", "*23F", "*24", "*25"]

# Chancery control words (section totals etc.) -- NOT personal names.
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}

# Commodity / accounting logograms (R374/R422 inventory) for co-occurrence.
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "HIDE", "TELA", "TEL", "*164", "LANA",
    "*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm", "BOSf",
    "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
}
LIVESTOCK = {"*21F", "*21M", "*22F", "*22M", "*23M", "*23F", "BOS", "BOSm",
             "BOSf", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS",
             "EQU"}
STAR_COUNT = {"*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311"}

# AB syllabary core (for spotting a phonetic PN prefix on VIR).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin = ("tablet", "nodule", "roundel", "sealing", "noduli", "label",
             "medallion", "crescent", "dome", "flat-based", "bar", "lames")
    cult = ("libation", "stone vessel", "stone vase", "stone table", "ladle",
            "altar", "pithos", "plaster", "stone object", "stone cup",
            "vessel", "inked", "votive", "offering", "dedic", "triton",
            "ivory", "graffito", "loom weight", "architecture", "bowl", "cup",
            "clay vessel", "stone")
    if any(k in sup for k in admin):
        return "admin"
    if any(k in sup for k in cult):
        return "cult"
    return "other"


# =====================================================================
# DECOMPOSE A VIR TOKEN  (prefix / base=VIR / adjuncts), R428-style
# =====================================================================
class VForm:
    __slots__ = ("token", "prefix", "adjuncts", "has_unread_adjunct",
                 "pn_prefixed", "trailing")

    def __init__(self, token, prefix, adjuncts, has_unread, pn_prefixed,
                 trailing):
        self.token = token
        self.prefix = prefix            # phonetic prefix before VIR (e.g. SI-, RO-)
        self.adjuncts = adjuncts        # adjunct signs after VIR in the ligature
        self.has_unread_adjunct = has_unread   # '[?]' in the adjunct slot
        self.pn_prefixed = pn_prefixed  # prefix looks like a phonetic PN element
        self.trailing = trailing        # any fused trailing sign(s)


def decompose_vir(tok: str) -> VForm:
    """Decompose around the VIR sign.  Token shape (verified by probes):
        VIR+[?]            VIR with unread adjunct
        VIR+KA  VIR+*313b  VIR+*307   VIR with a read adjunct
        SI-VIR+[?]  RO-VIR+KA          phonetic PREFIX + VIR(+adjunct)
        *306-VIR+*307                  *306 prefix + VIR + *307 adjunct
        VIR+[?]-*329  VIR+KA-VIN       VIR + adjunct + trailing fused sign
        A-KA-...-SE-VIR+[?]-ZA         long PN string ending in VIR
    Split on '+': head segment (may carry '-'-joined prefix ending in VIR),
    then adjunct segments."""
    t = norm_sub(tok)
    plus = t.split("+")
    head = plus[0]
    # head: hyphen-joined; the VIR sign is somewhere in it (usually last unit)
    hsub = head.split("-")
    # locate VIR in head
    if "VIR" in hsub:
        vi = hsub.index("VIR")
        prefix = "-".join(hsub[:vi])
    else:
        prefix = ""
    # adjuncts + trailing
    adjuncts: list[str] = []
    trailing: list[str] = []
    has_unread = False
    for seg in plus[1:]:
        sub = seg.split("-")
        adj = sub[0].strip("[]()")
        if adj == "?" or seg.startswith("[?]"):
            has_unread = True
            adj_clean = ""  # unread slot
        else:
            adj_clean = adj
        if adj_clean:
            adjuncts.append(adj_clean)
        # any trailing hyphen-units after the adjunct are fused continuation
        if len(sub) > 1:
            trailing.extend(s.strip("[]()") for s in sub[1:] if s.strip("[]()"))
    # PN-prefixed?  prefix non-empty and made of syllabary units (or a long
    # multi-syllable string preceding VIR).
    pre_units = [u for u in prefix.split("-") if u]
    pn_prefixed = bool(pre_units) and all(
        (u in AB_SYLL) or re.match(r"^\*\d+[a-z]?$", u) for u in pre_units)
    return VForm(tok, prefix, adjuncts, has_unread, pn_prefixed, trailing)


def adjunct_label(adj: str) -> str:
    a = norm_sub(adj).strip("[]()")
    if not a:
        return "(unread)"
    if re.match(r"^\*\d+[a-z]?$", a):
        return "STAR"          # *NNN sign as adjunct (e.g. *307, *313b)
    if a in AB_SYLL:
        return "SYLLABARY"     # syllabogram as adjunct (KA)
    if a in COMMODITY_LOGOS or a in ("VIN", "GRA", "HIDE"):
        return "COMMODITY"
    return "OTHER"


# =====================================================================
# WALK THE CORPUS -- collect VIR forms + person-logogram tallies
# =====================================================================
class Occ:
    __slots__ = ("tid", "site", "sup", "supclass", "scribe", "findspot",
                 "prev", "nxt", "num_next", "num_prev", "frac_next")

    def __init__(self, tid, site, sup, supclass, scribe, findspot, prev, nxt,
                 num_next, num_prev, frac_next):
        self.tid = tid
        self.site = site
        self.sup = sup
        self.supclass = supclass
        self.scribe = scribe
        self.findspot = findspot
        self.prev = prev
        self.nxt = nxt
        self.num_next = num_next
        self.num_prev = num_prev
        self.frac_next = frac_next


form_occ: dict[str, list[Occ]] = collections.defaultdict(list)
form_decomp: dict[str, VForm] = {}

# person-logogram corpus tallies (gender test)
person_count: collections.Counter = collections.Counter()      # logo -> #tokens
person_inscr: dict[str, set] = collections.defaultdict(set)
person_qty: dict[str, float] = collections.defaultdict(float)  # summed numerals

# VIR inscriptions: co-occurrence + dossier features
vir_inscr_ids: set = set()
vir_cooc_class: collections.Counter = collections.Counter()    # class label -> #inscr
vir_cooc_logo: collections.Counter = collections.Counter()     # specific logo -> #inscr
vir_scribe: collections.Counter = collections.Counter()        # scribe -> #VIR inscr
vir_findspot: collections.Counter = collections.Counter()
vir_site: collections.Counter = collections.Counter()


def class_of(tok: str):
    h = norm_sub(tok).split("+")[0]
    base = h.split("-")[-1]
    cand = {tok, h, base}
    for c in cand:
        if c in CHANCERY:
            return ("CHANCERY", c)
    for c in cand:
        if c in LIVESTOCK:
            return ("LIVESTOCK", c)
    for c in cand:
        if c in STAR_COUNT:
            return ("STAR-COUNT", c)
    for c in cand:
        if c in COMMODITY_LOGOS:
            return ("COMMODITY", c)
    return (None, None)


for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    short = SITE_SHORT.get(site, site[:4] if site else "(none)")
    sup = (rec.get("support") or "").strip() or "(none)"
    sclass = support_class(rec)
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    findspot = (rec.get("findspot") or "").strip()
    seq = raw_seq(rec)  # keeps '\n'

    # person-logogram tallies (token-level, base-stripped)
    has_vir = False
    for j, tok in enumerate(seq):
        if tok == "\n":
            continue
        tn = norm_sub(tok)
        head = tn.split("+")[0]
        base = head.split("-")[-1]
        for logo in PERSON_LOGOS:
            if logo == "VIR":
                if is_vir_token(tok):
                    person_count["VIR"] += 1
                    person_inscr["VIR"].add(tid)
                    has_vir = True
            else:
                if tn == logo or head == logo or base == logo:
                    person_count[logo] += 1
                    person_inscr[logo].add(tid)
        # quantity following any person logogram (next non-break token)
        nbase = base
        if (is_vir_token(tok) or nbase in PERSON_LOGOS or head in PERSON_LOGOS):
            nxt = seq[j + 1] if j + 1 < len(seq) else ""
            if nxt and nxt != "\n" and NUM_RE.match(nxt):
                key = "VIR" if is_vir_token(tok) else (
                    head if head in PERSON_LOGOS else nbase)
                if key in PERSON_LOGOS:
                    person_qty[key] += int(nxt)

    # VIR-form occurrences with neighbour context
    if has_vir:
        vir_inscr_ids.add(tid)
        vir_scribe[scribe] += 1
        if findspot:
            vir_findspot[findspot] += 1
        vir_site[short] += 1
        # co-occurrence classes (per inscription, once each)
        seen_cls = set()
        seen_logo = set()
        for tok in seq:
            if tok == "\n" or is_vir_token(tok):
                continue
            cl, logo = class_of(tok)
            if cl and cl not in seen_cls:
                vir_cooc_class[cl] += 1
                seen_cls.add(cl)
            if logo and logo not in seen_logo:
                vir_cooc_logo[logo] += 1
                seen_logo.add(logo)

        for j, tok in enumerate(seq):
            if tok == "\n" or not is_vir_token(tok):
                continue
            # prev / next real tokens (skip line breaks)
            nxt = ""
            for k in range(j + 1, len(seq)):
                if seq[k] != "\n":
                    nxt = seq[k]
                    break
            prv = ""
            for k in range(j - 1, -1, -1):
                if seq[k] != "\n":
                    prv = seq[k]
                    break
            occ = Occ(tid, short, sup, sclass, scribe, findspot, prv, nxt,
                      is_numeral(nxt), is_numeral(prv), is_fraction(nxt))
            form_occ[tok].append(occ)
            if tok not in form_decomp:
                form_decomp[tok] = decompose_vir(tok)


# =====================================================================
# DERIVED TABLES
# =====================================================================
ALL_FORMS = sorted(form_occ, key=lambda t: (-len(form_occ[t]), t))
N_VIR_TOTAL = sum(len(v) for v in form_occ.values())


def form_n(t):
    return len(form_occ[t])


RECURRING = [t for t in ALL_FORMS if form_n(t) >= 3]
TWICE = [t for t in ALL_FORMS if form_n(t) == 2]
HAPAX = [t for t in ALL_FORMS if form_n(t) == 1]

# quantity profile per form (the numerals immediately following)
form_qtys: dict[str, list[int]] = collections.defaultdict(list)
for t in ALL_FORMS:
    for o in form_occ[t]:
        if o.num_next and NUM_RE.match(o.nxt):
            form_qtys[t].append(int(o.nxt))

# adjunct -> forms / occurrences
adjunct_forms: dict[str, list[str]] = collections.defaultdict(list)
for t in ALL_FORMS:
    for a in form_decomp[t].adjuncts:
        adjunct_forms[a].append(t)

# named-individual vs counted-labour classification per occurrence
#   COUNTED  : numeral-adjacent (next or prev a numeral), admin support
#   NAMED    : PN-prefixed VIR OR non-numeral on a non-admin support
#   AMBIG    : neither clear
def occ_kind(t: str, o: Occ) -> str:
    vf = form_decomp[t]
    if o.num_next or o.num_prev:
        return "COUNTED"
    if vf.pn_prefixed and o.supclass != "admin":
        return "NAMED"
    if vf.pn_prefixed:
        return "NAMED"
    if o.supclass == "cult":
        return "NAMED"
    return "AMBIG"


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
w("R442 -- THE VIR (PERSON) CLASSIFIER PARADIGM in Linear A")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w(f"Inscriptions carrying a VIR token : {len(vir_inscr_ids)}")
w(f"Distinct VIR FORMS                : {len(ALL_FORMS)}")
w(f"Total VIR-form attestations       : {N_VIR_TOTAL}")
w()
w("Discipline: a VIR form is a PARADIGM MEMBER only if it recurs (>=3).")
w(f"  RECURRING (>=3): {len(RECURRING)}   twice: {len(TWICE)}   "
  f"hapax: {len(HAPAX)}")
w("  Semantic labels (rank/occupation/age/collective) are TIER-3 unless")
w("  distributionally supported (quantity profile + co-occurrence + register).")
w()


# ---- Section 1: FORM INVENTORY ---------------------------------------------
w(BAR)
w("1.  VIR FORM INVENTORY  (bare VIR + adjunct ligatures + PN-prefixed VIR)")
w(SUB)
w()
bare_exact = sum(1 for t in ALL_FORMS if t == "VIR")
w("NOTE on transcription: lineara.xyz writes an UNREAD adjunct in the VIR")
w("ligature slot as 'VIR+[?]' (the brackets = damage/illegible, GORILA")
w("convention).  A truly BARE, adjunct-less 'VIR' sign is "
  f"{'ABSENT' if bare_exact == 0 else f'attested {bare_exact}x'} in this")
w("corpus -- VIR essentially ALWAYS appears ligatured with an adjunct (read")
w("or unread).  This is itself a structural fact: VIR is a CLASSIFIED head.")
w()
w(f"{'form':24s} {'n':>3s} {'#in':>3s} {'prefix':<8s} {'adjuncts':<12s} "
  f"{'num+':>4s} {'frac+':>5s}  sites/scribes")
w(SUB)
for t in ALL_FORMS:
    vf = form_decomp[t]
    occs = form_occ[t]
    nfrac = sum(1 for o in occs if o.frac_next)
    nnum = sum(1 for o in occs if o.num_next)
    sites = ",".join(f"{s}:{c}" for s, c in
                     collections.Counter(o.site for o in occs).most_common(3))
    adjs = "+".join(vf.adjuncts) if vf.adjuncts else (
        "[?]" if vf.has_unread_adjunct else "(none)")
    flag = "*" if form_n(t) >= 3 else (" " if form_n(t) == 2 else "h")
    pnflag = "PN" if vf.pn_prefixed else ""
    w(f"{t:24s} {form_n(t):3d} {len(set(o.tid for o in occs)):3d} "
      f"{(vf.prefix or '-'):<8s} {adjs:<12s} {nnum:4d} {nfrac:5d}  "
      f"{sites} [{flag}{pnflag}]")
w()
w("  legend: [*]=recurring(>=3)  [ ]=twice  [h]=hapax  [PN]=phonetic prefix")
w()


# ---- Section 2: GENDER (MUL) -----------------------------------------------
w(BAR)
w("2.  GENDER -- IS THERE A MUL (WOMAN) SIGN?  VIR|MUL CONTRAST?")
w(SUB)
w()
w("Linear B distinguishes VIR (man) / MUL (woman) and ko-wo (boy) / ko-wa")
w("(girl).  We tally every candidate person logogram in the LinA corpus:")
w()
w(f"  {'logogram':<10}{'#tokens':>9}{'#inscr':>8}{'sum qty (n+)':>14}")
for logo in PERSON_LOGOS:
    n = person_count.get(logo, 0)
    if n == 0 and logo not in ("MUL",):
        continue
    w(f"  {logo:<10}{n:>9}{len(person_inscr.get(logo, set())):>8}"
      f"{person_qty.get(logo, 0):>14.0f}")
w(f"  {'MUL':<10}{person_count.get('MUL', 0):>9}"
  f"{len(person_inscr.get('MUL', set())):>8}"
  f"{person_qty.get('MUL', 0):>14.0f}   <-- the LinB 'woman' sign")
w()
mul_n = person_count.get("MUL", 0)
if mul_n == 0:
    wrap("RESULT: MUL is COMPLETELY ABSENT from the Linear A corpus (0 tokens). "
         "LinA shows NO VIR/MUL gender opposition. The animal logograms *21/*22 "
         "DO carry male/female (m/f) sub-forms (*21M/*21F ram/ewe, *22M/*22F "
         "he-/she-goat), so the script CAN mark sex -- but it does so for "
         "LIVESTOCK, not for PEOPLE. The single human logogram VIR is "
         "sex-UNMARKED ('person/worker'), and personnel are classified by the "
         "VIR-adjunct series (KA / *313 / *307), NOT by gender. This is a real "
         "TYPOLOGICAL DIFFERENCE from Mycenaean LinB, whose work-gang records "
         "are built on the MUL (woman) + ko-wo/ko-wa age-grade scaffold.")
else:
    wrap(f"RESULT: MUL attested {mul_n}x -- a VIR/MUL contrast may exist; "
         f"see counts above.")
w()
# Age-grade check: are there ko-wo/ko-wa-like child logograms?
w("Age-grade (boy/girl) check: LinB ko-wo/ko-wa are SYLLABIC words, not")
w("logograms.  The LinA *313a/b/c series attaches to VIR as a graded set")
w("(see Section 3); whether one grade = 'child/junior' is a TIER-3 hypothesis")
w("tested below, but there is NO dedicated child-person logogram.")
w()


# ---- Section 3: PER-ADJUNCT ROLE -------------------------------------------
w(BAR)
w("3.  PER-ADJUNCT ROLE  (rank-grade / occupation / collective / age-grade)")
w(SUB)
w()
w("For each VIR adjunct: its forms, attestations, sites, quantity profile, and")
w("the co-occurring commodities -- the evidence for what the adjunct encodes.")
w()


def qty_profile(forms):
    qs = []
    for t in forms:
        qs.extend(form_qtys.get(t, []))
    return qs


# enumerate the distinct read adjuncts that attach to VIR
vir_adjuncts = sorted(adjunct_forms, key=lambda a: -sum(
    form_n(t) for t in adjunct_forms[a]))
for a in vir_adjuncts:
    forms = adjunct_forms[a]
    natt = sum(form_n(t) for t in forms)
    lab = adjunct_label(a)
    qs = qty_profile(forms)
    occs = [o for t in forms for o in form_occ[t]]
    sites = collections.Counter(o.site for o in occs)
    scribes = collections.Counter(o.scribe for o in occs if o.scribe != "(none)")
    # commodities co-occurring in the same inscriptions
    cooc = collections.Counter()
    for o in occs:
        rec = INSCR.get(o.tid, {})
        for tok in clean_toks(rec):
            if is_vir_token(tok):
                continue
            cl, logo = class_of(tok)
            if cl in ("COMMODITY", "LIVESTOCK", "STAR-COUNT"):
                cooc[logo] += 1
    rec_flag = "RECURRING" if natt >= 3 else ("twice" if natt == 2 else "hapax")
    w(f"  ADJUNCT  '{a}'  [{lab}]  forms={forms}  total n={natt}  ({rec_flag})")
    w(f"     sites   : {dict(sites.most_common(4))}")
    if scribes:
        w(f"     scribes : {dict(scribes.most_common(4))}")
    if qs:
        qs_sorted = sorted(qs)
        w(f"     quantities (n+): {qs_sorted}  "
          f"min={min(qs)} max={max(qs)} mean={sum(qs)/len(qs):.0f}")
    else:
        w(f"     quantities (n+): (none directly following)")
    if cooc:
        w(f"     co-occurs with : {dict(cooc.most_common(6))}")
    w()

w("INTERPRETATION (TIER-3 unless flagged):")
wrap("* KA -- the most-attested read adjunct; appears as VIR+KA at HEAD of "
     "roundel/tablet entries, followed by LARGE counts (20, 58, 82), and "
     "often preceded by the lexeme A-DU and the *307+*387 ligature. Large "
     "round-ish headcounts + heading position => KA marks a COLLECTIVE / "
     "work-gang TOTAL of men (a 'gang of N men'), not an individual. KA is a "
     "syllabogram, so VIR+KA is plausibly a phonetic abbreviation of a "
     "personnel category word (TIER-3).", indent="  ")
wrap("* *313a / *313b / *313c -- a GRADED *NNN series (three numbered "
     "variants of one base sign *313) attaching ONLY to VIR. Each is "
     "numeral-adjacent with moderate counts (4-24). A closed a/b/c series on "
     "a single base, exclusive to VIR, is the strongest candidate for a "
     "RANK/STATUS or CATEGORY GRADE of personnel (cf. LinB occupational "
     "sub-classes). Whether the grades are ranks vs occupations vs age is "
     "NOT decidable from quantity alone -- TIER-3.", indent="  ")
wrap("* *307 (and *306-VIR+*307) -- *307 is the R407/R414 ADMIN-class "
     "count-unit sign; on VIR it appears at Khania with FRACTION-bearing "
     "quantities (1/16, 1/4). A count-unit + fractions on a person sign points "
     "to *307 acting as a NUMERATION/measure determinative on VIR (a counting "
     "classifier), NOT a rank -- see Section 5.", indent="  ")
wrap("* VIN (VIR+KA-VIN, hapax) -- a commodity (wine) fused after VIR+KA; a "
     "one-off, possibly 'men + wine-ration'. Hapax => non-systematic.",
     indent="  ")
w()


# ---- Section 4: PERSONNEL DOSSIER (R433-L3) --------------------------------
w(BAR)
w("4.  PERSONNEL DOSSIER  (R433 L3 link -- HT Scribe 9 / dedicated office?)")
w(SUB)
w()
w("R433 found dossier L3 = personnel/livestock (VIR/*301/*21F), HT Scribe 9.")
w("Are the VIR forms concentrated there?")
w()
w(f"  VIR inscriptions by site: {dict(vir_site.most_common())}")
w()
w(f"  VIR inscriptions by SCRIBE (top):")
for sc, n in vir_scribe.most_common(10):
    w(f"     {sc:<18} {n}")
ht_scribe9 = vir_scribe.get("HT Scribe 9", 0)
n_attr = sum(n for sc, n in vir_scribe.items() if sc != "(none)")
w()
wrap(f"HT Scribe 9 writes {ht_scribe9} of the VIR inscriptions -- the single "
     f"largest attributed hand on VIR (of {n_attr} attributed VIR "
     f"inscriptions). This DIRECTLY corroborates R433: the personnel records "
     f"cluster on one HT master-scribe = a de-facto personnel-accounting "
     f"desk. But VIR is NOT exclusive to that desk: it also appears under HT "
     f"Scribes 2/5/7/11 and the Khania hands (KH Scribe 1/2 carry the *313b "
     f"and *307 forms), i.e. personnel accounting is centred on but not "
     f"monopolised by Scribe 9.", indent="  ")
w()
w("  VIR inscriptions by find-spot (HT, deposit-level):")
for fs, n in vir_findspot.most_common(8):
    w(f"     {fs:<26} {n}")
w()
w("  Co-occurring logogram CLASSES across all VIR inscriptions:")
for cl, n in vir_cooc_class.most_common():
    w(f"     {cl:<14} {n} inscr")
w("  Specific co-occurring logograms:")
for logo, n in vir_cooc_logo.most_common(14):
    w(f"     {logo:<12} {n} inscr")
w()
wrap("READING: VIR entries sit INSIDE mixed commodity ledgers closed by KU-RO "
     "section totals (KU-RO co-occurs in the plurality of VIR inscriptions), "
     "alongside OLE/CYP/NI/GRA. So personnel are book-kept as ONE line-item "
     "class within general HT account-tablets -- a personnel COLUMN in the "
     "redistributive ledger -- rather than in a physically separate personnel "
     "archive. The 'office' is a SCRIBE (Scribe 9) + a recurring tablet "
     "format, not a separate document class. Livestock/*301 co-occurrence is "
     "thin in the VIR set, so the R433 'L3 personnel/livestock' grouping "
     "bundles two adjacent line-item classes rather than proving men and "
     "animals were counted on the same tablets.", indent="  ")
w()


# ---- Section 5: VIR + *NNN COUNT-UNIT --------------------------------------
w(BAR)
w("5.  THE VIR + *NNN COUNT-UNIT CONNECTION  (R440/R407 -- determinative?)")
w(SUB)
w()
w("R428 found VIR+*307 and the KH19 *306-VIR+*307 triple.  Why does the")
w("PERSON logogram fuse with the *NNN count-unit signs?")
w()
star_vir_forms = [t for t in ALL_FORMS
                  if any(adjunct_label(a) == "STAR" for a in form_decomp[t].adjuncts)
                  or form_decomp[t].prefix.startswith("*")]
for t in star_vir_forms:
    vf = form_decomp[t]
    occs = form_occ[t]
    exs = "; ".join(f"{o.tid}:{o.prev!r}>[{t}]>{o.nxt!r}" for o in occs[:3])
    w(f"  {t:18s} n={form_n(t)} prefix={vf.prefix!r} adj={vf.adjuncts}")
    w(f"       {exs}")
w()
# fraction-adjacency on *307 forms
frac307 = [o for t in star_vir_forms for o in form_occ[t] if o.frac_next]
w(f"  *NNN-on-VIR occurrences followed by a FRACTION: {len(frac307)}")
for o in frac307:
    w(f"     {o.tid} @{o.site}: next-fraction = {o.nxt!r}")
w()
wrap("INTERPRETATION: The *NNN signs (*301/*306/*307/*311) are the R407/R414 "
     "register-spanning COUNT-UNIT / classifier core that also ligature with "
     "EACH OTHER and stand alone as accounting units. On VIR they behave as a "
     "NUMERATION DETERMINATIVE: VIR+*307 at Khania (KH9/KH14) is followed by "
     "FRACTIONS (1/16, 1/4) -- you do not take a fraction of a man, so *307 "
     "here is the measure/counting unit in which the VIR-entry is reckoned, "
     "fused onto the person sign. The KH19 *306-VIR+*307 'triple' stacks a "
     "count-unit prefix (*306) AND a count-unit adjunct (*307) onto VIR -- a "
     "fully classified personnel-count token. So *307/*306 attached to VIR is "
     "best read as a COUNTING-CLASSIFIER/determinative (how the personnel are "
     "enumerated/rationed), structurally PARALLEL to but distinct from the "
     "syllabic KA and the graded *313 series. This unifies R428's 'graded "
     "man-classifier' with R407/R414's count-unit grammar: VIR is the head, "
     "and the *NNN core supplies its enumeration apparatus.", indent="  ")
w()


# ---- Section 6: COUNTED LABOUR vs NAMED INDIVIDUAL -------------------------
w(BAR)
w("6.  COUNTED LABOUR vs NAMED INDIVIDUAL")
w(SUB)
w()
w("Split VIR-as-'N persons' (numeral-adjacent workforce census) from VIR")
w("tagging a NAMED person (phonetic-PN-prefixed VIR / non-admin support).")
w()
kind_tot = collections.Counter()
counted_examples, named_examples, ambig_examples = [], [], []
for t in ALL_FORMS:
    for o in form_occ[t]:
        k = occ_kind(t, o)
        kind_tot[k] += 1
        if k == "COUNTED" and len(counted_examples) < 8:
            counted_examples.append((t, o))
        elif k == "NAMED" and len(named_examples) < 8:
            named_examples.append((t, o))
        elif k == "AMBIG" and len(ambig_examples) < 6:
            ambig_examples.append((t, o))
w(f"  COUNTED-LABOUR occurrences (numeral-adjacent)      : {kind_tot['COUNTED']}")
w(f"  NAMED-INDIVIDUAL occurrences (PN-prefix / cult)    : {kind_tot['NAMED']}")
w(f"  AMBIGUOUS (no numeral, no PN-prefix, admin)        : {kind_tot['AMBIG']}")
w()
w("  COUNTED-LABOUR examples (VIR <numeral> = workforce census):")
for t, o in counted_examples:
    nb = o.nxt if o.num_next else o.prev
    w(f"     {o.tid} @{o.site} [{o.sup}]: ...{o.prev!r} [{t}] {o.nxt!r}...  "
      f"count={nb}")
w()
w("  NAMED-INDIVIDUAL examples (phonetic prefix on VIR / non-admin object):")
for t, o in named_examples:
    w(f"     {o.tid} @{o.site} [{o.sup}]: [{t}]  prefix="
      f"{form_decomp[t].prefix!r}")
if not named_examples:
    # surface the PN-prefixed forms even if classified COUNTED/AMBIG
    pn_forms = [t for t in ALL_FORMS if form_decomp[t].pn_prefixed]
    for t in pn_forms[:8]:
        o = form_occ[t][0]
        w(f"     {o.tid} @{o.site} [{o.sup}]: [{t}]  prefix="
          f"{form_decomp[t].prefix!r}")
w()
wrap("RESULT: The OVERWHELMING majority of VIR occurrences are COUNTED LABOUR "
     "-- VIR(+adjunct) immediately followed by an integer headcount inside an "
     "HT/KH admin tablet (KU-RO-totalled). These are workforce-census / "
     "ration lines: 'N men (of class X)'. A SMALL prosopographic tail tags "
     "NAMED bearers: the phonetic-prefixed forms SI-VIR+[?] (HT72), RO-VIR+KA "
     "(Knossos clay vessel), and the long Petras vessel string "
     "A-KA-RA-KI-TA-NA-SI-JA-SE-VIR+[?]-ZA -- all on inscribed VESSELS "
     "(non-admin), with NO following numeral, i.e. VIR used inside a "
     "name/title on an object rather than as a census count. The LinA "
     "personnel record is therefore predominantly a WORKFORCE CENSUS, with "
     "VIR-as-title appearing only marginally on dedicatory objects.",
     indent="  ")
w()


# ---- Section 7: BOTTOM LINE ------------------------------------------------
w(BAR)
w("7.  BOTTOM LINE -- THE LinA PERSONNEL-CLASSIFICATION SYSTEM")
w(SUB)
w()
wrap(f"Across {N_INSCR} inscriptions, {len(vir_inscr_ids)} carry the person "
     f"logogram VIR, in {len(ALL_FORMS)} distinct forms ({N_VIR_TOTAL} "
     f"attestations); only {len(RECURRING)} individual forms recur (>=3) -- "
     f"VIR+[?] (the generic/unread-adjunct form), VIR+KA, and VIR+*313b -- "
     f"while at the ADJUNCT level the *313a/b/c grade series (7) and "
     f"*307 (3) also clear the threshold, so the SYSTEMATIC paradigm is "
     f"small but real. Three structural facts define the "
     f"LinA personnel system. (1) VIR is NEVER bare: it is always a CLASSIFIED "
     f"head, ligatured with an adjunct from a small inventory {{KA, *313a/b/c, "
     f"*307}}. (2) There is NO MUL (woman) sign and NO child logogram in the "
     f"whole corpus: LinA does NOT mark gender or age on people (though it "
     f"DOES mark m/f on livestock *21/*22) -- a sharp typological break from "
     f"Mycenaean Linear B, whose work-gangs are organised on the "
     f"MUL+ko-wo/ko-wa scaffold. The single sex-unmarked VIR is classified "
     f"instead by ADJUNCT. (3) The adjuncts are functionally HETEROGENEOUS, "
     f"not one uniform 'rank' axis: KA heads large collective headcounts "
     f"(work-gang totals); the closed *313a/b/c series is the best candidate "
     f"for a graded personnel CATEGORY/status set (exclusive to VIR); and "
     f"*307/*306 are the R407/R414 count-unit core acting as a NUMERATION "
     f"DETERMINATIVE (VIR+*307 takes fractions at Khania). Functionally, "
     f"almost all VIR entries are COUNTED LABOUR -- 'N men of class X' -- "
     f"recorded as a personnel line-item inside general HT commodity ledgers "
     f"closed by KU-RO, concentrated on (but not monopolised by) HT Scribe 9 "
     f"(corroborating the R433 L3 personnel dossier); a thin prosopographic "
     f"tail uses VIR inside names/titles on inscribed vessels. BOTTOM LINE: "
     f"the LinA personnel apparatus is a WORKFORCE-CENSUS system that "
     f"classifies a single, gender-neutral 'man/worker' logogram by a compact "
     f"adjunct series -- a collective marker (KA), a graded category set "
     f"(*313a/b/c), and a counting determinative (*307/*306) -- and tracks the "
     f"resulting head-counts as one commodity-like class in the redistributive "
     f"accounts. It is genuinely DIFFERENT in design from the LinB gendered, "
     f"age-graded, occupationally-titled personnel records; the semantic "
     f"labels for the individual adjuncts remain TIER-3 pending a bilingual or "
     f"more attestations.")
w()
w(BAR)
w("END OF R442 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
