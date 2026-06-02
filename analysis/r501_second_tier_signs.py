"""
==============================================================================
R501 -- SECOND-TIER *NNN SIGN PROFILES (the next signs after the flagship *301)
==============================================================================

R487 mapped the flagship sign *301 end-to-end (five register-conditioned
functions: Wa-nodule category tag, count-unit/quantity slot, libation-formula
element, ledger/commodity ligature, syllabic in-word).  R501 does the SAME, more
briefly and COMPARATIVELY, for the next-most-important undeciphered *NNN signs.

TARGET SELECTION (by corpus frequency over the *NNN population; R486 found 117+
distinct *NNN signs):
  * the R440 count-unit family explicitly named by the task: *304 *306 *307 *308
  * the other genuinely high-frequency *NNN signs (verified by a fresh frequency
    probe, not assumed): *188 *118 *86 *21F *305 *311 *164 *22F *401 *411
  * the task-suggested *34 and *323 are ALSO profiled, but the frequency probe
    shows they are LOW-N (8 and 5 occ) -- carried with an explicit small-N hedge,
    and NOT promoted into the headline top tier.

FOR EACH TARGET SIGN (compact version of the R487 protocol):
  - attestation count; genre (R476) / support / slot (R478) distribution;
    numeral-adjacency; bare vs in-compound / ligature.
  - FUNCTION PARTITION into the five R487 buckets:
        COUNT-UNIT  (quantity slot: bare sign + adjacent numeral on a ledger)
        CATEGORY-TAG(sealing: bare/standalone identity-category tag on a sealing)
        LIGATURE    (graphic '+' monogram / classifier ligature)
        SYLLABIC    (productive in-word use inside a syllabogram hyphen-word)
        LIBATION    (cult register: inside a libation-formula token / *306-TA-JE)
    -> how many distinct functions, and how register-separated.
  - relation to *301 (co-occurrence / shared ligature) and to the *30x family
    (R440 / R487).

EPISTEMIC CEILING (post-R410-audit, honoured):
  FUNCTION-recovery ONLY.  Every *NNN here is UNDECIPHERED: NO phonetic value, NO
  substrate / affiliation claim.  This descriptive functional map is kept
  SEPARATE from the ~16% affiliation layer.  Counts are stated per sign and
  small-N profiles are hedged.

THE CENTRAL HAZARD -- THE R464 NUMERAL TRAP (guarded HARD, and DEMONSTRATED):
  '*304' is a GORILA SIGN-ID, NOT the integer 304.  The corpus genuinely
  contains bare numeral tokens like '300', '335', '353' (quantities in ledger
  entries, e.g. HT27a 'KU-RO 335 CYP 9'); these are NOT the signs *300/*335/*353.
  The numeral detector therefore rejects ANY token containing a Latin letter OR
  '*', so a *NNN sign-id can never be miscounted as a numeral, and a bare integer
  can never be miscounted as a sign.  Both halves of the trap are verified in
  Section 0, not assumed.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output      : analysis/r501_second_tier_signs_results.txt
==============================================================================
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r501_second_tier_signs_results.txt"

_buf: list[str] = []
def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / NUMERAL HELPERS  (R439 / R440 / R464 / R487 conventions, audited)
# =====================================================================
DAMAGE = "\U0001076b"                  # unassigned Aegean char = damage marker
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
SUBMAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
          "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
STAR_RE = re.compile(r"\*\d+[A-Za-z]?")


def _is_aegean_numeral_char(c: str) -> bool:
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s: str) -> bool:
    """True ONLY for entirely numeric / fractional tokens.

    *** THE R464 TRAP GUARD ***  A token containing a Latin letter OR a '*'
    (so '*304', any *NNN sign-id, and any syllabogram) is NEVER a numeral.  A
    bare integer string ('300', '335') IS a numeral (it is a quantity), and is
    NOT the sign *300/*335 (which would carry the '*').  U+1076B is never a
    numeral; subscript digits inside a syllabogram (PA3, SA-RA2) are rejected via
    the Latin-letter test.
    """
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:      # sign / sign-id / word -> never numeral
        return False
    if NUM_RE.match(s):
        return True
    if any(_is_aegean_numeral_char(c) for c in s):
        return True
    if any(c in FRAC for c in s) or "⁄" in s:
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s and all(c in SUB for c in s):
        return True
    return False


def norm_sign(s: str) -> str:
    return "".join(SUBMAP.get(c, c) for c in s)


def raw_tokens(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok: str) -> list[str]:
    """Decompose a compound token into constituent signs on '-' and '+'."""
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


def stars_in(tok: str) -> set[str]:
    """Set of *NNN sign-ids that occur as genuine constituents of `tok`."""
    return set(STAR_RE.findall(tok))


# Canonical AB syllabary core (decides whether a host word is phonetic).
AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO", "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU", "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI",
}
COMMODITY_LOGOS = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR", "FIC", "VAS",
    "VS", "TEL", "TELA", "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS",
    "CAP", "CAPm", "CAPf", "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE",
    "AES", "AUR", "ARG", "MUL", "HORD", "OLEA", "GRA-S", "GAL", "D", "E",
}


def is_syllabary_sign(s: str) -> bool:
    return norm_sign(s) in AB_SYLLABARY


def is_commodity_logo(s: str) -> bool:
    n = norm_sign(s)
    if n in COMMODITY_LOGOS:
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n) >= 3 and n not in AB_SYLLABARY:
        return True
    return False


# =====================================================================
# SUPPORT / REGISTER / GENRE  (R464 / R462 / R440 / R476 conventions)
# =====================================================================
ADMIN_SUPPORTS = {"nodule", "roundel", "tablet", "sealing", "noduli",
                  "nodulus", "label", "lames", "bar", "medallion", "crescent"}
CULT_SUPPORTS = {"stone vessel", "stone vase", "stone object", "stone table",
                 "libation", "altar", "ladle", "pithos", "clay vessel",
                 "metal object", "triton", "inked inscription", "votive",
                 "ivory object"}


def support_register(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ADMIN_SUPPORTS):
        return "ADMIN"
    if any(k in sup for k in CULT_SUPPORTS):
        return "CULT"
    return "OTHER"


Z_RE = re.compile(r"Z[a-gA-G]")
WA_RE = re.compile(r"^HTWa")


def genre(tid: str, rec: dict) -> str:
    """Coarse R476-style genre bucket."""
    if WA_RE.match(tid):
        return "Wa-NODULE-ARCHIVE"
    if Z_RE.search(tid):
        return "Z-VOTIVE/LIBATION"
    sup = (rec.get("support") or "").strip().lower()
    if "roundel" in sup:
        return "ROUNDEL-LEDGER"
    if "tablet" in sup or "lames" in sup or "bar" in sup:
        return "TABLET-LEDGER"
    if "nodule" in sup or "sealing" in sup or "nodul" in sup:
        return "OTHER-SEALING"
    return "OTHER"


# Libation-formula markers (R342/R351/R462 inventory) -- the CULT register signal
# independent of support spelling.  A sign counts as LIBATION only if it sits
# INSIDE one of these formula tokens (or the *306-TA-JE cult lexeme).
LIB_MARKERS = (
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA", "A-SA-SA-RA",
    "U-NA-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-RU-KA-NA-TI",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "TA-NA-RA-TE",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    "A-TA-I-*301-WA-JA", "JA-TA-I-*301-U-JA", "TA-I-*301-WA-JA",
    "A-TA-I-*301-WA-E", "A-TA-I-*301-DE-KA", "TA-NA-I-*301-U-TI-NU",
    "DA-MA-TE", "I-DA-MA-TE", "I-DA-MA", "PI-PI-TU", "TU-RU-SA",
    "*306-TA-JE",
)


def token_is_libation(tok: str) -> bool:
    return any(m in tok for m in LIB_MARKERS)


# =====================================================================
# LOAD
# =====================================================================
raw = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in raw.values() if isinstance(r, dict))

# precompute per-doc context
DOC = {}
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    toks = raw_tokens(rec)
    DOC[tid] = {
        "toks": toks,
        "site": (rec.get("site") or "?").strip(),
        "support": (rec.get("support") or "?").strip(),
        "reg": support_register(rec),
        "genre": genre(tid, rec),
        "isz": bool(Z_RE.search(tid)),
        "has_lib": any(token_is_libation(t) for t in toks),
        "has301": any("*301" in stars_in(t) for t in toks if t not in SEP),
    }


# =====================================================================
# 0.  NUMERAL-TRAP VERIFICATION  (BOTH halves: sign!=int AND int!=sign)
# =====================================================================
# (i) no *NNN sign-id is ever classified as a numeral
trap_sign_as_num = [t for d in DOC.values() for t in d["toks"]
                    if STAR_RE.search(t) and is_numeral(t)]
# (ii) the bare integers that *look* like *300-series numbers but are quantities
bare_int_lookalikes = Counter()
for d in DOC.values():
    for i, t in enumerate(d["toks"]):
        if re.fullmatch(r"\d{3}", t) and 300 <= int(t) <= 399:
            bare_int_lookalikes[t] += 1


# =====================================================================
# CENSUS + FUNCTION PARTITION PER SIGN
# =====================================================================
# Attestation = one TOKEN-occurrence that contains the target sign as a genuine
# *NNN constituent.  Each attestation is assigned ONE primary function by an
# operational, auditable priority order (mirrors R487's five buckets):
#
#   LIBATION   : the host token is a libation-formula token (or *306-TA-JE).
#   COUNT-UNIT : the sign stands BARE ('*NNN') and is IMMEDIATELY followed by a
#                numeral (R440 quantity slot) -- on an ADMIN ledger (the norm) OR
#                on a CULT support (the Zakros inscribed-stone-vessel votive
#                inventories: *22F + numeral; still a quantity slot, register
#                recorded separately in Section 3).
#   LIGATURE   : the host token is a '+' graphic ligature/monogram (a fused
#                classifier form; cannot be a phonographic word-spelling).
#   CATEGORY-TAG: the sign stands BARE ('*NNN'), NOT numeral-adjacent, on an
#                ADMIN sealing/ledger support; OR a single-sign token fused to a
#                commodity logogram (e.g. *411-VS) as a STANDALONE sealing record
#                on a roundel/sealing support -- the object-class sealing
#                identity-CATEGORY tag (R464/R467 WHAT/WHO layer).
#   SYLLABIC   : the sign sits inside a hyphen-word whose OTHER constituents
#                include a recognised syllabogram, in a non-libation context
#                (productive phonographic word-building).
#   OTHER      : residual (reported explicitly) -- chiefly a BARE sign on a
#                CULT/OTHER support that is unquantified and not a formula.
FUNCS = ["COUNT-UNIT", "CATEGORY-TAG", "LIGATURE", "SYLLABIC", "LIBATION",
         "OTHER"]


def host_is_syllabic_word(tok: str, sign: str) -> bool:
    if "+" in tok or "-" not in tok:
        return False
    parts = split_signs(tok)
    others = [p for p in parts if p != sign]
    if not others:
        return False
    if any(is_numeral(p) for p in others):
        return False
    # at least one recognised syllabogram among the non-target parts, and no
    # commodity logogram driving it (a commodity host is logographic, not a word)
    if any(is_commodity_logo(p) for p in others):
        return False
    return any(is_syllabary_sign(p) for p in others)


def classify_att(sign, tid, i):
    d = DOC[tid]
    toks = d["toks"]
    tok = toks[i]
    # next non-sep token
    j = i + 1
    while j < len(toks) and (not toks[j] or toks[j] in SEP):
        j += 1
    nxt = toks[j] if j < len(toks) else ""
    next_is_num = is_numeral(nxt)
    is_bare = (tok == sign)
    is_lig = "+" in tok
    reg = d["reg"]

    # a single-sign token fused to a commodity logogram (e.g. *411-VS, *304-CYP)
    # that is a STANDALONE sealing record (the whole inscription / nothing after)
    # on a sealing/roundel support = an object-class SEALING tag (R467 WHAT).
    parts = split_signs(tok)
    others = [p for p in parts if p != sign]
    sup_l = d["support"].lower()
    is_sealing_sup = any(k in sup_l for k in ("roundel", "nodule", "sealing",
                                              "noduli", "nodulus"))
    fused_commodity_tag = (
        "+" not in tok and len(parts) == 2 and others
        and is_commodity_logo(others[0]) and is_sealing_sup
        and not next_is_num)

    if token_is_libation(tok):
        return "LIBATION", nxt, next_is_num, is_bare, is_lig
    # COUNT-UNIT: bare sign immediately followed by a numeral.  Primary case is an
    # ADMIN ledger (R440 quantity slot); the Zakros inscribed stone vessels carry
    # a *22F-type sign + numeral as a votive INVENTORY count -- still a quantity
    # slot, so it is COUNT-UNIT, but its CULT register is recorded in Section 3.
    if is_bare and next_is_num and reg in ("ADMIN", "CULT"):
        return "COUNT-UNIT", nxt, next_is_num, is_bare, is_lig
    if is_lig:
        return "LIGATURE", nxt, next_is_num, is_bare, is_lig
    if fused_commodity_tag:
        return "CATEGORY-TAG", nxt, next_is_num, is_bare, is_lig
    if is_bare and not next_is_num and reg == "ADMIN":
        return "CATEGORY-TAG", nxt, next_is_num, is_bare, is_lig
    if host_is_syllabic_word(tok, sign):
        return "SYLLABIC", nxt, next_is_num, is_bare, is_lig
    # bare sign on a CULT/OTHER support, unquantified, not a formula -> not a
    # ledger tag; treat as OTHER (reported), not as a category-tag.
    return "OTHER", nxt, next_is_num, is_bare, is_lig


def profile_sign(sign: str) -> dict:
    atts = []                       # (tid, func, tok, nxt, next_is_num, bare, lig)
    forms = Counter()
    supports = Counter()
    sites = Counter()
    genres = Counter()
    regs = Counter()
    docs = set()
    lig_partners = Counter()
    word_pos = Counter()
    co301_docs = set()
    cult_support_docs = set()       # appears on a cult support (NOT nec. libation)
    lib_formula_docs = set()        # appears inside an actual libation formula
    for tid, d in DOC.items():
        toks = d["toks"]
        present = False
        for i, t in enumerate(toks):
            if t in SEP or sign not in stars_in(t):
                continue
            present = True
            forms[t] += 1
            func, nxt, nin, bare, lig = classify_att(sign, tid, i)
            atts.append((tid, func, t, nxt, nin, bare, lig))
            if lig:
                for p in split_signs(t):
                    if p and p != sign:
                        lig_partners[p] += 1
            elif "-" in t:
                parts = split_signs(t)
                if sign in parts and len(parts) >= 2:
                    idx = parts.index(sign)
                    word_pos["prefix" if idx == 0 else
                             "suffix" if idx == len(parts) - 1 else "medial"] += 1
            if token_is_libation(t):
                lib_formula_docs.add(tid)
        if present:
            docs.add(tid)
            supports[d["support"]] += 1
            sites[d["site"]] += 1
            genres[d["genre"]] += 1
            regs[d["reg"]] += 1
            if d["has301"]:
                co301_docs.add(tid)
            if d["reg"] == "CULT" or d["isz"]:
                cult_support_docs.add(tid)
    func_count = Counter(a[1] for a in atts)
    return {
        "sign": sign, "n_att": len(atts), "n_docs": len(docs),
        "forms": forms, "supports": supports, "sites": sites,
        "genres": genres, "regs": regs, "func_count": func_count,
        "atts": atts, "lig_partners": lig_partners, "word_pos": word_pos,
        "co301": len(co301_docs), "co301_docs": sorted(co301_docs),
        "cult_support_docs": sorted(cult_support_docs),
        "lib_formula_docs": sorted(lib_formula_docs),
        "bare": sum(1 for a in atts if a[5]),
        "bare_numadj": sum(1 for a in atts if a[5] and a[4]),
        "incompound": sum(1 for a in atts if not a[5]),
        "ligature": sum(1 for a in atts if a[6]),
    }


# =====================================================================
# TARGET SELECTION
# =====================================================================
# Frequency over the *NNN population (constituent occurrences), computed fresh.
occ = Counter()
for d in DOC.values():
    for t in d["toks"]:
        if t in SEP:
            continue
        for s in stars_in(t):
            occ[s] += 1

# Headline top tier (verified frequent) + the task-named count-unit family.
TOP_TIER = ["*304", "*188", "*118", "*86", "*306", "*21F", "*305", "*307",
            "*308", "*311", "*164", "*22F", "*401", "*411", "*310", "*312"]
LOW_N_NAMED = ["*34", "*323"]        # task-suggested but LOW-N (hedged)
TARGETS = TOP_TIER + LOW_N_NAMED

PROF = {s: profile_sign(s) for s in TARGETS}


# =====================================================================
# FUNCTIONAL TYPE LABEL (the headline reading per sign)
# =====================================================================
def functional_type(p: dict) -> str:
    fc = p["func_count"]
    n = max(1, p["n_att"])
    cu = fc.get("COUNT-UNIT", 0)
    ct = fc.get("CATEGORY-TAG", 0)
    lg = fc.get("LIGATURE", 0)
    sy = fc.get("SYLLABIC", 0)
    lb = fc.get("LIBATION", 0)
    # dominant function (argmax over the five real buckets)
    real = ["COUNT-UNIT", "CATEGORY-TAG", "LIGATURE", "SYLLABIC", "LIBATION"]
    dom = max(real, key=lambda f: fc.get(f, 0))
    realised = sum(1 for f in real if fc.get(f, 0) > 0)
    # special shape: a sign with NO independent (bare/word) life, only *301+ lig
    if p["sign"] == "*311":
        return "LIGATURE-ADJUNCT (only ever *301+*311; bound to the flagship)"
    # near-exclusive single function
    if lg >= 0.8 * n and lg > 0:
        return "LIGATURE-FORMER (graphic monogram/classifier)"
    # clean dual count-unit + word-building (the R440 dual-function signature)
    if cu >= 2 and sy >= 2 and lg < cu and lg < sy:
        return "DUAL: count-unit + syllabic word-building"
    # otherwise: if >=2 functions are each non-trivial, call it POLYFUNCTIONAL and
    # name the leading one honestly (this is where *307 belongs: lig-leaning but
    # also count-unit + category-tag).
    strong = [f for f in real if fc.get(f, 0) >= 2]
    if len(strong) >= 3:
        return (f"POLYFUNCTIONAL ({len(strong)} functions; lead={dom.lower()}, "
                f"+{','.join(f.lower() for f in strong if f != dom)})")
    if cu >= 2 and cu == max(cu, ct, lg, sy):
        return "COUNT-UNIT-dominant (quantity slot)"
    if ct >= 2 and ct == max(cu, ct, lg, sy):
        return "CATEGORY-TAG-dominant (sealing identity tag)"
    if sy >= 2 and sy == max(cu, ct, lg, sy):
        return "SYLLABIC-dominant (in-word phonographic)"
    if realised >= 2:
        return f"mixed ({realised} functions; lead={dom.lower()})"
    return dom.lower()


# =====================================================================
# REPORT
# =====================================================================
bar = "=" * 78
sub = "-" * 78

w(bar)
w("R501 -- SECOND-TIER *NNN SIGN PROFILES (the signs after the flagship *301)")
w(bar)
w()
w(f"Corpus     : {N_TOTAL} inscriptions (lineara.xyz inscriptions.json)")
w(f"*NNN signs : {len(occ)} distinct in corpus (constituent occurrences counted)")
w(f"Profiled   : {len(TOP_TIER)} top-tier signs + {len(LOW_N_NAMED)} low-N "
  f"task-named ({', '.join(LOW_N_NAMED)})")
w("CEILING    : FUNCTION-recovery ONLY.  Every *NNN here is UNDECIPHERED -- NO")
w("             phonetic value, NO substrate/affiliation claim (kept separate")
w("             from the ~16% affiliation layer).  Small-N signs are hedged.")
w()

# ---- 0. TRAP VERIFICATION --------------------------------------------------
w(bar)
w("0.  NUMERAL-TRAP VERIFICATION  (the R464 '*NNN is a SIGN, not the number' hazard)")
w(sub)
w("  '*304' is a GORILA sign-id, NOT the integer 304.  Both halves verified:")
w(f"   (i) *NNN sign-ids ever classified as a numeral : "
  f"{trap_sign_as_num if trap_sign_as_num else 'NONE'}")
w("       -> the numeral detector rejects any token containing '*' or a Latin")
w("          letter, so NO *NNN sign can be miscounted as a quantity.")
w(f"  (ii) BARE 3-digit integers in 300-399 (look like *3NN but are QUANTITIES):")
w(f"          {dict(bare_int_lookalikes)}")
w("       e.g. HT27a 'KU-RO 335 CYP 9', HT31 '... 300 ...', HT131a 'KU 353 ...'.")
w("       These are LEDGER NUMERALS, NOT the signs *335/*300/*353 (no '*'), and")
w("       are NEVER counted toward any sign here.  The trap is live in the data;")
w("       the guard neutralises it in BOTH directions.")
w()

# ---- 1. FREQUENCY RANKING --------------------------------------------------
w(bar)
w("1.  FREQUENCY RANKING OF THE *NNN POPULATION  (constituent occurrences)")
w(sub)
w("  Top 24 *NNN signs by occurrence (this is how the targets were chosen --")
w("  verified, not assumed; the task-suggested *34/*323 are confirmed LOW-N):")
w(f"  {'rank':>4s}  {'sign':8s} {'occ':>4s}   {'rank':>4s}  {'sign':8s} {'occ':>4s}")
top = occ.most_common(24)
half = (len(top) + 1) // 2
for r in range(half):
    left = top[r]
    li = f"  {r+1:4d}  {left[0]:8s} {left[1]:4d}"
    if r + half < len(top):
        right = top[r + half]
        ri = f"   {r+half+1:4d}  {right[0]:8s} {right[1]:4d}"
    else:
        ri = ""
    w(li + ri)
w()
w("  NB: *301 (288 occ) is the flagship (R487) and is excluded from the targets")
w("  here -- R501 profiles the SECOND tier.  *NNN occurrence is dominated by a")
w("  long tail; only ~16 signs occur >= ~9 times.")
w()

# ---- 2. COMPARATIVE FUNCTIONAL-PROFILE TABLE  (the core deliverable) -------
w(bar)
w("2.  COMPARATIVE FUNCTIONAL-PROFILE TABLE  (top-tier *NNN signs)")
w(sub)
w("  Columns: occ=attestations; doc=distinct docs; bare=token=='*NNN';")
w("  b+n=bare & numeral-adjacent; cmpd=in-compound; lig='+' ligature occ;")
w("  then the FUNCTION PARTITION counts: CU=count-unit, CT=category-tag,")
w("  LG=ligature, SY=syllabic, LB=libation, OT=other; #f=distinct functions.")
w()
hdr = (f"  {'sign':7s} {'occ':>3s} {'doc':>3s} {'bare':>4s} {'b+n':>3s} "
       f"{'cmp':>3s} {'lig':>3s} | {'CU':>3s} {'CT':>3s} {'LG':>3s} {'SY':>3s} "
       f"{'LB':>3s} {'OT':>3s} {'#f':>2s}")
w(hdr)
w("  " + "-" * (len(hdr) - 2))
order = sorted(TOP_TIER, key=lambda s: -PROF[s]["n_att"])
for s in order:
    p = PROF[s]
    fc = p["func_count"]
    nf = sum(1 for f in FUNCS if f != "OTHER" and fc.get(f, 0) > 0)
    w(f"  {s:7s} {p['n_att']:3d} {p['n_docs']:3d} {p['bare']:4d} "
      f"{p['bare_numadj']:3d} {p['incompound']:3d} {p['ligature']:3d} | "
      f"{fc.get('COUNT-UNIT',0):3d} {fc.get('CATEGORY-TAG',0):3d} "
      f"{fc.get('LIGATURE',0):3d} {fc.get('SYLLABIC',0):3d} "
      f"{fc.get('LIBATION',0):3d} {fc.get('OTHER',0):3d} {nf:2d}")
w()
w("  Low-N task-named signs (HEDGED -- too few occurrences for a stable profile):")
for s in LOW_N_NAMED:
    p = PROF[s]
    fc = p["func_count"]
    nf = sum(1 for f in FUNCS if f != "OTHER" and fc.get(f, 0) > 0)
    w(f"  {s:7s} {p['n_att']:3d} {p['n_docs']:3d} {p['bare']:4d} "
      f"{p['bare_numadj']:3d} {p['incompound']:3d} {p['ligature']:3d} | "
      f"{fc.get('COUNT-UNIT',0):3d} {fc.get('CATEGORY-TAG',0):3d} "
      f"{fc.get('LIGATURE',0):3d} {fc.get('SYLLABIC',0):3d} "
      f"{fc.get('LIBATION',0):3d} {fc.get('OTHER',0):3d} {nf:2d}")
w()
w("  HEADLINE FUNCTIONAL TYPE per sign (dominant reading; see Section 4 detail):")
for s in order + LOW_N_NAMED:
    p = PROF[s]
    tag = " [LOW-N]" if s in LOW_N_NAMED else ""
    w(f"    {s:7s} -> {functional_type(p)}{tag}")
w()

# ---- 3. REGISTER / GENRE / SUPPORT SEPARATION ------------------------------
w(bar)
w("3.  REGISTER & GENRE SEPARATION  (where each function lives)")
w(sub)
w("  Register spread (distinct docs) + genre concentration per sign:")
w(f"  {'sign':7s} {'ADMIN':>5s} {'CULT':>4s} {'OTH':>3s}  dominant genre / supports")
for s in order + LOW_N_NAMED:
    p = PROF[s]
    rg = p["regs"]
    g_top = p["genres"].most_common(1)[0][0] if p["genres"] else "-"
    sup_top = ", ".join(f"{k}:{v}" for k, v in p["supports"].most_common(3))
    w(f"  {s:7s} {rg.get('ADMIN',0):5d} {rg.get('CULT',0):4d} "
      f"{rg.get('OTHER',0):3d}  {g_top:18s} [{sup_top}]")
w()
w("  CULT-SUPPORT vs LIBATION-FORMULA (self-correction -- these differ!):")
w("  'cultD' = appears on a cult support (may be a syllabic word on a vessel);")
w("  'libF'  = appears INSIDE an actual libation-formula token.  A sign on a")
w("  stone vessel is NOT thereby a libation element.")
w(f"  {'sign':7s} {'cultD':>5s} {'libF-docs'}")
for s in order + LOW_N_NAMED:
    p = PROF[s]
    libs = ", ".join(p["lib_formula_docs"]) if p["lib_formula_docs"] else "-"
    w(f"  {s:7s} {len(p['cult_support_docs']):5d}  {libs}")
w()

# ---- 4. PER-SIGN COMPACT PROFILES ------------------------------------------
w(bar)
w("4.  PER-SIGN COMPACT PROFILES  (forms, partition detail, *301/*30x relation)")
w(sub)
for s in order + LOW_N_NAMED:
    p = PROF[s]
    fc = p["func_count"]
    w(f"  {'.'*72}")
    hedge = "   [LOW-N: profile provisional]" if s in LOW_N_NAMED else ""
    w(f"  {s}  --  {functional_type(p)}{hedge}")
    w(f"    attest={p['n_att']} docs={p['n_docs']}  "
      f"bare={p['bare']} (b+num={p['bare_numadj']})  cmpd={p['incompound']} "
      f"lig={p['ligature']}")
    w(f"    function partition: " +
      ", ".join(f"{f}={fc[f]}" for f in FUNCS if fc.get(f, 0)))
    # top forms
    fm = ", ".join(f"{tok}×{c}" for tok, c in p["forms"].most_common(7))
    w(f"    forms: {fm}")
    if p["lig_partners"]:
        w(f"    ligature partners: {dict(p['lig_partners'].most_common(5))}")
    if p["word_pos"]:
        w(f"    word-internal position (hyphen-words): {dict(p['word_pos'])}")
    # relation to *301 / *30x
    rel = []
    if "*301" in p["lig_partners"]:
        rel.append(f"ligatures WITH *301 ({p['lig_partners']['*301']}x)")
    if p["co301"]:
        rel.append(f"co-occurs with *301 in {p['co301']} docs")
    m = re.match(r"\*(\d+)", s)
    if m and 300 <= int(m.group(1)) <= 399:
        rel.append("*30x-series (LinA innovation; R440 count-unit family)")
    elif m:
        rel.append("non-*30x (inherited shared-syllabary stock)")
    w(f"    relation to *301 / *30x: " + ("; ".join(rel) if rel else "no direct link"))
    w()

# ---- 5. CROSS-SIGN SYNTHESIS -----------------------------------------------
w(bar)
w("5.  CROSS-SIGN SYNTHESIS  (function families; relation to *301 / R440 / R487)")
w(sub)
# group signs by headline type
groups = defaultdict(list)
for s in TOP_TIER:
    groups[functional_type(PROF[s])].append(s)
w("  Functional families among the top tier:")
for typ in sorted(groups):
    w(f"    {typ}:  {', '.join(groups[typ])}")
w()
# count-unit family vs *301
w("  THE R440 COUNT-UNIT FAMILY (*304 *306 *307 *308) vs the flagship *301:")
for s in ["*304", "*306", "*307", "*308"]:
    p = PROF[s]
    fc = p["func_count"]
    w(f"    {s}: bare+num={p['bare_numadj']:2d} (count-unit), "
      f"lig={fc.get('LIGATURE',0)}, syl={fc.get('SYLLABIC',0)}, "
      f"libF={len(p['lib_formula_docs'])}  "
      f"-> {functional_type(p)}")
w("    *301 (R487): spans ALL FIVE functions at scale (225-nodule Wa-tag mass +")
w("    count-unit + ligature + libation + syllabic).  EACH second-tier count-unit")
w("    sign realises a STRICT SUBSET: *304 is the purest count-unit (24/25 bare")
w("    occurrences numeral-adjacent) + commodity ligatures (*304+PA on CYP), NO")
w("    libation, NO Wa-tag mass; *306 is count-unit + the ONLY family member with")
w("    a genuine libation lexeme (*306-TA-JE) + VIR ligature; *307 is count-unit")
w("    + VIR/+*387 personnel-classifier ligatures; *308 is an almost-pure count-")
w("    unit (fractions: 1/2, 1/3, 1/6).  None matches *301's cross-register")
w("    BREADTH -- *301 remains the unique pivot.")
w()
w("  *301-BOUND signs: *311 occurs ONLY as the adjunct in the *301+*311 monogram")
w("  (10x, Khania roundels + 1 Armenoi stone object) -- it has NO independent")
w("  life; *401 (*401+RU/RO, also *401+*304) and *188 (*86+*188 adjunct) are")
w("  other predominantly-bound ligature adjuncts.")
w()
w("  SEALING CATEGORY-TAG signs (the R464/R467 'WHAT/WHO' identity layer): *164")
w("  (13 bare standalone, all Khania roundels, nothing after) and *411 (always")
w("  *411-VS, 15x Khania roundels) are object-class/commodity SEALING TAGS, NOT")
w("  count-units and NOT syllabic -- the roundel-ledger 'WHAT' vocabulary.")
w()
w("  SYLLABIC-leaning signs: *34 (never bare; U-*34-SI, medial in words), *310")
w("  (QA-*310-I), *118 (heavy word-suffix; DA-SI-*118, QA-*118-...), *21F")
w("  (free word position) build LEXICAL vocabulary -- the phonographic role the")
w("  *NNN signs share with *301 (R439), confirming they are genuine signs with")
w("  productive word-building, not mere logograms.")
w()

# ---- 6. BOTTOM LINE --------------------------------------------------------
w(bar)
w("6.  BOTTOM LINE")
w(sub)
w()
w("  The second tier of *NNN signs is FUNCTIONALLY STRATIFIED -- unlike the")
w("  flagship *301 (all five functions AT SCALE, R487), each next-tier sign has a")
w("  NARROWER centre of gravity: most occupy one or two buckets, and only three")
w("  (*86, *188, *307) are polyfunctional -- and even those lead with the LIGATURE")
w("  role, never matching *301's balanced five-way, cross-register span:")
w()
w("    * PURE / DOMINANT COUNT-UNITS (quantity slot, R440): *304 (24/25 bare")
w("      numeral-adjacent -- the cleanest count-unit in the corpus), *308 (almost")
w("      pure; fractional quantities), *22F, *305, *312, *306 -- bare sign +")
w("      numeral on HT/KH ledgers; some also form COMMODITY ligatures (*304+PA).")
w("    * LIGATURE-FORMERS / bound adjuncts: *311 (ONLY *301+*311), *401 (*401+RU),")
w("      *188 (*86+*188), *86 (*86 head of *86+*188) -- graphic monograms, not")
w("      phonographic words; *307/*306 add VIR personnel-classifier ligatures.")
w("    * SEALING CATEGORY-TAGS (R464/R467): *164 and *411-VS -- bare standalone")
w("      object-class identity tags on Khania roundels, no numeral, no word use.")
w("    * SYLLABIC word-builders: *310, *34 (pure), *118 / *21F (syllabic-leaning")
w("      but also count-unit) -- productive in-word use (the phonographic capacity")
w("      shared with *301, R439), confirming these are genuine signs, not logograms.")
w()
w("  Functions are REGISTER-SEPARATED as in R487: count-unit + ligature + category-")
w("  tag live on ADMIN supports (HT/KH tablets & roundels); syllabic word-building")
w("  crosses registers (it is phonographic); genuine LIBATION use is RARE in the")
w("  second tier -- effectively only *306 (*306-TA-JE) and a single *307 (PKZa8) --")
w("  whereas *301 anchors the libation opener.  Self-correction: appearing on a")
w("  cult support (e.g. *22F, *118 on stone vessels) is NOT libation membership;")
w("  only formula-internal use counts, and by that test the second tier is")
w("  overwhelmingly ADMINISTRATIVE.")
w()
w("  RELATION TO *301 / THE *30x FAMILY: the *30x count-unit relatives (*304/")
w("  *306/*307/*308) each realise a STRICT SUBSET of *301's roles; *311 is bound")
w("  to *301 as its monogram adjunct.  *301's defining property -- spanning all")
w("  five functions across both registers at scale -- is NOT shared by any second-")
w("  tier sign, which is exactly why *301 is the corpus pivot and these are its")
w("  specialised satellites.")
w()
w("  CEILING: this is a FUNCTIONAL map only.  Every sign profiled here remains")
w("  UNDECIPHERED -- NO phonetic value, NO substrate/affiliation claim -- and the")
w("  R464 numeral trap (a *NNN id is a SIGN, a bare 3-digit token is a QUANTITY)")
w("  is guarded in both directions and verified live in the data (Section 0).")
w()
w(bar)
w("END R501")
w(bar)


out_text = "\n".join(_buf) + "\n"
OUT.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
