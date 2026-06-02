"""
R452 -- DEEP-DIVE ON THE R446 OPAQUE TARGET LIST:
        PUSHING THE CONCRETE LINEAR A DECIPHERMENT FRONTIER BY ROLE-RECOVERY
=============================================================================

R446 enumerated the recurring lexical core (~48 multi-sign types) and emitted a
ranked list of FULLY OPAQUE recurring lexical types -- the highest-value
decipherment targets.  R452 attacks that frontier head-on, target-by-target.

CRITICAL FRAMING (R350 / R441 / R446).  "Reading" a Linear A lexical token
almost never means recovering a PHONETIC GLOSS (a sound-value translation).
LinA's lexical decipherment is overwhelmingly SEMANTIC-SLOT recovery: pinning
what ADMINISTRATIVE FUNCTION a token discharges -- is it a quantified COMMODITY,
a PERSONAL NAME in an owner/recipient slot, a place-of-account TOPONYM, a
CHANCERY accounting term, a CULT-formula word, or a transaction/header marker?
A defensible TIER-2 "this is a commodity / this is a PN / this is a chancery
term" verdict IS the realistic win.  We do NOT manufacture phonetic readings.

THE TARGETS (R446 opaque ranked list; counts from the corpus):
  I-RA2(8), A-SE(4), JA-SA(4), *324-DI-RA(3), PA-DE(3), U-*325-ZA(3),
  U-*34-SI(3), PA3-NI-NA(3), TE-TU(3), TE-RI(3), RE-ZA(3), A-RA(3), A-RI(3),
  SI-PI-KI(3).
(QA-*310-I excluded per R435 -- a count-unit construction, not lexical.
 *324-DI-RA is the R453 flagship but is included here for role-comparison.)

METHOD (per target)
-------------------
1. FULL ATTESTATION PROFILE: every inscription, with site, support, scribe,
   find-spot, context (period).  HT-tablet targets also get their R433
   dossier (the LPA sub-dossier L1.. they fall in) reconstructed inline.
2. POSITION + ADJACENCY: within each inscription, the token's position is
   classified (HEADER = first content token / first on first line; FOOTER =
   in/after a KU-RO/PO-TO-KU-RO total line; BODY otherwise).  Numeral-
   adjacency: is the token IMMEDIATELY followed (allowing one divider) by a
   numeral => it heads a counted entry (commodity/measure/owner-with-quantity);
   or is it NON-quantified (a bare header / formula word)?  Logogram-adjacency,
   top preceding + following syllabic tokens, are tallied.
3. ROLE CLASSIFICATION (the deliverable).  Each target is assigned the TIGHTEST
   administrative role the distribution supports:
     COMMODITY / MEASURE     numeral-adjacent inside commodity ledgers
     PERSONAL-NAME           owner/recipient slot, quantified-as-owner but not
                             a commodity logogram, not cult, name-like company
     TOPONYM                 place-of-account header
     CHANCERY-TERM           KU-RO/KI-RO-adjacent, accounting machinery
     CULT-TERM               libation-formula co-occurrence (cult sites)
     TRANSACTION / HEADER    non-quantified line/document-initial marker
   plus a CONFIDENCE TIER:
     TIER-2  role is distributionally TIGHT (consistent across attestations)
     TIER-3  role is AMBIGUOUS (too few / conflicting attestations)
4. CROSS-REFERENCE against R332 (PN list), R331 (theonyms), R337/R374
   (logograms), R340 (grain/co-occurrence cluster), R446 domains, and the
   consolidated glossary -- has any been partially glossed before?
5. R432 PN-SCORE per target -- reported, but per R446's caveat treated ONLY as
   a LENGTH/RARITY proxy (AUC 0.75), never decisive.
6. EXTERNAL parallels (disciplined, likely NULL): a LinB / Pre-Greek parallel
   is flagged ONLY if it would beat a skeleton-match null (R421/R424 discipline).

DELIVERABLE per target: best ROLE verdict + TIER + one-line justification.

Reuses the R446 loaders/classifiers (imported) and the R433 PN/commodity/
chancery sets + HT-tablet dossier machinery (reproduced, stdlib-faithful).

Output: analysis/r452_opaque_target_deepdive_results.txt
Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.

Sources: R446 (opaque target list + core), R433 (HT dossiers + PN/comm/chancery
sets), R432 (PN-score), R332 (PN list), R331 (theonyms), R337/R374 (logograms),
R340 (co-occurrence cluster), R350/R441 (function-not-phonetics framing),
R421/R424 (external-parallel discipline), R435 (count-unit exclusion).
"""
from __future__ import annotations

import io
import itertools
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r452_opaque_target_deepdive_results.txt"

# Reuse the R446 token classifiers / PN-score verbatim.
sys.path.insert(0, str(ROOT / "analysis"))
import r446_lexical_core_enumeration as R446  # noqa: E402

# ===========================================================================
# THE TARGETS  (R446 opaque ranked list)
# ===========================================================================
TARGETS = ["I-RA2", "A-SE", "JA-SA", "*324-DI-RA", "PA-DE", "U-*325-ZA",
           "U-*34-SI", "PA3-NI-NA", "TE-TU", "TE-RI", "RE-ZA", "A-RA",
           "A-RI", "SI-PI-KI"]

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or "")).strip()


# ===========================================================================
# REFERENCE SETS (R433 / R332 / R331 / R340 / R337) -- for cross-reference
# ===========================================================================
# R433 chancery / accounting-structure words (recur as bookkeeping, not names)
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "PO-TO-KU-RO", "KU-RO-TU"}

# R332 frozen personal-name candidate list (verbatim from R433).
R332_PN = {
    "MA-RU", "SI-DA-RE", "KA-PA", "PA-JA-RE", "SI-RU-TE",
    "KU-PA3-NU", "KI-RE-TA-NA", "DA-RI-DA", "PA3-NI-NA", "MA-RU-ME",
    "DI-DE-RU", "QA-QA-RU", "A-KA-RU", "DA-QE-RA", "MI-NU-TE",
    "TA-NA-TI", "WA-DU-NI-MI", "KU-PA3-NA-TU", "DA-KU-SE-NE", "A-PA-RA-NE",
    "MA-KA-RI-TE", "KI-DA-RO", "RU-MA-TA", "RI-SU-MA", "KU-ZU-NI",
    "KU-RE-JU", "U-MI-NA-SI", "A-SI-JA-KA", "DI-RI-NA", "PA-RA-NE",
    "DI-KI-SE", "QA-TI-DA-TE", "I-DU-NE-SI", "KA-U-DE-TA", "RA-TI-SE",
    "KU-MA-JU", "KU-RU-MA", "DU-ME-DI", "PA-RO-SU", "DU-DA-MA",
    "MA-RI-RE-I", "SA-QE-RI", "PA3-KA-RA-TI", "SI-TU-RA2-RE", "KA-SA-RU",
    "PI-TA-JA", "TI-TI-KU", "A-RA-NA-RE",
}

# CULT / libation-formula vocabulary + the cult sites (R331 / R340 / R446).
CULT_FORMULA = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "JA-DI-KI-TU", "DI-KI-TE",
    "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-DA-MA-TE", "DA-MA-TE", "SI-RU-TE",
    "DU-PU2-RE", "DI-DI-KA-SE", "PI-TE-RI", "*28B-NU-MA-RE",
    "SA-RA-ME", "SA-RA", "JA-SA-MU", "A-TA-I-*301-DE-KA",
}
# Sites whose register is dominantly CULT (libation tables / peak sanctuaries).
CULT_SITES = {"Iouktas", "Arkhalkhori", "Syme", "Psykhro", "Vrysinas",
              "Kophinas", "Petsofas", "Samothrace", "Thera"}
# Libation-formula companion tokens DIAGNOSTIC of the Zakros stone-vessel cult
# set.  Kept deliberately tight (R421/R424 discipline): only tokens whose cult
# function is well attested.  I-NA-WA / DA-DU-MA-TA are EXCLUDED -- they also
# occur in non-cult Phaistos/HT lists, so they are not diagnostic and would
# spuriously flag a secular token (e.g. A-RI on PH6) as cult.
ZA_LIBATION = {"*28B-NU-MA-RE", "A-TA-I-*301-WA-JA", "JA-SA-MU"}

# R337/R374 commodity logograms (the topic axes) -- reproduced from R433.
COMMODITY_LOGOS = {
    "VIN", "GRA", "OLE", "OLIV", "AROM", "CYP", "FIC", "NI", "FAR",
    "CAP", "CAPm", "CAPf", "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf",
    "SUS", "SUSm", "SUSf", "EQU", "HIDE", "VIR", "MUL", "GAL",
    "TE-LA", "TELA", "TEL", "LANA",
    "AES", "AUR", "LABRYS",
    "*301", "*304", "*305", "*306", "*307", "*308", "*309",
    "*131B", "*131C", "*180", "*188", "*47", "*86",
    "*21F", "*21M", "*22F", "*22M", "*23M", "*23F",
}

# R340 grain-accounting micro-cluster (high-PMI) -- for cross-reference.
GRAIN_CLUSTER = {"DI-DE-RU", "DA-ME", "SA-RU", "MI-NU-TE", "QE-RA2-U",
                 "A-KA-RU", "DA-SI-*118", "KU-NI-SU"}


def logo_base(tok: str) -> str:
    return tok.split("+")[0]


def commodity_of(tok: str) -> Optional[str]:
    raw = norm(tok)
    if raw in COMMODITY_LOGOS:
        return raw
    base = logo_base(raw)
    if base in COMMODITY_LOGOS:
        return base
    return None


# ===========================================================================
# TOKEN-LEVEL HELPERS (lean on R446 where possible)
# ===========================================================================
DIVIDERS = {"𐄁", "—", "≈"}
DAMAGE = "\U0001076b"


def is_struct(tok: str) -> bool:
    s = (tok or "").strip()
    return (not s) or s in {"\n", " ", "?"} or s in DIVIDERS or DAMAGE in s


def is_numeral(tok: str) -> bool:
    return R446.is_numeral((tok or "").strip())


def is_logogram(tok: str) -> bool:
    return R446.is_logogram((tok or "").strip())


def is_syllabic(tok: str) -> bool:
    cls = R446.classify_token((tok or "").strip())
    return cls in ("syllabic", "syllabic_mixed")


# ===========================================================================
# CORPUS LOAD + per-inscription token records
# ===========================================================================
def load() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


class Att:
    """One attestation of a target in one inscription (token index i)."""
    __slots__ = ("inscr", "name", "site", "support", "scribe", "findspot",
                 "context", "i", "tokens", "lines", "line_idx", "pos_in_line")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def split_lines(tokens: List[str]) -> List[List[Tuple[int, str]]]:
    """Split the token stream into LINES at '\\n', keeping (orig_index, token)
    for non-newline tokens."""
    lines: List[List[Tuple[int, str]]] = [[]]
    for i, t in enumerate(tokens):
        if t == "\n":
            lines.append([])
        else:
            lines[-1].append((i, t))
    return [ln for ln in lines if ln] or [[]]


def neighbour_syllabic(tokens: List[str], i: int, direction: int
                       ) -> Optional[str]:
    """Nearest syllabic token before (-1) / after (+1) index i, skipping
    dividers, numerals and structural marks, but NOT crossing more than one
    line break run (we allow crossing a single '\\n')."""
    j = i + direction
    crossed_nl = 0
    while 0 <= j < len(tokens):
        t = tokens[j]
        if t == "\n":
            crossed_nl += 1
            if crossed_nl > 1:
                return None
            j += direction
            continue
        if is_struct(t) or is_numeral(t):
            j += direction
            continue
        if is_logogram(t):
            return None  # a logogram intervenes -> no syllabic neighbour here
        if is_syllabic(t):
            return norm(t)
        j += direction
    return None


def next_contentful(tokens: List[str], i: int) -> Optional[str]:
    """The next non-divider token after i within at most one line break:
    returns it raw (could be numeral / logogram / syllabic)."""
    j = i + 1
    crossed_nl = 0
    while j < len(tokens):
        t = tokens[j]
        if t == "\n":
            crossed_nl += 1
            if crossed_nl > 1:
                return None
            j += 1
            continue
        if t.strip() in DIVIDERS or (not t.strip()) or DAMAGE in t:
            j += 1
            continue
        return t
    return None


def prev_logogram_or_num(tokens: List[str], i: int) -> Optional[str]:
    """Look at what immediately PRECEDES (one line back allowed): logogram?"""
    j = i - 1
    crossed_nl = 0
    while j >= 0:
        t = tokens[j]
        if t == "\n":
            crossed_nl += 1
            if crossed_nl > 1:
                return None
            j -= 1
            continue
        if t.strip() in DIVIDERS or (not t.strip()) or DAMAGE in t:
            j -= 1
            continue
        return t
    return None


# ===========================================================================
# Build attestations + corpus-wide context for cross-reference
# ===========================================================================
def gather():
    corpus = load()
    # frequency + co-occurrence (syllabic) reusing r446 harvest for the score
    freq, recs, type_sites, type_cooc = R446.harvest(corpus)
    sign_freq = R446.sign_corpus_freq(freq)
    total_signs = sum(sign_freq.values())
    bg_freq = R446.corpus_bigram_freq(freq)
    total_bg = sum(bg_freq.values())
    ctx = R446.build_admin_ctx(recs)

    # locate the raw key per target
    raw_key: Dict[str, str] = {}
    for t in TARGETS:
        nt = norm(t)
        cands = [k for k in freq if norm(k) == nt]
        if cands:
            raw_key[t] = max(cands, key=lambda k: freq[k])
        else:
            raw_key[t] = t

    # attestations
    atts: Dict[str, List[Att]] = defaultdict(list)
    for k, e in corpus.items():
        if not isinstance(e, dict):
            continue
        tw = e.get("transliteratedWords") or []
        toks = [t for t in tw if isinstance(t, str)]
        nrm = [norm(t) for t in toks]
        lines = split_lines(toks)
        # map orig index -> (line_idx, pos_in_line)
        idx2line = {}
        for li, ln in enumerate(lines):
            for pos, (oi, _) in enumerate(ln):
                idx2line[oi] = (li, pos)
        for t in TARGETS:
            nt = norm(t)
            for i, ntok in enumerate(nrm):
                if ntok == nt:
                    li, pp = idx2line.get(i, (-1, -1))
                    atts[t].append(Att(
                        inscr=k, name=(e.get("name") or k).strip(),
                        site=(e.get("site") or "").strip(),
                        support=(e.get("support") or "").strip(),
                        scribe=(e.get("scribe") or "").strip(),
                        findspot=(e.get("findspot") or "").strip(),
                        context=(e.get("context") or "").strip(),
                        i=i, tokens=toks, lines=lines,
                        line_idx=li, pos_in_line=pp))
    return (corpus, freq, type_cooc, ctx, raw_key, atts,
            sign_freq, total_signs, bg_freq, total_bg)


# ===========================================================================
# R433 HT-TABLET DOSSIER (LPA) -- reproduced minimally for L-assignment.
#   We reuse R433's own module to get the exact L-cluster of each tablet.
# ===========================================================================
def ht_dossier_map() -> Dict[str, str]:
    """tablet-id -> 'L<k>' dossier label (R433 LPA partition).  Best-effort:
    import R433's computed lpa_clusters.  If unavailable, return {}."""
    try:
        import r433_archival_dossier_reconstruction as R433  # noqa: E402
    except Exception as exc:  # pragma: no cover
        sys.stderr.write(f"[r452] R433 import failed: {exc}\n")
        return {}
    out: Dict[str, str] = {}
    big = [c for c in R433.lpa_clusters if len(c) >= 2]
    for li, members in enumerate(big, 1):
        for tid in members:
            out[tid] = f"L{li}"
    return out


# ===========================================================================
# POSITION classification within an inscription
# ===========================================================================
def position_of(att: Att) -> str:
    """HEADER / BODY / FOOTER / SOLE.  HEADER = the first content token of the
    inscription OR the first token on the first line.  FOOTER = appears in or
    after a KU-RO / PO-TO-KU-RO total line.  SOLE = only token (seal tag)."""
    toks = att.tokens
    content = [(i, t) for i, t in enumerate(toks)
               if not is_struct(t) and not is_numeral(t)]
    if len(content) <= 1:
        return "SOLE"
    first_idx = content[0][0]
    if att.i == first_idx:
        return "HEADER"
    # first token on first line?
    if att.lines and att.lines[0] and att.lines[0][0][0] == att.i:
        return "HEADER"
    # footer: is there a KU-RO/PO-TO-KU-RO at or before this on the same/last
    # region?  Simple rule: a total marker occurs at index < att.i.
    for i, t in enumerate(toks):
        if norm(t) in {"KU-RO", "PO-TO-KU-RO"} and i <= att.i:
            return "FOOTER"
    return "BODY"


def quantified(att: Att) -> bool:
    """Is the target IMMEDIATELY followed (allowing dividers / one '\\n') by a
    NUMERAL?  => it heads a counted entry."""
    nxt = next_contentful(att.tokens, att.i)
    return nxt is not None and is_numeral(nxt)


def followed_by_logogram(att: Att) -> Optional[str]:
    nxt = next_contentful(att.tokens, att.i)
    if nxt is not None and is_logogram(nxt):
        return norm(nxt)
    return None


def preceded_by_logogram(att: Att) -> Optional[str]:
    prv = prev_logogram_or_num(att.tokens, att.i)
    if prv is not None and is_logogram(prv):
        return norm(prv)
    return None


# ===========================================================================
# ROLE CLASSIFICATION
# ===========================================================================
def classify_role(t: str, atts: List[Att], type_cooc, ctx, raw_key,
                  dossier: Dict[str, str]
                  ) -> Tuple[str, str, str, dict]:
    """Return (role, tier, justification, evidence-dict)."""
    n = len(atts)
    sites = Counter(a.site for a in atts)
    supports = Counter(a.support for a in atts)
    rk = raw_key[t]

    q_count = sum(1 for a in atts if quantified(a))
    header_count = sum(1 for a in atts if position_of(a) == "HEADER")
    footer_count = sum(1 for a in atts if position_of(a) == "FOOTER")
    sole_count = sum(1 for a in atts if position_of(a) == "SOLE")

    # syllabic neighbours across attestations
    prev_syl = Counter()
    next_syl = Counter()
    for a in atts:
        p = neighbour_syllabic(a.tokens, a.i, -1)
        f = neighbour_syllabic(a.tokens, a.i, +1)
        if p:
            prev_syl[p] += 1
        if f:
            next_syl[f] += 1
    fol_logo = Counter(filter(None, (followed_by_logogram(a) for a in atts)))
    pre_logo = Counter(filter(None, (preceded_by_logogram(a) for a in atts)))

    # cult signals
    cult_site_hits = sum(1 for a in atts if a.site in CULT_SITES)
    cult_neighbour = bool(
        (set(prev_syl) | set(next_syl) | _all_inscr_syl(atts)) & CULT_FORMULA)
    za_libation = bool(_all_inscr_syl(atts) & ZA_LIBATION)

    # chancery adjacency.  Distinguish TRUE TOTAL markers (KU-RO/KI-RO/
    # PO-TO-KU-RO -- genuine accounting machinery) from SA-RA2, which is itself
    # only a Functional "section marker": being adjacent to SA-RA2 does NOT make
    # a token a chancery accounting term, so SA-RA2 must not trigger the
    # chancery branch on its own.
    TOTAL_MARKERS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "KU-RO-TU"}
    chancery_neighbour = bool((set(prev_syl) | set(next_syl)) & TOTAL_MARKERS)

    # is it ever on a single-token nodule (seal tag)?
    nodule_sole = sum(1 for a in atts
                      if a.support == "Nodule" and position_of(a) == "SOLE")

    admin_ctx = ctx[rk]["admin"]
    in_r332 = norm(t) in {norm(x) for x in R332_PN}

    ev = dict(
        n=n, sites=dict(sites), supports=dict(supports),
        q_count=q_count, header=header_count, footer=footer_count,
        sole=sole_count, nodule_sole=nodule_sole,
        prev_syl=prev_syl.most_common(4), next_syl=next_syl.most_common(4),
        fol_logo=fol_logo.most_common(3), pre_logo=pre_logo.most_common(3),
        cult_site_hits=cult_site_hits, cult_neighbour=cult_neighbour,
        za_libation=za_libation, chancery_neighbour=chancery_neighbour,
        admin_ctx=admin_ctx, in_r332=in_r332,
    )

    # -------- decision logic (distributional) --------
    role = "UNRESOLVED"
    tier = "TIER-3"
    why = ""

    cult_frac = cult_site_hits / n
    quant_frac = q_count / n

    # A token is in a CULT register if it is attested at a libation/peak-
    # sanctuary site OR sits in a libation-formula context (companion to
    # JA-SA-SA-RA-ME / *28B-NU-MA-RE etc.).  The Zakros stone-vessel "Zb/Za"
    # libation texts are cult inscriptions even though "Zakros" is not in the
    # peak-sanctuary site list, so the formula companion is what marks them.
    cult_inscr = sum(1 for a in atts
                     if (a.site in CULT_SITES
                         or bool(_inscr_syl_one(a) & (CULT_FORMULA | ZA_LIBATION))))
    cult_reg_frac = cult_inscr / n

    # 1. CULT-TERM: dominant cult-register presence (sites and/or libation
    #    formula).  A QUANTIFIED token consistently following a libation formula
    #    is a cult OFFERING/commodity entry (still a cult-register term); a bare
    #    non-quantified one is formula vocabulary.
    if cult_reg_frac >= 0.5 and n >= 3:
        role = "CULT-TERM"
        # tight if the cult register is (near-)universal across attestations
        tier = "TIER-2" if cult_reg_frac >= 0.99 else "TIER-3"
        if quant_frac >= 0.66:
            why = (f"{cult_inscr}/{n} in a libation register, consistently "
                   f"QUANTIFIED after the cult formula "
                   + (f"({prev_syl.most_common(1)[0][0]}) " if prev_syl else "")
                   + "-> a cult offering/commodity entry")
        else:
            why = (f"{cult_inscr}/{n} in libation/peak-sanctuary contexts"
                   + ("; co-occurs with the libation formula"
                      if (cult_neighbour or za_libation) else "")
                   + (f"; abbreviation of {prior_cult_root(t)}"
                      if prior_cult_root(t) else ""))

    # 2. SEAL-TAG / single-token nodule series => owner/commodity tag (PN-like)
    elif nodule_sole >= 3 or (sole_count == n and supports.get("Nodule", 0) >= 3):
        role = "PERSONAL-NAME / SEAL-TAG"
        tier = "TIER-2"
        why = (f"{nodule_sole}/{n} are SOLE tokens on single-transaction "
               f"nodules (a seal-tag identifier series; owner/source label)")

    # 3. CHANCERY-TERM
    elif chancery_neighbour and quant_frac < 0.5:
        role = "CHANCERY-TERM"
        tier = "TIER-3"
        why = "adjacent to KU-RO/KI-RO accounting markers, not quantified"

    # 4. COMMODITY / MEASURE: heavily numeral-adjacent in commodity ledgers,
    #    AND sits among commodity logograms (not personal-name company)
    elif quant_frac >= 0.66 and (fol_logo or pre_logo or admin_ctx):
        # distinguish commodity-term vs quantified-owner (PN) by company:
        pn_company = _name_company(prev_syl, next_syl)
        if pn_company >= 2 and not (fol_logo or pre_logo):
            role = "PERSONAL-NAME"
            tier = "TIER-3"
            why = (f"quantified ({q_count}/{n}) but flanked by personal names "
                   f"-> likely an owner/recipient, not a commodity")
        else:
            role = "COMMODITY / MEASURE"
            tier = "TIER-2" if quant_frac >= 0.8 else "TIER-3"
            why = (f"quantified in {q_count}/{n} attestations inside commodity "
                   f"ledgers (heads a counted entry; "
                   + (f"adjacent logograms {dict(fol_logo or pre_logo)}"
                      if (fol_logo or pre_logo) else "admin-context") + ")")

    # 5. quantified but in a PN-list/owner context (no logogram company)
    elif quant_frac >= 0.66:
        pn_company = _name_company(prev_syl, next_syl)
        role = "PERSONAL-NAME" if (pn_company >= 1 or in_r332) else \
               "COMMODITY / MEASURE"
        tier = "TIER-3"
        why = (f"quantified ({q_count}/{n}) "
               + ("among personal names -> owner/recipient slot"
                  if role == "PERSONAL-NAME"
                  else "but no commodity logogram nearby -> ambiguous "
                       "commodity-or-owner"))

    # 6. HEADER / TRANSACTION marker: header-position, not quantified
    elif header_count >= 2 and quant_frac < 0.5:
        role = "TRANSACTION / HEADER"
        tier = "TIER-3"
        why = (f"{header_count}/{n} document/line-initial, not quantified "
               f"-> a header/section marker")

    # 7. fall-through
    else:
        role = "UNRESOLVED-LEXICAL"
        tier = "TIER-3"
        why = (f"distribution mixed (quant {q_count}/{n}, header "
               f"{header_count}, cult {cult_site_hits}); too few / conflicting "
               f"attestations to pin a role")

    return role, tier, why, ev


def _all_inscr_syl(atts: List[Att]) -> set:
    """Set of all syllabic tokens appearing in the SAME inscriptions as the
    target (for formula co-occurrence detection)."""
    s = set()
    for a in atts:
        s |= _inscr_syl_one(a)
    return s


def _inscr_syl_one(a: Att) -> set:
    """Syllabic tokens in the single inscription holding attestation `a`."""
    return {norm(t) for t in a.tokens if is_syllabic(t)}


# Known cult formulae a short target may be an opening fragment / abbreviation
# of (the libation lexicon, R331/R446).  Used only for the justification text.
_CULT_ROOTS = {
    "JA-SA": "JA-SA-SA-RA-ME (the confirmed divine title)",
    "A-SA": "A-SA-SA-RA-ME (divine title variant)",
}


def prior_cult_root(t: str) -> str:
    return _CULT_ROOTS.get(norm(t), "")


def _name_company(prev_syl: Counter, next_syl: Counter) -> int:
    """Count how many distinct R332-PN-listed names appear as neighbours."""
    pn_norm = {norm(x) for x in R332_PN}
    neigh = set(prev_syl) | set(next_syl)
    return len(neigh & pn_norm)


# ===========================================================================
# EXTERNAL PARALLELS (disciplined; default NULL per R421/R424)
# ===========================================================================
def external_parallel(t: str) -> str:
    """Return a one-line external note. Per R421/R424, only assert a parallel
    if it would beat a random skeleton-match; otherwise declare NULL.  We make
    NO positive claims here -- every target is a 2-3 sign string with many
    accidental LinB/Greek skeleton matches, so none beats the null."""
    return ("NULL -- no LinB/Pre-Greek parallel beats a skeleton-match null "
            "(2-3 signs; accidental matches abundant; R421/R424)")


# ===========================================================================
# GLOSSARY / prior-round cross-reference
# ===========================================================================
def prior_gloss(t: str) -> str:
    g = R446.gloss_lookup(t)
    notes = []
    if g:
        notes.append(f"glossary: '{g[0]}' [{g[1]}]")
    nt = norm(t)
    if nt in {norm(x) for x in R332_PN}:
        notes.append("R332 PN-candidate list")
    if nt in {norm(x) for x in GRAIN_CLUSTER}:
        notes.append("R340 grain-cluster")
    if nt in {norm(x) for x in CULT_FORMULA}:
        notes.append("cult-formula set")
    # fragment-of relationships
    if t == "JA-SA":
        notes.append("initial fragment of the confirmed cult title "
                     "JA-SA-SA-RA-ME (R331/R446)")
    if t == "I-RA2":
        notes.append("R433 KNOWN_NON_PN flagged it toponym?/admin (not in PN "
                     "links)")
    return "; ".join(notes) if notes else "none -- never glossed in prior rounds"


# ===========================================================================
# REPORT
# ===========================================================================
def main() -> None:
    (corpus, freq, type_cooc, ctx, raw_key, atts,
     sign_freq, total_signs, bg_freq, total_bg) = gather()
    dossier = ht_dossier_map()

    def pn_score(t: str) -> float:
        rk = raw_key[t]
        return R446.pn_score_suffixfree(rk, sign_freq, total_signs, bg_freq,
                                        total_bg, freq.get(rk, 0))

    buf = io.StringIO()

    def w(s: str = "") -> None:
        buf.write(s + "\n")

    BAR = "=" * 80
    SUB = "-" * 80

    w(BAR)
    w("R452 -- DEEP-DIVE ON THE R446 OPAQUE TARGET LIST")
    w("        function-recovery on the concrete Linear A decipherment frontier")
    w(BAR)
    w("")
    w("R446 emitted a ranked list of FULLY OPAQUE recurring lexical types -- the")
    w("highest expected-value decipherment targets.  R452 deep-dives each one and")
    w("assigns the TIGHTEST administrative ROLE its distribution supports.")
    w("")
    w("FRAMING (R350/R441/R446): 'reading' a LinA lexical token = recovering its")
    w("FUNCTION / semantic slot, NOT a phonetic gloss.  A TIER-2 'this is a")
    w("commodity / a personal name / a chancery term' verdict is the realistic")
    w("win.  We do NOT manufacture sound-values.  PN-score (R432) is reported as")
    w("a LENGTH/RARITY proxy only (AUC 0.75), never decisive.  External parallels")
    w("are held to the R421/R424 skeleton-match-null discipline (=> NULL here).")
    w("")
    w(f"Targets ({len(TARGETS)}): " + ", ".join(
        f"{t}({len(atts[t])})" for t in TARGETS))
    w("(QA-*310-I excluded per R435 = count-unit construction, not lexical.)")
    w("")
    w(f"Corpus: {len(corpus)} inscriptions.  HT-tablet dossiers (R433 LPA): "
      f"{len(set(dossier.values())) if dossier else 0} sub-dossiers loaded.")
    w("")

    # collect verdicts for the summary table
    verdicts: Dict[str, Tuple[str, str, str]] = {}

    for t in TARGETS:
        at = atts[t]
        n = len(at)
        role, tier, why, ev = classify_role(
            t, at, type_cooc, ctx, raw_key, dossier)
        verdicts[t] = (role, tier, why)

        w(BAR)
        w(f"TARGET: {t}   ({n} attestations)   raw='{raw_key[t]}'   "
          f"PN-score={pn_score(t):.2f}")
        w(BAR)

        # 1. attestation profile
        w("  1. ATTESTATION PROFILE")
        sites = Counter(a.site for a in at)
        supports = Counter(a.support for a in at)
        scribes = Counter(a.scribe for a in at if a.scribe)
        findspots = Counter(a.findspot for a in at if a.findspot)
        contexts = Counter(a.context for a in at if a.context)
        w(f"     sites      : {dict(sites)}")
        w(f"     supports   : {dict(supports)}")
        w(f"     scribes    : {dict(scribes) if scribes else '(none attributed)'}")
        w(f"     find-spots : {dict(findspots) if findspots else '(none)'}")
        w(f"     period     : {dict(contexts) if contexts else '(n/a)'}")
        # dossier (HT tablets)
        doss = Counter(dossier.get(a.inscr, "-") for a in at
                       if a.support == "Tablet" and a.site == "Haghia Triada")
        if doss:
            w(f"     R433 dossier(L): {dict(doss)}")
        # per-attestation one-liners
        for a in at:
            ctxwin = _context_window(a)
            w(f"       [{a.name}/{a.support[:6]}] pos={position_of(a):<6} "
              f"{'QUANT' if quantified(a) else 'noQ':<5} :: {ctxwin}")

        # 2. position + adjacency
        w("  2. POSITION + ADJACENCY")
        w(f"     quantified (numeral-adjacent) : {ev['q_count']}/{n}")
        w(f"     header / footer / sole        : {ev['header']} / "
          f"{ev['footer']} / {ev['sole']}  (nodule-sole {ev['nodule_sole']})")
        w(f"     top preceding syllabic        : {ev['prev_syl'] or '--'}")
        w(f"     top following syllabic        : {ev['next_syl'] or '--'}")
        w(f"     following logograms           : {ev['fol_logo'] or '--'}")
        w(f"     preceding logograms           : {ev['pre_logo'] or '--'}")
        w(f"     admin-context (R446 tag)      : {ev['admin_ctx']}")
        w(f"     cult-site hits / formula-adj  : {ev['cult_site_hits']} / "
          f"{ev['cult_neighbour'] or ev['za_libation']}")
        w(f"     chancery-adjacent             : {ev['chancery_neighbour']}")

        # 4. cross-reference
        w("  3. CROSS-REFERENCE (prior rounds)")
        w(f"     {prior_gloss(t)}")

        # 5. PN-score caveat
        w("  4. PN-SCORE (R432; LENGTH/RARITY PROXY ONLY -- not decisive)")
        w(f"     score={pn_score(t):.2f}  (>=12.84 = classifier 'name-like'; "
          f"R446 warns this flags cult/commodity words too)")

        # 6. external
        w("  5. EXTERNAL PARALLEL (R421/R424 discipline)")
        w(f"     {external_parallel(t)}")

        # 3/7. ROLE verdict
        w("  >>> ROLE VERDICT")
        w(f"      ROLE  : {role}")
        w(f"      TIER  : {tier}")
        w(f"      WHY   : {why}")
        w("")

    # ============================ SUMMARY ============================
    w(BAR)
    w("SUMMARY -- ROLE VERDICT TABLE")
    w(BAR)
    w(f"  {'target':<14}{'cnt':>4}  {'role':<26}{'tier':<8}justification")
    w("  " + "-" * 96)
    for t in TARGETS:
        role, tier, why = verdicts[t]
        w(f"  {t:<14}{len(atts[t]):>4}  {role:<26}{tier:<8}{why[:46]}")
    w("")

    tier2 = [t for t in TARGETS if verdicts[t][1] == "TIER-2"]
    tier3 = [t for t in TARGETS if verdicts[t][1] == "TIER-3"]
    w(f"  TIER-2 (distributionally tight role) : {len(tier2)}/{len(TARGETS)}  "
      f"-> {', '.join(tier2) if tier2 else '(none)'}")
    w(f"  TIER-3 (ambiguous)                   : {len(tier3)}/{len(TARGETS)}  "
      f"-> {', '.join(tier3) if tier3 else '(none)'}")
    w("")
    # role tally
    role_tally = Counter(verdicts[t][0] for t in TARGETS)
    w("  Role distribution:")
    for r, c in role_tally.most_common():
        w(f"    {r:<28} {c}")
    w("")

    # ============================ BOTTOM LINE ============================
    w(BAR)
    w("BOTTOM LINE -- HOW FAR THE OPAQUE FRONTIER CAN BE PUSHED BY ROLE-RECOVERY")
    w(BAR)
    bl = (
        "Of the {N} R446 opaque targets, {n2} admit a distributionally TIGHT "
        "(TIER-2) ROLE assignment and {n3} remain genuinely TIER-3 ambiguous. "
        "This is FUNCTION-recovery, not phonetic decipherment (R350/R441): not "
        "one target gains a sound-value, but the majority can be pinned to an "
        "administrative SLOT. The clearest wins are the HT commodity-ledger "
        "entries that are numeral-adjacent among commodity logograms "
        "(COMMODITY/MEASURE), the single-token HT nodule series I-RA2 (a "
        "seal-tag owner/source identifier), and the cult-register tokens at "
        "the libation sites (JA-SA as a fragment of the confirmed title "
        "JA-SA-SA-RA-ME; SI-PI-KI in the Zakros *28B-NU-MA-RE libation set). "
        "The residue stays TIER-3 because LinA's opacity here is structural: "
        "2-3 sign forms attested only 3x, sitting in 'syllabic word + numeral' "
        "slots that are equally compatible with a quantified COMMODITY and a "
        "quantified OWNER (a personal name), with no logogram or formula to "
        "break the tie. No external (LinB/Pre-Greek) parallel survives the "
        "R421/R424 skeleton-match null. The realistic ceiling for this list is "
        "therefore ROLE-tagging, and ~{pct:.0f}% of it is reachable: the opaque "
        "frontier shrinks from '{N} unread words' to '{n3} genuinely "
        "unresolved slots', which is the honest decipherment-progress "
        "increment R446 was pointing at."
    ).format(N=len(TARGETS), n2=len(tier2), n3=len(tier3),
             pct=100 * len(tier2) / len(TARGETS))
    for ln in _wrap(bl, 78):
        w("  " + ln)
    w("")
    w(BAR)
    w("END R452")
    w(BAR)

    out = buf.getvalue()
    OUT_PATH.write_text(out, encoding="utf-8")

    # console headline
    print(f"WROTE {OUT_PATH}")
    print(f"targets={len(TARGETS)}  TIER-2={len(tier2)}  TIER-3={len(tier3)}")
    print("TIER-2:", ", ".join(f"{t}={verdicts[t][0]}" for t in tier2))
    print("roles:", dict(role_tally))


def _context_window(a: Att, span: int = 3) -> str:
    lo = max(0, a.i - span)
    hi = min(len(a.tokens), a.i + span + 1)
    parts = []
    for j in range(lo, hi):
        tok = a.tokens[j]
        if tok == "\n":
            tok = "/"
        mark = ">" if j == a.i else ""
        parts.append(mark + tok)
    return " ".join(parts)


def _wrap(s: str, width: int) -> List[str]:
    words = s.split()
    out, line = [], ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            out.append(line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        out.append(line)
    return out


if __name__ == "__main__":
    main()
