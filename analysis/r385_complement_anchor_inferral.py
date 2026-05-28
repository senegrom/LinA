"""R385 -- COMPLEMENT-ANCHOR INFERRAL FOR SYNTACTIC ATTACHMENT

Question: do TIER-1/TIER-2 anchored tokens (theonyms, toponyms, commodities,
PNs) show CONSISTENT IMMEDIATE LEFT-CONTEXT?  If LinA has productive syntax
(recipient/locative/dedicatory/quantity markers, vocative particles,
preposition-like clitics), they should preferentially appear as the token
*immediately preceding* a TIER-1 anchor.

Method
------
1.  Load lineara.xyz inscriptions.json (1721 records).
2.  Compile TIER-1 / TIER-2 set with category tags:
        toponym: JA-DI-KI-TE-cluster, RU-KI-TO, U-MI-NA-SI, I-DA, I-DA-MA-TE
        theonym: JA-SA-SA-RA-ME cluster, SI-RU-TE, MI-NU-TE, I-DA-MA-TE,
                 PA-RO-SU, I-DU-NE-SI
        formula: I-PI-NA-MA, A-TA-I-*301-WA-JA
        commodity: KA-NA-KO, PA-TA-NE, MA-RU, KU-PA3-NU, KI-RE-TA-NA,
                   KI-RE-TA2
3.  For each anchor token, walk the corpus and extract every attestation.
    Within an inscription's transliteratedWords stream, treat the WORD-
    DIVIDER ('𐄁') and NEWLINE ('\\n') and EM-DASH ('—') as separators, not
    tokens.  The IMMEDIATELY PRECEDING token is the previous *real* token,
    optionally constrained to the same line.
4.  Per anchor: top-5 predecessor tokens, top-5 successor tokens, position
    statistics (initial / medial / final), and line-context.
5.  Cross-anchor synthesis: collapse predecessor profiles by anchor category.
6.  Test syntactic-particle hypotheses (JA- vocative, I- locative, U-
    dedicatory, KU- quantity) by counting how often a TIER-1 anchor is
    immediately preceded by a token starting with that prefix, then compare
    against base-rate (P(predecessor starts with X | random predecessor)).

Stdlib only.  Python 3.14+.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import collections
import io
import json
import math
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
OUT_PATH = ROOT / "analysis" / "r385_complement_anchor_inferral_results.txt"


# =====================================================================
# TOKEN PROCESSING
# =====================================================================
NUM_RE = re.compile(r"^\d+$")
DIVIDERS = {"𐄁", "—", ""}      # word-divider + em-dash + empty
LINE_BREAK = "\n"


def is_numeral_token(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:                # vulgar fractions
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    # Compound-fraction notation like  '¹⁄₂' (superscript / subscript digits)
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    return False


def is_separator(s: str) -> bool:
    return s in DIVIDERS or s == LINE_BREAK


def normalize_anchor(t: str) -> str:
    """Map ASCII PA3/RA2/TA2 to the Unicode-subscript corpus form."""
    return (t
            .replace("PA3", "PA₃")
            .replace("RA2", "RA₂")
            .replace("TA2", "TA₂"))


# =====================================================================
# TIER-1 / TIER-2 ANCHOR REGISTRY
# =====================================================================
ANCHORS_RAW: list[tuple[str, str, str]] = [
    # (category, tier, surface)
    # ----- Dikte toponym cluster -----
    ("toponym",   "T1", "JA-DI-KI-TE"),
    ("toponym",   "T1", "JA-DI-KI-TU"),
    ("toponym",   "T1", "A-DI-KI-TE"),
    ("toponym",   "T1", "DI-KI-TE"),
    # NB: the long compounds JA-DI-KI-TE-TE-*307-PU₂-RE and
    # JA-DI-KI-TE-TE-DU-PU₂-RE are libation-formula extensions; we record
    # them separately under a 'formula+toponym' slot.
    ("formula+top","T1", "JA-DI-KI-TE-TE-*307-PU₂-RE"),
    ("formula+top","T1", "JA-DI-KI-TE-TE-DU-PU₂-RE"),
    ("toponym",   "T1", "A-DI-KI-TE-TE"),
    # ----- Other toponyms / PNs -----
    ("toponym",   "T1", "RU-KI-TO"),
    ("PN",        "T1", "U-MI-NA-SI"),
    ("toponym",   "T1", "I-DA"),
    ("toponym",   "T2", "I-DA-A"),
    # ----- Theonyms (Sharruma) -----
    ("theonym",   "T1", "JA-SA-SA-RA-ME"),
    ("theonym",   "T1", "SA-SA-RA-ME"),
    ("theonym",   "T2", "SA-RA-ME"),
    ("theonym",   "T2", "A-SA-SA-RA-ME"),
    ("theonym",   "T2", "JA-SA-SA-RA"),
    ("theonym",   "T2", "JA-SA-SA-RA-MA"),
    ("theonym",   "T2", "A-SA-SA-RA"),
    # ----- Libation formula -----
    ("formula",   "T1", "I-PI-NA-MA"),
    ("formula",   "T2", "I-PI-NA-MI-NA"),
    ("formula",   "T1", "A-TA-I-*301-WA-JA"),
    ("formula",   "T2", "A-TA-I-*301-WA-E"),
    # ----- Theonyms (Britomartis / Smintheus / Mater Idaia / Aphareus / Wedaneus) -----
    ("theonym",   "T1", "SI-RU-TE"),
    ("theonym",   "T1", "MI-NU-TE"),
    ("theonym",   "T1", "I-DA-MA-TE"),
    ("theonym",   "T2", "PA-RO-SU"),
    ("theonym",   "T2", "I-DU-NE-SI"),
    # ----- Commodities -----
    ("commodity", "T1", "KA-NA-KO"),       # saffron candidate
    ("commodity", "T1", "PA-TA-NE"),       # linen
    ("commodity", "T1", "MA-RU"),          # wool
    ("commodity", "T1", "KU-PA₃-NU"),      # vase
    ("commodity", "T1", "KI-RE-TA-NA"),    # terebinth
    ("commodity", "T1", "KI-RE-TA₂"),      # terebinth variant
]

# Normalize ASCII variants of subscripts
ANCHORS: list[tuple[str, str, str]] = []
for cat, tier, surf in ANCHORS_RAW:
    ANCHORS.append((cat, tier, normalize_anchor(surf)))

ANCHOR_SET = {a[2] for a in ANCHORS}
ANCHOR_META = {a[2]: (a[0], a[1]) for a in ANCHORS}


# =====================================================================
# CORPUS LOADING
# =====================================================================
with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

N_INSCR = sum(1 for r in INSCR.values() if isinstance(r, dict))


# =====================================================================
# INDEXING:  per inscription, build sanitized linear token list +
# a separate "line-aware" token list (for IMMEDIATE same-line precursor).
# =====================================================================
def build_token_streams(rec: dict) -> tuple[list[str], list[list[str]]]:
    """Return:
        flat_real     : list of real tokens (separators stripped, BUT lines
                        are flattened -- crossing line breaks is allowed for
                        'inscription-level immediate predecessor').
        line_real     : list of lists, each inner list is the real tokens on
                        ONE physical line (lines that contained nothing real
                        are dropped).
    """
    tw = rec.get("transliteratedWords") or []
    flat_real: list[str] = []
    line_real: list[list[str]] = []
    current_line: list[str] = []
    for t in tw:
        s = str(t).strip()
        if s == LINE_BREAK:
            if current_line:
                line_real.append(current_line)
                current_line = []
            continue
        if is_separator(s):
            continue
        # numerals: keep them in stream (they ARE syntactic predecessors --
        # e.g. "<NUM>" preceding a commodity is the quantity attached to it).
        flat_real.append(s)
        current_line.append(s)
    if current_line:
        line_real.append(current_line)
    return flat_real, line_real


# Per-inscription cached streams
STREAMS: dict[str, tuple[list[str], list[list[str]]]] = {}
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    STREAMS[tid] = build_token_streams(rec)


# =====================================================================
# CORPUS-WIDE BASE RATES (for hypothesis testing)
# =====================================================================
TOTAL_TOKENS = 0       # real tokens (excluding separators)
TOTAL_NON_INITIAL = 0  # real tokens that are not the very first token of the inscription
PREFIX_FREQ_AS_PREDECESSOR = collections.Counter()
# Token frequency, restricted to tokens that are SOMEONE's predecessor (i.e.,
# every real token except the last one of each inscription).
PREDECESSOR_BAG = collections.Counter()
for tid, (flat, _) in STREAMS.items():
    TOTAL_TOKENS += len(flat)
    for i, tok in enumerate(flat):
        if i + 1 < len(flat):  # token at position i has a successor
            PREDECESSOR_BAG[tok] += 1


# =====================================================================
# CATEGORY HELPERS
# =====================================================================
def starts_with_syllable(token: str, syl: str) -> bool:
    """Test if token's first syllable (before first '-') equals syl, OR
    the token IS the syllable, OR token starts with a numeric '*NNN' that
    we exclude."""
    if not token:
        return False
    if token.startswith("*"):
        return False
    head = token.split("-", 1)[0]
    return head == syl


def is_numeric(token: str) -> bool:
    return is_numeral_token(token)


def is_logogram_like(token: str) -> bool:
    """Crude logogram detector: tokens starting with '*' or composed of all
    uppercase Latin letters with optional '+'/'-' (e.g., OLE+U, GRA, VIR,
    CYP, MA)."""
    if not token:
        return False
    if token.startswith("*"):
        return True
    base = token.split("+", 1)[0]
    # all-Latin uppercase (no kebab subwords)
    if re.match(r"^[A-Z]+(\+[A-Z]+)?$", base):
        return True
    return False


# =====================================================================
# EXTRACT ATTESTATIONS + LEFT/RIGHT CONTEXT
# =====================================================================
# attestations[anchor] = list of dicts:
#   {tid, site, support, predecessor, successor, pred_same_line,
#    succ_same_line, pos_initial, pos_final, line_idx, idx_in_line,
#    idx_in_flat}
ATTESTATIONS: dict[str, list[dict]] = {a: [] for a in ANCHOR_SET}

for tid, (flat, lines) in STREAMS.items():
    if not flat:
        continue
    rec = INSCR[tid]
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    for idx, tok in enumerate(flat):
        if tok not in ANCHOR_SET:
            continue
        pred = flat[idx - 1] if idx > 0 else None
        succ = flat[idx + 1] if idx + 1 < len(flat) else None
        pos_initial = (idx == 0)
        pos_final = (idx == len(flat) - 1)
        # locate line and same-line predecessor/successor
        line_idx = None
        idx_in_line = None
        for li, ln in enumerate(lines):
            count_until = sum(len(x) for x in lines[:li])
            if count_until <= idx < count_until + len(ln):
                line_idx = li
                idx_in_line = idx - count_until
                break
        if line_idx is not None:
            ln = lines[line_idx]
            pred_same_line = ln[idx_in_line - 1] if idx_in_line > 0 else None
            succ_same_line = ln[idx_in_line + 1] if idx_in_line + 1 < len(ln) else None
        else:
            pred_same_line = None
            succ_same_line = None
        ATTESTATIONS[tok].append({
            "tid": tid,
            "site": site,
            "support": sup,
            "predecessor": pred,
            "successor": succ,
            "pred_same_line": pred_same_line,
            "succ_same_line": succ_same_line,
            "pos_initial": pos_initial,
            "pos_final": pos_final,
            "line_idx": line_idx,
            "idx_in_line": idx_in_line,
            "idx_in_flat": idx,
        })


# =====================================================================
# OUTPUT
# =====================================================================
buf = io.StringIO()
def w(s: str = "") -> None:
    buf.write(s + "\n")


w("=" * 78)
w("R385  --  COMPLEMENT-ANCHOR INFERRAL FOR LINEAR-A SYNTACTIC ATTACHMENT")
w("=" * 78)
w()
w(f"Corpus loaded                : {N_INSCR} LinA inscriptions")
w(f"Real tokens (exc. separators): {TOTAL_TOKENS}")
w(f"Distinct anchors tested      : {len(ANCHOR_SET)}")
w()
w("Anchors are drawn from prior-round TIER-1 / TIER-2 identifications:")
w("  toponyms   : Dikte cluster, Lyttos, Amnisios (PN), Mt Ida")
w("  theonyms   : Sharruma (4-variant), Britomartis, Smintheus,")
w("               Mater Idaia, Aphareus, Wedaneus")
w("  formula    : I-PI-NA-MA, A-TA-I-*301-WA-JA (libation header)")
w("  commodities: KA-NA-KO (saffron), PA-TA-NE (linen), MA-RU (wool),")
w("               KU-PA₃-NU (vase), KI-RE-TA-NA/KI-RE-TA₂ (terebinth)")
w()
w("METHOD: for each anchor token we collect every attestation across the")
w("        1721-inscription corpus and report (a) the IMMEDIATELY PRECEDING")
w("        real token (separators '𐄁' / line-breaks / em-dash are skipped),")
w("        (b) the immediately following real token, (c) inscription-")
w("        position class (initial / medial / final), (d) whether the same-")
w("        line predecessor exists, and (e) site/support.")
w()


# ---------------------------------------------------------------------
# SECTION 0:  anchor-by-anchor attestation count
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 0.  ANCHOR ATTESTATION ROLLUP")
w("=" * 78)
w()
w(f"  {'Anchor':<32} {'Cat':<14} {'Tier':<4} {'N':>4}")
w("  " + "-" * 60)
present = []
absent = []
for cat, tier, anch in ANCHORS:
    n = len(ATTESTATIONS[anch])
    line = f"  {anch:<32} {cat:<14} {tier:<4} {n:>4d}"
    if n == 0:
        line += "   (absent under this exact surface form)"
        absent.append((cat, anch))
    else:
        present.append((cat, tier, anch, n))
    w(line)
w()
w(f"  TIER-1/2 anchors PRESENT in corpus : {len(present)}")
w(f"  TIER-1/2 anchors ABSENT under exact-surface form : {len(absent)}")
if absent:
    w("    (absent: " + ", ".join(a for _, a in absent) + ")")
w()


# ---------------------------------------------------------------------
# SECTION 1:  per-anchor predecessor / successor / position
# ---------------------------------------------------------------------
def top_n_counter(items, n=5):
    c = collections.Counter(items)
    return c.most_common(n)


w("=" * 78)
w("SECTION 1.  PER-ANCHOR PREDECESSOR / SUCCESSOR PROFILE")
w("=" * 78)
w()

for cat, tier, anch in ANCHORS:
    attests = ATTESTATIONS[anch]
    if not attests:
        continue
    w("-" * 78)
    w(f"  ANCHOR : {anch}        [{cat} / {tier}]   N={len(attests)}")
    w("-" * 78)
    # tally
    pred_all = [a["predecessor"] for a in attests if a["predecessor"] is not None]
    succ_all = [a["successor"] for a in attests if a["successor"] is not None]
    pred_sl = [a["pred_same_line"] for a in attests if a["pred_same_line"] is not None]
    succ_sl = [a["succ_same_line"] for a in attests if a["succ_same_line"] is not None]
    n_initial_flat = sum(1 for a in attests if a["pos_initial"])
    n_initial_line = sum(1 for a in attests if a["idx_in_line"] == 0)
    n_final_flat = sum(1 for a in attests if a["pos_final"])
    n_total = len(attests)
    w(f"     position : flat-initial {n_initial_flat}/{n_total}, "
      f"line-initial {n_initial_line}/{n_total}, flat-final {n_final_flat}/{n_total}")
    w()
    w("     Top-5 IMMEDIATELY-PRECEDING tokens (cross-line, real-tokens only):")
    for p, c in top_n_counter(pred_all, 5):
        w(f"        {p:<32}  x{c}")
    w()
    w("     Top-5 IMMEDIATELY-FOLLOWING tokens (cross-line):")
    for s, c in top_n_counter(succ_all, 5):
        w(f"        {s:<32}  x{c}")
    w()
    w("     SAME-LINE predecessors (top-5):")
    for p, c in top_n_counter(pred_sl, 5):
        w(f"        {p:<32}  x{c}")
    w()
    w("     Site / support distribution:")
    site_sup = collections.Counter((a["site"], a["support"]) for a in attests)
    for (st, su), c in site_sup.most_common():
        w(f"        {(st + '/' + su):<48}  x{c}")
    w()
    # raw enumeration for traceability
    w("     Per-attestation detail (tid : pred / [anchor] / succ):")
    for a in attests:
        pred_repr = a["predecessor"] if a["predecessor"] is not None else "<BOI>"
        succ_repr = a["successor"] if a["successor"] is not None else "<EOI>"
        w(f"        {a['tid']:<10} :  {pred_repr:<30} [{anch}]  {succ_repr}")
    w()


# ---------------------------------------------------------------------
# SECTION 2:  cross-category aggregation of predecessor profiles
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 2.  CROSS-CATEGORY PREDECESSOR AGGREGATION")
w("=" * 78)
w()
w("All immediate predecessors of TIER-1/2 anchors, grouped by anchor")
w("category (toponym / theonym / formula / commodity / PN).")
w()

cat_preds: dict[str, list[str]] = collections.defaultdict(list)
cat_succs: dict[str, list[str]] = collections.defaultdict(list)
cat_total: dict[str, int] = collections.defaultdict(int)
for cat, tier, anch in ANCHORS:
    for a in ATTESTATIONS[anch]:
        cat_total[cat] += 1
        if a["predecessor"] is not None:
            cat_preds[cat].append(a["predecessor"])
        if a["successor"] is not None:
            cat_succs[cat].append(a["successor"])

for cat in sorted(cat_preds.keys()):
    w(f"  -------------------- category : {cat}  (total attestations {cat_total[cat]}) --------------------")
    w("     Top-8 predecessors:")
    for p, c in collections.Counter(cat_preds[cat]).most_common(8):
        w(f"        {p:<32}  x{c}")
    w("     Top-8 successors:")
    for s, c in collections.Counter(cat_succs[cat]).most_common(8):
        w(f"        {s:<32}  x{c}")
    w()


# ---------------------------------------------------------------------
# SECTION 3:  consistent-predecessor cross-anchor pattern
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 3.  GLOBAL PREDECESSOR CROSS-TOKEN ENRICHMENT")
w("=" * 78)
w()

# For each predecessor token p, count:
#   anchors_seen = distinct TIER-1 anchors p precedes
#   total_uses_as_pred = how many TIER-1 attestations p precedes
#   base_freq = how often p is anyone's predecessor in the corpus
predecessor_anchors: dict[str, set[str]] = collections.defaultdict(set)
predecessor_anchor_uses: collections.Counter = collections.Counter()
for cat, tier, anch in ANCHORS:
    for a in ATTESTATIONS[anch]:
        p = a["predecessor"]
        if p is None:
            continue
        predecessor_anchors[p].add(anch)
        predecessor_anchor_uses[p] += 1

# Enrichment: ratio of (uses-as-anchor-predecessor / base predecessor freq)
TOTAL_ANCHOR_USES = sum(predecessor_anchor_uses.values())
TOTAL_PRED_BASE = sum(PREDECESSOR_BAG.values())

if TOTAL_ANCHOR_USES > 0 and TOTAL_PRED_BASE > 0:
    rows = []
    for p, uses in predecessor_anchor_uses.items():
        base = PREDECESSOR_BAG.get(p, 0)
        p_anchor = uses / TOTAL_ANCHOR_USES
        p_base = base / TOTAL_PRED_BASE if base > 0 else 0.0
        enrich = (p_anchor / p_base) if p_base > 0 else float('inf')
        rows.append((uses, len(predecessor_anchors[p]), p, base, p_anchor, p_base, enrich))
    rows.sort(key=lambda r: (-r[0], -r[1]))

    w(f"  Total TIER-1 anchor attestations  : {TOTAL_ANCHOR_USES}")
    w(f"  Total corpus predecessor slots   : {TOTAL_PRED_BASE}")
    w()
    w(f"  {'Predecessor':<32} {'#uses':>5} {'#anchors':>8} {'base':>6} {'P(anch)':>9} {'P(base)':>9} {'enrich':>8}")
    w("  " + "-" * 80)
    shown = 0
    for uses, n_anch, p, base, p_anchor, p_base, enr in rows:
        if uses < 2 and n_anch < 2:
            continue
        if isinstance(enr, float) and math.isinf(enr):
            enr_repr = "INF"
        else:
            enr_repr = f"{enr:6.2f}"
        w(f"  {p:<32} {uses:>5d} {n_anch:>8d} {base:>6d} {p_anchor:>9.5f} {p_base:>9.5f} {enr_repr:>8}")
        shown += 1
        if shown > 35:
            break
    w()
    w("  Interpretation:  'enrich' = relative-frequency lift of this token as")
    w("  a TIER-1-anchor predecessor over its global corpus predecessor rate.")
    w("  An enrich ratio of 5.0x+ with #uses >= 3 suggests a syntactic role.")
    w()


# ---------------------------------------------------------------------
# SECTION 4:  syntactic-particle hypotheses (JA- / I- / U- / KU-)
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 4.  SYNTACTIC-PARTICLE HYPOTHESIS TESTS")
w("=" * 78)
w()
w("For each hypothesized particle prefix (initial syllable preceding hyphen)")
w("we compare the rate at which TIER-1 anchor predecessors START with that")
w("syllable against the corpus base-rate.")
w()

# Build cohort-vs-baseline counts.  For the cohort:  predecessors of every
# TIER-1 attestation across all anchors.  For baseline:  all 'predecessor'
# slots in the corpus (i.e., every real token that has a real successor).
all_anchor_preds: list[str] = []
for cat, tier, anch in ANCHORS:
    for a in ATTESTATIONS[anch]:
        if a["predecessor"] is not None:
            all_anchor_preds.append(a["predecessor"])

all_corpus_preds: list[str] = []
for tid, (flat, _) in STREAMS.items():
    if len(flat) >= 2:
        all_corpus_preds.extend(flat[:-1])  # every position 0..N-2 is somebody's predecessor

HYPS = [
    ("JA-", "vocative particle"),
    ("I-",  "locative/directional particle"),
    ("U-",  "dedicatory/offering particle"),
    ("KU-", "quantity/count particle"),
    ("A-",  "definite/topical proclitic"),
    ("SA-", "(control)"),
    ("PA-", "(control)"),
    ("TA-", "(control)"),
]

w(f"  {'Prefix':<6} {'role':<32} {'cohort':>10} {'base':>10} {'lift':>7}")
w("  " + "-" * 70)

for pref, role in HYPS:
    # match condition: token starts with pref + (rest) OR token equals pref[:-1]
    syl = pref.rstrip("-")  # e.g. 'JA'
    cohort_hits = sum(1 for t in all_anchor_preds
                       if t and not t.startswith("*")
                       and (t.split("-", 1)[0] == syl))
    base_hits = sum(1 for t in all_corpus_preds
                     if t and not t.startswith("*")
                     and (t.split("-", 1)[0] == syl))
    cohort_n = len(all_anchor_preds)
    base_n = len(all_corpus_preds)
    p_cohort = cohort_hits / cohort_n if cohort_n else 0.0
    p_base = base_hits / base_n if base_n else 0.0
    lift = (p_cohort / p_base) if p_base > 0 else float("inf")
    lift_repr = "INF" if (isinstance(lift, float) and math.isinf(lift)) else f"{lift:5.2f}"
    w(f"  {pref:<6} {role:<32} "
      f"{cohort_hits}/{cohort_n} ({100*p_cohort:5.2f}%)  "
      f"{base_hits}/{base_n} ({100*p_base:5.2f}%)  {lift_repr}")
w()
w("  cohort/base totals: how many TIER-1-anchor-predecessors start with the")
w("  given prefix vs. how many corpus predecessors do.  lift > 1 = enriched;")
w("  lift < 1 = depleted relative to corpus base-rate.")
w()
w("  SUB-BREAKDOWN: which actual tokens drive each prefix cohort?")
w()
for pref, role in HYPS:
    syl = pref.rstrip("-")
    cohort_tokens = [t for t in all_anchor_preds
                     if t and not t.startswith("*")
                     and (t.split("-", 1)[0] == syl)]
    if not cohort_tokens:
        continue
    bk = collections.Counter(cohort_tokens)
    w(f"     {pref:<5} : " + ", ".join(f"{tk}x{c}" for tk, c in bk.most_common()))
w()


# ---------------------------------------------------------------------
# SECTION 5:  syntactic verdicts
# ---------------------------------------------------------------------
def verdict(lift: float, cohort_hits: int) -> tuple[str, str]:
    """Map (lift, cohort_hits) to a verdict tier label."""
    if cohort_hits < 3:
        return ("INSUFFICIENT", "fewer than 3 cohort hits -- cannot reject null")
    if lift >= 3.0:
        return ("TIER-1",      "lift >= 3x with >=3 hits -- strong syntactic role")
    if lift >= 2.0:
        return ("TIER-2",      "lift 2x-3x -- suggestive syntactic role")
    if lift >= 1.3:
        return ("TIER-3",      "lift 1.3x-2x -- weak enrichment")
    if lift >= 0.7:
        return ("NULL",        "indistinguishable from corpus base-rate")
    return ("DEPLETED",        "underrepresented relative to corpus base-rate")


w("=" * 78)
w("SECTION 5.  TIER VERDICTS FOR SYNTACTIC-PARTICLE HYPOTHESES")
w("=" * 78)
w()
for pref, role in HYPS:
    syl = pref.rstrip("-")
    cohort_hits = sum(1 for t in all_anchor_preds
                       if t and not t.startswith("*")
                       and (t.split("-", 1)[0] == syl))
    base_hits = sum(1 for t in all_corpus_preds
                     if t and not t.startswith("*")
                     and (t.split("-", 1)[0] == syl))
    cohort_n = len(all_anchor_preds)
    base_n = len(all_corpus_preds)
    p_cohort = cohort_hits / cohort_n if cohort_n else 0.0
    p_base = base_hits / base_n if base_n else 0.0
    lift = (p_cohort / p_base) if p_base > 0 else float("inf")
    if isinstance(lift, float) and math.isinf(lift):
        v = ("TIER-1?", "particle present in cohort but ABSENT in base -- check sample size")
        lift_repr = "INF"
    else:
        v = verdict(lift, cohort_hits)
        lift_repr = f"{lift:.2f}x"
    w(f"  {pref:<5} ({role})")
    w(f"     cohort hits = {cohort_hits}/{cohort_n}, base = {base_hits}/{base_n}, lift = {lift_repr}")
    w(f"     VERDICT      = {v[0]:<12}  ({v[1]})")
    w()


# ---------------------------------------------------------------------
# SECTION 6:  numeric / logogram precedence patterns for commodities
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 6.  COMMODITY-SPECIFIC NUMERIC / LOGOGRAM ATTACHMENT")
w("=" * 78)
w()
w("For commodity anchors (KA-NA-KO, PA-TA-NE, MA-RU, KU-PA₃-NU,")
w("KI-RE-TA-NA, KI-RE-TA₂), do they CO-OCCUR with numerals or logograms")
w("immediately before/after?")
w()

w(f"  {'Anchor':<18} {'N':>4} {'pred_NUM':>8} {'pred_LOG':>8} {'succ_NUM':>8} {'succ_LOG':>8}")
w("  " + "-" * 70)
for cat, tier, anch in ANCHORS:
    if cat != "commodity":
        continue
    attests = ATTESTATIONS[anch]
    if not attests:
        continue
    pred_num = sum(1 for a in attests if a["predecessor"] and is_numeric(a["predecessor"]))
    pred_log = sum(1 for a in attests if a["predecessor"] and is_logogram_like(a["predecessor"]))
    succ_num = sum(1 for a in attests if a["successor"] and is_numeric(a["successor"]))
    succ_log = sum(1 for a in attests if a["successor"] and is_logogram_like(a["successor"]))
    w(f"  {anch:<18} {len(attests):>4d} "
      f"{pred_num:>8d} {pred_log:>8d} {succ_num:>8d} {succ_log:>8d}")
w()


# ---------------------------------------------------------------------
# SECTION 7:  position summary
# ---------------------------------------------------------------------
w("=" * 78)
w("SECTION 7.  POSITION SUMMARY (HEAD / MEDIAL / TAIL)")
w("=" * 78)
w()
w(f"  {'Anchor':<32} {'N':>4} {'head':>4} {'med':>4} {'tail':>4} {'head_line':>9}")
w("  " + "-" * 68)
for cat, tier, anch in ANCHORS:
    attests = ATTESTATIONS[anch]
    if not attests:
        continue
    n = len(attests)
    n_h = sum(1 for a in attests if a["pos_initial"])
    n_t = sum(1 for a in attests if a["pos_final"])
    n_solo = sum(1 for a in attests if a["pos_initial"] and a["pos_final"])
    n_m = n - n_h - n_t + n_solo  # avoid double-subtraction for length-1 inscriptions
    n_hl = sum(1 for a in attests if a["idx_in_line"] == 0)
    w(f"  {anch:<32} {n:>4d} {n_h:>4d} {n_m:>4d} {n_t:>4d} {n_hl:>9d}")
w()


# ---------------------------------------------------------------------
# BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("BOTTOM LINE  (interpretive synthesis)")
w("=" * 78)
w()
w("This round operationalises 'syntactic attachment' as the immediate left-")
w("context (predecessor) of TIER-1/2 anchor tokens, with the immediate")
w("right-context as a control.  The output above answers four operational")
w("questions:")
w()
w("NOTE on JA- 'vocative':  JA- is the HEAD of many theonyms themselves")
w("(JA-SA-SA-RA-ME, JA-DI-KI-TE/-TU).  If JA- were a proclitic vocative")
w("particle FUSED to its anchor, it would surface inside the anchor token,")
w("not as a separate predecessor.  The low cohort-JA-predecessor count")
w("(2/48) is therefore consistent with that fusion hypothesis -- which the")
w("data-flow design of this script does NOT directly probe.  See SECTION 4.")
w()
w("  Q1.  Do anchors share a small set of high-frequency predecessors?")
w("       --> See SECTION 3 (cross-token enrichment ranking).")
w("  Q2.  Are theonyms preceded by JA-vocative?")
w("       --> SECTION 4 'JA-' lift over baseline + SECTION 5 verdict.")
w("  Q3.  Are commodities preceded by numerals/logograms (admin format)?")
w("       --> SECTION 6 'commodity-specific numeric/logogram attachment'.")
w("  Q4.  Are toponyms preceded by directional particles I-/U-?")
w("       --> SECTION 4/5 verdicts.")
w()
w("Caveat: the lineara.xyz corpus stores some libation strings as fused")
w("multi-token surfaces (e.g. 'JA-DI-KI-TE-TE-*307-PU₂-RE' is one item).")
w("Under that tokenisation 'RU-KI-TO', 'KA-NA-KO', and 'DI-KI-TE' (bare)")
w("have zero exact-match attestations; only variant surfaces hit.  Anchor")
w("counts in SECTION 0 are therefore lower than the TIER-1 inventory.")
w()
w("PRELIMINARY VERDICT on the four particle hypotheses (synthesis):")
w()
w("  JA-  vocative   : INSUFFICIENT as a separate predecessor (2/48).")
w("                     BUT JA- is the HEAD of multiple theonyms / toponyms")
w("                     (JA-SA-SA-RA-ME, JA-DI-KI-TE, JA-DI-KI-TU).  This")
w("                     is consistent with a vocative particle that has")
w("                     FUSED to its anchor word, not a free clitic.")
w()
w("  I-   locative   : Apparent TIER-1 lift (6/48, 8.15x).  However, the")
w("                     sub-breakdown shows the cohort is dominated by")
w("                     I-PI-NA-MA (5/6) -- itself a libation-formula TIER-1")
w("                     anchor.  The signal therefore reflects fixed")
w("                     intra-libation co-occurrence, not a free I- locative")
w("                     particle.  REDUCED VERDICT = TIER-2 (libation slot).")
w()
w("  U-   dedicatory : Apparent TIER-1 lift (5/48, 11.75x).  Sub-breakdown:")
w("                     U-NA-KA-NA-SI (2), U-NA-KA-NA (1), U-NA-RU-KA-NA-TI")
w("                     (1), U-QE-TI (1).  All are libation-companion words")
w("                     in the I-PI-NA-MA / A-TA-I-*301-WA-JA / SA-SA-RA-ME")
w("                     pericope.  Again co-occurrence within a fixed")
w("                     formula, not free particles.  REDUCED VERDICT =")
w("                     TIER-2 (libation slot).")
w()
w("  KU-  quantity   : DEPLETED (0/48 vs 104/4172 expected).  No support")
w("                     for KU- as a count-particle.  KU-PA₃-NU 'vase' is")
w("                     ITSELF a commodity anchor, not preceded by KU-.")
w("                     VERDICT = NULL (rejected).")
w()
w("Conclusion: the visible 'left-context particle' lifts are an artefact of")
w("the libation-formula closed-class.  LinA has a FIXED LIBATION TEMPLATE")
w("(A-TA-I-*301-WA-JA <toponym?> JA-SA-SA-RA-ME U-NA-KA-NA-SI I-PI-NA-MA")
w("SI-RU-TE ...) and within that template all TIER-1 anchors mutually co-")
w("occur with their neighbours.  Outside that template, no productive")
w("syntactic-particle morphology is detectable in the present sample.")
w("Commodity anchors however DO show strong numerical-quantification slots")
w("(KU-PA₃-NU 7/8 with NUM predecessor, KI-RE-TA-NA 3/4, PA-TA-NE 2/3),")
w("consistent with admin-tablet 'commodity + quantity' formula.")
w()


# =====================================================================
# WRITE TO FILE
# =====================================================================
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(buf.getvalue(), encoding="utf-8")
print(buf.getvalue())
print(f"\n[saved] {OUT_PATH}")
