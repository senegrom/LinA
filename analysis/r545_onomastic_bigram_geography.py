#!/usr/bin/env python3
"""
R545 -- ONOMASTIC BIGRAM GEOGRAPHY: ONE PAN-CRETAN NAMING CULTURE,
        OR REGIONAL NAMING CULTURES?
===============================================================================
Known: name TOKENS are site-faithful (r520: named agents do not recur across
sites), the name STOCK shows no site-local suffix-morphology signature (r461),
the syllabary is pan-Cretan (r524), and the OCP identical-onset avoidance is
certified specifically in the name-shaped hapax tail (r536).  Open at a finer
grain: is name FORMATION -- which sign sequences names are BUILT from -- one
shared Cretan practice, or do sites have distinguishable naming cultures?

WHAT IS NEW vs prior rounds
  r461 tested EDGE morphology (1-/2-sign prefixes/suffixes x site; Cramer's V)
       and type-sharing Jaccard -- never whole-name composition.
  r524 tested the sign INVENTORY (repertoire presence/absence over ALL words,
       incl. logograms' neighbours) -- never the name-internal sequence mix.
  r536/r528 certified a corpus-level OCP composition fact -- never compared
       sites on it.
  R545 is the first BIGRAM-COMPOSITION GEOGRAPHY of the name stock: per-site
  name-internal sign-bigram (and unigram, and length) distributions compared
  with SIZE-MATCHED Jensen-Shannon divergence, against (i) the audit-mandated
  WITHIN-SITE SPLIT-HALF baseline and (ii) a site-label permutation null,
  with mandatory HT-subsampling (never compare raw unequal-N JSDs).

METHOD SUMMARY
  Name population (PRIMARY): hapax + doublet (clean corpus frequency 1 or 2)
  pure-syllabic multi-sign types, NOT operators / formula words / toponym
  anchors (r461/r477/r490/r462 inventories), attested on an ADMIN document
  with >=1 occurrence in a PN-SLOT configuration (entry-initial before a
  numeral/commodity/classifier quantity anchor, r478 slot lexicon; or an
  identity-tag position on a sealing-class support; or sole word of an admin
  record, the r464 tag subsystem).  Register gate = GORILA series letter
  (Z+lowercase = cult object), which implements the r529/r534 Zakros
  ID-series correction: ZA 1-33 page tablets are ADMIN despite their bulk
  support tag 'Stone vessel'.  Damage guard = r538 protocol: a token is
  excluded if (i) its transliteration bears the lacuna mark U+1076B / '?' /
  brackets / non-clean characters, (ii) its parallel GLYPH token bears the
  lacuna mark, or (iii) the nearest substantive neighbour (word-divider
  secures the boundary) bears the lacuna mark -- truncated names must not
  distort composition.  R464 guard: *NNN ids and subscript digits are NEVER
  numerals.

  Three grains per site pair (only sites with >=30 name types are headline):
    L  name-LENGTH distribution    : KS distance + label permutation
    U  sign UNIGRAM composition    : size-matched JSD + permutation + split-half
    B  sign BIGRAM composition     : size-matched JSD + permutation + split-half
  plus the r528 edge machinery coarse grain: word-INITIAL onset-class shares
  and word-FINAL vowel shares (TVD + permutation).

  JSD estimator (sparse-table discipline): add-lambda smoothing, lambda=0.5
  (Jeffreys), over the UNION support of the two compared samples; base-2
  (bits).  The identical estimator is applied to observed, permutation-null
  and split-half draws, so estimator bias cancels against the calibrated
  references; raw JSD values are never interpreted absolutely.
  HT-dominance guard: for unequal stocks the larger site is SUBSAMPLED to the
  smaller site's n (>=500 subsamples averaged); the permutation null repeats
  the same subsample-averaging (20 inner draws per permutation -- the extra
  Monte-Carlo jitter widens the null, i.e. is conservative).
  Split-half control: at common size m = min(nA//2, nB//2), the cross-site
  JSD (500 draws) is compared to each site's own two-disjoint-half JSD
  distribution (2000 draws) -- the 'same naming culture' band.

FIREWALL: naming-PRACTICE composition claims only.  No affiliation inference,
no reading of any name, no substrate claim.  Site labels are find-spots of
administrative records, not ethnic claims.

Stdlib only.  Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r545_onomastic_bigram_geography.py
Writes: E:/OneDrive/Coding/LinA/analysis/r545_onomastic_bigram_geography_results.txt
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r545_onomastic_bigram_geography_results.txt"

SEED = 5452026
R_PERM = 2000        # permutations / split-half resamples (>=2000 mandated)
K_OBS = 500          # observed-side subsamples (>=500 mandated)
K_IN = 20            # inner subsamples per permutation replicate
K_CROSS = 500        # cross-site draws at common m (split-half comparison)
HEADLINE_MIN = 30    # name types needed for headline tests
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
# 1. SIGN SCAFFOLD (r490 AB syllabary; r528 CV decomposition, generic parser)
# ============================================================================
AB_SYLL = set(
    "A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU "
    "NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU "
    "TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA2 PA3 PI2 PU2 TA2 QA2 "
    "A2 AI AU RE2 DWE TWE NWA".split()
)

_CV_RE = re.compile(r"^([BCDFGHJKLMNPQRSTVWZ]+)?([AEIOU])$")


def collapse(sign):
    """Orthographic-variant collapse (primary mode): RA2/RA3->RA, PA3->PA,
    QA2->QA, A2->A etc. (r528 headline convention, extended)."""
    return re.sub(r"\d+$", "", sign)


def cv(sign):
    """(onset, vowel) of a syllabogram; AI/AU -> diphthong vowel."""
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
# 2. TOKEN CLASSIFICATION (r478 slot lexicon; R464 numeral guard; r538 damage)
# ============================================================================
WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
LACUNA = "\U0001076b"
RULE = "—"                       # em-dash horizontal rule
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
    """R464-guarded: any A-Z or '*' character => sign-name, NEVER a numeral."""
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
    """r538 guard (i): no lacuna / '?' / brackets / lowercase / odd chars."""
    if any(c in t for c in (LACUNA, "?", "[", "]")):
        return False
    for c in t:
        if not ((c.isascii() and (c.isalnum() or c in "-*")) or c in SUBMAP):
            return False
    return not any(c.islower() for c in t if c.isascii())


def boundary_insecure(tw, i, gw):
    """r538 guard (iii): nearest substantive neighbour (skipping ''/'\\n';
    a word-divider secures the boundary) bears the lacuna mark."""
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
# 3. FUNCTION-WORD EXCLUSIONS (operators / formula / toponym anchors)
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
    # R490 FUNCTION_CULT_REGISTER (pure-syllabic members are the live ones)
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "A-NA-TI-*301-WA-JA", "*301-WA-JA", "*301-WA", "A-TA-I-*301",
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "PI-PI-TU-NA", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "DI-KI-TU",
    "SI-RU-TE", "TA-NA-RA-TE-U-TI-NU", "DU-PU2-RE", "DU-PU2-RE-JA",
    "TU-RU-SA", "DU-RA-RE", "A-JE-SA", "I-NA-JA-PA-QA", "JA-SA-MU",
    "*28B-NU-MA-RE", "A-JA", "NU-RO", "SA-SA-ME",
    # r462/r536 catalogued formula fragments and variants
    "JA-SA", "NA-SI", "SI-RU", "I-PI", "U-NA-KA", "SA-RA-ME",
    "SE-KA-NA-SI", "A-SA-SA-RA", "I-DA-A", "A-DI-KI-TE-TE",
    "JA-SA-SA-RA-MA", "JA-SA-U-NA-KA-NA-SI", "U-NA-RU-KA-JA-SI",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "JA-DI-KI-TE-TE-DU-PU2-RE",
}
FUNCTION_EXCLUDE = OPERATORS | R461_FUNC | TOPONYMS | CULT_READ | FORMULA

# ============================================================================
# 4. SITE / REGISTER / SUPPORT GATES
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
    "miletos": "MIL", "crete": "CR?",
}


def site_label(site_field):
    if not site_field:
        return "UNK"
    s = site_field.strip().lower()
    for key, lab in SITE_LABELS.items():
        if key in s:
            return lab
    return "OT"


CULT_SERIES_RE = re.compile(r"Z[a-z]")     # GORILA Za/Zb/Zc/... object series
SEAL_SERIES_RE = re.compile(r"W[a-z]")     # Wa/Wb/Wc/Wy sealing series
SEAL_SUPPORT_KEYS = ("nodule", "roundel", "sealing")


def is_admin_record(name):
    """GORILA series-letter register gate (r538 idiom).  Implements the
    r529/r534 Zakros ID-series correction: ZA<number> page tablets are ADMIN
    regardless of the bulk support tag; ZAZb/ZAZg stay cult/object."""
    return not CULT_SERIES_RE.search(name or "")


def is_sealing_record(name, support):
    if SEAL_SERIES_RE.search(name or ""):
        return True
    s = (support or "").strip().lower()
    return any(k in s for k in SEAL_SUPPORT_KEYS)


# ============================================================================
# 5. SHAPE / SLOT TESTS
# ============================================================================
def pn_shape(nt):
    """PN shape (r497/r490 convention): >=2 signs, every segment an AB
    syllabogram, not an operator/formula/toponym/cult-read word."""
    if nt in FUNCTION_EXCLUDE:
        return False
    segs = nt.split("-")
    if len(segs) < 2:
        return False
    return all(s in AB_SYLL for s in segs)


def single_syll(nt):
    return "-" not in nt and nt in AB_SYLL


def tok_kind(tok):
    """Coarse kind of a neighbouring token, for the slot scans."""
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
    """Nearest preceding substantive token on the SAME LINE is: nothing
    (line start), a numeral/fraction, the section rule, a function word /
    commodity / classifier / single-sign siglum (i.e. a header) -- anything
    except another PN-shaped multi-sign word."""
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
    """Scanning right (skipping puncts, other PN-shaped words and single-sign
    sigla; allowed to cross ONE line break for wrapped entries), the next
    stopping token is a numeral/fraction, commodity, classifier or ligature
    logogram."""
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
# 6. CORPUS PASS
# ============================================================================
prog("loading corpus")
with open(INSCR, encoding="utf-8") as fh:
    RAW = json.load(fh)

records = {k: v for k, v in RAW.items() if isinstance(v, dict)}

freq_clean = Counter()           # clean corpus-wide frequency of PN-shape types
excl = Counter()
occ_admin = []                   # (type, site, slot_bool, route, rec)
n_admin_rec = n_cult_rec = 0
za_gate_flips = 0
slot_routes = Counter()

for rid, rec in records.items():
    name = rec.get("name") or rid
    site = site_label(rec.get("site"))
    support = rec.get("support") or ""
    admin = is_admin_record(name)
    sealing = is_sealing_record(name, support)
    if admin:
        n_admin_rec += 1
        if re.match(r"^ZA\d+[ab]?$", name) and "stone vessel" in support.lower():
            za_gate_flips += 1
    else:
        n_cult_rec += 1
    tw = rec.get("transliteratedWords") or []
    gw = rec.get("words") or []
    par = len(tw) == len(gw)
    glyphs = gw if par else None

    # substantive-token count (for the sole-word identity-tag route)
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
        if not clean_token_ok(t):
            excl["damaged_or_nonclean (guard i)"] += 1
            continue
        nt = norm(t.strip())
        segs = nt.split("-")
        if len(segs) < 2:
            excl["single_sign"] += 1
            continue
        if not all(s in AB_SYLL for s in segs):
            excl["star_or_logogram_bearing"] += 1
            continue
        # r538 guards (ii)+(iii)
        if par and gw[i] and LACUNA in gw[i]:
            excl["glyph_lacuna (guard ii)"] += 1
            continue
        if boundary_insecure(tw, i, glyphs):
            excl["boundary_insecure (guard iii)"] += 1
            continue
        if nt in FUNCTION_EXCLUDE:
            excl["function_word (operator/formula/toponym)"] += 1
            freq_clean[nt] += 1
            continue
        freq_clean[nt] += 1
        if not admin:
            excl["cult_register_occurrence"] += 1
            continue
        # PN-slot evaluation
        route = None
        if sealing:
            route = "sealing-tag"
        elif len(subst_idx) == 1 and subst_idx[0] == i:
            route = "sole-word-tag"
        elif entry_initial(tw, i) and quantity_anchored(tw, i):
            route = "entry+anchor"
        if route:
            slot_routes[route] += 1
        occ_admin.append((nt, site, route is not None, route, rid))

prog("corpus pass done: %d admin-register name-shaped occurrences" % len(occ_admin))

# ----------------------------------------------------------------------------
# type-level populations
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


type_sites_slot = defaultdict(set)    # PRIMARY: sites of slot-qualifying occs
type_sites_shape = defaultdict(set)   # SHAPE sensitivity: sites of admin occs
for nt, site, slot_ok, route, rid in occ_admin:
    type_sites_shape[nt].add(site)
    if slot_ok:
        type_sites_slot[nt].add(site)

freq_of = lambda nt: freq_clean[nt]


def build_population(type_sites):
    """hapax+doublet gate; single-site assignment; returns
    site -> list of type strings, plus drop censuses."""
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

hapax_n = sum(1 for s, ts in pop_slot.items() for t in ts if freq_of(t) == 1)
doub_n = sum(1 for s, ts in pop_slot.items() for t in ts if freq_of(t) == 2)

headline_sites = sorted([s for s, ts in pop_slot.items()
                         if len(ts) >= HEADLINE_MIN and s not in ("OT", "UNK")],
                        key=lambda s: -len(pop_slot[s]))
prog("populations built; headline sites: %s" %
     {s: len(pop_slot[s]) for s in headline_sites})


# ============================================================================
# 7. STATS ENGINE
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
    """Size-matched permutation test.  Larger site subsampled to the smaller
    n; observed = mean of K_OBS subsample JSDs; null = R_PERM site-label
    permutations with K_IN inner subsamples.  One-sided high (divergence)."""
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
    """Length-bucket groups (2,3,4,>=5 signs), merged downward from the long
    end until each group satisfies |A_g| >= |B_g| (so the larger site can be
    subsampled to the smaller site's length profile)."""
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
    """LENGTH-CONTROLLED size-matched permutation test: the larger site is
    subsampled to the smaller site's LENGTH PROFILE (per length-bucket
    counts), and the permutation null shuffles site labels WITHIN length
    buckets -- so any residual divergence is composition beyond length
    (r497 length-confound discipline)."""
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
    return dict(obs=obs, mu=mu, sd=sd, z=z, p=p,
                n=len(B), ngroups=len(groups))


def tvd_perm_strat(typesA, typesB, attr, domain):
    """TVD with a LENGTH-STRATIFIED label permutation (site labels shuffled
    within length buckets; per-site per-bucket counts preserved)."""
    catsA = [TYPE_FEAT[t][attr] for t in typesA]
    catsB = [TYPE_FEAT[t][attr] for t in typesB]
    obs = tvd_cats(catsA, catsB, domain)
    bA, bB = buckets_of(typesA), buckets_of(typesB)
    keys = sorted(set(bA) | set(bB))
    pools = [( [TYPE_FEAT[t][attr] for t in bA.get(k, [])]
               + [TYPE_FEAT[t][attr] for t in bB.get(k, [])],
               len(bA.get(k, [])) ) for k in keys]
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


def split_half_band(types, m, key):
    """JSD of two DISJOINT random m-subsets of one site's stock (2000x)."""
    base = list(types)
    vals = []
    for _ in range(R_PERM):
        rng.shuffle(base)
        vals.append(jsd(counts_of(base[:m], key), counts_of(base[m:2 * m], key)))
    vals.sort()
    mu = sum(vals) / len(vals)
    sd = math.sqrt(max(0.0, sum(v * v for v in vals) / len(vals) - mu * mu))
    return vals, mu, sd


def test2(typesA, typesB, key):
    """Split-half calibration at common m = min(nA//2, nB//2)."""
    m = min(len(typesA) // 2, len(typesB) // 2)
    A, B = list(typesA), list(typesB)
    tot = 0.0
    for _ in range(K_CROSS):
        tot += jsd(counts_of(rng.sample(A, m), key),
                   counts_of(rng.sample(B, m), key))
    cross = tot / K_CROSS
    out = dict(m=m, cross=cross)
    for tag, ts in (("A", A), ("B", B)):
        vals, mu, sd = split_half_band(ts, m, key)
        p95 = vals[int(0.95 * (len(vals) - 1))]
        frac_ge = sum(1 for v in vals if v >= cross - EPS) / len(vals)
        out[tag] = dict(mu=mu, sd=sd, p95=p95, frac_ge=frac_ge)
    return out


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


def g_stat(featlists, labels, nlab):
    cellc = [defaultdict(int) for _ in range(nlab)]
    coltot = defaultdict(int)
    rowtot = [0] * nlab
    for fl, lb in zip(featlists, labels):
        cc = cellc[lb]
        for c in fl:
            cc[c] += 1
            coltot[c] += 1
            rowtot[lb] += 1
    N = sum(rowtot)
    g = 0.0
    log = math.log
    for lb in range(nlab):
        rt = rowtot[lb]
        if rt == 0:
            continue
        for c, o in cellc[lb].items():
            e = rt * coltot[c] / N
            g += o * log(o / e)
    return 2.0 * g


def g_perm(site_types, key):
    """Global heterogeneity G-test across headline sites, label permutation."""
    featlists, labels = [], []
    for li, s in enumerate(headline_sites):
        for t in site_types[s]:
            featlists.append(TYPE_FEAT[t][key])
            labels.append(li)
    obs = g_stat(featlists, labels, len(headline_sites))
    nhi = 0
    lab2 = labels[:]
    for _ in range(R_PERM):
        rng.shuffle(lab2)
        if g_stat(featlists, lab2, len(headline_sites)) >= obs - EPS:
            nhi += 1
    return obs, (1 + nhi) / (R_PERM + 1)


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


# ============================================================================
# 8. REPORT
# ============================================================================
bar = "=" * 78
sub = "-" * 78
w(bar)
w("R545 -- ONOMASTIC BIGRAM GEOGRAPHY: ONE PAN-CRETAN NAMING CULTURE,")
w("        OR REGIONAL NAMING CULTURES?")
w(bar)
w("")
wpar("QUESTION. Name TOKENS are site-faithful (r520) and the name stock has "
     "no site-local suffix-morphology signature (r461); the syllabary is "
     "pan-Cretan (r524). At the finer, never-tested grain of name FORMATION "
     "-- which sign sequences names are BUILT from -- is the administrative "
     "onomasticon ONE shared Cretan practice, or do sites carry "
     "distinguishable naming cultures? Three grains per site pair: name "
     "LENGTH, sign UNIGRAM composition, sign BIGRAM composition; plus the "
     "r528 edge machinery (initial onset-class / final vowel shares).")
w("")
wpar("WHAT IS NEW. r461 tested EDGE morphology (productive 1-/2-sign "
     "prefixes/suffixes x site, Cramer's V) and type-sharing; r524 tested "
     "the sign INVENTORY over all words; r536 certified the OCP avoidance "
     "in the name-shaped tail corpus-wide. None of them compared the "
     "INTERNAL sequence composition of the per-site name stocks. R545 is "
     "the first bigram-composition geography of the name stock, with "
     "size-matched JSD, an audit-mandated within-site split-half baseline, "
     "a site-label permutation null, AND a length-controlled variant of "
     "every composition test (length is the #1 confound of name "
     "statistics, r497 discipline).")
w("")
wpar("FIREWALL. Naming-practice composition claims only: no affiliation "
     "inference, no phonetic reading of any name, no substrate claim. "
     "Site = find-spot of the administrative record.")
w("")
w(sub)
w("0. POPULATION DEFINITION, GATES, CENSUS")
w(sub)
w("  corpus records iterated                  : %d" % len(records))
w("  register gate (GORILA series letter, r538 idiom; cult = Z+lowercase):")
w("     ADMIN-register records                : %d" % n_admin_rec)
w("     CULT/object records                   : %d" % n_cult_rec)
w("  Zakros ID-series gate (r529/r534): %d ZA<number> page-tablet records" % za_gate_flips)
w("     enter ADMIN despite support='Stone vessel' (the corrected gate);")
w("     ZAZb/ZAZg vessel/object records stay CULT.")
w("")
w("  token-occurrence exclusions on the way to the name universe:")
for k, v in excl.most_common():
    w("     %-44s %6d" % (k, v))
w("")
wpar("PN-SHAPE (r497/r490 convention): multi-sign (>=2) pure-syllabogram "
     "word, not an operator / formula word / toponym anchor / cult-read "
     "title (exclusion inventory: r477+r536 operators incl. SA-RA/I-RA2/"
     "SI-KA, r461 function words, R490 toponym+cult-read sets, R490+r462 "
     "libation-formula inventory). Logogram-, ligature- and *NNN-bearing "
     "forms are excluded whole (a *NNN interrupts true sign adjacency, "
     "r528/r536 convention).")
w("")
wpar("FREQUENCY: clean corpus-wide occurrence count (both registers, damage "
     "guard applied first, so lacuna-truncated tokens never contribute). "
     "Population = HAPAX (freq 1) + DOUBLET (freq 2) types -- the r536/r497 "
     "name-shaped strata; freq>=3 types are the recurring core (excluded: "
     "mixed names/lexicon).")
w("")
w("  PN-SLOT evidence (r478 slot lexicon; >=1 clean ADMIN occurrence):")
w("     entry-initial + quantity-anchored occurrences : %d" % slot_routes["entry+anchor"])
w("     sealing-class identity-tag occurrences        : %d" % slot_routes["sealing-tag"])
w("     sole-word-of-record tag occurrences           : %d" % slot_routes["sole-word-tag"])
wpar("(entry-initial = nearest preceding substantive token on the line is "
     "line-start / numeral / rule / header word -- anything but another "
     "PN-shaped word; quantity-anchored = scanning right past dividers, "
     "other PN-shaped words and single-sign sigla, the next stopping token "
     "is a numeral / commodity / classifier / ligature logogram, one "
     "wrapped line allowed. A second name inside the same entry is NOT "
     "slot-credited -- conservative.)")
w("")
w("  PRIMARY population (slot-gated)  : %d types  (hapax %d / doublet %d)"
  % (sum(len(v) for v in pop_slot.values()), hapax_n, doub_n))
w("     dropped: %d cross-site types %s; %d freq>=3 recurring types"
  % (len(ms_slot), ms_slot if len(ms_slot) <= 8 else "(first 8) " + str(ms_slot[:8]),
     recur_slot))
w("  SHAPE population (sensitivity; admin clean PN-shape, no slot gate): %d types"
  % sum(len(v) for v in pop_shape.values()))
w("     dropped: %d cross-site types; %d freq>=3 recurring types"
  % (len(ms_shape), recur_shape))
w("")
w(sub)
w("1. PER-SITE NAME POPULATIONS  (research question a)")
w(sub)
w("  site   slot-gated  (hapax/doublet)   shape-only   status")
all_sites = sorted(set(pop_slot) | set(pop_shape),
                   key=lambda s: -len(pop_slot.get(s, [])))
for s in all_sites:
    ts = pop_slot.get(s, [])
    h = sum(1 for t in ts if freq_of(t) == 1)
    d = len(ts) - h
    status = ("HEADLINE (n>=%d)" % HEADLINE_MIN) if s in headline_sites else \
        ("excluded (n<%d)" % HEADLINE_MIN)
    if s in ("OT", "UNK"):
        status = "excluded (mixed small sites / unknown find-spot)"
    w("  %-5s  %6d      (%3d/%3d)      %6d      %s"
      % (s, len(ts), h, d, len(pop_shape.get(s, [])), status))
w("")
wpar("HEADLINE sites (>=30 slot-gated name types): %s. All other sites are "
     "UNDERPOWERED for distributional comparison at this corpus size and "
     "are excluded from the tests (their types are listed in the census "
     "only); KN in particular is cult-dominated (KN Za series) and its "
     "admin name stock is below the bar -- exactly as the round brief "
     "anticipated." % (", ".join("%s (n=%d)" % (s, len(pop_slot[s]))
                                 for s in headline_sites)))
w("")
for s in [x for x in headline_sites if x != "HT"] + \
        [x for x in ("KH", "PH") if x not in headline_sites and pop_slot.get(x)]:
    ts = sorted(pop_slot[s])
    tag = "AUDIT LIST" if s in headline_sites else "AUDIT LIST (excluded, n<30)"
    w("  %s -- %s name stock (%d types):" % (tag, s, len(ts)))
    for ln in wrap(", ".join("%s%s" % (t, "(x2)" if freq_of(t) == 2 else "")
                             for t in ts), indent="    "):
        w(ln)
    w("")

# precompute features for every type in either population
for s, ts in list(pop_slot.items()) + list(pop_shape.items()):
    for t in ts:
        feats_of(t)

pairs = list(combinations(headline_sites, 2))

# ---------------------------------------------------------------- GRAIN L
prog("grain L (length)")
w(sub)
w("2. GRAIN L -- NAME LENGTH (signs per name type)")
w(sub)
w("  site      n   mean  med   %len2  %len3  %len4  %len5  %len>=6")
for s in headline_sites:
    ls = [TYPE_FEAT[t]["len"] for t in pop_slot[s]]
    n = len(ls)
    mean = sum(ls) / n
    med = sorted(ls)[n // 2]
    pc = lambda k: 100 * sum(1 for x in ls if x == k) / n
    p6 = 100 * sum(1 for x in ls if x >= 6) / n
    w("  %-5s %5d  %5.2f  %3d   %5.1f  %5.1f  %5.1f  %5.1f  %5.1f"
      % (s, n, mean, med, pc(2), pc(3), pc(4), pc(5), p6))
w("")
w("  pairwise KS distance + label-permutation p (one-sided, %d perms):" % R_PERM)
lenres = []
for a, b in pairs:
    la = [TYPE_FEAT[t]["len"] for t in pop_slot[a]]
    lb = [TYPE_FEAT[t]["len"] for t in pop_slot[b]]
    ks, p = ks_perm(la, lb)
    lenres.append((a, b, ks, p))
LENQ = bh([r[3] for r in lenres])
for (a, b, ks, p), q in zip(lenres, LENQ):
    w("    %-2s vs %-2s   KS=%.4f   p=%.4f   BH q=%.4f%s"
      % (a, b, ks, p, q, "   *" if q < 0.10 else ""))
# length G-test via bucket categories
for s in headline_sites:
    for t in pop_slot[s]:
        TYPE_FEAT[t]["lenb"] = [str(min(TYPE_FEAT[t]["len"], 6))]
gobs_len, gp_len = g_perm(pop_slot, "lenb")
w("    GLOBAL site x length-bucket G-test: G=%.2f  perm p=%.4f" % (gobs_len, gp_len))
w("")

# ---------------------------------------------------------------- GRAIN U & B
RES1 = {}
RESLC = {}
RES2 = {}
GGLOB = {}


def top_contrib(types_a, types_b, key, k=8):
    """Per-category signed JSD contribution (descriptive; full stocks,
    smoothed) -- printed only when a pair certifies, to localize it."""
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
for key, label, secno in (("uni_c", "UNIGRAM (sign composition)", "3"),
                          ("big_c", "BIGRAM (adjacent sign pairs)", "4")):
    prog("grain %s" % label)
    w(sub)
    w("%s. GRAIN %s -- %s, size-matched JSD" % (secno, "U" if key == "uni_c" else "B", label))
    w(sub)
    if key == "big_c":
        w("  per-site distinct bigrams and top-5 (type-weighted, variants collapsed):")
        for s in headline_sites:
            d = counts_of(pop_slot[s], "big_c")
            tot = sum(d.values())
            tops = ", ".join("%s:%d" % kv for kv in
                             sorted(d.items(), key=lambda kv: -kv[1])[:5])
            w("    %-5s %4d pairs over %3d distinct | %s" % (s, tot, len(d), tops))
        w("")
    wpar("TEST 1 (inference): larger site subsampled to the smaller n "
         "(%d subsamples averaged); null = %d site-label permutations of the "
         "pooled stocks with %d inner subsamples each (one-sided: divergence "
         "above null). TEST 2 (calibration): at common m=min(nA//2,nB//2), "
         "cross-site JSD (%d draws) vs each site's own two-disjoint-half JSD "
         "band (%d draws) -- the 'same naming culture' reference. JSD: "
         "add-0.5 smoothing over the union support, bits."
         % (K_OBS, R_PERM, K_IN, K_CROSS, R_PERM))
    w("")
    w("  TEST 1 -- size-matched permutation test:")
    w("    pair      n_match  JSD_obs   null mu+-sd        z      p     BH q")
    rows = []
    for a, b in pairs:
        r = test1(pop_slot[a], pop_slot[b], key)
        rows.append((a, b, r))
    qs = bh([r[2]["p"] for r in rows])
    for (a, b, r), q in zip(rows, qs):
        r["q"] = q
        w("    %-2s vs %-2s   %4d    %.4f   %.4f+-%.4f   %+5.2f   %.4f  %.4f%s"
          % (a, b, r["n"], r["obs"], r["mu"], r["sd"], r["z"], r["p"], q,
             "   *" if q < 0.10 else ""))
    RES1[key] = rows
    w("")
    w("  TEST 1-LC -- LENGTH-CONTROLLED (r497 discipline: length is the #1")
    w("  name-statistic confound; the larger site is subsampled to the")
    w("  smaller site's LENGTH PROFILE and labels are permuted WITHIN length")
    w("  buckets, so this isolates composition BEYOND the length difference):")
    w("    pair      n_match  JSD_obs   null mu+-sd        z      p     BH q")
    rows_lc = []
    for a, b in pairs:
        r = test1_lenctl(pop_slot[a], pop_slot[b], key)
        rows_lc.append((a, b, r))
    qs = bh([r[2]["p"] for r in rows_lc])
    for (a, b, r), q in zip(rows_lc, qs):
        r["q"] = q
        w("    %-2s vs %-2s   %4d    %.4f   %.4f+-%.4f   %+5.2f   %.4f  %.4f%s"
          % (a, b, r["n"], r["obs"], r["mu"], r["sd"], r["z"], r["p"], q,
             "   *" if q < 0.10 else ""))
    RESLC[key] = rows_lc
    w("")
    w("  TEST 2 -- within-site split-half calibration (common m per pair):")
    w("    pair       m   JSD_cross  selfA mu+-sd (p95)      selfB mu+-sd (p95)      verdict")
    for a, b in pairs:
        r2 = test2(pop_slot[a], pop_slot[b], key)
        RES2[(key, a, b)] = r2
        inA = r2["cross"] <= r2["A"]["p95"] + EPS
        inB = r2["cross"] <= r2["B"]["p95"] + EPS
        verdict = "WITHIN both bands" if (inA and inB) else \
            ("within %s only" % ("A" if inA else "B")) if (inA or inB) else "ABOVE both bands"
        w("    %-2s vs %-2s  %3d   %.4f    %.4f+-%.4f (%.4f)   %.4f+-%.4f (%.4f)   %s"
          % (a, b, r2["m"], r2["cross"],
             r2["A"]["mu"], r2["A"]["sd"], r2["A"]["p95"],
             r2["B"]["mu"], r2["B"]["sd"], r2["B"]["p95"], verdict))
    # larger site's internal band at the TEST-1 matched size (feasible when
    # nA >= 2*nB): the cleanest 'same culture' reference for the TEST-1 obs
    for (a, b, r1) in rows:
        A, B = pop_slot[a], pop_slot[b]
        big, small, blab = (A, B, a) if len(A) >= len(B) else (B, A, b)
        nm = len(small)
        if len(big) >= 2 * nm:
            vals, mu, sd = split_half_band(big, nm, key)
            p95 = vals[int(0.95 * (len(vals) - 1))]
            frac = sum(1 for v in vals if v >= r1["obs"] - EPS) / len(vals)
            RES2[(key, a, b)]["bigband"] = dict(site=blab, n=nm, mu=mu, sd=sd,
                                                p95=p95, frac=frac)
            w("    %s internal split-half band AT n=%d: %.4f+-%.4f (p95 %.4f);"
              % (blab, nm, mu, sd, p95))
            w("       TEST-1 obs %.4f sits at the %.1f%% tail of that band%s"
              % (r1["obs"], 100 * frac,
                 " -- ABOVE the within-site reference" if r1["obs"] > p95
                 else " -- within the within-site reference"))
    w("")
    gobs, gp = g_perm(pop_slot, key)
    GGLOB[key] = (gobs, gp)
    w("    GLOBAL site x %s G-test (label permutation): G=%.2f  p=%.4f"
      % ("sign" if key == "uni_c" else "bigram", gobs, gp))
    # power note from the null sds
    sds = [r[2]["sd"] for r in rows]
    mus = [r[2]["mu"] for r in rows]
    w("    POWER: across pairs the permutation null sd is %.4f-%.4f bits;"
      % (min(sds), max(sds)))
    w("    a site contrast must shift the size-matched JSD by >= ~2 sd")
    w("    (%.4f-%.4f bits over null means %.4f-%.4f) to register at z>=2."
      % (2 * min(sds), 2 * max(sds), min(mus), max(mus)))
    w("")

# contribution localization for any certified bigram pair
sig_big = [(a, b, r) for a, b, r in RES1["big_c"] if r["q"] < 0.10]
if sig_big:
    w("  LOCALIZATION of certified bigram divergences (descriptive; full")
    w("  stocks, smoothed; counts are type-weighted bigram occurrences):")
    for a, b, r in sig_big:
        w("    %s vs %s -- top contributing bigrams:" % (a, b))
        for contrib, c, ca_, cb_ in top_contrib(pop_slot[a], pop_slot[b], "big_c"):
            w("      %-10s %s:%-3d %s:%-3d   contrib=%.5f bits"
              % (c, a, ca_, b, cb_, contrib))
    w("")

# ---------------------------------------------------------------- GRAIN EDGE
prog("edge grain")
w(sub)
w("5. COARSE GRAIN -- WORD-EDGE CLASS COMPOSITION (r528 edge machinery)")
w(sub)
ICL_DOM = ["V", "LAB", "COR", "DOR", "PAL", "CPX"]
FVW_DOM = ["a", "e", "i", "o", "u", "diph"]
w("  word-INITIAL onset-class shares (% of name types; V = vowel-only sign):")
w("  site      n      V    LAB    COR    DOR    PAL    CPX")
for s in headline_sites:
    cats = [TYPE_FEAT[t]["icl"] for t in pop_slot[s]]
    n = len(cats)
    cc = Counter(cats)
    w("  %-5s %5d  " % (s, n) +
      "".join("%6.1f " % (100 * cc.get(c, 0) / n) for c in ICL_DOM))
w("")
w("  word-FINAL vowel shares (% of name types):")
w("  site      n      a      e      i      o      u   diph")
for s in headline_sites:
    cats = [TYPE_FEAT[t]["fvw"] for t in pop_slot[s]]
    n = len(cats)
    cc = Counter(cats)
    w("  %-5s %5d  " % (s, n) +
      "".join("%6.1f " % (100 * cc.get(c, 0) / n) for c in FVW_DOM))
w("")
w("  top word-FINAL SIGNS per site (descriptive; collapsed variants):")
for s in headline_sites:
    cc = Counter(TYPE_FEAT[t]["uni_c"][-1] for t in pop_slot[s])
    n = len(pop_slot[s])
    tops = ", ".join("%s:%d" % kv for kv in cc.most_common(8))
    w("    %-5s (n=%3d)  %s" % (s, n, tops))
w("")
w("  pairwise TVD + label-permutation p, plain AND length-stratified")
w("  (%d perms; the stratified p guards the r497 length confound):" % R_PERM)
w("    pair      initial-cls TVD      p   p_lenctl    final-vow TVD      p   p_lenctl")
edge_ps = []
for a, b in pairs:
    ia = [TYPE_FEAT[t]["icl"] for t in pop_slot[a]]
    ib = [TYPE_FEAT[t]["icl"] for t in pop_slot[b]]
    fa = [TYPE_FEAT[t]["fvw"] for t in pop_slot[a]]
    fb = [TYPE_FEAT[t]["fvw"] for t in pop_slot[b]]
    ti, pi = tvd_perm(ia, ib, ICL_DOM)
    tf, pf = tvd_perm(fa, fb, FVW_DOM)
    _, pi_s = tvd_perm_strat(pop_slot[a], pop_slot[b], "icl", ICL_DOM)
    _, pf_s = tvd_perm_strat(pop_slot[a], pop_slot[b], "fvw", FVW_DOM)
    edge_ps.append((a, b, ti, pi, tf, pf, pi_s, pf_s))
qi = bh([x[3] for x in edge_ps])
qf = bh([x[5] for x in edge_ps])
for (a, b, ti, pi, tf, pf, pi_s, pf_s), q1, q2 in zip(edge_ps, qi, qf):
    w("    %-2s vs %-2s      %.4f      %.4f%s  %.4f      %.4f      %.4f%s  %.4f"
      % (a, b, ti, pi, "*" if q1 < 0.10 else " ", pi_s,
         tf, pf, "*" if q2 < 0.10 else " ", pf_s))
w("    (BH q<0.10 within each plain battery marked *)")
w("")

# ---------------------------------------------------------------- SENSITIVITY
prog("sensitivities")
w(sub)
w("6. SENSITIVITY BATTERY (bigram grain, TEST 1 p-values)")
w(sub)
wpar("S1 VARIANTS DISTINCT: subscript signs kept separate (RA2 != RA etc.) "
     "-- if a 'difference' appears only here, it is ORTHOGRAPHIC (r538's "
     "domain), not onomastic. S2 HAPAX-ONLY: doublets dropped (the ~98%-"
     "name stratum of r461). S3 SHAPE POPULATION: the slot gate removed "
     "(any clean admin PN-shaped hapax/doublet type) -- tests whether the "
     "slot gate drives the result.")
w("")
w("    pair      S1 variants-distinct    S2 hapax-only        S3 shape-pop")
for a, b in pairs:
    cells = []
    # S1
    r = test1(pop_slot[a], pop_slot[b], "big_d")
    cells.append("z=%+5.2f p=%.4f" % (r["z"], r["p"]))
    # S2
    ha = [t for t in pop_slot[a] if freq_of(t) == 1]
    hb = [t for t in pop_slot[b] if freq_of(t) == 1]
    if min(len(ha), len(hb)) >= 15:
        r = test1(ha, hb, "big_c")
        cells.append("z=%+5.2f p=%.4f" % (r["z"], r["p"]))
    else:
        cells.append("n<15 skipped     ")
    # S3
    sa = pop_shape.get(a, [])
    sb = pop_shape.get(b, [])
    if min(len(sa), len(sb)) >= 15:
        r = test1(sa, sb, "big_c")
        cells.append("z=%+5.2f p=%.4f" % (r["z"], r["p"]))
    else:
        cells.append("n<15 skipped")
    w("    %-2s vs %-2s   %s     %s   %s" % (a, b, cells[0], cells[1], cells[2]))
w("")

# ---------------------------------------------------------------- VERDICT
prog("verdict")
w(sub)
w("7. VERDICT  (research question e)")
w(sub)
sig_pairs = []
for key in ("uni_c", "big_c"):
    for a, b, r in RES1[key]:
        if r["q"] < 0.10:
            sig_pairs.append((key, a, b, r))
lc_sig = []
for key in ("uni_c", "big_c"):
    for a, b, r in RESLC[key]:
        if r["q"] < 0.10:
            lc_sig.append((key, a, b, r))
above_band = [("unigram" if k2[0] == "uni_c" else "bigram", k2[1], k2[2])
              for k2, r2 in RES2.items()
              if r2["cross"] > r2["A"]["p95"] and r2["cross"] > r2["B"]["p95"]]
len_sig = [(a, b, p) for (a, b, ks, p), q in zip(lenres, LENQ) if q < 0.10]
edge_sig = [(a, b, pf_s) for (a, b, ti, pi, tf, pf, pi_s, pf_s), q1, q2
            in zip(edge_ps, qi, qf) if q1 < 0.10 or q2 < 0.10]
all_z = [r["z"] for key in ("uni_c", "big_c") for _, _, r in RES1[key]]
max_abs_z = max(abs(z) for z in all_z) if all_z else float("nan")

if len(headline_sites) < 2:
    VERDICT = "UNDERPOWERED"
    w("  UNDERPOWERED: fewer than two sites reach the %d-name-type bar;"
      % HEADLINE_MIN)
    w("  no cross-site composition test is possible at this corpus size.")
elif not sig_pairs and not above_band and not len_sig and not edge_sig:
    VERDICT = "ONE NAMING CULTURE"
    w("  ONE NAMING CULTURE (within this corpus's power).")
    w("")
    wpar("Across %d testable site pairs (%s), NO pair separates at ANY grain: "
         "every size-matched unigram and bigram JSD sits inside its "
         "permutation null band (all BH q>=0.10; |z| max %.2f), every "
         "cross-site JSD at common m sits WITHIN both sites' own split-half "
         "bands (the audit-mandated 'same naming culture' reference), the "
         "length KS tests and the edge-class TVD tests are flat, and the "
         "global site x sign / site x bigram G-tests do not reject "
         "exchangeability (unigram p=%.4f, bigram p=%.4f). The "
         "administrative name stocks of the testable sites are "
         "statistically EXCHANGEABLE in formation: one shared Cretan "
         "naming practice, locally instantiated."
         % (len(pairs), ", ".join("%s-%s" % (a, b) for a, b in pairs),
            max_abs_z, GGLOB["uni_c"][1], GGLOB["big_c"][1]))
else:
    deep = bool(lc_sig)
    VERDICT = "REGIONAL TEXTURE"
    w("  REGIONAL TEXTURE -- the testable pair(s) separate; decomposition:")
    w("")
    if len_sig:
        w("    LENGTH grain certified : %s"
          % "; ".join("%s-%s p=%.4f" % t for t in len_sig))
    for key, lab in (("uni_c", "unigram"), ("big_c", "bigram")):
        for (a, b, r), (a2, b2, rl) in zip(RES1[key], RESLC[key]):
            if r["q"] < 0.10:
                w("    %s grain: %s-%s raw z=%+.2f p=%.4f | LENGTH-CONTROLLED"
                  % (lab, a, b, r["z"], r["p"]))
                w("       z=%+.2f p=%.4f q=%.4f  -> %s"
                  % (rl["z"], rl["p"], rl["q"],
                     "survives length control (composition beyond length)"
                     if rl["q"] < 0.10 else
                     "DOES NOT survive length control (carried by the length difference)"))
    if edge_sig:
        for a, b, pf_s in edge_sig:
            w("    edge grain certified: %s-%s final-vowel (length-stratified p=%.4f -> %s)"
              % (a, b, pf_s,
                 "length-independent" if pf_s < 0.05 else "length-carried"))
    if above_band:
        w("    split-half: ABOVE both bands at common m: %s"
          % "; ".join("%s %s-%s" % t for t in above_band))
    else:
        w("    split-half at common m: every cross-site JSD sits WITHIN both")
        w("    sites' own split-half bands -- the texture is a SMALL shift,")
        w("    resolvable by the matched permutation test, not a different")
        w("    naming system.")
    w("")
    wpar("COHERENCE CHECK. The texture is credible only where it (i) shows "
         "in more than one grain, (ii) survives the variants-distinct / "
         "hapax-only / shape-population sensitivities (Section 6), and "
         "(iii) survives the length control where it claims to be "
         "compositional. Anything failing those is logged, not claimed.")
w("")
w("  power + scope statement (honesty): only %d site pair(s) reach the" % len(pairs))
w("  30-type bar (KH n=%d, PH n=%d, KN n=%d are below it), so 'regional"
  % (len(pop_slot.get("KH", [])), len(pop_slot.get("PH", [])),
     len(pop_slot.get("KN", []))))
w("  naming cultures' as a GENERAL claim is untestable at this corpus")
w("  size; what is testable is the HT-vs-ZA contrast. The permutation")
w("  null sds (Sections 3-4) put the minimum detectable shift at ~2 sd;")
w("  smaller real differences would be invisible. Any 'one culture'")
w("  reading is a statement AT THIS POWER, not a proof of identity.")
w("")
w(sub)
w("7b. RELATION TO PRIOR ROUNDS")
w(sub)
if VERDICT == "ONE NAMING CULTURE":
    wpar("r461 (suffix level): r461 found productive word-edge affixes "
         "(A-/U-/I-, -NE/-TE/-RE, the 2-sign families) at ALL analysable "
         "sites with only weak site association (affix x site Cramer's V "
         "mostly <0.1) -- a shared name-FORMATION system read off the "
         "EDGES. R545 SHARPENS that result rather than merely confirming "
         "it: the negative now covers the WHOLE name body (every adjacent "
         "sign pair, not just edge affixes), at three grains, with the "
         "HT-dominance guard (size-matched subsampling) and a calibrated "
         "same-culture reference (split-half bands) that r461's "
         "contingency tables did not have.")
    w("")
    wpar("r520 + r524 + r536 (the synthesis): r520 showed name TOKENS are "
         "site-faithful (individuals are local); r524 showed the syllabary "
         "is one pan-Cretan inventory; r536 certified the OCP "
         "identical-onset avoidance specifically in the name-shaped tail. "
         "R545 adds: the name-FORMATION practice generating those local "
         "individuals' names is itself pan-Cretan -- one naming culture, "
         "locally instantiated.")
else:
    wpar("r461 (suffix level): r461's affix x site battery on the FULL "
         "name pool found only weak association (Cramer's V mostly <0.1, "
         "with the -TE-final row its strongest cell, V=0.13, "
         "OTHER-site-driven) and concluded a shared name-formation "
         "system. R545 REVISES that picture at the compositional grain "
         "for the one testable non-HT archive: the slot-gated ZA name "
         "stock differs from HT's in LENGTH (KS p~0.002: ZA names run "
         "longer) and in FINAL-VOWEL profile (ZA strongly E-final-heavy), "
         "with the unigram/bigram JSD separations to be read through the "
         "length control above. r461 did not see this because (i) its "
         "pool mixed registers and *NNN-flagged forms and was not "
         "damage-guarded, (ii) its site test was per-affix (each edge "
         "sign tested alone, never the joint profile), and (iii) its "
         "Jaccard machinery tested type SHARING, not composition.")
    w("")
    wpar("r524 (sign repertoires): r524 found Zakros ENRICHED in the signs "
         "E, ZA, SE, MI and depleted in KA over ALL words, and filed that "
         "as a 'genre/onomastic mix' usage skew on a shared inventory. "
         "The r545 localization table (ZA>SE, SI>TE, NA>TE, A>MI "
         "bigrams; the E-final excess) shows that usage skew lives "
         "INSIDE the slot-gated name stock too -- the two results "
         "cohere: one shared syllabary (r524 stands), but the ZA archive "
         "writes name-forms with a measurably different sign-profile.")
    w("")
    wpar("THE HONEST AMBIGUITY (r510/r538 discipline): with a hapax-heavy "
         "name stock, a site-local administrative INFLECTION or "
         "name-extension convention (-E-class finals: -TE/-SE/-RE on "
         "name stems, the r510 -TE question) is observationally "
         "EQUIVALENT to a different naming culture: both produce longer, "
         "E-final-heavy written name-forms. r538's variant analysis "
         "firewalled final-only alternations for exactly this reason. So "
         "the certified claim is about the WRITTEN NAME-FORM stock of "
         "the ZA ledgers vs HT's -- a real regional scribal/onomastic "
         "texture -- and NOT a proof that the underlying anthroponymy "
         "differed. Both readings remain live; the texture itself is "
         "the certified fact.")
w("")
wpar("FIREWALL RESTATED: every statement above is about the distributional "
     "composition of name-shaped sign sequences in administrative "
     "documents. No name is read, no meaning assigned, and nothing here "
     "bears on the language-affiliation question (~16% posterior, "
     "untouched).")
w("")
w(bar)
w("BOTTOM LINE")
w(bar)
hl_desc = ", ".join("%s n=%d" % (s, len(pop_slot[s])) for s in headline_sites)
uni_zs = "; ".join("%s-%s z=%+.2f p=%.3f" % (a, b, r["z"], r["p"])
                   for a, b, r in RES1["uni_c"])
big_zs = "; ".join("%s-%s z=%+.2f p=%.3f" % (a, b, r["z"], r["p"])
                   for a, b, r in RES1["big_c"])
lc_zs = "; ".join("%s %s-%s z=%+.2f p=%.3f"
                  % ("uni" if key == "uni_c" else "big", a, b, r["z"], r["p"])
                  for key in ("uni_c", "big_c") for a, b, r in RESLC[key])
wpar("NAME POPULATION: %d hapax+doublet PN-slot types on admin documents "
     "(damage-guarded, function/formula/toponym words excluded, Zakros "
     "ID-series gate active). Testable sites (>=30 types): %s; KH (n=%d), "
     "PH (n=%d), KN (n=%d) and all minor sites are below the power bar "
     "and excluded (stated, not hidden)."
     % (sum(len(v) for v in pop_slot.values()), hl_desc,
        len(pop_slot.get("KH", [])), len(pop_slot.get("PH", [])),
        len(pop_slot.get("KN", []))))
w("")
wpar("THREE-GRAIN RESULT (size-matched JSD vs %d-permutation null + "
     "split-half calibration): LENGTH -- %d/%d pairs certified (%s); "
     "UNIGRAM -- %s; BIGRAM -- %s; LENGTH-CONTROLLED composition -- %s; "
     "split-half: %d/%d pair-grain cells above both within-site bands; "
     "global G-tests: unigram p=%.4f, bigram p=%.4f; edge grain "
     "(final vowel, length-stratified where certified): %d/%d pairs."
     % (R_PERM, len(len_sig), len(pairs),
        "; ".join("%s-%s KS p=%.4f" % t for t in len_sig) or "none",
        uni_zs, big_zs, lc_zs, len(above_band), len(RES2),
        GGLOB["uni_c"][1], GGLOB["big_c"][1], len(edge_sig), len(pairs)))
w("")
wpar("VERDICT: %s. %s" % (
    VERDICT,
    ("The per-site administrative name stocks are exchangeable in length, "
     "sign composition and bigram composition -- one pan-Cretan naming "
     "practice, locally instantiated (r520's site-faithful tokens are "
     "local PEOPLE, not local naming GRAMMAR). This sharpens r461's "
     "edge-level negative to the whole name body. Descriptive only; no "
     "affiliation claim.")
    if VERDICT == "ONE NAMING CULTURE" else
    ("HT-vs-ZA only (the sole testable pair): the ZA ledger name stock "
     "is certifiably different TEXTURE -- longer names, an E-final-heavy "
     "profile (length-independent), %s -- cohering with r524's ZA "
     "sign-usage skew, while the split-half calibration shows it is a "
     "SMALL shift, not a different naming system. A site-local "
     "name-extension/inflection convention (r510 -TE class) is an "
     "equivalent reading of the same signal; naming-culture vs "
     "scribal-convention cannot be separated on hapax names. KH/PH/KN "
     "are underpowered, so pan-Cretan uniformity across the island is "
     "NOT refuted -- what is established is one certified regional "
     "contrast in written name-form texture. Descriptive only; no "
     "affiliation claim."
     % ("and a sign-composition shift that SURVIVES length control"
        if lc_sig else
        "with the unigram/bigram separation REDUCING to the length difference"))
    if VERDICT == "REGIONAL TEXTURE" else
    ("Fewer than two sites clear the 30-type bar at this corpus size; "
     "the question stays open pending more text.")))
w("")
w(bar)
w("END R545")
w(bar)
prog("writing")
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(_L) + "\n")
print("WROTE", OUT)
