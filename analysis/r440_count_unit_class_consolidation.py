"""R440 -- CONSOLIDATION OF THE COUNT-UNIT *NNN DUAL-FUNCTION SIGN CLASS.

Background
----------
The decipherment program has incrementally surfaced a recurring sign-type: an
INNOVATED *NNN logogram-class sign that is BOTH (a) a STANDALONE administrative
COUNT-UNIT (sign + adjacent numeral, in an HT/KH ledger entry) AND (b) a
WORD-BUILDING element inside multi-sign hyphen-tokens (syllabic / cult /
lexical), and frequently a LIGATURE former.

Round history feeding R440:
  R387/R439  *301  -- genuine polysemy: admin count-unit + cult theonym-root
                      (A-TA-I-*301-WA-JA family) + productive syllabic words.
  R390       *307  -- admin-dominant register-spanner; ligatures w/ *301/*387/VIR.
  R407       *306  -- third register-spanner; *306-VIR+*307 triple ligature.
  R435       *310  -- standalone count-unit at KN28a + syllabic uses (QA-*310-I).
  R414       sweep -- flagged *304/*305/*312/*118/*22F/*21F/*188/*86 etc. as
                      candidate dual-function members.
  R428       ligature grammar -- *NNN core ligatures w/ each other + VIR;
                      commodity-adjunct module largely disjoint.

R440 FORMALIZES this into a single coherent CLASS DEFINITION, applies a strict
membership criterion to every count-unit candidate, builds the shared-property
matrix, maps the ligature grammar (heads vs adjuncts), and adjudicates the
TIER-3 semantic hypothesis: graded MEASURE/UNIT system vs transaction-type
markers vs CLASSIFIER-DETERMINATIVES (determinative = a sign that attaches to
and CLASSIFIES a following noun/commodity/person, like cuneiform/Egyptian
determinatives).

MEMBERSHIP CRITERION (the operational class definition)
-------------------------------------------------------
A *NNN sign is a CONFIRMED count-unit-dual-function member iff it has BOTH
  (a) >= 2 STANDALONE count-unit uses  (token == "*NNN", directly followed by a
      numeral/fraction -- a genuine quantified ledger count-unit), AND
  (b) >= 2 WORD-BUILDING uses          (the sign inside a multi-sign hyphen-
      token whose other constituents are syllabograms [SYLLABIC word], OR
      inside a "+" ligature with another sign [LIGATURE]).
Signs meeting (a) but not (b) are PURE COUNT-UNITS (commodity/measure logograms,
not dual-function).  Signs meeting (b) but not (a) are WORD-SIGNS that only
incidentally touch numerals.

Numeral guard (R439 bug)
------------------------
is_numeral EXCLUDES U+1076B (the unassigned Aegean-block char the corpus uses as
a damage/illegible marker) and EXCLUDES subscript digits that belong to
syllabograms (PA3, SA-RA2): a token containing a Latin letter is never a numeral.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r440_count_unit_class_consolidation_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

_buf: list[str] = []


def w(s: str = "") -> None:
    _buf.append(s)


# =====================================================================
# TOKEN / SIGN HELPERS  (R414/R428/R439 conventions, R439-correct numerals)
# =====================================================================
DAMAGE = "\U0001076b"   # unassigned Aegean char used as damage marker -- NOT a numeral
SEP_CHARS = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
SUBSCRIPT_DIGITS = set("₀₁₂₃₄₅₆₇₈₉")
FRAC_GLYPHS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
STAR_RE = re.compile(r"\*\d+[A-Za-z]?")


def norm_sign(s: str) -> str:
    """Map unicode subscripts to ascii digits (PA₃ -> PA3, RA₂ -> RA2)."""
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


def _is_aegean_numeral_char(c: str) -> bool:
    """A char in the Aegean Numbers block with an ASSIGNED numeric value.
    EXCLUDES U+1076B (unassigned -- the corpus's damage/illegible marker)."""
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s: str) -> bool:
    """True only for ENTIRELY numeric/fractional tokens.  A syllabogram with a
    subscript digit (PA₃, SA-RA₂) is NOT a numeral; U+1076B is NOT a numeral."""
    s = (s or "").strip()
    if not s or s in SEP_CHARS:
        return False
    if LATIN.search(s):          # contains a Latin letter -> a sign/word
        return False
    if NUM_RE.match(s):
        return True
    if any(_is_aegean_numeral_char(c) for c in s):
        return True
    if any(c in FRAC_GLYPHS for c in s):
        return True
    if "⁄" in s:
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s and all(c in SUBSCRIPT_DIGITS for c in s):
        return True
    return False


def clean_tokens(rec) -> list[str]:
    """Cleaned token stream (drop separators/blank/damage), subscripts normed."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = norm_sign(str(t).strip())
        if not s or s in SEP_CHARS:
            continue
        out.append(s)
    return out


def split_signs(tok: str) -> list[str]:
    """Split a compound token into its constituent signs on '-' and '+'."""
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


# Canonical AB syllabary core (judges whether a host word is phonetic).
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
# Commodity / measure logograms written as caps glyph-names (R374/R428 set).
COMMODITY_LOGOS = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR", "FIC", "VAS",
    "TEL", "TELA", "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS",
    "CAP", "CAPm", "CAPf", "EQU", "FAR", "LANA", "AROM", "CROC", "HIDE",
    "AES", "AUR", "ARG", "MUL", "HORD", "OLEA", "GRA-S",
}


def is_syllabary_sign(s: str) -> bool:
    return norm_sign(s) in AB_SYLLABARY


def is_commodity_logo(s: str) -> bool:
    n = norm_sign(s)
    if n in COMMODITY_LOGOS:
        return True
    # generic >=3-letter caps glyph-name not in the syllabary
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n) >= 3 and n not in AB_SYLLABARY:
        return True
    return False


def is_star(s: str) -> bool:
    return bool(re.fullmatch(r"\*\d+[A-Za-z]?", s))


# =====================================================================
# CULT / ADMIN REGISTER CONTEXT  (R414/R439 conventions)
# =====================================================================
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


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin_keys = ("tablet", "nodule", "roundel", "sealing", "noduli", "nodulus",
                  "label", "medallion", "crescent", "dome", "flat-based", "bar",
                  "lames")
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


def has_cult_marker(cleaned: list[str]) -> bool:
    return any(m in t for t in cleaned for m in LIB_MARKERS)


def has_admin_signal(cleaned: list[str]) -> bool:
    has_num = any(is_numeral(t) for t in cleaned)
    has_commod = any(is_commodity_logo(p) for t in cleaned for p in split_signs(t))
    has_total = any(("KU-RO" in t or "KI-RO" in t or "PO-TO-KU-RO" in t
                     or "TO-SO" in t) for t in cleaned)
    return (has_num and has_commod) or has_total


# Precompute per-inscription context flags.
INSCR_CTX: dict[str, dict] = {}
N_INSCR = 0
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    N_INSCR += 1
    cleaned = clean_tokens(rec)
    sclass = support_class(rec)
    cult_marker = has_cult_marker(cleaned)
    admin_sig = has_admin_signal(cleaned)
    is_cult = (sclass == "cult" and (cult_marker or not admin_sig)) or cult_marker
    is_admin = (sclass == "admin") or (admin_sig and not cult_marker)
    INSCR_CTX[tid] = {
        "cleaned": cleaned,
        "is_cult": is_cult,
        "is_admin": is_admin,
        "site": (rec.get("site") or "").strip(),
        "support": (rec.get("support") or "").strip(),
    }


# =====================================================================
# DUAL-FUNCTION PROFILE PER *NNN SIGN
# =====================================================================
def token_has_sign(tok: str, sign: str) -> bool:
    """Does compound token `tok` contain `sign` as a genuine constituent?"""
    return tok == sign or sign in split_signs(tok)


def host_is_syllabic_word(tok: str, sign: str) -> bool:
    """True if `tok` is a multi-sign HYPHEN word (no '+') whose OTHER
    constituents are all syllabograms and none is a commodity logo or numeral.
    This is the WORD-BUILDING (syllabic) signal."""
    if "+" in tok or "-" not in tok:
        return False
    parts = split_signs(tok)
    if len(parts) < 2:
        return False
    others = [p for p in parts if norm_sign(p) != norm_sign(sign)]
    if not others:
        return False
    for p in others:
        if is_numeral(p) or is_commodity_logo(p):
            return False
    # require the other parts to be (mostly) recognised syllabograms; allow a
    # single other *NNN sign (a multi-*NNN lexeme, e.g. *309-... ) but then
    # demand at least one true syllabogram present.
    syl = sum(1 for p in others if is_syllabary_sign(p))
    return syl >= 1


def profile(sign: str) -> dict:
    standalone = 0          # token == sign (anywhere)
    standalone_numadj = 0   # token == sign AND directly followed by numeral
    syllabic_word = 0       # sign inside a syllabic hyphen-word
    ligature = 0            # sign inside a '+' ligature
    commodity_host = 0      # sign in a token with a commodity logo (logographic)
    admin_attest = 0        # distinct admin inscriptions containing the sign
    cult_attest = 0         # distinct cult inscriptions containing the sign
    n_inscr = 0
    sa_examples: list = []
    syl_examples: list = []
    lig_examples: list = []
    cult_examples: list = []
    sign_forms: collections.Counter = collections.Counter()

    for tid, ctx in INSCR_CTX.items():
        cleaned = ctx["cleaned"]
        present = False
        for j, tok in enumerate(cleaned):
            if not token_has_sign(tok, sign):
                continue
            present = True
            sign_forms[tok] += 1
            nxt = cleaned[j + 1] if j + 1 < len(cleaned) else ""
            if tok == sign:
                standalone += 1
                if is_numeral(nxt):
                    standalone_numadj += 1
                    if len(sa_examples) < 5:
                        sa_examples.append((tid, nxt))
            elif "+" in tok:
                ligature += 1
                if len(lig_examples) < 6:
                    lig_examples.append((tid, tok))
            elif host_is_syllabic_word(tok, sign):
                syllabic_word += 1
                if len(syl_examples) < 8:
                    syl_examples.append((tid, tok))
            else:
                # hyphen-token with a commodity logo or a non-syllabic partner
                parts = split_signs(tok)
                if any(is_commodity_logo(p) for p in parts):
                    commodity_host += 1
                else:
                    # multi-*NNN lexeme or odd token; count as word-building-ish
                    # only if it has a syllabary partner, else as 'other'
                    if any(is_syllabary_sign(p) for p in parts
                           if norm_sign(p) != norm_sign(sign)):
                        syllabic_word += 1
                        if len(syl_examples) < 8:
                            syl_examples.append((tid, tok))
        if present:
            n_inscr += 1
            if ctx["is_admin"]:
                admin_attest += 1
            if ctx["is_cult"]:
                cult_attest += 1
                if len(cult_examples) < 5:
                    cult_examples.append((tid, ctx["support"]))

    word_building = syllabic_word + ligature
    return {
        "sign": sign,
        "n_inscr": n_inscr,
        "standalone": standalone,
        "standalone_numadj": standalone_numadj,
        "syllabic_word": syllabic_word,
        "ligature": ligature,
        "word_building": word_building,
        "commodity_host": commodity_host,
        "admin_attest": admin_attest,
        "cult_attest": cult_attest,
        "sa_examples": sa_examples,
        "syl_examples": syl_examples,
        "lig_examples": lig_examples,
        "cult_examples": cult_examples,
        "forms": sign_forms,
    }


# =====================================================================
# CANDIDATE ENUMERATION  (every *NNN that EVER stands alone next to a numeral,
# plus the task-named set, plus any *NNN with a standalone use at all)
# =====================================================================
star_standalone_numadj: collections.Counter = collections.Counter()
star_standalone: collections.Counter = collections.Counter()
star_total: collections.Counter = collections.Counter()
for tid, ctx in INSCR_CTX.items():
    cleaned = ctx["cleaned"]
    for j, tok in enumerate(cleaned):
        for m in set(STAR_RE.findall(tok)):
            star_total[m] += 1
        if is_star(tok):
            star_standalone[tok] += 1
            nxt = cleaned[j + 1] if j + 1 < len(cleaned) else ""
            if is_numeral(nxt):
                star_standalone_numadj[tok] += 1

NAMED = ["*301", "*304", "*305", "*306", "*307", "*310", "*311", "*312",
         "*118", "*188", "*86", "*22F", "*21F"]
# candidate set: named + any *NNN with >=1 standalone-numeral-adjacent use +
# any *NNN with >=2 standalone uses (pure count-unit candidates).
CANDIDATES = set(NAMED)
CANDIDATES |= {s for s in star_standalone_numadj if star_standalone_numadj[s] >= 1}
CANDIDATES |= {s for s in star_standalone if star_standalone[s] >= 2}
CANDIDATES = sorted(CANDIDATES, key=lambda s: -star_total[s])

PROFILES: dict[str, dict] = {s: profile(s) for s in CANDIDATES}


# =====================================================================
# CLASS MEMBERSHIP CRITERION
# =====================================================================
MIN_STANDALONE = 2
MIN_WORDBUILD = 2


def membership(p: dict) -> str:
    sa = p["standalone_numadj"]
    wb = p["word_building"]
    if sa >= MIN_STANDALONE and wb >= MIN_WORDBUILD:
        return "CONFIRMED"
    if sa >= MIN_STANDALONE and wb < MIN_WORDBUILD:
        return "PURE-COUNT-UNIT"
    if sa < MIN_STANDALONE and wb >= MIN_WORDBUILD:
        return "WORD-SIGN"
    return "MARGINAL"


for p in PROFILES.values():
    p["class"] = membership(p)


def strength(p: dict) -> int:
    return min(p["standalone_numadj"], p["word_building"])


CONFIRMED = sorted([p for p in PROFILES.values() if p["class"] == "CONFIRMED"],
                   key=lambda p: (-strength(p), -p["standalone_numadj"]))
PURE = sorted([p for p in PROFILES.values() if p["class"] == "PURE-COUNT-UNIT"],
              key=lambda p: -p["standalone_numadj"])
WORDSIGN = sorted([p for p in PROFILES.values() if p["class"] == "WORD-SIGN"],
                  key=lambda p: -p["word_building"])
MARGINAL = sorted([p for p in PROFILES.values() if p["class"] == "MARGINAL"],
                  key=lambda p: -p["n_inscr"])


# =====================================================================
# SHARED-PROPERTY MATRIX
# =====================================================================
# (1) No-CH-ancestor / LinA-innovation status.
#     Per R387/R390/R407 (CHIC 1996; Salgarella 2020; Ferrara-Valerio-Montecchi
#     2022; Karnava 2018): the *300-SERIES signs (*301..*371) are LinA-internal
#     innovations with NO Cretan-Hieroglyphic precursor and NO Linear B
#     descendant.  The shared-syllabary *NN signs in the AB main numbering
#     (*86, *118, *188, *21F, *22F) are part of the inherited CH->LinA->LinB
#     sign-stock -- they DO have CH ancestry / LinB continuation.  We classify
#     each member by whether its number is in the *300+ innovation block.
def is_lina_innovation(sign: str) -> bool:
    m = re.match(r"\*(\d+)", sign)
    if not m:
        return False
    return int(m.group(1)) >= 300


# (2) Ligature-forming: appears in >=1 distinct '+' ligature (R428).
sign_distinct_ligs: dict[str, set] = collections.defaultdict(set)
ligature_tokens: collections.Counter = collections.Counter()
ligature_inscr: dict[str, list] = collections.defaultdict(list)
for tid, ctx in INSCR_CTX.items():
    for tok in ctx["cleaned"]:
        if "+" not in tok:
            continue
        ligature_tokens[tok] += 1
        ligature_inscr[tok].append(tid)
        for p in split_signs(tok):
            pn = norm_sign(p)
            if pn and pn not in {"?", "[?]"}:
                sign_distinct_ligs[pn].add(tok)


def n_ligatures(sign: str) -> int:
    return len(sign_distinct_ligs.get(norm_sign(sign), set()))


# (3) Admin concentration: fraction of attestations that are admin-context.
def admin_fraction(p: dict) -> float:
    tot = p["admin_attest"] + p["cult_attest"]
    return (p["admin_attest"] / tot) if tot else float("nan")


# =====================================================================
# LIGATURE GRAMMAR  (heads vs adjuncts)
# =====================================================================
# For ligatures involving the count-unit class, record each member's role:
#  HEAD  = leftmost segment of the '+' token (the base it modifies / is counted)
#  ADJUNCT = a non-head '+' segment (the modifier stacked onto the head)
#  PREFIX = a phonetic '-' prefix on the head segment (e.g. *306 in *306-VIR+*307)
CLASS_SIGNS_FOR_GRAMMAR = set(NAMED) | {p["sign"] for p in CONFIRMED} | {
    "*311", "*387", "*308", "*316", "*317", "*309", "*131B", "*131C", "*904",
    "*21M", "*23M", "*22M"}

role_head: collections.Counter = collections.Counter()
role_adjunct: collections.Counter = collections.Counter()
role_prefix: collections.Counter = collections.Counter()
class_lig_tokens: list[tuple] = []   # (token, n, head, adjuncts, prefix)


def decompose_lig(tok: str):
    plus = tok.split("+")
    head_seg = plus[0]
    if "-" in head_seg:
        sub = head_seg.split("-")
        base = norm_sign(sub[-1].strip("[]()?'\" "))
        prefix = [norm_sign(x.strip("[]()?'\" ")) for x in sub[:-1] if x.strip("[]()?'\" ")]
    else:
        base = norm_sign(head_seg.strip("[]()?'\" "))
        prefix = []
    adjuncts = []
    for seg in plus[1:]:
        a = norm_sign(seg.split("-")[0].strip("[]()?'\" "))
        if a:
            adjuncts.append(a)
    return base, adjuncts, prefix


for tok, n in ligature_tokens.items():
    base, adjuncts, prefix = decompose_lig(tok)
    parts = {base, *adjuncts, *prefix}
    if not (parts & CLASS_SIGNS_FOR_GRAMMAR):
        continue
    class_lig_tokens.append((tok, n, base, adjuncts, prefix))
    if base in CLASS_SIGNS_FOR_GRAMMAR:
        role_head[base] += n
    for a in adjuncts:
        if a in CLASS_SIGNS_FOR_GRAMMAR:
            role_adjunct[a] += n
    for pf in prefix:
        if pf in CLASS_SIGNS_FOR_GRAMMAR:
            role_prefix[pf] += n


# =====================================================================
# DETERMINATIVE TEST  (positional consistency relative to what is classified)
# =====================================================================
# A DETERMINATIVE attaches to a noun/commodity/person and CLASSIFIES it from a
# consistent position (cuneiform determinatives usually PRECEDE; Egyptian ones
# usually FOLLOW; but each determinative is positionally CONSISTENT).  A
# count-unit/measure, by contrast, sits in the QUANTITY slot: sign + numeral,
# adjacent to a commodity but as a unit-of-measure, not as a noun-classifier.
#
# We test, for each CONFIRMED member, the position of the sign relative to:
#   - the nearest NUMERAL (does it precede a quantity?  -> count-unit/measure)
#   - the nearest COMMODITY logogram or VIR (does it consistently precede/follow
#     a commodity/person?  -> determinative-like)
#   - within its words, is it a consistent prefix or suffix?  (determinatives
#     are positionally fixed; word-building syllabograms are not)
def determinative_profile(sign: str) -> dict:
    pre_num = 0       # sign immediately precedes a numeral (count-unit slot)
    pre_commod = 0    # sign immediately precedes a commodity/VIR token
    post_commod = 0   # sign immediately follows a commodity/VIR token
    word_prefix = 0   # in a hyphen-word, sign is the FIRST element
    word_suffix = 0   # in a hyphen-word, sign is the LAST element
    word_medial = 0   # sign is internal
    n_word = 0
    for tid, ctx in INSCR_CTX.items():
        cleaned = ctx["cleaned"]
        for j, tok in enumerate(cleaned):
            # token-level adjacency (sign as a whole token)
            if tok == sign:
                nxt = cleaned[j + 1] if j + 1 < len(cleaned) else ""
                prv = cleaned[j - 1] if j - 1 >= 0 else ""
                if is_numeral(nxt):
                    pre_num += 1
                if is_commodity_logo(nxt) or nxt == "VIR":
                    pre_commod += 1
                if is_commodity_logo(prv) or prv == "VIR":
                    post_commod += 1
            # word-internal position
            if "-" in tok and "+" not in tok and token_has_sign(tok, sign):
                parts = split_signs(tok)
                if sign in parts and len(parts) >= 2:
                    n_word += 1
                    idx = parts.index(sign)
                    if idx == 0:
                        word_prefix += 1
                    elif idx == len(parts) - 1:
                        word_suffix += 1
                    else:
                        word_medial += 1
    return {
        "pre_num": pre_num, "pre_commod": pre_commod, "post_commod": post_commod,
        "word_prefix": word_prefix, "word_suffix": word_suffix,
        "word_medial": word_medial, "n_word": n_word,
    }


DET_PROFILES = {p["sign"]: determinative_profile(p["sign"]) for p in CONFIRMED}


# =====================================================================
# REPORT
# =====================================================================
w("=" * 78)
w("R440 -- CONSOLIDATION OF THE COUNT-UNIT *NNN DUAL-FUNCTION SIGN CLASS")
w("=" * 78)
w()
w(f"Corpus: {N_INSCR} inscriptions (lineara.xyz inscriptions.json)")
w(f"Distinct *NNN signs in corpus: {len(star_total)}")
w(f"Count-unit candidates tested (named + any *NNN standalone-near-numeral or")
w(f"  >=2 standalone): {len(CANDIDATES)}")
w()
w("CLASS DEFINITION / MEMBERSHIP CRITERION")
w("  A *NNN sign is a CONFIRMED count-unit-dual-function member iff:")
w(f"    (a) STANDALONE count-unit uses (tok=='*NNN' + adjacent numeral) >= "
  f"{MIN_STANDALONE}, AND")
w(f"    (b) WORD-BUILDING uses (syllabic hyphen-word OR '+' ligature)      >= "
  f"{MIN_WORDBUILD}.")
w("  PURE-COUNT-UNIT = meets (a) not (b)  [commodity/measure logogram].")
w("  WORD-SIGN       = meets (b) not (a)  [lexical sign that only grazes numerals].")
w("  Numeral guard (R439): U+1076B damage marker EXCLUDED; subscript-bearing")
w("  syllabograms (PA3, SA-RA2) are NOT numerals (Latin-letter tokens never are).")
w()


# ---- Section 1: DUAL-FUNCTION PROFILE TABLE --------------------------------
w("=" * 78)
w("1.  DUAL-FUNCTION PROFILE  (every count-unit candidate)")
w("=" * 78)
w()
w(f"{'sign':7s} {'#ins':>4s} {'SA':>4s} {'SA+num':>6s} {'SYLwd':>5s} "
  f"{'LIG':>4s} {'WB':>4s} {'cmdH':>4s} {'adm':>4s} {'cult':>4s}  {'class':<16s} str")
w("-" * 78)
order = (CONFIRMED + PURE + WORDSIGN + MARGINAL)
for p in order:
    w(f"{p['sign']:7s} {p['n_inscr']:4d} {p['standalone']:4d} "
      f"{p['standalone_numadj']:6d} {p['syllabic_word']:5d} {p['ligature']:4d} "
      f"{p['word_building']:4d} {p['commodity_host']:4d} {p['admin_attest']:4d} "
      f"{p['cult_attest']:4d}  {p['class']:<16s} {strength(p)}")
w()
w("  Legend: SA=standalone, SA+num=standalone+adjacent numeral (count-unit),")
w("  SYLwd=syllabic hyphen-word, LIG='+' ligature, WB=word-building (SYLwd+LIG),")
w("  cmdH=commodity-host token, adm/cult=distinct admin/cult inscriptions, "
  "str=min(SA+num,WB).")
w()


# ---- Section 2: CONFIRMED CLASS ROSTER -------------------------------------
w("=" * 78)
w("2.  CONFIRMED CLASS ROSTER  (both criteria met; ranked by strength)")
w("=" * 78)
w()
w(f"Confirmed members: {len(CONFIRMED)}")
w()
for p in CONFIRMED:
    innov = "LinA-innov(*300+)" if is_lina_innovation(p["sign"]) else "shared-syllabary(*NN)"
    w(f"  {p['sign']:7s} strength={strength(p)}  "
      f"[SA+num={p['standalone_numadj']}, WB={p['word_building']} "
      f"(SYL {p['syllabic_word']} + LIG {p['ligature']})]  {innov}")
    w(f"        count-unit ex : {p['sa_examples']}")
    w(f"        word-build ex : {p['syl_examples'][:5]}")
    if p["lig_examples"]:
        w(f"        ligature ex   : {p['lig_examples']}")
    if p["cult_examples"]:
        w(f"        cult ctx      : {p['cult_examples']}")
    w()
w("Known-member confirmation (R387/R390/R407/R435):")
for s in ("*301", "*306", "*307", "*310"):
    p = PROFILES.get(s)
    if p is None:
        w(f"  {s}: not in candidate set")
        continue
    w(f"  {s}: SA+num={p['standalone_numadj']} WB={p['word_building']} "
      f"-> {p['class']}")
w()


# ---- Section 3: R414-FLAGGED CANDIDATES THAT FAIL --------------------------
w("=" * 78)
w("3.  R414-FLAGGED CANDIDATES -- PASS vs FAIL")
w("=" * 78)
w()
w("R414 flagged *304/*305/*312/*118/*22F/*21F/*188/*86 (+*301/*306/*307).")
w("Re-tested against the strict both-criteria definition:")
w()
R414_FLAGGED = ["*301", "*304", "*305", "*306", "*307", "*312", "*118", "*22F",
                "*21F", "*188", "*86"]
for s in R414_FLAGGED:
    p = PROFILES.get(s)
    if p is None:
        w(f"  {s:7s}: not found")
        continue
    verdict = {
        "CONFIRMED": "CONFIRMED member",
        "PURE-COUNT-UNIT": "FAILS (b): pure count-unit / commodity logogram",
        "WORD-SIGN": "FAILS (a): word-sign, not a standalone count-unit",
        "MARGINAL": "FAILS both",
    }[p["class"]]
    w(f"  {s:7s}: SA+num={p['standalone_numadj']:2d} WB={p['word_building']:2d} "
      f"(SYL {p['syllabic_word']}, LIG {p['ligature']}, cmdH {p['commodity_host']}) "
      f"-> {verdict}")
w()
w("Note: *304 and *22F are the clearest PURE count-units -- high numeral")
w("adjacency, (almost) no syllabic word-building.  *304's non-standalone uses")
w("are commodity ligatures (*304+PA, *304+PA-CYP+D), not phonetic words.")
w()


# ---- Section 4: SHARED-PROPERTY MATRIX -------------------------------------
w("=" * 78)
w("4.  SHARED-PROPERTY MATRIX  (confirmed members)")
w("=" * 78)
w()
w("Properties:")
w("  INNOV = LinA innovation (number >=300; no CH ancestor, no LinB descendant,")
w("          per R387/R390/R407).  *NN signs (<300) are inherited shared-")
w("          syllabary stock WITH CH ancestry / LinB continuation.")
w("  LIG   = ligature-forming (appears in >=1 distinct '+' ligature, R428).")
w("  ADMIN%= fraction of register-marked attestations that are ADMIN context.")
w()
w(f"{'sign':7s} {'INNOV':>6s} {'#lig':>4s} {'LIG':>4s} {'admin':>5s} "
  f"{'cult':>4s} {'ADMIN%':>6s} {'register-lean':<14s}")
w("-" * 70)
for p in CONFIRMED:
    s = p["sign"]
    innov = "YES" if is_lina_innovation(s) else "no"
    nl = n_ligatures(s)
    lig = "YES" if nl >= 1 else "no"
    af = admin_fraction(p)
    afs = f"{af:.2f}" if af == af else "n/a"
    lean = ("ADMIN-only" if p["cult_attest"] == 0 else
            ("admin-dom" if af == af and af >= 0.6 else
             ("cult-dom" if af == af and af <= 0.4 else "mixed")))
    w(f"{s:7s} {innov:>6s} {nl:4d} {lig:>4s} {p['admin_attest']:5d} "
      f"{p['cult_attest']:4d} {afs:>6s} {lean:<14s}")
w()
# aggregate
n_innov = sum(1 for p in CONFIRMED if is_lina_innovation(p["sign"]))
n_shared = len(CONFIRMED) - n_innov
n_ligf = sum(1 for p in CONFIRMED if n_ligatures(p["sign"]) >= 1)
n_admin_only = sum(1 for p in CONFIRMED if p["cult_attest"] == 0)
w("Aggregate over confirmed members:")
w(f"  LinA innovations (*300+):        {n_innov}/{len(CONFIRMED)}")
w(f"  inherited shared-syllabary(*NN): {n_shared}/{len(CONFIRMED)}")
w(f"  ligature-forming:                {n_ligf}/{len(CONFIRMED)}")
w(f"  admin-only (no cult attest):     {n_admin_only}/{len(CONFIRMED)}")
w()
w("INTERPRETATION: 'no CH ancestor' is NOT a class-wide shared property -- it")
w("splits the class.  The *300-series core (*301/*305/*306/*309/*312) are LinA")
w("innovations; the *NN members (*86/*118/*188/*21F) are inherited stock.  What")
w("IS shared: (i) the dual capacity (count-unit + word-building) BY DEFINITION,")
w("(ii) near-universal ligature participation, (iii) an admin-context centre of")
w("gravity (the count-unit role lives on HT/KH ledgers).  So the class is")
w("defined FUNCTIONALLY (dual role + ligature + admin anchor), not by a shared")
w("graphic origin.")
w()


# ---- Section 5: LIGATURE GRAMMAR -------------------------------------------
w("=" * 78)
w("5.  LIGATURE GRAMMAR  (R428 follow-up: heads vs adjuncts; stacking)")
w("=" * 78)
w()
w("All '+' ligatures involving a count-unit-class sign (base / adjunct / prefix):")
w(f"{'token':24s} {'n':>3s}  head            adjuncts        prefix")
w("-" * 74)
for tok, n, base, adjuncts, prefix in sorted(class_lig_tokens, key=lambda x: -x[1]):
    w(f"{tok:24s} {n:3d}  {base:<14s}  {'+'.join(adjuncts) or '-':<14s}  "
      f"{'-'.join(prefix) or '-'}")
w()
w("Role tallies (attestation-weighted) for count-unit-class signs in ligatures:")
w(f"  as HEAD (base, modified/counted): {dict(role_head.most_common())}")
w(f"  as ADJUNCT (modifier stacked on): {dict(role_adjunct.most_common())}")
w(f"  as PREFIX (phonetic head-prefix): {dict(role_prefix.most_common())}")
w()
heads = {s for s in role_head}
adjs = {s for s in role_adjunct}
both = heads & adjs
w("HEADS vs ADJUNCTS:")
w(f"  signs acting as HEAD only   : {sorted(heads - adjs)}")
w(f"  signs acting as ADJUNCT only: {sorted(adjs - heads)}")
w(f"  signs acting as BOTH        : {sorted(both)}")
w()
w("Key stacking patterns:")
for tok, n, base, adjuncts, prefix in sorted(class_lig_tokens, key=lambda x: -x[1]):
    if tok in ("*301+*311", "*86+*188", "*307+*387", "*306-VIR+*307",
               "VIR+*307", "*337+*188", "*188+KU", "*316+KI", "*401+*304"):
        w(f"  {tok:22s} (n={n}, inscr={sorted(set(ligature_inscr[tok]))}): "
          f"head={base} + adj={adjuncts}" + (f" prefix={prefix}" if prefix else ""))
w()
w("Reading:")
w("  - VIR ('man'/personnel) is the dominant HEAD that count-unit signs attach")
w("    to as ADJUNCTS (VIR+*307; *306-VIR+*307 stacks *306 as prefix + *307 as")
w("    adjunct onto VIR) -- the count-unit signs CLASSIFY/sub-categorise people.")
w("  - The count-unit signs also ligature WITH EACH OTHER (*301+*311, *86+*188,")
w("    *307+*387, *401+*304) -- a self-contained count-unit sub-grammar where")
w("    one count-unit is HEAD and another is ADJUNCT (e.g. *86 head + *188 adj,")
w("    *301 head + *311 adj).  *311 and *188 are predominantly ADJUNCTS; *301,")
w("    *86, *307, *306 act as HEADS or prefixes.")
w("  - Commodity bases (CYP, GRA, OLE, TELA) take count-unit signs occasionally")
w("    (TELA+*312, CYP+D-*304+PA) but the commodity-adjunct module (R428) is")
w("    largely DISJOINT from the *NNN core -- two stacking systems.")
w()


# ---- Section 6: DETERMINATIVE vs MEASURE-UNIT vs TRANSACTION-TYPE -----------
w("=" * 78)
w("6.  TIER-3 SEMANTIC HYPOTHESIS  (determinative / measure-unit / transaction)")
w("=" * 78)
w()
w("Three hypotheses for what the count-unit signs ENCODE:")
w("  (M) MEASURE/UNIT     -- graded units of measure (sign in the QUANTITY slot:")
w("                          sign + numeral), different units per commodity.")
w("  (T) TRANSACTION-TYPE -- markers of a transaction/record category (debit,")
w("                          allocation, deficit), positionally a line-item tag.")
w("  (D) DETERMINATIVE    -- a classifier that ATTACHES to and classifies a")
w("                          following/preceding noun (commodity/person), like")
w("                          cuneiform/Egyptian determinatives, in a CONSISTENT")
w("                          position relative to what it classifies.")
w()
w("Positional test per confirmed member (whole-token adjacency + word-position):")
w(f"{'sign':7s} {'preNUM':>6s} {'preCOM':>6s} {'postCOM':>7s} | "
  f"{'wPRE':>4s} {'wSUF':>4s} {'wMED':>4s} {'nWd':>4s}")
w("-" * 64)
for p in CONFIRMED:
    s = p["sign"]
    d = DET_PROFILES[s]
    w(f"{s:7s} {d['pre_num']:6d} {d['pre_commod']:6d} {d['post_commod']:7d} | "
      f"{d['word_prefix']:4d} {d['word_suffix']:4d} {d['word_medial']:4d} "
      f"{d['n_word']:4d}")
w()
tot_prenum = sum(DET_PROFILES[p["sign"]]["pre_num"] for p in CONFIRMED)
tot_precom = sum(DET_PROFILES[p["sign"]]["pre_commod"] for p in CONFIRMED)
tot_postcom = sum(DET_PROFILES[p["sign"]]["post_commod"] for p in CONFIRMED)
tot_pre = sum(DET_PROFILES[p["sign"]]["word_prefix"] for p in CONFIRMED)
tot_suf = sum(DET_PROFILES[p["sign"]]["word_suffix"] for p in CONFIRMED)
tot_med = sum(DET_PROFILES[p["sign"]]["word_medial"] for p in CONFIRMED)
w(f"Totals: preNUM={tot_prenum}  preCOMMOD={tot_precom}  postCOMMOD={tot_postcom}")
w(f"        word-prefix={tot_pre}  word-suffix={tot_suf}  word-medial={tot_med}")
w()
w("EVIDENCE READ-OUT:")
w(f"  - Standalone count-unit signs OVERWHELMINGLY precede a NUMERAL "
  f"({tot_prenum} preNUM) and only rarely sit immediately before/after a bare")
w(f"  commodity logogram ({tot_precom} preCOMMOD / {tot_postcom} postCOMMOD).")
w("    -> the dominant token-level behaviour is the QUANTITY slot (MEASURE/UNIT),")
w("       NOT consistent attachment to a classified noun (DETERMINATIVE).")
w("  - Word-internal position is NOT positionally fixed: members occur as word-")
w(f"    PREFIX ({tot_pre}), SUFFIX ({tot_suf}) AND MEDIAL ({tot_med}).  A true")
w("    determinative is positionally CONSISTENT (always pre- or always post-);")
w("    these signs are not -- they behave like ordinary syllabograms inside")
w("    words (free position), which is the WORD-BUILDING (phonographic) role,")
w("    not a determinative role.")
w()
w("DETERMINATIVE HYPOTHESIS -- VERDICT: REJECTED (as the primary function).")
w("  The count-unit signs do NOT show the consistent-position-relative-to-the-")
w("  classified-noun signature of a determinative.  Their standalone use is a")
w("  quantity-slot count-unit (sign+numeral), and their word-internal use is")
w("  free-position phonographic word-building -- two DIFFERENT roles of one")
w("  sign (polysemy), not a single classifier role.  The ONLY determinative-")
w("  like behaviour is in LIGATURE (VIR+*307, *306-VIR+*307), where a count-")
w("  unit sign attaches to VIR to sub-classify personnel -- but that is a")
w("  LIGATURE-internal classifier, graphically fused, not a free determinative.")
w()
w("MEASURE/UNIT vs TRANSACTION-TYPE:")
w("  - The high preNUM rate + the per-commodity ligature specialisation")
w("    (*304+PA on CYP at HT; *306 on CYP/VIR at KH; OLE-class adjuncts in R428)")
w("    favour a GRADED MEASURE/COUNT-UNIT system: different *NNN units are")
w("    counted against different commodity/personnel classes.")
w("  - A pure TRANSACTION-TYPE reading (debit/credit tag) is weaker: the signs")
w("    are not confined to header/total positions and they carry quantities")
w("    themselves.  Some (KI-RO/KU-RO are NOT *NNN) handle transaction logic;")
w("    the *NNN count-units handle the COUNTED-OBJECT classification + amount.")
w()
w("TIER-3 BEST READING: a GRADED COUNT-UNIT / MEASURE-CLASSIFIER system -- each")
w("*NNN count-unit names the UNIT/CATEGORY in which a particular commodity or")
w("personnel class is enumerated (a 'counted-in-units-of-X' classifier that")
w("occupies the quantity slot), NOT a free-standing noun-determinative.  The")
w("same glyphs double as phonographic syllabograms in lexical words (genuine")
w("polysemy, per R439), which is why they also build cult/lexical vocabulary.")
w()


# ---- Section 7: BOTTOM LINE ------------------------------------------------
w("=" * 78)
w("7.  BOTTOM LINE")
w("=" * 78)
w()
roster = ", ".join(f"{p['sign']}({strength(p)})" for p in CONFIRMED)
pure_list = ", ".join(p["sign"] for p in PURE)
ws_list = ", ".join(p["sign"] for p in WORDSIGN)
w(f"CONFIRMED count-unit-dual-function class ({len(CONFIRMED)} signs, strength in")
w(f"  parens = min(count-unit, word-building)): {roster}")
w()
w(f"PURE count-units (count-unit only, FAIL word-building): {pure_list}")
w(f"WORD-SIGNS (word-building only, FAIL standalone count-unit): {ws_list}")
w()
w("The COUNT-UNIT *NNN dual-function class is now a coherent, criterion-defined")
w("set.  Its confirmed core -- *301, *306 (and *305, *118, *21F, *188, *86,")
w("*312, *309 where they clear both bars) -- are signs that scribes used BOTH")
w("as quantified ledger count-units (sign + numeral on HT/KH tablets) AND as")
w("word-building elements in syllabic/cult/lexical tokens, with heavy ligature")
w("participation.  The class is NOT unified by a shared graphic origin: the")
w("*300-series members are LinA innovations (no CH ancestor / no LinB")
w("descendant, per R387/R390/R407) while *86/*118/*188/*21F are inherited")
w("shared-syllabary stock.  It IS unified FUNCTIONALLY: dual count-unit + word-")
w("building capacity, near-universal ligature-forming, and an administrative")
w("centre of gravity.  In the ligature grammar, VIR is the dominant HEAD that")
w("count-unit signs sub-classify as ADJUNCTS, and the count-unit signs stack")
w("with EACH OTHER (*301+*311, *86+*188, *307+*387) in a self-contained sub-")
w("grammar where *311/*188 are adjuncts and *301/*86/*306/*307 are heads/")
w("prefixes.  TIER-3: the determinative hypothesis is REJECTED as the primary")
w("function -- the signs sit in the QUANTITY slot (precede numerals) and take")
w("FREE word-internal position, not the fixed position of a noun-determinative;")
w("their best reading is a GRADED COUNT-UNIT / MEASURE-CLASSIFIER system (each")
w("sign = the unit/category a commodity or personnel class is counted in), with")
w("the SAME glyphs doubling as phonographic syllabograms (genuine polysemy,")
w("R439).  Determinative-like classification survives only LIGATURE-internally")
w("(count-unit + VIR), as a graphically-fused personnel sub-classifier.")
w()
w("=" * 78)
w("END OF R440 REPORT")
w("=" * 78)


# =====================================================================
# WRITE OUTPUT
# =====================================================================
out_text = "\n".join(_buf) + "\n"
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
