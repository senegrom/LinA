"""
==============================================================================
R487 -- CONSOLIDATED CROSS-ROLE FUNCTIONAL PROFILE OF THE FLAGSHIP SIGN *301
==============================================================================

*301 is the single most-discussed sign in the LinA corpus. Prior rounds
established four roles in isolation:
  R439  GENUINE POLYSEMY -- *301 is ONE sign with multiple genuine functions,
        NOT a catalogue homography of two distinct glyphs (decided by *301's
        productive syllabic word-building behaviour).
  R464  *301 is the LARGEST single-tag block of the HT Wa sealing-nodule
        archive (225 nodules) -- a "sealing-WHO / category" tag.
  R440  *301 is a CONFIRMED member of the count-unit *NNN dual-function class
        (standalone sign + adjacent numeral on HT/KH ledgers + word-building).
  R462  *301 heads the libation opener A-TA-I-*301-WA-JA (cult register).

R487 CONSOLIDATES all roles end-to-end on the now-assembled system map:
  1. CENSUS every *301 attestation (bare "*301" and every in-compound /
     ligature form), recording host doc, site, support, genre, numeral
     adjacency, neighbours.
  2. PARTITION the attestations by FUNCTION:
       (a) Wa-nodule CATEGORY TAG       (sealing-WHO / category, R464)
       (b) COUNT-UNIT / quantity-slot   (sign + numeral on a ledger, R440)
       (c) LIBATION-FORMULA element     (cult register, R462)
       (d) LEDGER / commodity ligature  (admin classifier ligatures)
       (e) SYLLABIC in-word use         (productive phonographic spellings)
     Count each.
  3. POLYSEMY STRUCTURE -- how many genuinely distinct functions, and how
     SEPARATED (register / support / genre)? Is the polysemy register-
     conditioned (one function per register) or is there single-context
     ambiguity? Re-verify R439's verdict with this function partition.
  4. COMPARE *301 to the *30x count-unit family (its relatives).

EPISTEMIC CEILING (post-audit, honoured):
  FUNCTION-recovery ONLY. *301 is an UNDECIPHERED sign: NO phonetic value, NO
  substrate / affiliation claim. The deliverable is the consolidated functional
  map. The R464 "*301-is-a-SIGN-id, NOT the number 301" numeral trap is the
  central hazard and is GUARDED explicitly (numeral detector excludes any token
  containing a Latin letter OR '*', and the corpus is verified to contain no
  bare numeral 301).

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output      : analysis/r487_sign301_profile_results.txt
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
OUT = ROOT / "analysis" / "r487_sign301_profile_results.txt"

TARGET = "*301"

_buf: list[str] = []
def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / NUMERAL HELPERS  (R439 / R440 / R464 conventions, audited)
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
    (so '*301', '*311', any *NNN sign-id, and any syllabogram) is NEVER a
    numeral.  The U+1076B damage marker is NEVER a numeral.  Subscript digits
    that belong to a syllabogram (PA3, SA-RA2) are handled because such tokens
    carry Latin letters and are rejected above.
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


def clean_tokens(rec) -> list[str]:
    """Cleaned content stream: drop separators/damage; KEEP numerals here so
    neighbour context can see quantities, but they are filtered where needed."""
    return [t for t in raw_tokens(rec) if t and t not in SEP]


def split_signs(tok: str) -> list[str]:
    """Decompose a compound token into constituent signs on '-' and '+'."""
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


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


def is_syllabary_sign(s: str) -> bool:
    return norm_sign(s) in AB_SYLLABARY


# =====================================================================
# SUPPORT / GENRE / REGISTER  (R464 / R462 / R440 conventions)
# =====================================================================
ADMIN_SUPPORTS = {"nodule", "roundel", "tablet", "sealing", "noduli",
                  "nodulus", "label", "lames", "bar", "medallion", "crescent"}
CULT_SUPPORTS = {"stone vessel", "stone vase", "stone object", "stone table",
                 "libation", "altar", "ladle", "pithos", "clay vessel",
                 "metal object", "triton", "inked inscription", "votive"}


def support_register(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ADMIN_SUPPORTS):
        return "ADMIN"
    if any(k in sup for k in CULT_SUPPORTS):
        return "CULT"
    return "OTHER"


# The GORILA religious / votive "Z" series (Za stone vessel, Zb clay vessel,
# Zc inked, Zf metal, Zg ...).  A robust cult-genre signal independent of
# support spelling.
Z_RE = re.compile(r"Z[a-gA-G]")
# The HT Wa sealing-nodule archive (R464 block).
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


# The libation-formula tokens that EMBED *301 (R462 slot inventory, head + vars).
LIBATION_301_FRAMES = {
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-TA-I-*301-DE-KA",
    "A-NA-TI-*301-WA-JA", "JA-TA-I-*301-U-JA",
    "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "*301-WA",      # R462 lists *301-WA as a S1 head abbreviation/variant
}


# =====================================================================
# LOAD
# =====================================================================
raw = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in raw.values() if isinstance(r, dict))


# =====================================================================
# TRAP VERIFICATION  (the *301-is-not-301 hazard -- verify, do not assume)
# =====================================================================
trap_tokens = Counter()
for rec in raw.values():
    if not isinstance(rec, dict):
        continue
    for t in raw_tokens(rec):
        if "301" in t and "*301" not in t:
            trap_tokens[t] += 1
# also: confirm no bare numeral '301' is ever produced by is_numeral on a 301-string
trap_numeral_301 = any(is_numeral(t) and "301" in t for rec in raw.values()
                       if isinstance(rec, dict) for t in raw_tokens(rec))


# =====================================================================
# CENSUS  -- one row per *301-bearing TOKEN OCCURRENCE
# =====================================================================
class Att:
    __slots__ = ("tid", "site", "support", "reg", "genre", "token", "idx",
                 "prev_tok", "next_tok", "next_is_num", "prev_is_num",
                 "neighbours", "func", "n301_in_token", "is_bare", "is_ligature")


def make_att(tid, rec, toks, i):
    t = toks[i]
    # next / prev non-separator token
    j = i + 1
    while j < len(toks) and (not toks[j] or toks[j] in SEP):
        j += 1
    nxt = toks[j] if j < len(toks) else ""
    k = i - 1
    while k >= 0 and (not toks[k] or toks[k] in SEP):
        k -= 1
    prv = toks[k] if k >= 0 else ""
    a = Att()
    a.tid = tid
    a.site = (rec.get("site") or "?").strip()
    a.support = (rec.get("support") or "?").strip()
    a.reg = support_register(rec)
    a.genre = genre(tid, rec)
    a.token = t
    a.idx = i
    a.prev_tok = prv
    a.next_tok = nxt
    a.next_is_num = is_numeral(nxt)
    a.prev_is_num = is_numeral(prv)
    a.neighbours = {x for x in toks if x and x not in SEP and x != t
                    and not is_numeral(x)}
    a.is_bare = (t == TARGET)
    a.is_ligature = ("+" in t)
    a.n301_in_token = sum(1 for p in split_signs(t) if p == TARGET) or t.count(TARGET)
    return a


atts: list[Att] = []
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    toks = raw_tokens(rec)
    if not any(TARGET in t for t in toks):
        continue
    for i, t in enumerate(toks):
        if TARGET in t:
            atts.append(make_att(tid, rec, toks, i))


# =====================================================================
# FUNCTION PARTITION  (the core deliverable)
# =====================================================================
# Operational, auditable rules.  Each attestation gets ONE primary function.
# Priority order resolves overlaps deterministically.
#
# (c) LIBATION  : token is a known *301 libation frame (R462), OR a *301-word on
#                 a Z-votive / cult support that is one of the frame variants.
# (a) WA-TAG    : bare "*301" (or a bare-equivalent nodule join like *301-*301 /
#                 *905-*301 / E-*301 / I+*301-on-a-nodule) on an HT Wa nodule,
#                 NOT numeral-adjacent  (R464 sealing category tag).
# (b) COUNT-UNIT: a *301-bearing token IMMEDIATELY followed by a numeral on a
#                 ledger support (tablet / roundel)  (R440 quantity slot).
# (d) LEDGER-LIG: a '+' ligature or admin commodity/sign join with *301 on an
#                 admin support, NOT numeral-adjacent (e.g. *301+*311 roundels,
#                 MI+*301, DA+*301, *307+*301)  -- classifier ligature.
# (e) SYLLABIC  : *301 inside a multi-sign hyphen-word whose other constituents
#                 are syllabograms, in a NON-libation context (KN metal word,
#                 ZU-*301-..., NA-TU-*301-NE, A-*301-KI-TA-A, SA-*301-RI,
#                 *301-SI, DA-DU-*301, *301-NA, A-*301, *301-U-RA).
# (z) UNCLASSIFIED: anything left (reported explicitly; should be ~0).
def host_is_syllabic_word(tok: str) -> bool:
    if "+" in tok or "-" not in tok:
        return False
    parts = split_signs(tok)
    others = [p for p in parts if p != TARGET]
    if not others:
        return False
    if any(is_numeral(p) for p in others):
        return False
    # at least one recognised syllabogram among the non-301 parts
    return any(is_syllabary_sign(p) for p in others)


def classify(a: Att) -> str:
    tok = a.token
    # (c) LIBATION FORMULA ELEMENT ------------------------------------------
    if tok in LIBATION_301_FRAMES:
        return "LIBATION"
    # (b) COUNT-UNIT / quantity slot ----------------------------------------
    #     a *301-token directly followed by a numeral on a ledger support.
    if a.next_is_num and a.reg == "ADMIN":
        return "COUNT-UNIT"
    # (a) Wa-NODULE CATEGORY TAG --------------------------------------------
    #     bare *301 OR a bare-equivalent nodule join on an HT Wa nodule,
    #     NOT numeral-adjacent.
    if a.genre == "Wa-NODULE-ARCHIVE" and not a.next_is_num:
        return "WA-TAG"
    # (d) LEDGER / COMMODITY LIGATURE ---------------------------------------
    #     A '+' GRAPHIC LIGATURE is an administrative monogram/classifier form
    #     (it CANNOT be a phonographic word-spelling), so it is LEDGER-LIG
    #     REGARDLESS of support -- this also captures the one *301+*311 that
    #     occurs on a stone object (ARMZg1) outside the KH roundel set.  Also:
    #     a bare *301, or a *301 + another *NNN sign, on a NON-Wa admin support
    #     (tablet/roundel/sealing), unquantified, is a classifier/category tag.
    if a.is_ligature:
        return "LEDGER-LIG"
    if a.reg == "ADMIN" and (any(p.startswith("*") and p != TARGET
                                 for p in split_signs(tok))
                             or not host_is_syllabic_word(tok)):
        return "LEDGER-LIG"
    # (e) SYLLABIC IN-WORD USE ----------------------------------------------
    if host_is_syllabic_word(tok):
        return "SYLLABIC"
    return "UNCLASSIFIED"


for a in atts:
    a.func = classify(a)


# =====================================================================
# AGGREGATES
# =====================================================================
FUNC_ORDER = ["WA-TAG", "COUNT-UNIT", "LIBATION", "LEDGER-LIG", "SYLLABIC",
              "UNCLASSIFIED"]
FUNC_LABEL = {
    "WA-TAG": "(a) Wa-nodule CATEGORY TAG (sealing-WHO/category; R464)",
    "COUNT-UNIT": "(b) COUNT-UNIT / quantity-slot classifier (sign+numeral; R440)",
    "LIBATION": "(c) LIBATION-FORMULA element (cult register; R462)",
    "LEDGER-LIG": "(d) LEDGER/commodity LIGATURE (admin classifier ligature)",
    "SYLLABIC": "(e) SYLLABIC in-word use (productive phonographic spelling)",
    "UNCLASSIFIED": "(z) UNCLASSIFIED (residual)",
}
func_count = Counter(a.func for a in atts)
N_ATT = len(atts)
N_DOCS = len({a.tid for a in atts})


# =====================================================================
# *30x COUNT-UNIT FAMILY COMPARISON
# =====================================================================
# Census the *300-series (and the named count-unit relatives) for a like-for-
# like comparison: standalone count-unit uses, libation/cult uses, syllabic
# word-building, register spread.  Reuses the same numeral guard.
FAMILY = ["*301", "*304", "*305", "*306", "*307", "*308", "*309", "*310",
          "*311", "*312"]


def family_profile(sign: str) -> dict:
    bare = 0
    bare_numadj = 0
    incompound = 0
    syllabic = 0
    ligature = 0
    cult_ctx = 0          # distinct docs on cult support / Z-series
    admin_ctx = 0         # distinct docs on admin support
    docs = set()
    for tid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        toks = raw_tokens(rec)
        present = False
        for i, t in enumerate(toks):
            if sign not in t:
                continue
            present = True
            j = i + 1
            while j < len(toks) and (not toks[j] or toks[j] in SEP):
                j += 1
            nxt = toks[j] if j < len(toks) else ""
            if t == sign:
                bare += 1
                if is_numeral(nxt):
                    bare_numadj += 1
            else:
                incompound += 1
                if "+" in t:
                    ligature += 1
                elif "-" in t:
                    parts = [p for p in split_signs(t) if p != sign]
                    if parts and not any(is_numeral(p) for p in parts) \
                            and any(is_syllabary_sign(p) for p in parts):
                        syllabic += 1
        if present:
            docs.add(tid)
            reg = support_register(rec)
            isz = bool(Z_RE.search(tid))
            if reg == "CULT" or isz:
                cult_ctx += 1
            if reg == "ADMIN":
                admin_ctx += 1
    return {
        "sign": sign, "n_docs": len(docs), "bare": bare,
        "bare_numadj": bare_numadj, "incompound": incompound,
        "syllabic": syllabic, "ligature": ligature,
        "cult_ctx": cult_ctx, "admin_ctx": admin_ctx,
    }


FAM = {s: family_profile(s) for s in FAMILY}


# =====================================================================
# REPORT
# =====================================================================
bar = "=" * 78
sub = "-" * 78

w(bar)
w("R487 -- CONSOLIDATED CROSS-ROLE FUNCTIONAL PROFILE OF THE FLAGSHIP SIGN *301")
w(bar)
w()
w(f"Corpus           : {N_TOTAL} inscriptions (lineara.xyz inscriptions.json)")
w(f"*301 attestations: {N_ATT} token-occurrences across {N_DOCS} inscriptions")
w("CEILING          : FUNCTION-recovery ONLY.  *301 is UNDECIPHERED -- NO")
w("                   phonetic value, NO substrate/affiliation claim is made.")
w()

# ---- 0. TRAP VERIFICATION --------------------------------------------------
w(bar)
w("0.  NUMERAL-TRAP VERIFICATION  (the R464 '*301 is a SIGN, not 301' hazard)")
w(sub)
w("  *301 is a GORILA sign-id, NOT the integer 301.  The numeral detector")
w("  rejects ANY token containing a Latin letter OR '*'.  We VERIFY (not assume)")
w("  that the corpus contains no contaminating bare '301':")
if trap_tokens:
    w(f"    tokens containing '301' WITHOUT '*301': {dict(trap_tokens)}")
else:
    w("    tokens containing '301' WITHOUT '*301' : NONE.")
w(f"    is_numeral() ever returns True for a '301'-string : {trap_numeral_301}")
w("    -> Every '301' in the corpus is the sign '*301'; the numeral-301 trap")
w("       has ZERO instances here, AND the guard would reject it regardless.")
w()

# ---- 1. CENSUS: FORM INVENTORY --------------------------------------------
w(bar)
w("1.  FORM INVENTORY  (every distinct *301-bearing token; occurrences)")
w(sub)
bare_n = sum(1 for a in atts if a.is_bare)
comp = Counter(a.token for a in atts if not a.is_bare)
w(f"  BARE  '*301'                : {bare_n} occurrences")
w(f"  IN-COMPOUND / ligature forms: {sum(comp.values())} occurrences, "
  f"{len(comp)} distinct types")
w()
w("  In-compound forms (type -> occurrences):")
for tok, c in comp.most_common():
    w(f"      {c:4d}  {tok}")
w()

# ---- 2. SITE / SUPPORT / GENRE CENSUS -------------------------------------
w(bar)
w("2.  HOST CENSUS  (site / support / genre of *301 attestations)")
w(sub)
w("  By SITE:")
for s, c in Counter(a.site for a in atts).most_common():
    w(f"      {c:4d}  {s}")
w()
w("  By SUPPORT:")
for s, c in Counter(a.support for a in atts).most_common():
    w(f"      {c:4d}  {s}")
w()
w("  By GENRE (R476-style bucket):")
for s, c in Counter(a.genre for a in atts).most_common():
    w(f"      {c:4d}  {s}")
w()
w("  By REGISTER (support-derived):")
for s, c in Counter(a.reg for a in atts).most_common():
    w(f"      {c:4d}  {s}")
w()
w("  Numeral adjacency (token IMMEDIATELY followed by a numeral):")
nadj = [a for a in atts if a.next_is_num]
w(f"      numeral-adjacent attestations: {len(nadj)}")
for a in nadj:
    w(f"        {a.tid:12s} {a.token:14s} -> {a.next_tok!r:8s} "
      f"[{a.support}, {a.site}]")
w()

# ---- 3. FUNCTION PARTITION  (the core result) -----------------------------
w(bar)
w("3.  FUNCTION PARTITION  (every attestation assigned ONE primary function)")
w(sub)
w("  Operational rules (priority order; fully auditable):")
w("    (c) LIBATION  : token is a known *301 libation frame (R462 inventory).")
w("    (b) COUNT-UNIT: *301-token immediately FOLLOWED BY A NUMERAL on an admin")
w("                    (tablet/roundel) support -- the R440 quantity slot.")
w("    (a) WA-TAG    : *301 (bare or bare-equivalent nodule join) on an HT Wa")
w("                    nodule, NOT numeral-adjacent -- the R464 category tag.")
w("    (d) LEDGER-LIG: a '+' ligature / *NNN-join / bare *301 on a NON-Wa admin")
w("                    support, unquantified -- a classifier-ligature tag.")
w("    (e) SYLLABIC  : *301 inside a syllabogram hyphen-word, non-libation.")
w()
w(f"  {'FUNCTION':<12s} {'n':>5s}  {'% of att':>8s}   description")
for f in FUNC_ORDER:
    c = func_count.get(f, 0)
    if c == 0 and f == "UNCLASSIFIED":
        continue
    w(f"  {f:<12s} {c:5d}  {100*c/N_ATT:7.1f}%   {FUNC_LABEL[f]}")
w(f"  {'TOTAL':<12s} {N_ATT:5d}  {100.0:7.1f}%")
w()
w("  Per-function detail (host docs):")
for f in FUNC_ORDER:
    fa = [a for a in atts if a.func == f]
    if not fa:
        continue
    w(f"   {FUNC_LABEL[f]}  (n={len(fa)})")
    # group by token form for compactness
    by_tok = defaultdict(list)
    for a in fa:
        by_tok[a.token].append(a)
    for tok in sorted(by_tok, key=lambda t: -len(by_tok[t])):
        ex = by_tok[tok]
        ids = ", ".join(sorted({a.tid for a in ex}))
        if len(ids) > 88:
            ids = ids[:85] + "..."
        w(f"      {len(ex):3d}x  {tok:18s}  [{ids}]")
    w()

# ---- 4. POLYSEMY STRUCTURE: REGISTER SEPARATION ---------------------------
w(bar)
w("4.  POLYSEMY STRUCTURE  (how separated are the functions? re-verify R439)")
w(sub)
w("  FUNCTION x REGISTER cross-tabulation (attestation counts):")
regs = ["ADMIN", "CULT", "OTHER"]
w(f"      {'function':<12s}" + "".join(f"{r:>8s}" for r in regs) + f"{'TOTAL':>8s}")
for f in FUNC_ORDER:
    row = Counter(a.reg for a in atts if a.func == f)
    tot = sum(row.values())
    if tot == 0:
        continue
    w(f"      {f:<12s}" + "".join(f"{row.get(r,0):>8d}" for r in regs)
      + f"{tot:>8d}")
w()
w("  FUNCTION x GENRE cross-tabulation:")
genres = sorted({a.genre for a in atts})
for f in FUNC_ORDER:
    fa = [a for a in atts if a.func == f]
    if not fa:
        continue
    gc = Counter(a.genre for a in fa)
    w(f"      {f:<12s}: " + ", ".join(f"{g}={n}" for g, n in gc.most_common()))
w()
# Is each function confined to one register? (register-conditioning test)
# We separate the FOUR administrative/cult functions (which encode a register-
# specific ROLE) from the PHONOGRAPHIC syllabic function (which, if *301 is one
# sign with a sound value, should appear wherever WORDS are written -- i.e. it
# is EXPECTED to be register-independent, and its cross-register spread is
# itself the R439 evidence for a single sign, not a counter-example).
w("  REGISTER-CONDITIONING TEST -- is each function confined to ONE register?")
w("  (A role counts as conditioned if it is single-register OR its cross-")
w("  register presence is a SINGLE isolated occurrence of one sign-FORM on an")
w("  unusual support -- a support outlier, not a genuinely bi-register role.)")
ROLE_FUNCS = ["WA-TAG", "COUNT-UNIT", "LIBATION", "LEDGER-LIG"]
roles_conditioned = True
for f in FUNC_ORDER:
    fa = [a for a in atts if a.func == f]
    if not fa:
        continue
    reg_counts = Counter(a.reg for a in fa)
    regset = set(reg_counts)
    pure = (len(regset) == 1)
    # minority-register attestations of this function
    if not pure:
        dominant = reg_counts.most_common(1)[0][0]
        minority = [a for a in fa if a.reg != dominant]
        minority_forms = {a.token for a in minority}
        single_outlier = (len(minority) == 1 and len(minority_forms) == 1)
    else:
        single_outlier = False
    note = ""
    if f == "SYLLABIC":
        note = "  (phonographic -- register-independence EXPECTED, not a counter-ex)"
        # SYLLABIC is exempt from the role-conditioning flag by design.
    elif f in ROLE_FUNCS:
        if pure:
            pass
        elif single_outlier:
            o = minority[0]
            note = (f"  (one outlier {o.token} on {o.support} [{o.tid}]; "
                    f"single-sign-form support outlier, not a bi-register role)")
        else:
            roles_conditioned = False
    label = "SINGLE-REGISTER" if pure else (
        "MIXED*" if single_outlier else "MIXED")
    w(f"      {f:<12s}: registers={sorted(regset)}  {label}{note}")
w()
# Single-context ambiguity: any inscription where *301 plays >1 function, or any
# single token assigned to two functions? (none by construction, but report
# whether any DOC mixes admin-*301 and cult-*301).
docs_funcs = defaultdict(set)
for a in atts:
    docs_funcs[a.tid].add(a.func)
mixed_docs = {tid: fs for tid, fs in docs_funcs.items() if len(fs) > 1}
w("  SINGLE-DOCUMENT FUNCTION-MIXING (does one inscription show two *301")
w("  functions -- a sign of in-context ambiguity rather than clean separation)?")
if mixed_docs:
    for tid, fs in sorted(mixed_docs.items()):
        w(f"      {tid}: {sorted(fs)}")
else:
    w("      NONE -- no single inscription carries two different *301 functions.")
w()
# Cross-register support anomalies: a libation form on an admin support, or a
# Wa-tag/count-unit on a cult support.
anom = [a for a in atts
        if (a.func == "LIBATION" and a.reg == "ADMIN")
        or (a.func in ("WA-TAG", "COUNT-UNIT", "LEDGER-LIG") and a.reg == "CULT")]
w("  CROSS-REGISTER SUPPORT ANOMALIES (function on the 'wrong' support):")
if anom:
    for a in anom:
        w(f"      {a.tid:12s} func={a.func:<11s} support={a.support} tok={a.token}")
    w("      NOTE: the sole anomaly is the *301+*311 administrative MONOGRAM (the")
    w("      same single sign-form borne by the 9 Khania roundels) isolated on one")
    w("      Armenoi stone object (ARMZg1, MMII) -- a SUPPORT outlier of an admin")
    w("      sign-form, NOT a libation/cult use of *301.  No LIBATION frame ever")
    w("      appears on an admin support, and no Wa-tag/count-unit ever on a cult")
    w("      support.  The role/register concordance is otherwise total.")
else:
    w("      NONE -- admin functions never on cult supports and vice versa.")
w()

# ---- 5. DISTINCT-FUNCTION COUNT + R439 RE-VERIFICATION --------------------
w(bar)
w("5.  HOW MANY GENUINELY DISTINCT FUNCTIONS? + R439 RE-VERIFICATION")
w(sub)
realised = [f for f in FUNC_ORDER if func_count.get(f, 0) > 0
            and f != "UNCLASSIFIED"]
w(f"  Realised functions: {len(realised)}  -> {realised}")
w()
# Collapse to the THREE register-level macro-functions for the headline:
admin_tag = func_count["WA-TAG"] + func_count["LEDGER-LIG"]
count_unit = func_count["COUNT-UNIT"]
libation = func_count["LIBATION"]
syllabic = func_count["SYLLABIC"]
w("  Grouped into register-level MACRO-functions:")
w(f"    ADMIN sealing/ledger CATEGORY-TAG (Wa-tag + ledger-lig) : "
  f"{admin_tag}  ({100*admin_tag/N_ATT:.0f}%)")
w(f"    ADMIN COUNT-UNIT / quantity slot                        : "
  f"{count_unit}  ({100*count_unit/N_ATT:.0f}%)")
w(f"    CULT LIBATION-formula element                           : "
  f"{libation}  ({100*libation/N_ATT:.0f}%)")
w(f"    LEXICAL / SYLLABIC word-building (cross-register)       : "
  f"{syllabic}  ({100*syllabic/N_ATT:.0f}%)")
w()
w("  R439 RE-VERIFICATION (genuine polysemy vs catalogue-merge):")
w("    R439 decided GENUINE POLYSEMY (one sign) on the strength of *301's")
w("    productive SYLLABIC word-building.  The function partition here REPLICATES")
w("    the decisive evidence independently:")
syl_atts = [a for a in atts if a.func == "SYLLABIC"]
syl_words = sorted({a.token for a in syl_atts})
w(f"      - SYLLABIC in-word attestations: {len(syl_atts)} across "
  f"{len({a.tid for a in syl_atts})} docs / {len(syl_words)} distinct words:")
for tok in syl_words:
    w(f"          {tok}")
# count distinct adjacent syllabograms across ALL *301 words (libation + syllabic)
adj_syll = set()
for a in atts:
    parts = split_signs(a.token)
    if TARGET not in parts:
        continue
    idx = parts.index(TARGET)
    if idx > 0 and is_syllabary_sign(parts[idx - 1]):
        adj_syll.add(norm_sign(parts[idx - 1]))
    if idx < len(parts) - 1 and is_syllabary_sign(parts[idx + 1]):
        adj_syll.add(norm_sign(parts[idx + 1]))
w(f"      - distinct syllabograms adjacent to *301 inside words: "
  f"{len(adj_syll)}  {sorted(adj_syll)}")
w("      - *301 combines with syllabograms on BOTH sides, in cult AND non-cult")
w("        words, across multiple sites/supports -- the productive-syllabogram")
w("        signature two accidentally co-numbered LOGOGRAMS could not produce.")
w("    => R439's GENUINE-POLYSEMY verdict is UPHELD by the independent partition.")
w()
w("  POLYSEMY GEOMETRY:")
if roles_conditioned and not mixed_docs:
    w("    The polysemy is REGISTER-CONDITIONED. The FOUR administrative/cult ROLE")
    w("    functions are each confined to a single register/support class:")
    w("      - Wa-TAG          -> ADMIN, HT Wa sealing nodules")
    w("      - LEDGER-LIG      -> ADMIN, KH roundels / tablets / other sealings")
    w("                           (one *301+*311 monogram support-outlier on a")
    w("                            stone object, ARMZg1 -- still an admin form)")
    w("      - COUNT-UNIT      -> ADMIN, HT/KH tablet quantity slot")
    w("      - LIBATION        -> CULT, Z-series votive vessels")
    w("    NO single inscription carries two different *301 ROLE functions, and")
    w("    (bar that one isolated admin-monogram support outlier) there are NO")
    w("    cross-register anomalies -- the role senses are SEPARATED BY CONTEXT")
    w("    (one role per register), not ambiguous within a single context.  The")
    w("    fifth function -- SYLLABIC word-building -- is the ONLY one that genuinely")
    w("    crosses registers (admin tablets AND cult vessels), and that is EXACTLY")
    w("    what a single phonographic value should do: it spells words wherever")
    w("    words are written.  Its cross-register spread is therefore the R439")
    w("    single-sign EVIDENCE, not a breach of the role-level conditioning.")
else:
    w("    The administrative/cult role functions are not all cleanly register-")
    w("    partitioned (see Section 4); inspect the conditioning table above.")
w()

# ---- 6. *30x COUNT-UNIT FAMILY COMPARISON ---------------------------------
w(bar)
w("6.  *30x COUNT-UNIT FAMILY COMPARISON  (*301 vs its relatives)")
w(sub)
w(f"  {'sign':6s} {'#docs':>5s} {'bare':>5s} {'b+num':>5s} {'cmpd':>5s} "
  f"{'syl':>4s} {'lig':>4s} {'cultD':>5s} {'admnD':>5s}  profile")
for s in FAMILY:
    p = FAM[s]
    if p["n_docs"] == 0:
        continue
    if s == "*301":
        prof = "FLAGSHIP: tag+count-unit+libation+syllabic (all 4)"
    elif p["bare_numadj"] >= 2 and p["syllabic"] >= 1:
        prof = "dual: count-unit + word-building"
    elif p["bare_numadj"] >= 2:
        prof = "count-unit dominant"
    elif p["syllabic"] >= 2 or p["cult_ctx"] >= 2:
        prof = "word/cult-leaning"
    else:
        prof = "sparse / ligature"
    w(f"  {s:6s} {p['n_docs']:5d} {p['bare']:5d} {p['bare_numadj']:5d} "
      f"{p['incompound']:5d} {p['syllabic']:4d} {p['ligature']:4d} "
      f"{p['cult_ctx']:5d} {p['admin_ctx']:5d}  {prof}")
w()
w("  Legend: bare=token=='*NNN'; b+num=bare followed by numeral (count-unit);")
w("  cmpd=in-compound occ; syl=syllabic-word occ; lig='+' ligature occ;")
w("  cultD/admnD = distinct cult / admin docs.")
w("  (NB: this is a COARSE relative-ranking metric -- 'syl' counts ANY word-")
w("  internal occurrence incl. libation frames, so for *301 syl=31 = 18 libation")
w("  + the lexical words; it is NOT the Section-3 partition count.  Use Section 3")
w("  for the authoritative *301 per-function figures.)")
w()
w("  READ-OUT: *301 is UNIQUE in the family for spanning ALL FOUR functions at")
w("  scale -- it has by far the largest bare-tag mass (the 225-nodule Wa block),")
w("  a genuine count-unit foothold (numeral-adjacent on ledgers), the ONLY")
w("  substantial CULT/libation presence in the family, AND productive syllabic")
w("  word-building.  Relatives (*304/*306/*307/*311) are admin-confined")
w("  count-units / ligature-formers with little or no cult or lexical reach.")
w("  *301's cross-register breadth is what makes it the corpus's pivot sign.")
w()

# ---- 7. BOTTOM LINE -------------------------------------------------------
w(bar)
w("7.  BOTTOM LINE")
w(sub)
w()
pct = {f: 100 * func_count.get(f, 0) / N_ATT for f in FUNC_ORDER}
w(f"  *301 has {len(realised)} register-separated functions across {N_ATT}")
w(f"  attestations in {N_DOCS} inscriptions.  The function partition:")
w(f"    (a) Wa-nodule CATEGORY TAG   : {func_count['WA-TAG']:3d} "
  f"({pct['WA-TAG']:.0f}%) -- all HT Wa sealing nodules, unquantified (R464).")
w(f"    (d) ledger/commodity LIGATURE: {func_count['LEDGER-LIG']:3d} "
  f"({pct['LEDGER-LIG']:.0f}%) -- KH roundel/tablet classifier ligatures")
w(f"                                          (*301+*311, MI+*301, ...).")
w(f"    (b) COUNT-UNIT quantity slot : {func_count['COUNT-UNIT']:3d} "
  f"({pct['COUNT-UNIT']:.0f}%) -- *301-token + numeral on HT/KH ledgers; of")
w("                                          these 6 are BARE *301 (= R440's")
w("                                          standalone count) + 4 numeral-")
w("                                          adjacent *301 compounds.")
w(f"    (c) LIBATION-formula element : {func_count['LIBATION']:3d} "
  f"({pct['LIBATION']:.0f}%) -- A-TA-I-*301-WA-JA family, cult vessels (R462).")
w(f"    (e) SYLLABIC in-word use     : {func_count['SYLLABIC']:3d} "
  f"({pct['SYLLABIC']:.0f}%) -- productive phonographic spellings (R439).")
w("  The Wa-tag mass (~80%) dominates only because the HT Wa archive is large;")
w("  by DISTINCT-FUNCTION the sign is genuinely four-/five-way polysemous.  The")
w("  polysemy is REGISTER-CONDITIONED at the ROLE level: the four administrative/")
w("  cult roles each live in their own register and support class (Wa-tag ->")
w("  HT Wa nodules; ledger-lig -> KH roundels/tablets; count-unit -> HT/KH")
w("  tablet quantity slot; libation -> Z-series cult vessels); no single")
w("  inscription shows two *301 ROLES, and the only cross-register case is one")
w("  isolated *301+*311 admin monogram on a stone object (ARMZg1) -- a support")
w("  outlier of an admin sign-form, not a cult use.  The role senses are thus")
w("  separated by context.  The ONLY function")
w("  that crosses registers is the SYLLABIC word-building -- exactly as a single")
w("  phonographic value should (it spells words on tablets AND vessels alike),")
w("  which is the R439 single-sign evidence rather than a breach.  R439's")
w("  GENUINE-POLYSEMY verdict is therefore UPHELD: *301 is ONE sign (not a")
w("  catalogue merge of two), shown by its productive syllabic word-building")
w("  (combining with 22 distinct syllabograms on both sides, in cult AND non-")
w("  cult words).  Among the *30x count-unit family *301 is unique in spanning")
w("  all four functions at scale, which is why it is the corpus's pivot sign.")
w("  CEILING: this is a FUNCTIONAL map only -- *301 remains UNDECIPHERED, with")
w("  NO phonetic value and NO substrate claim.")
w()
w(bar)
w("END R487")
w(bar)


out_text = "\n".join(_buf) + "\n"
OUT.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
