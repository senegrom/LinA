#!/usr/bin/env python3
"""
R351 -- -(J)E MORPHEME DEEP-DIVE (Cycladic Vocative? Lexical Stem?)
=====================================================================

R342 surfaced four Thera-exclusive cult forms on clay vessels:
  A-JE           THEZb7  hapax
  A-RE           THEZb4  hapax
  A-TA-NA-JE     THEZb6  hapax
  A-RE-SA-NA     THEZb2  hapax (no -JE final; included as Theran companion)

The hypothesis: -(J)E is a Cycladic-distinctive cult-name vocative
morphology, with A-TA-NA-JE the LinA antecedent of LinB A-TA-NA-PO-TI-NI-JA
"Athena Potnia".

R351 tests the hypothesis corpus-wide:
  1. Catalogue every -JE-final token in LinA (and bare JE).
  2. Bias test for Theran concentration of -JE vs background.
  3. Companion final-morpheme survey (-NA -SI -DE -TE -ME -RO -SE).
  4. Theonym/cult plausibility test on co-occurrence + register.
  5. A-TA-NA-JE special-case: is there an unmarked A-TA-NA stem?
  6. Honest TIER assignment per candidate.

Stdlib only. Python 3.14.

Inputs : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Output : E:/OneDrive/Coding/LinA/analysis/r351_je_morpheme_deepdive_results.txt
"""

from __future__ import annotations

import io
import json
import math
import sys
from pathlib import Path
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT       = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH   = ROOT / "analysis" / "r351_je_morpheme_deepdive_results.txt"


# ---------------------------------------------------------------------------
# Site bucketing (re-using R342 mapping)
# ---------------------------------------------------------------------------
SITE_BUCKET: Dict[str, str] = {
    "Thera": "THE",
    "Haghia Triada": "HT",
    "Khania": "KH",
    "Zakros": "ZA",
    "Phaistos": "PH",
    "Knossos": "KN",
    "Palaikastro": "OTHE",
    "Malia": "OTHE",
    "Iouktas": "OTHE",
    "Arkhalkhori": "OTHE",
    "Petras": "OTHE",
    "Syme": "OTHE",
    "Tylissos": "OTHE",
    "Gournia": "OTHE",
    "Pyrgos": "OTHE",
    "Crete": "OTHE",
    "Mokhilos": "OTHE",
    "Psykhro": "OTHE",
    "Vrysinas": "OTHE",
    "Apodoulou": "OTHE",
    "Kophinas": "OTHE",
    "Larani": "OTHE",
    "Poros Herakleiou": "OTHE",
    "Zominthos": "OTHE",
    "Kardamoutsa": "OTHE",
    "Kamilari": "OTHE",
    "Kannia": "OTHE",
    "Nerokurou": "OTHE",
    "Papourou": "OTHE",
    "Platanos": "OTHE",
    "Prassa": "OTHE",
    "Selakanos": "OTHE",
    "Sitia": "OTHE",
    "Skhinia": "OTHE",
    "Skoteino Cave": "OTHE",
    "Troullos": "OTHE",
    "Traostalos": "OTHE",
    "Trypiti": "OTHE",
    "Armenoi": "OTHE",
    "Fourni": "OTHE",
    "Haghios Stehanos": "OTHE",
    "Kalo Chorafi": "OTHE",
    "Kea": "OAEG",
    "Miletos": "OAEG",
    "Milos": "OAEG",
    "Mycenae": "OAEG",
    "Kythera": "OAEG",
    "Samothrace": "OAEG",
    "Troy": "OAEG",
    "Tel Haror": "OAEG",
    "Tiryns": "OAEG",
    "Margiana": "OAEG",
}
ALL_BUCKETS = ["THE", "HT", "KH", "ZA", "PH", "KN", "OTHE", "OAEG"]
NON_THE_BUCKETS = [b for b in ALL_BUCKETS if b != "THE"]


# ---------------------------------------------------------------------------
# Token filtering (re-using R342 logic, condensed)
# ---------------------------------------------------------------------------
import re

_RE_NUMERIC_ASCII   = re.compile(r"^[0-9]+$")
_RE_FRACTION_ASCII  = re.compile(r"^[A-Z]+/[A-Z]+$")
_RE_LOGOGRAM_STAR   = re.compile(r"^\*[0-9]+[A-Z]?(\+\*?[0-9]+[A-Z]?)*(-.*)?$")
_RE_LOGOGRAM_PLUS   = re.compile(r"^[A-Z][A-Z0-9]*(\+[A-Z0-9\[\]\?\*]+)+$")
_RE_SUB_DIGIT       = re.compile(r"^[₀-₉]+$")
_FRAC_CHARS         = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓¼⅕⅙⅐⅛⅔¾⅖⅗⅘⅚⅜⅝⅞")
PURE_LOGOGRAMS: Set[str] = {
    "VIR","MUL","OVI","OVIm","OVIf","CAP","CAPm","CAPf",
    "BOS","BOSm","BOSf","SUS","SUSm","SUSf",
    "GRA","OLE","VIN","FIC","AROM","OLIV","CYP",
    "BIG","L","HIDE","double mina","mina","talent",
}
_METRIC_SINGLE = {"J","D","E","B","H","K","Q","F","G","—","≈","≪","≫"}


def is_syllabic_token(w: str) -> bool:
    if not w:
        return False
    if w in ("\n", "𐄁"):
        return False
    if w in PURE_LOGOGRAMS:
        return False
    if _RE_NUMERIC_ASCII.match(w):
        return False
    if _RE_LOGOGRAM_STAR.match(w):
        return False
    if _RE_LOGOGRAM_PLUS.match(w):
        return False
    if _RE_FRACTION_ASCII.match(w):
        return False
    if _RE_SUB_DIGIT.match(w):
        return False
    for ch in w:
        cp = ord(ch)
        if ch in _FRAC_CHARS:
            return False
        if 0x10100 <= cp <= 0x1013F:
            return False
        if 0x10760 <= cp <= 0x1077F:
            return False
        if 0xE000 <= cp <= 0xF8FF:
            return False
        if 0xF0000 <= cp <= 0xFFFFF:
            return False
    if all(c in "-+" for c in w):
        return False
    if len(w) == 1 and w.isalpha() and w.isupper():
        return False
    if w in _METRIC_SINGLE:
        return False
    if any(c.isdigit() and not (0x2080 <= ord(c) <= 0x2089) for c in w if ord(c) < 0x80):
        return False
    return True


# ---------------------------------------------------------------------------
# Support classification (re-using R340 logic)
# ---------------------------------------------------------------------------
def support_register(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    admin_keys = ("tablet", "roundel", "nodule", "noduli", "nodulus",
                  "sealing", "lames", "sided bar", "label", "inked")
    libation_keys = ("libation", "stone vessel", "stone vase", "pithos",
                     "altar", "stone table", "libation table", "ladle",
                     "plaster", "stone object", "clay vessel", "metal object",
                     "architecture", "graffito", "ivory", "loom weight",
                     "triton")
    if any(k in sup for k in admin_keys):
        return "ADMIN"
    if any(k in sup for k in libation_keys):
        return "CULT/DEDIC"
    return "OTHER"


# ---------------------------------------------------------------------------
# Reference sets (cult-context profile -- R331/R336/R340)
# ---------------------------------------------------------------------------
LIBATION_TOKENS: Set[str] = {
    "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA", "A-TA-I",
    "I-NA-JA", "I-NA-TA-I-*301-WA-E", "U-NA-RU-KA-NA-TI",
    "U-NA-KA-NA-SI", "ME-TU", "SA-NA", "PI-TE-RI", "SI-RU-TE",
    "DI-RI-NA-JA", "ZA-SA-RA", "JA-DI-KI-TU", "I-DA-MA-TE",
    "DA-MA-TE", "I-PI-NA-MA", "OL", "OS", "DA-WE-DA",
    "TA-NA-I-*301-U-TI-NU", "A-NA-TI-*301-WA-JA", "*301-WA",
}
DEDIC_SUPPORTS = {"clay vessel", "stone vessel", "libation table",
                  "stone table", "stone object", "graffito",
                  "loom weight", "triton", "metal object", "altar",
                  "ivory", "plaster", "architecture", "pithos",
                  "libation"}


# ---------------------------------------------------------------------------
# Chi-square approximation (stdlib)
# ---------------------------------------------------------------------------
def chi2_pvalue_2x2(a: int, b: int, c: int, d: int) -> Tuple[float, float]:
    """2x2 contingency:
        observed | THE  | non-THE
        ---------+------+--------
        target   |  a   |   b
        other    |  c   |   d

    Returns (chi2, p_value) with continuity correction (Yates).
    Uses survival function of chi-square at df=1 via complementary error fn.
    """
    n = a + b + c + d
    if n == 0:
        return 0.0, 1.0
    # expected counts under independence
    row1 = a + b
    row2 = c + d
    col1 = a + c
    col2 = b + d
    if row1 == 0 or row2 == 0 or col1 == 0 or col2 == 0:
        return 0.0, 1.0
    E = [
        row1 * col1 / n,
        row1 * col2 / n,
        row2 * col1 / n,
        row2 * col2 / n,
    ]
    O = [a, b, c, d]
    # Yates continuity correction
    chi2 = 0.0
    for o, e in zip(O, E):
        if e > 0:
            chi2 += (abs(o - e) - 0.5) ** 2 / e
    # df=1: p = erfc(sqrt(chi2/2))
    p = math.erfc(math.sqrt(chi2 / 2.0))
    return chi2, p


# ---------------------------------------------------------------------------
# Load corpus
# ---------------------------------------------------------------------------
data = json.load(INSCR_PATH.open(encoding="utf-8"))

# Inscription-level structures
# tab_meta[tid] = (site, bucket, support, register, ordered token list, ordered all-words list)
tab_meta: Dict[str, dict] = {}
total_mapped = 0
all_token_total = 0

# token -> {bucket: count}
token_bucket: Dict[str, Counter] = defaultdict(Counter)
# token -> set of tab_ids (presence)
token_tabs: Dict[str, Set[str]] = defaultdict(set)
# token -> {support_register: count}
token_register: Dict[str, Counter] = defaultdict(Counter)
# token -> {support_string: count}
token_support_raw: Dict[str, Counter] = defaultdict(Counter)
# bucket tablet count
tablets_per_bucket: Counter = Counter()

# build per-tablet token sequence for cooccurrence
tab_tokens: Dict[str, List[str]] = {}

for tab_id, entry in data.items():
    if not isinstance(entry, dict):
        continue
    site = entry.get("site") or ""
    if not site:
        continue
    bucket = SITE_BUCKET.get(site)
    if bucket is None:
        continue
    support_raw = entry.get("support") or "?"
    reg = support_register(entry)
    tw = entry.get("transliteratedWords") or []

    syl_tokens: List[str] = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        if is_syllabic_token(s):
            syl_tokens.append(s)

    if not syl_tokens:
        continue

    total_mapped += 1
    tablets_per_bucket[bucket] += 1
    tab_meta[tab_id] = {
        "site": site,
        "bucket": bucket,
        "support": support_raw,
        "register": reg,
        "tokens": syl_tokens,
    }
    tab_tokens[tab_id] = syl_tokens

    seen_in_tab: Set[str] = set()
    for tk in syl_tokens:
        token_bucket[tk][bucket] += 1
        token_register[tk][reg] += 1
        token_support_raw[tk][support_raw] += 1
        all_token_total += 1
        seen_in_tab.add(tk)
    for tk in seen_in_tab:
        token_tabs[tk].add(tab_id)


# ---------------------------------------------------------------------------
# Helper: token co-occurrence (per inscription)
# ---------------------------------------------------------------------------
# tab presence by token -> co-occ counter
def cooccurrence_for(tok: str) -> Counter:
    co = Counter()
    for tid in token_tabs.get(tok, set()):
        for other in set(tab_tokens.get(tid, [])):
            if other == tok:
                continue
            co[other] += 1
    return co


def has_libation_neighbour(tok: str) -> Tuple[bool, List[str]]:
    """Return (True, [hit_libation_tokens]) if any inscription containing tok
    also contains a known libation/cult token."""
    hits: List[str] = []
    for tid in token_tabs.get(tok, set()):
        for other in set(tab_tokens.get(tid, [])):
            if other == tok:
                continue
            if other in LIBATION_TOKENS:
                hits.append(other)
    return bool(hits), sorted(set(hits))


def in_dedic_register(tok: str) -> Tuple[int, int]:
    """Return (#cult/dedic attestations, total attestations) for the token."""
    cnt_dedic = 0
    cnt_total = 0
    for tid in token_tabs.get(tok, set()):
        meta = tab_meta.get(tid)
        if not meta:
            continue
        cnt_total += 1
        if meta["register"] == "CULT/DEDIC":
            cnt_dedic += 1
    return cnt_dedic, cnt_total


# ---------------------------------------------------------------------------
# 1. Enumerate -JE-final tokens (and bare JE)
# ---------------------------------------------------------------------------
all_tokens = sorted(token_bucket.keys())
je_final: List[str] = []
for t in all_tokens:
    # Bare JE: count as JE-bearing
    if t == "JE":
        je_final.append(t)
        continue
    # Anything ending in -JE
    if t.endswith("-JE"):
        je_final.append(t)


# ---------------------------------------------------------------------------
# 2. Bias test: Theran concentration of -JE-final tokens
# ---------------------------------------------------------------------------
total_token_occ = sum(sum(c.values()) for c in token_bucket.values())
total_the_occ = sum(c.get("THE", 0) for c in token_bucket.values())
total_nonthe_occ = total_token_occ - total_the_occ

je_total = 0
je_the   = 0
for t in je_final:
    b = token_bucket[t]
    je_total += sum(b.values())
    je_the   += b.get("THE", 0)
non_je_total = total_token_occ - je_total
non_je_the   = total_the_occ - je_the
non_je_nonthe = non_je_total - non_je_the
je_nonthe = je_total - je_the

# Cell layout for chi2_pvalue_2x2(a,b,c,d) with
#     a = JE & THE
#     b = JE & non-THE
#     c = non-JE & THE
#     d = non-JE & non-THE
chi2_je, p_je = chi2_pvalue_2x2(je_the, je_nonthe, non_je_the, non_je_nonthe)


# ---------------------------------------------------------------------------
# 3. Companion morpheme survey: -NA -SI -DE -TE -ME -RO -SE
# ---------------------------------------------------------------------------
COMPANION_SUFFIXES = ["-NA", "-SI", "-DE", "-TE", "-ME", "-RO", "-SE"]

def tokens_ending(suffix: str) -> List[str]:
    return [t for t in all_tokens
            if t.endswith(suffix) and len(t) > len(suffix)]

morpheme_stats = []
for suf in ["-JE"] + COMPANION_SUFFIXES:
    if suf == "-JE":
        toks = je_final
    else:
        toks = tokens_ending(suf)
    s_total = 0
    s_the = 0
    for t in toks:
        b = token_bucket[t]
        s_total += sum(b.values())
        s_the   += b.get("THE", 0)
    if s_total == 0:
        continue
    s_nonthe = s_total - s_the
    other_total = total_token_occ - s_total
    other_the = total_the_occ - s_the
    other_nonthe = other_total - other_the
    chi2, p = chi2_pvalue_2x2(s_the, s_nonthe, other_the, other_nonthe)
    morpheme_stats.append({
        "suffix": suf,
        "n_types": len(toks),
        "n_occ":   s_total,
        "n_the":   s_the,
        "the_frac": s_the / s_total if s_total else 0.0,
        "chi2": chi2,
        "p":    p,
        "n_types_the_only": sum(
            1 for t in toks
            if token_bucket[t].get("THE", 0) > 0
            and sum(token_bucket[t].get(b, 0) for b in NON_THE_BUCKETS) == 0
        ),
    })


# ---------------------------------------------------------------------------
# 4. Per-token analysis: stem variants, top co-occ, cult plausibility
# ---------------------------------------------------------------------------
def stem_of_je(t: str) -> str:
    """Return the bare stem (without trailing -JE) for variant lookup."""
    if t == "JE":
        return ""
    if t.endswith("-JE"):
        return t[:-3]
    return t


def stem_variants(t: str) -> List[Tuple[str, int]]:
    """Find LinA tokens that are stem-equal (without -JE) to t, or whose stem
    has further morphemes appended (e.g. -E vs -JE vs -TE etc.)."""
    stem = stem_of_je(t)
    if not stem:
        # bare JE - skip
        return []
    found: List[Tuple[str, int]] = []
    for other in all_tokens:
        if other == t:
            continue
        if other == stem:
            found.append((other, sum(token_bucket[other].values())))
            continue
        # Other suffix variants of the same stem (e.g. A-TA-NA-TE for A-TA-NA-JE)
        if other.startswith(stem + "-") and len(other.split("-")) == len(t.split("-")):
            found.append((other, sum(token_bucket[other].values())))
    return sorted(found, key=lambda x: -x[1])


def assess_cult_tier(tok: str) -> Tuple[str, List[str]]:
    """Heuristic TIER assignment based on cult-context evidence.

    Returns (tier_label, list_of_evidence_strings).
    TIER-2 : strong cult cooccurrence + dedic register + plausible vocative
    TIER-3 : register-only signal, no cooccurrence corroboration
    TIER-4 : insufficient evidence (single hapax in admin context)
    """
    evidence: List[str] = []
    has_lib, hits = has_libation_neighbour(tok)
    if has_lib:
        evidence.append(f"co-occurs with libation token(s) {hits}")
    cnt_dedic, cnt_total = in_dedic_register(tok)
    if cnt_dedic > 0 and cnt_total > 0:
        evidence.append(f"dedic register {cnt_dedic}/{cnt_total}")
    # variant evidence
    variants = stem_variants(tok)
    if variants:
        ev_v = ", ".join(f"{v}({c})" for v, c in variants[:3])
        evidence.append(f"stem variants: {ev_v}")

    # Score
    has_dedic_register = (cnt_dedic > 0)
    has_cult_cooccurrence = has_lib
    has_stem_variant = bool(variants)

    if has_cult_cooccurrence and has_dedic_register:
        tier = "TIER-2"
    elif has_dedic_register and has_stem_variant:
        tier = "TIER-2"  # morphological evidence + dedic register
    elif has_dedic_register:
        tier = "TIER-3"
    elif has_cult_cooccurrence:
        tier = "TIER-3"
    else:
        tier = "TIER-4"
    return tier, evidence


# ---------------------------------------------------------------------------
# 5. A-TA-NA-JE special-case
# ---------------------------------------------------------------------------
ATA_NA_FAMILY = []
for t in all_tokens:
    # Anything beginning "A-TA-NA" or starting with "TA-NA" or equal to "A-TA"
    if t == "A-TA":
        ATA_NA_FAMILY.append(t)
    elif t.startswith("A-TA-NA"):
        ATA_NA_FAMILY.append(t)
    elif t.startswith("TA-NA-") or t == "TA-NA":
        ATA_NA_FAMILY.append(t)
# Deduplicate
ATA_NA_FAMILY = sorted(set(ATA_NA_FAMILY))


# ---------------------------------------------------------------------------
# Build the output report
# ---------------------------------------------------------------------------
out: List[str] = []

def w(s: str = "") -> None:
    out.append(s)


w("=" * 78)
w("R351 -- -(J)E MORPHEME DEEP-DIVE")
w("=" * 78)
w("")
w("Hypothesis (motivated by R342):  -(J)E is a Cycladic-distinctive cult-name")
w("vocative or theonymic ending preserved on Theran dedicatory clay vessels.")
w("If true, A-TA-NA-JE should be the LinA antecedent of LinB A-TA-NA-PO-TI-NI-JA.")
w("")
w(f"Inscriptions loaded     : {len(data)}")
w(f"Mapped tablets (with syl-tokens) : {total_mapped}")
w(f"Syllabic-token TYPES     : {len(all_tokens)}")
w(f"Syllabic-token OCCURRENCES tot   : {total_token_occ}")
w(f"  ... at THE (Thera): {total_the_occ} ({total_the_occ / total_token_occ * 100:.2f}%)")
w("")
w("Tablets per bucket:")
for b in ALL_BUCKETS:
    w(f"  {b:5s}  {tablets_per_bucket.get(b, 0):4d}")
w("")


# ---------------- SECTION 1 ------------------
w("=" * 78)
w("1. -JE-FINAL TOKENS, CORPUS-WIDE")
w("=" * 78)
w("")
w(f"{'TOKEN':<20s} {'OCC':>4s} {'TAB':>4s}  " + " ".join(f"{b:>4s}" for b in ALL_BUCKETS))
w("-" * 78)
for t in sorted(je_final, key=lambda x: (-sum(token_bucket[x].values()), x)):
    occ = sum(token_bucket[t].values())
    tab = len(token_tabs[t])
    row = f"{t:<20s} {occ:>4d} {tab:>4d}  "
    row += " ".join(f"{token_bucket[t].get(b, 0):>4d}" for b in ALL_BUCKETS)
    w(row)
w("")
w(f"Total -JE-final / JE tokens (types) : {len(je_final)}")
w(f"Total -JE-final occurrences         : {je_total}")
w(f"  ... at THE: {je_the} ({je_the / je_total * 100:.1f}% of -JE-final occurrences)")
w("")

# Detailed per-token breakdown
w("Per-token detail (support / register / co-occurrence):")
w("")
for t in sorted(je_final, key=lambda x: (-sum(token_bucket[x].values()), x)):
    occ = sum(token_bucket[t].values())
    n_tab = len(token_tabs[t])
    is_hapax = (occ == 1)
    w(f"  {t}")
    w(f"    occurrences     : {occ}  (tablets: {n_tab}, hapax: {is_hapax})")
    # support distribution
    sup_dist = ", ".join(f"{s!r}:{c}" for s, c in token_support_raw[t].most_common())
    w(f"    supports        : {sup_dist}")
    # register
    reg_dist = ", ".join(f"{r}:{c}" for r, c in token_register[t].most_common())
    w(f"    register        : {reg_dist}")
    # bucket
    bkt_dist = ", ".join(f"{b}:{token_bucket[t].get(b, 0)}"
                        for b in ALL_BUCKETS if token_bucket[t].get(b, 0) > 0)
    w(f"    site buckets    : {bkt_dist}")
    # top 3 cooccurrences
    co = cooccurrence_for(t)
    if co:
        top3 = co.most_common(3)
        co_str = ", ".join(f"{tk}({c})" for tk, c in top3)
        w(f"    top cooccurr.   : {co_str}")
    else:
        w(f"    top cooccurr.   : (none - solitary on tablet)")
    # stem variants
    variants = stem_variants(t)
    if variants:
        v_str = ", ".join(f"{v}({c})" for v, c in variants[:5])
        w(f"    stem variants   : {v_str}")
    else:
        w(f"    stem variants   : (none found)")
    # tier
    tier, evidence = assess_cult_tier(t)
    w(f"    cult assessment : {tier}")
    for e in evidence:
        w(f"        - {e}")
    w("")


# ---------------- SECTION 2 ------------------
w("=" * 78)
w("2. BIAS TEST: THERAN CONCENTRATION OF -JE FINAL MORPHOLOGY")
w("=" * 78)
w("")
w(f"2x2 contingency:")
w(f"             | THE  | non-THE | total")
w(f"  -JE-final  | {je_the:>4d} | {je_nonthe:>7d} | {je_total:>4d}")
w(f"  other      | {non_je_the:>4d} | {non_je_nonthe:>7d} | {non_je_total:>4d}")
w(f"  total      | {total_the_occ:>4d} | {total_nonthe_occ:>7d} | {total_token_occ:>4d}")
w("")
expected_je_at_the = je_total * total_the_occ / total_token_occ
w(f"Background rate THE/total = {total_the_occ}/{total_token_occ} = {total_the_occ/total_token_occ:.4f}")
w(f"Expected -JE occurrences at THE under independence: {expected_je_at_the:.2f}")
w(f"Observed -JE occurrences at THE                  : {je_the}")
w(f"Chi-square (Yates-corrected, df=1) = {chi2_je:.4f}")
w(f"p-value (erfc approximation)        = {p_je:.4f}")
if p_je < 0.05:
    w(f"  => SIGNIFICANT (p<0.05): Theran concentration of -JE is unlikely under chance.")
elif p_je < 0.10:
    w(f"  => MARGINAL (0.05 <= p < 0.10): weak trend toward Theran concentration.")
else:
    w(f"  => NOT SIGNIFICANT (p>=0.10): no detectable Theran bias.")
w("")


# ---------------- SECTION 3 ------------------
w("=" * 78)
w("3. COMPANION FINAL-MORPHEME SURVEY")
w("=" * 78)
w("")
w(f"{'SUFFIX':<7s} {'#types':>7s} {'#occ':>5s} {'#THE':>5s} {'%THE':>6s} {'chi2':>8s} {'p':>9s} {'THE-only types':>16s}")
w("-" * 78)
for ms in sorted(morpheme_stats, key=lambda r: -r["the_frac"]):
    w(f"{ms['suffix']:<7s} {ms['n_types']:>7d} {ms['n_occ']:>5d} "
      f"{ms['n_the']:>5d} {ms['the_frac']*100:>5.1f}% "
      f"{ms['chi2']:>8.3f} {ms['p']:>9.4f} {ms['n_types_the_only']:>16d}")
w("")
w("Read: '%THE' is the share of that-morpheme occurrences that sit on a")
w("Theran support. Background rate is roughly")
w(f"      {total_the_occ/total_token_occ*100:.2f}% .")
w("Significant deviation (p<0.05) implies the morpheme is over-represented")
w("(or under-represented) on Theran supports relative to chance.")
w("")


# ---------------- SECTION 4 ------------------
w("=" * 78)
w("4. THEONYM HYPOTHESIS TEST PER -JE TOKEN")
w("=" * 78)
w("")
w("For each -JE-final token, we assess:")
w("  (a) Co-occurrence with known libation/cult tokens (R331 / R336 / R340)")
w("  (b) Sits on a cult/dedicatory support register?")
w("  (c) Has a bare-stem or -TE/-RE/-NE variant?")
w("")
w("Coding rubric (heuristic, NOT a proof):")
w("  TIER-2  = dedicatory register + (cult cooccurrence OR stem-variant evidence)")
w("            => candidate cult-name with -(J)E morphology")
w("  TIER-3  = one of the above only")
w("  TIER-4  = no register + no cooccurrence corroboration")
w("")
w(f"{'TOKEN':<22s} {'TIER':<8s} {'EVIDENCE'}")
w("-" * 78)
for t in sorted(je_final, key=lambda x: (-sum(token_bucket[x].values()), x)):
    tier, evidence = assess_cult_tier(t)
    ev = " | ".join(evidence) if evidence else "(none)"
    w(f"  {t:<22s} {tier:<8s} {ev}")
w("")


# ---------------- SECTION 5 ------------------
w("=" * 78)
w("5. A-TA-NA / TA-NA-* / A-TA FAMILY  (special test for A-TA-NA-JE)")
w("=" * 78)
w("")
w("If A-TA-NA appears as a BARE stem somewhere in the LinA corpus, then the")
w("final -(J)E in A-TA-NA-JE is an adjustable morpheme and the vocative")
w("hypothesis is sustainable. If A-TA-NA-JE is the only attested form, the")
w("-JE may be part of a frozen lexical stem (no vocative inference allowed).")
w("")
w(f"{'TOKEN':<22s} {'OCC':>4s} {'SITE-DIST'}")
w("-" * 78)
for t in sorted(ATA_NA_FAMILY,
                key=lambda x: (-sum(token_bucket[x].values()), x)):
    occ = sum(token_bucket[t].values())
    bkt = ", ".join(f"{b}:{token_bucket[t].get(b,0)}"
                    for b in ALL_BUCKETS if token_bucket[t].get(b, 0) > 0)
    w(f"  {t:<22s} {occ:>4d}  {bkt}")
w("")
# Detailed contexts for the family
w("Inscription contexts for A-TA-NA family tokens:")
w("")
for t in sorted(ATA_NA_FAMILY):
    for tid in sorted(token_tabs.get(t, set())):
        meta = tab_meta.get(tid, {})
        site = meta.get("site", "?")
        sup = meta.get("support", "?")
        toks = meta.get("tokens", [])
        w(f"  {t:<22s} @ {tid:<14s} site={site:<14s} support={sup}")
        w(f"     syllabic neighbours: {toks}")
    w("")

# Verdict
has_bare_ata_na = any(t == "A-TA-NA" for t in ATA_NA_FAMILY)
other_ata_na_suffixes = [t for t in ATA_NA_FAMILY
                         if t.startswith("A-TA-NA-")
                         and t != "A-TA-NA-JE"]
w("Verdict for A-TA-NA-JE:")
if has_bare_ata_na and other_ata_na_suffixes:
    w("  - Bare stem A-TA-NA IS attested (occurrence count above).")
    w(f"  - Alternative suffixes attested: {other_ata_na_suffixes}")
    w("  - => The -(J)E suffix is ADJUSTABLE: vocative / vocalic-final inflexion")
    w("       hypothesis is sustainable (TIER-3 morphological evidence).")
elif has_bare_ata_na:
    w("  - Bare stem A-TA-NA IS attested.  No other suffixed variants observed.")
    w("  - => -(J)E is at least non-lexical: it pairs with an unmarked variant.")
    w("       Vocative / case-marker hypothesis remains TIER-3.")
elif other_ata_na_suffixes:
    w("  - No bare A-TA-NA, BUT alternative -X suffix variants are attested.")
    w(f"    {other_ata_na_suffixes}")
    w("  - => -(J)E behaves morphologically like the other -X endings; TIER-3.")
else:
    w("  - No bare A-TA-NA, no alternative A-TA-NA-X suffixes.")
    w("  - => -(J)E may be a frozen lexical stem ending.")
    w("       Vocative inference NOT supported.")
w("")


# ---------------- SECTION 6 ------------------
w("=" * 78)
w("6. BOTTOM LINE")
w("=" * 78)
w("")
# Pull the key numbers
n_je_types = len(je_final)
n_je_the_exclusive = sum(
    1 for t in je_final
    if token_bucket[t].get("THE", 0) > 0
    and sum(token_bucket[t].get(b, 0) for b in NON_THE_BUCKETS) == 0
)
w(f"  -JE/JE token types in corpus            : {n_je_types}")
w(f"  -JE/JE total occurrences                 : {je_total}")
w(f"  Theran -JE occurrences                  : {je_the}  ({je_the/je_total*100:.1f}% of -JE)")
w(f"  Theran share of all syllabic occurrences: {total_the_occ/total_token_occ*100:.2f}%")
w(f"  Chi-square Theran-bias p-value           : {p_je:.4f}")
w(f"  Thera-exclusive -JE types               : {n_je_the_exclusive}")
w("")
w("Note: with such a small Theran corpus (~18 entries, ~6 tablets + 9 clay")
w("vessels), most -JE attestations at Thera are hapax legomena. The")
w("statistical signal therefore hinges on a tiny sample; tier assignments")
w("for individual tokens remain conservative (TIER-2 / TIER-3 only, no")
w("TIER-1 promotion from R351 evidence alone).")
w("")
w("If chi-square is significant AND multiple -JE tokens cluster on cult")
w("/ dedicatory supports, the -(J)E morpheme has real Cycladic profile")
w("but is best read as a substrate cult-vocative or theonym-vocalic")
w("inflexion, NOT as a phonologically Greek vocative on a Linear A base.")
w("")

# Persist
text = "\n".join(out) + "\n"
OUT_PATH.write_text(text, encoding="utf-8")
print(f"Wrote {OUT_PATH}")
print(f"  total mapped tablets: {total_mapped}")
print(f"  -JE-final token types: {n_je_types}, total occ {je_total}, THE-occ {je_the}")
print(f"  Theran-bias chi2 = {chi2_je:.4f}, p = {p_je:.4f}")
print(f"  Thera-exclusive -JE types: {n_je_the_exclusive}")
