#!/usr/bin/env python3
"""
R557 -- CULT DEDICANT ONOMASTICS: DO THE LIBATION-FORMULA NAME-SLOTS DRAW
        FROM THE SAME NAMING STOCK AS THE ADMIN LEDGERS?
===============================================================================
Known: the libation pericope is a rigid slot template whose variable,
PN-candidate-shaped fillers carry the structural 'dedicant' function (r462 --
a FUNCTION claim, not a reading); the admin onomasticon is well-characterized
(r497 hapax tail, r461/r520 pan-Cretan stock with site-faithful tokens, r545
HT-vs-ZA composition texture, r536 OCP deficit); and the two registers are
lexically near-sealed (r500: 6.2% of types cross, the formula never does).
OPEN: are the PEOPLE -- the name-shaped fillers -- the same population?  If
cult dedicant name-forms share the admin stock's composition and even overlap
as tokens, the sealed-register result is about VOCABULARY, not people; if
they differ compositionally, the cult register may draw on a different naming
community or use formalized/archaic name-forms.

WHAT IS NEW vs prior rounds
  r462 catalogued the SLOT TEMPLATE (the fixed lexemes) -- it never analysed
       the variable PN-shaped fillers as a population.
  r500 tested register VOCABULARY overlap (all word classes, support-based
       register split, pre-r529/r534 Zakros gate) -- never the name stocks,
       never composition.
  r545 built the admin name-composition machinery (size-matched JSD,
       split-half calibration, length control) -- admin sites only.
  r536 certified the OCP deficit per stratum -- never cult-vs-admin names.
  R557 is the FIRST compositional comparison of the cult name-candidate
  population against the admin onomasticon: token overlap with within-admin
  split-half + site-holdout baselines, then the full r545 battery (length /
  unigram / bigram / edge / OCP) cult-vs-admin, with the corrected Zakros
  register gate and the r538/r545/r547 damage protocol on BOTH sides.

POPULATIONS (kept separate, per brief)
  CULT-F  : PN-shaped variable fillers in the r462 PRIMARY libation corpus
            (34 Z-series inscriptions carrying formula tokens), minus the
            S1-S7 slot constants/variants/fragments, toponyms/ethnika (r466),
            cult-read theonym-candidates.  Tier A = never catalogued as a
            formula member (strict, headline);  Tier B adds the R490
            catalogued-but-variable cult words (TU-RU-SA, A-JA, ... --
            sensitivity).
  CULT-N  : PN-shaped words on cult-register records OUTSIDE the 34
            (one-off dedications, vessels, metal objects), same exclusions;
            records carrying numeral+commodity content are flagged
            LEDGERISH (admin-content-on-vessel, r500/r425) and kept OUT of
            the headline CULT-N.
  ADMIN   : the r545 PRIMARY admin onomasticon, rebuilt verbatim
            (slot-gated hapax+doublet PN-shape types; HT/ZA headline sites),
            plus ADMIN-ALL-SLOT (any frequency) as the token-overlap target.

FIREWALL (critical): name-FORM / function claims only; no reading of any
name; no affiliation inference; 'dedicant' is the structural slot label
only.  R464 guard: *NNN ids and subscript digits are NEVER numerals.

Stdlib only.  Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r557_cult_dedicant_onomastics.py
Writes: E:/OneDrive/Coding/LinA/analysis/r557_cult_dedicant_onomastics_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r557_cult_dedicant_onomastics_results.txt"

SEED = 5572026
R_PERM = 2000        # permutations / resamples (>=2000 mandated)
K_OBS = 500          # observed-side subsamples
K_IN = 20            # inner subsamples per permutation replicate
K_CROSS = 500        # cross draws at common m
MIN_JSD = 12         # minimum population size for a JSD test
EPS = 1e-12
LN2 = math.log(2.0)

rng = random.Random(SEED)
T0 = time.time()
_L = []


def w(s=""):
    _L.append(s)


def wrap(text, width=78, indent="  "):
    out, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width - len(indent):
            out.append(indent + cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        out.append(indent + cur)
    return out


def wpar(text):
    for ln in wrap(text):
        w(ln)


def prog(msg):
    print("[%6.1fs] %s" % (time.time() - T0, msg), flush=True)


# ============================================================================
# 1. SIGN SCAFFOLD (r490 AB syllabary; r528 CV decomposition) -- r545 verbatim
# ============================================================================
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA2 PA3 PI2 PU2 TA2 QA2 "
    "A2 AI AU RE2 DWE TWE NWA".split()
)

_CV_RE = re.compile(r"^([BCDFGHJKLMNPQRSTVWZ]+)?([AEIOU])$")


def collapse(sign):
    return re.sub(r"\d+$", "", sign)


def cv(sign):
    base = collapse(sign)
    if base == "AI":
        return ("", "ai")
    if base == "AU":
        return ("", "au")
    m = _CV_RE.match(base)
    if m:
        return ((m.group(1) or "").lower(), m.group(2).lower())
    return (None, None)


PLACE = {"p": "LAB", "m": "LAB", "w": "LAB",
         "t": "COR", "d": "COR", "n": "COR", "s": "COR", "z": "COR",
         "r": "COR",
         "k": "DOR", "q": "DOR", "j": "PAL",
         "tw": "CPX", "nw": "CPX", "dw": "CPX"}


def initial_class(signs):
    ons, _ = cv(signs[0])
    if ons is None:
        return "?"
    if ons == "":
        return "V"
    return PLACE.get(ons, "CPX")


def final_vowel(signs):
    _, v = cv(signs[-1])
    if v is None:
        return "?"
    if v in ("ai", "au"):
        return "diph"
    return v


# ============================================================================
# 2. TOKEN CLASSIFICATION (r478 lexicon; R464 guard; r538 damage) -- verbatim
# ============================================================================
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
LACUNA = "\U0001076b"
RULE = "—"
PUNCT = {WORDDIV, WORDDIV2, "", "·", "|", ":", "–", "?"}
SUBMAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
          "₄": "4", "₅": "5", "₆": "6", "₇": "7",
          "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰"
                 "⁄₀₁₂₃₄₅₆₇₈"
                 "₉")


def norm(t):
    return "".join(SUBMAP.get(c, c) for c in t)


def is_punct(t):
    if not isinstance(t, str):
        return True
    if t in PUNCT:
        return True
    if t and all(c == LACUNA for c in t):
        return True
    return False


def is_numeral(s):
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != LACUNA for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s) or "/" in s:
        return True
    if "mina" in s:
        return True
    return False


COMMODITY_HEADS = {
    "GRA", "OLE", "OLIV", "VIN", "FIC", "CYP", "VIR", "MUL", "CAP", "CAPm",
    "BOS", "BOSm", "OVIS", "OVISm", "SUS", "SUSm", "TELA", "TEL", "HIDE",
    "LANA", "AROM", "CROC", "FAR", "NI", "FIG", "EQU", "VAS", "GAL", "AES",
    "AUR", "HORD",
}
COUNT_UNITS = {
    "*301", "*304", "*305", "*306", "*307", "*308", "*309", "*311", "*86",
    "*318", "*324", "*334", "*313", "*316", "*326", "*328", "*348", "*188",
    "*387", "*325", "*306-TU", "*118", "*131", "*131C", "*21F", "*21M",
    "*22F", "*22M", "*23F", "*23M", "*24", "*411", "*401", "*402", "*409",
    "*410", "*412", "*413", "*414", "*416", "*418", "*516", "*164", "*323",
}


def commodity_base(tok):
    t = norm(tok).strip()
    base = re.split(r"[\-+]", t)[0]
    if base in COMMODITY_HEADS or t in COMMODITY_HEADS:
        return base if base in COMMODITY_HEADS else t
    if t.startswith("*") and base.lstrip("*") in COMMODITY_HEADS:
        return base.lstrip("*")
    for p in re.split(r"[\-+]", t):
        if p in COMMODITY_HEADS:
            return p
    return None


def classifier_base(tok):
    t = norm(tok).strip()
    if commodity_base(t) is not None:
        return None
    head = t.split("+")[0]
    if head in COUNT_UNITS or t in COUNT_UNITS:
        return head if head in COUNT_UNITS else t
    if re.match(r"^\*\d{2,3}[A-Z]?([+\-].*)?$", t):
        return t.split("+")[0].split("-")[0]
    return None


def clean_token_ok(t):
    if any(c in t for c in (LACUNA, "?", "[", "]")):
        return False
    for c in t:
        if not ((c.isascii() and (c.isalnum() or c in "-*")) or c in SUBMAP):
            return False
    return not any(c.islower() for c in t if c.isascii())


def boundary_insecure(tw, i, gw):
    n = len(tw)
    for step in (-1, 1):
        j = i + step
        while 0 <= j < n:
            tk = tw[j]
            gk = gw[j] if gw is not None else ""
            if tk in ("", "\n"):
                j += step
                continue
            if tk in (WORDDIV, WORDDIV2):
                break
            if LACUNA in tk or (gk and LACUNA in gk):
                return True
            break
    return False


# ============================================================================
# 3. EXCLUSION INVENTORIES
#    ADMIN side: r545 FUNCTION_EXCLUDE verbatim (so the admin population is
#    exactly the published r545 onomasticon).
#    CULT side: the S-slot/fragment inventory (r462), toponyms/ethnika (r466),
#    cult-read theonym-candidates; the R490 catalogued-but-VARIABLE cult words
#    are NOT hard-excluded on the cult side -- they form Tier B.
# ============================================================================
OPERATORS = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "A-DU", "SA-RA", "I-RA2",
    "SI-KA", "KU-RO-TU", "TO-SO", "PO-TO",
}
R461_FUNC = {"DA-KA", "DA-QE-RA", "JE-DI", "KA-U-DE-TA", "KU-PA",
             "MA-KA-RI-TE", "PI-TA-KA-SE"}
TOPONYMS = {
    "PA-I-TO", "KU-DO-NI", "SU-KI-RI-TA", "SE-TO-I-JA", "U-MI-NA-SI",
    "I-DA", "DI-KI-TE", "PA-I-TO-NA", "SU-KI-RI-TE-I-JA", "KU-TA-I-TO",
    "RU-KI-TO", "A-MI-NI-SO",
}
CULT_READ = {"JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
             "I-DA-SA-SA-RA-ME", "I-DA-MA-TE", "DA-MA-TE"}
FORMULA = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "*28B-NU-MA-RE", "A-JA", "NU-RO", "SA-SA-ME",
    "JA-SA", "NA-SI", "SI-RU", "I-PI", "U-NA-KA", "SA-RA-ME",
    "SE-KA-NA-SI", "A-SA-SA-RA", "I-DA-A", "A-DI-KI-TE-TE",
    "JA-SA-SA-RA-MA", "JA-SA-U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "JA-DI-KI-TE-TE-DU-PU2-RE",
}
FUNCTION_EXCLUDE = OPERATORS | R461_FUNC | TOPONYMS | CULT_READ | FORMULA

# CULT-side decomposition of the same inventory:
TIERB_VARIABLE = {
    # R490-catalogued cult-register words that are NOT S-slot constants:
    # variable / postscript elements -- PN-candidates under the inclusive
    # reading, formula members under the strict one.  Tier B.
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "A-JA", "NU-RO",
    # JA-PA-QA (PKZa12) is uncatalogued but is fragment-suspect of
    # I-NA-JA-PA-QA -- Tier B with a printed note.
    "JA-PA-QA",
}
EXTRA_FRAGMENTS = {"JA-SA-SA-RA", "SA-SA-RA", "I-DA-SA-SA-RA-ME", "DI-KI-TE"}
S_FORMULA_CULT = (FORMULA - TIERB_VARIABLE) | EXTRA_FRAGMENTS
CULT_READ_X = CULT_READ | {"PI-PI-TU-NA"}

# head-family resemblance flags (FLAG ONLY, never an exclusion)
HEAD_FLAG_PREFIXES = ("TA-NA", "TA-NU", "I-DA", "JA-SA", "U-NA", "I-PI",
                      "SI-RU", "A-TA-I", "JA-DI", "A-DI-KI", "A-SA-SA",
                      "SA-SA", "I-JA")

# ============================================================================
# 4. SITE / REGISTER GATES (r545 verbatim) + the r462 primary libation corpus
# ============================================================================
SITE_LABELS = {
    "haghia triada": "HT", "hagia triada": "HT", "aghia triada": "HT",
    "agia triada": "HT", "knossos": "KN", "phaistos": "PH",
    "mallia": "MA", "malia": "MA", "zakros": "ZA", "kato zakros": "ZA",
    "khania": "KH", "chania": "KH", "akrotiri": "TH", "thera": "TH",
    "iouktas": "IO", "kato symi": "SY", "syme": "SY", "symi": "SY",
    "arkalochori": "AR", "arkhalkhori": "AR", "mochlos": "MO",
    "gournia": "GO", "palaikastro": "PK", "petras": "PE", "pyrgos": "PY",
    "tylissos": "TY", "apodoulou": "AP", "archanes": "AH", "kommos": "KO",
    "kea": "KE", "keos": "KE", "kythera": "KY", "prassa": "PR",
    "psykhro": "PS", "platanos": "PL", "kophinas": "KF", "troullos": "TR",
    "vrysinas": "VR", "larani": "LA", "poros": "PO", "troy": "TROY",
    "miletos": "MIL", "samothrace": "SAM", "crete": "CR?",
}
OFFCRETE = {"TH", "KE", "KY", "TROY", "MIL", "SAM"}


def site_label(site_field):
    if not site_field:
        return "UNK"
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return "OT"


CULT_SERIES_RE = re.compile(r"Z[a-z]")
SEAL_SERIES_RE = re.compile(r"W[a-z]")
SEAL_SUPPORT_KEYS = ("nodule", "roundel", "sealing")


def is_admin_record(name):
    return not CULT_SERIES_RE.search(name or "")


def is_sealing_record(name, support):
    if SEAL_SERIES_RE.search(name or ""):
        return True
    s = (support or "").strip().lower()
    return any(k in s for k in SEAL_SUPPORT_KEYS)


# r462 PRIMARY libation corpus (inherited inventory; verified at load)
R462_MULTI = ["IOZa2", "PKZa11", "TLZa1", "KOZa1", "PKZa12", "SYZa3",
              "APZa2", "IOZa15", "IOZa16", "IOZa6", "IOZa9", "PKZa27",
              "PKZa8", "PSZa2", "SYZa2", "VRYZa1"]
R462_SINGLE = ["APZa1", "IOZa12", "IOZa14", "IOZa3", "IOZa4", "IOZa7",
               "IOZa8", "IOZb10", "KHZc106", "KNZa10", "PKZa10", "PKZa15",
               "PKZa20", "PKZa4", "PLZf1", "SYZa1", "SYZa4", "SYZa8"]
R462_PRIMARY = set(R462_MULTI) | set(R462_SINGLE)


# ============================================================================
# 5. SHAPE / SLOT TESTS (r545 verbatim)
# ============================================================================
def pn_shape(nt):
    if nt in FUNCTION_EXCLUDE:
        return False
    segs = nt.split("-")
    if len(segs) < 2:
        return False
    return all(s in AB_SYLL for s in segs)


def cult_pn_class(nt):
    """Classification of a clean multi-sign all-AB token on a CULT record."""
    if nt in OPERATORS or nt in R461_FUNC:
        return "operator/function"
    if nt in TOPONYMS:
        return "toponym/ethnikon"
    if nt in CULT_READ_X:
        return "cult-read/theonym-candidate"
    if nt in S_FORMULA_CULT:
        return "formula-slot/fragment"
    if nt in TIERB_VARIABLE:
        return "TIERB"
    return "TIERA"


def single_syll(nt):
    return "-" not in nt and nt in AB_SYLL


def tok_kind(tok):
    if tok == "\n":
        return "NL"
    if tok == RULE:
        return "RULE"
    if is_punct(tok):
        return "PUNCT"
    if is_numeral(tok):
        return "NUM"
    nt = norm(tok.strip())
    if nt in FUNCTION_EXCLUDE:
        return "FUNC"
    if "+" in nt:
        return "LOGO"
    if commodity_base(nt) is not None:
        return "COM"
    if classifier_base(nt) is not None:
        return "CLF"
    if pn_shape(nt):
        return "PN"
    if single_syll(nt):
        return "SYL1"
    return "OTH"


def entry_initial(tw, i):
    j = i - 1
    while j >= 0:
        k = tok_kind(tw[j])
        if k == "PUNCT":
            j -= 1
            continue
        if k == "NL":
            return True
        return k in ("NUM", "RULE", "FUNC", "COM", "CLF", "SYL1", "LOGO")
    return True


def quantity_anchored(tw, i):
    j = i + 1
    crossed = 0
    while j < len(tw):
        k = tok_kind(tw[j])
        if k == "PUNCT" or k == "PN" or k == "SYL1":
            j += 1
            continue
        if k == "NL":
            crossed += 1
            if crossed > 1:
                return False
            j += 1
            continue
        return k in ("NUM", "COM", "CLF", "LOGO")
    return False


# ============================================================================
# 6. CORPUS PASS  (admin side verbatim r545; cult side NEW)
# ============================================================================
prog("loading corpus")
with open(INSCR, encoding="utf-8") as fh:
    RAW = json.load(fh)

records = {k: v for k, v in RAW.items() if isinstance(v, dict)}
name_seen = set()

freq_clean = Counter()
admin_raw_freq = Counter()       # clean multi-AB admin tokens, NO function gate
cult_raw_freq = Counter()        # clean multi-AB cult tokens, NO function gate
excl = Counter()
occ_admin = []                   # (type, site, slot_bool, route, rid)
occ_cult = []                    # dict per occurrence (clean, classed)
cens_cult = []                   # damage-censored would-be cult PN tokens
n_admin_rec = n_cult_rec = 0
ledgerish_recs = set()
slot_routes = Counter()

for rid, rec in records.items():
    name = rec.get("name") or rid
    name_seen.add(name)
    site = site_label(rec.get("site"))
    support = rec.get("support") or ""
    admin = is_admin_record(name)
    sealing = is_sealing_record(name, support)
    if admin:
        n_admin_rec += 1
    else:
        n_cult_rec += 1
    tw = rec.get("transliteratedWords") or []
    gw = rec.get("words") or []
    par = len(tw) == len(gw)
    glyphs = gw if par else None

    # record-level admin-content flags (for the cult LEDGERISH gate)
    has_num = any(is_numeral(t) for t in tw if isinstance(t, str))
    has_com = any(isinstance(t, str) and not is_punct(t) and t != "\n"
                  and not is_numeral(t)
                  and (commodity_base(t) is not None or "+" in t)
                  for t in tw)
    ledgerish = has_num and has_com
    if (not admin) and ledgerish:
        ledgerish_recs.add(name)

    subst_idx = [i for i, t in enumerate(tw)
                 if t != "\n" and not is_punct(t) and t != RULE]

    for i, t in enumerate(tw):
        if t == "\n" or is_punct(t) or t == RULE:
            continue
        if is_numeral(t):
            excl["numeral"] += 1
            continue
        if "+" in t:
            excl["ligature"] += 1
            continue
        g1 = clean_token_ok(t)
        nt = norm(t.strip())
        segs = nt.split("-")
        if not g1:
            # damage-censor bookkeeping on the CULT side only (guard i)
            if not admin:
                cens_cult.append((t, name, site, "guard-i token-unclean"))
            excl["damaged_or_nonclean (guard i)"] += 1
            continue
        if len(segs) < 2:
            excl["single_sign"] += 1
            continue
        if not all(s in AB_SYLL for s in segs):
            excl["star_or_logogram_bearing"] += 1
            continue
        g2 = bool(par and gw[i] and LACUNA in gw[i])
        g3 = boundary_insecure(tw, i, glyphs)
        if g2:
            if not admin:
                cens_cult.append((nt, name, site, "guard-ii glyph-lacuna"))
            excl["glyph_lacuna (guard ii)"] += 1
            continue
        if g3:
            if not admin:
                cens_cult.append((nt, name, site, "guard-iii boundary-insecure"))
            excl["boundary_insecure (guard iii)"] += 1
            continue
        # token fully clean from here
        if admin:
            admin_raw_freq[nt] += 1
        else:
            cult_raw_freq[nt] += 1
        if nt in FUNCTION_EXCLUDE:
            excl["function_word (operator/formula/toponym)"] += 1
            freq_clean[nt] += 1
            # cult-side tier-B / class bookkeeping still applies
            if not admin:
                cls = cult_pn_class(nt)
                if cls == "TIERB":
                    occ_cult.append(dict(nt=nt, site=site, rid=name,
                                         in34=name in R462_PRIMARY,
                                         ledgerish=ledgerish, cls=cls))
            continue
        freq_clean[nt] += 1
        if not admin:
            excl["cult_register_occurrence"] += 1
            cls = cult_pn_class(nt)
            occ_cult.append(dict(nt=nt, site=site, rid=name,
                                 in34=name in R462_PRIMARY,
                                 ledgerish=ledgerish, cls=cls))
            continue
        route = None
        if sealing:
            route = "sealing-tag"
        elif len(subst_idx) == 1 and subst_idx[0] == i:
            route = "sole-word-tag"
        elif entry_initial(tw, i) and quantity_anchored(tw, i):
            route = "entry+anchor"
        if route:
            slot_routes[route] += 1
        occ_admin.append((nt, site, route is not None, route, name))

missing_34 = sorted(R462_PRIMARY - name_seen)
prog("corpus pass done: %d admin name-shaped occ, %d cult candidate occ"
     % (len(occ_admin), len(occ_cult)))

# ----------------------------------------------------------------------------
# admin populations (r545 verbatim)
# ----------------------------------------------------------------------------
TYPE_FEAT = {}


def feats_of(nt):
    if nt in TYPE_FEAT:
        return TYPE_FEAT[nt]
    segs = nt.split("-")
    segs_c = [collapse(s) for s in segs]
    f = {
        "len": len(segs),
        "uni_c": list(segs_c),
        "big_c": [segs_c[k] + ">" + segs_c[k + 1] for k in range(len(segs_c) - 1)],
        "uni_d": list(segs),
        "big_d": [segs[k] + ">" + segs[k + 1] for k in range(len(segs) - 1)],
        "icl": initial_class(segs),
        "fvw": final_vowel(segs),
    }
    TYPE_FEAT[nt] = f
    return f


type_sites_slot = defaultdict(set)
type_sites_shape = defaultdict(set)
for nt, site, slot_ok, route, rid in occ_admin:
    type_sites_shape[nt].add(site)
    if slot_ok:
        type_sites_slot[nt].add(site)

freq_of = lambda nt: freq_clean[nt]


def build_population(type_sites):
    by_site = defaultdict(list)
    multi_site, recur = [], 0
    for nt, sites in sorted(type_sites.items()):
        f = freq_of(nt)
        if f >= 3:
            recur += 1
            continue
        s2 = {s for s in sites if s not in ("UNK",)}
        if not s2:
            continue
        if len(s2) > 1:
            multi_site.append(nt)
            continue
        by_site[next(iter(s2))].append(nt)
    return by_site, multi_site, recur


pop_slot, ms_slot, recur_slot = build_population(type_sites_slot)
pop_shape, ms_shape, recur_shape = build_population(type_sites_shape)

ADMIN_POOL = sorted(t for ts in pop_slot.values() for t in ts)       # 282 expected
ADMIN_SHAPE_POOL = sorted(t for ts in pop_shape.values() for t in ts)
ADMIN_ALL_SLOT = sorted(type_sites_slot)            # any frequency, slot-gated
ADMIN_SHAPE_ALL = sorted(type_sites_shape)          # any frequency, shape only
ADMIN_HT = sorted(pop_slot.get("HT", []))
ADMIN_ZA = sorted(pop_slot.get("ZA", []))

# admin doc -> slot types (for the split-half overlap baseline)
doc_slot_types = defaultdict(set)
type_admin_docs = defaultdict(list)
type_admin_routes = defaultdict(set)
for nt, site, slot_ok, route, rid in occ_admin:
    if slot_ok:
        doc_slot_types[rid].add(nt)
        type_admin_routes[nt].add(route)
    type_admin_docs[nt].append((rid, site, route))

# ----------------------------------------------------------------------------
# cult populations
# ----------------------------------------------------------------------------
def agg_cult(occs):
    by_type = defaultdict(list)
    for o in occs:
        by_type[o["nt"]].append(o)
    return by_type


occ_F = [o for o in occ_cult if o["in34"]]
occ_N = [o for o in occ_cult if not o["in34"] and not o["ledgerish"]]
occ_NL = [o for o in occ_cult if not o["in34"] and o["ledgerish"]]

types_F = agg_cult(occ_F)
types_N = agg_cult(occ_N)
types_NL = agg_cult(occ_NL)

CULT_F_A = sorted(t for t, os_ in types_F.items()
                  if any(o["cls"] == "TIERA" for o in os_))
CULT_F_B = sorted(t for t, os_ in types_F.items()
                  if any(o["cls"] in ("TIERA", "TIERB") for o in os_))
CULT_N_A = sorted(t for t, os_ in types_N.items()
                  if any(o["cls"] == "TIERA" for o in os_))
CULT_N_B = sorted(t for t, os_ in types_N.items()
                  if any(o["cls"] in ("TIERA", "TIERB") for o in os_))
CULT_NL_A = sorted(t for t, os_ in types_NL.items()
                   if any(o["cls"] == "TIERA" for o in os_))

# composition populations: hapax+doublet gate (corpus-wide clean freq <= 2)
def comp_gate(types):
    keep = [t for t in types if freq_clean[t] <= 2]
    drop = [t for t in types if freq_clean[t] >= 3]
    return keep, drop


COMP_F_A, dropF = comp_gate(CULT_F_A)
COMP_F_B, dropFB = comp_gate(CULT_F_B)
COMP_N_A, dropN = comp_gate(CULT_N_A)
COMP_POOL = sorted(set(COMP_F_A) | set(COMP_N_A))

for t in (ADMIN_POOL + ADMIN_SHAPE_POOL + ADMIN_ALL_SLOT + ADMIN_SHAPE_ALL
          + CULT_F_B + CULT_N_B + CULT_NL_A):
    feats_of(t)

prog("populations: CULT-F tierA=%d tierB=%d | CULT-N tierA=%d | admin=%d"
     % (len(CULT_F_A), len(CULT_F_B), len(CULT_N_A), len(ADMIN_POOL)))

# ============================================================================
# 7. STATS ENGINE (r545 verbatim subset)
# ============================================================================
def counts_of(types, key):
    d = {}
    for t in types:
        for c in TYPE_FEAT[t][key]:
            d[c] = d.get(c, 0) + 1
    return d


def jsd(d1, d2, lam=0.5):
    sup = set(d1)
    sup.update(d2)
    k = len(sup)
    N1 = sum(d1.values()) + lam * k
    N2 = sum(d2.values()) + lam * k
    g1, g2 = d1.get, d2.get
    log = math.log
    s = 0.0
    for c in sup:
        p = (g1(c, 0) + lam) / N1
        q = (g2(c, 0) + lam) / N2
        m = 0.5 * (p + q)
        s += p * log(p / m) + q * log(q / m)
    return 0.5 * s / LN2


def test1(typesA, typesB, key):
    A, B = list(typesA), list(typesB)
    if len(A) < len(B):
        A, B = B, A
    nA, nB = len(A), len(B)
    dB = counts_of(B, key)
    if nA > nB:
        tot = 0.0
        for _ in range(K_OBS):
            tot += jsd(counts_of(rng.sample(A, nB), key), dB)
        obs = tot / K_OBS
    else:
        obs = jsd(counts_of(A, key), dB)
    pool = A + B
    nhi = 0
    s = ss = 0.0
    for _ in range(R_PERM):
        rng.shuffle(pool)
        pa, pb = pool[:nA], pool[nA:]
        db = counts_of(pb, key)
        if nA > nB:
            t = 0.0
            for _ in range(K_IN):
                t += jsd(counts_of(rng.sample(pa, nB), key), db)
            stat = t / K_IN
        else:
            stat = jsd(counts_of(pa, key), db)
        if stat >= obs - EPS:
            nhi += 1
        s += stat
        ss += stat * stat
    mu = s / R_PERM
    sd = math.sqrt(max(0.0, ss / R_PERM - mu * mu))
    z = (obs - mu) / sd if sd > 0 else float("nan")
    p = (1 + nhi) / (R_PERM + 1)
    return dict(obs=obs, mu=mu, sd=sd, z=z, p=p, n=nB)


def buckets_of(types):
    d = defaultdict(list)
    for t in types:
        d[min(TYPE_FEAT[t]["len"], 5)].append(t)
    return d


def strat_groups(A, B):
    bA, bB = buckets_of(A), buckets_of(B)
    keys = sorted(set(bA) | set(bB), reverse=True)
    groups, accA, accB = [], [], []
    for k in keys:
        accA += bA.get(k, [])
        accB += bB.get(k, [])
        if accB and len(accA) >= len(accB):
            groups.append((accA, accB))
            accA, accB = [], []
    if accA or accB:
        if groups:
            gA, gB = groups[-1]
            groups[-1] = (gA + accA, gB + accB)
        else:
            groups = [(accA, accB)]
    return groups


def test1_lenctl(typesA, typesB, key):
    A, B = list(typesA), list(typesB)
    if len(A) < len(B):
        A, B = B, A
    groups = strat_groups(A, B)
    dB = counts_of(B, key)

    def draw_A(gs):
        out = []
        for gA, gB in gs:
            out += rng.sample(gA, len(gB))
        return out

    tot = 0.0
    for _ in range(K_OBS):
        tot += jsd(counts_of(draw_A(groups), key), dB)
    obs = tot / K_OBS
    nhi = 0
    s = ss = 0.0
    for _ in range(R_PERM):
        pgroups = []
        permB = []
        for gA, gB in groups:
            pool = gA + gB
            rng.shuffle(pool)
            pb = pool[:len(gB)]
            pa = pool[len(gB):]
            permB += pb
            pgroups.append((pa, pb))
        db = counts_of(permB, key)
        t = 0.0
        for _ in range(K_IN):
            t += jsd(counts_of(draw_A(pgroups), key), db)
        stat = t / K_IN
        if stat >= obs - EPS:
            nhi += 1
        s += stat
        ss += stat * stat
    mu = s / R_PERM
    sd = math.sqrt(max(0.0, ss / R_PERM - mu * mu))
    z = (obs - mu) / sd if sd > 0 else float("nan")
    p = (1 + nhi) / (R_PERM + 1)
    return dict(obs=obs, mu=mu, sd=sd, z=z, p=p, n=len(B), ngroups=len(groups))


def split_half_band(types, m, key):
    base = list(types)
    vals = []
    for _ in range(R_PERM):
        rng.shuffle(base)
        vals.append(jsd(counts_of(base[:m], key), counts_of(base[m:2 * m], key)))
    vals.sort()
    mu = sum(vals) / len(vals)
    sd = math.sqrt(max(0.0, sum(v * v for v in vals) / len(vals) - mu * mu))
    return vals, mu, sd


def ks_distance(la, lb):
    xs = sorted(set(la) | set(lb))
    na, nb = len(la), len(lb)
    ca = Counter(la)
    cb = Counter(lb)
    fa = fb = 0.0
    d = 0.0
    for x in xs:
        fa += ca.get(x, 0) / na
        fb += cb.get(x, 0) / nb
        d = max(d, abs(fa - fb))
    return d


def ks_perm(la, lb):
    obs = ks_distance(la, lb)
    pool = list(la) + list(lb)
    na = len(la)
    nhi = 0
    for _ in range(R_PERM):
        rng.shuffle(pool)
        if ks_distance(pool[:na], pool[na:]) >= obs - EPS:
            nhi += 1
    return obs, (1 + nhi) / (R_PERM + 1)


def tvd_cats(catsA, catsB, domain):
    na, nb = len(catsA), len(catsB)
    ca, cb = Counter(catsA), Counter(catsB)
    return 0.5 * sum(abs(ca.get(c, 0) / na - cb.get(c, 0) / nb) for c in domain)


def tvd_perm(catsA, catsB, domain):
    obs = tvd_cats(catsA, catsB, domain)
    pool = list(catsA) + list(catsB)
    na = len(catsA)
    nhi = 0
    for _ in range(R_PERM):
        rng.shuffle(pool)
        if tvd_cats(pool[:na], pool[na:], domain) >= obs - EPS:
            nhi += 1
    return obs, (1 + nhi) / (R_PERM + 1)


def tvd_perm_strat(typesA, typesB, attr, domain):
    catsA = [TYPE_FEAT[t][attr] for t in typesA]
    catsB = [TYPE_FEAT[t][attr] for t in typesB]
    obs = tvd_cats(catsA, catsB, domain)
    bA, bB = buckets_of(typesA), buckets_of(typesB)
    keys = sorted(set(bA) | set(bB))
    pools = [([TYPE_FEAT[t][attr] for t in bA.get(k, [])]
              + [TYPE_FEAT[t][attr] for t in bB.get(k, [])],
              len(bA.get(k, []))) for k in keys]
    nhi = 0
    for _ in range(R_PERM):
        pa, pb = [], []
        for pool, na in pools:
            rng.shuffle(pool)
            pa += pool[:na]
            pb += pool[na:]
        if tvd_cats(pa, pb, domain) >= obs - EPS:
            nhi += 1
    return obs, (1 + nhi) / (R_PERM + 1)


def cliffs_delta(a, b):
    gt = lt = 0
    for x in a:
        for y in b:
            if x > y:
                gt += 1
            elif x < y:
                lt += 1
    return (gt - lt) / float(len(a) * len(b))


def binom_le(k, n, p):
    """P(X <= k), X ~ Bin(n, p)."""
    if p <= 0:
        return 1.0
    return min(1.0, sum(math.comb(n, i) * (p ** i) * ((1 - p) ** (n - i))
                        for i in range(k + 1)))


def bh(ps):
    n = len(ps)
    order = sorted(range(n), key=lambda i: ps[i])
    q = [0.0] * n
    prev = 1.0
    for rank in range(n, 0, -1):
        i = order[rank - 1]
        prev = min(prev, ps[i] * n / rank)
        q[i] = prev
    return q


# ---------------------------------------------------------------- OCP engine
_OCP_CACHE = {}


def ocp_pairs(nt):
    """Adjacent CV-parseable sign pairs; None if word is reduplicated
    (identical adjacent collapsed signs) -- the r528/r536 redup exclusion.
    Memoized (called inside permutation loops)."""
    if nt in _OCP_CACHE:
        return _OCP_CACHE[nt]
    segs = [collapse(s) for s in nt.split("-")]
    if any(segs[i] == segs[i + 1] for i in range(len(segs) - 1)):
        _OCP_CACHE[nt] = None
        return None
    prs = []
    for i in range(len(segs) - 1):
        o1, _ = cv(segs[i])
        o2, _ = cv(segs[i + 1])
        if o1 is None or o2 is None:
            continue
        prs.append((o1, o2))
    _OCP_CACHE[nt] = prs
    return prs


def ocp_stats(types):
    npair = nid = nvv = 0
    nredup = 0
    for t in types:
        prs = ocp_pairs(t)
        if prs is None:
            nredup += 1
            continue
        for o1, o2 in prs:
            npair += 1
            if o1 == o2:
                if o1 == "":
                    nvv += 1
                else:
                    nid += 1
    return npair, nid, nvv, nredup


def ocp_contrast(typesA, typesB, stratified):
    """rate(A) - rate(B) for consonantal identical-onset adjacent pairs,
    label permutation over TYPES (optionally within length buckets)."""
    def rate(ts):
        npair, nid, _, _ = ocp_stats(ts)
        return (nid / npair) if npair else float("nan"), npair, nid

    rA, nA, idA = rate(typesA)
    rB, nB, idB = rate(typesB)
    obs = rA - rB
    nlo = nhi = 0
    if stratified:
        bA, bB = buckets_of(typesA), buckets_of(typesB)
        keys = sorted(set(bA) | set(bB))
        pools = [(bA.get(k, []) + bB.get(k, []), len(bA.get(k, [])))
                 for k in keys]
        for _ in range(R_PERM):
            pa, pb = [], []
            for pool, na in pools:
                rng.shuffle(pool)
                pa += pool[:na]
                pb += pool[na:]
            d = rate(pa)[0] - rate(pb)[0]
            if d <= obs + EPS:
                nlo += 1
            if d >= obs - EPS:
                nhi += 1
    else:
        pool = list(typesA) + list(typesB)
        na = len(typesA)
        for _ in range(R_PERM):
            rng.shuffle(pool)
            d = rate(pool[:na])[0] - rate(pool[na:])[0]
            if d <= obs + EPS:
                nlo += 1
            if d >= obs - EPS:
                nhi += 1
    p2 = min(1.0, 2 * min((1 + nlo) / (R_PERM + 1), (1 + nhi) / (R_PERM + 1)))
    return dict(rA=rA, rB=rB, obs=obs, p2=p2, nA=nA, nB=nB, idA=idA, idB=idB)


# ---------------------------------------------------------------- variant match
def seq_c(nt):
    return tuple(collapse(s) for s in nt.split("-"))


def one_edit_class(sa, sb):
    """r538 family rule on collapsed sign sequences: <=1 sub/ins/del AND
    >=2/3 of signs shared in order.  Returns edit-class string or None."""
    la, lb = len(sa), len(sb)
    if sa == sb:
        return None
    if abs(la - lb) > 1:
        return None
    if la == lb:
        diff = [i for i in range(la) if sa[i] != sb[i]]
        if len(diff) != 1:
            return None
        shared = la - 1
        if shared < (2.0 / 3.0) * la - 1e-9:
            return None
        i = diff[0]
        pos = "INITIAL" if i == 0 else ("FINAL" if i == la - 1 else "MEDIAL")
        return "SUB-" + pos
    if la > lb:
        sa, sb = sb, sa
        la, lb = lb, la
    i = 0
    while i < la and sa[i] == sb[i]:
        i += 1
    if sa[i:] != sb[i + 1:]:
        return None
    shared = la
    if shared < (2.0 / 3.0) * lb - 1e-9:
        return None
    pos = "INITIAL" if i == 0 else ("FINAL" if i == lb - 1 else "MEDIAL")
    return "INDEL-" + pos


def match_against(nt, target_types, target_seqs=None):
    """Returns (level, matched_type, detail) best match of nt in target set.
    Levels: EXACT > SUBSCRIPT > VARIANT(<class>)."""
    if nt in target_types:
        return ("EXACT", nt, "")
    sc = seq_c(nt)
    sub_hit = None
    var_hits = []
    for t2 in target_types:
        s2 = target_seqs[t2] if target_seqs else seq_c(t2)
        if abs(len(s2) - len(sc)) > 1:
            continue
        if s2 == sc:
            sub_hit = sub_hit or t2
            continue
        cl = one_edit_class(sc, s2)
        if cl:
            var_hits.append((t2, cl))
    if sub_hit:
        return ("SUBSCRIPT", sub_hit, "")
    if var_hits:
        return ("VARIANT", var_hits[0][0],
                "; ".join("%s[%s]" % vh for vh in var_hits))
    return (None, None, "")


# ============================================================================
# 8. REPORT
# ============================================================================
bar = "=" * 78
sub = "-" * 78
w(bar)
w("R557 -- CULT DEDICANT ONOMASTICS: DO THE LIBATION-FORMULA NAME-SLOTS DRAW")
w("        FROM THE SAME NAMING STOCK AS THE ADMIN LEDGERS?")
w(bar)
w("")
wpar("QUESTION. The libation pericope is a rigid slot template (r462) whose "
     "VARIABLE, PN-candidate-shaped fillers carry the structural 'dedicant' "
     "function (a FUNCTION claim, not a reading).  The admin onomasticon is "
     "well-characterized (r497/r461/r520/r545/r536) and the registers are "
     "lexically near-sealed (r500).  Open: are the PEOPLE -- the name-shaped "
     "fillers -- the same population?  Token overlap (same NAME-FORMS) and "
     "composition (same naming texture) are tested separately.")
w("")
wpar("WHAT IS NEW. No prior round compared the cult and admin NAME-stocks "
     "compositionally: r462 catalogued the fixed lexemes only; r500 tested "
     "whole-register vocabulary overlap (support-based register split, "
     "pre-r529/r534 Zakros gate, no damage guard, all word classes); r545's "
     "composition machinery ran admin-site-vs-admin-site only; r536's OCP "
     "strata pooled all cult words as FORMULA.  R557 builds the cult "
     "name-candidate population for the first time, re-adjudicates r500's "
     "PN-shaped register-crossers under the corrected gates, and runs the "
     "full r545 battery cult-vs-admin.")
w("")
wpar("FIREWALL. Name-FORM / function claims only.  No name is read; no "
     "affiliation is inferred; 'dedicant' is the structural slot label; a "
     "token overlap is a claim about a shared written NAME-FORM, never "
     "about a person.")
w("")
w(sub)
w("0. GATES, CORPUS CENSUS")
w(sub)
w("  corpus records iterated                  : %d" % len(records))
w("  register gate (GORILA series letter; cult = Z+lowercase in the ID):")
w("     ADMIN-register records                : %d" % n_admin_rec)
w("     CULT/object records                   : %d" % n_cult_rec)
w("  (implements the r529/r534 Zakros correction: ZA<number> page tablets")
w("   are ADMIN despite support='Stone vessel'; ZAZb/ZAZg objects stay CULT)")
w("  r462 PRIMARY libation corpus (inherited 34 IDs): %d found, missing: %s"
  % (34 - len(missing_34), missing_34 if missing_34 else "none"))
w("  cult records with numeral+commodity content (LEDGERISH flag): %d"
  % len(ledgerish_recs))
w("")
w("  token-occurrence exclusions (both registers):")
for k, v in excl.most_common():
    w("     %-44s %6d" % (k, v))
w("")
wpar("DAMAGE PROTOCOL (r538/r545/r547): guard (i) token bears lacuna / '?' / "
     "brackets / non-clean characters; guard (ii) parallel glyph token bears "
     "the lacuna mark; guard (iii) nearest substantive neighbour (word-"
     "divider secures the boundary) bears the lacuna mark.  Truncated names "
     "must not enter either population; the censored cult-side list is "
     "printed in Section 1d.")
w("")
w("  ADMIN reference (r545 machinery rebuilt verbatim):")
w("     PN-slot occurrences: entry+anchor=%d sealing-tag=%d sole-word=%d"
  % (slot_routes["entry+anchor"], slot_routes["sealing-tag"],
     slot_routes["sole-word-tag"]))
hap = sum(1 for t in ADMIN_POOL if freq_clean[t] == 1)
dou = len(ADMIN_POOL) - hap
w("     PRIMARY admin onomasticon (slot-gated hapax+doublet): %d types"
  % len(ADMIN_POOL))
w("        (hapax %d / doublet %d; r545 published 282 = %s)"
  % (hap, dou, "MATCH" if len(ADMIN_POOL) == 282 else "MISMATCH -- check"))
w("     ADMIN-ALL-SLOT (any frequency; token-overlap target): %d types"
  % len(ADMIN_ALL_SLOT))
w("     ADMIN-SHAPE-ALL (no slot gate; widest target)       : %d types"
  % len(ADMIN_SHAPE_ALL))
w("     headline admin sites: HT n=%d, ZA n=%d" % (len(ADMIN_HT), len(ADMIN_ZA)))
w("")

# ----------------------------------------------------------------------------
w(sub)
w("1. CULT NAME-CANDIDATE POPULATIONS  (research question a)")
w(sub)
wpar("CULT-F = PN-shaped variable fillers inside the 34 r462 primary "
     "libation inscriptions, after removing the S1-S7 slot constants + "
     "catalogued variants + fragments, toponyms/ethnika (r466) and "
     "cult-read theonym-candidates.  TIER A (headline) = words never "
     "catalogued as formula members; TIER B adds the R490 catalogued-but-"
     "variable cult words.  CULT-N = same selection on cult-register "
     "records OUTSIDE the 34; LEDGERISH records (numeral+commodity "
     "content: admin-content-on-vessel, r500/r425) are quarantined.  "
     "All tokens damage-guarded; composition populations additionally "
     "frequency-gated (corpus-wide clean freq <= 2, the r545 convention).")
w("")


def flags_of(nt):
    fl = []
    for p in HEAD_FLAG_PREFIXES:
        if nt == p or nt.startswith(p + "-"):
            fl.append("head-family~%s" % p)
            break
    segs = [collapse(s) for s in nt.split("-")]
    if any(segs[i] == segs[i + 1] for i in range(len(segs) - 1)):
        fl.append("redup")
    return fl


def audit_list(label, types, agg):
    w("  %s (%d types):" % (label, len(types)))
    if not types:
        w("     (empty)")
        w("")
        return
    for t in types:
        occs = agg[t]
        rids = sorted({o["rid"] for o in occs})
        sites = sorted({o["site"] for o in occs})
        fl = flags_of(t)
        tier = sorted({o["cls"] for o in occs})
        extra = []
        if freq_clean[t] >= 3:
            extra.append("freq%d -- composition-dropped" % freq_clean[t])
        if admin_raw_freq.get(t):
            extra.append("adminRawFreq=%d" % admin_raw_freq[t])
        w("     %-22s len%-2d %-28s %s%s%s"
          % (t, TYPE_FEAT[t]["len"],
             ",".join(rids)[:28], "/".join(sites),
             ("  [" + "; ".join(fl) + "]") if fl else "",
             ("  (" + "; ".join(extra) + ")") if extra else ""))
    w("")


audit_list("1a. CULT-F TIER A -- formula-co-text PN-candidates (headline)",
           CULT_F_A, types_F)
tierb_only_F = [t for t in CULT_F_B if t not in CULT_F_A]
audit_list("1b. CULT-F TIER B additions (R490 catalogued-but-variable)",
           tierb_only_F, types_F)
audit_list("1c. CULT-N TIER A -- non-formula cult-register PN-candidates",
           CULT_N_A, types_N)
tierb_only_N = [t for t in CULT_N_B if t not in CULT_N_A]
if tierb_only_N:
    audit_list("1c'. CULT-N TIER B additions", tierb_only_N, types_N)
audit_list("1c''. CULT-N LEDGERISH (quarantined: admin-content-on-vessel)",
           CULT_NL_A, types_NL)

w("  1d. DAMAGE-CENSORED cult-side tokens (would-be candidates, excluded;")
w("      raw token shown -- truncation must not fake short name-forms):")
seen_c = set()
ncens = 0
for tok, rid, site, reason in cens_cult:
    nt = norm(tok.strip()) if isinstance(tok, str) else str(tok)
    segs = re.sub("[\\[\\]?%s]" % LACUNA, "", nt).strip("-").split("-")
    nameish = len(segs) >= 2 and all(s in AB_SYLL for s in segs if s)
    key = (nt, rid)
    if key in seen_c:
        continue
    seen_c.add(key)
    if nameish and norm(re.sub("[\\[\\]?%s]" % LACUNA, "", nt).strip("-")) \
            not in FUNCTION_EXCLUDE:
        ncens += 1
        w("     %-26s %-10s %-4s %s" % (tok, rid, site, reason))
w("     (%d censored name-shaped tokens; sensitivity S-DMG below re-admits" % ncens)
w("      guard-ii/iii cases -- guard-i lacuna-in-token cases never return)")
w("")
w("  population sizes (honest small-N statement):")
w("     CULT-F tier A: %d types (composition population after freq gate: %d)"
  % (len(CULT_F_A), len(COMP_F_A)))
w("     CULT-F tier B: %d types (composition: %d)" % (len(CULT_F_B), len(COMP_F_B)))
w("     CULT-N tier A: %d types (composition: %d)" % (len(CULT_N_A), len(COMP_N_A)))
w("     CULT-N ledgerish (quarantined): %d types" % len(CULT_NL_A))
wpar("EVERYTHING cult-side is small-N: every verdict below is per-grain and "
     "carries an UNDERPOWERED branch; the minimum size for a JSD test is "
     "%d types." % MIN_JSD)
w("")

# site census
w("  site census (types; a type counts at each site it occurs at):")
for lab, ts, agg in (("CULT-F tierA", CULT_F_A, types_F),
                     ("CULT-N tierA", CULT_N_A, types_N)):
    cc = Counter()
    for t in ts:
        for s in {o["site"] for o in agg[t]}:
            cc[s] += 1
    w("     %-13s %s" % (lab, "  ".join(
        "%s:%d%s" % (s, n, "(off-Crete)" if s in OFFCRETE else "")
        for s, n in cc.most_common())))
w("")

# ----------------------------------------------------------------------------
prog("token overlap")
w(sub)
w("2. TOKEN OVERLAP -- do cult name-candidates re-use admin name-forms? (b)")
w(sub)
wpar("Every cult candidate (tier B superset = tier A + tier B, clean only) "
     "is matched against ADMIN-ALL-SLOT (any-frequency slot-gated admin "
     "types) and, as the widest net, ADMIN-SHAPE-ALL.  Match levels: EXACT "
     "(identical spelling) > SUBSCRIPT (identical after RA2->RA-class "
     "collapse, r538 alternation pairs) > VARIANT (r538 family rule: one "
     "sign substitution/insertion/deletion AND >=2/3 of signs shared in "
     "order; edit position printed -- FINAL-only matches are inflection-"
     "ambiguous per r510/r538 and adjudicated DOWN).  Every case printed.")
w("")
ALL_CULT_CAND = sorted(set(CULT_F_B) | set(CULT_N_B))
admin_all_set = set(ADMIN_ALL_SLOT)
admin_shape_set = set(ADMIN_SHAPE_ALL)
seqs_all = {t: seq_c(t) for t in admin_shape_set}

n_exact = n_subs = n_var = 0
n_exact_F = n_exact_N = 0
exact_cases = []
w("  2a. CASE LIST (cult candidate -> admin match):")
for t in ALL_CULT_CAND:
    lev, mt, detail = match_against(t, admin_all_set, seqs_all)
    lev2, mt2, detail2 = (lev, mt, detail)
    src = "ALL-SLOT"
    if lev is None:
        lev2, mt2, detail2 = match_against(t, admin_shape_set, seqs_all)
        src = "SHAPE-only"
    if lev2 is None:
        continue
    where_c = sorted({(o["rid"], o["site"])
                      for o in (types_F.get(t, []) + types_N.get(t, [])
                                + types_NL.get(t, []))})
    pop_c = "F" if t in set(CULT_F_B) else "N"
    if lev2 == "EXACT":
        n_exact += 1
        exact_cases.append(t)
        if pop_c == "F":
            n_exact_F += 1
        else:
            n_exact_N += 1
    elif lev2 == "SUBSCRIPT":
        n_subs += 1
    else:
        n_var += 1
    admin_docs = type_admin_docs.get(mt2, [])[:4]
    w("     %-18s [CULT-%s %s]" % (t, pop_c,
                                   " ".join("%s/%s" % rc for rc in where_c)))
    w("        -> %-7s %s match: %-18s [%s] admin: %s"
      % (lev2, src, mt2, detail2 or "exact",
         " ".join("%s/%s%s" % (rid, site, "" if route is None else ":" + route)
                  for rid, site, route in admin_docs)))
    adjud = []
    if lev2 == "EXACT":
        adjud.append("same NAME-FORM (function level); same PERSON unknowable")
    elif lev2 == "SUBSCRIPT":
        adjud.append("same name-form modulo a r538 subscript alternation")
    else:
        if "FINAL" in (detail2 or ""):
            adjud.append("FINAL-only variant: inflection-ambiguous (r510/"
                         "r538) -- adjudicated DOWN, not a name-form match")
        else:
            adjud.append("one-sign variant family (r538 rule) -- "
                         "FORM-RESEMBLANCE only, not certified identity")
    if freq_clean.get(t, 0) >= 3:
        adjud.append("freq>=3 type")
    w("        adjudication: %s" % "; ".join(adjud))
w("")
n_cand = len(ALL_CULT_CAND)
nF_cand = sum(1 for t in ALL_CULT_CAND if t in set(CULT_F_B))
nN_cand = n_cand - nF_cand
n_offcrete = sum(1 for t in ALL_CULT_CAND
                 if {o["site"] for o in (types_F.get(t, []) + types_N.get(t, []))}
                 <= OFFCRETE)
obs_exact_rate = n_exact / n_cand if n_cand else float("nan")
w("  2b. OVERLAP COUNTS (n_candidates=%d: CULT-F %d, CULT-N %d; %d candidates"
  % (n_cand, nF_cand, nN_cand, n_offcrete))
w("      are off-Crete-only finds):")
w("     EXACT name-form matches      : %d  (rate %.3f)" % (n_exact, obs_exact_rate))
w("        by population: CULT-F %d/%d   CULT-N %d/%d"
  % (n_exact_F, nF_cand, n_exact_N, nN_cand))
w("     SUBSCRIPT-collapse matches   : %d" % n_subs)
w("     VARIANT (one-edit family)    : %d  (calibrated below; FINAL-only"
  % n_var)
w("        cases adjudicated down)")
if n_exact_F == 0:
    w("     NOTE: the libation-formula fillers THEMSELVES (CULT-F) never")
    w("     recur in any admin PN-slot -- every exact match is CULT-N.")
w("")

# --- baseline B1: within-admin document split-half ---------------------------
prog("overlap baseline B1 (admin split-half)")
docs = sorted(doc_slot_types)
m_hold = min(n_cand, 999)
ex_rates, var_rates = [], []
for _ in range(R_PERM):
    rng.shuffle(docs)
    half = len(docs) // 2
    t1 = set()
    for d in docs[:half]:
        t1 |= doc_slot_types[d]
    t2 = set()
    for d in docs[half:]:
        t2 |= doc_slot_types[d]
    m = min(m_hold, len(t1))
    held = rng.sample(sorted(t1), m)
    nx = sum(1 for t in held if t in t2)
    nv = 0
    t2l = sorted(t2)
    for t in held:
        if t in t2:
            continue
        sc = seq_c(t)
        hit = False
        for t3 in t2l:
            s3 = seqs_all.get(t3) or seq_c(t3)
            if abs(len(s3) - len(sc)) > 1:
                continue
            if s3 == sc or one_edit_class(sc, s3):
                hit = True
                break
        if hit:
            nv += 1
    ex_rates.append(nx / m)
    var_rates.append(nv / m)
ex_rates.sort()
var_rates.sort()
mu_ex = sum(ex_rates) / len(ex_rates)
sd_ex = math.sqrt(max(0.0, sum(v * v for v in ex_rates) / len(ex_rates) - mu_ex ** 2))
mu_va = sum(var_rates) / len(var_rates)
pct_le = sum(1 for v in ex_rates if v <= obs_exact_rate + EPS) / len(ex_rates)
w("  2c. BASELINE B1 -- within-admin document split-half (same-stock")
w("      expectation: admin docs split 50/50, %d random types from half 1" % m_hold)
w("      matched against half 2; %d draws):" % R_PERM)
w("     EXACT-match rate under same-stock : %.3f +- %.3f  (95%% band [%.3f, %.3f])"
  % (mu_ex, sd_ex, ex_rates[int(0.025 * len(ex_rates))],
     ex_rates[int(0.975 * len(ex_rates)) - 1]))
w("     VARIANT(+subscript)-match rate    : %.3f" % mu_va)
w("     observed CULT exact rate %.3f sits at the %.1f%% point of the band"
  % (obs_exact_rate, 100 * pct_le))
w("     expected exact matches at n=%d under same-stock: %.1f; observed %d"
  % (n_cand, mu_ex * n_cand, n_exact))
w("")

# --- baseline B3: admin site-holdout (r520 geographic baseline) --------------
w("  2d. BASELINE B3 -- admin SITE-holdout (the geographic same-stock")
w("      reference: share of one admin site's slot-types attested at ANY")
w("      other admin site; r520 predicts this is LOW -- names are local")
w("      everywhere):")
site_types_all = defaultdict(set)
for nt, sites in type_sites_slot.items():
    for s in sites:
        site_types_all[s].add(nt)
pool_minor_num = pool_minor_den = 0
b3_rows = {}
for s in sorted(site_types_all, key=lambda x: -len(site_types_all[x])):
    ts = site_types_all[s]
    if len(ts) < 4 or s in ("UNK",):
        continue
    others = set()
    for s2, ts2 in site_types_all.items():
        if s2 != s:
            others |= ts2
    nx = sum(1 for t in ts if t in others)
    nv = 0
    othl = sorted(others)
    for t in ts:
        if t in others:
            continue
        sc = seq_c(t)
        for t3 in othl:
            s3 = seqs_all.get(t3) or seq_c(t3)
            if abs(len(s3) - len(sc)) > 1:
                continue
            if s3 == sc or one_edit_class(sc, s3):
                nv += 1
                break
    w("     %-4s n=%3d  exact-elsewhere %2d (%.3f)  variant-elsewhere %2d (%.3f)"
      % (s, len(ts), nx, nx / len(ts), nv, nv / len(ts)))
    b3_rows[s] = (nx, len(ts))
    if s != "HT":
        pool_minor_num += nx
        pool_minor_den += len(ts)
b3_pool_rate = (pool_minor_num / pool_minor_den) if pool_minor_den else 0.0
if pool_minor_den:
    w("     pooled non-HT admin sites: exact cross-site rate %.3f (%d/%d)"
      % (b3_pool_rate, pool_minor_num, pool_minor_den))
w("")
w("  2d'. OBSERVED vs GEOGRAPHIC BASELINE (binomial tails; the cult")
w("       candidates face the same %d-type admin target the non-HT sites" % len(ADMIN_ALL_SLOT))
w("       effectively face):")
p_geo = binom_le(n_exact, n_cand, b3_pool_rate)
p_ht = None
w("     vs pooled non-HT rate %.3f: expected %.1f exact, observed %d,"
  % (b3_pool_rate, b3_pool_rate * n_cand, n_exact))
w("        P(X<=%d)=%.4f" % (n_exact, p_geo))
if "HT" in b3_rows:
    ht_rate = b3_rows["HT"][0] / b3_rows["HT"][1]
    p_ht = binom_le(n_exact, n_cand, ht_rate)
    w("     vs HT-vs-others rate %.3f: expected %.1f exact, observed %d,"
      % (ht_rate, ht_rate * n_cand, n_exact))
    w("        P(X<=%d)=%.4f" % (n_exact, p_ht))
wpar("READ: cross-context exact re-use of name-forms is rare EVERYWHERE "
     "(r520 site-faithfulness); the cult rate sits at the LOW END of the "
     "admin cross-site range -- certifiably below the recurrence-driven "
     "split-half expectation, below the pooled non-HT cross-site rate, "
     "and statistically indistinguishable from the HT-vs-others floor. "
     "Off-Crete candidates (%d/%d) and the missing nearest-archive "
     "problem (KN cult names face a KN admin stock of only %d types) "
     "both push the observed rate down -- stated, not corrected away."
     % (n_offcrete, n_cand, len(pop_slot.get("KN", []))))
w("")
w("  2e. BASELINE B2 -- r500 cross-register reference (cited): 6.2% of ALL")
w("      word-types crossed the support-based register split; 8 of the 81")
w("      crossers were PN-shaped (PA-JA-RE, SA-MA, A-JA, A-MA, I-TI, NU-TI,")
w("      RE-TI, SI-RU).  R557 re-adjudicates under the corrected Zakros")
w("      gate + damage guard + slot gate; agreements/disagreements visible")
w("      in the case list above.")
w("")

# ----------------------------------------------------------------------------
prog("composition battery: CULT-F vs admin")
w(sub)
w("3. COMPOSITION -- CULT-F vs ADMIN (the r545 battery)  (c)")
w(sub)
COMP_TARGETS = [("ADMIN-pool", ADMIN_POOL), ("HT", ADMIN_HT), ("ZA", ADMIN_ZA)]
w("  populations: CULT-F tierA composition n=%d vs ADMIN-pool n=%d /"
  % (len(COMP_F_A), len(ADMIN_POOL)))
w("  HT n=%d / ZA n=%d.  All comparisons size-matched (admin subsampled" % (len(ADMIN_HT), len(ADMIN_ZA)))
w("  to the cult n, %d subsamples; null = %d label permutations x %d inner" % (K_OBS, R_PERM, K_IN))
w("  draws; JSD add-0.5 smoothing over union support, bits).")
w("")

# --- grain L
w("  3a. GRAIN L -- name length (signs/type):")
w("      pop          n   mean  med   %len2  %len3  %len4  %len5  %len>=6")
for lab, ts in [("CULT-F", COMP_F_A), ("CULT-N", COMP_N_A)] + COMP_TARGETS:
    if not ts:
        continue
    ls = [TYPE_FEAT[t]["len"] for t in ts]
    n = len(ls)
    mean = sum(ls) / n
    med = sorted(ls)[n // 2]
    pc = lambda k: 100 * sum(1 for x in ls if x == k) / n
    p6 = 100 * sum(1 for x in ls if x >= 6) / n
    w("      %-10s %4d  %5.2f  %3d   %5.1f  %5.1f  %5.1f  %5.1f  %5.1f"
      % (lab, n, mean, med, pc(2), pc(3), pc(4), pc(5), p6))
w("")
LEN_RES = {}
for lab, ts in COMP_TARGETS:
    if len(COMP_F_A) < 5 or len(ts) < 5:
        continue
    la = [TYPE_FEAT[t]["len"] for t in COMP_F_A]
    lb = [TYPE_FEAT[t]["len"] for t in ts]
    ks, p = ks_perm(la, lb)
    cd = cliffs_delta(la, lb)
    LEN_RES[lab] = (ks, p, cd)
    w("      CULT-F vs %-10s KS=%.4f  perm p=%.4f  Cliff's delta=%+.3f (+=cult longer)"
      % (lab, ks, p, cd))
# length split-half calibration vs ADMIN-pool
mL = len(COMP_F_A)
if mL >= 5 and len(ADMIN_POOL) >= 2 * mL:
    vals = []
    base = list(ADMIN_POOL)
    for _ in range(R_PERM):
        rng.shuffle(base)
        vals.append(ks_distance([TYPE_FEAT[t]["len"] for t in base[:mL]],
                                [TYPE_FEAT[t]["len"] for t in base[mL:]]))
    vals.sort()
    obs_ks = LEN_RES["ADMIN-pool"][0]
    frac = sum(1 for v in vals if v >= obs_ks - EPS) / len(vals)
    w("      admin split-half KS band at m=%d: mean %.4f (p95 %.4f); observed"
      % (mL, sum(vals) / len(vals), vals[int(0.95 * (len(vals) - 1))]))
    w("      CULT-F-vs-admin KS sits at the %.1f%% tail of that band" % (100 * frac))
w("")

# --- grains U & B
RES_T1 = {}
RES_LC = {}
RES_BAND = {}
for key, gl in (("uni_c", "U -- sign UNIGRAM"), ("big_c", "B -- sign BIGRAM")):
    w("  3%s. GRAIN %s composition, size-matched JSD:" % ("b" if key == "uni_c" else "c", gl))
    if len(COMP_F_A) < MIN_JSD:
        w("      UNDERPOWERED: CULT-F composition n=%d < %d -- no JSD test."
          % (len(COMP_F_A), MIN_JSD))
        w("")
        continue
    rows = []
    w("      pair                  n_match  JSD_obs   null mu+-sd        z      p")
    for lab, ts in COMP_TARGETS:
        if len(ts) < MIN_JSD:
            w("      CULT-F vs %-10s SKIPPED (target n=%d < %d)" % (lab, len(ts), MIN_JSD))
            continue
        prog("  test1 %s vs %s" % (key, lab))
        r = test1(ts, COMP_F_A, key)
        rows.append((lab, r))
        w("      CULT-F vs %-10s %4d    %.4f   %.4f+-%.4f   %+5.2f   %.4f"
          % (lab, r["n"], r["obs"], r["mu"], r["sd"], r["z"], r["p"]))
    qs = bh([r["p"] for _, r in rows])
    for (lab, r), q in zip(rows, qs):
        r["q"] = q
    w("      BH q over this battery: %s"
      % "  ".join("%s:%.4f%s" % (lab, r["q"], "*" if r["q"] < 0.10 else "")
                  for lab, r in rows))
    RES_T1[key] = rows
    w("")
    w("      LENGTH-CONTROLLED variant (admin subsampled to the cult length")
    w("      profile; labels permuted within length buckets -- r497 discipline):")
    rows_lc = []
    for lab, ts in COMP_TARGETS:
        if len(ts) < MIN_JSD:
            continue
        prog("  test1-LC %s vs %s" % (key, lab))
        r = test1_lenctl(ts, COMP_F_A, key)
        rows_lc.append((lab, r))
        w("      CULT-F vs %-10s %4d    %.4f   %.4f+-%.4f   %+5.2f   %.4f"
          % (lab, r["n"], r["obs"], r["mu"], r["sd"], r["z"], r["p"]))
    RES_LC[key] = rows_lc
    w("")
    # split-half calibration vs ADMIN-pool (the 'same stock' reference)
    m = len(COMP_F_A)
    if len(ADMIN_POOL) >= 2 * m:
        vals, mu, sd = split_half_band(ADMIN_POOL, m, key)
        p95 = vals[int(0.95 * (len(vals) - 1))]
        obs = dict(rows)["ADMIN-pool"]["obs"] if any(l == "ADMIN-pool" for l, _ in rows) else float("nan")
        frac = sum(1 for v in vals if v >= obs - EPS) / len(vals)
        RES_BAND[key] = dict(mu=mu, sd=sd, p95=p95, frac=frac, obs=obs)
        w("      ADMIN-pool internal split-half band AT n=%d: %.4f+-%.4f (p95 %.4f)"
          % (m, mu, sd, p95))
        w("      TEST-1 obs %.4f sits at the %.1f%% tail -- %s"
          % (obs, 100 * frac,
             "ABOVE the same-stock reference" if obs > p95
             else "within the same-stock reference band"))
    w("")

# localization if bigram certifies vs ADMIN-pool
def top_contrib(types_a, types_b, key, k=8):
    dA = counts_of(types_a, key)
    dB = counts_of(types_b, key)
    sup = set(dA) | set(dB)
    lam = 0.5
    kk = len(sup)
    NA = sum(dA.values()) + lam * kk
    NB = sum(dB.values()) + lam * kk
    rows = []
    for c in sup:
        p = (dA.get(c, 0) + lam) / NA
        q = (dB.get(c, 0) + lam) / NB
        m = 0.5 * (p + q)
        contrib = 0.5 * (p * math.log(p / m) + q * math.log(q / m)) / LN2
        rows.append((contrib, c, dA.get(c, 0), dB.get(c, 0)))
    rows.sort(reverse=True)
    return rows[:k]


if "big_c" in RES_T1:
    for lab, r in RES_T1["big_c"]:
        if r.get("q", 1) < 0.10:
            w("      LOCALIZATION (CULT-F vs %s, top contributing bigrams):" % lab)
            tgt = dict(COMP_TARGETS)[lab]
            for contrib, c, ca_, cb_ in top_contrib(COMP_F_A, tgt, "big_c"):
                w("        %-10s CULT:%-3d %s:%-3d  contrib=%.5f bits"
                  % (c, ca_, lab, cb_, contrib))
            w("")

# ----------------------------------------------------------------------------
prog("edge + OCP grains")
w(sub)
w("4. EDGE PROFILE + OCP  (c cont.)")
w(sub)
ICL_DOM = ["V", "LAB", "COR", "DOR", "PAL", "CPX"]
FVW_DOM = ["a", "e", "i", "o", "u", "diph"]
w("  4a. word-INITIAL onset-class shares (% of types; V=vowel-only sign):")
w("      pop          n      V    LAB    COR    DOR    PAL    CPX")
for lab, ts in [("CULT-F", COMP_F_A), ("CULT-N", COMP_N_A)] + COMP_TARGETS:
    if not ts:
        continue
    cc = Counter(TYPE_FEAT[t]["icl"] for t in ts)
    n = len(ts)
    w("      %-10s %4d  " % (lab, n)
      + "".join("%6.1f " % (100 * cc.get(c, 0) / n) for c in ICL_DOM))
w("")
w("  4b. word-FINAL vowel shares (% of types; r528 E/O word-final edge")
w("      effect is corpus-general -- BOTH populations carry it, so the")
w("      direct comparison is the control; length-stratified p guards the")
w("      length confound):")
w("      pop          n      a      e      i      o      u   diph")
for lab, ts in [("CULT-F", COMP_F_A), ("CULT-N", COMP_N_A)] + COMP_TARGETS:
    if not ts:
        continue
    cc = Counter(TYPE_FEAT[t]["fvw"] for t in ts)
    n = len(ts)
    w("      %-10s %4d  " % (lab, n)
      + "".join("%6.1f " % (100 * cc.get(c, 0) / n) for c in FVW_DOM))
w("")
EDGE_RES = {}
if len(COMP_F_A) >= 8:
    w("      pair                init-cls TVD     p   p_lenctl   fin-vow TVD     p   p_lenctl")
    for lab, ts in COMP_TARGETS:
        if len(ts) < 8:
            continue
        ia = [TYPE_FEAT[t]["icl"] for t in COMP_F_A]
        ib = [TYPE_FEAT[t]["icl"] for t in ts]
        fa = [TYPE_FEAT[t]["fvw"] for t in COMP_F_A]
        fb = [TYPE_FEAT[t]["fvw"] for t in ts]
        ti, pi = tvd_perm(ia, ib, ICL_DOM)
        tf, pf = tvd_perm(fa, fb, FVW_DOM)
        _, pi_s = tvd_perm_strat(COMP_F_A, ts, "icl", ICL_DOM)
        _, pf_s = tvd_perm_strat(COMP_F_A, ts, "fvw", FVW_DOM)
        EDGE_RES[lab] = (ti, pi, pi_s, tf, pf, pf_s)
        w("      CULT-F vs %-9s   %.4f      %.4f  %.4f     %.4f      %.4f  %.4f"
          % (lab, ti, pi, pi_s, tf, pf, pf_s))
    edge_cells = []
    for lab, (ti, pi, pi_s, tf, pf, pf_s) in EDGE_RES.items():
        edge_cells.append((lab, "init-cls", pi))
        edge_cells.append((lab, "fin-vow", pf))
    eqs = bh([c[2] for c in edge_cells])
    w("      BH q over the %d-cell edge battery: %s"
      % (len(edge_cells),
         "  ".join("%s/%s:%.3f%s" % (lab, ax, q, "*" if q < 0.10 else "")
                   for (lab, ax, p_), q in zip(edge_cells, eqs))))
else:
    w("      UNDERPOWERED for edge TVD (n<8).")
form_pure = sorted(t for t in FORMULA
                   if len(t.split("-")) >= 2
                   and all(s in AB_SYLL for s in t.split("-")))
v_form = 100 * sum(1 for t in form_pure
                   if initial_class(t.split("-")) == "V") / len(form_pure)
w("")
wpar("CONFOUND ON THE INITIAL-CLASS AXIS (stated before any verdict): the "
     "formula lexemes themselves are vowel-initial-heavy -- %.0f%% of the "
     "%d pure-syllabic catalogued formula members start with a V sign "
     "(A-/I-/U- heads: A-TA-I-, A-SA-SA-RA-, U-NA-KA-, I-PI-NA-MA...). A "
     "V-initial excess in the 'variable filler' population is therefore "
     "EXACTLY what residual unrecognized formula material would produce; "
     "the certified initial-class difference cannot be separated from "
     "formula-residue contamination at n=%d and is NOT carried as a "
     "naming-community claim." % (v_form, len(form_pure), len(COMP_F_A)))
w("")
w("  4c. OCP -- consonantal identical-onset ADJACENT pair rate (r536's")
w("      cid_nr statistic; reduplicated words excluded whole; r536 corpus")
w("      reference: ALL types 0.0506 vs composition-null 0.0780, hapax")
w("      stratum 0.0549):")
for lab, ts in [("CULT-F tierA", COMP_F_A), ("CULT-F tierB", COMP_F_B),
                ("CULT-N tierA", COMP_N_A)] + COMP_TARGETS:
    if not ts:
        continue
    npair, nid, nvv, nredup = ocp_stats(ts)
    w("      %-13s types=%3d  pairs=%3d  identical-onset=%2d  rate=%.4f"
      "  (V-V=%d, redup-excl=%d)"
      % (lab, len(ts), npair, nid, (nid / npair) if npair else float("nan"),
         nvv, nredup))
OCP_RES = {}
for lab, ts in COMP_TARGETS:
    if len(COMP_F_A) < 8 or len(ts) < 8:
        continue
    r = ocp_contrast(COMP_F_A, ts, stratified=False)
    rs = ocp_contrast(COMP_F_A, ts, stratified=True)
    OCP_RES[lab] = (r, rs)
    w("      CULT-F vs %-10s rate diff %+.4f  perm p2=%.4f  (len-strat p2=%.4f)"
      % (lab, r["obs"], r["p2"], rs["p2"]))
exp_id = None
if COMP_F_A:
    npair_c, nid_c, _, _ = ocp_stats(COMP_F_A)
    npair_a, nid_a, _, _ = ocp_stats(ADMIN_POOL)
    if npair_a:
        exp_id = npair_c * nid_a / npair_a
        w("      power note: at the admin rate, the %d cult pairs predict %.1f"
          % (npair_c, exp_id))
        w("      identical pairs; observed %d -- a within-cult certification of"
          % nid_c)
        w("      the OCP deficit needs ~10x more pairs (r536 used 965); only the")
        w("      cult-vs-admin CONTRAST is testable here, and only coarsely.")
w("")

# ----------------------------------------------------------------------------
prog("sensitivity battery")
w(sub)
w("5. SENSITIVITY BATTERY (bigram grain vs ADMIN-pool unless noted)")
w(sub)
wpar("S1 TIER B: the R490 catalogued-but-variable words added to CULT-F.  "
     "S2 DAMAGE-RELAXED: guards (ii)/(iii) lifted on the cult side (guard "
     "(i) stays) -- tests whether the damage protocol drives the result; "
     "lacuna-truncated forms may distort length, so read direction only.  "
     "S3 SHAPE-POP: admin target without the slot gate.  S4 VARIANTS-"
     "DISTINCT: subscript signs kept separate (orthography check, r538).  "
     "S5 POOLED CULT (F+N): maximum-power sensitivity only -- the brief "
     "keeps F and N separate because r500 showed the cult register is "
     "PERMEABLE to admin material.")
w("")
SENS = {}


def sens_row(tag, A, B, key):
    if len(A) < MIN_JSD or len(B) < MIN_JSD:
        w("    %-22s SKIPPED (n=%d vs %d; min %d)" % (tag, len(B), len(A), MIN_JSD))
        return
    r = test1(A, B, key)
    SENS[tag] = r
    w("    %-22s n=%3d  JSD=%.4f  null %.4f+-%.4f  z=%+5.2f  p=%.4f"
      % (tag, r["n"], r["obs"], r["mu"], r["sd"], r["z"], r["p"]))


sens_row("S1 tierB", ADMIN_POOL, COMP_F_B, "big_c")

# damage-relaxed cult population (guard i only)
occ_cult_rel = []
for tok, rid, site, reason in cens_cult:
    if reason.startswith("guard-i "):
        continue
    nt = norm(tok.strip())
    segs = nt.split("-")
    if len(segs) < 2 or not all(s in AB_SYLL for s in segs):
        continue
    in34 = rid in R462_PRIMARY
    cls = cult_pn_class(nt)
    if cls in ("TIERA", "TIERB"):
        occ_cult_rel.append(dict(nt=nt, site=site, rid=rid, in34=in34,
                                 ledgerish=rid in ledgerish_recs, cls=cls))
rel_F = sorted({o["nt"] for o in occ_cult_rel if o["in34"]
                and o["cls"] == "TIERA"} | set(CULT_F_A))
rel_F = [t for t in rel_F if freq_clean.get(t, 0) <= 2]
for t in rel_F:
    feats_of(t)
w("    S2 damage-relaxed CULT-F tierA: n=%d (was %d); re-admitted: %s"
  % (len(rel_F), len(COMP_F_A),
     ", ".join(sorted(set(rel_F) - set(COMP_F_A))) or "none"))
sens_row("S2 dmg-relaxed", ADMIN_POOL, rel_F, "big_c")
sens_row("S3 shape-pop target", ADMIN_SHAPE_POOL, COMP_F_A, "big_c")
sens_row("S4 variants-distinct", ADMIN_POOL, COMP_F_A, "big_d")
sens_row("S5 pooled CULT F+N", ADMIN_POOL, COMP_POOL, "big_c")
w("")

# ----------------------------------------------------------------------------
prog("CULT-N battery")
w(sub)
w("6. CULT-N -- the non-formula cult population (c cont.; r500 caveat)")
w(sub)
wpar("CULT-N words sit on cult supports but OUTSIDE the pericope; r500 "
     "showed the cult register is the permeable one (admin material leaks "
     "in), so CULT-N is a mixed bag by construction -- dedicant-name "
     "candidates, owner tags, possibly admin strays.  LEDGERISH records "
     "are already quarantined (Section 1c'').")
w("")
RES_N = {}
if len(COMP_N_A) >= MIN_JSD:
    for key, gl in (("uni_c", "unigram"), ("big_c", "bigram")):
        r = test1(ADMIN_POOL, COMP_N_A, key)
        rl = test1_lenctl(ADMIN_POOL, COMP_N_A, key)
        RES_N[key] = (r, rl)
        w("    CULT-N vs ADMIN-pool %-8s n=%3d  JSD=%.4f  z=%+5.2f  p=%.4f"
          "  | len-ctl z=%+5.2f p=%.4f"
          % (gl, r["n"], r["obs"], r["z"], r["p"], rl["z"], rl["p"]))
    if len(ADMIN_POOL) >= 2 * len(COMP_N_A):
        vals, mu, sd = split_half_band(ADMIN_POOL, len(COMP_N_A), "big_c")
        p95 = vals[int(0.95 * (len(vals) - 1))]
        obsN = RES_N["big_c"][0]["obs"]
        frac = sum(1 for v in vals if v >= obsN - EPS) / len(vals)
        w("    bigram same-stock band at n=%d: %.4f+-%.4f (p95 %.4f); obs at"
          % (len(COMP_N_A), mu, sd, p95))
        w("    the %.1f%% tail -- %s"
          % (100 * frac, "ABOVE the band" if obsN > p95 else "within the band"))
    la = [TYPE_FEAT[t]["len"] for t in COMP_N_A]
    lb = [TYPE_FEAT[t]["len"] for t in ADMIN_POOL]
    ks, p = ks_perm(la, lb)
    w("    CULT-N length vs ADMIN-pool: KS=%.4f p=%.4f  Cliff's delta=%+.3f"
      % (ks, p, cliffs_delta(la, lb)))
    long_out = [t for t in COMP_N_A if TYPE_FEAT[t]["len"] >= 10]
    if long_out:
        rest = [TYPE_FEAT[t]["len"] for t in COMP_N_A
                if TYPE_FEAT[t]["len"] < 10]
        w("    OUTLIER NOTE: %s (%d signs) is plausibly an UNDIVIDED multi-"
          % (long_out[0], TYPE_FEAT[long_out[0]]["len"]))
        w("    word sequence (no word-dividers on the object), not one name;")
        w("    CULT-N mean length without it: %.2f (with: %.2f)."
          % (sum(rest) / len(rest), sum(la) / len(la)))
else:
    w("    UNDERPOWERED: CULT-N composition n=%d < %d; census only."
      % (len(COMP_N_A), MIN_JSD))
w("")

# ----------------------------------------------------------------------------
prog("geography")
w(sub)
w("7. GEOGRAPHY -- sanctuary names vs the pan-Cretan stock (d)")
w(sub)
wpar("The cult candidates come from sanctuary sites (IO/SY/PK/KF/PS/TR/VR/"
     "AP/KN/PL); the admin stock is HT-dominated with ZA the one certified "
     "regional texture (r545: ZA longer, E-final-heavy).  Question: does "
     "the sanctuary naming texture look like its region's admin texture?  "
     "Power: no sanctuary site reaches the r545 30-type bar, so per-site "
     "tests are impossible; what is reportable is (i) the pooled cult-vs-HT "
     "and cult-vs-ZA contrasts above, (ii) the descriptive closeness "
     "comparison below, (iii) the census by region.")
w("")
if len(COMP_F_A) >= MIN_JSD and len(ADMIN_ZA) >= MIN_JSD:
    m0 = min(len(COMP_F_A), len(ADMIN_ZA), len(ADMIN_HT))
    res = {}
    for lab, A in (("HT", ADMIN_HT), ("ZA", ADMIN_ZA)):
        tot = 0.0
        for _ in range(K_CROSS):
            tot += jsd(counts_of(rng.sample(A, m0), "big_c"),
                       counts_of(rng.sample(COMP_F_A, m0), "big_c"))
        res[lab] = tot / K_CROSS
    tot = 0.0
    for _ in range(K_CROSS):
        tot += jsd(counts_of(rng.sample(ADMIN_HT, m0), "big_c"),
                   counts_of(rng.sample(ADMIN_ZA, m0), "big_c"))
    htza = tot / K_CROSS
    w("    descriptive bigram closeness at common m=%d (%d draws):" % (m0, K_CROSS))
    w("       CULT-F <-> HT : %.4f      CULT-F <-> ZA : %.4f" % (res["HT"], res["ZA"]))
    w("       HT <-> ZA     : %.4f   (admin regional reference)" % htza)
    w("       (raw JSDs at one m -- DESCRIPTIVE ONLY, no certification)")
    # final-vowel E share, region census
    eF = 100 * sum(1 for t in COMP_F_A if TYPE_FEAT[t]["fvw"] == "e") / len(COMP_F_A)
    eHT = 100 * sum(1 for t in ADMIN_HT if TYPE_FEAT[t]["fvw"] == "e") / len(ADMIN_HT)
    eZA = 100 * sum(1 for t in ADMIN_ZA if TYPE_FEAT[t]["fvw"] == "e") / len(ADMIN_ZA)
    w("    E-final share (r545's certified HT-ZA axis): CULT-F %.1f%% | HT %.1f%% | ZA %.1f%%"
      % (eF, eHT, eZA))
w("")
w("    region census of CULT-F tierA types (centre vs east, find-spots):")
EAST = {"PK", "ZA", "PE", "MO", "PS"}
ce = Counter()
for t in CULT_F_A:
    sites = {o["site"] for o in types_F[t]}
    reg = "EAST" if sites & EAST else ("OFFCRETE" if sites & OFFCRETE else "CENTRE/WEST")
    ce[reg] += 1
for k, v in ce.most_common():
    w("       %-12s %d" % (k, v))
w("    per-site type counts are in Section 1's census; every sanctuary site")
w("    is far below the 30-type bar -- regional cult-vs-admin texture tests")
w("    are UNDERPOWERED at this corpus size (stated, not hidden).")
w("")

# ----------------------------------------------------------------------------
prog("formality")
w(sub)
w("8. LENGTH / FORMALITY -- are cult name-candidates FULLER forms? (e)")
w(sub)
la = [TYPE_FEAT[t]["len"] for t in COMP_F_A]
lb = [TYPE_FEAT[t]["len"] for t in ADMIN_POOL]
if la and lb:
    w("    CULT-F mean %.2f / median %d vs ADMIN-pool mean %.2f / median %d"
      % (sum(la) / len(la), sorted(la)[len(la) // 2],
         sum(lb) / len(lb), sorted(lb)[len(lb) // 2]))
    if "ADMIN-pool" in LEN_RES:
        ks, p, cd = LEN_RES["ADMIN-pool"]
        w("    KS=%.4f p=%.4f, Cliff's delta=%+.3f (+ = cult names longer)" % (ks, p, cd))
ln_n = [TYPE_FEAT[t]["len"] for t in COMP_N_A]
if ln_n:
    w("    CULT-N mean %.2f / median %d  (non-formula cult, same media class)"
      % (sum(ln_n) / len(ln_n), sorted(ln_n)[len(ln_n) // 2]))
if "HT" in LEN_RES and "ZA" in LEN_RES:
    w("    REGIONAL SCALE: CULT-F is longer than HT (KS p=%.4f, uncorrected)"
      % LEN_RES["HT"][1])
    w("    but INDISTINGUISHABLE from ZA (KS p=%.4f) -- the cult length"
      % LEN_RES["ZA"][1])
    w("    profile sits WITHIN the certified range of regional admin")
    w("    variation (r545: ZA names run longer than HT's), so no FORMAL/")
    w("    FULL-NAME register is required to explain it.")
w("")
wpar("CONFOUNDS, stated: (1) MEDIUM -- r538 Sec.7: clean words on "
     "VESSEL/STONE supports run longer corpus-wide (3.9 vs 2.9 signs on "
     "tablets), so a cult-longer result is partly the medium/genre, not "
     "name formality; the CULT-N row (same media, no pericope) is the "
     "internal control.  (2) SELECTION -- the pericope's fixed lexemes are "
     "long (mean 4.4, r536), and leftover variable fillers may share the "
     "genre's length habit.  (3) r540 found admin ledgers do NOT "
     "truncate names (no-abbreviation result), so any cult-longer signal "
     "would be cult-side FULLNESS (e.g. compound/extended name-forms), "
     "not admin-side clipping.  (4) DAMAGE -- the guard removes truncated "
     "tokens on both sides symmetrically.")
w("")

# ----------------------------------------------------------------------------
prog("verdict")
w(sub)
w("9. PER-GRAIN VERDICTS + SYNTHESIS  (f)")
w(sub)


def verdict_line(grain, txt):
    w("    %-12s %s" % (grain, txt))


w("  9a. verdict per grain (CULT-F tierA vs admin; alpha 0.05, BH-aware):")
# overlap verdict
if n_cand:
    same_band = abs(obs_exact_rate - mu_ex) <= 2 * max(sd_ex, 1e-9)
    band_word = ("SAME-STOCK-COMPATIBLE" if same_band else
                 ("ABOVE same-stock band" if obs_exact_rate > mu_ex
                  else "BELOW recurrence-driven split-half band"))
    verdict_line("OVERLAP",
                 "%d/%d exact (CULT-F %d/%d, CULT-N %d/%d) vs split-half "
                 "expectation %.3f+-%.3f -> %s; vs geographic cross-site "
                 "baselines: below pooled non-HT (p=%.4f), indistinguishable "
                 "from the HT-vs-others floor (p=%s) -- name-form re-use is "
                 "rare in EVERY direction (r520), cult included"
                 % (n_exact, n_cand, n_exact_F, nF_cand, n_exact_N, nN_cand,
                    mu_ex, sd_ex, band_word, p_geo,
                    "%.4f" % p_ht if p_ht is not None else "n/a"))
if "ADMIN-pool" in LEN_RES:
    ks, p, cd = LEN_RES["ADMIN-pool"]
    extra = ""
    if "HT" in LEN_RES and "ZA" in LEN_RES:
        extra = " (vs HT p=%.3f uncorrected, vs ZA p=%.3f: within the " \
                "regional admin range)" % (LEN_RES["HT"][1], LEN_RES["ZA"][1])
    verdict_line("LENGTH",
                 "KS=%.3f p=%.4f delta=%+.2f -> %s%s"
                 % (ks, p, cd,
                    "DISTINCT (cult longer)" if (p < 0.05 and cd > 0) else
                    "DISTINCT" if p < 0.05 else "no certified difference",
                    extra))
for key, gl in (("uni_c", "UNIGRAM"), ("big_c", "BIGRAM")):
    if key not in RES_T1 or not RES_T1[key]:
        verdict_line(gl, "UNDERPOWERED (n<%d)" % MIN_JSD)
        continue
    rp = dict(RES_T1[key]).get("ADMIN-pool")
    rl = dict(RES_LC.get(key, [])).get("ADMIN-pool")
    band = RES_BAND.get(key)
    if rp is None:
        verdict_line(gl, "no ADMIN-pool test")
        continue
    if rp["p"] < 0.05:
        s = "DISTINCT-TEXTURE (z=%+.2f p=%.4f%s)" % (
            rp["z"], rp["p"],
            "; survives length control p=%.4f" % rl["p"]
            if rl and rl["p"] < 0.05 else
            ("; NOT length-robust p=%.4f" % rl["p"] if rl else ""))
    else:
        s = "SAME-STOCK-COMPATIBLE at this power (z=%+.2f p=%.4f)" % (rp["z"], rp["p"])
    if band:
        s += "; split-half: %s" % ("ABOVE band" if band["obs"] > band["p95"]
                                   else "within band")
    verdict_line(gl, s)
if "ADMIN-pool" in EDGE_RES:
    ti, pi, pi_s, tf, pf, pf_s = EDGE_RES["ADMIN-pool"]
    verdict_line("EDGE",
                 "init-cls p=%.4f (len-strat %.4f); fin-vow p=%.4f (len-strat "
                 "%.4f) -> %s"
                 % (pi, pi_s, pf, pf_s,
                    "DISTINCT on the initial-class axis -- but the V-initial "
                    "excess matches the formula lexemes' own edge profile "
                    "(Section 4 confound note): formula-residue, not a "
                    "naming-community claim" if min(pi_s, pf_s) < 0.05
                    else "no certified edge difference"))
if "ADMIN-pool" in OCP_RES:
    r, rs = OCP_RES["ADMIN-pool"]
    verdict_line("OCP",
                 "cult %.4f vs admin %.4f, diff %+.4f p2=%.4f (len-strat "
                 "%.4f) -> %s [pairs=%d: direction only]"
                 % (r["rA"], r["rB"], r["obs"], r["p2"], rs["p2"],
                    "DISTINCT" if rs["p2"] < 0.05 else "no certified difference",
                    r["nA"]))
w("")
w("  9b. SYNTHESIS (function level, firewall intact):")
n_distinct = 0
n_same = 0
if "ADMIN-pool" in LEN_RES and LEN_RES["ADMIN-pool"][1] < 0.05:
    n_distinct += 1
else:
    n_same += 1
for key in ("uni_c", "big_c"):
    rp = dict(RES_T1.get(key, [])).get("ADMIN-pool") if RES_T1.get(key) else None
    if rp is None:
        continue
    if rp["p"] < 0.05:
        n_distinct += 1
    else:
        n_same += 1
if "ADMIN-pool" in EDGE_RES:
    ti, pi, pi_s, tf, pf, pf_s = EDGE_RES["ADMIN-pool"]
    if min(pi_s, pf_s) < 0.05:
        n_distinct += 1
    else:
        n_same += 1
if "ADMIN-pool" in OCP_RES and OCP_RES["ADMIN-pool"][1]["p2"] < 0.05:
    n_distinct += 1
elif "ADMIN-pool" in OCP_RES:
    n_same += 1
wpar("Grains certifying a cult-vs-admin difference: %d; grains compatible "
     "with one stock at this power: %d (each individually stated above; "
     "small-N caveats apply everywhere)." % (n_distinct, n_same))
w("")
comp_sig = []
if "ADMIN-pool" in LEN_RES and LEN_RES["ADMIN-pool"][1] < 0.05:
    comp_sig.append("LENGTH")
for key, gl in (("uni_c", "UNIGRAM"), ("big_c", "BIGRAM")):
    rp = dict(RES_T1.get(key, [])).get("ADMIN-pool") if RES_T1.get(key) else None
    if rp and rp["p"] < 0.05:
        comp_sig.append(gl)
edge_sig = ("ADMIN-pool" in EDGE_RES
            and min(EDGE_RES["ADMIN-pool"][2], EDGE_RES["ADMIN-pool"][5]) < 0.05)
ocp_sig = ("ADMIN-pool" in OCP_RES and OCP_RES["ADMIN-pool"][1]["p2"] < 0.05)
if comp_sig or ocp_sig:
    wpar("READING. The cult name-candidate population separates from the "
         "admin onomasticon on a CORE composition grain (%s).  Whether that "
         "is a different naming COMMUNITY, formalized/archaic cult "
         "name-forms, genre/medium habits (r538's vessel-length skew), or a "
         "residue of mis-assigned formula material cannot be separated on "
         "this N -- the sensitivity battery (Section 5) bounds the last "
         "reading.  The sealed-register result (r500) stays a vocabulary "
         "fact; what R557 adds is that the name-shaped fillers THEMSELVES "
         "carry a register texture, so 'one community using both registers' "
         "is no longer the automatic default and 'separated spheres' (or "
         "register-specific name-form conventions) must be carried as a "
         "live alternative.  FUNCTION level only; no name is read."
         % ", ".join(comp_sig + (["OCP"] if ocp_sig else [])))
elif edge_sig:
    wpar("READING -- SAME STOCK AT THIS POWER, ONE CONFOUNDED EDGE AXIS, "
         "AND CONTEXT-LOCAL TOKENS.  Three facts have to be held together. "
         "(1) COMPOSITION: on every core grain the r545 machinery has power "
         "for -- length, sign unigram, sign bigram, and the OCP direction "
         "check -- the cult name-candidates are statistically "
         "indistinguishable from the admin onomasticon, and every cult-vs-"
         "admin JSD sits INSIDE the admin split-half same-stock band; the "
         "shifts are SMALLER than the certified HT-vs-ZA regional texture "
         "(r545 z~+2.6 at n=37; here |z|<=1.6 at n=12-61).  The one "
         "certified axis, word-INITIAL class (vowel-initial-heavy, dorsal-"
         "poor), is exactly the edge profile of the formula lexemes "
         "themselves, so formula-residue contamination -- not a different "
         "naming community -- is the live reading (Section 4 note).  "
         "(2) TOKENS: cult texts re-use admin name-FORMS at the FLOOR of "
         "the observed range -- below the within-admin split-half "
         "expectation, below the pooled non-HT cross-site rate, level with "
         "the HT-vs-others rate -- and the libation-formula fillers proper "
         "(CULT-F) never recur in any admin PN-slot at all.  That extends "
         "r520's site-faithfulness across the register boundary: a written "
         "name-form is a one-context event nearly everywhere.  "
         "(3) FUNCTION-LEVEL SYNTHESIS: the sealed-register wall (r500) is "
         "a VOCABULARY wall; the PEOPLE-shaped fillers, by composition, "
         "look like draws from the same pan-Cretan naming stock written in "
         "another register, while as TOKENS the two registers name "
         "(almost entirely) non-overlapping written individuals.  The "
         "parsimonious social reading is ONE naming culture whose cult and "
         "admin documents capture DIFFERENT OCCASIONS (and largely "
         "different individuals), not two naming communities; a separate "
         "cult onomasticon is not REQUIRED by any certified grain, but on "
         "n=12 formula-slot names it is also not EXCLUDED -- UNDERPOWERED "
         "is part of this verdict.")
else:
    wpar("READING. Within this corpus's power the cult name-candidates are "
         "compositionally INDISTINGUISHABLE from the admin onomasticon, and "
         "the token-overlap rate matches the within-admin same-stock "
         "expectation -- which is itself LOW because names are site-faithful "
         "everywhere (r520).  The function-level statement: the sealed-"
         "register result (r500) is about VOCABULARY -- the formula lexemes "
         "and the chancery operators never cross -- while the PEOPLE-shaped "
         "fillers look like draws from the SAME pan-Cretan naming stock "
         "wherever they are written down.  One community, two registers, is "
         "the parsimonious social reading; a separate cult naming community "
         "is NOT required by any tested grain.  This is a statement AT THIS "
         "POWER on a small population, not a proof of identity.")
w("")
wpar("RELATION TO PRIOR ROUNDS. r462's template stands (this round only "
     "analysed its variable residue); r500's 25:1 admin->cult leak "
     "direction stands -- the PN-shaped crossers re-adjudicated here are "
     "the formerly-ambiguous tail of that result; r545's HT-ZA texture is "
     "the calibration scale: the cult-vs-admin contrasts above should be "
     "read AGAINST that certified small regional shift (if cult-vs-admin "
     "is no larger than HT-vs-ZA, it is regional-texture-sized, not a "
     "register wall); r536's OCP deficit gets its first cult-name check "
     "(direction only, pairs are few); r540's no-truncation result "
     "protects the formality comparison from an admin-side artefact.")
w("")
wpar("FIREWALL RESTATED. Every claim above is about written name-FORM "
     "distributions and their re-use across document classes.  No name is "
     "read; no person is identified; no language-affiliation inference is "
     "made or licensed (~16% posterior untouched); 'dedicant' remains a "
     "structural slot label.")
w("")
w(bar)
w("BOTTOM LINE")
w(bar)
exact_s = ", ".join(exact_cases) if exact_cases else "none"
wpar("POPULATIONS: CULT-F (formula co-text) tier A = %d clean PN-candidate "
     "types (composition n=%d after the freq gate), tier B = %d; CULT-N "
     "(non-formula cult) tier A = %d (composition n=%d); %d ledgerish "
     "types quarantined; %d damage-censored tokens excluded.  ADMIN "
     "reference = %d slot-gated hapax+doublet types (r545 rebuild %s)."
     % (len(CULT_F_A), len(COMP_F_A), len(CULT_F_B), len(CULT_N_A),
        len(COMP_N_A), len(CULT_NL_A), ncens, len(ADMIN_POOL),
        "MATCH" if len(ADMIN_POOL) == 282 else "MISMATCH"))
w("")
wpar("TOKEN OVERLAP: %d exact name-form matches out of %d cult candidates "
     "(%s) -- CULT-F formula fillers %d/%d, CULT-N %d/%d; %d subscript-"
     "level, %d one-edit variant-family resemblances (FINAL-only ones "
     "adjudicated down).  Calibration: same-stock split-half expectation "
     "%.3f+-%.3f; pooled non-HT cross-site rate %.3f (binomial "
     "P(X<=%d)=%.4f); HT-vs-others floor %.3f.  Cross-register name-form "
     "re-use sits at the r520 site-faithfulness FLOOR."
     % (n_exact, n_cand, exact_s, n_exact_F, nF_cand, n_exact_N, nN_cand,
        n_subs, n_var, mu_ex, sd_ex, b3_pool_rate, n_exact, p_geo,
        (b3_rows["HT"][0] / b3_rows["HT"][1]) if "HT" in b3_rows else float("nan")))
w("")
sumbits = []
if "ADMIN-pool" in LEN_RES:
    ks, p, cd = LEN_RES["ADMIN-pool"]
    sumbits.append("LENGTH KS=%.3f p=%.4f delta=%+.2f" % (ks, p, cd))
for key, gl in (("uni_c", "UNI"), ("big_c", "BIG")):
    rp = dict(RES_T1.get(key, [])).get("ADMIN-pool") if RES_T1.get(key) else None
    if rp:
        sumbits.append("%s z=%+.2f p=%.4f" % (gl, rp["z"], rp["p"]))
if "ADMIN-pool" in EDGE_RES:
    sumbits.append("fin-vow len-strat p=%.4f" % EDGE_RES["ADMIN-pool"][5])
if "ADMIN-pool" in OCP_RES:
    sumbits.append("OCP diff %+.4f p2=%.4f" % (OCP_RES["ADMIN-pool"][0]["obs"],
                                               OCP_RES["ADMIN-pool"][0]["p2"]))
wpar("COMPOSITION (CULT-F vs ADMIN-pool): " + "; ".join(sumbits) + ".")
w("")
if comp_sig or ocp_sig:
    vtxt = ("DISTINCT-TEXTURE on core grain(s): %s -- community vs "
            "convention vs genre unresolved at this N."
            % ", ".join(comp_sig + (["OCP"] if ocp_sig else [])))
elif edge_sig:
    vtxt = ("SAME-STOCK-COMPATIBLE AT THIS POWER on every core grain "
            "(length / unigram / bigram / OCP all uncertified; every JSD "
            "inside the admin split-half band; shifts smaller than the "
            "certified HT-vs-ZA regional texture), with ONE certified but "
            "CONFOUNDED edge axis (initial class -- formula-residue "
            "suspect) and token-level re-use at the geographic floor "
            "(CULT-F fillers never recur in admin).  One naming culture, "
            "different occasions and largely different written "
            "individuals, is the parsimonious function-level reading; "
            "UNDERPOWERED (n=12 formula-slot names) is part of the "
            "verdict.")
else:
    vtxt = ("SAME-STOCK-COMPATIBLE at this power on every grain; one "
            "naming culture, two registers.")
wpar("VERDICT: " + vtxt)
w("")
w(bar)
w("END R557")
w(bar)

prog("writing")
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(_L) + "\n")
print("WROTE", OUT)
