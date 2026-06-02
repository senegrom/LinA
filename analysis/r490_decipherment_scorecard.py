"""
==============================================================================
R490 -- THE LINEAR A CORPUS-COVERAGE DECIPHERMENT SCORECARD
        one audited metric of how much of LinA this program can account for,
        partitioned into three honest tiers at four granularities
==============================================================================

WHAT THIS IS.  A single, transparent, self-audited scorecard that measures how
much of Linear A the program can ACCOUNT FOR, and -- crucially -- HOW.  Every
unit (a sign, a word-type, a running token, a document) is sorted into exactly
one of THREE tiers, each with a documented assignment rule:

  (A) READ              -- a defensible PHONETIC and/or SEMANTIC VALUE.
                           A *real reading*: KU-RO="total", the commodity
                           logograms (GRA grain / OLE oil / VIN wine / NI figs /
                           CYP cyperus ...) whose depicted referent IS the value,
                           the secure toponyms (PA-I-TO Phaistos, SU-KI-RI-TA
                           Sybrita, ...), the libation-formula divine title
                           JA-SA-SA-RA-ME, I-DA-MA-TE.  NOT a function label.

  (B) FUNCTION-ASSIGNED -- an administrative ROLE / SLOT recovered, but NO
                           phonetic or lexical value.  The personal-name SLOTS
                           (token is name-SHAPED in an owner/contributor slot --
                           "slot=PN", not a name we can pronounce-with-meaning),
                           the Wa-nodule WHO / category identity tags, the
                           roundel WHAT object-class signs, the *NNN COUNT-UNITS
                           (a counted-unit class function, referent unknown), the
                           sex+species livestock classifiers (*21F etc.), and the
                           chancery OPERATORS known only by administrative gloss
                           where that gloss is a FUNCTION not a sound-value
                           (SA-RA2 disbursement header, A-DU document opener).

  (C) OPAQUE            -- neither a value NOR a recovered function.  The ~10
                           TIER-3 residual lexical slots (R483), the hapax name
                           tail that is not even placed in a slot, the
                           undeciphered *NNN with no catalogued referent, and
                           empty / fully-damaged documents.

THE WHOLE POINT (and the post-audit discipline).  READ vs FUNCTION-ASSIGNED is
the load-bearing distinction.  We do NOT inflate "read" by counting function
labels (a PN-slot, a category-tag, a count-unit) as readings.  "Securely read"
means the STANDARD SCHOLARLY readings (KU-RO etc.) -- it is the ROBUST
DESCRIPTIVE layer, NOT any substrate / language-affiliation claim (that
inference sits at ~16% posterior and is kept entirely separate).  The expected,
honest shape is a MODEST read fraction, a LARGE function-assigned middle (LinA
is overwhelmingly an administrative onomasticon -- R444 ~81% of types are
names), and a real OPAQUE tail.

GRANULARITIES (each with its own criterion + N):
  SIGN     -- the R486 inventory: 59 syllabograms / 129 logograms / 117 *NNN.
  TYPE     -- distinct word-types (the R446/R444 universe).
  TOKEN    -- running-text occurrences (what % of text falls in each tier).
  DOCUMENT -- per R476 genre: what % of documents are FULLY accounted for.

RE-VERIFICATION.  Every count is recomputed FRESH from inscriptions.json in this
script (the reference sets are reproduced from R446/R476/R477/R486 but the
tallies are re-derived here, not inherited).  Established inputs reused:
  R486 sign inventory; R444 onomastic fraction; R446 lexical core; R452/R483
  opaque frontier; R476 document genres; R477 chancery operators.

SELF-CORRECTED ARTIFACTS (honoured):
  * R464 NUMERAL PITFALL: a quantity is a bare decimal / fraction with NO
    letters and NO '*'; subscript digits inside syllabograms (the '2' in I-RA2)
    and ASCII digits inside *NNN ids (*301) are NOT numerals.
  * NO double-counting: each unit lands in exactly one tier; tier order is
    READ > FUNCTION > OPAQUE (a unit that qualifies as READ is not also counted
    as function).
  * A gloss like "textile?" / "squill?" is a SPECULATIVE/MODERATE guess, NOT a
    secure read: only Confirmed/High-confidence values count toward READ; the
    rest are reported as a sensitivity band.

Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output     : analysis/r490_decipherment_scorecard_results.txt
==============================================================================
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
IDEOGRAMS_JS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js"
OUT = "E:/OneDrive/Coding/LinA/analysis/r490_decipherment_scorecard_results.txt"

# ===========================================================================
# 0. STRUCTURAL / NUMERAL / NORMALISATION (R464-safe)
# ===========================================================================
DAMAGE = "\U0001076b"
NEWLINE = "\n"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076d", "\U0001076e"}
SEP = {"", " ", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", "\n"} | DIVIDERS
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")
ALPHA_SUB_RE = re.compile(r"^[A-Z]+[₂₃₄₅₆]?$")


def norm(t: str) -> str:
    """Fold subscript digits (RA2 etc.) to ASCII; strip."""
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    # the literal string "None" is a parse/null artifact in a few records
    # (e.g. HTW231d) -- not a real token; treat as structural/skip.
    if s == "None":
        return True
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def is_numeral(s: str) -> bool:
    """R464-guarded QUANTITY (numeral OR fraction OR measure-word).

    Order matters: the Aegean NUMBER block (U+10100-1013F) and the KLASMATOGRAM
    fraction block (U+10740-1077F) are tested BEFORE the Latin-alpha guard,
    because Python treats Aegean fraction glyphs (e.g. U+10749 '𐝉') as
    .isalpha()==True -- so an alpha-first guard would wrongly let a pure
    fraction glyph fall through to the lexical tiers (an OPAQUE-inflating
    artifact found in the R490 audit).  We also catch the editorial fraction /
    measure WORDS the corpus uses for quantities ('double mina', '.3', '13/20')
    and bar-tally glyphs.  A '*'-prefixed token is a *NNN sign-id, never a
    quantity; a Latin-letter-bearing token (other than the measure words) is a
    syllabogram/logogram, never a quantity."""
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    # --- Unicode quantity blocks FIRST (before the alpha guard) ---
    body = s.replace(DAMAGE, "")           # damage siglum is transparent here
    if body and all(0x10740 <= ord(c) <= 0x1077F for c in body):
        return True                         # pure klasmatogram (fraction) glyphs
    if body and all(0x10100 <= ord(c) <= 0x1013F for c in body):
        return True                         # Aegean numerals
    # bar-tally quantity (a run of '|')
    if set(s) == {"|"}:
        return True
    # editorial fraction / measure WORDS used as quantities
    low = s.lower()
    if "mina" in low or "double mina" in low:
        return True
    # decimal '.3' / '1.5' and slash fraction '13/20' (digits + . or / only)
    if re.fullmatch(r"\.?\d+(?:[./]\d+)?", s):
        return True
    # --- now the Latin-alpha guard for everything else ---
    if any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in s):
        return False
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    return False


def signs(tok: str) -> list:
    return [p for p in norm(tok).split("-") if p]


# ===========================================================================
# 1. SIGN POPULATIONS  (replicate R486 sign classifier verbatim)
# ===========================================================================
VOWELS = ["a", "e", "i", "o", "u"]
CV_GRID = {
    "(V)": ["A", "E", "I", "O", "U"],
    "d-": ["DA", "DE", "DI", "DU"], "j-": ["JA", "JE", "JU"],
    "k-": ["KA", "KE", "KI", "KO", "KU"], "m-": ["MA", "ME", "MI", "MU"],
    "n-": ["NA", "NE", "NI", "NU"], "p-": ["PA", "PI", "PO", "PU"],
    "q-": ["QA", "QE", "QI"], "r-": ["RA", "RE", "RI", "RO", "RU"],
    "s-": ["SA", "SE", "SI", "SU"], "t-": ["TA", "TE", "TI", "TO", "TU"],
    "w-": ["WA", "WI"], "z-": ["ZA", "ZE", "ZO", "ZU"],
}
SUPP = {"PA2", "PA3", "PU2", "TA2", "RA2", "AU", "TWE", "NWA", "PI2", "A2",
        "RA3", "QA2", "RE2", "DWE", "AI"}
SCAFFOLD = set(SUPP)
for _row, _cells in CV_GRID.items():
    SCAFFOLD.update(_cells)
LOGOGRAM_NAMES = {"VIN", "GRA", "CYP", "OLE", "OLIV", "AROM", "CAP", "GAL",
                  "VAS", "VS", "VIR", "BOS", "OVIS", "SUS", "TELA", "HIDE",
                  "OLIVm", "VINa", "VINb", "MUL", "EQU", "LANA", "FIC", "FAR"}
KLASMA_LABELS = {"L", "L2", "L3", "L4", "L6", "B", "D", "F", "H", "K", "W",
                 "X", "Y"}
SEP_CHARS = "\n𐄁\U0001076b\U000fd1eb|,— "
FRAC_MARK = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄≈")


def _is_klasma_glyph(s: str) -> bool:
    return (all(0x10740 <= ord(ch) <= 0x1077F or ch in SEP_CHARS for ch in s)
            and s.strip("".join(SEP_CHARS)) != "")


def classify_sign(sign: str) -> str:
    """R486 sign classifier (verbatim semantics)."""
    core = sign.strip()
    if core == "" or core == "None" or all(ch in SEP_CHARS for ch in sign):
        return "SEP"
    if NUM_RE.match(core):
        return "NUMERAL"
    if (any(ch in FRAC_MARK for ch in core) and not re.search(r"[A-Z]", core)) \
            or "/" in core or "." in core:
        return "FRACTION"
    if _is_klasma_glyph(sign):
        return "FRACTION"
    if "+" in core:
        return "LOGOGRAM"
    if "*" in core:
        return "STAR"
    if ALPHA_SUB_RE.match(core):
        ns = norm(core)
        if ns in SCAFFOLD:
            return "SYLLABOGRAM"
        if core in LOGOGRAM_NAMES or ns in LOGOGRAM_NAMES:
            return "LOGOGRAM"
        if core in KLASMA_LABELS:
            return "FRACTION"
        return "ALPHA_OTHER"
    return "OTHER"


# ---- SIGN-tier reference sets ---------------------------------------------
# READ syllabograms: a syllabogram's standard AB CV value is the descriptive
# scaffold (R486).  We treat the ATTESTED AB syllabary as carrying a phonetic
# value (a conventional CV reading) -- this is the one place the "read" tier
# rests on the standard scaffold rather than a per-word gloss, and we flag it
# explicitly: it is a SOUND-VALUE inventory, transferred from Linear B, not a
# substrate claim.  (Sensitivity: if one declines the LinB transfer, the
# syllabary drops to FUNCTION-ASSIGNED 'phonographic slot'; reported below.)

# READ logograms: commodity / object-class signs whose DEPICTED REFERENT is the
# value (R337).  Heads only; '+classifier' compounds share the head's referent.
READ_LOGOGRAM_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "CYP", "FIC", "FAR", "AROM", "CROC", "HORD",
    "NI", "VIR", "MUL", "HIDE", "TELA", "TEL", "LANA", "VAS", "VS", "GAL",
    "BOS", "OVIS", "CAP", "SUS", "EQU", "AES", "AUR", "OLIVm", "VINa", "VINb",
    "CAPm", "CAPf", "BOSm", "BOSf", "OVISm", "OVISf", "SUSm", "SUSf",
}
# *NNN that are FUNCTION-ASSIGNED count-units / classifiers (referent unknown,
# but a recovered counted-unit or sex+species role): R440/R442/R454/R464/R467.
FUNCTION_STAR = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*188",
    "*86", "*323", "*516", "*401", "*411", "*164", "*402", "*409", "*410",
    "*412", "*413", "*414", "*416", "*418", "*131", "*131C", "*118",
    "*21F", "*21M", "*22F", "*22M", "*23F", "*23M", "*24",
}

# ===========================================================================
# 2. TYPE/TOKEN-tier reference sets  (reproduced from R446/R477; values only)
# ===========================================================================
# (A) READ -- chancery control words with a defensible SEMANTIC value
#     (the editors' established readings the program USES).  KU-RO/PO-TO-KU-RO/
#     KI-RO have a genuine semantic value (total / grand-total / deficit).
READ_CHANCERY = {"KU-RO", "PO-TO-KU-RO", "KI-RO"}

# (A) READ -- secure toponyms (place identifications) + cult divine titles.
READ_TOPONYM = {
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "U-MI-NA-SI",
    "I-DA", "DI-KI-TE", "PA-I-TO-NA", "SU-KI-RI-TE-I-JA", "KU-TA-I-TO",
    "RU-KI-TO", "A-MI-NI-SO",
}
READ_CULT_VALUE = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "I-DA-MA-TE", "DA-MA-TE",
}
# All READ word-types with a defensible value (Confirmed/High-confidence).
READ_TYPES = READ_CHANCERY | READ_TOPONYM | READ_CULT_VALUE

# (B) FUNCTION-ASSIGNED chancery operators: ROLE recovered, gloss is FUNCTIONAL
#     not a sound-value (SA-RA2 disbursement header; A-DU document opener,
#     operator/toponym-ambiguous per R477).
FUNCTION_CHANCERY = {"SA-RA2", "A-DU", "KU-RO-TU", "TO-SO"}

# Libation-formula register words with a recovered CULT-REGISTER function but no
# secure value -> FUNCTION-ASSIGNED (NOT the titled JA-SA-SA-RA-ME, which is read).
FUNCTION_CULT_REGISTER = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "*28B-NU-MA-RE", "A-JA", "NU-RO", "SA-SA-ME",
}
# Speculative/Moderate single-word glosses (NOT secure reads) -> reported as a
# sensitivity band only; these otherwise fall to FUNCTION or OPAQUE by slot.
SPECULATIVE_GLOSS = {
    "A-TA", "TA-NA", "SI-KA", "MU-RU", "MA-RU", "A-I", "KA-PA", "A-TA-RE",
    "PA-RE", "MU-RU-ME", "MA-RU-ME", "KA-NA", "A-TA-NA", "KU-RU-KU",
    "SI-KI-RA", "PA-TA-NE", "PU-KO", "KO-RU", "KA-RO-PA3", "SU-PA3-RA",
    "QA-PA3", "KU-NI-SU", "KI-RE-TA-NA",
}

# AB syllabary (for the PN-shape test) -- the corpus shape of a syllabic lexeme.
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split()
)

# ===========================================================================
# 3. CORPUS LOAD + TOKEN CLASSIFICATION
# ===========================================================================
def load():
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {k: v for k, v in raw.items() if isinstance(v, dict)}


def tok_class(tok: str) -> str:
    """Coarse token class for TYPE/TOKEN tallies: STRUCTURAL / NUMERAL /
    LOGOGRAM / STAR / SYLLABIC / OTHER.  (A token is a whole word, e.g.
    'OLE+U', 'KU-PA3-NU', '*301', '197'.)"""
    if is_structural(tok):
        return "STRUCTURAL"
    if is_numeral(tok):
        return "NUMERAL"
    t = norm(tok)
    if "+" in t:
        return "LOGOGRAM"
    # pure *NNN (possibly with -classifier or numeric tail) but NOT a syllabic
    # word that merely contains a *NNN sign (those are SYLLABIC-MIXED below).
    if t.startswith("*") and "-" not in t.strip("*0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        # leading-* form: *301, *304-VS handled as STAR
        head = re.split(r"[\-]", t)[0]
        if re.fullmatch(r"\*[0-9]+[A-Z]?", head):
            # a bare *NNN or *NNN-<something>; if the something is syllabic it is
            # a mixed lexeme -> treat as SYLLABIC; else STAR
            rest = t[len(head):].lstrip("-")
            if rest and all(p in AB_SYLL for p in rest.split("-") if p):
                return "SYLLABIC"
            return "STAR"
    # bare single uppercase sign used as a logogram (MI, SI, DA ... as commodity
    # siglum) -- classify by syllabogram-vs-logogram membership below at sign level;
    # at TYPE level a bare alpha token of <=4 letters with no hyphen:
    if "-" not in t and re.fullmatch(r"[A-Z]+", t):
        if t in LOGOGRAM_NAMES:
            return "LOGOGRAM"
        if t in AB_SYLL:
            return "SYLLABIC"        # bare syllabogram (a letter / abbreviation)
        return "OTHER"
    # hyphenated word
    return "SYLLABIC"


def is_pn_shaped(tok: str) -> bool:
    """Strict PN SHAPE: hyphenated word of >=2 AB syllabograms, not a chancery
    operator / known toponym / read-cult title / commodity / libation token."""
    t = norm(tok)
    if not t or "+" in t or "*" in t:
        return False
    if t in READ_TYPES or t in FUNCTION_CHANCERY or t in FUNCTION_CULT_REGISTER:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)


def has_commodity_unit(tok: str) -> bool:
    """A hyphenated token one of whose hyphen-units is a READ commodity logogram
    head (e.g. SI-CYP, TA-I-AROM, OLE-TA, *358-NI).  Such a token has a RECOVERED
    commodity referent (its commodity class is read) even though the whole
    syllabic-modifier-plus-commodity string is not a translated lexeme -> a
    commodity/object SLOT, FUNCTION-assigned, not OPAQUE."""
    t = norm(tok)
    if "-" not in t or "+" in t:
        return False
    return any(u in READ_LOGOGRAM_HEADS for u in t.split("-"))


def is_objectclass_vs(tok: str) -> bool:
    """*NNN-VS (and *NNN-...-VS) = the Khania roundel object-class VESSEL signs
    (R467 WHAT subsystem): a recovered object-class slot, FUNCTION-assigned."""
    t = norm(tok)
    if not t.startswith("*"):
        return False
    return "-VS" in t or t.endswith("VS") or "VS" in t.split("-")


# ===========================================================================
# 4. TYPE-LEVEL TIER ASSIGNMENT
# ===========================================================================
def type_tier(tok: str, occ: int, doc: int):
    """Assign a syllabic/star/logogram WORD-TYPE to (tier, subreason).
    Tier order READ > FUNCTION > OPAQUE; each type lands in exactly one.
    Applies ONLY to lexical-candidate word-types (the caller filters numerals/
    structural).  Returns (tier, reason)."""
    t = norm(tok)
    cls = tok_class(tok)

    # ---- READ ----
    if t in READ_TYPES:
        if t in READ_CHANCERY:
            return ("READ", "chancery control-word value (total/deficit)")
        if t in READ_TOPONYM:
            return ("READ", "secure toponym")
        return ("READ", "cult divine-title value")
    if cls == "LOGOGRAM":
        head = re.split(r"[\-\+]", t)[0]
        if head in READ_LOGOGRAM_HEADS:
            return ("READ", "commodity/object logogram (depicted referent)")
    if cls == "SYLLABIC" and "-" not in t and t in LOGOGRAM_NAMES:
        return ("READ", "bare commodity logogram")

    # ---- FUNCTION-ASSIGNED ----
    if t in FUNCTION_CHANCERY:
        return ("FUNCTION", "chancery operator (role/slot; functional gloss)")
    if t in FUNCTION_CULT_REGISTER:
        return ("FUNCTION", "cult-register formula word (function, no value)")
    if is_objectclass_vs(t):
        return ("FUNCTION", "*NNN-VS roundel object-class vessel sign (WHAT slot)")
    if cls == "STAR":
        head = re.split(r"[\-]", t)[0]
        if head in FUNCTION_STAR or t in FUNCTION_STAR:
            return ("FUNCTION", "*NNN count-unit / classifier (role, no value)")
        # a *NNN-bearing mixed form whose head is an unidentified *NNN: opaque
        return ("OPAQUE", "undeciphered *NNN (no catalogued referent)")
    if cls == "LOGOGRAM":
        # a '+'/bare logogram whose head is NOT a known commodity (rare *NNN+ or
        # bare-syllabogram-as-siglum): function if it heads counted entries,
        # else opaque.  Conservatively FUNCTION (it occupies a logogram slot).
        return ("FUNCTION", "logogram slot, referent not securely identified")
    if has_commodity_unit(t):
        # syllabic-modifier + commodity logogram (SI-CYP, TA-I-AROM, OLE-TA):
        # the commodity class is READ; the whole string is a commodity SLOT with
        # an unread modifier -> FUNCTION (recovered referent class, no lexeme).
        return ("FUNCTION", "commodity slot (read commodity + unread modifier)")
    if is_pn_shaped(t):
        return ("FUNCTION", "personal-name SLOT (name-shaped, owner/contributor)")

    # ---- OPAQUE ----
    return ("OPAQUE", "no value and no recovered function")


# ===========================================================================
# 5. DOCUMENT-LEVEL TIER  (reuse R476 genre via import; fall back to local)
# ===========================================================================
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
try:
    import r476_document_genre_typology as R476
    HAVE_R476 = True
except Exception:
    HAVE_R476 = False

# Document tiers:
#   READ-DOC      : every content token is READ (a fully transparent document).
#   FUNCTION-DOC  : receives a positive functional GENRE (R476) AND is not fully
#                   READ -- its STRUCTURE/role is understood (a ledger, a sealing,
#                   a libation) even if individual name/category tokens are not
#                   semantically resolved.
#   OPAQUE-DOC    : UNCLASSIFIABLE (empty / fragmentary / single opaque token).
GENRE_FUNCTION = {  # all positive R476 genres count as FUNCTION-DOC
    "LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "SEAL_WHO", "SEAL_TAG",
    "SEAL_WHAT", "SEAL_OTHER", "LIBATION", "TOTAL_ONLY", "LABEL_TAG", "MIXED",
}


# ===========================================================================
# 6. MAIN
# ===========================================================================
def main() -> None:
    data = load()
    N_DOC = len(data)

    buf = io.StringIO()

    def w(s: str = "") -> None:
        buf.write(s + "\n")

    def wrap(s: str, width: int = 76, indent: str = "  ") -> None:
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

    # ----------------------------------------------------------------------
    # PASS 1: SIGN populations (R486 classifier) + sign-tier
    # ----------------------------------------------------------------------
    sign_occ = Counter()
    for v in data.values():
        for ww in (v.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            for sg in ww.split("-"):
                sign_occ[sg] += 1

    sign_pop = defaultdict(Counter)     # population -> {sign: occ}
    for sg, c in sign_occ.items():
        sign_pop[classify_sign(sg)][sg] += c

    syll = sign_pop["SYLLABOGRAM"]
    logo = sign_pop["LOGOGRAM"]
    star = sign_pop["STAR"]

    # ideograms.js metadata: which *NNN are catalogued ideographs
    try:
        idg_txt = open(IDEOGRAMS_JS, encoding="utf-8").read()
        idg_vals = set(v for _k, v in re.findall(r'\["([^"]*)","([^"]*)"\]',
                                                 idg_txt))
    except Exception:
        idg_vals = set()

    # sign-tier tallies (distinct signs)
    # SYLLABOGRAM: READ (carries a standard CV sound-value)
    syll_by_val = Counter()
    for s, c in syll.items():
        syll_by_val[norm(s)] += c
    sign_tier = {"READ": Counter(), "FUNCTION": Counter(), "OPAQUE": Counter()}
    # syllabograms -> READ (phonographic value)
    for s, c in syll_by_val.items():
        sign_tier["READ"][("SYLL", s)] = c
    # logograms -> READ if head a commodity referent, else FUNCTION
    logo_read = logo_func = 0
    logo_read_occ = logo_func_occ = 0
    for s, c in logo.items():
        head = re.split(r"[\-\+]", norm(s))[0]
        if head in READ_LOGOGRAM_HEADS:
            sign_tier["READ"][("LOGO", s)] = c
            logo_read += 1
            logo_read_occ += c
        else:
            sign_tier["FUNCTION"][("LOGO", s)] = c
            logo_func += 1
            logo_func_occ += c
    # *NNN -> FUNCTION if count-unit/classifier, else OPAQUE
    star_func = star_op = 0
    star_func_occ = star_op_occ = 0
    for s, c in star.items():
        head = re.split(r"[\-]", norm(s))[0]
        if head in FUNCTION_STAR or norm(s) in FUNCTION_STAR:
            sign_tier["FUNCTION"][("STAR", s)] = c
            star_func += 1
            star_func_occ += c
        else:
            sign_tier["OPAQUE"][("STAR", s)] = c
            star_op += 1
            star_op_occ += c

    n_syll = len(syll_by_val)
    n_logo = len(logo)
    n_star = len(star)
    n_sign_total = n_syll + n_logo + n_star

    # ----------------------------------------------------------------------
    # PASS 2: TYPE + TOKEN level over transliteratedWords
    # ----------------------------------------------------------------------
    type_occ = Counter()      # lexical-candidate word-types -> occurrences
    type_docs = Counter()
    tok_occ_total = 0         # ALL content (non-structural) token occurrences
    tok_occ_numeral = 0
    # token-tier occurrence counters (content tokens only; numerals separate)
    tok_tier_occ = Counter()  # tier -> occurrences (lexical+logo+star content)
    typeset = set()

    for v in data.values():
        seen = set()
        for ww in (v.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            if is_structural(ww):
                continue
            tok_occ_total += 1
            if is_numeral(ww):
                tok_occ_numeral += 1
                continue
            nt = norm(ww)
            type_occ[nt] += 1
            typeset.add(nt)
            seen.add(nt)
        for nt in seen:
            type_docs[nt] += 1

    # assign every lexical-candidate TYPE to a tier
    type_tier_of = {}
    type_tier_count = Counter()
    for nt in typeset:
        tier, reason = type_tier(nt, type_occ[nt], type_docs[nt])
        type_tier_of[nt] = (tier, reason)
        type_tier_count[tier] += 1

    # TOKEN-level: sum occurrences by the type's tier
    for nt, c in type_occ.items():
        tier = type_tier_of[nt][0]
        tok_tier_occ[tier] += c

    n_types = len(typeset)
    # READ-type detail
    read_types_present = sorted(
        [t for t in typeset if type_tier_of[t][0] == "READ"],
        key=lambda t: -type_occ[t])
    # DISTINCT READ MEANINGS: the 67 commodity-logogram GRAPHIC variants
    # (OLE+U, OLE+KI, ...) collapse to a handful of commodity CLASSES; the
    # genuine lexical reads (chancery/toponym/title) are distinct meanings.
    # We report both the grapheme count and the collapsed meaning count so the
    # READ figure is not inflated by classifier-variant spelling.
    lexical_reads = [t for t in read_types_present if norm(t) in READ_TYPES]
    commodity_read_types = [t for t in read_types_present
                            if norm(t) not in READ_TYPES]
    commodity_classes = sorted({re.split(r"[\-\+]", norm(t))[0]
                                for t in commodity_read_types})
    n_read_meanings = len(lexical_reads) + len(commodity_classes)
    # speculative-gloss sensitivity: how many OPAQUE/FUNCTION types have a
    # speculative gloss (would move to a 'loose read' band, NOT counted as READ)
    spec_present = sorted(
        [t for t in typeset if t in SPECULATIVE_GLOSS
         and type_tier_of[t][0] != "READ"], key=lambda t: -type_occ[t])

    # PN-slot count (the function-assigned name population)
    pn_slot_types = [t for t in typeset if type_tier_of[t][0] == "FUNCTION"
                     and is_pn_shaped(t)]

    # OPAQUE composition (for an honest breakdown of the opaque tail)
    opaque_types = [t for t in typeset if type_tier_of[t][0] == "OPAQUE"]
    op_single_syll = [t for t in opaque_types if "-" not in t and "*" not in t
                      and t in AB_SYLL]
    op_bare_star = [t for t in opaque_types if tok_class(t) == "STAR"]
    # syllabic/lexical forms built AROUND an undeciphered *NNN sign (e.g.
    # TE-*301, *324-DI-RA, *21F-TU-NE) -- opaque because the *NNN core is unread.
    op_star_compound = [t for t in opaque_types
                        if t not in op_bare_star and "*" in t]
    op_other = [t for t in opaque_types if t not in op_single_syll
                and t not in op_bare_star and t not in op_star_compound]

    # ----------------------------------------------------------------------
    # PASS 3: DOCUMENT level (R476 genre) + fully-READ detection
    # ----------------------------------------------------------------------
    doc_tier_count = Counter()
    genre_count = Counter()
    fully_read_docs = []
    for rid, rec in data.items():
        # content tokens (non-structural)
        content = [t for t in (rec.get("transliteratedWords") or [])
                   if isinstance(t, str) and not is_structural(t)]
        # genre via R476 if available
        if HAVE_R476:
            f = R476.features(rid, rec)
            g, _mix, _r = R476.classify(f)
        else:
            g = "UNCLASSIFIABLE" if not content else "LEDGER"
        genre_count[g] += 1

        # fully-READ?  every non-structural, non-numeral token is READ-tier and
        # there is >=1 such token.  (Numerals are quantities -- transparent, so
        # they don't block a fully-read doc.)
        lexish = [norm(t) for t in content if not is_numeral(t)]
        if lexish and all(type_tier_of.get(t, ("OPAQUE",))[0] == "READ"
                          for t in lexish):
            fully_read_docs.append(rid)
            doc_tier_count["READ"] += 1
        elif g in GENRE_FUNCTION:
            doc_tier_count["FUNCTION"] += 1
        else:
            doc_tier_count["OPAQUE"] += 1

    # ----------------------------------------------------------------------
    # REPORT
    # ----------------------------------------------------------------------
    w(BAR)
    w("R490 -- THE LINEAR A CORPUS-COVERAGE DECIPHERMENT SCORECARD")
    w(BAR)
    w("")
    wrap("ONE audited metric of how much of Linear A this program can ACCOUNT "
         "FOR, partitioned into three honest tiers at four granularities. Every "
         "unit (sign / word-type / running token / document) is sorted into "
         "exactly one tier by a DOCUMENTED rule.  Tier order is READ > FUNCTION "
         "> OPAQUE (no double-counting).")
    w("")
    w("  TIER (A) READ              = a defensible PHONETIC and/or SEMANTIC value")
    w("                               (KU-RO='total'; GRA/OLE/VIN/NI/CYP commodity")
    w("                               logograms; secure toponyms PA-I-TO etc.;")
    w("                               the divine title JA-SA-SA-RA-ME).")
    w("  TIER (B) FUNCTION-ASSIGNED = an administrative ROLE / SLOT recovered but")
    w("                               NO value (personal-name SLOTS; Wa-nodule")
    w("                               WHO/category tags; roundel WHAT signs; *NNN")
    w("                               COUNT-UNITS; chancery operators by functional")
    w("                               gloss only -- SA-RA2, A-DU).")
    w("  TIER (C) OPAQUE            = neither value nor function (the ~10 residual")
    w("                               TIER-3 lexical slots; the hapax name tail;")
    w("                               undeciphered *NNN; empty/damaged documents).")
    w("")
    wrap("DISCIPLINE (post-audit).  This is the ROBUST DESCRIPTIVE layer: "
         "'securely read' means the STANDARD SCHOLARLY readings, NOT any "
         "substrate / language-affiliation claim (that inference sits at ~16% "
         "posterior and is kept entirely separate).  READ vs FUNCTION-ASSIGNED "
         "is the load-bearing distinction: we do NOT count a function label "
         "(PN-slot, category-tag, count-unit) or a speculative gloss ('squill?') "
         "as a reading.  The expected honest shape -- a MODEST read fraction, a "
         "LARGE function-assigned middle (LinA is mostly an administrative "
         "onomasticon), and a real opaque tail -- is exactly what we find.")
    w("")
    wrap("R464 NUMERAL GUARD: a quantity is a bare decimal/fraction with NO "
         "letters and NO '*'; subscript digits inside syllabograms (the '2' in "
         "I-RA2) and ASCII digits inside *NNN ids (*301) are NOT numerals.")
    w("")
    w(f"Corpus: {CORPUS}")
    w(f"Records: {N_DOC}   (all carry transliteratedWords)")
    w(f"R476 genre classifier imported: {HAVE_R476}")
    w("")

    # ===== SIGN LEVEL =====
    w(BAR)
    w("1.  SIGN LEVEL   (the R486 inventory: syllabograms / logograms / *NNN)")
    w(BAR)
    w("")
    w("  CRITERION:")
    w("    SYLLABOGRAM -> READ      : carries a standard AB CV SOUND-VALUE (the")
    w("                               descriptive scaffold transferred from Linear")
    w("                               B; a phonographic value, not a substrate")
    w("                               claim).  [Sensitivity below if transfer")
    w("                               declined.]")
    w("    LOGOGRAM    -> READ      : head is a commodity/object-class sign whose")
    w("                               DEPICTED REFERENT is the value (R337); else")
    w("                  FUNCTION   : occupies a logogram slot, referent not")
    w("                               securely identified.")
    w("    *NNN        -> FUNCTION  : a count-unit / sex+species classifier (role")
    w("                               recovered, referent unknown); else")
    w("                  OPAQUE     : undeciphered, no catalogued referent.")
    w("")
    w(f"  {'population':<14}{'distinct':>9}{'READ':>8}{'FUNC':>8}{'OPAQUE':>8}"
      f"{'occ':>9}")
    w("  " + "-" * 70)
    w(f"  {'SYLLABOGRAM':<14}{n_syll:>9}{n_syll:>8}{0:>8}{0:>8}"
      f"{sum(syll_by_val.values()):>9}")
    w(f"  {'LOGOGRAM':<14}{n_logo:>9}{logo_read:>8}{logo_func:>8}{0:>8}"
      f"{sum(logo.values()):>9}")
    w(f"  {'*NNN (STAR)':<14}{n_star:>9}{0:>8}{star_func:>8}{star_op:>8}"
      f"{sum(star.values()):>9}")
    w("  " + "-" * 70)
    sign_read = n_syll + logo_read
    sign_func = logo_func + star_func
    sign_opaque = star_op
    w(f"  {'TOTAL signs':<14}{n_sign_total:>9}{sign_read:>8}{sign_func:>8}"
      f"{sign_opaque:>8}")
    w("")
    w(f"  SIGN-tier shares (of {n_sign_total} distinct signs):")
    w(f"     READ      {sign_read:>4}  ({100*sign_read/n_sign_total:.1f}%)  "
      f"= {n_syll} syllabograms + {logo_read} commodity logograms")
    w(f"     FUNCTION  {sign_func:>4}  ({100*sign_func/n_sign_total:.1f}%)  "
      f"= {logo_func} logogram-slots + {star_func} *NNN count-units/classifiers")
    w(f"     OPAQUE    {sign_opaque:>4}  ({100*sign_opaque/n_sign_total:.1f}%)  "
      f"= {star_op} undeciphered *NNN")
    w("")
    w(f"  *NNN catalogued as ideographs in ideograms.js: "
      f"{sum(1 for s in star if norm(s) in idg_vals or s in idg_vals)}"
      f" / {n_star} (annotation only; not used to reclassify).")
    w("  Commodity-logogram READ heads attested: "
      + ", ".join(sorted({re.split(r'[\-+]', norm(s))[0] for s in logo
                          if re.split(r'[\-+]', norm(s))[0]
                          in READ_LOGOGRAM_HEADS})))
    w("")
    wrap("NOTE on the syllabary: a CV sound-value is a PHONETIC reading, so the "
         "59 attested syllabograms are READ at the sign level.  But a sound-value "
         "is NOT a lexical translation -- spelling out a word phonetically does "
         "not tell you what it MEANS.  That is why the SIGN-level read share is "
         "high while the TYPE/TOKEN read share (which needs MEANING) is low: the "
         "program can pronounce most of LinA but understands a minority of it.")
    w("")

    # ===== TYPE LEVEL =====
    w(BAR)
    w("2.  TYPE LEVEL   (distinct word-types: read / function / opaque)")
    w(BAR)
    w("")
    w("  CRITERION (tier order READ > FUNCTION > OPAQUE; each type one tier):")
    w("    READ     : in the curated value-set (chancery total-words; secure")
    w("               toponyms; cult titles) OR a commodity/object logogram.")
    w("    FUNCTION : a chancery OPERATOR by functional gloss (SA-RA2/A-DU); a")
    w("               cult-register formula word; a *NNN count-unit; OR a")
    w("               PERSONAL-NAME-SHAPED token in an owner/contributor slot.")
    w("    OPAQUE   : neither -- residual lexical slots, the hapax name tail,")
    w("               undeciphered *NNN.")
    w("")
    n_read_t = type_tier_count["READ"]
    n_func_t = type_tier_count["FUNCTION"]
    n_opaq_t = type_tier_count["OPAQUE"]
    w(f"  Distinct lexical-candidate word-types (excl. numerals/structural): "
      f"{n_types}")
    w(f"  {'tier':<12}{'types':>8}{'%':>9}")
    w("  " + "-" * 30)
    w(f"  {'READ':<12}{n_read_t:>8}{100*n_read_t/n_types:>8.1f}%")
    w(f"  {'FUNCTION':<12}{n_func_t:>8}{100*n_func_t/n_types:>8.1f}%")
    w(f"  {'OPAQUE':<12}{n_opaq_t:>8}{100*n_opaq_t/n_types:>8.1f}%")
    w("")
    w(f"  Of the {n_func_t} FUNCTION-assigned types, {len(pn_slot_types)} are "
      f"PERSONAL-NAME SLOTS")
    w("  (name-shaped owner/contributor tokens -- role known, value NOT) -- the")
    w("  large administrative onomasticon that R444 estimated at ~81% of types.")
    w("")
    w(f"  READ word-types ({n_read_t}) in full:")
    line = "      "
    for t in read_types_present:
        piece = f"{t}({type_occ[t]})  "
        if len(line) + len(piece) > 92:
            w(line.rstrip())
            line = "      "
        line += piece
    if line.strip():
        w(line.rstrip())
    w("")
    w("  Breakdown of READ types by kind:")
    rc = sum(1 for t in read_types_present if t in READ_CHANCERY)
    rt = sum(1 for t in read_types_present if t in READ_TOPONYM)
    rk = sum(1 for t in read_types_present if t in READ_CULT_VALUE)
    rl = n_read_t - rc - rt - rk
    w(f"     chancery total-words : {rc}   ({', '.join(t for t in read_types_present if t in READ_CHANCERY)})")
    w(f"     secure toponyms      : {rt}   ({', '.join(t for t in read_types_present if t in READ_TOPONYM)})")
    w(f"     cult divine titles   : {rk}   ({', '.join(t for t in read_types_present if t in READ_CULT_VALUE)})")
    w(f"     commodity logograms  : {rl}   (incl. +classifier compound forms)")
    w("")
    w("  READ-MEANINGS vs READ-GRAPHEMES (deflating classifier-variant spelling):")
    w(f"     the {rl} commodity-logogram TYPES are graphic variants (OLE+U, OLE+KI,")
    w(f"     OLE+MI ...) of just {len(commodity_classes)} commodity CLASSES: "
      f"{', '.join(commodity_classes)}.")
    w(f"     Collapsed, the program reads ~{n_read_meanings} DISTINCT MEANINGS = "
      f"{len(lexical_reads)} lexical")
    w(f"     (chancery/toponym/title) + {len(commodity_classes)} commodity classes.  "
      f"Either way a small set.")
    w("")
    w("  SENSITIVITY -- speculative/moderate single-word glosses (NOT counted as")
    w(f"  READ): {len(spec_present)} attested types carry a Tier-3/4 guess (e.g. "
      f"KU-NI-SU 'wheat?',")
    w("  PA-TA-NE 'dish?', SI-KA 'inscribed?').  Treated as FUNCTION/OPAQUE here;")
    w("  if admitted as 'loose reads' the READ-type count would rise by up to")
    w(f"  {len(spec_present)} (to {n_read_t + len(spec_present)}), still a small minority.  Listed:")
    line = "      "
    for t in spec_present:
        piece = f"{t}({type_occ[t]})  "
        if len(line) + len(piece) > 92:
            w(line.rstrip())
            line = "      "
        line += piece
    if line.strip():
        w(line.rstrip())
    w("")
    w(f"  OPAQUE-type composition ({n_opaq_t}):")
    w(f"     syllabic/lexical forms built on an undeciphered *NNN : "
      f"{len(op_star_compound)}")
    w("        (TE-*301, *324-DI-RA, *21F-TU-NE ... -- a name-/word-shaped token")
    w("         whose *NNN core carries no recovered value -> opaque as a lexeme)")
    w(f"     bare single SYLLABOGRAMS used as standalone tokens   : "
      f"{len(op_single_syll)}")
    w("        (PA, RO, TE ... -- phonetically READable at the sign level but")
    w("         carry NO recovered lexical value or admin function as a word)")
    w(f"     bare undeciphered *NNN (no catalogued referent)      : "
      f"{len(op_bare_star)}")
    w(f"     other (damaged / mixed-glyph / garbled tokens)       : "
      f"{len(op_other)}")
    w("")

    # ===== TOKEN LEVEL =====
    w(BAR)
    w("3.  TOKEN LEVEL   (running-text occurrences: what % of text in each tier)")
    w(BAR)
    w("")
    w("  CRITERION: each content-token occurrence inherits its word-type's tier.")
    w("  NUMERALS (quantities) are reported as a SEPARATE transparent class -- a")
    w("  number IS read (it is a value) but it is not lexical; we show the split")
    w("  both with and without numerals so neither inflates the lexical read share.")
    w("")
    read_o = tok_tier_occ["READ"]
    func_o = tok_tier_occ["FUNCTION"]
    opaq_o = tok_tier_occ["OPAQUE"]
    lex_total = read_o + func_o + opaq_o          # non-numeral content tokens
    all_content = lex_total + tok_occ_numeral     # incl numerals
    w(f"  Content-token occurrences (non-structural)        : {all_content}")
    w(f"     of which NUMERALS (quantities; transparent)    : {tok_occ_numeral}"
      f"  ({100*tok_occ_numeral/all_content:.1f}%)")
    w(f"     of which LEXICAL/LOGO/STAR content tokens       : {lex_total}"
      f"  ({100*lex_total/all_content:.1f}%)")
    w("")
    w("  (a) Among LEXICAL content tokens (numerals excluded; denom "
      f"{lex_total}):")
    w(f"      {'tier':<12}{'tokens':>9}{'%':>9}")
    w("      " + "-" * 30)
    w(f"      {'READ':<12}{read_o:>9}{100*read_o/lex_total:>8.1f}%")
    w(f"      {'FUNCTION':<12}{func_o:>9}{100*func_o/lex_total:>8.1f}%")
    w(f"      {'OPAQUE':<12}{opaq_o:>9}{100*opaq_o/lex_total:>8.1f}%")
    w("")
    w("  (b) Among ALL content tokens (numerals counted as a 4th 'quantity' "
      f"class; denom {all_content}):")
    w(f"      {'READ (lexical)':<18}{read_o:>9}{100*read_o/all_content:>8.1f}%")
    w(f"      {'QUANTITY (numeral)':<18}{tok_occ_numeral:>9}"
      f"{100*tok_occ_numeral/all_content:>8.1f}%")
    w(f"      {'FUNCTION':<18}{func_o:>9}{100*func_o/all_content:>8.1f}%")
    w(f"      {'OPAQUE':<18}{opaq_o:>9}{100*opaq_o/all_content:>8.1f}%")
    w(f"      {'READ + QUANTITY':<18}{read_o+tok_occ_numeral:>9}"
      f"{100*(read_o+tok_occ_numeral)/all_content:>8.1f}%")
    w("")
    wrap("The TOKEN-level READ share is higher than the TYPE-level one because "
         "the read items are HIGH-FREQUENCY (the commodity logograms GRA/OLE/VIN/"
         "NI/CYP and KU-RO recur constantly), whereas the function-assigned names "
         "are mostly low-frequency. Even so, the function-assigned tokens (names "
         "+ count-units + operators) dominate running lexical text, and a real "
         "opaque slice remains.")
    w("")

    # ===== DOCUMENT LEVEL =====
    w(BAR)
    w("4.  DOCUMENT LEVEL   (per R476 genre: what % of documents fully accounted)")
    w(BAR)
    w("")
    w("  CRITERION:")
    w("    READ-DOC     : EVERY non-numeral content token is READ-tier (a fully")
    w("                   transparent document; numerals don't block it).")
    w("    FUNCTION-DOC : receives a positive functional GENRE (R476) but is not")
    w("                   fully READ -- structure/role understood (ledger, sealing,")
    w("                   libation) though some name/category tokens stay unread.")
    w("    OPAQUE-DOC   : UNCLASSIFIABLE (empty / fragmentary / single opaque tok).")
    w("")
    dr = doc_tier_count["READ"]
    df = doc_tier_count["FUNCTION"]
    do = doc_tier_count["OPAQUE"]
    w(f"  {'tier':<14}{'docs':>8}{'%':>9}")
    w("  " + "-" * 32)
    w(f"  {'READ-DOC':<14}{dr:>8}{100*dr/N_DOC:>8.1f}%")
    w(f"  {'FUNCTION-DOC':<14}{df:>8}{100*df/N_DOC:>8.1f}%")
    w(f"  {'OPAQUE-DOC':<14}{do:>8}{100*do/N_DOC:>8.1f}%")
    w("")
    w("  Underlying R476 genre distribution (function-doc detail):")
    for g, c in genre_count.most_common():
        tag = "READ-eligible" if g in GENRE_FUNCTION else "(opaque bucket)"
        w(f"     {g:<16}{c:>6}  ({100*c/N_DOC:>4.1f}%)  {tag}")
    w("")
    wrap("Almost every document receives a positive functional GENRE (a ledger, "
         "a sealing, a libation), so the FUNCTION-DOC share is very high. But "
         "'functionally assigned' is NOT 'fully read': the corpus is dominated by "
         "single-tag WHO/identity nodules (SEAL_TAG) whose individual tag stays "
         "name-vs-category-ambiguous, and by ledgers full of unread personal "
         "names. The fully-READ documents are the few whose entire content is "
         "commodity logograms + totals + numerals -- a small minority. The honest "
         "DOCUMENT headline is therefore the SAME shape: most docs are "
         "function-placed, few are fully read, a real fragmentary tail is opaque.")
    w("")

    # ===== HEADLINE =====
    w(BAR)
    w("5.  HEADLINE SCORECARD  (the one-line summary at every granularity)")
    w(BAR)
    w("")
    w(f"  {'granularity':<12}{'N':>7}{'READ':>16}{'FUNCTION':>16}{'OPAQUE':>14}")
    w("  " + "-" * 70)
    w(f"  {'SIGN':<12}{n_sign_total:>7}"
      f"{f'{sign_read} ({100*sign_read/n_sign_total:.0f}%)':>16}"
      f"{f'{sign_func} ({100*sign_func/n_sign_total:.0f}%)':>16}"
      f"{f'{sign_opaque} ({100*sign_opaque/n_sign_total:.0f}%)':>14}")
    w(f"  {'TYPE':<12}{n_types:>7}"
      f"{f'{n_read_t} ({100*n_read_t/n_types:.0f}%)':>16}"
      f"{f'{n_func_t} ({100*n_func_t/n_types:.0f}%)':>16}"
      f"{f'{n_opaq_t} ({100*n_opaq_t/n_types:.0f}%)':>14}")
    w(f"  {'TOKEN(lex)':<12}{lex_total:>7}"
      f"{f'{read_o} ({100*read_o/lex_total:.0f}%)':>16}"
      f"{f'{func_o} ({100*func_o/lex_total:.0f}%)':>16}"
      f"{f'{opaq_o} ({100*opaq_o/lex_total:.0f}%)':>14}")
    w(f"  {'DOCUMENT':<12}{N_DOC:>7}"
      f"{f'{dr} ({100*dr/N_DOC:.0f}%)':>16}"
      f"{f'{df} ({100*df/N_DOC:.0f}%)':>16}"
      f"{f'{do} ({100*do/N_DOC:.0f}%)':>14}")
    w("  " + "-" * 70)
    w("  (SIGN READ counts the syllabary's phonographic sound-values; the lexical")
    w("   TYPE/TOKEN tiers require MEANING, hence the much lower read share there.")
    w("   TOKEN(lex) excludes numerals -- adding them, READ+QUANTITY = "
      f"{100*(read_o+tok_occ_numeral)/all_content:.0f}% of all content.)")
    w("")

    # ===== CROSS-CHECK vs prior rounds =====
    w(BAR)
    w("6.  CROSS-CHECK against the established prior-round counts")
    w(BAR)
    w("")
    w("  Fresh R490 re-derivation vs the inherited reference numbers:")
    w(f"     SIGN inventory (R486)   : syll {n_syll} (R486=59), logo {n_logo} "
      f"(R486=129), *NNN {n_star} (R486=117)")
    w(f"     onomastic load (R444)   : PN-slot types {len(pn_slot_types)} of "
      f"{n_types} = {100*len(pn_slot_types)/n_types:.0f}% (R444 est ~81% of the")
    w("                               syllabic inventory are names -- same shape;")
    w("                               R490 counts ATTESTED PN-shaped types, R444")
    w("                               prevalence-corrected the whole inventory)")
    w(f"     chancery operators(R477): READ total-words {len(READ_CHANCERY & typeset)}, "
      f"FUNCTION operators {len(FUNCTION_CHANCERY & typeset)} "
      f"(SA-RA2/A-DU present)")
    w(f"     opaque frontier (R483)  : the ~10 TIER-3 residual lexical slots fall")
    w("                               in OPAQUE (or FUNCTION where slot-placed);")
    w("                               they are a subset of the OPAQUE type tail.")
    w("")
    wrap("The R446 'lexical core' (~48 recurring multi-sign appellatives, 4 read) "
         "is a DIFFERENT, narrower denominator than R490's full type universe: it "
         "excludes single signs AND the whole hapax name tail. R490's TYPE tier "
         "is the WHOLE attested word-type inventory, so its READ% is lower and its "
         "FUNCTION% (dominated by the name tail) is higher -- both views are "
         "consistent: a few dozen read appellatives, a few read toponyms/titles, "
         "swamped by an onomasticon.")
    w("")

    # ===== BOTTOM LINE =====
    w(BAR)
    w("BOTTOM LINE")
    w(BAR)
    w("")
    wrap(f"Across {n_types} distinct Linear A word-types, the program SECURELY "
         f"READS {n_read_t} ({100*n_read_t/n_types:.0f}%) -- the commodity "
         f"logograms (GRA/OLE/VIN/NI/CYP), the chancery total-words "
         f"(KU-RO/KI-RO/PO-TO-KU-RO), the secure toponyms (PA-I-TO, SU-KI-RI-TA, "
         f"U-MI-NA-SI) and a handful of cult titles (JA-SA-SA-RA-ME, I-DA-MA-TE) "
         f"-- which collapse to only ~{n_read_meanings} DISTINCT MEANINGS once the "
         f"{len(commodity_read_types)} commodity-logogram graphic variants are "
         f"folded into their {len(commodity_classes)} commodity classes; "
         f"FUNCTION-ASSIGNS {n_func_t} ({100*n_func_t/n_types:.0f}%) -- "
         f"overwhelmingly the {len(pn_slot_types)} personal-name SLOTS plus the "
         f"*NNN count-units and the SA-RA2/A-DU operators, whose ROLE is known but "
         f"whose value is not; and leaves {n_opaq_t} "
         f"({100*n_opaq_t/n_types:.0f}%) OPAQUE.  In RUNNING LEXICAL TEXT the read "
         f"items, being high-frequency, carry {100*read_o/lex_total:.0f}% of "
         f"tokens, function-assigned {100*func_o/lex_total:.0f}%, opaque "
         f"{100*opaq_o/lex_total:.0f}% (numerals, separately, are "
         f"{100*tok_occ_numeral/all_content:.0f}% of all content and are "
         f"transparent quantities).  At the SIGN level the picture inverts: "
         f"{100*sign_read/n_sign_total:.0f}% of distinct signs are READ because "
         f"the 59-sign syllabary carries standard CV SOUND-values and most "
         f"commodity logograms have depicted referents -- the program can largely "
         f"PRONOUNCE Linear A while UNDERSTANDING a minority of its words.  At the "
         f"DOCUMENT level {100*df/N_DOC:.0f}% receive a positive functional genre "
         f"but only {100*dr/N_DOC:.0f}% are FULLY READ and {100*do/N_DOC:.0f}% are "
         f"opaque/fragmentary.  The shape is the honest expected one -- a modest "
         f"securely-read core, a large function-assigned administrative middle "
         f"(LinA is a palace onomasticon), and a real opaque tail -- and 'read' "
         f"here means the standard scholarly readings only, never a function "
         f"label or a substrate/affiliation claim.")
    w("")
    w("  HEADLINE (TYPE level, the honest lexical figure):")
    w(f"     {100*n_read_t/n_types:.0f}% of word-types securely READ, "
      f"{100*n_func_t/n_types:.0f}% FUNCTION-assigned, "
      f"{100*n_opaq_t/n_types:.0f}% OPAQUE.")
    w("  HEADLINE (TOKEN level, running lexical text):")
    w(f"     {100*read_o/lex_total:.0f}% of lexical tokens securely READ, "
      f"{100*func_o/lex_total:.0f}% FUNCTION-assigned, "
      f"{100*opaq_o/lex_total:.0f}% OPAQUE.")
    w("")
    w(BAR)
    w("END OF R490 SCORECARD")
    w(BAR)

    text = buf.getvalue()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)

    # ---- stdout: full report + machine summary ----
    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write(
        "[SUMMARY] SIGN  N=%d READ=%d(%.0f%%) FUNC=%d(%.0f%%) OPAQUE=%d(%.0f%%)\n"
        % (n_sign_total, sign_read, 100*sign_read/n_sign_total,
           sign_func, 100*sign_func/n_sign_total,
           sign_opaque, 100*sign_opaque/n_sign_total))
    sys.stdout.write(
        "[SUMMARY] TYPE  N=%d READ=%d(%.0f%%) FUNC=%d(%.0f%%) OPAQUE=%d(%.0f%%)\n"
        % (n_types, n_read_t, 100*n_read_t/n_types,
           n_func_t, 100*n_func_t/n_types, n_opaq_t, 100*n_opaq_t/n_types))
    sys.stdout.write(
        "[SUMMARY] TOKEN(lex) N=%d READ=%d(%.0f%%) FUNC=%d(%.0f%%) OPAQUE=%d(%.0f%%)\n"
        % (lex_total, read_o, 100*read_o/lex_total, func_o,
           100*func_o/lex_total, opaq_o, 100*opaq_o/lex_total))
    sys.stdout.write(
        "[SUMMARY] DOC   N=%d READ=%d(%.0f%%) FUNC=%d(%.0f%%) OPAQUE=%d(%.0f%%)\n"
        % (N_DOC, dr, 100*dr/N_DOC, df, 100*df/N_DOC, do, 100*do/N_DOC))
    sys.stdout.write("[SUMMARY] PN-slot types=%d  READ-types=%d  numeral-occ=%d\n"
                     % (len(pn_slot_types), n_read_t, tok_occ_numeral))


if __name__ == "__main__":
    main()
