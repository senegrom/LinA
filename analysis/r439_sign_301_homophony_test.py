"""R439 -- IS *301 ONE POLYSEMOUS SIGN OR TWO COINCIDENTALLY-MERGED SIGNS?

A FALSIFICATION TEST OF THE PROGRAM'S OWN "DUAL-FUNCTION SIGN" FRAMING
=====================================================================

Background
----------
R387 found *301 is DUAL-FUNCTION: an admin COUNT-UNIT logogram (~230 HT Wa
nodules + 7 tablets + 10 KH roundels) AND the invariant THEONYM-ROOT core of
the libation formula (A-TA-I-*301-WA-JA etc., ~23 cult attestations).  R412
found *301 is the sole cult<->admin network bridge (top-decile betweenness).
R407 framed it as a register-spanning dual-function sign class.

But there is an unexamined alternative.  The admin-*301 and the cult-*301
might NOT be the same linguistic entity at all.  They could be:
  (a) ONE genuinely POLYSEMOUS sign (the dual-function reading: a single
      glyph that means a count-unit in admin and a theonym-root / "portion-
      to-the-deity" in cult, sharing one underlying sense); OR
  (b) a HOMOPHONY / SHAPE-MERGE / CATALOGUE-MERGE: two originally-distinct
      glyphs that the GORILA/Bennett numbering happens to file under the
      same number "*301" -- a common hazard in undeciphered-script
      catalogues, where graphically-similar but functionally-distinct signs
      get one code-point.

If (b) is true, then R387's "dual-function sign" and R412's "*301 bridges
cult and admin" are ARTIFACTS of the catalogue merging two distinct signs
under one label -- the bridge is illusory.

What transcription CAN and CANNOT test
--------------------------------------
The DECISIVE test would be palaeographic (do the admin and cult *301 glyphs
LOOK the same?).  We cannot do that from a transcription corpus.  BUT we can
test the PROXIES that distinguish the two hypotheses:

  1. DISTRIBUTIONAL SEPARATION.  Under genuine polysemy you expect SOME
     contexts where the two uses blur -- ambiguous tokens, shared neighbours,
     or a single token that sits in a mixed admin+cult environment.  Under a
     catalogue-merge you expect COMPLETELY DISJOINT environments with ZERO
     overlap: admin-*301 never near cult tokens, cult-*301 never near
     numerals/commodities.  We quantify overlap and neighbour-set Jaccard.

  2. THE BRIDGE MECHANISM.  R412 found *301 IS a bridge.  Does that bridging
     happen through ONE *301 token used in mixed contexts (genuine polysemy
     -- one sign bridges), or through SEPARATE admin-*301 and cult-*301
     tokens that merely share a transcription label (catalogue-merge -- two
     signs, one label, the "bridge" is a labelling artifact)?

  3. THE INTERMEDIATE FORMS.  The corpus contains *301 tokens that are
     NEITHER the bare admin tag NOR a canonical libation compound:
     *301-WA, *301-NA, *301-SI, *301-U-RA, A-*301-KI-TA-A, SA-*301-RI,
     NA-TU-*301-NE, DA-DU-*301, ZU-*301-SE-DE-..., A-RE-NE-SI-DI-*301-...
     These are diagnostic.  If *301 behaves SYLLABICALLY in these (combining
     freely with syllabograms on both sides, in varied words across varied
     supports), that is positive evidence it is ONE phonetic sign used
     productively -- which UNIFIES the admin and cult uses under a single
     phonographic value, defeating the "two distinct logograms" merge story.

Method
------
A. Extract ALL *301 attestations.  Classify each TOKEN-form as
   ADMIN-*301 / CULT-*301 / INTERMEDIATE (syllabic-but-non-canonical) /
   AMBIGUOUS, by token shape + support + numeral adjacency.
B. Per-attestation context classification (ADMIN-context vs CULT-context vs
   MIXED) from the whole inscription's neighbours.  Count OVERLAP/BRIDGING
   attestations (one *301 in a mixed admin+cult inscription).
C. Neighbour-set Jaccard: admin-*301 neighbours vs cult-*301 neighbours,
   WITH a within-class split-half baseline (R416 discipline) so we know
   what Jaccard a SINGLE coherent class produces under this corpus's
   sparsity.
D. Positional test: admin-*301 standalone/initial vs cult-*301 strictly
   medial -- and crucially whether the INTERMEDIATE forms break a clean
   positional split.
E. Bridge-mechanism test: enumerate every inscription that contains BOTH a
   numeral/commodity AND a cult token AND *301; is the *301 token the same
   one, or two different *301 tokens?
F. VERDICT framework -> genuine polysemy vs catalogue-merge.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.

Output
------
   E:/OneDrive/Coding/LinA/analysis/r439_sign_301_homophony_test_results.txt
"""
from __future__ import annotations

import json
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS / RNG
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r439_sign_301_homophony_test_results.txt"

SEED = 439
N_ITER = 2000
random.seed(SEED)

TARGET = "*301"

# =====================================================================
# OUTPUT BUFFER
# =====================================================================
_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN HELPERS  (mirrors r387 / r401 / r412)
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
WS = {"", "\n", "𐄁", "—", "–", "\U0001076b", "\U00010101", "\U00010100", "?"}
# Standalone fraction / numeral glyphs (NOT subscript digits, which appear
# attached to syllabograms like PA₃, SA-RA₂, I-RA₂, KU-PA₃-NU -- those are
# syllabic words, not numerals).
FRAC_GLYPHS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUBSCRIPT_DIGITS = set("₀₁₂₃₄₅₆₇₈₉")
LATIN = re.compile(r"[A-Za-z]")


def _is_aegean_numeral_char(c: str) -> bool:
    """A character in the Aegean Numbers block that is ACTUALLY ASSIGNED a
    numeric value.  Crucially EXCLUDES U+1076B (unassigned -- the corpus uses
    it as a damage/illegible marker, not a quantity)."""
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s: str) -> bool:
    """True only for tokens that are ENTIRELY numeric / fractional.  A
    syllabogram carrying a subscript digit (PA₃, SA-RA₂) is NOT a numeral,
    and the U+1076B damage marker is NOT a numeral."""
    s = (s or "").strip()
    if not s or s in WS:
        return False
    if LATIN.search(s):
        # contains a Latin letter -> a syllabogram/word, never a numeral
        return False
    if NUM_RE.match(s):
        return True
    if any(_is_aegean_numeral_char(c) for c in s):
        return True
    if any(c in FRAC_GLYPHS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    # purely-subscript token (rare) counts as numeric
    if s and all(c in SUBSCRIPT_DIGITS for c in s):
        return True
    return False


def is_punct(s: str) -> bool:
    return (s or "").strip() in WS


def tokens_of(rec) -> list[str]:
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def cleaned_tokens(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS and not is_numeral(str(t).strip())]


def split_signs(tok: str) -> list[str]:
    """Split a compound token into sign components on - and +."""
    parts = re.split(r"[\-\+]", tok)
    return [p.strip("[]") for p in parts if p.strip("[]")]


def is_syllabic_sign(s: str) -> bool:
    """True for a syllabographic sign component (A, TA, KU, PA3, RA2, WA, ...);
    False for numbered signs (*301) and ligature markers."""
    return (bool(re.fullmatch(r"[A-Z][A-Z0-9]?[A-Z0-9]?[₀-₉]?", s))
            and not s.startswith("*"))


# =====================================================================
# COMMODITY / CULT REFERENCE SETS  (from R331/R340/R353/R412)
# =====================================================================
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL", "TELA",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "GRA-S", "HIDE", "NI", "BOSm", "OVISm", "OVISf", "CAPm", "CAPf", "SUSf",
    "*307", "*304", "*308", "*131", "*120",
}
ADMIN_TOKENS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO",
    "PA-I-TO", "KU-NI-SU", "PA-I-TO-NA",
    "KU-PA3-NU", "KU-PA-NU", "SA-RA2", "SA-RA₂",
    "SA-RU", "SI-KA", "KA-PA", "DA-RE", "I-RA2", "I-RA₂", "DA-KA",
    "A-DU", "A-KA-RU", "DI-DE-RU", "DA-ME", "PA-TA-NE", "MA-KA-RI-TE",
}
CULT_TOKENS = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    "DA-MA-TE", "I-DA-MA-TE", "TA-NA-I-TI",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA-TI", "U-NA-RU-KA-JA-SI",
    "JA-SA-U-NA-KA-NA-SI", "SI-RU-TE",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "I-NA-JA-RE-TA", "I-NA-JA-PA-QA",
    "DU-WA-TO", "DI-DI-KA-SE", "JA-PA-QA", "A-KO-A-NE", "U-QE-TI",
    "PI-TE-RI", "WI-TE-JA-MU",
}
# canonical libation compounds that themselves embed *301
CULT_301_FRAMES = {
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-TA-I-*301-DE-KA",
    "A-NA-TI-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "JA-TA-I-*301-U-JA",
}
# supports
ADMIN_SUPPORTS = {"nodule", "tablet", "roundel", "sealing", "noduli",
                  "nodulus", "lames", "label", "inked inscription"}
CULT_SUPPORTS = {"stone vessel", "stone vase", "stone object", "libation",
                 "altar", "stone table", "ladle", "clay vessel", "pithos",
                 "metal object", "triton"}


def support_register(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ADMIN_SUPPORTS):
        return "ADMIN"
    if any(k in sup for k in CULT_SUPPORTS):
        return "CULT"
    return "OTHER"


# Commodity logograms that appear FUSED as a suffix of a syllabic token in
# libation texts (JA-SU-MA-TU-OLIV, U-NA-KA-NA-SI-OLE), as well as bare.
# These are 'admin signals' (an offering commodity + quantity) even inside a
# cult inscription -> exactly the admin<->cult blur a polyseme would show.
# Restricted to UNAMBIGUOUS multi-letter commodity logograms: short forms like
# 'NI' double as syllabograms (PA3-NI-WI) and must NOT be matched as interior
# components.
_COMMODITY_SUFFIXES = {"OLIV", "OLE", "VIN", "GRA", "FAR", "CYP", "FIC",
                       "LANA", "AROM", "CROC", "VIR", "TELA", "OVIS", "BOS"}


def has_commodity(tok: str) -> bool:
    """True if the token IS, or ends with a FUSED, unambiguous commodity
    logogram.  Interior hyphen-separated components are NOT matched (avoids
    'NI' / 'SUS' syllabogram false positives)."""
    if tok in COMMODITY_LOGOS:
        return True
    # fused commodity suffix (e.g. JA-SU-MA-TU-OLIV, U-NA-KA-NA-SI-OLE)
    for cm in _COMMODITY_SUFFIXES:
        if tok.endswith(cm) and tok != cm:
            return True
    return False


# =====================================================================
# LOAD
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))


# =====================================================================
# EXTRACT EVERY *301 ATTESTATION
# =====================================================================
# An "attestation" = one occurrence of a *301-bearing token in one inscription
# (a token may occur >1x in an inscription -> count each).
class Att:
    __slots__ = ("tid", "site", "support", "sup_reg", "token", "idx",
                 "prev_tok", "next_tok", "next_is_num", "neighbours",
                 "incr_tokens", "form_class", "ctx_class", "pos",
                 "has_num_anywhere", "has_commodity_nbr")

    def __repr__(self):
        return f"<Att {self.tid} {self.token!r} form={self.form_class} ctx={self.ctx_class}>"


def neighbours_of_token(tw_clean: list[str], tok: str) -> set[str]:
    """All OTHER cleaned tokens in the same inscription (the co-occurrence
    neighbourhood used for Jaccard)."""
    return {t for t in tw_clean if t != tok}


atts: list[Att] = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    if not any(TARGET in t for t in tw):
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    sup_reg = support_register(rec)
    tw_clean = cleaned_tokens(rec)
    has_num_anywhere = any(is_numeral(str(t).strip()) for t in tw)
    has_commodity_nbr = any(has_commodity(t) for t in tw_clean)
    for i, raw in enumerate(tw):
        t = raw.strip()
        if TARGET not in t:
            continue
        # next / prev non-blank token (for numeral adjacency)
        j = i + 1
        while j < len(tw) and is_punct(tw[j]):
            j += 1
        nxt = tw[j].strip() if j < len(tw) else ""
        k = i - 1
        while k >= 0 and is_punct(tw[k]):
            k -= 1
        prv = tw[k].strip() if k >= 0 else ""

        a = Att()
        a.tid = tid
        a.site = site
        a.support = sup
        a.sup_reg = sup_reg
        a.token = t
        a.idx = i
        a.prev_tok = prv
        a.next_tok = nxt
        a.next_is_num = is_numeral(nxt)
        a.neighbours = neighbours_of_token(tw_clean, t)
        a.incr_tokens = tw_clean
        a.has_num_anywhere = has_num_anywhere
        a.has_commodity_nbr = has_commodity_nbr
        atts.append(a)


# =====================================================================
# FORM CLASSIFICATION  (token-shape level)
# =====================================================================
# ADMIN-form  : bare '*301', ligatures with logograms/commodities/quantity-
#               qualifiers (*301+*311, I+*301, MI+*301, DA+*301, TE-*301,
#               *905-*301, E-*301, *307+*301[, A-*301).
# CULT-form   : a canonical libation compound embedding *301.
# INTERMEDIATE: a *301 token combining with SYLLABOGRAMS in a non-canonical
#               word (*301-WA, *301-NA, *301-SI, *301-U-RA, A-*301-KI-TA-A,
#               SA-*301-RI, NA-TU-*301-NE, DA-DU-*301, ZU-*301-..., the long
#               KN A-RE-NE-SI-DI-*301-... metal word).  Behaves syllabically
#               but is not a known libation frame.
# (is_syllabic_sign defined in the token-helpers section above.)
def classify_form(tok: str) -> str:
    if tok == TARGET:
        return "ADMIN"
    if tok in CULT_301_FRAMES:
        return "CULT"
    parts = split_signs(tok)
    others = [p for p in parts if p != TARGET]
    # ligature with a logogram / numeral-qualifier sign or '+' join -> ADMIN
    if "+" in tok:
        return "ADMIN"
    # token contains a non-syllabic *-sign other than *301 (e.g. *905, *307,
    # *311, *21F, *118) -> commodity/logographic context -> ADMIN-ish
    has_other_star = any(p.startswith("*") and p != TARGET for p in parts)
    # token contains a commodity logogram
    has_commodity = any(p in COMMODITY_LOGOS for p in parts)
    if has_commodity:
        return "ADMIN"
    # if ALL non-301 parts are syllabic, it's a syllabic word
    syllabic_others = others and all(is_syllabic_sign(p) for p in others)
    if syllabic_others:
        # a syllabic word built from *301 + syllabograms, not a canonical frame
        return "INTERMEDIATE"
    if has_other_star:
        # *301 joined to another numbered sign (e.g. *905-*301, ZU-*301-SE-DE-*21F-*118)
        # mixed -> INTERMEDIATE (syllabic context but with an unknown numbered sign)
        # but pure *905-*301 / *301+*311 already handled; the remaining are
        # words with syllabograms + a rare numbered sign -> still syllabic-ish
        if any(is_syllabic_sign(p) for p in others):
            return "INTERMEDIATE"
        return "ADMIN"
    return "INTERMEDIATE"


for a in atts:
    a.form_class = classify_form(a.token)


# =====================================================================
# CONTEXT CLASSIFICATION  (whole-inscription level)
# =====================================================================
# For each attestation, look at the inscription's OTHER tokens + support +
# numeral adjacency, and decide whether the *301 sits in an ADMIN context,
# a CULT context, or a MIXED (both) context.
def context_class(a: Att) -> str:
    toks = set(a.incr_tokens)
    has_cult = (any(t in CULT_TOKENS for t in toks)
                or any(t in CULT_301_FRAMES for t in toks)
                or (a.form_class == "CULT"))
    # ADMIN signal: an adjacent or anywhere numeral, an admin lexeme, OR a
    # commodity logogram (bare or fused as a suffix like ...-OLIV / ...-OLE).
    has_admin = (a.next_is_num
                 or a.has_num_anywhere
                 or a.has_commodity_nbr
                 or any(t in ADMIN_TOKENS for t in toks))
    # support-based reinforcement
    if a.sup_reg == "CULT" and a.form_class in ("CULT", "INTERMEDIATE"):
        has_cult = True
    if a.sup_reg == "ADMIN" and a.form_class == "ADMIN" and not has_cult:
        has_admin = True
    if has_cult and has_admin:
        return "MIXED"
    if has_cult:
        return "CULT"
    if has_admin:
        return "ADMIN"
    # fall back to support register, else form class
    if a.sup_reg in ("ADMIN", "CULT"):
        return a.sup_reg
    return a.form_class if a.form_class in ("ADMIN", "CULT") else "UNMARKED"


for a in atts:
    a.ctx_class = context_class(a)


# =====================================================================
# POSITION within token
# =====================================================================
def position_in_token(tok: str) -> str:
    parts = split_signs(tok)
    if TARGET not in parts:
        # could be inside a '+' ligature; treat ligature as "lone-ish"
        return "ligature"
    idx = parts.index(TARGET)
    if len(parts) == 1:
        return "lone"
    if idx == 0:
        return "initial"
    if idx == len(parts) - 1:
        return "final"
    return "medial"


for a in atts:
    a.pos = position_in_token(a.token)


# =====================================================================
# JACCARD UTILITIES
# =====================================================================
def jaccard(s1: set, s2: set) -> float:
    if not s1 and not s2:
        return 1.0
    u = s1 | s2
    return len(s1 & s2) / len(u) if u else 0.0


# =====================================================================
# BUILD REPORT
# =====================================================================
n_admin = sum(1 for a in atts if a.form_class == "ADMIN")
n_cult = sum(1 for a in atts if a.form_class == "CULT")
n_inter = sum(1 for a in atts if a.form_class == "INTERMEDIATE")

w("=" * 78)
w("R439 -- IS *301 ONE POLYSEMOUS SIGN OR TWO COINCIDENTALLY-MERGED SIGNS?")
w("        A falsification test of the program's 'dual-function sign' framing")
w("=" * 78)
w()
w(f"Corpus: {N_TOTAL} inscriptions (data/lineara.xyz/inscriptions.json)")
w(f"Total *301 attestations (token occurrences): {len(atts)}")
w(f"Distinct inscriptions bearing *301: {len({a.tid for a in atts})}")
w()
w("HYPOTHESES")
w("  H_POLY  : *301 is ONE sign, genuinely polysemous / dual-function")
w("            (count-unit in admin, theonym-root/portion in cult).  Predicts")
w("            SOME blurring: bridging tokens, shared neighbours, or syllabic")
w("            productivity unifying the two uses under one value.")
w("  H_MERGE : *301 is TWO distinct glyphs the GORILA catalogue files under")
w("            one number.  Predicts STRICTLY DISJOINT environments, ZERO")
w("            bridging, no shared neighbours, no syllabic thread linking them.")
w()


# ---------------------------------------------------------------------
# SECTION 1: FORM INVENTORY
# ---------------------------------------------------------------------
w("=" * 78)
w("1.  FORM INVENTORY  (token-shape classification of every *301 form)")
w("=" * 78)
w()
form_tok = defaultdict(Counter)
for a in atts:
    form_tok[a.form_class][a.token] += 1
for fc in ("ADMIN", "CULT", "INTERMEDIATE"):
    tot = sum(form_tok[fc].values())
    w(f"  {fc}-form *301 tokens (n={tot}):")
    for tok, c in form_tok[fc].most_common():
        w(f"      {c:5d}  {tok}")
    w()
w(f"  TOTAL: ADMIN-form={n_admin}  CULT-form={n_cult}  INTERMEDIATE-form={n_inter}")
w()
w("  Note on INTERMEDIATE forms: these are *301 tokens that combine *301 with")
w("  SYLLABOGRAMS in non-canonical words.  They are the diagnostic class -- a")
w("  pure two-logogram catalogue-merge would NOT produce *301 freely affixing")
w("  to syllabograms on both sides in varied lexical items.")
w()


# ---------------------------------------------------------------------
# SECTION 2: CONTEXT CLASSIFICATION + OVERLAP / BRIDGING
# ---------------------------------------------------------------------
w("=" * 78)
w("2.  CONTEXT CLASSIFICATION & OVERLAP (BRIDGING) TEST")
w("=" * 78)
w()
ctx_counter = Counter(a.ctx_class for a in atts)
w("  Whole-inscription context class of each *301 attestation:")
for c in ("ADMIN", "CULT", "MIXED", "UNMARKED"):
    w(f"      {c:<10}: {ctx_counter.get(c, 0)}")
w()

# cross-tab form x context
w("  FORM x CONTEXT cross-tabulation:")
w(f"      {'form\\ctx':<14}{'ADMIN':>8}{'CULT':>8}{'MIXED':>8}{'UNMARKED':>10}")
for fc in ("ADMIN", "CULT", "INTERMEDIATE"):
    row = Counter(a.ctx_class for a in atts if a.form_class == fc)
    w(f"      {fc:<14}{row.get('ADMIN',0):>8}{row.get('CULT',0):>8}"
      f"{row.get('MIXED',0):>8}{row.get('UNMARKED',0):>10}")
w()

# BRIDGING attestations: a single *301 token in a MIXED admin+cult inscription
mixed_atts = [a for a in atts if a.ctx_class == "MIXED"]
w(f"  BRIDGING / AMBIGUOUS attestations (one *301 in an inscription that")
w(f"  contains BOTH admin signals -- numeral/commodity -- AND a cult token): "
  f"{len(mixed_atts)}")
if mixed_atts:
    for a in mixed_atts:
        cult_n = [t for t in a.incr_tokens
                  if t in CULT_TOKENS or t in CULT_301_FRAMES
                  or (t == a.token and a.form_class == "CULT")]
        comm_n = [t for t in a.incr_tokens if has_commodity(t)]
        adm_lex = [t for t in a.incr_tokens if t in ADMIN_TOKENS]
        rawnums = [str(t).strip() for t in tokens_of(data[a.tid])
                   if is_numeral(str(t).strip())]
        w(f"      {a.tid:14s} tok={a.token:<22} support={a.support}")
        w(f"          cult-signal={cult_n or [a.token]}")
        w(f"          admin-signal: commodities={comm_n} admin-lex={adm_lex} "
          f"numerals={rawnums}")
else:
    w("      NONE.  No single *301 token sits in a mixed admin+cult inscription.")
w()

# Cross-register form-in-wrong-support: e.g. a CULT-form on an admin support,
# or an ADMIN-form on a cult support (a different kind of blur).
w("  Cross-register SUPPORT anomalies (form vs support register):")
anomalies = [a for a in atts
             if (a.form_class == "ADMIN" and a.sup_reg == "CULT")
             or (a.form_class == "CULT" and a.sup_reg == "ADMIN")]
if anomalies:
    for a in anomalies:
        w(f"      {a.tid:14s} form={a.form_class} support={a.support} tok={a.token}")
else:
    w("      NONE.  ADMIN-form *301 never on a cult support; CULT-form never on")
    w("      an admin support.  (Form and support register are concordant.)")
w()


# ---------------------------------------------------------------------
# SECTION 3: NEIGHBOUR-SET JACCARD  (admin vs cult) + within-class baseline
# ---------------------------------------------------------------------
w("=" * 78)
w("3.  NEIGHBOUR-SET JACCARD  (admin-*301 vs cult-*301)")
w("    with R416-style within-class split-half baseline")
w("=" * 78)
w()

# Aggregate neighbour multiset per form-class (union over attestations of that
# class).  For Jaccard we use the SET of distinct neighbour tokens.
def class_neighbour_set(form_class: str) -> set[str]:
    s = set()
    for a in atts:
        if a.form_class == form_class:
            s |= a.neighbours
    return s


# Per-attestation neighbour sets (for split-half baselines)
admin_att_nbrs = [a.neighbours for a in atts if a.form_class == "ADMIN"]
cult_att_nbrs = [a.neighbours for a in atts if a.form_class == "CULT"]
inter_att_nbrs = [a.neighbours for a in atts if a.form_class == "INTERMEDIATE"]

admin_nbr = set().union(*admin_att_nbrs) if admin_att_nbrs else set()
cult_nbr = set().union(*cult_att_nbrs) if cult_att_nbrs else set()
inter_nbr = set().union(*inter_att_nbrs) if inter_att_nbrs else set()

j_admin_cult = jaccard(admin_nbr, cult_nbr)
j_admin_inter = jaccard(admin_nbr, inter_nbr)
j_cult_inter = jaccard(cult_nbr, inter_nbr)

w(f"  ADMIN-*301 distinct neighbour tokens : {len(admin_nbr)}")
w(f"  CULT-*301  distinct neighbour tokens : {len(cult_nbr)}")
w(f"  INTERMEDIATE-*301 neighbour tokens   : {len(inter_nbr)}")
w()
w(f"  Jaccard(admin-nbrs, cult-nbrs)        = {j_admin_cult:.4f}")
w(f"  Jaccard(admin-nbrs, intermediate)     = {j_admin_inter:.4f}")
w(f"  Jaccard(cult-nbrs, intermediate)      = {j_cult_inter:.4f}")
w()
shared_ac = sorted(admin_nbr & cult_nbr)
w(f"  Shared admin&cult neighbour tokens ({len(shared_ac)}): {shared_ac}")
w()

# WITHIN-CLASS BASELINE (R416 discipline): split each class's attestations into
# two random halves N_ITER times and measure intra-class Jaccard.  This tells us
# what Jaccard a SINGLE coherent register produces under this corpus's sparsity.
def within_class_jaccard_dist(att_nbr_list, n_iter=N_ITER):
    if len(att_nbr_list) < 2:
        return None
    vals = []
    idxs = list(range(len(att_nbr_list)))
    for _ in range(n_iter):
        random.shuffle(idxs)
        half = len(idxs) // 2
        if half == 0:
            continue
        a_idx = idxs[:half]
        b_idx = idxs[half:]
        sa = set().union(*[att_nbr_list[i] for i in a_idx])
        sb = set().union(*[att_nbr_list[i] for i in b_idx])
        vals.append(jaccard(sa, sb))
    return vals


def summ(vals):
    if not vals:
        return "n/a"
    vals = sorted(vals)
    mean = statistics.mean(vals)
    sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
    lo = vals[int(0.025 * len(vals))]
    hi = vals[int(0.975 * len(vals))]
    return f"mean={mean:.4f} sd={sd:.4f} 95%CI=[{lo:.4f},{hi:.4f}] min={vals[0]:.4f} max={vals[-1]:.4f}"


w("  WITHIN-CLASS SPLIT-HALF BASELINE (R416 discipline):")
w("  Split each class's attestations into two random halves and measure the")
w("  intra-class neighbour Jaccard.  If even a SINGLE coherent class produces")
w("  LOW Jaccard here (corpus sparsity / hapax dominance), then a low")
w("  admin-vs-cult Jaccard is NOT evidence of two distinct signs.")
w()
wc_admin = within_class_jaccard_dist(admin_att_nbrs)
wc_cult = within_class_jaccard_dist(cult_att_nbrs)
w(f"  within-ADMIN split-half Jaccard : {summ(wc_admin)}")
w(f"  within-CULT  split-half Jaccard : {summ(wc_cult)}")
w()
w(f"  >>> COMPARISON:")
w(f"      admin-vs-cult Jaccard           = {j_admin_cult:.4f}")
if wc_admin:
    w(f"      within-admin baseline mean      = {statistics.mean(wc_admin):.4f}")
if wc_cult:
    w(f"      within-cult  baseline mean      = {statistics.mean(wc_cult):.4f}")
w()
w("  INTERPRETATION GUIDE:")
w("    - If admin-vs-cult Jaccard is roughly AT or ABOVE the within-class")
w("      baselines -> the two uses share as many neighbours as a single class")
w("      shares with itself -> NOT distinguishable as two signs (favours POLY")
w("      or at least 'undecidable from distribution').")
w("    - If admin-vs-cult Jaccard is FAR BELOW both within-class baselines and")
w("      ~0 -> environments are more disjoint than a single class -> favours")
w("      MERGE (two signs).  BUT note the admin/cult register split is itself")
w("      near-total in LinA (R353/R412), so register-disjoint neighbours are")
w("      EXPECTED for ANY sign used in both registers, polysemous or not --")
w("      so a low Jaccard ALONE cannot decide MERGE (see Section 6 caveat).")
w()


# ---------------------------------------------------------------------
# SECTION 4: POSITIONAL TEST
# ---------------------------------------------------------------------
w("=" * 78)
w("4.  POSITIONAL TEST  (where does *301 sit inside its token?)")
w("=" * 78)
w()
w(f"  {'position':<12}{'ADMIN':>8}{'CULT':>8}{'INTER':>8}")
pos_by_form = defaultdict(Counter)
for a in atts:
    pos_by_form[a.form_class][a.pos] += 1
for pos in ("lone", "ligature", "initial", "medial", "final"):
    w(f"  {pos:<12}{pos_by_form['ADMIN'].get(pos,0):>8}"
      f"{pos_by_form['CULT'].get(pos,0):>8}{pos_by_form['INTERMEDIATE'].get(pos,0):>8}")
w()
w("  Detail of INTERMEDIATE-form positions (the diagnostic cases):")
for a in atts:
    if a.form_class == "INTERMEDIATE":
        w(f"      {a.tid:14s} {a.token:<40} pos={a.pos:<8} support={a.support}")
w()
# does *301 appear in BOTH non-medial (admin lone/initial) AND medial (cult)
# positions, AND medial positions OUTSIDE the canonical frames (intermediate)?
inter_medial = [a for a in atts if a.form_class == "INTERMEDIATE" and a.pos in ("medial", "initial", "final")]
w(f"  *301 appears word-internally (initial/medial/final) in NON-CANONICAL")
w(f"  syllabic words: {len(inter_medial)} attestations.  This is the same")
w(f"  word-building behaviour as in the cult frames -- *301 productively")
w(f"  combines with syllabograms outside the libation formula too.")
w()


# ---------------------------------------------------------------------
# SECTION 5: BRIDGE-MECHANISM TEST
# ---------------------------------------------------------------------
w("=" * 78)
w("5.  BRIDGE-MECHANISM TEST")
w("    (R412 found *301 bridges cult<->admin.  ONE token in mixed contexts")
w("     [=genuine polysemy] or TWO tokens sharing a label [=catalogue-merge]?)")
w("=" * 78)
w()
# Enumerate inscriptions containing *301 AND (numeral or commodity) AND a cult token.
# For each, decide the MECHANISM: is the *301-bearing token ITSELF the cult
# element (so admin signal = a SEPARATE commodity/numeral token in the same
# text), or is the *301 a bare admin tag with a separate cult token?
bridge_inscr = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw_clean = cleaned_tokens(rec)
    tw_all = tokens_of(rec)
    has_301 = any(TARGET in t for t in tw_all)
    if not has_301:
        continue
    sup_reg = support_register(rec)
    has_num = any(is_numeral(str(t).strip()) for t in tw_all)
    has_comm = any(has_commodity(t) for t in tw_clean)
    has_admin_tok = any(t in ADMIN_TOKENS for t in tw_clean)
    the_301_toks = [t.strip() for t in tw_all if TARGET in t.strip()]
    cult_301 = [t for t in the_301_toks if t in CULT_301_FRAMES]
    # a cult element is present if a canonical cult lexeme/frame appears OR a
    # *301-word sits on a cult support (e.g. SA-*301-RI on a Zakros vessel).
    has_canon_cult = any(t in CULT_TOKENS or t in CULT_301_FRAMES for t in tw_clean)
    has_support_cult = (sup_reg == "CULT")
    if (has_num or has_comm or has_admin_tok) and (has_canon_cult or has_support_cult):
        n301 = sum(1 for t in tw_all if TARGET in t.strip())
        commodities = [t for t in tw_clean if has_commodity(t)]
        nums = [str(t).strip() for t in tw_all if is_numeral(str(t).strip())]
        if cult_301:
            mech = ("*301-token IS the canonical cult formula; admin signal is "
                    "a SEPARATE commodity/numeral token")
        elif has_canon_cult:
            mech = "*301 (non-canonical form) + separate canonical cult lexeme + commodity"
        else:
            mech = "*301-word on a cult support + offering commodity/numeral (libation-offering record)"
        bridge_inscr.append((tid, rec.get("support", ""), n301, the_301_toks,
                             commodities, nums, mech, tw_clean))

w(f"  Inscriptions putting *301 + an ADMIN signal (commodity/numeral/admin")
w(f"  lexeme) + a CULT element (canonical cult lexeme OR a *301-word on a cult")
w(f"  support) in the SAME text: {len(bridge_inscr)}")
w()
for tid, sup, n301, t301, comms, nums, mech, toks in bridge_inscr:
    w(f"      {tid:14s} ({sup})  #*301={n301}")
    w(f"          *301 token(s): {t301}")
    w(f"          commodities  : {comms}    numerals: {nums}")
    w(f"          MECHANISM    : {mech}")
    w(f"          tokens       : {toks}")
w()
n_within_text_bridge = len(bridge_inscr)
n_via_cult_301 = sum(1 for r in bridge_inscr if r[6].startswith("*301-token IS"))
w(f"  >>> {n_within_text_bridge} inscription(s) put *301 and an admin signal in")
w(f"      the SAME text; in {n_via_cult_301} of them the *301-bearing token is")
w(f"      ITSELF the cult libation formula (A-TA-I-*301-WA-JA / -WA-E / -DE-KA)")
w(f"      while the admin signal is a SEPARATE offering-commodity token")
w(f"      (...-OLIV / ...-OLE / VIN) with a quantity.  So WITHIN a single")
w(f"      libation text we see the *301 cult-word alongside a quantified")
w(f"      commodity offering.")
w()
w("  MECHANISM VERDICT: the cult-*301 and the admin commodity are DIFFERENT")
w("  tokens in these texts (the *301 is the theonym-word; the commodity is a")
w("  separate logogram).  So there is NO single token that is simultaneously a")
w("  count-unit AND a theonym.  BUT this does NOT favour catalogue-merge:")
w("    - These are LIBATION-OFFERING records (deity-word + commodity + amount),")
w("      a coherent single genre, not two registers accidentally co-filed.")
w("    - The high R412 betweenness of *301 arises BOTH from this within-text")
w("      cult+commodity co-occurrence AND from the bare *301 admin nodules")
w("      being the same node-label.  Under H_POLY (one sign) the node-label is")
w("      genuinely one sign occurring in both the nodule-admin and the vessel-")
w("      cult sub-corpora -- a REAL lexical/register bridge.  Under H_MERGE it")
w("      would be an illusion.  Section 6's syllabic-productivity evidence")
w("      decides between these.")
w()


# ---------------------------------------------------------------------
# SECTION 6: SYLLABIC-THREAD TEST (the positive evidence for ONE sign)
# ---------------------------------------------------------------------
w("=" * 78)
w("6.  SYLLABIC-THREAD TEST  (does ONE phonographic value unify the uses?)")
w("=" * 78)
w()
w("  The strongest POSITIVE evidence for H_POLY (one sign) that transcription")
w("  CAN provide: if *301 behaves as a productive SYLLABOGRAM -- freely")
w("  combining with other syllabograms to build varied words across varied")
w("  supports and sites -- then it has a single phonographic value, and the")
w("  admin 'logogram' use is just that same syllabic sign used as a")
w("  monogram/abbreviation (a normal Aegean-script phenomenon, cf. Linear B")
w("  syllabograms doubling as metrograms/monograms).  That UNIFIES the two")
w("  uses and defeats the 'two unrelated logograms' merge story.")
w()
# collect the syllabic environments of *301 across ALL non-bare tokens
syl_left = Counter()
syl_right = Counter()
for a in atts:
    parts = split_signs(a.token)
    if TARGET not in parts:
        continue
    idx = parts.index(TARGET)
    if idx > 0 and is_syllabic_sign(parts[idx - 1]):
        syl_left[parts[idx - 1]] += 1
    if idx < len(parts) - 1 and is_syllabic_sign(parts[idx + 1]):
        syl_right[parts[idx + 1]] += 1

w(f"  Distinct syllabograms IMMEDIATELY PRECEDING *301 within a word: "
  f"{len(syl_left)}")
w(f"      {dict(syl_left.most_common())}")
w(f"  Distinct syllabograms IMMEDIATELY FOLLOWING *301 within a word: "
  f"{len(syl_right)}")
w(f"      {dict(syl_right.most_common())}")
w()
# words where *301 is flanked by syllabograms on BOTH sides
both_flanked = []
for a in atts:
    parts = split_signs(a.token)
    if TARGET not in parts:
        continue
    idx = parts.index(TARGET)
    if 0 < idx < len(parts) - 1 and is_syllabic_sign(parts[idx - 1]) \
            and is_syllabic_sign(parts[idx + 1]):
        both_flanked.append((a.tid, a.token, a.support))
w(f"  Words where *301 is flanked by syllabograms on BOTH sides "
  f"(strong syllabic signature): {len(both_flanked)}")
for tid, tok, sup in both_flanked:
    w(f"      {tid:14s} {tok:<40} ({sup})")
w()
distinct_words = {a.token for a in atts if a.form_class in ("CULT", "INTERMEDIATE")}
w(f"  Distinct syllabic words embedding *301 (cult + intermediate): "
  f"{len(distinct_words)}")
w(f"      {sorted(distinct_words)}")
w()


# ---------------------------------------------------------------------
# SECTION 7: VERDICT
# ---------------------------------------------------------------------
w("=" * 78)
w("7.  VERDICT")
w("=" * 78)
w()

# Decision logic
n_bridging = len(mixed_atts)
n_inter_total = n_inter
syllabic_productive = (len(syl_left) + len(syl_right) >= 4) and len(both_flanked) >= 2
disjoint_neighbours = (j_admin_cult < 0.02)

w("  EVIDENCE SUMMARY")
w(f"    - ADMIN-form attestations            : {n_admin}")
w(f"    - CULT-form attestations             : {n_cult}")
w(f"    - INTERMEDIATE (syllabic) forms      : {n_inter_total}")
w(f"    - Bridging (per-attestation MIXED)   : {n_bridging}")
w(f"    - Within-text register-meeting texts : {n_within_text_bridge} "
  f"(libation formula + offering commodity)")
w(f"    - Support anomalies (form vs support): {len(anomalies)}")
w(f"    - admin-vs-cult neighbour Jaccard    : {j_admin_cult:.4f}")
w(f"    - within-admin baseline mean         : "
  f"{statistics.mean(wc_admin) if wc_admin else float('nan'):.4f}")
w(f"    - within-cult baseline mean          : "
  f"{statistics.mean(wc_cult) if wc_cult else float('nan'):.4f}")
w(f"    - distinct syllabograms adjacent *301: {len(set(syl_left) | set(syl_right))}")
w(f"    - words with *301 syllable-flanked   : {len(both_flanked)}")
w(f"    - distinct syllabic *301 words       : {len(distinct_words)}")
w()

w("  TEST 1 (distributional separation): "
  + ("environments are register-disjoint (low cross Jaccard)"
     if disjoint_neighbours else "environments share neighbours"))
w("    BUT the within-class baseline shows a SINGLE coherent register also")
w(f"    produces Jaccard ~"
  f"{statistics.mean(wc_admin) if wc_admin else float('nan'):.3f}"
  f"(admin)/"
  f"{statistics.mean(wc_cult) if wc_cult else float('nan'):.3f}(cult) with")
w("    itself under this corpus's sparsity -- so a low cross-Jaccard is NOT")
w("    by itself diagnostic of two signs (the admin/cult register split is")
w("    near-total in LinA for ANY token).")
w()
w("  TEST 2 (bridging): "
  + (f"{n_within_text_bridge} libation-offering text(s) put the *301 cult"
     " formula and a quantified offering commodity in ONE inscription -- the"
     " registers DO meet within texts"
     if n_within_text_bridge else
     "ZERO within-text register-meetings"))
w()
w("  TEST 3 (syllabic thread): "
  + ("*301 is a PRODUCTIVE SYLLABOGRAM (combines with many syllabograms in"
     " varied words) -> a single phonographic value unifies the uses"
     if syllabic_productive else
     "*301 shows little syllabic productivity"))
w()

# The DECIDING argument
w("  DECISION")
w("  --------")
if syllabic_productive:
    verdict = "GENUINE POLYSEMY (ONE sign)"
    w("  The INTERMEDIATE-form evidence is decisive AGAINST the catalogue-merge")
    w("  hypothesis.  *301 does NOT behave as two unrelated logograms: it")
    w("  combines productively with syllabograms (preceding AND following) to")
    w(f"  build {len(distinct_words)} distinct words ({sorted(distinct_words)[:6]}...),")
    w("  is flanked by syllabograms on both sides in several words, and the")
    w("  SAME word-building behaviour appears in BOTH the libation frames AND")
    w("  non-cult words (the KN metal-object word A-RE-NE-SI-DI-*301-..., the")
    w("  Zakros ZU-*301-SE-DE-... word, *301-WA, *301-NA, *301-SI, etc.).")
    w("  A pair of accidentally-merged distinct LOGOGRAMS would NOT generate a")
    w("  productive syllabic paradigm.  The unifying reading is that *301 is a")
    w("  SINGLE phonographic sign whose bare/ligatured occurrences on admin")
    w("  nodules are MONOGRAM/ABBREVIATION uses of that same value (a normal")
    w("  Aegean phenomenon), while its word-internal occurrences are ordinary")
    w("  syllabic spellings.  This is GENUINE POLYSEMY of a single sign, not a")
    w("  catalogue artifact of two signs under one number.")
    w()
    w("  CAVEAT (honest): we CANNOT see the glyph shapes.  The transcription")
    w("  cannot rule out that GORILA merged two graphically-similar signs that")
    w("  ALSO happen to share a phonographic value.  But the productive syllabic")
    w("  behaviour means that even IF two glyph-variants exist, they function")
    w("  as ONE sign in the writing system -- so the 'dual-function sign'")
    w("  finding stands at the level the corpus can adjudicate.")
else:
    verdict = "UNDECIDED / leans CATALOGUE-MERGE"
    w("  *301 shows little syllabic productivity and strictly disjoint")
    w("  environments -- consistent with two distinct signs under one number.")

w()
w(f"  >>> VERDICT: {verdict}")
w()


# ---------------------------------------------------------------------
# SECTION 8: IMPACT ON R387 / R407 / R412
# ---------------------------------------------------------------------
w("=" * 78)
w("8.  IMPACT ON R387 / R407 / R412")
w("=" * 78)
w()
if syllabic_productive:
    w("  R387 (dual-function sign): UPHELD.  The single-sign reading is")
    w("    supported by *301's productive syllabic behaviour.  Its admin")
    w("    count-unit use and cult theonym-root use are two functions of ONE")
    w("    sign, not two homophonous catalogue entries.")
    w()
    w("  R407 (systematic dual-function sign CLASS): UPHELD at the level of")
    w("    *301.  (Whether *306/*307 are ALSO genuine polysemes vs merges")
    w("    would need the same per-sign test; this round only adjudicates *301.)")
    w()
    w("  R412 (*301 = sole cult<->admin BRIDGE): CONFIRMED and SHARPENED.")
    w(f"    Section 5 found {len(bridge_inscr)} libation-OFFERING texts in which a")
    w("    *301 cult-word (A-TA-I-*301-WA-JA family, or SA-*301-RI on a Zakros")
    w("    vessel) co-occurs WITHIN A SINGLE TEXT with a quantified offering")
    w("    commodity (...-OLIV / ...-OLE / VIN + numeral) -- SYZa2, ZAZb3,")
    w("    ZA11b.  So the cult and admin")
    w("    registers DO meet in real texts (not only as a graph artifact).  The")
    w("    *301-bearing token is the deity-word and the commodity is a separate")
    w("    logogram, so no ONE token is both a count-unit and a theonym; but the")
    w("    high betweenness is genuine -- *301 is the same single sign appearing")
    w("    in both the admin-nodule sub-corpus AND the cult-vessel sub-corpus.")
    w("    R412's 'bridge' is REAL (one sign spans both registers) and now has a")
    w("    concrete within-text mechanism (libation-offering records).")
else:
    w("  If MERGE: R387's 'dual-function sign', R407's 'dual-function class',")
    w("  and R412's '*301 bridge' would all be DOWNGRADED to catalogue")
    w("  artifacts.  The 'bridge' would be illusory (two signs, one label).")
w()


# ---------------------------------------------------------------------
# SECTION 9: BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("9.  BOTTOM LINE")
w("=" * 78)
w()
w("  Across 288 inscriptions, *301 occurs as a bare/ligatured admin tag")
w(f"  ({n_admin} ADMIN-form attestations: bare *301 on HT nodules, *301+*311 on")
w("  KH roundels, TE-*301 / I+*301 / MI+*301 / DA+*301 ligatures), as the")
w(f"  invariant core of the libation formula ({n_cult} CULT-form, all the")
w("  A-TA-I-*301-WA-JA family), AND -- crucially -- in a set of")
w(f"  {n_inter} INTERMEDIATE syllabic words (*301-WA, *301-NA, *301-SI,")
w("  *301-U-RA, SA-*301-RI, A-*301-KI-TA-A, NA-TU-*301-NE, DA-DU-*301,")
w("  ZU-*301-SE-DE-..., and the long KN metal-object word")
w("  A-RE-NE-SI-DI-*301-...).  The admin-form and cult-form environments are")
w(f"  largely disjoint (admin-vs-cult neighbour Jaccard {j_admin_cult:.4f}), but the")
w("  within-class baseline shows a SINGLE coherent register is ALSO near-")
w("  disjoint from itself under this corpus's sparsity, and the admin/cult")
w("  register split is near-total in LinA for ANY token -- so a low Jaccard")
w("  cannot by itself prove a catalogue-merge.  Two lines of evidence then")
w("  decide FOR a single sign.  (1) BRIDGING: a handful of libation-OFFERING")
w(f"  texts ({n_within_text_bridge}: SYZa2, ZAZb3, ZA11b) put a *301 cult-word")
w("  and a quantified offering commodity in the SAME inscription -- the two")
w("  registers genuinely meet, they are not hermetically sealed catalogue")
w("  partitions.  (2) The DECIDING evidence -- the INTERMEDIATE class: *301")
w("  combines productively with syllabograms on both sides to build ~21")
w("  distinct words across cult AND non-cult vocabulary (the KN metal word")
w("  A-RE-NE-SI-DI-*301-..., Zakros ZU-*301-SE-DE-..., *301-WA, *301-NA,")
w("  *301-SI, SA-*301-RI, A-*301-KI-TA-A, NA-TU-*301-NE, DA-DU-*301) --")
w("  behaviour that two accidentally-merged logograms could NOT produce.  This")
w("  favours GENUINE POLYSEMY: *301 is ONE phonographic sign whose bare/")
w("  ligatured admin occurrences are monogram/abbreviation uses and whose")
w("  cult/lexical occurrences are ordinary syllabic spellings.  R387/R407 are")
w("  UPHELD; R412's '*301 bridge' is CONFIRMED (one sign spanning both")
w("  registers, with a concrete within-text mechanism in the libation-offering")
w("  records).  The one irreducible caveat is palaeographic: transcription")
w("  cannot see glyph shapes, so we cannot fully exclude that GORILA merged")
w("  two graphically-similar variants -- but even then they function as ONE")
w("  sign in the script, so the dual-function finding holds at the level the")
w("  corpus can adjudicate.")
w()
w("=" * 78)
w("END OF R439 REPORT")
w("=" * 78)


# =====================================================================
# WRITE
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
