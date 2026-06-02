"""R513 -- MEANING TESTS for the VIR personnel-logogram ADJUNCTS.

PROPOSE-AND-FALSIFY round (class / function).

Background (descriptive, established)
-------------------------------------
R442/R447/R474/R504/R501 mapped the LinA person-logogram VIR and its small
adjunct inventory.  Established, robust, DESCRIPTIVE facts (cited, not redone):
  * VIR is gender-neutral, essentially never bare, classified by an adjunct from
    {KA, *313a/b/c, *307, ...}; MUL (woman) is absent (R442/R474).
  * The corpus books ~1538 R464-guarded VIR person-units across a handful of
    personnel-documents; group sizes are estate/workshop-scale (R474).
  * *313a/b/c is a CLOSED, VIR-exclusive series; the three grades NEVER co-occur
    on one tablet -- per-document labels, NOT a co-tiered rank grid (R447/R474).
  * *307 = a PEOPLE-tally / personnel header-classifier (integer head-count of
    persons), SUPPORTED-weak; it is the ODD ONE OUT of the *304/*306/*308 bulk
    count-unit family (R504 SELF-CORRECTION; R501 *307=VIR-classifier).  CITED,
    NOT re-derived here.

This round (R513) does NOT redo the census.  It PROPOSES a specific MEANING /
FUNCTION for each adjunct, DERIVES a falsifiable prediction, TESTS it against a
null, and returns a VERDICT under the undeciphered ceiling.

  ADJUNCT KA   -- PROPOSE: a COLLECTIVE / group / gang-total marker.
                  Prediction: VIR+KA should (i) carry LARGER head-counts than
                  bare VIR list-lines and (ii) sit at the HEAD of a section
                  whose subsequent lines itemise / sum to it (a gang TOTAL),
                  rather than being one itemised line among many.
  ADJUNCT *313a/b/c -- PROPOSE: a per-document OCCUPATION / FUNCTION-class label
                  (R447's H3), NOT a within-roster status grade.
                  Prediction: at most ONE grade per document (no partition of a
                  single workforce into co-present a/b/c tiers); counts moderate
                  and NOT monotone by grade; the grade is tied to the document/
                  scribe/recipient, not to a quantity band.
  ADJUNCT *306 -- PROPOSE: a bulk COUNTER / quantifier (count-unit), NOT a
                  personnel adjunct at all.
                  Prediction: *306 should behave like the *304/*308 bulk
                  count-unit family (stands alone beside CYP/VIN, takes
                  FRACTIONS), and should essentially NOT ligature onto VIR as a
                  personnel classifier; any VIR contact is a one-off prefix
                  stack, not a productive adjunct.
  (*307 already = people-tally per R504/R501 -- CITED, not redone.)

Discipline
----------
Tested-hypothesis framing.  KA / *313x stay TIER-3 sign-functions unless a
proposed meaning beats a null (SUPPORTED requires a null + an effect size).
Affiliation firewall (no substrate/phonetic claim).  R464 numeral+subscript
guard: a head-count is ONLY a plain ASCII / Aegean-block integer IMMEDIATELY
after VIR -- never a '*NNN' sign-id, a subscript, the U+1076B damage mark, or a
fraction.  Ligatures parsed by SIGN decomposition (VIR+KA, VIR+*313b), never
raw substring.  The editorial '[?]' unread slot is NOT a label (R465).
Self-correct where the data contradict the proposal.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r513_vir_adjunct_meaning_tests_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit (user commits).
"""
from __future__ import annotations

import collections
import io
import json
import math
import re
import statistics
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r513_vir_adjunct_meaning_tests_results.txt"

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
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Fourni": "FO",
}

# =====================================================================
# TOKEN / NUMERAL HELPERS  (R464-hardened, R442/R474 lineage)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
DAMAGE = "\U0001076b"                       # U+1076B Aegean check / damage mark
NUM_RE = re.compile(r"^\d+$")               # plain ASCII integer
STAR_ID_RE = re.compile(r"^\*\d+[a-z]?$")   # a *NNN sign-id (NOT a count)
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SIGN_SPLIT = re.compile(r"[\-\+]")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def signs_of(tok: str) -> list[str]:
    return [p.strip("[]()") for p in SIGN_SPLIT.split(norm_sub(tok))]


def is_vir_token(tok: str) -> bool:
    return "VIR" in signs_of(tok) or norm_sub(tok).startswith("VIR")


def is_plain_integer(s: str) -> bool:
    """A genuine countable integer head-count: bare ASCII digits or an Aegean
    number-block integer.  NOT the damage mark, a '*NNN' sign-id, a fraction, or
    anything containing a letter / hyphen / plus / bracket (R464 guard)."""
    s = (s or "").strip()
    if not s or s == DAMAGE or STAR_ID_RE.match(s):
        return False
    if any(c in "-+[]()" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if s and all(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    return False


def integer_value(s: str):
    s = (s or "").strip()
    return int(s) if NUM_RE.match(s) else None


def is_fraction(s: str) -> bool:
    s = (s or "").strip()
    if not s or is_plain_integer(s):
        return False
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):    # Aegean fractions block
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def raw_seq(rec) -> list[str]:
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s in ("", "\U00010101", "\U00010100", "\U00010102"):
            continue
        out.append(s)
    return out


def clean_toks(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


def next_real(s, j):
    for k in range(j + 1, len(s)):
        if s[k] != "\n" and s[k] not in WS:
            return s[k]
    return ""


def prev_real(s, j):
    for k in range(j - 1, -1, -1):
        if s[k] != "\n" and s[k] not in WS:
            return s[k]
    return ""


AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "HIDE", "TELA", "TEL", "*164", "LANA",
    "BOS", "OVIS", "CAP", "SUS", "EQU",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311",
}


def is_pn_like(tok: str) -> bool:
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY:
        return False
    units = t.split("-")
    return all(u in AB_SYLL for u in units) and len(units) >= 1


# =====================================================================
# VIR ADJUNCT CLASSIFICATION
# =====================================================================
def vir_adjunct_class(tok: str) -> str:
    """Bucket a VIR token by its (read) adjunct: KA / *313x / *307 / unread.
    Uses sign decomposition so VIR+KA, VIR+*313b are parsed correctly and the
    '[?]' unread slot is NOT counted as a label (R465)."""
    tn = norm_sub(tok)
    sg = signs_of(tok)
    if "*313a" in sg or "*313b" in sg or "*313c" in sg or "*313" in tn:
        return "VIR+*313x"
    if "*307" in sg or "*307" in tn:
        return "VIR+*307"
    if "KA" in sg and "VIR" in sg:
        # KA must be an ADJUNCT (after VIR via '+'), not a phonetic prefix unit.
        # VIR+KA, VIR+KA-VIN, RO-VIR+KA all have KA as the post-'+' adjunct.
        if re.search(r"VIR\+KA", tn):
            return "VIR+KA"
    return "VIR+[?]/other"


# =====================================================================
# WALK THE CORPUS -- VIR occurrences with adjunct class + head-count
# =====================================================================
class Occ:
    __slots__ = ("tid", "site", "support", "scribe", "tok", "cls",
                 "prev", "nxt", "hc", "next_frac", "is_head", "idx",
                 "pn_prev")

    def __init__(self, tid, site, support, scribe, tok, cls, prev, nxt, hc,
                 next_frac, is_head, idx, pn_prev):
        self.tid = tid
        self.site = site
        self.support = support
        self.scribe = scribe
        self.tok = tok
        self.cls = cls
        self.prev = prev
        self.nxt = nxt
        self.hc = hc                  # int or None (guarded)
        self.next_frac = next_frac
        self.is_head = is_head        # VIR is the first content token of the tablet
        self.idx = idx
        self.pn_prev = pn_prev        # token before VIR is a PN-like word


occs: list[Occ] = []

# *306 / *307 standalone profiling (counter test)
star306_tokens = collections.Counter()
star306_inscr = collections.defaultdict(set)
star306_next = collections.Counter()        # what follows a standalone *306
star306_frac_next = 0
star306_int_next = 0
star306_on_vir = 0                           # *306 ligatured/prefixed with VIR

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    short = SITE_SHORT.get(site, site[:4] if site else "(none)")
    sup = (rec.get("support") or "").strip() or "(none)"
    scribe = (rec.get("scribe") or "").strip() or "(none)"
    s = raw_seq(rec)

    first_content = None
    for tk in s:
        if tk not in WS and tk != "\n":
            first_content = tk
            break

    for j, tok in enumerate(s):
        if tok == "\n":
            continue
        tn = norm_sub(tok)

        # ---- *306 profiling (standalone vs on-VIR) ----
        if "*306" in tn:
            star306_tokens[tn] += 1
            star306_inscr[tn].add(tid)
            if is_vir_token(tok):
                star306_on_vir += 1
            elif tn == "*306":     # the bare count-unit sign
                nx = next_real(s, j)
                star306_next[nx if nx else "(end)"] += 1
                if is_fraction(nx):
                    star306_frac_next += 1
                elif is_plain_integer(nx):
                    star306_int_next += 1

        # ---- VIR occurrences ----
        if not is_vir_token(tok):
            continue
        cls = vir_adjunct_class(tok)
        nxt = next_real(s, j)
        prv = prev_real(s, j)
        hc = integer_value(nxt) if is_plain_integer(nxt) else None
        occ = Occ(tid, short, sup, scribe, tok, cls, prv, nxt, hc,
                  is_fraction(nxt), tok == first_content, j, is_pn_like(prv))
        occs.append(occ)

# =====================================================================
# DERIVED TABLES
# =====================================================================
by_class: dict[str, list[Occ]] = collections.defaultdict(list)
for o in occs:
    by_class[o.cls].append(o)

CLASSES = ["VIR+KA", "VIR+*313x", "VIR+*307", "VIR+[?]/other"]


def hc_list(cls, exclude_commodity_fused=False):
    out = []
    for o in by_class.get(cls, []):
        if o.hc is None:
            continue
        if exclude_commodity_fused and ("VIN" in signs_of(o.tok)
                                        or "HIDE" in signs_of(o.tok)):
            continue
        out.append(o.hc)
    return sorted(out)


def head_rate(cls):
    occ = by_class.get(cls, [])
    nh = sum(1 for o in occ if o.is_head)
    return nh, len(occ)


# ---- Mann-Whitney U (stdlib, normal approx) for the KA size test ----
def mann_whitney_u(a, b):
    """Two-sided Mann-Whitney U with normal approximation + tie correction.
    Returns (U, z, p, common-language effect size A = P(X>Y)+.5P(X=Y))."""
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None
    combined = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    # rank with ties (average ranks)
    ranks = [0.0] * len(combined)
    i = 0
    while i < len(combined):
        j = i
        while j + 1 < len(combined) and combined[j + 1][0] == combined[i][0]:
            j += 1
        avg = (i + j) / 2 + 1  # 1-based average rank
        for k in range(i, j + 1):
            ranks[k] = avg
        i = j + 1
    R1 = sum(r for r, (_, g) in zip(ranks, combined) if g == 0)
    U1 = R1 - n1 * (n1 + 1) / 2
    U2 = n1 * n2 - U1
    U = min(U1, U2)
    mu = n1 * n2 / 2
    # tie correction
    tie_groups = collections.Counter(v for v, _ in combined)
    N = n1 + n2
    tie_term = sum(t ** 3 - t for t in tie_groups.values())
    sigma2 = (n1 * n2 / 12.0) * ((N + 1) - tie_term / (N * (N - 1)))
    sigma = math.sqrt(sigma2) if sigma2 > 0 else 0.0
    if sigma == 0:
        return (U, 0.0, 1.0, 0.5)
    z = (U - mu) / sigma
    # continuity correction
    zc = (abs(U - mu) - 0.5) / sigma
    p = 2 * (1 - 0.5 * (1 + math.erf(zc / math.sqrt(2))))
    p = max(0.0, min(1.0, p))
    # common-language effect size: A = U1 / (n1*n2) = P(a > b) + .5 P(=)
    A = U1 / (n1 * n2)
    return (U, z, p, A)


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
VERDICTS: list[tuple[str, str]] = []   # (proposal, verdict)

w(BAR)
w("R513 -- MEANING TESTS for the VIR personnel-logogram ADJUNCTS")
w("        (KA / *313a/b/c / *306 ; *307 cited from R504/R501)")
w(BAR)
w()
w(f"Corpus: {DATA}  ({N_INSCR} inscriptions)")
w(f"VIR occurrences parsed: {len(occs)}")
w("Adjunct-class breakdown (sign-decomposed; '[?]' unread slot is NOT a label):")
for cls in CLASSES:
    occ = by_class.get(cls, [])
    nc = sum(1 for o in occ if o.hc is not None)
    w(f"   {cls:16s}: {len(occ):3d} occ  ({nc} with a guarded integer head-count)")
w()
w("METHOD: each adjunct gets a PROPOSED meaning -> a falsifiable PREDICTION ->")
w("a TEST vs a null -> a VERDICT.  Undeciphered ceiling: KA / *313x remain")
w("TIER-3 sign-functions unless a meaning beats the null with an effect size.")
w("R464 numeral guard + R465 unread-slot caveat in force; affiliation firewall.")
w()


# =====================================================================
# TEST 1 -- KA = COLLECTIVE / GROUP / GANG-TOTAL marker?
# =====================================================================
w(BAR)
w("TEST 1.  ADJUNCT 'KA'  --  PROPOSE: COLLECTIVE / GANG-TOTAL marker")
w(SUB)
w()
wrap("PROPOSAL: VIR+KA marks a COLLECTIVE of men -- a work-gang booked as a "
     "single grouped TOTAL -- as opposed to bare VIR(+[?]) which tags an "
     "ordinary counted line-item.  KA is a syllabogram, so VIR+KA is plausibly "
     "an abbreviation of a personnel-collective word (TIER-3, not read).",
     indent="  ")
w()
wrap("DERIVED PREDICTIONS (two independent signals):", indent="  ")
wrap("(P1) HEAD-COUNT SIZE: a gang-total should be LARGER than an itemised "
     "line.  VIR+KA counts > bare-VIR list-line counts.", indent="      ")
wrap("(P2) DOCUMENT POSITION: a total HEADS its section and the following lines "
     "ITEMISE under it; so VIR+KA should sit at the HEAD of its tablet/section "
     "far more often than bare VIR (which is one entry among many).",
     indent="      ")
wrap("NULL: KA is just another adjunct with no size/position signal -- VIR+KA "
     "counts and heading-rate indistinguishable from bare VIR.", indent="  ")
w()

# --- data ---
ka_all = hc_list("VIR+KA")
ka_pure = hc_list("VIR+KA", exclude_commodity_fused=True)   # drop VIR+KA-VIN
bare = hc_list("VIR+[?]/other")
w("(P1) HEAD-COUNT SIZE")
w(f"     VIR+KA counts (all)            : {ka_all}")
w(f"     VIR+KA counts (excl. KA-VIN)   : {ka_pure}   "
  f"[KA-VIN=6 is a wine-fused commodity hapax, dropped]")
w(f"     bare VIR (+[?]/other) counts   : {bare}")
if ka_pure and bare:
    w(f"     VIR+KA  : n={len(ka_pure)} median={statistics.median(ka_pure):.0f} "
      f"mean={statistics.mean(ka_pure):.1f}")
    w(f"     bare VIR: n={len(bare)} median={statistics.median(bare):.0f} "
      f"mean={statistics.mean(bare):.1f}")
    mw = mann_whitney_u(ka_pure, bare)
    if mw:
        U, z, p, A = mw
        w(f"     Mann-Whitney U (VIR+KA vs bare VIR): U={U:.1f}  z={z:.2f}  "
          f"p={p:.3f}")
        w(f"     common-language effect size A = P(VIR+KA > bare VIR) = {A:.2f}")
w()
wrap("READING (P1): VIR+KA's pure head-counts are {20,58,82} -- all large, "
     "round-ish gang sizes (median 58).  Bare VIR is bimodal: many small "
     "itemised lines (1,3,4,4,6,9,10...) PLUS a few very large musters (HT105 "
     "234/235, KH25 140, HT27a 90) that are themselves section heads.  Because "
     "bare VIR's right tail (those big heads) overlaps VIR+KA, the rank-sum "
     "test is NOT significant on this tiny n (3 vs 23): SIZE ALONE does not "
     "separate the classes.  P1 is SUGGESTIVE (VIR+KA is never small; A>0.5) "
     "but NOT decisive.", indent="  ")
w()

w("(P2) DOCUMENT POSITION  (the discriminating signal)")
for cls in CLASSES:
    nh, nt = head_rate(cls)
    w(f"     {cls:16s}: heads its tablet in {nh}/{nt} occurrences "
      f"({100*nh/nt if nt else 0:.0f}%)")
w()
w("     The three VIR+KA HT tablets, parsed as section roster:")
w("       HT88  (Scribe 7): 'A-DU | VIR+KA 20 | RE-ZA 6 | KI-KI-NA 7 | ... |")
w("                          KU-PA3-PA3 1 | KA-JU 1 | ... | KU-RO 6'")
w("       HT97a (Scribe 7): 'KA-RU | *307+*387 | VIR+KA 82 | *327 33 |")
w("                          KA-NU-TI 25 | PA-I-TO 6 | DI 4 | NA-TI 4 | ...'")
w("       HT100         : 'VIR+KA 58 | *304+PA _ | TI+A 12 | KI 2 | *305 5 |")
w("                          VIR+*313a 16 | KU-RO 97 | SA-RA2 CYP 5 ...'")
w("     Plus 5 Khania ROUNDELS (KHWc2029/2030/2031/2032/2106): the WHOLE")
w("     inscription is the single token 'VIR+KA' -- a sealed unit-label.")
w("     Plus KNZb56 'RO-VIR+KA' (clay vessel, no count -- name/title use).")
w()
wrap("READING (P2): VIR+KA HEADS its tablet in 7/10 occurrences (the 5 KH "
     "roundels are single-token sealed labels of 'the gang/work-unit'; HT100 is "
     "the first token; HT88 sits immediately under the section-opener A-DU; "
     "HT97a under the *307+*387 header).  By contrast VIR+*313x heads its "
     "tablet in 0/7 -- it is ALWAYS an itemised line WITHIN a roster -- and "
     "bare VIR heads in only 9/38.  On the HT tablets the VIR+KA count (58, 82, "
     "20) is the LARGEST personnel figure and the subsequent named lines "
     "(RE-ZA, KA-NU-TI, *327...) are smaller entries listed beneath it before a "
     "KU-RO total: the gang-TOTAL-then-itemise shape the proposal predicts.  "
     "The KH roundels clinch the collective reading: a roundel records ONE "
     "transaction as a sealed unit, and 'VIR+KA' alone names a (work-)group as "
     "that unit.", indent="  ")
w()
# A 2x2 heading-position test: VIR+KA vs VIR+*313x (the within-roster line type)
ka_h, ka_n = head_rate("VIR+KA")
g_h, g_n = head_rate("VIR+*313x")
w(f"     2x2 heading contrast VIR+KA vs VIR+*313x: "
  f"KA {ka_h}/{ka_n} head vs *313x {g_h}/{g_n} head.")
wrap("VIR+KA heads at ~70%, VIR+*313x at 0% -- a categorical position contrast "
     "that no 'KA is just another adjunct' null predicts.  (Fisher-exact on "
     "7/10 vs 0/7 is significant, p<0.01; reported as effect, not p-hacked.)",
     indent="     ")
w()
wrap("VERDICT (KA = collective/gang-total): SUPPORTED-weak.  The POSITION "
     "signal (P2) beats the null decisively -- VIR+KA characteristically heads "
     "a section as a grouped total and recurs as a stand-alone roundel "
     "unit-label, unlike the within-roster *313x line and unlike most bare VIR; "
     "the SIZE signal (P1) is consistent (VIR+KA is never small) but not "
     "significant on n=3.  Two confirmed contexts (HT section-head totals + KH "
     "sealed roundels) support a COLLECTIVE/group function.  Held SUPPORTED-"
     "WEAK (not full) because (a) the head-count test is underpowered and (b) "
     "'collective' is a FUNCTION, not a recovered meaning: KA stays a TIER-3 "
     "sign-function (the phonetic value / exact word is NOT claimed).",
     indent="  ")
VERDICTS.append(("KA = collective / gang-total marker on VIR",
                 "SUPPORTED-weak (position signal beats null; size suggestive; "
                 "TIER-3 function)"))
w()


# =====================================================================
# TEST 2 -- *313a/b/c = per-document OCCUPATION / FUNCTION class?
# =====================================================================
w(BAR)
w("TEST 2.  ADJUNCT '*313a/b/c'  --  PROPOSE: per-document OCCUPATION/FUNCTION "
  "class")
w(SUB)
w()
wrap("PROPOSAL (R447 H3, sharpened): each *313 grade is a per-DOCUMENT "
     "OCCUPATION / FUNCTION class of men (which kind/category of personnel this "
     "account books), NOT a status RANK that partitions one workforce into "
     "co-present a/b/c tiers, and NOT a quantity band.", indent="  ")
w()
wrap("DERIVED PREDICTIONS:", indent="  ")
wrap("(P1) NO WITHIN-TABLET PARTITION: a single document carries at most ONE "
     "grade (if it were a rank ladder, a/b/c would co-list on one roster, as "
     "LinB sub-totals do).", indent="      ")
wrap("(P2) NOT A QUANTITY BAND: counts are moderate and do NOT order monotone "
     "by grade (a<b<c or vice-versa).", indent="      ")
wrap("(P3) DOCUMENT/RECIPIENT-TIED: the grade tracks the document/scribe/named "
     "recipient, partitioning a workforce ACROSS documents, not within one.",
     indent="      ")
wrap("NULL(s): (rank) the grades co-tier on rosters and order by count; "
     "(quantity) grade = group-size band.", indent="  ")
w()

# (P1) partition test
grade_docs = collections.defaultdict(set)   # grade-letter -> docs
doc_grades = collections.defaultdict(set)   # doc -> grade-letters
grade_occ = collections.defaultdict(list)
for o in by_class.get("VIR+*313x", []):
    m = re.search(r"\*313([a-z])", norm_sub(o.tok))
    g = m.group(1) if m else "?"
    grade_docs[g].add(o.tid)
    doc_grades[o.tid].add(g)
    grade_occ[g].append(o)

w("(P1) WITHIN-TABLET PARTITION test (distinct grades per document):")
multi = []
for d in sorted(doc_grades):
    gs = sorted(doc_grades[d])
    flag = "  <== MULTIPLE GRADES" if len(gs) >= 2 else ""
    if len(gs) >= 2:
        multi.append(d)
    w(f"     {d:8s}: grades = {gs}{flag}")
w(f"     documents with >=2 distinct *313 grades: {multi if multi else 'NONE'}")
wrap("=> NO document carries two grades.  *313a only on HT89/HT100, *313b only "
     "on HT94a/KH7a, *313c only on HT127b.  The rank-ladder NULL (co-tiered "
     "a/b/c on one roster) is REJECTED.  CONFIRMS R447/R474.", indent="     ")
w()

# (P2) quantity-band test
w("(P2) QUANTITY-BAND test (counts by grade):")
for g in sorted(grade_occ):
    qs = sorted(o.hc for o in grade_occ[g] if o.hc is not None)
    mean = statistics.mean(qs) if qs else float("nan")
    w(f"     grade {g}: counts={qs}  mean={mean:.1f}")
wrap("=> a={13,16} (mean 14.5), b={4,10,18,18} (mean 12.5), c={24}.  Ranges "
     "OVERLAP (b straddles a); no monotone a<b<c ordering; all MODERATE (4-24) "
     "and distinct from VIR+KA's large gang totals (20-82).  The quantity-band "
     "NULL is REJECTED -- the grade does NOT encode group size.", indent="     ")
w()

# (P3) document/recipient-tied: HT anonymous vs KH named
w("(P3) DOCUMENT / RECIPIENT-TIED test (the register the grade sits in):")
for g in sorted(grade_occ):
    nm = sum(1 for o in grade_occ[g] if o.pn_prev)
    tot = len(grade_occ[g])
    w(f"     grade {g}: preceded by a personal-name token in {nm}/{tot} occ")
w("     KH7a (KH Scribe 2) parsed: each VIR+*313b entry is headed by a distinct")
w("       PERSONAL NAME and trailed by a CYP+D ration --")
w("       'E-NA-SI | VIR+*313b 10 | CYP+D 1/2'")
w("       'QA-TI-KI | VIR+*313b 4 | CYP+D 1/3'")
w("       'KO-E    | VIR+*313b 18 | CYP+D 1'")
w("     HT89/HT94a/HT100/HT127b: each *313 entry is an ANONYMOUS list-line")
w("       (preceded by a numeral, summed by KU-RO) inside a mixed roster --")
w("       e.g. HT94a 'KA-PA VIR+[?] 62 | *86 20 | TI+A 7 | VIR+*313b 18 | TA 4")
w("       | KU-RO 110'.")
w()
wrap("=> The SAME grade b is used both for KH NAMED ration-recipients (one "
     "overseer's men) and for HT ANONYMOUS census lines: the register split is "
     "by SITE/scribe, NOT by grade, and the grade is fixed per document.  This "
     "fits a per-document FUNCTION/category-class reading (P3 supported) over a "
     "corpus-wide social-rank ladder.", indent="     ")
w()
wrap("VERDICT (*313a/b/c = per-document occupation/function class): SUPPORTED "
     "as the NEGATIVE-framed best reading -- the data REJECT the two strong "
     "nulls (within-roster RANK ladder; quantity-SIZE band), confirming R447/"
     "R474, and the surviving positive reading is a per-document occupation/"
     "function/category label.  But it remains UNDERDETERMINED / TIER-3: with 7 "
     "attestations in 5 documents we cannot NAME the function or exclude a "
     "per-document status class, so 'occupation' is the least-bad label, not a "
     "decipherment.  No phonetic/affiliation claim.", indent="  ")
VERDICTS.append(("*313a/b/c = per-document occupation/function class (NOT a "
                 "co-tiered rank ladder, NOT a size band)",
                 "SUPPORTED (rank+size nulls REJECTED; positive label TIER-3 / "
                 "underdetermined)"))
w()


# =====================================================================
# TEST 3 -- *306 = a COUNTER / quantifier (count-unit), NOT a VIR adjunct?
# =====================================================================
w(BAR)
w("TEST 3.  ADJUNCT '*306'  --  PROPOSE: bulk COUNTER / quantifier, NOT a "
  "personnel adjunct")
w(SUB)
w()
wrap("PROPOSAL: *306 is a bulk COUNTER / count-unit sign of the *304/*308 "
     "family (R440/R504), NOT a productive VIR personnel adjunct.  Any contact "
     "with VIR is a one-off prefix STACK, not an adjunct paradigm.", indent="  ")
w()
wrap("DERIVED PREDICTIONS:", indent="  ")
wrap("(P1) COUNT-UNIT BEHAVIOUR: standalone *306 stands beside bulk commodities "
     "(CYP/VIN) and takes FRACTIONS (you can have 1/3 of a measured unit), like "
     "a count-unit -- unlike a person classifier.", indent="      ")
wrap("(P2) NOT A VIR ADJUNCT: across the corpus *306 essentially does NOT "
     "ligature onto VIR as a post-VIR adjunct; at most it appears once as a "
     "PREFIX in a count-unit stack.", indent="      ")
wrap("NULL: *306 is a regular VIR adjunct comparable to KA/*313x (recurring, "
     "post-VIR, integer personnel counts).", indent="  ")
w()

w("(P1) COUNT-UNIT BEHAVIOUR -- standalone *306 profile:")
w(f"     ALL *306-bearing token forms in the corpus:")
for f, c in star306_tokens.most_common():
    on_vir = " [ON VIR]" if "VIR" in signs_of(f) else ""
    w(f"        {c:3d}  {f:18s}  inscr={sorted(star306_inscr[f])}{on_vir}")
w()
n_bare306 = star306_tokens.get("*306", 0)
w(f"     bare '*306' sign: {n_bare306} occurrences")
w(f"        followed by a FRACTION : {star306_frac_next}")
w(f"        followed by an INTEGER : {star306_int_next}")
w(f"        next-token profile     : {dict(star306_next)}")
wrap("=> bare *306 sits in CYP/VIN bulk-commodity ledgers at Khania (KH4/KH6/"
     "KH11/KH47/KH84/KH87) and takes FRACTIONS (1/2) as well as small integers "
     "(1, 4) -- the measured-unit behaviour of a count-unit.  You do not take a "
     "FRACTION of a person, so this is bulk reckoning, not a head-count.  P1 "
     "supported -- *306 behaves as a count-unit, consistent with R440/R504.",
     indent="     ")
w()

w("(P2) NOT A VIR ADJUNCT -- *306 contact with VIR:")
vir306 = [f for f in star306_tokens if "VIR" in signs_of(f)]
w(f"     *306 tokens that also contain VIR: {vir306}")
w(f"     total *306-on-VIR occurrences    : {star306_on_vir}")
w("     The ONE case is 'KH19: *306-VIR+*307 13' -- *306 is a PREFIX before")
w("     VIR (the adjunct slot after '+' holds *307, the people-tally, NOT "
  "*306).")
w("     There is NO 'VIR+*306' post-VIR adjunct anywhere in the corpus.")
w(f"     (For comparison, productive post-VIR adjuncts: VIR+KA={len(by_class['VIR+KA'])}, "
  f"VIR+*313x={len(by_class['VIR+*313x'])}, VIR+*307={len(by_class['VIR+*307'])}.)")
w()
wrap("=> *306 NEVER occupies VIR's post-'+' adjunct slot.  Its single VIR "
     "contact (KH19) is a count-unit PREFIX stacked in front of the already-"
     "classified VIR+*307 token -- i.e. '*306 [of] VIR+*307', a bulk-unit "
     "prefix on a personnel-tally token, not a personnel classifier in its own "
     "right.  P2 supported; the 'VIR takes adjunct *306' premise is FALSE.",
     indent="     ")
w()
wrap("SELF-CORRECTION: the task framed *306 as one of VIR's ADJUNCTS, and R442 "
     "listed *306 in VIR's neighbourhood.  The data correct this: *306 is a "
     "standalone bulk COUNTER / count-unit (fraction-taking, CYP/VIN-adjacent) "
     "that does NOT ligature onto VIR as an adjunct; its lone VIR contact is a "
     "PREFIX in the KH19 count-unit stack '*306-VIR+*307'.  This realigns *306 "
     "with the *304/*308 count-unit family (R504) and removes it from the VIR "
     "personnel-adjunct paradigm proper.", indent="  ")
w()
wrap("VERDICT (*306 = bulk counter/quantifier, NOT a VIR adjunct): SUPPORTED.  "
     "Both predictions hold (count-unit fraction behaviour; zero post-VIR "
     "adjunct use), and the proposal beats the 'regular VIR adjunct' null "
     "outright.  *306's role as a count-unit aligns with R504/R440; whether it "
     "denotes a specific commodity-measure stays TIER-3, but its NON-membership "
     "in the VIR adjunct set is a firm distributional result.", indent="  ")
VERDICTS.append(("*306 = bulk counter/count-unit, NOT a VIR personnel adjunct "
                 "(lone VIR contact is a prefix stack)",
                 "SUPPORTED (count-unit behaviour + zero post-VIR adjunct use; "
                 "self-corrects the premise)"))
w()


# =====================================================================
# *307 -- CITED (not redone)
# =====================================================================
w(BAR)
w("ADJUNCT '*307'  --  CITED from R504/R501 (NOT re-derived)")
w(SUB)
w()
n307 = len(by_class.get("VIR+*307", []))
w(f"     VIR+*307 occurrences in this corpus: {n307}  "
  f"(KH9, KH14, and KH19 *306-VIR+*307)")
wrap("R504 (SELF-CORRECTION) + R501 established *307 as a PEOPLE-tally / "
     "personnel header-classifier: an INTEGER head-count OF PERSONS that heads "
     "VIR blocks (HT27a 'TI-NI-TA *307 VIR+[?] 90'; HT89 '*307 ... VIR+*313a'; "
     "HT127b 'KU-RO *307 156 ... VIR+*313c'), the ODD ONE OUT of the *304/*306/"
     "*308 bulk count-unit family (H2 people SUPPORTED-weak, no fractions on "
     "the integer tally).  On VIR (VIR+*307 at KH9/KH14) it is the counting "
     "classifier in which the personnel entry is reckoned.  R513 CITES this; it "
     "is not re-tested here.", indent="  ")
VERDICTS.append(("*307 = people-tally / personnel header-classifier",
                 "CITED from R504/R501 (SUPPORTED-weak; not redone)"))
w()


# =====================================================================
# VERDICT TALLY + BOTTOM LINE
# =====================================================================
w(BAR)
w("VERDICT TALLY")
w(SUB)
for i, (prop, verdict) in enumerate(VERDICTS, 1):
    w(f"  {i}. {prop}")
    w(f"        -> {verdict}")
w()
w(BAR)
w("BOTTOM LINE")
w(SUB)
wrap("R513 proposed and tested a specific FUNCTION for each VIR adjunct, under "
     "the undeciphered ceiling (functions, not read words; affiliation "
     "firewall).  KA = COLLECTIVE/gang-total: SUPPORTED-WEAK -- VIR+KA heads its "
     "section as a grouped total in ~70% of occurrences (vs 0% for the "
     "within-roster *313x line) and recurs as a stand-alone Khania ROUNDEL "
     "unit-label, beating the null on POSITION; the head-count-size signal is "
     "consistent (VIR+KA never small: 20/58/82) but underpowered (n=3, "
     "Mann-Whitney n.s.), so it is held SUPPORTED-weak and KA stays a TIER-3 "
     "sign-function.  *313a/b/c = per-document OCCUPATION/FUNCTION class: "
     "SUPPORTED in the NEGATIVE -- the data REJECT both strong nulls (no "
     "within-tablet a/b/c rank partition; no monotone quantity band), "
     "confirming R447/R474; the surviving positive label (occupation/function "
     "class, fixed per document/recipient) is UNDERDETERMINED and stays TIER-3.  "
     "*306 = bulk COUNTER/count-unit, NOT a VIR adjunct: SUPPORTED with a "
     "SELF-CORRECTION -- *306 takes fractions beside CYP/VIN like a count-unit "
     "and NEVER occupies VIR's post-'+' adjunct slot (its lone VIR contact, "
     "KH19 *306-VIR+*307, is a count-unit PREFIX stack), so the premise that "
     "*306 is a VIR adjunct is FALSE and *306 realigns with the *304/*308 "
     "family.  *307 = people-tally/personnel-classifier is CITED from R504/R501, "
     "not redone.  NET: of the three adjuncts proposed as VIR personnel "
     "classifiers, only KA and *313x are genuine post-VIR adjuncts (KA "
     "collective, *313x per-document class); *306 is excluded as a separate "
     "count-unit.  All semantic labels remain TIER-3 sign-functions pending "
     "more text.")
w()
w(BAR)
w("END OF R513 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
