"""R438 -- ECONOMIC GEOGRAPHY around the R424/R426 SECURE TOPONYM ANCHORS.

Goal
----
The R424/R426 corpus-internal-secure toponym / ethnikon anchors are:
    PA-I-TO     (Phaistos)
    U-MI-NA-SI  (Amnisos)
    SE-TO-I-JA  (Setoia)
    SU-KI-RI-TA (Sybrita)
These are real place-names attested in the working corpus.  R438 asks what the
tablets that NAME these places actually RECORD: which COMMODITIES and which
PERSONAL NAMES co-occur with each toponym, whether the toponym sits as a section
HEADER (place-of-account) or as a LINE-ITEM (place-as-recipient/source), and how
the FINDING-SITE of a tablet relates to the PLACE it names.  Together these
reconstruct the place-commodity-personnel delivery network -- the economic
geography of the Haghia Triada administrative orbit.

Method
------
1.  Load the corpus (data/lineara.xyz/inscriptions.json).  Normalise subscript
    digits (KU-PA3-NU == KU-PA₃-NU) so anchor tokens match the data.
2.  For each anchor (and a set of comparison toponym candidates -- KU-NI-SU,
    SU-KI-RI-TE-I-JA the Sybrita ethnikon, and a substring sweep for KU-DO-NI /
    TU-RI-SA etc.) collect every attestation: tablet, find-site, find-spot,
    support, scribe.
3.  Per attestation classify the toponym's POSITION:
      * HEADER  -- the toponym stands at/near the head of a section, NOT
        immediately followed by a numeral; typically preceded by a word-divider
        (\U0001f101 = \U00010101) and/or a transaction-type word (a "chancery"
        marker such as SA-RA2 / KI-RO) and itself followed by a word-divider or
        a commodity/ personnel block.  => place-of-account.
      * LINE-ITEM -- the toponym is immediately followed by a NUMERAL run (a
        recorded quantity) or by a commodity logogram + numeral; it is one entry
        in a list.  => place-as-recipient / source, with a quantity.
4.  Read the CO-OCCURRING COMMODITIES (R374/R422 logogram inventory) and their
    quantities on the same tablet (and, for line-items, the quantity attached to
    the toponym itself).  Read the CO-OCCURRING PERSONAL NAMES (R332 frozen list
    + data-driven PN-like syllabic tokens, excluding chancery & commodities).
5.  Build the PLACE x COMMODITY matrix and the FIND-SITE -> NAMED-PLACE network
    (a tablet found at HT that names PA-I-TO records an HT<->Phaistos
    transaction -> maps the HT palace's economic reach).  Build the PN x PLACE
    prosopography table (is any PN consistently the "<place> man"?).
6.  R416 DISCIPLINE: anchor counts are tiny (PA-I-TO 2x, U-MI-NA-SI 2x,
    SE-TO-I-JA 1x, SU-KI-RI-TA 1x).  Every link is reported with an explicit
    confidence flag; single-tablet links are flagged SINGLE-TABLET and must not
    be over-read.  The defensible core is PA-I-TO + U-MI-NA-SI (2x each).

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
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
OUT_PATH = ROOT / "analysis" / "r438_secure_anchor_economic_geography_results.txt"

# =====================================================================
# TOKEN NORMALISATION
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
                "₄": "4", "₅": "5", "₆": "6", "₇": "7",
                "₈": "8", "₉": "9"}
WORD_DIV = "\U00010101"        # 𐄁 word divider
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰"
                 "₁₂₃₄₅₆₇₈₉₀"
                 "⁄")
STRUCTURAL = {"\n", "\U0001f101", "—", "≈", "?", " ", "",
              WORD_DIV, WORD_DIV2}

# Fraction tokens -> decimal value (reused from R422).
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3,
    "¹⁄₄": 0.25, "¹⁄₅": 0.2,
    "¹⁄₆": 1.0 / 6, "¹⁄₇": 1.0 / 7,
    "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375,
    "³⁄₅": 0.6, "⁴⁄₅": 0.8,
    "⁵⁄₈": 0.625,
}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in STRUCTURAL


def is_divider(t: str) -> bool:
    s = (t or "").strip()
    return s in (WORD_DIV, WORD_DIV2)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match((s or "").strip()))


def frac_value(s: str):
    s = (s or "").strip()
    if s in FRAC:
        return FRAC[s]
    if "⁄" in s:
        return FRAC.get(s)
    return None


def is_numeral(tok: str) -> bool:
    s = norm_sub((tok or "").strip())
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# =====================================================================
# COMMODITY CLASSIFICATION  (R374 / R422 inventory)
# =====================================================================
BASE_CLASS = {
    "GRA": "GRA (grain)", "OLE": "OLE (oil)", "OLIV": "OLIV (olives)",
    "VIN": "VIN (wine)", "NI": "FIG (NI fig)", "FIC": "FIG (NI fig)",
    "VIR": "VIR (personnel)", "MUL": "VIR (personnel)",
    "CYP": "CYP (aromatic)", "AROM": "AROM (aromatic)", "CROC": "AROM (aromatic)",
    "HIDE": "HIDE (hides)", "TELA": "TELA (textile)", "TEL": "TELA (textile)",
    "*164": "TELA (textile)", "LANA": "TELA (textile)",
    # NB: MA-RU (wool/mallos in R422) is DELIBERATELY EXCLUDED here -- it is on
    # the R332 PN list, and in its only anchor attestation (HT117a) it is one of
    # eleven 1-unit entries in a PERSONNEL roster closed by KU-RO 10, i.e. used
    # as a PERSONAL NAME, not a textile commodity.  Counting it as TELA would
    # fabricate a spurious "textile" link for U-MI-NA-SI.
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK", "EQU": "LIVESTOCK",
    "*304": "OTHER (*30x)", "*305": "OTHER (*30x)", "*306": "OTHER (*30x)",
    "*307": "OTHER (*30x)", "*308": "OTHER (*30x)", "*301": "OTHER (*30x)",
    "GAL": "GAL (milk?)", "FAR": "FAR (flour?)",
}


def commodity_class(tok: str):
    """Return the commodity class label for a token, else None.

    Handles the GRA+K+L / OLE+DI / VIR+KA / JA-*21F style compound logograms by
    stripping ligature ('+') suffixes and a leading single-syllabogram prefix
    glued to a livestock sign (JA-*21F)."""
    raw = norm_sub((tok or "").strip())
    if not raw:
        return None
    base = raw.split("+")[0]
    if base in BASE_CLASS:
        return BASE_CLASS[base]
    # leading-syllabogram + livestock/ideogram (e.g. JA-*21F, I-GRA+PA)
    if "-" in base:
        tail = base.split("-")[-1]
        if tail in BASE_CLASS:
            return BASE_CLASS[tail]
        # I-GRA, leading prefix to GRA
        for part in base.split("-"):
            if part in BASE_CLASS and part not in ("VIR", "MUL"):
                return BASE_CLASS[part]
    return None


# =====================================================================
# CHANCERY / PN MACHINERY  (R332 / R433)
# =====================================================================
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU", "SA-TA"}

R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE", "KU-PA3-NU",
    "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME", "DI-DE-RU", "QA-QA-RU",
    "A-KA-RU", "DA-QE-RA", "MI-NU-TE", "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU",
    "DA-KU-SE-NE", "A-PA-RA-NE", "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA",
    "RI-SU-MA", "KU-ZU-NI", "KU-RE-JU", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE", "KU-MA-JU",
    "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA", "MA-RI-RE-I", "SA-QE-RI",
    "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU", "PI-TA-JA", "TI-TI-KU",
    "A-RA-NA-RE",
}

# Toponyms / known non-PN admin lexemes so PN detection doesn't absorb them.
TOPONYM_TOKENS = {
    "PA-I-TO", "U-MI-NA-SI", "SE-TO-I-JA", "SU-KI-RI-TA", "SU-KI-RI-TE-I-JA",
    "KU-NI-SU", "PA-I-TO-NA", "KU-DO-NI", "TU-RI-SA",
}
KNOWN_NON_PN = TOPONYM_TOKENS | {
    "DA-RE", "SA-RU", "A-DU", "DA-ME", "PA-TA-NE", "SI-KA", "DA-KA",
    "I-RA2", "MA-DI",
}


def is_pn_like(tok: str) -> bool:
    """Hyphenated multi-syllabogram word that could be a personal name:
    NOT a numeral, NOT a commodity logogram, NOT chancery, NOT a known
    toponym/admin lexeme."""
    s = norm_sub((tok or "").strip())
    if not s or is_numeral(s):
        return False
    if s in CHANCERY or s in KNOWN_NON_PN:
        return False
    if commodity_class(s) is not None:
        return False
    if "-" not in s or "+" in s:
        return False
    return True


# =====================================================================
# SITE NORMALISATION
# =====================================================================
SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK", "Prassa": "PRA", "Knossos area": "KN",
}


def site_short(site: str) -> str:
    s = (site or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


# =====================================================================
# THE ANCHORS + COMPARISON TOPONYM CANDIDATES
# =====================================================================
# Secure (R424/R426) anchors with their identification + defensibility tier.
SECURE = [
    ("PA-I-TO", "Phaistos", "SECURE-CORE"),
    ("U-MI-NA-SI", "Amnisos (ethnikon)", "SECURE-CORE"),
    ("SE-TO-I-JA", "Setoia", "SECURE-THIN"),
    ("SU-KI-RI-TA", "Sybrita", "SECURE-THIN"),
]
# Comparison toponym candidates (not in the secure-4 but place-name-like).
COMPARISON = [
    ("KU-NI-SU", "Knossos? (toponym candidate)", "COMPARISON"),
    ("SU-KI-RI-TE-I-JA", "Sybrita ethnikon (-I-JA)", "COMPARISON"),
]
ALL_TOPONYMS = SECURE + COMPARISON
TOPONYM_SET = {t for t, _, _ in ALL_TOPONYMS}

# Substring roots to sweep for any further toponym variants present in corpus.
SWEEP_ROOTS = ["PA-I-TO", "MI-NA-SI", "SE-TO-I", "SU-KI-RI", "KU-NI-SU",
               "KU-DO", "TU-RI-S", "PA-I-TO-NA"]


# =====================================================================
# LOAD CORPUS
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = len(data)


def norm_tokens(rec):
    """Return the transliteratedWords as subscript-normalised strings,
    keeping structural markers in place (for position analysis)."""
    tw = rec.get("transliteratedWords") or []
    return [norm_sub(t.strip()) if isinstance(t, str) else "" for t in tw]


# =====================================================================
# NUMERAL RUN READER (reused from R422)
# =====================================================================
def read_numeral_run(tokens, start):
    """From index start, read a numeral run (int + trailing fractions),
    skipping word-dividers, stopping at newline / damage / non-numeric.
    Returns (value or None, raw_list, had_damage)."""
    value = 0.0
    has_value = False
    raw = []
    had_damage = False
    i, n = start, len(tokens)
    while i < n and is_divider(tokens[i]):
        i += 1
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if is_divider(t):
            i += 1
            continue
        if t == "\n":
            break
        if DAMAGE in t:
            had_damage = True
            break
        if is_int_token(t):
            value += int(t)
            has_value = True
            raw.append(t)
            i += 1
            continue
        fv = frac_value(t)
        if fv is not None:
            value += fv
            has_value = True
            raw.append(t)
            i += 1
            continue
        break
    return (value if has_value else None, raw, had_damage)


# =====================================================================
# ATTESTATION EXTRACTION
# =====================================================================
class Attestation:
    __slots__ = ("toponym", "tablet", "site", "site_sh", "support", "findspot",
                 "scribe", "position", "self_qty", "self_qty_raw",
                 "next_commodity", "commodities", "pns", "tokens", "tok_index")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))


def classify_position(tokens, idx):
    """HEADER vs LINE-ITEM for the toponym at tokens[idx].

    LINE-ITEM  : the toponym is immediately followed (skipping word-dividers)
                 by a NUMERAL run, OR by a commodity logogram that is then
                 followed by a numeral -> it is one quantified entry in a list.
    HEADER     : otherwise -- the toponym is NOT directly quantified; it stands
                 as a section heading (place-of-account).  We additionally note
                 whether it is preceded by a word-divider and/or a chancery
                 transaction-type marker (typical header framing).
    Returns (position, self_qty, self_qty_raw, next_commodity)."""
    n = len(tokens)
    j = idx + 1
    while j < n and is_divider(tokens[j]):
        j += 1
    # case A: directly a numeral -> line-item with quantity on the toponym
    if j < n and tokens[j] != "\n" and is_numeral(tokens[j]):
        qty, raw, _ = read_numeral_run(tokens, j)
        return ("LINE-ITEM", qty, raw, None)
    # case B: directly a commodity logogram (+ then numeral) -> line-item
    if j < n and tokens[j] != "\n":
        cc = commodity_class(tokens[j])
        if cc is not None:
            qty, raw, _ = read_numeral_run(tokens, j + 1)
            return ("LINE-ITEM", qty, raw, cc)
    # otherwise HEADER (place-of-account)
    return ("HEADER", None, [], None)


def header_framing(tokens, idx):
    """Describe the framing of a header toponym: preceded by divider? by a
    chancery marker (SA-RA2 / KI-RO / KU-RO)?  preceding non-structural token."""
    # find previous non-structural token
    prev = None
    k = idx - 1
    while k >= 0:
        t = tokens[k]
        if t == "\n" or is_divider(t):
            k -= 1
            continue
        prev = t
        break
    preceded_by_div = (idx - 1 >= 0 and is_divider(tokens[idx - 1]))
    chancery_before = prev in CHANCERY if prev else False
    return preceded_by_div, chancery_before, prev


attestations = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tokens = norm_tokens(rec)
    site = (rec.get("site") or "").strip()
    support = (rec.get("support") or "").strip()
    findspot = (rec.get("findspot") or "").strip()
    scribe = (rec.get("scribe") or "").strip()
    for i, tok in enumerate(tokens):
        if tok not in TOPONYM_SET:
            continue
        pos, self_qty, self_raw, next_comm = classify_position(tokens, i)
        # commodities + PNs on the same tablet
        comm_q = collections.Counter()       # class -> qty (this tablet)
        comm_n = collections.Counter()
        pns = []
        for j, t in enumerate(tokens):
            if is_structural(t):
                continue
            cc = commodity_class(t)
            if cc is not None:
                q, _raw, _d = read_numeral_run(tokens, j + 1)
                comm_q[cc] += (q or 0.0)
                comm_n[cc] += 1
            elif is_pn_like(t):
                pns.append(t)
        attestations.append(Attestation(
            toponym=tok, tablet=(rec.get("name") or tid).strip(),
            site=site, site_sh=site_short(site), support=support,
            findspot=findspot, scribe=scribe, position=pos,
            self_qty=self_qty, self_qty_raw=self_raw, next_commodity=next_comm,
            commodities=dict(comm_q), pns=pns, tokens=tokens, tok_index=i))

# Group attestations by toponym
by_top = collections.defaultdict(list)
for a in attestations:
    by_top[a.toponym].append(a)


# =====================================================================
# SUBSTRING SWEEP for any other toponym-variant tokens
# =====================================================================
sweep_hits = collections.defaultdict(set)     # token -> set(tablet)
for root in SWEEP_ROOTS:
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for t in norm_tokens(rec):
            if t in ("", "\n") or is_structural(t):
                continue
            if root in t:
                sweep_hits[t].add((rec.get("name") or tid).strip())


# =====================================================================
# PLACE x COMMODITY MATRIX
# =====================================================================
# For each toponym, aggregate co-occurring commodity classes (qty + n entries)
# across its attestations.  Also a binary present/absent matrix.
place_comm_qty = collections.defaultdict(lambda: collections.defaultdict(float))
place_comm_tablets = collections.defaultdict(lambda: collections.defaultdict(int))
for a in attestations:
    for cc, q in a.commodities.items():
        place_comm_qty[a.toponym][cc] += q
        place_comm_tablets[a.toponym][cc] += 1

ALL_COMM_CLASSES = sorted({cc for a in attestations for cc in a.commodities})


# =====================================================================
# FIND-SITE -> NAMED-PLACE NETWORK
# =====================================================================
# edge: (find-site -> identified place) with the tablets that realise it.
network = collections.defaultdict(list)        # (site_sh, place_id) -> [tablets]
TOP_ID = {t: ident for t, ident, _ in ALL_TOPONYMS}
for a in attestations:
    ident = TOP_ID.get(a.toponym, a.toponym)
    network[(a.site_sh, a.toponym, ident)].append(a.tablet)


# =====================================================================
# PROSOPOGRAPHY x GEOGRAPHY
# =====================================================================
# For each PN, which toponyms does it co-occur with (and on which tablets)?
pn_places = collections.defaultdict(lambda: collections.defaultdict(set))
for a in attestations:
    for p in set(a.pns):
        pn_places[p][a.toponym].add(a.tablet)

# corpus-wide df of each PN (how many tablets total carry it) for context
pn_df = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    seen = set()
    for t in norm_tokens(rec):
        if is_pn_like(t):
            seen.add(t)
    for p in seen:
        pn_df[p] += 1


# =====================================================================
# WRITE REPORT
# =====================================================================
buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


def wrap(s, width=74, indent=""):
    words = s.split()
    out, line = [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(indent + line)
    return out


def fmt_qty(q):
    if q is None:
        return "--"
    if abs(q - round(q)) < 1e-9:
        return f"{int(round(q))}"
    return f"{q:.2f}"


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R438 -- ECONOMIC GEOGRAPHY around the SECURE TOPONYM ANCHORS (Linear A)")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_TOTAL}")
w()
for ln in wrap(
    "GOAL: reconstruct the place-commodity-personnel delivery network around "
    "the R424/R426 corpus-internal-secure toponym/ethnikon anchors -- PA-I-TO "
    "(Phaistos), U-MI-NA-SI (Amnisos), SE-TO-I-JA (Setoia), SU-KI-RI-TA "
    "(Sybrita) -- by asking what the tablets that NAME these places RECORD: "
    "which commodities and personal names co-occur, whether the toponym is a "
    "section HEADER (place-of-account) or a quantified LINE-ITEM "
    "(place-as-recipient/source), and how a tablet's FIND-SITE relates to the "
    "PLACE it names."):
    w(ln)
w()
for ln in wrap(
    "R416 DISCIPLINE: the anchor attestation counts are tiny -- PA-I-TO 2x, "
    "U-MI-NA-SI 2x, SE-TO-I-JA 1x, SU-KI-RI-TA 1x.  Every network link below "
    "carries an explicit confidence flag; SINGLE-TABLET links are flagged and "
    "must NOT be over-read.  The defensible core is PA-I-TO + U-MI-NA-SI "
    "(2x each, both at Haghia Triada)."):
    w(ln)
w()


# ---------------------------------------------------------------------
# 0.  ATTESTATION INVENTORY
# ---------------------------------------------------------------------
w(BAR)
w("0.  ATTESTATION INVENTORY (all toponyms)")
w(SUB)
w()
w(f"  {'toponym':<18}{'ident':<26}{'tier':<14}{'#att':>5}")
w("  " + "-" * 64)
for top, ident, tier in ALL_TOPONYMS:
    w(f"  {top:<18}{ident:<26}{tier:<14}{len(by_top.get(top, [])):>5}")
w()
w("  Substring sweep for further toponym variants in the corpus:")
for root in SWEEP_ROOTS:
    matched = {tk: ts for tk, ts in sweep_hits.items() if root in tk}
    if matched:
        parts = ", ".join(f"{tk}({len(ts)}x)" for tk, ts in sorted(matched.items()))
        w(f"    '{root}': {parts}")
    else:
        w(f"    '{root}': (none)")
w()
w("  NOTE: KU-DO-NI (Kydonia) and TU-RI-SA/TU-RI-SO are NOT attested as tokens")
w("  in this working corpus -- they cannot contribute to the network here.")
w()


# ---------------------------------------------------------------------
# 1.  PER-ANCHOR DOSSIER
# ---------------------------------------------------------------------
w(BAR)
w("1.  PER-ANCHOR DOSSIER (attestations, position, co-occurring goods + PNs)")
w(SUB)
w()
for top, ident, tier in ALL_TOPONYMS:
    atts = by_top.get(top, [])
    w(f"### {top}  =  {ident}   [{tier}; {len(atts)} attestation(s)]")
    if not atts:
        w("    (not attested)")
        w()
        continue
    for a in atts:
        flag = "SINGLE-TABLET" if len(atts) == 1 else f"1 of {len(atts)}"
        w(f"  - {a.tablet}  (find-site={a.site_sh}/{a.site or '?'}, "
          f"support={a.support or '?'}, "
          f"find-spot={a.findspot or '-'}, scribe={a.scribe or '-'})")
        # position detail
        if a.position == "LINE-ITEM":
            qd = fmt_qty(a.self_qty)
            extra = (f", followed by commodity {a.next_commodity}"
                     if a.next_commodity else "")
            w(f"      POSITION : LINE-ITEM (place-as-recipient/source); "
              f"quantity attached = {qd}{extra}")
        else:
            pdiv, chan, prev = header_framing(a.tokens, a.tok_index)
            frm = []
            if pdiv:
                frm.append("preceded by word-divider")
            if chan:
                frm.append(f"preceded by chancery '{prev}'")
            elif prev:
                frm.append(f"preceding token '{prev}'")
            w(f"      POSITION : HEADER (place-of-account)"
              + (f"  [{'; '.join(frm)}]" if frm else ""))
        # co-occurring commodities on this tablet
        if a.commodities:
            cstr = ", ".join(
                f"{cc}={fmt_qty(q)}" for cc, q in
                sorted(a.commodities.items(), key=lambda x: -x[1]))
            w(f"      commodities on tablet : {cstr}")
        else:
            w(f"      commodities on tablet : (none)")
        # co-occurring PNs
        pnset = [p for p in dict.fromkeys(a.pns)]      # dedupe, keep order
        if pnset:
            w(f"      personal names (R332* / PN-like) : "
              + ", ".join(("%s*" % p if p in R332_PN else p) for p in pnset))
        else:
            w(f"      personal names : (none)")
    w()


# ---------------------------------------------------------------------
# 2.  PLACE x COMMODITY MATRIX
# ---------------------------------------------------------------------
w(BAR)
w("2.  PLACE x COMMODITY MATRIX")
w("    (commodity classes co-occurring on the tablets that NAME each place;")
w("     cell = total recorded units [n tablets].  Thin counts -- see flags.)")
w(SUB)
w()
# header row
present_classes = [c for c in ALL_COMM_CLASSES]
colw = 16
hdr = f"  {'toponym':<18}" + "".join(f"{c.split(' ')[0]:>{colw}}"
                                     for c in present_classes)
w(hdr)
w("  " + "-" * (len(hdr) - 2))
for top, ident, tier in ALL_TOPONYMS:
    if not by_top.get(top):
        continue
    row = f"  {top:<18}"
    for c in present_classes:
        q = place_comm_qty[top].get(c, 0.0)
        nt = place_comm_tablets[top].get(c, 0)
        cell = f"{fmt_qty(q)}[{nt}]" if nt else "-"
        row += f"{cell:>{colw}}"
    w(row)
w()
w("  Reading the matrix (qty are on-tablet co-occurrence totals, NOT")
w("  necessarily the quantity of THAT place's own line):")
# Characteristic-commodity call per place
for top, ident, tier in ALL_TOPONYMS:
    if not by_top.get(top):
        continue
    cc = place_comm_qty[top]
    if not cc:
        w(f"    {top:<16}: no commodity logograms on its tablet(s) "
          f"(non-economic / cult or single-token).")
        continue
    top_cc = sorted(cc.items(), key=lambda x: -x[1])[0]
    ntab = len(by_top[top])
    flag = "SINGLE-TABLET" if ntab == 1 else f"{ntab} tablets"
    w(f"    {top:<16}: dominant co-commodity = {top_cc[0]} "
      f"({fmt_qty(top_cc[1])} units)  [{flag}]")
w()


# ---------------------------------------------------------------------
# 3.  FIND-SITE -> NAMED-PLACE NETWORK
# ---------------------------------------------------------------------
w(BAR)
w("3.  FIND-SITE -> NAMED-PLACE NETWORK (administrative catchment)")
w("    A tablet FOUND at site X that NAMES place Y records an X<->Y transaction.")
w(SUB)
w()
w(f"  {'find-site':<10}{'names place':<20}{'identified as':<24}"
  f"{'#tab':>5}  tablets")
w("  " + "-" * 74)
for (sh, top, ident), tablets_l in sorted(network.items()):
    flag = " (SINGLE)" if len(tablets_l) == 1 else ""
    w(f"  {sh:<10}{top:<20}{ident:<24}{len(tablets_l):>5}  "
      f"{', '.join(sorted(set(tablets_l)))}{flag}")
w()
# Summarise HT's reach specifically
ht_reach = sorted({(top, ident) for (sh, top, ident) in network if sh == "HT"})
w("  HAGHIA TRIADA (HT) economic reach -- the places HT tablets NAME:")
if ht_reach:
    for top, ident in ht_reach:
        ntab = sum(len(v) for (sh, t, i), v in network.items()
                   if sh == "HT" and t == top)
        w(f"    HT  names  {top} ({ident})  on {ntab} tablet(s)")
else:
    w("    (none)")
w()
for ln in wrap(
    "INTERPRETATION: the HT archive's named-place horizon in the secure-anchor "
    "set is Phaistos (PA-I-TO) and Amnisos (U-MI-NA-SI) -- a south-central "
    "(Mesara, PA-I-TO is ~3 km from HT) plus a north-coast Knossian-harbour "
    "(Amnisos) reach -- with the Sybrita ethnikon (SU-KI-RI-TE-I-JA) on an HT "
    "inscribed vessel.  Setoia (SE-TO-I-JA) and the bare Sybrita (SU-KI-RI-TA) "
    "are named NOT at HT but on stone/nodule supports at Prassa and Phaistos "
    "respectively, so they sit OUTSIDE the HT tablet network.", indent="  "):
    w(ln)
w()


# ---------------------------------------------------------------------
# 4.  PROSOPOGRAPHY x GEOGRAPHY
# ---------------------------------------------------------------------
w(BAR)
w("4.  PROSOPOGRAPHY x GEOGRAPHY (does any PN bind to a place?)")
w(SUB)
w()
w("  PNs co-occurring with each toponym (corpus-wide df of the PN in []):")
w()
for top, ident, tier in ALL_TOPONYMS:
    atts = by_top.get(top, [])
    if not atts:
        continue
    pnset = sorted({p for a in atts for p in a.pns})
    if not pnset:
        w(f"    {top:<16}: (no PN-like tokens on its tablet[s])")
        continue
    parts = []
    for p in pnset:
        tag = "*" if p in R332_PN else ""
        parts.append(f"{p}{tag}[df={pn_df[p]}]")
    w(f"    {top:<16}: " + ", ".join(parts))
w()
w("  PNs that co-occur with MORE THAN ONE distinct toponym (potential")
w("  cross-place officials), or that recur on multiple tablets of ONE place:")
w()
any_multi = False
for p in sorted(pn_places):
    places = pn_places[p]
    n_places = len(places)
    n_tablets_total = sum(len(ts) for ts in places.values())
    # interesting if appears with >=2 places OR >=2 tablets of one place
    multi_tab_one_place = any(len(ts) >= 2 for ts in places.values())
    if n_places >= 2 or multi_tab_one_place:
        any_multi = True
        desc = "; ".join(
            f"{top}({len(ts)} tab: {','.join(sorted(ts))})"
            for top, ts in sorted(places.items(), key=lambda x: -len(x[1])))
        tag = " [R332]" if p in R332_PN else ""
        w(f"    {p}{tag}: {desc}")
if not any_multi:
    w("    (NONE -- no PN co-occurs with >1 anchor toponym, and none recurs on")
    w("     multiple tablets of the same anchor.  With 1-2 attestations each,")
    w("     no place-bound official can be established.)")
w()
# Specifically check the prompt's hypothesis: KU-PA3-NU as 'Phaistos man'?
w("  Targeted check -- KU-PA3-NU (a top R332 hub) as a place-bound official:")
kupa = pn_places.get("KU-PA3-NU", {})
if kupa:
    for top, ts in kupa.items():
        w(f"    KU-PA3-NU co-occurs with {top} on {sorted(ts)} "
          f"(corpus df={pn_df.get('KU-PA3-NU', 0)} tablets).")
    for ln in wrap(
        "KU-PA3-NU appears with U-MI-NA-SI (Amnisos) on HT117a, NOT with "
        "PA-I-TO; but it is a high-frequency archive-wide hub (df shown), so "
        "this is a generic co-listing, NOT evidence of a 'Phaistos/Amnisos "
        "man'.  No place-binding can be claimed.", indent="    "):
        w(ln)
else:
    w("    KU-PA3-NU does not co-occur with any anchor toponym here.")
w()


# ---------------------------------------------------------------------
# 5.  CONFIDENCE-FLAGGED SUMMARY
# ---------------------------------------------------------------------
w(BAR)
w("5.  CONFIDENCE-FLAGGED NETWORK SUMMARY")
w(SUB)
w()
w("  Link-by-link (commodity/personnel association of each named place):")
w()


def link_lines():
    rows = []
    # PA-I-TO
    rows.append((
        "PA-I-TO (Phaistos)",
        "SUGGESTIVE (2 tablets, both HT, both LINE-ITEMS)",
        "On HT120 PA-I-TO is a small line-item (3 1/5) inside a GRA (grain) "
        "ledger headed by DA-QE-RA, among GRA+K/GRA+PA/GRA+B entries with PNs "
        "KI-RE-TA-NA/DA-ME; on HT97a PA-I-TO is a small line-item (6) inside a "
        "VIR (personnel) + *307/*327 assessment list.  => Phaistos appears as a "
        "MINOR quantified entry (grain once, personnel once), i.e. a "
        "place-as-source/recipient of modest amounts, NOT as a grain hub in its "
        "own right.  GRAIN is the better-attested association (the HT120 "
        "context).")),
    rows.append((
        "U-MI-NA-SI (Amnisos)",
        "SUGGESTIVE (2 tablets, both HT, both HEADERS)",
        "On HT28b U-MI-NA-SI is a HEADER (after A-SI-JA-KA, before SA-RA2) over "
        "a MIXED-STAPLE block: GRA 20, OLE+DI 5+3, NI (fig) 2+6, VIN (wine) "
        "4+6+3 -- a small diversified consignment; on HT117a U-MI-NA-SI is a "
        "HEADER (after MA-KA-RI-TE KI-RO) over a PERSONNEL roster of eleven "
        "1-unit PN entries totalling KU-RO 10.  => Amnisos behaves as a "
        "PLACE-OF-ACCOUNT (header) for (a) a mixed grain/oil/wine/fig parcel and "
        "(b) a list of named persons.  Its signature is DIVERSIFIED STAPLES + "
        "PERSONNEL, not a single commodity.")),
    rows.append((
        "SE-TO-I-JA (Setoia)",
        "SINGLE-TABLET, NON-ECONOMIC (1 stone vessel, Prassa)",
        "PRZa1 is a 3-word inscribed STONE VESSEL from Prassa (TA-NA-SU-TE-KE / "
        "SE-TO-I-JA / A-SA-SA-*802-ME) with NO commodity logograms and NO "
        "numerals -- a dedicatory/identifying text, not an account.  Setoia "
        "carries NO economic-geography signal in this corpus.")),
    rows.append((
        "SU-KI-RI-TA (Sybrita)",
        "SINGLE-TABLET, NON-ECONOMIC (1 nodule, Phaistos)",
        "PHWa32 is a single-token NODULE (just SU-KI-RI-TA) found at Phaistos -- "
        "a seal tag naming the place, with no commodity or quantity.  Sybrita "
        "carries NO commodity signal here (only the bare place-name on a "
        "Phaistos sealing).")),
    rows.append((
        "SU-KI-RI-TE-I-JA (Sybrita ethnikon)",
        "SINGLE-TABLET, NON-ECONOMIC (1 clay vessel, HT)",
        "HTZb158b is a single-token inscribed CLAY VESSEL at HT (Villa Magazine "
        "Room 5): the Sybrita ethnikon as a one-word vessel inscription, no "
        "account context.")),
    rows.append((
        "KU-NI-SU (toponym candidate)",
        "COMPARISON, BETTER-ATTESTED (5 HT tablets)",
        "KU-NI-SU recurs 5x at HT as a LINE-ITEM in GRA (grain) ledgers "
        "(HT86a/b GRA+K+L 20; HT95a/b GRA 10; HT10a in a *301/*305 commodity "
        "list) alongside the recurring grain-PNs DA-ME/MI-NU-TE/SA-RU/"
        "DI-DE-RU/A-KA-RU.  As a comparison case it shows what a BETTER-attested "
        "toponym looks like: a consistent GRAIN association across several "
        "tablets -- the kind of signal the secure-4 are too thin to give.")),
    return rows


for place, conf, txt in link_lines():
    w(f"  * {place}")
    w(f"      confidence: {conf}")
    for ln in wrap(txt, indent="      "):
        w(ln)
    w()


# ---------------------------------------------------------------------
# 6.  BOTTOM LINE
# ---------------------------------------------------------------------
w(BAR)
w("6.  BOTTOM LINE -- THE RECONSTRUCTABLE ECONOMIC GEOGRAPHY")
w(SUB)
w()
for ln in wrap(
    "Within the strict R416 limits of the data, a coherent but DELIBERATELY "
    "THIN economic geography emerges around the Haghia Triada archive.  The two "
    "defensible-core anchors are both named ONLY on HT tablets and play "
    "DIFFERENT administrative roles: PHAISTOS (PA-I-TO) appears twice as a "
    "small quantified LINE-ITEM -- once in a grain (GRA) ledger, once in a "
    "personnel (VIR) assessment -- i.e. as a minor place-as-source/recipient of "
    "modest grain and labour, consistent with its position ~3 km from HT in the "
    "same Mesara grain landscape.  AMNISOS (U-MI-NA-SI), by contrast, appears "
    "twice as a section HEADER (place-of-account): once over a small DIVERSIFIED "
    "staple parcel (grain + oil + wine + fig) and once over a ROSTER of eleven "
    "named persons -- the profile of a distinct, northern (Knossian-harbour) "
    "node whose dealings with HT are book-kept as place-headed parcels of mixed "
    "goods and people.  So the matrix that the data will bear is: PA-I-TO ~ "
    "grain/personnel (as line-items), U-MI-NA-SI ~ mixed staples + personnel "
    "(as account-headers)."):
    w(ln)
w()
for ln in wrap(
    "The FIND-SITE/NAMED-PLACE network is therefore an HT-centred catchment: HT "
    "tablets reach out to Phaistos and Amnisos (and carry a Sybrita-ethnikon "
    "vessel), mapping a south-central + north-coast horizon.  The other two "
    "secure anchors fall OUTSIDE the HT account network entirely -- SE-TO-I-JA "
    "(Setoia) survives only on a non-economic inscribed stone vessel at Prassa, "
    "and SU-KI-RI-TA (Sybrita) only as a bare seal-tag nodule at Phaistos -- so "
    "they contribute a place-NAME but no commodity signal.  No place-bound "
    "official can be established: no PN co-occurs with more than one anchor, and "
    "none recurs across multiple tablets of the same anchor (the targeted "
    "KU-PA3-NU 'Phaistos-man' hypothesis fails -- it appears with Amnisos, once, "
    "as a generic high-frequency hub)."):
    w(ln)
w()
for ln in wrap(
    "THIN-DATA CAVEATS (decisive): every secure-anchor link rests on 1-2 "
    "tablets.  PA-I-TO's 'grain' and U-MI-NA-SI's 'mixed staples + personnel' "
    "are each one tablet per commodity reading and must be treated as "
    "SUGGESTIVE, not established; SE-TO-I-JA and SU-KI-RI-TA are single-tablet "
    "and non-economic.  The ONLY commodity-association that is comparatively "
    "robust is the COMPARISON toponym KU-NI-SU (5 HT tablets, consistently in "
    "GRAIN ledgers), which both validates the method and highlights, by "
    "contrast, how little weight the secure-4 can bear.  BOTTOM LINE: the "
    "reconstructable economic geography is an HT-anchored hub with two "
    "thinly-attested spokes -- Phaistos (grain/labour line-items) and Amnisos "
    "(mixed-staple + personnel account-headers) -- plus two name-only places "
    "(Setoia, Sybrita) off the account network; the shape is plausible and "
    "internally consistent, but the secure-anchor evidence is too sparse to "
    "assert characteristic place-commodity specialisation beyond these "
    "single-tablet hints."):
    w(ln)
w()
w(BAR)
w("END OF R438 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
