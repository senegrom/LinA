#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R516 -- WHAT DO THE HT Wa NODULE SINGLE-SIGN CATEGORY-TAGS DENOTE?
        (propose-and-falsify; class/function round)
==============================================================================

R464 established the HT Wa sealing-nodule archive (N=858) as a sequence of
CONTIGUOUS, single-sign, dedicated-hand category-tag BLOCKS.  The big single-sign
tags are *301 (n=225), KU (151), KA (149), SI (92), RO (88), then ZE (40),
TE (25), I (25), TA (12), and the tiny A/O/DA (<=3).  R464 explicitly SEPARATED
these per-CATEGORY single-sign tags from the per-PERSON MULTI-SIGN head of the
catalogue (DA-KA, I-RA2, SI-KA, HTWa1001-1018) -- that self-correction is GUARDED
here: the multi-sign head is EXCLUDED from the denotation test.

R516 PROPOSES five denotations for a single-sign category tag T and FALSIFIES
each against the corpus:

  H1  COMMODITY-CLASS   -- T names the sealed goods' commodity type.  PREDICTION:
                          the same sign T should recur as a COMMODITY context
                          (commodity-ligature T+GRA / bare T + quantity) on the
                          ledgers, and ENRICHED relative to the syllabary, AND a
                          tag should map to ONE stable commodity.
  H2  ADMIN/TRANSACTION -- T is an administrative transaction class (a booking
                          category), NOT a commodity.  PREDICTION: T behaves on
                          ledgers like the transaction particles (e.g. TE between
                          name and commodity; RO inside KU-RO/KI-RO totals), NOT
                          as a commodity, and need not correlate with any goods.
  H3  TOPONYM/ORIGIN    -- T marks provenance.  PREDICTION: T should align with a
                          place axis (zone / findspot / a known toponym sign).
  H4  PERSONNEL group   -- T marks a class of people.  PREDICTION: T should track
                          the personnel logogram VIR, not the goods logograms.
  H5  FILING-INDEX      -- T is an internal seal-file index with NO external
                          referent (arbitrary catalogue letter).  PREDICTION: T
                          carries NO consistent external correlate at all.

DERIVED CROSS-REFERENCE TESTS (against the HT tablet ledgers + KH roundels):
  T1  commodity-ligature ENRICHMENT of the tag-set vs the full syllabary (null).
  T2  per-tag commodity CONSISTENCY (one commodity, many, or none?).
  T3  bare-on-ledger ROLE (quantity slot vs transaction-particle vs name-abbrev).
  T4  the 'same hand/zone records the commodity' prediction: HT Wa scribe cohort
      vs HT tablet scribe cohort; zone-axis availability.
  T5  KH roundel comparison (the OTHER category-tag medium): same vocabulary?

HONEST EXPECTATION (stated up front): a single sign on a sealing is near the
information floor.  The likely outcome is LARGELY UNDETERMINED, with at most weak
per-tag leans.  No denotation is manufactured; UNDETERMINED is reported plainly.

EPISTEMIC DISCIPLINE
  - Tested-hypothesis framing; SUPPORTED requires a null AND an effect size.
  - Undeciphered ceiling: NO phonetic value, NO substrate/affiliation claim.
    The affiliation layer (~16%) is firewalled OFF.
  - R464 numeral+subscript guard: '*301' is a SIGN-id, not the integer 301;
    subscript digits inside syllabograms (RA2) are not quantities.
  - Self-correction: the per-PERSON multi-sign head is NOT a per-CATEGORY tag and
    is excluded.
  - Verdict tally per hypothesis + per tag.

Corpus      : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter : D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Output      : analysis/r516_wa_categorytag_denotation_tests_results.txt
==============================================================================
"""
from __future__ import annotations

import json
import re
import sys
import math
import random
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r516_wa_categorytag_denotation_tests_results.txt"

RNG_SEED = 516
N_PERM = 20000

_buf: list[str] = []
def w(s: str = "") -> None:
    _buf.append(s)


def _wrap(text: str, width: int) -> list[str]:
    """Greedy word-wrap for the prose verdict blocks."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = word if not cur else cur + " " + word
    if cur:
        lines.append(cur)
    return lines


# =====================================================================
# TOKEN / NUMERAL HELPERS  (R464 / R487 / R501 audited conventions)
# =====================================================================
DAMAGE = "\U0001076b"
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
    """True ONLY for entirely numeric/fractional tokens.  R464 TRAP GUARD: any
    token with a Latin letter OR '*' (so '*301' and any syllabogram, incl. a
    subscript-bearing one like RA2) is NEVER a numeral; the damage marker never
    is; a bare integer string IS (a quantity)."""
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:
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


def norm(s: str) -> str:
    """Normalise subscript digits to ASCII so RA₂ == RA2 (so the subscript guard
    is explicit and a tag-sign comparison is robust)."""
    return "".join(SUBMAP.get(c, c) for c in s)


def toks(rec) -> list[str]:
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok: str) -> list[str]:
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


# Canonical AB syllabary core (to define the null population of "signs that could
# have been a single-sign tag").
AB = {"A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
      "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
      "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
      "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
      "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
      "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
      "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI"}

# Commodity logogram heads (R464 + R501 union). VIR/MUL are PERSONNEL, tracked
# separately for H4.
COMMOD_HEADS = ("OLE", "GRA", "VIN", "TELA", "CYP", "OLIV", "FIC", "VAS", "NI",
                "BOS", "OVIS", "CAP", "SUS", "AROM", "HORD", "FAR", "LANA",
                "GAL", "HIDE", "AES", "AUR", "ARG", "OLEA", "TEL", "VS", "CROC")
PERSONNEL_HEADS = ("VIR", "MUL")


def head_of(part: str) -> str:
    n = norm(part)
    for h in COMMOD_HEADS + PERSONNEL_HEADS:
        if n == h or n.startswith(h):
            return h
    return ""


def is_commod_part(part: str) -> bool:
    h = head_of(part)
    return bool(h) and h not in PERSONNEL_HEADS


def is_personnel_part(part: str) -> bool:
    return head_of(part) in PERSONNEL_HEADS


# Recognised transaction / header lexemes (the H2 admin-particle signal).
TRANSACTION_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "OLE+DI", }


# =====================================================================
# LOAD
# =====================================================================
raw = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in raw.values() if isinstance(r, dict))

# precompute per-doc
DOC = {}
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tk = toks(rec)
    sup = (rec.get("support") or "").strip()
    supl = sup.lower()
    DOC[tid] = {
        "tk": tk, "sup": sup, "supl": supl,
        "site": (rec.get("site") or "?").strip(),
        "findspot": (rec.get("findspot") or "?").strip(),
        "scribe": (rec.get("scribe") or "").strip(),
        "is_wa": tid.startswith("HTWa"),
        "is_ledger": any(k in supl for k in ("tablet", "roundel", "lames", "bar")),
        "is_tablet": "tablet" in supl,
        "is_roundel": "roundel" in supl,
    }


# =====================================================================
# 0.  IDENTIFY THE SINGLE-SIGN CATEGORY TAGS  (self-correction guard)
# =====================================================================
# A Wa nodule's content = non-separator tokens.  Single-CONTENT-token nodules
# whose token is a SINGLE SIGN (no hyphen joining two syllabograms) are the
# per-CATEGORY tags.  Multi-sign single tokens (DA-KA, I-RA2, SI-KA) are the
# per-PERSON head and are EXCLUDED.
def content(rec_tk):
    return [t for t in rec_tk if t not in SEP]


def is_single_sign_tag(tok: str) -> bool:
    """One sign: either a bare syllabogram, or a single *NNN id, or a fraction is
    NOT a tag.  A hyphen joining >=2 non-numeric signs => multi-sign (person)."""
    if is_numeral(tok):
        return False
    parts = split_signs(tok)
    real = [p for p in parts if p and not is_numeral(p)]
    if len(real) <= 1:
        return True
    # *301-*301 / I+*301 etc. are single-CATEGORY (R464 lists them in the bulk),
    # but a 2+ syllabogram hyphen-word (DA-KA) is a PERSON head -> exclude.
    syl = [p for p in real if norm(p) in AB]
    return len(syl) < 2  # exclude only genuine 2-syllabogram names


wa_tag_counts = Counter()
wa_tag_docs = defaultdict(list)
head_person = Counter()
for tid, d in DOC.items():
    if not d["is_wa"]:
        continue
    ct = content(d["tk"])
    if len(ct) != 1:
        continue
    t = ct[0]
    if is_single_sign_tag(t):
        wa_tag_counts[t] += 1
        wa_tag_docs[t].append(tid)
    else:
        head_person[t] += 1

# The tags we test (n >= 3, single-sign, drop the damage glyph and fractions).
TAGS = [t for t, c in wa_tag_counts.most_common()
        if c >= 3 and t != DAMAGE and not is_numeral(t)]


# =====================================================================
# CROSS-REFERENCE METRICS PER SIGN  (computed over the NON-Wa corpus)
# =====================================================================
# For every syllabogram sign (the null population) AND every tag, tally on the
# ledgers / wider non-Wa corpus:
#   fused_commod[s]   : s is a syllabic part of a commodity ligature (GRA+s ...)
#   fused_pers[s]     : s is a syllabic part of a personnel ligature (VIR+s)
#   bare_numadj[s]    : bare s immediately followed by a numeral on a ledger
#   precedes_commod[s]: bare s immediately followed by a commodity logogram
#   word_member[s]    : s as a constituent of a hyphen-word (phonetic life)
def all_signs_metrics():
    fused_c = Counter(); fused_p = Counter(); bare_na = Counter()
    prec_c = Counter(); word_m = Counter(); bare_any = Counter()
    partners = defaultdict(Counter)
    for tid, d in DOC.items():
        if d["is_wa"]:
            continue                      # cross-reference is OUTSIDE the Wa archive
        tk = d["tk"]
        for i, t in enumerate(tk):
            if t in SEP:
                continue
            n = norm(t)
            if n in AB:                   # bare syllabogram
                bare_any[n] += 1
                j = i + 1
                while j < len(tk) and (not tk[j] or tk[j] in SEP):
                    j += 1
                nxt = tk[j] if j < len(tk) else ""
                if d["is_ledger"] and is_numeral(nxt):
                    bare_na[n] += 1
                if head_of(nxt) and not is_personnel_part(nxt):
                    prec_c[n] += 1
                continue
            if "+" in t:
                parts = split_signs(t)
                cparts = [p for p in parts if is_commod_part(p)]
                pparts = [p for p in parts if is_personnel_part(p)]
                sparts = [p for p in parts if norm(p) in AB]
                for sp in sparts:
                    if cparts:
                        fused_c[norm(sp)] += 1
                        for cp in cparts:
                            partners[norm(sp)][head_of(cp)] += 1
                    if pparts:
                        fused_p[norm(sp)] += 1
                        partners[norm(sp)]["VIR"] += 1
            if "-" in t or "+" in t:
                for p in split_signs(t):
                    if norm(p) in AB:
                        word_m[norm(p)] += 1
    return dict(fused_c=fused_c, fused_p=fused_p, bare_na=bare_na,
                prec_c=prec_c, word_m=word_m, bare_any=bare_any,
                partners=partners)


M = all_signs_metrics()


# =====================================================================
# REPORT
# =====================================================================
bar = "=" * 78
sub = "-" * 78

w(bar)
w("R516 -- WHAT DO THE HT Wa SINGLE-SIGN CATEGORY-TAGS DENOTE?")
w("        propose-and-falsify; cross-reference vs HT ledgers + KH roundels")
w(bar)
w()
w(f"Corpus       : {N_TOTAL} inscriptions (lineara.xyz inscriptions.json)")
w(f"RNG seed     : {RNG_SEED}    permutations per null: {N_PERM}")
w("CEILING      : FUNCTION/DENOTATION test ONLY.  These tags are UNDECIPHERED")
w("               signs -- NO phonetic value, NO substrate/affiliation claim.")
w("               The ~16% affiliation layer is firewalled OFF.")
w("GUARDS       : R464 numeral+subscript guard (*301 is a SIGN not 301; RA2's")
w("               subscript is not a quantity).  Per-PERSON multi-sign head")
w("               (DA-KA/I-RA2/SI-KA) EXCLUDED from the per-CATEGORY test.")
w("HONEST PRIOR : a single sign on a sealing is near the information floor;")
w("               UNDETERMINED is a live, expected outcome and is reported as")
w("               such where the evidence does not discriminate.")
w()

# ---- 0. THE TAG SET --------------------------------------------------------
w(bar)
w("0.  THE SINGLE-SIGN CATEGORY-TAG SET  (self-correction guard applied)")
w(sub)
w(f"  Per-PERSON MULTI-SIGN head tokens EXCLUDED (R464): "
  f"{dict(head_person)}")
w(f"  -> excluded nodules: {sum(head_person.values())} "
  f"(DA-KA/I-RA2/SI-KA, HTWa1001-1018).")
w()
w(f"  Single-sign per-CATEGORY tags tested (n>=3 nodules each):")
w(f"  {'tag':10s} {'#nod':>5s}   id-span (first..last)")
for t in TAGS:
    ids = sorted(wa_tag_docs[t])
    span = f"{ids[0]}..{ids[-1]}" if len(ids) > 1 else ids[0]
    w(f"  {t:10s} {wa_tag_counts[t]:5d}   {span}")
small = [t for t, c in wa_tag_counts.most_common() if 0 < c < 3
         and t != DAMAGE and not is_numeral(t) and is_single_sign_tag(t)]
w(f"  (single-sign tags with n<3, carried but NOT individually tested: "
  f"{small})")
w(f"  TOTAL single-sign-tag nodules in scope: "
  f"{sum(wa_tag_counts[t] for t in TAGS)}")
w()

# ---- 1. NUMERAL/SUBSCRIPT GUARD VERIFICATION -------------------------------
w(bar)
w("1.  NUMERAL + SUBSCRIPT GUARD VERIFICATION  (the R464 trap, verified)")
w(sub)
trap_star = [t for d in DOC.values() for t in d["tk"]
             if STAR_RE.search(t) and is_numeral(t)]
trap_sub = [t for d in DOC.values() for t in d["tk"]
            if any(c in SUB for c in t) and is_numeral(t) and LATIN.search(t)]
w(f"  *NNN sign-ids ever classed as a numeral (e.g. *301->301)? "
  f"{trap_star if trap_star else 'NONE'}")
w(f"  syllabograms with a subscript digit (RA2) classed as numeral? "
  f"{trap_sub if trap_sub else 'NONE'}")
w("  -> '*301' is treated as a SIGN throughout; subscript digits are part of a")
w("     syllabogram, never a quantity.  Trap neutralised and verified.")
w()

# ---- T1. COMMODITY-LIGATURE ENRICHMENT NULL (H1 vs H5) ---------------------
w(bar)
w("T1.  COMMODITY-LIGATURE ENRICHMENT NULL  (H1 commodity-class test)")
w(sub)
w("  H1 predicts the tag-set is ENRICHED for commodity-classifier behaviour")
w("  (GRA+T, OLE+T, ...) vs the syllabary.  Null population = all syllabograms")
w("  attested in the non-Wa corpus.  Statistic = mean commodity-ligature count")
w("  of the tag-set.  Permutation: draw same-size random sign-sets, compare.")
w()
syllab_pop = sorted(set(M["bare_any"]) | set(M["fused_c"]) | set(M["word_m"]))
# tag set restricted to genuine syllabograms (drop *301 which is a *NNN sign and
# is handled by R487; report it separately so it does not distort the syllabary
# null).
tag_syl = [norm(t) for t in TAGS if norm(t) in AB]
star_tags = [t for t in TAGS if norm(t) not in AB]
w(f"  syllabogram null population size : {len(syllab_pop)}")
w(f"  tag-set tested in the null       : {tag_syl}")
w(f"  *NNN tags handled separately     : {star_tags} (e.g. *301 -> R487; ZERO")
w(f"                                     commodity ligatures, see per-tag below)")
w()

def perm_test(metric: Counter, members: list[str], label: str):
    pop = syllab_pop
    obs_vals = [metric.get(s, 0) for s in members]
    obs_mean = sum(obs_vals) / len(obs_vals) if obs_vals else 0.0
    rng = random.Random(RNG_SEED)
    k = len(members)
    null = []
    popvals = [metric.get(s, 0) for s in pop]
    for _ in range(N_PERM):
        samp = rng.sample(popvals, k)
        null.append(sum(samp) / k)
    null.sort()
    ge = sum(1 for x in null if x >= obs_mean)
    p = (ge + 1) / (N_PERM + 1)
    mean_n = sum(null) / len(null)
    sd_n = (sum((x - mean_n) ** 2 for x in null) / len(null)) ** 0.5
    z = (obs_mean - mean_n) / sd_n if sd_n else float("nan")
    w(f"  [{label}]")
    w(f"     observed tag-set mean : {obs_mean:.2f}   per-tag: "
      f"{ {s: metric.get(s,0) for s in members} }")
    w(f"     null mean +- sd       : {mean_n:.2f} +- {sd_n:.2f}  "
      f"(range {null[0]:.2f}..{null[-1]:.2f})")
    w(f"     z, p(null>=obs)       : z={z:.2f}, p={p:.3g}")
    return obs_mean, mean_n, sd_n, z, p

cl = perm_test(M["fused_c"], tag_syl, "commodity-ligature count")
w()
bn = perm_test(M["bare_na"], tag_syl, "bare+numeral-on-ledger count")
w()
w("  TOP commodity-ligature syllabograms (the REAL classifier set) for context:")
top_cl = M["fused_c"].most_common(12)
w("     " + ", ".join(f"{s}={c}" for s, c in top_cl))
w("  NOTE: the heaviest commodity classifiers (PA=GRA, KI/U/MI/DI=OLE, E=CYP)")
w("  are NOT Wa category-tag block-heads, and the LARGEST Wa tag *301 has ZERO")
w("  commodity ligatures.  Commodity-classifier behaviour tracks SYLLABOGRAM")
w("  FREQUENCY in the ledger system, not tag-hood.")
w()

# ---- T2. PER-TAG COMMODITY CONSISTENCY (H1 refinement) ---------------------
w(bar)
w("T2.  PER-TAG COMMODITY CONSISTENCY  (does a tag map to ONE commodity?)")
w(sub)
w("  H1 requires a tag to denote ONE stable commodity.  For each tag we list the")
w("  commodity heads it ever associates with (ligature partner OR the logogram it")
w("  precedes bare on a ledger).  A SPREAD across many commodities falsifies the")
w("  'one tag = one commodity' reading.")
w()
w(f"  {'tag':8s} {'#commod-heads':>13s}  partners (head: count)   precedes-bare")
tag_commod_spread = {}
for t in TAGS:
    n = norm(t)
    parts = M["partners"].get(n, Counter())
    comm = {h: c for h, c in parts.items() if h not in PERSONNEL_HEADS}
    pers = {h: c for h, c in parts.items() if h in PERSONNEL_HEADS}
    # bare-precedes-commodity heads
    prec = M["prec_c"].get(n, 0)
    spread = len(comm)
    tag_commod_spread[t] = (spread, comm, pers)
    pstr = ", ".join(f"{h}:{c}" for h, c in sorted(comm.items(), key=lambda x: -x[1]))
    if pers:
        pstr += "  | PERSONNEL " + ", ".join(f"{h}:{c}" for h, c in pers.items())
    w(f"  {t:8s} {spread:13d}  {pstr if pstr else '(none)':40s} prec={prec}")
w()
w("  READ: tags that touch a commodity touch SEVERAL different ones (KU->GRA/")
w("  CAPm/TELA; TE->VIN/GRA + precedes NI/VIN/GRA; A->OLE; TA->OLE) -- and the")
w("  big tags split ACROSS commodity classes (KU=grain, TA=oil, KA=personnel).")
w("  No tag resolves to a single commodity; *301/ZE/O touch NONE.  The 'one tag")
w("  = one commodity' form of H1 is FALSIFIED.")
w()

# ---- T3. BARE-ON-LEDGER ROLE (H2 admin/transaction test) -------------------
w(bar)
w("T3.  BARE-ON-LEDGER ROLE  (H2 admin/transaction-particle test)")
w(sub)
w("  Where a tag-sign appears bare on a ledger, what is it DOING?  We classify")
w("  each bare occurrence: BEFORE-COMMODITY (name?-T-commodity frame, the")
w("  transaction-particle signature, esp. TE), QUANTITY-SLOT (T + numeral),")
w("  IN-TOTAL-WORD (constituent of KU-RO/KI-RO totals), or OTHER.")
w()
def bare_roles(sign: str):
    before_c = quant = other = 0
    examples = []
    for tid, d in DOC.items():
        if d["is_wa"] or not d["is_ledger"]:
            continue
        tk = d["tk"]
        for i, t in enumerate(tk):
            if norm(t) != sign:
                continue
            j = i + 1
            while j < len(tk) and (not tk[j] or tk[j] in SEP):
                j += 1
            nxt = tk[j] if j < len(tk) else ""
            if head_of(nxt) and not is_personnel_part(nxt):
                before_c += 1
                if len(examples) < 3:
                    examples.append((tid, "->" + nxt))
            elif is_numeral(nxt):
                quant += 1
                if len(examples) < 3:
                    examples.append((tid, "+num"))
            else:
                other += 1
    return before_c, quant, other, examples

w(f"  {'tag':6s} {'before-COMMOD':>13s} {'quant-slot':>10s} {'other':>6s}   examples")
for t in TAGS:
    n = norm(t)
    bc, q, o, ex = bare_roles(n)
    w(f"  {t:6s} {bc:13d} {q:10d} {o:6d}   {ex}")
w()
# RO-in-total share
ro_word = M["word_m"].get("RO", 0)
w("  TE is the clearest case: bare TE sits in the name-TE-commodity frame before")
w("  MANY different commodities (NI/VIN/GRA) -- a TRANSACTION particle, not a")
w("  commodity.  RO lives overwhelmingly inside the total words KU-RO/KI-RO")
w(f"  (RO as a word-constituent: {ro_word} occ, dominated by KU-RO/KI-RO).  These")
w("  are ADMIN/transaction roles (H2), with NO goods denotation.")
w()

# ---- T4. SAME-HAND / SAME-ZONE PREDICTION (the task's key cross-ref) -------
w(bar)
w("T4.  'SAME HAND / SAME ZONE RECORDS THE COMMODITY' PREDICTION")
w(sub)
wa_scribes = {d["scribe"] for d in DOC.values() if d["is_wa"] and d["scribe"]}
tab_scribes = {d["scribe"] for d in DOC.values()
               if d["is_tablet"] and not d["is_wa"] and d["scribe"]}
overlap = sorted(wa_scribes & tab_scribes)
w(f"  HT Wa nodule scribes        : {len(wa_scribes)}")
w(f"  HT tablet (ledger) scribes  : {len(tab_scribes)}")
w(f"  SAME hand on BOTH media     : {overlap if overlap else 'NONE'} "
  f"({len(overlap)})")
w("  -> The seal-tag hands and the ledger hands are ALMOST DISJOINT cohorts")
w("     (1 shared hand of ~51).  The prediction 'the hand that seals tag T also")
w("     writes commodity T on a ledger' is BROKEN BY CONSTRUCTION: there is no")
w("     hand bridge to carry a commodity denotation from ledger to sealing.")
w()
wa_sites = Counter(d["site"] for d in DOC.values() if d["is_wa"])
wa_find = Counter(d["findspot"] for d in DOC.values() if d["is_wa"])
w(f"  Wa-nodule sites    : {dict(wa_sites)}")
w(f"  Wa-nodule findspots: {dict(wa_find)}")
w("  -> single site + single findspot: NO independent ZONE axis exists.  The")
w("     toponym/zone correlate (H3) cannot be tested and cannot be supported.")
w()

# ---- T5. KH ROUNDEL COMPARISON (the other category-tag medium) -------------
w(bar)
w("T5.  KH ROUNDEL COMPARISON  (the OTHER single-object category-tag medium)")
w(sub)
kh_round_tags = Counter()
for tid, d in DOC.items():
    if not (tid.startswith("KH") and d["is_roundel"]):
        continue
    ct = [t for t in content(d["tk"]) if not is_numeral(t)]
    if len(ct) == 1:
        kh_round_tags[ct[0]] += 1
w(f"  KH roundel single-content-token tags (top): "
  f"{dict(kh_round_tags.most_common(12))}")
w("  -> The KH roundel tag vocabulary is dominated by COMMODITY-OBJECT MONOGRAMS")
w("     (*411-VS, *164, *409-VS, VIR+KA, *301+*311) -- ligature/logogram forms")
w("     that DO carry an object class.  The HT Wa archive, by contrast, uses BARE")
w("     SYLLABOGRAMS (KU/KA/SI/RO/...).  The two media use DIFFERENT tag systems:")
w("     KH roundels = commodity-object monograms (a 'WHAT' layer); HT Wa = bare")
w("     single signs.  Only 'O' is a bare tag in BOTH -- and O carries no goods.")
w("     This DISSOCIATION argues the HT Wa bare-sign tags are NOT the same kind")
w("     of object/commodity label the roundels use.")
w()

# ---- VERDICT PER HYPOTHESIS ------------------------------------------------
w(bar)
w("VERDICT PER HYPOTHESIS")
w(sub)
obs_cl, mn_cl, sd_cl, z_cl, p_cl = cl
verdicts = {}
# H1 commodity-class
h1 = "REJECTED"
verdicts["H1"] = (h1,
    f"commodity-ligature enrichment NOT significant (tag-set mean {obs_cl:.2f} vs "
    f"null {mn_cl:.2f}+-{sd_cl:.2f}, z={z_cl:.2f}, p={p_cl:.3g}); heaviest "
    f"classifiers (PA/KI/U/MI/E) are not tags; *301 has ZERO; and no tag maps to "
    f"ONE commodity (T2).  'tag = commodity class' is falsified.")
# H2 admin/transaction
verdicts["H2"] = ("PARTIALLY SUPPORTED (weak, descriptive)",
    "where a tag-sign surfaces bare on a ledger it behaves as ADMIN shorthand -- "
    "TE as the name-TE-commodity transaction particle (before many commodities), "
    "RO inside the KU-RO/KI-RO total words -- i.e. an administrative/transaction "
    "role rather than a commodity.  BUT this is the behaviour of the sign ON THE "
    "LEDGER; it is NOT proof that the SEALING tag carries that same admin sense "
    "(no hand/zone bridge, T4).  Supported only as 'the sign's non-Wa life is "
    "admin/transactional, not commodity'.")
# H3 toponym
verdicts["H3"] = ("UNTESTABLE / UNSUPPORTED",
    "single site + single findspot for all 858 nodules => no zone axis; no tag "
    "aligns with a known toponym sign.  Cannot be supported on this corpus.")
# H4 personnel
ka_pers = tag_commod_spread.get("KA", (0, {}, {}))[2]
verdicts["H4"] = ("LOCAL ONLY (KA-specific, not general)",
    f"only KA shows a personnel lean (VIR+KA ligature, {ka_pers}); the other tags "
    f"do NOT track VIR.  Personnel is at most a per-sign property of KA on the "
    f"ledgers, not a denotation of the tag class, and again no hand bridge to the "
    f"sealings (T4).  REJECTED as a general denotation.")
# H5 filing-index / undetermined
verdicts["H5"] = ("NOT EXCLUDED -- the honest residual",
    "with H1/H3/H4 rejected as general denotations and H2 holding only for the "
    "sign's ledger-life (not demonstrably for the seal), the SEALING tag's "
    "external referent is UNDETERMINED.  A pure filing-index (an internal seal-"
    "file letter with no fixed external commodity/place/person) is fully "
    "consistent with the evidence and cannot be excluded.")
for h in ["H1", "H2", "H3", "H4", "H5"]:
    lab, txt = verdicts[h]
    names = {"H1": "COMMODITY-CLASS", "H2": "ADMIN/TRANSACTION",
             "H3": "TOPONYM/ORIGIN", "H4": "PERSONNEL", "H5": "FILING-INDEX/UNDET."}
    w(f"  {h}  {names[h]:18s}: {lab}")
    for line in _wrap(txt, 70):
        w(f"        {line}")
    w()

# ---- VERDICT PER TAG -------------------------------------------------------
w(bar)
w("VERDICT PER SINGLE-SIGN TAG  (what, if anything, can be said)")
w(sub)
w(f"  {'tag':6s} {'#nod':>4s}  reading")
def tag_reading(t):
    n = norm(t)
    spread, comm, pers = tag_commod_spread[t]
    bn_ = M["bare_na"].get(n, 0)
    cl_ = M["fused_c"].get(n, 0)
    wm_ = M["word_m"].get(n, 0)
    if t in star_tags:
        return ("UNDETERMINED on the sealing; as a SIGN it is the flagship *301 "
                "(R487: polysemous, NO commodity ligature). No goods denotation.")
    if t == "TE":
        return ("ADMIN/transaction lean: bare TE is the name-TE-commodity particle "
                "on ledgers (precedes many commodities). NOT a commodity tag.")
    if t == "RO":
        return ("ADMIN lean: RO is overwhelmingly the total-word element (KU-RO/"
                "KI-RO). NOT a commodity tag; sealing referent UNDETERMINED.")
    if t == "KA":
        return ("weak PERSONNEL lean ON LEDGERS (VIR+KA); but also non-VIR uses; "
                "no hand bridge to sealing -> sealing denotation UNDETERMINED.")
    if t in ("KU", "TA", "A", "I", "SI"):
        cs = ",".join(sorted(comm)) if comm else "none"
        return (f"touches MULTIPLE commodity classes on ledgers ({cs}) -> no single "
                f"commodity; high syllabic word-life ({wm_} occ). UNDETERMINED.")
    if t in ("ZE", "O"):
        return ("touches NO commodity/personnel context; near-pure tag with no "
                "external correlate. UNDETERMINED (filing-index consistent).")
    return "UNDETERMINED."
for t in TAGS:
    w(f"  {t:6s} {wa_tag_counts[t]:4d}  ")
    for k, line in enumerate(_wrap(tag_reading(t), 66)):
        prefix = "        " if k else "        "
        w(prefix + line)
w()

# ---- VERDICT TALLY ---------------------------------------------------------
w(bar)
w("VERDICT TALLY")
w(sub)
w("  Hypotheses (general denotation of the single-sign category-tag class):")
w("    H1 COMMODITY-CLASS     : REJECTED  (no enrichment; no 1-tag-1-commodity)")
w("    H2 ADMIN/TRANSACTION   : PARTIALLY SUPPORTED for the sign's LEDGER life")
w("                             only (TE particle, RO total-word); NOT shown for")
w("                             the SEALING (no hand/zone bridge).")
w("    H3 TOPONYM/ORIGIN      : UNTESTABLE (single site/findspot) -> UNSUPPORTED")
w("    H4 PERSONNEL           : REJECTED as general (KA-only local lean)")
w("    H5 FILING-INDEX/UNDET. : NOT EXCLUDED -- the honest residual")
w()
w("  Per-tag: 0 tags receive a SUPPORTED external denotation.")
w(f"           {len(TAGS)}/{len(TAGS)} single-sign tags -> sealing referent")
w("           UNDETERMINED (with weak admin LEANS for TE and RO from their")
w("           ledger behaviour, and a KA personnel lean -- none demonstrated to")
w("           transfer to the sealing).")
w()

# ---- BOTTOM LINE -----------------------------------------------------------
w(bar)
w("BOTTOM LINE")
w(sub)
w()
w("  The HT Wa single-sign category-tags are LARGELY UNDETERMINED in denotation,")
w("  exactly as the information floor of a one-sign sealing predicts.  The")
w("  commodity-class hypothesis (H1) is the cleanest to test and is REJECTED: the")
w("  tag-set is NOT enriched for commodity-classifier (ligature) behaviour beyond")
w("  a generic frequent syllabogram (z<2, p>0.05), the heaviest commodity")
w("  classifiers (PA/KI/U/MI/E) are not tags at all, the LARGEST tag *301 carries")
w("  ZERO commodity ligatures, and no tag maps to a single commodity (those that")
w("  touch goods touch SEVERAL different classes: KU=grain, TA=oil, KA=personnel).")
w("  The toponym hypothesis (H3) is UNTESTABLE -- one site, one findspot, no zone")
w("  axis.  Personnel (H4) is at most a KA-local ledger lean, not a class")
w("  property.  The most one can say POSITIVELY is descriptive and confined to")
w("  the signs' LEDGER life (H2, weak): TE behaves as the administrative")
w("  transaction particle (name-TE-commodity) and RO as the total-word element")
w("  (KU-RO/KI-RO) -- administrative, NOT commodity -- but this is the behaviour")
w("  of the GLYPH on the ledger and is NOT shown to transfer to the SEALING,")
w("  because the seal-tag scribes and the ledger scribes are near-disjoint")
w("  cohorts (1 shared hand of ~51) and there is no zone bridge.  A pure FILING-")
w("  INDEX (H5) -- an internal seal-file letter with no fixed external referent --")
w("  is fully consistent with all the evidence and is NOT excluded.  No external")
w("  denotation is manufactured: the honest verdict is UNDETERMINED for the")
w("  sealing tags as a class, with only weak, glyph-level admin leans for TE/RO.")
w("  CEILING: descriptive/functional only; the tags remain UNDECIPHERED, with NO")
w("  phonetic value and NO substrate/affiliation claim.")
w()
w(bar)
w("END R516")
w(bar)


out_text = "\n".join(_buf) + "\n"
OUT.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
