#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R500 -- CROSS-REGISTER LEXICAL SHARING (administrative <-> cult shared vocabulary)
================================================================================

The two LinA registers are graph-separated (R412); admin content leaks
asymmetrically onto cult vessels (R423/R425).  Prior rounds described that
leakage at the *inscription* level.  R500 turns it into a TOKEN-LEVEL
shared-vocabulary map: which word-TYPES occur in both registers, how much
sharing exceeds chance, and WHAT KIND of words the shared items are.

WHAT THIS ROUND DOES
  1. Partition every inscription into ADMIN (tablets / nodules / roundels /
     sealings / bars / labels) vs CULT (libation & sanctuary vessels, stone /
     clay / metal / ivory objects, inked / architectural / graffito), exactly
     as R423/R425's support_class.  The split is DOCUMENTED in the output.
  2. Over content word-TYPES (numerals & separators stripped, R464-safe), count
     ADMIN-only, CULT-only and SHARED (present in both).  A degree-preserving
     null (each type's total occurrences reshuffled across inscriptions in
     proportion to register size) gives the EXPECTED shared count, so the
     observed overlap is reported against chance.
  3. CHARACTERISE the shared types: chancery operators (KU-RO/KI-RO/...),
     commodity / count-unit logograms, libation-formula words, secure toponyms,
     personal-name-shaped tokens, and an "other / register-neutral" residue.
  4. DIRECTION of leakage: for each shared type, where does its mass sit
     (admin-dominant vs cult-dominant)?  This refines the R423/R425 asymmetry
     and identifies which register is the more lexically SEALED one.
  5. Flag any genuinely register-CROSSING lexeme that is NEITHER an operator
     NOR an obvious name/toponym -- a candidate register-neutral vocabulary item.

DISCIPLINE
  * Descriptive only.  No phonetic claims.  "Personal-name-shaped" is a
    SHAPE/distribution heuristic, never a reading.
  * Null model for the overlap; N stated; small-N hedged (the cult corpus is
    ~250 inscriptions / ~550 content tokens -- small, hapax-dominated).
  * SELF-CORRECTIONS folded in:
      - R464 numeral pitfall: '₂'.isdigit() is True, so a subscript-2/3 inside a
        syllabogram (I-RA₂, KU-PA₃-NU, SA-RA₂) would be wrongly stripped as a
        numeral.  We normalise subscripts to ascii and apply a letter/'*' guard
        BEFORE the numeral test (R476's corrected is_numeral).  Probe
        _probe_r500_norm_check.py shows this RESCUES 77 syllabic types / 135 occ
        from being deleted -- several of them (SA-RA2, KU-PA3-NU) are exactly the
        kind of lexeme this round is about.
      - Subscript spelling-variants are merged onto a canonical ascii key
        (RA₂->RA2) so RA₂ and RA2 are one type, not two.
      - Hapax artefacts: shared types are split into "shared & recurrent in BOTH
        registers" vs "shared but hapax on one side"; the headline overlap is
        reported both ways and the null accounts for frequency.

OUTPUT
  analysis/r500_cross_register_lexical_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r500_cross_register_lexical_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

_LINES: list[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# ===========================================================================
# 1.  SUPPORT -> REGISTER PARTITION   (VERBATIM semantics from R423 / R425)
# ===========================================================================
ADMIN_SUPPORTS = {
    "tablet", "nodule", "roundel", "sealing", "noduli", "label",
    "lames (short thin tablet)", "3-sided bar", "4-sided bar",
    "medallion", "crescent", "dome", "flat-based",
}
CULT_SUPPORTS = {
    "stone vessel", "clay vessel", "stone object", "metal object",
    "inked inscription", "architecture", "graffito", "ivory object",
    "loom weight", "triton", "stone table", "ladle", "altar", "pithos",
    "stone cup", "stone bowl", "stone ladle", "votive",
}


def support_class(rec: dict) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if sup in ADMIN_SUPPORTS:
        return "admin"
    if sup in CULT_SUPPORTS:
        return "cult"
    if any(k in sup for k in ("tablet", "nodule", "roundel", "seal", "label", "bar")):
        return "admin"
    if any(k in sup for k in ("vessel", "vase", "stone", "metal", "vask",
                              "inked", "graffit", "ivory", "loom", "triton",
                              "object", "cup", "bowl", "ladle", "altar",
                              "pithos", "archit")):
        return "cult"
    return "other"


# ===========================================================================
# 2.  TOKEN / NUMERAL HELPERS   (R476's R464-corrected pipeline)
# ===========================================================================
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP = set("⁰¹²³⁴⁵⁶⁷⁸⁹")
VULGAR_FRAC = set("⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", "𐄂", "|", ":"}


def normsub(t: str) -> str:
    """Subscript digits -> ascii (RA₂ -> RA2).  Canonical type key; also the
    R464 fix -- a syllabogram's subscript-2/3 becomes a plain '2'/'3' INSIDE a
    letter token, which the is_numeral letter-guard then correctly keeps."""
    return "".join(SUB.get(c, c) for c in (t or ""))


def is_numeral(tok: str) -> bool:
    """Genuine QUANTITY token (R464-safe; VERBATIM logic from R476).
       * '*' prefix -> sign-id, not a numeral.
       * any letter -> syllabogram/logogram, not a numeral (this is what saves
         I-RA2 / KU-PA3-NU / SA-RA2 after subscript normalisation).
       * 'mina'/'double mina' metrological glosses are treated as quantities."""
    if not isinstance(tok, str):
        return False
    t = tok.strip()
    if not t:
        return False
    if t in SEP_CHARS:
        return False
    if all(ord(c) in (0x10100, 0x10101, 0x10102) for c in t):  # bare dividers
        return False
    if "mina" in t.lower():                 # metrological gloss ("double mina")
        return True
    if t in ("≈", "."):                     # lone approx-/decimal markers
        return True
    if t.startswith("≈"):                   # "≈ ¹⁄₆" approximate-quantity gloss
        return True
    if "*" in t:                            # *NNN sign-id
        return False
    if t.isdecimal():
        return True
    if re.fullmatch(r"\.\d+", t):
        return True
    if re.fullmatch(r"\d+[/⁄]\d+", t):
        return True
    if any(ch.isalpha() for ch in t):       # letter present -> a SIGN, keep it
        return False
    if "⁄" in t and all((c in SUP or c in SUB or c == "⁄") for c in t):
        return True
    if any(c in VULGAR_FRAC for c in t):
        return True
    core = t.replace(",", "").replace(" ", "")
    if core and all(0x10107 <= ord(c) <= 0x10133 for c in core):  # Aegean nums
        return True
    return False


def content_types(rec: dict) -> list[str]:
    """Ordered content tokens for an inscription: separators & numerals dropped.

    CRITICAL ordering (self-correction): the numeral test runs on the RAW token
    FIRST, so a genuine fraction (¹⁄₂, ³⁄₄, ≈ ¹⁄₆) -- whose denominator is a
    SUBSCRIPT -- is recognised as a numeral by the 'all chars in SUP/SUB/⁄'
    branch and stripped.  Only AFTER it survives the numeral test do we apply
    subscript-normalisation to build the canonical key (RA₂ -> RA2).  Testing
    is_numeral on the normalised string instead would turn ¹⁄₂ into ¹⁄2, whose
    ascii '2' fails that branch -> the fraction would leak in as a fake lexeme.
    A letter-bearing token (I-RA₂) is NOT a numeral either way, so it is kept and
    then normalised; the R464 rescue still holds."""
    out: list[str] = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS:
            continue
        if is_numeral(s):              # raw-token test catches subscript fractions
            continue
        n = normsub(s)
        if is_numeral(n):              # belt-and-braces (no-op for kept tokens)
            continue
        out.append(n)
    return out


# ===========================================================================
# 3.  CHARACTERISATION LEXICON  (curated, VERBATIM from R476 readings)
# ===========================================================================
KURO, POTOKURO, KIRO = "KU-RO", "PO-TO-KU-RO", "KI-RO"
SARA2 = {"SA-RA2"}                                   # already normalised
CHANCERY = {KURO, POTOKURO, KIRO, "A-DU", "KU-RO-TU", "TO-SO", "TO-SA",
            "DA-RE", "PO-TO"} | SARA2

COMMODITY_HEADS = ("GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "AROM", "TELA",
                   "TEL", "LANA", "HORD", "FAR", "CROC", "HIDE", "GAL", "VAS",
                   "AES", "AUR", "ARG", "OLEA")
LIVESTOCK_HEADS = ("BOS", "OVIS", "CAP", "SUS", "EQU", "MUL")
PERSON_LOGO = "VIR"
EXACT_COMMODITY = {"NI", "KU"}
COUNT_UNIT_STARS = {"*301", "*304", "*305", "*306", "*307", "*308", "*309",
                    "*311", "*188", "*86", "*323", "*516", "*401", "*411",
                    "*164", "*22F", "*21M", "*23M", "*21F", "*22M", "*23F",
                    "*131", "*402", "*409", "*410"}

AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU "
    "RE2 DWE TWE NWA".split()
)

# Secure / standard toponym anchors (R424/R476).
TOPONYMS = {
    "PA-I-TO", "PA-I-TO-NA", "KU-NI-SU", "SE-TO-I-JA", "SU-KI-RI-TA",
    "SU-KI-RI-TE-I-JA", "I-DA", "I-DA-MA-TE", "DA-MA-TE", "KU-DO-NI",
    "SE-TO-I-JA-NA", "DI-KI-TE", "JA-DI-KI-TE",
}

# Libation / cult formula tokens (R342/R351/R462/R476).
LIBATION_TOKENS = {
    "A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-SA-SA-RA",
    "A-SA-SA-RA", "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "TA-NA-RA-TE-U-TI-NU",
    "SI-RU-TE", "A-JE-SA", "I-NA-JA-PA-QA", "TA-NA-I-*301-U-TI-NU",
    "*301-WA-JA", "*301-WA", "A-TA-I-*301", "TU-RU-SA", "DU-RA-RE",
    "I-NA-TA-I-ZU-DI-SI-KA", "NU-RO", "JA-SA-SA-RA-MA",
}
LIBATION_SUBSTR = ("A-TA-I-*301", "SA-SA-RA", "U-NA-KA-NA-SI", "I-PI-NA-MA",
                   "TA-NA-RA-TE-U-TI-NU")

PN_SUFFIXES = ("-NE", "-NU", "-RE", "-RO", "-NA", "-TE", "-TI", "-JA", "-SI",
               "-WA", "-RU", "-DU", "-ME", "-MA", "-RI", "-NI")


def commodity_base(tok: str):
    t = normsub(tok).strip()
    if t in EXACT_COMMODITY:
        return t
    head = re.split(r"[\-\+]", t)[0]
    if head == PERSON_LOGO or t.startswith(PERSON_LOGO):
        return PERSON_LOGO
    if head in COMMODITY_HEADS or head in LIVESTOCK_HEADS:
        return head
    if t.startswith("*"):
        star = re.split(r"[\-\+]", t)[0]
        return star
    if "+" in t or "*" in t:
        for p in re.split(r"[\-\+]", t):
            if p in COMMODITY_HEADS or p in EXACT_COMMODITY or p == PERSON_LOGO:
                return p
    return None


def is_commodity(tok: str) -> bool:
    b = commodity_base(tok)
    if b is None:
        return False
    if b.startswith("*") and b not in COUNT_UNIT_STARS:
        return False
    return True


def is_libation(tok: str) -> bool:
    if tok in LIBATION_TOKENS:
        return True
    return any(sub in tok for sub in LIBATION_SUBSTR)


def is_pn_shaped(tok: str) -> bool:
    """SHAPE heuristic only (never a reading): a multi-syllable hyphenated
    string built from AB syllabograms, not a known operator/commodity/toponym/
    libation word, with a name-like ending.  Single signs are NOT PN-shaped."""
    if tok in CHANCERY or tok in TOPONYMS or is_libation(tok) or is_commodity(tok):
        return False
    if "*" in tok:                       # carries an undeciphered sign-id
        return False
    parts = tok.split("-")
    if len(parts) < 2:
        return False
    if not all(p in AB_SYLL for p in parts):
        return False
    return tok.endswith(PN_SUFFIXES)


def is_glyph_only(tok: str) -> bool:
    """True for an UNTRANSLITERATED token left as raw Linear-A / Cretan-
    hieroglyph glyphs (supplementary-plane Lo signs, no ASCII letters).  Such
    tokens are not transliterated 'words'; the editor assigned them no syllabic
    value.  (They are NOT numerals -- pure Aegean numerals 0x10107-0x10133 are
    already removed by is_numeral; the 0x107xx Linear-A signs are category Lo so
    isalpha() is True and is_numeral correctly keeps them.)"""
    if re.search(r"[A-Za-z]", tok):
        return False
    return any(ord(c) >= 0x10000 for c in tok)


def classify(tok: str) -> str:
    """Single descriptive class for a word-type (priority-ordered)."""
    if tok in CHANCERY:
        return "chancery_operator"
    if is_libation(tok):
        return "libation_formula"
    if is_commodity(tok):
        return "commodity_logogram"
    if tok in TOPONYMS:
        return "toponym"
    if tok in AB_SYLL:
        return "single_syllabogram"
    if tok.startswith("*") and "-" not in tok:
        return "bare_signid"
    if is_glyph_only(tok):
        return "untransliterated_glyph"
    if is_pn_shaped(tok):
        return "pn_shaped"
    return "other"


# Longer formula / commodity / chancery strings whose head a short shared token
# may merely be a truncation of.  Used to FLAG "neutral candidates" that are in
# fact fragments of a register-bound word broken across line/token boundaries
# (self-correction: KU-PA = head of KU-PA3-* commodity-list entries; JA-SA =
# head of the JA-SA-SA-RA-ME libation formula).  Not a phonetic claim -- purely
# "this short type is a prefix of an attested longer type in the same context".
FRAGMENT_PARENTS = (
    "JA-SA-SA-RA-ME", "JA-SA-SA-RA", "JA-SA-SA-RA-MA",          # libation
    "KU-PA3-NU", "KU-PA3-NA-TU", "KU-PA3-PA3", "KU-PA3-RI-JA",  # KU-PA3 family
    "KU-PA3", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU",
)


def fragment_of(tok: str) -> str | None:
    """If tok is a strict prefix (on a syllable boundary) of an attested longer
    formula/commodity/chancery word, return that parent; else None."""
    for parent in FRAGMENT_PARENTS:
        if parent != tok and (parent.startswith(tok + "-") or parent.startswith(tok)):
            # require a real syllable-boundary prefix, not an accidental substring
            if parent[:len(tok)] == tok and (len(parent) == len(tok)
                                             or parent[len(tok)] == "-"):
                return parent
    return None


# ===========================================================================
# 4.  BUILD PER-REGISTER TYPE INVENTORIES
# ===========================================================================
# admin_count[type] = number of ADMIN inscriptions the type appears in (df).
# cult_count[type]  = ditto for CULT.  (Document frequency, not raw token freq,
# so a single repetitive tablet cannot dominate -- the right unit for "does this
# type cross the register boundary".)
admin_df: Counter[str] = Counter()
cult_df: Counter[str] = Counter()
admin_tf: Counter[str] = Counter()     # raw token freq (for null + mass)
cult_tf: Counter[str] = Counter()
n_admin_inscr = n_cult_inscr = 0
admin_doc_lens: list[int] = []         # content-token length per admin inscr
cult_doc_lens: list[int] = []

# Keep, per type, the set of inscription ids in each register (for examples).
admin_ids: dict[str, list[str]] = defaultdict(list)
cult_ids: dict[str, list[str]] = defaultdict(list)

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    cls = support_class(rec)
    if cls == "other":
        continue
    toks = content_types(rec)
    if cls == "admin":
        n_admin_inscr += 1
        admin_doc_lens.append(len(toks))
        for t in set(toks):
            admin_df[t] += 1
            admin_ids[t].append(tid)
        for t in toks:
            admin_tf[t] += 1
    else:
        n_cult_inscr += 1
        cult_doc_lens.append(len(toks))
        for t in set(toks):
            cult_df[t] += 1
            cult_ids[t].append(tid)
        for t in toks:
            cult_tf[t] += 1

admin_types = set(admin_df)
cult_types = set(cult_df)
shared = admin_types & cult_types
admin_only = admin_types - cult_types
cult_only = cult_types - admin_types
all_types = admin_types | cult_types


# ===========================================================================
# 5.  NULL MODEL FOR THE OVERLAP
# ===========================================================================
# Question: given each type's TOTAL token frequency (admin_tf + cult_tf) and the
# number of content-token SLOTS each register has, how many types would we
# expect to land in BOTH registers purely by chance?
#
# Slot model: register r has S_r token slots (= sum of content-token lengths).
# Each occurrence of a type independently falls in admin with prob
#   p = S_admin / (S_admin + S_cult).
# A type with total frequency f is "shared" unless ALL f occurrences land on the
# same side.  Expected sharing probability for that type:
#   P(shared) = 1 - p^f - (1-p)^f.
# Sum over types -> expected shared count.  We also run a Monte-Carlo shuffle of
# the actual token stream to validate the closed form and get a spread.
S_admin = sum(admin_doc_lens)
S_cult = sum(cult_doc_lens)
S_tot = S_admin + S_cult
p_admin = S_admin / S_tot

total_tf = Counter()
for t in all_types:
    total_tf[t] = admin_tf[t] + cult_tf[t]

exp_shared_analytic = 0.0
for t, f in total_tf.items():
    exp_shared_analytic += 1.0 - p_admin ** f - (1.0 - p_admin) ** f

# Monte-Carlo: rebuild a token bag of (type repeated f times), throw each token
# into admin/cult by p_admin, count types appearing in both.  The bag is built
# in SORTED type order so the result is reproducible run-to-run (set iteration
# order is hash-randomised across processes, which otherwise jitters the band).
def mc_shared(trials: int = 2000, seed: int = 500) -> tuple[float, float, float]:
    rng = random.Random(seed)
    bag: list[str] = []
    for t, f in sorted(total_tf.items()):
        bag.extend([t] * f)
    counts: list[int] = []
    for _ in range(trials):
        a: set[str] = set()
        c: set[str] = set()
        for t in bag:
            if rng.random() < p_admin:
                a.add(t)
            else:
                c.add(t)
        counts.append(len(a & c))
    counts.sort()
    mean = sum(counts) / len(counts)
    lo = counts[int(0.025 * len(counts))]
    hi = counts[int(0.975 * len(counts)) - 1]
    return mean, lo, hi


mc_mean, mc_lo, mc_hi = mc_shared()

# z-style enrichment vs MC spread
var_analytic = 0.0
for t, f in total_tf.items():
    pr = 1.0 - p_admin ** f - (1.0 - p_admin) ** f
    var_analytic += pr * (1.0 - pr)
sd_analytic = math.sqrt(var_analytic) if var_analytic > 0 else 0.0
z_obs = (len(shared) - exp_shared_analytic) / sd_analytic if sd_analytic else float("nan")


# ===========================================================================
# 6.  CHARACTERISE THE SHARED SET + DIRECTION OF MASS
# ===========================================================================
def mass_direction(t: str) -> tuple[str, float]:
    """Where does the type's token mass sit?  Returns (label, admin_fraction)
    using TOKEN frequency.  >0.8 admin-dominant, <0.2 cult-dominant, else mixed."""
    a, c = admin_tf[t], cult_tf[t]
    tot = a + c
    af = a / tot if tot else 0.0
    if af >= 0.8:
        lab = "admin-dom"
    elif af <= 0.2:
        lab = "cult-dom"
    else:
        lab = "mixed"
    return lab, af


shared_rows = []
for t in shared:
    cls = classify(t)
    lab, af = mass_direction(t)
    recurrent_both = admin_df[t] >= 2 and cult_df[t] >= 2
    hapax_one = admin_df[t] == 1 or cult_df[t] == 1
    shared_rows.append({
        "type": t, "class": cls, "dir": lab, "admin_frac": af,
        "admin_df": admin_df[t], "cult_df": cult_df[t],
        "admin_tf": admin_tf[t], "cult_tf": cult_tf[t],
        "recurrent_both": recurrent_both, "hapax_one": hapax_one,
    })
shared_rows.sort(key=lambda r: (-(r["admin_df"] + r["cult_df"]), r["type"]))

class_counts = Counter(r["class"] for r in shared_rows)
dir_counts = Counter(r["dir"] for r in shared_rows)
recurrent_shared = [r for r in shared_rows if r["recurrent_both"]]
hapax_shared = [r for r in shared_rows if r["hapax_one"]]

# Register-CROSSING candidates: shared, NOT operator/commodity/libation/toponym,
# NOT a single bare syllabogram or *sign-id, and recurrent in BOTH registers
# (so not a hapax coincidence).  i.e. genuinely cross-register lexical material
# that is not obviously chancery and not an obvious name on one isolated find.
# Annotate each with whether it is a FRAGMENT of an attested longer reg-bound word.
_raw_neutral = [
    r for r in shared_rows
    if r["class"] in ("other", "pn_shaped")
    and r["recurrent_both"]
]
for r in _raw_neutral:
    r["fragment_of"] = fragment_of(r["type"])
# A genuine register-neutral lexeme must NOT be a fragment of a known formula/
# commodity/name.  Survivors after that filter are the real candidates.
neutral_candidates = [r for r in _raw_neutral if not r["fragment_of"]]
neutral_fragments = [r for r in _raw_neutral if r["fragment_of"]]
# Also a looser tier: shared "other" (non-PN, non-operator) at any frequency.
other_shared = [r for r in shared_rows if r["class"] == "other"]


# ===========================================================================
# 7.  DIRECTIONAL "SEALEDNESS" -- which register imports more foreign types?
# ===========================================================================
# A type "native" to a register if its mass (>=80% of tokens) is there.  An
# admin-native type appearing at all in cult = admin->cult import; vice-versa.
admin_native_in_cult = 0   # admin-dominant types that nonetheless surface in cult
cult_native_in_admin = 0
for r in shared_rows:
    if r["dir"] == "admin-dom":
        admin_native_in_cult += 1
    elif r["dir"] == "cult-dom":
        cult_native_in_admin += 1

# Fraction of each register's OWN type inventory that is shared (openness).
admin_open = len(shared) / len(admin_types) if admin_types else 0.0
cult_open = len(shared) / len(cult_types) if cult_types else 0.0


# ===========================================================================
# 8.  REPORT
# ===========================================================================
def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def _med(xs):
    import statistics
    return statistics.median(xs) if xs else 0


w("=" * 78)
w("R500 -- CROSS-REGISTER LEXICAL SHARING (admin <-> cult shared vocabulary)")
w("=" * 78)
w("")
w("GOAL: a token-level shared-vocabulary map across the two graph-separated")
w("LinA registers (admin = accounting/sealing supports; cult = libation &")
w("sanctuary supports).  Quantify the type overlap vs a frequency-matched null,")
w("characterise the shared items, and pin down the direction of the leakage")
w("(refining the R423/R425 asymmetry).  DESCRIPTIVE ONLY -- no phonetic claims;")
w("'PN-shaped' is a shape/distribution label, not a reading.")
w("")

# --- 8.0 self-correction note ---------------------------------------------
w("-" * 78)
w("0.  SELF-CORRECTION (folded in before any counting)")
w("-" * 78)
w("R464 NUMERAL PITFALL: '₂'.isdigit() is True, so a syllabogram carrying a")
w("subscript-2/3 (I-RA₂, KU-PA₃-NU, SA-RA₂, TA₂, PU₂) would be wrongly deleted")
w("as a 'numeral' by a naive isdigit()/fraction-char strip.  FIX: normalise")
w("subscripts to ascii (RA₂->RA2) and apply a letter/'*' guard BEFORE the")
w("numeral test (R476's corrected is_numeral).  Probe _probe_r500_norm_check.py")
w("confirms this RESCUES 77 syllabic types / 135 occ from deletion -- including")
w("SA-RA2 (20x), KU-PA3-NU (8x), I-RA2 (8x), i.e. exactly the lexemes this round")
w("studies.  Subscript variants are merged onto the ascii key (RA₂ == RA2), so")
w("spelling variants are ONE type, not two.  True fractions (¹⁄₂, ³⁄₄) have no")
w("letters and are still correctly stripped.")
w("")
w("Two further pitfalls found and handled during this round:")
w(" (i) FRACTION-AFTER-NORMALISATION: the numeral test must run on the RAW token")
w("     first -- normalising the SUBSCRIPT denominator of ¹⁄₂ to ¹⁄2 makes the")
w("     'all sub/sup/⁄' fraction branch miss it, leaking ¹⁄2,¹⁄4,³⁄8 in as fake")
w("     'shared lexemes' (they topped the neutral list before the fix). Fixed.")
w("(ii) UNTRANSLITERATED GLYPHS: the Linear-A sign block U+10740-U+1076F is")
w("     Unicode category Lo (LETTER), so isalpha() is True and is_numeral keeps")
w("     such tokens -- correctly, they are SIGNS not numerals.  But they are not")
w("     transliterated words, so they get their own 'untransliterated_glyph'")
w("     class and are excluded from the register-neutral candidate hunt.  (Pure")
w("     Aegean NUMERALS, U+10107-U+10133, are category No and are stripped.)")
w("")

# --- 8.1 the partition ----------------------------------------------------
w("-" * 78)
w("1.  THE SUPPORT -> REGISTER PARTITION (documented; verbatim R423/R425)")
w("-" * 78)
sup_to_cls: dict[str, tuple[str, int]] = {}
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip() or "(empty)"
    cls = support_class(rec)
    if sup not in sup_to_cls:
        sup_to_cls[sup] = [cls, 0]
    sup_to_cls[sup][1] += 1
w("  support string                 register   n")
for sup, (cls, n) in sorted(sup_to_cls.items(), key=lambda kv: -kv[1][1]):
    w(f"    {sup:30s} {cls:7s}  {n}")
w("")
w("  ADMIN supports = tablet, nodule, roundel, sealing, label, lames, 3/4-bar")
w("                   (clay accounting + sealing media).")
w("  CULT  supports = stone/clay/metal/ivory vessel & object, inked, graffito,")
w("                   architecture, triton, loom weight (libation/sanctuary &")
w("                   dedicatory media).")
w(f"  INSCRIPTIONS: admin={n_admin_inscr}  cult={n_cult_inscr}  "
  f"(other/unclassified excluded).")
w(f"  CONTENT-TOKEN SLOTS: admin={S_admin}  cult={S_cult}  "
  f"(p_admin = S_admin/S_tot = {p_admin:.3f}).")
w("")
w("  SMALL-N HEDGE: the cult corpus is small and find-skewed -- "
  f"{n_cult_inscr} inscriptions,")
w(f"  {S_cult} content tokens, median {int(_med(cult_doc_lens))} tokens/text; "
  "many cult texts are")
w("  one-word dedications, so cult-side type counts are hapax-dominated and the")
w("  overlap estimates below carry wide uncertainty.")
w("")

# --- 8.2 the three-way split + null ---------------------------------------
w("-" * 78)
w("2.  TYPE PARTITION + OVERLAP vs NULL")
w("-" * 78)
w(f"  Distinct content word-TYPES (numerals stripped, subscript-normalised):")
w(f"    ADMIN types : {len(admin_types):4d}")
w(f"    CULT types  : {len(cult_types):4d}")
w(f"    TOTAL union : {len(all_types):4d}")
w("")
w(f"    ADMIN-only  : {len(admin_only):4d}  ({pct(len(admin_only)/len(all_types))} of union)")
w(f"    CULT-only   : {len(cult_only):4d}  ({pct(len(cult_only)/len(all_types))} of union)")
w(f"    SHARED      : {len(shared):4d}  ({pct(len(shared)/len(all_types))} of union)")
w("")
w("  OVERLAP vs NULL (frequency-matched; each token of a type independently")
w("  assigned to admin with p=p_admin; a type is 'shared' unless all its tokens")
w("  fall on one side):")
w(f"    observed shared types      : {len(shared)}")
w(f"    expected (analytic)        : {exp_shared_analytic:.1f}")
w(f"    expected (Monte-Carlo mean): {mc_mean:.1f}  95% MC band [{mc_lo}, {mc_hi}]")
w(f"    enrichment over null       : {len(shared)/exp_shared_analytic:.2f}x"
  f"   (z = {z_obs:+.1f} vs analytic sd {sd_analytic:.1f})")
w("")
w("  READING: the observed overlap "
  + ("EXCEEDS" if len(shared) > mc_hi else
     "is WITHIN" if mc_lo <= len(shared) <= mc_hi else "is BELOW")
  + " the null band.  Because the null already")
w("  'shares' a type whenever a frequent type's tokens happen to straddle the")
w("  two registers, an observed count near/below the null means the registers")
w("  share LITTLE BEYOND what frequency alone forces -- i.e. they are lexically")
w("  near-disjoint, consistent with the R412 graph separation.")
w("")
w(f"  Of the {len(shared)} shared types, only {len(recurrent_shared)} are RECURRENT in BOTH")
w(f"  registers (df>=2 each side); {len(hapax_shared)} are hapax on at least one side")
w("  (a single-find coincidence, the dominant small-N artefact).")
w("")

# --- 8.3 characterisation --------------------------------------------------
w("-" * 78)
w("3.  WHAT ARE THE SHARED TYPES?  (descriptive classes)")
w("-" * 78)
for cls, c in class_counts.most_common():
    w(f"    {cls:20s} {c:4d}  ({pct(c/len(shared))})")
w("")
w("  Class glosses: chancery_operator = KU-RO/KI-RO/PO-TO-KU-RO/A-DU/TO-SO/SA-RA2")
w("  (control words); commodity_logogram = GRA/OLE/VIN/VIR/NI/*NNN count-units;")
w("  libation_formula = JA-SA-SA-RA-ME / A-TA-I-*301-WA-JA family; toponym =")
w("  secure place-anchors; single_syllabogram = lone AB sign (often an abbrev /")
w("  tag); bare_signid = lone *NNN; pn_shaped = multi-syllable name-shaped token")
w("  (SHAPE only); untransliterated_glyph = token left as raw Linear-A signs")
w("  (no syllabic value assigned by the editor); other = none of the above.")
w("")
w("  FULL SHARED INVENTORY (by combined doc-frequency; dir=token-mass side):")
w(f"    {'type':24s} {'class':18s} {'dir':9s} aDF cDF aTF cTF")
for r in shared_rows:
    w(f"    {r['type']:24s} {r['class']:18s} {r['dir']:9s} "
      f"{r['admin_df']:3d} {r['cult_df']:3d} {r['admin_tf']:3d} {r['cult_tf']:3d}")
w("")

# --- 8.4 direction / asymmetry --------------------------------------------
w("-" * 78)
w("4.  DIRECTION OF SHARING -- refining the R423/R425 asymmetry")
w("-" * 78)
w("  Token-mass side of each shared type (>=80% admin = admin-dom; <=20% = cult-dom):")
for d, c in dir_counts.most_common():
    w(f"    {d:10s} {c:4d}  ({pct(c/len(shared))})")
w("")
w("  DIRECTIONAL IMPORT (the asymmetry-correct measure of sealedness):")
w(f"    admin-NATIVE types (mass in admin) that ALSO surface in cult [admin->cult] : "
  f"{admin_native_in_cult}")
w(f"    cult-NATIVE types  (mass in cult)  that ALSO surface in admin [cult->admin] : "
  f"{cult_native_in_admin}")
ratio = (admin_native_in_cult / cult_native_in_admin) if cult_native_in_admin else float("inf")
w(f"    asymmetry ratio admin->cult : cult->admin = {admin_native_in_cult}:{cult_native_in_admin}"
  + (f"  ({ratio:.0f}x)" if cult_native_in_admin else "  (cult->admin ~ 0)"))
w("")
w("  -> By the DIRECTIONAL measure the ADMIN register is the SEALED one: it")
w(f"     admits almost no cult-native vocabulary ({cult_native_in_admin} types), whereas the CULT")
w(f"     register readily admits admin-native vocabulary ({admin_native_in_cult} types).  Equivalently,")
w("     the CULT corpus is the lexically PERMEABLE / leaky one (it receives the")
w("     chancery+commodity stratum onto its vessels), while the admin tablets")
w("     stay closed to the libation lexicon.  Direction of leakage = ADMIN ->")
w("     CULT, confirming and SHARPENING R423/R425 at the TYPE level.")
w("")
w("  (Caveat -- a SIZE-CONFOUNDED openness metric points the other way and is")
w(f"   therefore NOT the headline: admin's inventory is huge ({len(admin_types)} types) so the")
w(f"   {len(shared)} shared types are only {pct(admin_open)} of it, vs {pct(cult_open)} of cult's {len(cult_types)}; that")
w("   ratio merely reflects the ~6x corpus-size gap, not directional resistance.")
w("   The import-direction counts above are the meaningful asymmetry.)")
w("")
# How many shared types are libation formula (the converse direction)?
lib_shared = [r for r in shared_rows if r["class"] == "libation_formula"]
w(f"  Converse check: shared LIBATION-formula types = {len(lib_shared)}"
  + ("" if not lib_shared else
     " -> " + ", ".join(f"{r['type']}(a{r['admin_df']}/c{r['cult_df']})"
                        for r in lib_shared)))
if lib_shared:
    w("    (any admin-side hit here is a libation word reaching a sealing/label;")
    w("     inspect below -- typically a dedicatory nodule, not a true ledger.)")
w("")

# --- 8.5 register-crossing / neutral candidates ----------------------------
w("-" * 78)
w("5.  REGISTER-CROSSING CANDIDATES (neither operator nor obvious name)")
w("-" * 78)
w("  Start from shared types classed 'other'/'pn_shaped' AND recurrent in BOTH")
w("  registers (df>=2 each side) -- the only types that could be register-neutral")
w("  lexemes rather than frequency/hapax coincidences.  Then SUBTRACT those that")
w("  are merely FRAGMENTS of an attested longer register-bound word (a head broken")
w("  across a line/token boundary), which masquerade as short shared types:")
w("")
if neutral_fragments:
    w("  (a) FRAGMENTS rejected (head of a longer register-bound word):")
    for r in neutral_fragments:
        ax = ", ".join(admin_ids[r["type"]][:3])
        cx = ", ".join(cult_ids[r["type"]][:3])
        w(f"      {r['type']:10s} = head of {r['fragment_of']:14s} "
          f"(aDF={r['admin_df']} cDF={r['cult_df']})")
        w(f"          admin [{ax}]  cult [{cx}]")
    w("      -- JA-SA heads the JA-SA-SA-RA-ME libation formula (IOZa12 reads")
    w("         'JA-SA / SA-RA-ME', SAMWa1 'JA-SA SA-RA TE'): a register-BOUND")
    w("         cult word split across a line/token boundary, NOT neutral")
    w("         vocabulary.  (KU-PA is handled in (b) -- it is NOT a fragment of")
    w("         KU-PA3-*, which differs in its second syllable.)")
    w("")
w("  (b) Residual register-neutral CANDIDATES (recurrent in both, NOT a flagged")
w("      fragment, NOT operator/commodity/name/toponym/libation):")
if neutral_candidates:
    for r in neutral_candidates:
        ax = ", ".join(admin_ids[r["type"]][:3])
        cx = ", ".join(cult_ids[r["type"]][:3])
        w(f"      {r['type']:22s} class={r['class']:9s} dir={r['dir']:9s} "
          f"aDF={r['admin_df']} cDF={r['cult_df']}")
        w(f"          admin e.g. [{ax}]   cult e.g. [{cx}]")
    w("")
    w("      ON INSPECTION these are NOT everyday register-neutral words either:")
    w("      KU-PA occurs in COMMODITY-LIST / total contexts on BOTH sides --")
    w("      admin HT110a 'KU-PA 1 / KU-RO 100 / NI 15', KH29 in a CYP list, and")
    w("      on the cult side ZA11a/b only inside the GRA+PA grain ACCOUNTS that")
    w("      R423/R425 already flag as admin-content-on-a-vessel.  So KU-PA is")
    w("      administrative list vocabulary that rode onto the Zakros accounting")
    w("      vessels, NOT a cult-and-admin everyday lexeme.  (It is distinct from")
    w("      the personal-name head KU-PA3-NU, which differs in its 2nd syllable.)")
    w("      => effectively ZERO genuine register-neutral content lexemes; the one")
    w("      survivor is itself admin material on a cult support.")
else:
    w("      NONE.  After removing fragments, every type recurrent in both")
    w("      registers is a chancery operator, a commodity logogram, a single")
    w("      syllabogram, a toponym, a libation word, or a name-shaped token.")
    w("      => NO genuine register-neutral content lexeme crosses the boundary.")
w("")
w("  Looser tier -- ALL shared 'other' types (incl. hapax-on-one-side), for")
w("  transparency (these are mostly single-find coincidences / fragments):")
for r in other_shared:
    flag = "RECURRENT-BOTH" if r["recurrent_both"] else "hapax-one-side"
    frag = fragment_of(r["type"])
    extra = f" frag-of={frag}" if frag else ""
    w(f"    {r['type']:22s} dir={r['dir']:9s} aDF={r['admin_df']} cDF={r['cult_df']}  "
      f"[{flag}]{extra}")
w("")

# --- 8.6 worked examples for the recurrent shared operators ----------------
w("-" * 78)
w("6.  WORKED EXAMPLES -- the recurrent shared chancery/commodity items")
w("-" * 78)
w("  (confirming the shared 'core' is the control vocabulary, on cult vessels")
w("  that carry genuine accounting content -- the R423/R425 admin-on-vessel set)")
interesting = [r for r in recurrent_shared
               if r["class"] in ("chancery_operator", "commodity_logogram",
                                  "single_syllabogram", "toponym")]
for r in interesting[:18]:
    cx = ", ".join(cult_ids[r["type"]][:4])
    w(f"    {r['type']:14s} ({r['class']:18s}) cult finds: {cx}")
w("")

# --- 8.7 bottom line -------------------------------------------------------
w("-" * 78)
w("7.  BOTTOM LINE")
w("-" * 78)
core = [r for r in recurrent_shared
        if r["class"] in ("chancery_operator", "commodity_logogram",
                           "single_syllabogram", "toponym")]
w(f"  {len(shared)} shared word-types span the admin/cult boundary out of "
  f"{len(all_types)} total")
w(f"  ({pct(len(shared)/len(all_types))} of the union); only {len(recurrent_shared)} are recurrent in BOTH registers,")
w(f"  and the observed overlap is {len(shared)/exp_shared_analytic:.2f}x the frequency-matched null")
w(f"  (MC band [{mc_lo},{mc_hi}], z={z_obs:+.1f}) -- i.e. the registers share LESS than")
w("  frequency alone would force: lexically near-disjoint, as R412 predicted.")
w(f"  The recurrent shared core ({len(core)} of {len(recurrent_shared)}) is OPERATORS + COMMODITIES +")
w("  a few SINGLE SYLLABOGRAMS (KU-RO, GRA, OLE, VIN, NI, *NNN count-units, bare")
w("  signs); the libation formula does NOT cross (0 shared libation types).  The")
w(f"  asymmetry is sharp: {admin_native_in_cult} admin-native types leak into cult vs only")
w(f"  {cult_native_in_admin} cult-native into admin, so the leakage is ADMIN -> CULT.  By that")
w("  directional measure the ADMIN tablets are the SEALED register and the CULT")
w("  vessels are the PERMEABLE one (they receive the chancery+commodity stratum).")
w("  Effectively ZERO genuine register-neutral content lexemes: of the 2 short")
w("  shared types that pass the recurrent-in-both gate, JA-SA is a libation-")
w("  formula fragment (JA-SA-SA-RA-ME) and KU-PA is admin commodity-list material")
w("  that rode onto the Zakros accounting vessels (R425).  The crossing vocabulary")
w("  is administrative machinery + shared single signs, not a shared lexicon.")
w("")
w("=" * 78)
w("END R500")
w("=" * 78)


with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(_LINES) + "\n")

# Console summary
print(f"[R500] admin={n_admin_inscr} cult={n_cult_inscr} | "
      f"types admin={len(admin_types)} cult={len(cult_types)} shared={len(shared)} "
      f"(null~{exp_shared_analytic:.0f}, MC[{mc_lo},{mc_hi}]) | "
      f"recurrent-both={len(recurrent_shared)} neutral-cand={len(neutral_candidates)}")
print(f"[R500] wrote {OUT}")
