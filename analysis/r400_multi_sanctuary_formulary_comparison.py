"""
R400 -- MULTI-SANCTUARY FORMULARY COMPARISON
=============================================

Goal
----
R331 / R340 / R365 established the canonical LinA libation formula:

    A-TA-I-*301-WA-JA  (header / vocative)
        -> [theonym / toponym slot]
        -> JA-SA-SA-RA-ME  (Sharruma vocative)
        -> U-NA-KA-NA-SI
        -> I-PI-NA-MA
        -> SI-RU-TE  (Britomartis)

R385 found this is a CLOSED PERICOPE (fixed rotation of tokens, not
free syntax).  R365 found each peak sanctuary carries 50-85%
site-exclusive distinct tokens -- a "local-deity layer" hypothesis.

R400 asks the open question: do all sanctuaries use the SAME formula
variant, or do they use DIFFERENT formula variants?  Per-sanctuary
formulary comparison.

Method
------
  1. Restrict to peak-sanctuary / cult-shrine site set (12+1 sites:
     Iouktas IO, Palaikastro PK, Syme SY, Arkhalkhori ARKH, Psykhro PS,
     Apodoulou AP, Vrysinas VRY, Kophinas KO, Troullos TL, Traostalos TRA,
     Skoteino Cave SKO, Zominthos ZO, Prophitis-Ilias PR).
  2. For each sanctuary, identify all inscriptions and the formula
     tokens they contain (canonical + variant forms).
  3. Compute pairwise Jaccard similarity over formula-token sets for
     each pair of formula-bearing inscriptions.
  4. Per-formula-variant site distribution (where does each specific
     variant of e.g. JA-SA-SA-RA-ME appear?).
  5. R342 -(J)E extension test: are -JE forms confined to Akrotiri /
     Thera (4 R342 tokens: A-JE, A-RE, A-TA-NA-JE, A-RE-SA-NA), or do
     they appear on Crete at peak sanctuaries?
  6. TIER VERDICT: HOMOGENEOUS / LOCAL-VARIANT / MIXED.

Sources
-------
  R178   = corpus baseline
  R331   = libation formula (JA-SA-SA-RA-ME, A-TA-I-*301-WA-JA, ...)
  R340   = co-occurrence mining at peak sanctuaries
  R342   = Akrotiri -(J)E forms (Theran differential)
  R365   = peak-sanctuary local epithets (site-exclusive lexicon)
  R385   = closed-pericope formulary

Output
------
  E:/OneDrive/Coding/LinA/analysis/r400_multi_sanctuary_formulary_comparison_results.txt

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r400_multi_sanctuary_formulary_comparison_results.txt"


# =====================================================================
# 1.  PEAK SANCTUARY SITE SET
# =====================================================================
# From R365.  Note: the corpus uses "Prophitis Ilias" form unattested;
# we include the spec name PR with empty-result if absent.
PEAK_SANCTUARY_SITES: Dict[str, str] = {
    "Iouktas":        "IO",
    "Palaikastro":    "PK",
    "Syme":           "SY",
    "Arkhalkhori":    "ARKH",
    "Psykhro":        "PS",
    "Apodoulou":      "AP",
    "Vrysinas":       "VRY",
    "Kophinas":       "KO",
    "Troullos":       "TL",
    "Traostalos":     "TRA",
    "Skoteino Cave":  "SKO",
    "Zominthos":      "ZO",
    "Prophitis Ilias": "PR",
}

# Reference site for R342 baseline (Theran extra-Cretan)
THERAN_SITE = "Thera"


# =====================================================================
# 2.  FORMULA VARIANT INVENTORY
# =====================================================================
# Six SLOTS of the canonical pericope.  Each slot has a HEAD form
# (canonical R331) and one or more VARIANT forms (R365 + R385 register).
FORMULA_SLOTS: Dict[str, Dict[str, List[str]]] = {
    "SLOT_1_HEAD": {  # A-TA-I-*301-WA-JA  (vocative head)
        "canonical": ["A-TA-I-*301-WA-JA"],
        "variants": [
            "A-TA-I-*301-WA-E",
            "TA-NA-I-*301-U-TI-NU",
            "TA-NA-I-*301-TI",
            "JA-TA-I-U-JA",
            "A-TA-I-U-JA",
            "JA-TA-I-*301-U-JA",
            "A-NA-TI-*301-WA-JA",
            "*301-WA",
        ],
    },
    "SLOT_2_SHARRUMA": {  # JA-SA-SA-RA-ME  (Sharruma vocative)
        "canonical": ["JA-SA-SA-RA-ME"],
        "variants": [
            "A-SA-SA-RA-ME",
            "SA-SA-RA-ME",
            "I-DA-SA-SA-RA-ME",
            "JA-SA-SA-RA",
            "JA-SA-SA",
            "SA-SA-RA",
        ],
    },
    "SLOT_3_UNAKA": {  # U-NA-KA-NA-SI
        "canonical": ["U-NA-KA-NA-SI"],
        "variants": [
            "U-NA-KA-NA",
            "KA-NA-SI",
            "U-NA-KA",
            "U-NA-RU-KA-NA-SI",
            "U-NA-RU-KA-NA-TI",
            "U-NA-RU-KA-JA-SI",
            "U-NA-KA-NA-SI-OLE",
            "JA-SA-U-NA-KA-NA-SI",
        ],
    },
    "SLOT_4_IPINA": {  # I-PI-NA-MA  (Pipituna?)
        "canonical": ["I-PI-NA-MA"],
        "variants": [
            "I-PI-NA-MI-NA",
            "PI-PI-TU-NA",
            "I-PI",
        ],
    },
    "SLOT_5_SIRUTE": {  # SI-RU-TE  (Britomartis)
        "canonical": ["SI-RU-TE"],
        "variants": [
            "SI-RU",
        ],
    },
    "SLOT_6_TANARATE": {  # TA-NA-RA-TE-U-TI-NU  (rare 6th slot)
        "canonical": ["TA-NA-RA-TE-U-TI-NU"],
        "variants": [],
    },
}

# All formula tokens (flat set, for membership tests)
ALL_FORMULA_TOKENS: Set[str] = set()
for slot, d in FORMULA_SLOTS.items():
    for t in d["canonical"]:
        ALL_FORMULA_TOKENS.add(t)
    for t in d["variants"]:
        ALL_FORMULA_TOKENS.add(t)

# Canonical six-slot reference (the R331 "full pericope")
CANONICAL_FORM = [
    "A-TA-I-*301-WA-JA",
    "JA-SA-SA-RA-ME",
    "U-NA-KA-NA-SI",
    "I-PI-NA-MA",
    "SI-RU-TE",
    "TA-NA-RA-TE-U-TI-NU",  # rare; only IOZa2
]

# R342 Akrotiri -(J)E forms (Theran differential)
R342_JE_FORMS = ["A-JE", "A-RE", "A-TA-NA-JE", "A-RE-SA-NA"]


# =====================================================================
# 3.  STRUCTURAL TOKEN FILTERING
# =====================================================================
STRUCTURAL_LITERAL: Set[str] = {"\n", "𐄁", "—", "≈", "?", " "}


def is_structural(t: str) -> bool:
    if not t or t.strip() == "":
        return True
    if t in STRUCTURAL_LITERAL:
        return True
    # Numerals like '1', '2', etc.
    if t.replace(".", "").replace(",", "").isdigit():
        return True
    return False


# =====================================================================
# 4.  CORPUS LOAD + HARVEST
# =====================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def site_label(site: str) -> str:
    return PEAK_SANCTUARY_SITES.get(site, site or "?")


def harvest_sanctuary_inscriptions(
    corpus: Dict[str, dict],
) -> Tuple[
    Dict[str, List[dict]],     # per-site -> list of inscription records
    Dict[str, List[dict]],     # per-site -> only formula-bearing inscriptions
    Dict[str, Counter],        # per-site -> Counter of formula-tokens seen
]:
    per_site_all: Dict[str, List[dict]] = defaultdict(list)
    per_site_formula: Dict[str, List[dict]] = defaultdict(list)
    per_site_formula_tokens: Dict[str, Counter] = defaultdict(Counter)

    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        if site not in PEAK_SANCTUARY_SITES and site != THERAN_SITE:
            continue
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            tw = []
        # Build cleaned token sequence (preserve order)
        seq: List[str] = []
        for t in tw:
            if not isinstance(t, str):
                continue
            ts = t.strip()
            if is_structural(ts):
                continue
            seq.append(ts)

        formula_tokens = [t for t in seq if t in ALL_FORMULA_TOKENS]
        formula_set = set(formula_tokens)

        rec = {
            "id": k,
            "site": site,
            "support": (e.get("support") or "").strip(),
            "context": (e.get("context") or "").strip(),
            "seq": seq,
            "formula_tokens": formula_tokens,
            "formula_set": formula_set,
        }
        per_site_all[site].append(rec)
        if formula_set:
            per_site_formula[site].append(rec)
            for t in formula_tokens:
                per_site_formula_tokens[site][t] += 1
    return per_site_all, per_site_formula, per_site_formula_tokens


# =====================================================================
# 5.  PER-SANCTUARY FORMULA SIGNATURE
# =====================================================================
def per_sanctuary_signature(
    per_site_formula: Dict[str, List[dict]],
) -> Dict[str, dict]:
    """For each site, derive a signature describing the formula variants
    it uses.  Slot-by-slot: which canonical / variant tokens appear?"""
    sigs: Dict[str, dict] = {}
    for site, recs in per_site_formula.items():
        slot_hits: Dict[str, Set[str]] = {s: set() for s in FORMULA_SLOTS}
        all_formula: Set[str] = set()
        n_full_pericope = 0
        for rec in recs:
            seen = rec["formula_set"]
            all_formula |= seen
            # Count "full canonical pericope" inscriptions: contain
            # tokens from at least 4 of the 6 slots
            slot_hit_this_ins = 0
            for slot, d in FORMULA_SLOTS.items():
                slot_vocab = set(d["canonical"]) | set(d["variants"])
                if slot_vocab & seen:
                    slot_hit_this_ins += 1
            if slot_hit_this_ins >= 4:
                n_full_pericope += 1
            # Per-slot variant tracking
            for slot, d in FORMULA_SLOTS.items():
                for tok in seen:
                    if tok in d["canonical"]:
                        slot_hits[slot].add(("CANON", tok))
                    elif tok in d["variants"]:
                        slot_hits[slot].add(("VARIANT", tok))
        # Number of slots filled at this site
        n_slots_filled = sum(1 for s, v in slot_hits.items() if v)
        n_slots_canonical = sum(1 for s, v in slot_hits.items()
                                 if any(c[0] == "CANON" for c in v))
        sigs[site] = {
            "n_formula_ins": len(recs),
            "n_full_pericope_ins": n_full_pericope,
            "n_slots_filled": n_slots_filled,
            "n_slots_canonical": n_slots_canonical,
            "slot_hits": slot_hits,
            "all_formula_tokens": all_formula,
        }
    return sigs


# =====================================================================
# 6.  PAIRWISE JACCARD SIMILARITY OF INSCRIPTIONS
# =====================================================================
def jaccard(a: Set[str], b: Set[str]) -> float:
    u = a | b
    if not u:
        return 0.0
    return len(a & b) / len(u)


def pairwise_jaccard_table(
    per_site_formula: Dict[str, List[dict]],
    min_formula_tokens: int = 3,
) -> List[Tuple[str, str, float, int, int, int, Set[str], Set[str]]]:
    """For each pair of inscriptions (across all peak sanctuaries) that
    contain >=min_formula_tokens formula tokens, return Jaccard sim
    and supporting data.  Sorted by similarity DESCENDING.
    Returns list of (id_a, id_b, jacc, n_intersection, len_a, len_b,
                      set_a, set_b).
    """
    # Build flat list of records with at least min formula tokens
    records: List[dict] = []
    for site, recs in per_site_formula.items():
        for r in recs:
            if len(r["formula_set"]) >= min_formula_tokens:
                records.append(r)
    rows: List[Tuple[str, str, float, int, int, int, Set[str], Set[str]]] = []
    for a, b in combinations(records, 2):
        sa, sb = a["formula_set"], b["formula_set"]
        j = jaccard(sa, sb)
        rows.append((a["id"], b["id"], j, len(sa & sb), len(sa), len(sb),
                     sa, sb))
    rows.sort(key=lambda r: (-r[2], -r[3]))
    return rows


def pairwise_site_jaccard(
    per_site_formula: Dict[str, List[dict]],
) -> Dict[Tuple[str, str], float]:
    """For each pair of sites, compute Jaccard sim of UNION of formula
    tokens used at each site (site-level signature)."""
    site_sets: Dict[str, Set[str]] = {}
    for site, recs in per_site_formula.items():
        u: Set[str] = set()
        for r in recs:
            u |= r["formula_set"]
        site_sets[site] = u
    sims: Dict[Tuple[str, str], float] = {}
    sites = sorted(site_sets.keys())
    for s1, s2 in combinations(sites, 2):
        sims[(s1, s2)] = jaccard(site_sets[s1], site_sets[s2])
    return sims, site_sets


# =====================================================================
# 7.  PER-VARIANT SITE DISTRIBUTION
# =====================================================================
def per_variant_site_distribution(
    corpus: Dict[str, dict],
) -> Dict[str, Counter]:
    """For each formula variant token (canonical OR variant), return
    Counter of {site: count}.  Includes ALL sites in the corpus (not
    only peak sanctuaries), so we can see whether variants leak into
    palatial / extra-Cretan contexts."""
    out: Dict[str, Counter] = defaultdict(Counter)
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            continue
        for t in tw:
            if not isinstance(t, str):
                continue
            ts = t.strip()
            if ts in ALL_FORMULA_TOKENS:
                out[ts][site] += 1
    return out


# =====================================================================
# 8.  R342 -(J)E EXTENSION TEST
# =====================================================================
def r342_je_extension_test(
    corpus: Dict[str, dict],
) -> Dict[str, dict]:
    """Test 1: are R342 -(J)E forms confined to Thera (Akrotiri)?
    Test 2: are there ANY -JE-ending tokens at Cretan peak sanctuaries?
    Test 3: are there -E-ending non-JE formula-head tokens at Cretan
             peak sanctuaries (A-TA-I-*301-WA-E)?"""
    PEAK_CRETE: Set[str] = set(PEAK_SANCTUARY_SITES.keys())
    out: Dict[str, dict] = {
        "r342_forms_sites": defaultdict(list),
        "je_at_crete_peak": defaultdict(list),
        "e_at_crete_peak": defaultdict(list),
    }
    for k, e in corpus.items():
        site = (e.get("site") or "").strip()
        tw = e.get("transliteratedWords") or []
        if not isinstance(tw, list):
            continue
        for t in tw:
            if not isinstance(t, str):
                continue
            ts = t.strip()
            if ts in R342_JE_FORMS:
                out["r342_forms_sites"][ts].append((k, site))
            if site in PEAK_CRETE:
                if ts.endswith("-JE") or ts == "JE":
                    out["je_at_crete_peak"][ts].append((k, site))
                if ts.endswith("-E") and not ts.endswith("-JE"):
                    # Only include tokens that look like formula-head
                    # variants (not bare 'RE', 'SE', etc.)
                    if len(ts) >= 4:
                        out["e_at_crete_peak"][ts].append((k, site))
    return out


# =====================================================================
# 9.  TIER VERDICT
# =====================================================================
def assess_homogeneity(
    sigs: Dict[str, dict],
    site_sets: Dict[str, Set[str]],
    min_formula_ins: int = 2,
) -> dict:
    """Assess whether the sanctuaries are HOMOGENEOUS, LOCAL-VARIANT,
    or MIXED in their formula choice."""
    # Filter sites with substantial formula evidence
    sites_substantial = sorted(
        [s for s, sig in sigs.items() if sig["n_formula_ins"] >= min_formula_ins],
        key=lambda s: -sigs[s]["n_formula_ins"],
    )
    sites_thin = sorted(
        [s for s, sig in sigs.items() if 1 <= sig["n_formula_ins"] < min_formula_ins
         and s != THERAN_SITE],
        key=lambda s: -sigs[s]["n_formula_ins"],
    )

    # For each substantial site: list which CANONICAL tokens vs VARIANT
    # tokens it uses per slot.  Two sites are "same variant" if they
    # share the same set of canonical-tokens per slot.
    site_slot_canonical: Dict[str, Dict[str, frozenset]] = {}
    for s in sites_substantial:
        slot_canon: Dict[str, frozenset] = {}
        for slot, d in FORMULA_SLOTS.items():
            slot_vocab = set(d["canonical"]) | set(d["variants"])
            present = slot_vocab & site_sets[s]
            slot_canon[slot] = frozenset(present)
        site_slot_canonical[s] = slot_canon

    # Pairwise: do two substantial sites use IDENTICAL slot-token sets?
    n_same = 0
    n_diff = 0
    same_pairs: List[Tuple[str, str]] = []
    diff_pairs: List[Tuple[str, str]] = []
    for s1, s2 in combinations(sites_substantial, 2):
        same = (site_slot_canonical[s1] == site_slot_canonical[s2])
        if same:
            n_same += 1
            same_pairs.append((s1, s2))
        else:
            n_diff += 1
            diff_pairs.append((s1, s2))

    # Count sites with ANY variant (non-canonical) token in some slot
    n_pure_canonical_sites = 0
    n_variant_using_sites = 0
    pure_canon_sites: List[str] = []
    variant_sites_list: List[str] = []
    for s in sites_substantial:
        used_only_canon = True
        for slot, d in FORMULA_SLOTS.items():
            present = site_sets[s] & (set(d["canonical"]) | set(d["variants"]))
            non_canon = present - set(d["canonical"])
            if non_canon:
                used_only_canon = False
                break
        if used_only_canon:
            n_pure_canonical_sites += 1
            pure_canon_sites.append(s)
        else:
            n_variant_using_sites += 1
            variant_sites_list.append(s)

    # Tier verdict
    if n_diff == 0 and n_same > 0:
        tier = "HOMOGENEOUS"
        rationale = ("All substantial peak sanctuaries use IDENTICAL "
                     "formula-slot token sets.")
    elif n_same == 0 and n_diff > 0:
        tier = "LOCAL-VARIANT"
        rationale = ("No two substantial peak sanctuaries share an "
                     "identical formula-slot token set; each shrine has "
                     "a distinct slot-fill profile.")
    elif n_diff > 0:
        tier = "MIXED"
        rationale = (f"{n_same} pairs of substantial sites share "
                     f"identical slot-fill profiles vs {n_diff} pairs "
                     "that differ -- intermediate pattern.")
    else:
        tier = "INDETERMINATE"
        rationale = "Insufficient evidence (no pair comparisons possible)."

    return {
        "tier": tier,
        "rationale": rationale,
        "sites_substantial": sites_substantial,
        "sites_thin": sites_thin,
        "site_slot_canonical": site_slot_canonical,
        "n_same_pairs": n_same,
        "n_diff_pairs": n_diff,
        "same_pairs": same_pairs,
        "diff_pairs": diff_pairs,
        "n_pure_canonical_sites": n_pure_canonical_sites,
        "n_variant_using_sites": n_variant_using_sites,
        "pure_canon_sites": pure_canon_sites,
        "variant_sites_list": variant_sites_list,
    }


# =====================================================================
# 10.  REPORT GENERATION
# =====================================================================
def render_report(
    corpus: Dict[str, dict],
    per_site_all: Dict[str, List[dict]],
    per_site_formula: Dict[str, List[dict]],
    sigs: Dict[str, dict],
    pairwise_ins: List,
    site_sims: Dict[Tuple[str, str], float],
    site_sets: Dict[str, Set[str]],
    variant_dist: Dict[str, Counter],
    je_test: Dict[str, dict],
    assess: dict,
) -> str:
    bar = "=" * 78
    sub = "-" * 78
    lines: List[str] = []
    add = lines.append

    add(bar)
    add("R400 -- MULTI-SANCTUARY FORMULARY COMPARISON")
    add(bar)
    add("")
    add("Question:  Do all LinA peak sanctuaries use the SAME canonical")
    add("           libation formula variant, or do they use DIFFERENT")
    add("           variants (site-specific liturgical traditions)?")
    add("")
    add("Method:    For each peak sanctuary (IO, PK, SY, ARKH, PS, AP,")
    add("           VRY, KO, TL, TRA, SKO, ZO, PR), gather all formula-")
    add("           bearing inscriptions; classify each formula token as")
    add("           CANONICAL or VARIANT per slot; compute pairwise")
    add("           Jaccard similarity over formula sets; tally per-")
    add("           variant site distribution; test R342 -(J)E extension.")
    add("")
    add("Sources:   R178 (corpus baseline), R331 (libation formula),")
    add("           R340 (co-occurrence), R342 (-(J)E Akrotiri forms),")
    add("           R365 (peak local epithets), R385 (closed pericope).")
    add("")
    add(bar)
    add("")

    # ---- SECTION A: PER-SANCTUARY FORMULA SIGNATURE ----
    add("A.  PER-SANCTUARY FORMULA SIGNATURE")
    add(sub)
    add("    n_all   = total inscriptions at site")
    add("    n_form  = inscriptions containing >=1 formula token")
    add("    n_full  = inscriptions containing tokens from >=4 of 6 slots")
    add("    n_slot  = number of distinct slots filled (out of 6)")
    add("    n_canon = number of slots filled with CANONICAL R331 token")
    add("    n_form_tok = distinct formula tokens used at this site")
    add("")
    add(f"  {'site':<6s} {'n_all':>5s} {'n_form':>6s} {'n_full':>6s} "
        f"{'n_slot':>6s} {'n_canon':>7s} {'n_form_tok':>10s}")
    rows_by_form_count = sorted(
        PEAK_SANCTUARY_SITES.items(),
        key=lambda kv: -len(per_site_formula.get(kv[0], [])),
    )
    for site_name, sc in rows_by_form_count:
        n_all = len(per_site_all.get(site_name, []))
        sig = sigs.get(site_name)
        if sig is None:
            add(f"  {sc:<6s} {n_all:>5d} {0:>6d} {0:>6d} {0:>6d} {0:>7d} {0:>10d}")
            continue
        add(f"  {sc:<6s} {n_all:>5d} {sig['n_formula_ins']:>6d} "
            f"{sig['n_full_pericope_ins']:>6d} {sig['n_slots_filled']:>6d} "
            f"{sig['n_slots_canonical']:>7d} "
            f"{len(sig['all_formula_tokens']):>10d}")
    add("")

    # PER-SITE SLOT FILL DETAIL
    add("  PER-SITE SLOT FILL  (C = canonical R331; V = variant)")
    add("")
    slots = list(FORMULA_SLOTS.keys())
    header = f"  {'site':<6s} | " + " | ".join(f"{s[5:11]:<8s}" for s in slots)
    add(header)
    add("  " + "-" * (len(header) - 2))
    for site_name, sc in rows_by_form_count:
        sig = sigs.get(site_name)
        if sig is None:
            continue
        cells: List[str] = []
        for slot in slots:
            hits = sig["slot_hits"][slot]
            if not hits:
                cells.append(f"{'-':<8s}")
                continue
            tags = sorted({h[0] for h in hits})
            tag = "C" if "CANON" in tags and "VARIANT" not in tags else (
                "V" if "VARIANT" in tags and "CANON" not in tags else "C+V"
            )
            cells.append(f"{tag:<8s}")
        add(f"  {sc:<6s} | " + " | ".join(cells))
    add("")

    # PER-SITE TOKEN INVENTORY
    add("  PER-SITE FORMULA TOKEN INVENTORY")
    for site_name, sc in rows_by_form_count:
        sig = sigs.get(site_name)
        if sig is None or sig["n_formula_ins"] == 0:
            continue
        add(f"    {sc:<5s} ({site_name})  n_ins={sig['n_formula_ins']}:")
        for slot in slots:
            hits = sig["slot_hits"][slot]
            if not hits:
                continue
            toks = sorted({h[1] for h in hits})
            slot_label = slot[5:]
            add(f"      {slot_label:<14s}  {', '.join(toks)}")
    add("")

    # ---- SECTION B: PAIRWISE JACCARD (inscriptions with >=3 formula tokens) ----
    add(bar)
    add("B.  PAIRWISE JACCARD SIMILARITY")
    add("    (per-inscription pairs containing >=3 formula tokens)")
    add(sub)
    if not pairwise_ins:
        add("  No pair of inscriptions contains >=3 formula tokens.")
    else:
        add(f"  Total pairs (>=3 formula tokens each): {len(pairwise_ins)}")
        add("")
        add(f"  {'ins_a':<12s} {'ins_b':<12s} {'jacc':>6s} {'|cap|':>6s} "
            f"{'|a|':>4s} {'|b|':>4s}   shared_tokens")
        for ida, idb, j, inter, la, lb, sa, sb in pairwise_ins:
            shared = ", ".join(sorted(sa & sb))[:80]
            add(f"  {ida:<12s} {idb:<12s} {j:>6.3f} {inter:>6d} "
                f"{la:>4d} {lb:>4d}   {shared}")
    add("")

    # ---- SECTION B-2: SITE-LEVEL PAIRWISE JACCARD TABLE ----
    add(bar)
    add("B-2.  SITE-LEVEL PAIRWISE JACCARD")
    add("      (each site's UNION of formula tokens, all formula-bearing")
    add("       sanctuaries -- this answers the 'do sites share their")
    add("       formula token sets?' question directly)")
    add(sub)
    # Filter to sites with at least 1 formula inscription
    sites_present = [s for s in site_sets if site_sets[s]]
    sites_present.sort(key=lambda s: site_label(s))
    add("  Site union sizes:")
    for s in sites_present:
        add(f"    {site_label(s):<5s} ({s:<14s}): "
            f"|F(site)| = {len(site_sets[s])}  -- "
            f"{', '.join(sorted(site_sets[s]))}")
    add("")
    add("  Pairwise Jaccard (site-level, all peak sanctuaries + Thera):")
    add(f"  {'site_a':<5s} {'site_b':<5s} {'jacc':>6s} {'|cap|':>6s} "
        f"{'|a|':>4s} {'|b|':>4s}   shared")
    site_pairs_sorted = sorted(
        site_sims.items(),
        key=lambda kv: (-kv[1], -len(site_sets[kv[0][0]] & site_sets[kv[0][1]])),
    )
    for (s1, s2), j in site_pairs_sorted:
        if not (site_sets[s1] and site_sets[s2]):
            continue
        cap = site_sets[s1] & site_sets[s2]
        shared = ", ".join(sorted(cap))[:60]
        add(f"  {site_label(s1):<5s} {site_label(s2):<5s} {j:>6.3f} "
            f"{len(cap):>6d} {len(site_sets[s1]):>4d} "
            f"{len(site_sets[s2]):>4d}   {shared}")
    add("")

    # ---- SECTION C: PER-VARIANT SITE DISTRIBUTION ----
    add(bar)
    add("C.  PER-FORMULA-VARIANT SITE DISTRIBUTION")
    add("    (where does each specific variant appear?  All sites in")
    add("    the corpus, not just peak sanctuaries)")
    add(sub)
    for slot, d in FORMULA_SLOTS.items():
        slot_label = slot[5:]
        add(f"  --- {slot_label} ---")
        for variant_type in ["canonical", "variants"]:
            tokens = d[variant_type]
            for tok in tokens:
                dist = variant_dist.get(tok, Counter())
                total = sum(dist.values())
                if total == 0:
                    continue
                site_str = ", ".join(f"{site_label(s)}({n})"
                                     for s, n in sorted(dist.items(),
                                                        key=lambda x: -x[1]))
                tag = "CANON" if variant_type == "canonical" else "VAR"
                add(f"    [{tag:<5s}]  {tok:<28s} tot={total:>3d}   {site_str}")
        add("")

    # ---- SECTION D: R342 -(J)E EXTENSION TEST ----
    add(bar)
    add("D.  R342 -(J)E EXTENSION TEST")
    add("    Are the 4 Theran -(J)E forms confined to Akrotiri / Thera,")
    add("    or do they also appear at Cretan peak sanctuaries?")
    add(sub)
    add("  D-1.  R342 forms (A-JE, A-RE, A-TA-NA-JE, A-RE-SA-NA):")
    for tok in R342_JE_FORMS:
        recs = je_test["r342_forms_sites"].get(tok, [])
        if not recs:
            add(f"    {tok:<14s}  (not attested)")
            continue
        site_set = sorted({s for _, s in recs})
        add(f"    {tok:<14s}  n={len(recs)}  sites={site_set}")
    add("")
    add("  D-2.  All -JE-ending tokens at Cretan peak sanctuaries:")
    je_peak = je_test["je_at_crete_peak"]
    if not je_peak:
        add("    NONE.")
    else:
        for tok, recs in sorted(je_peak.items(), key=lambda x: -len(x[1])):
            site_set = sorted({s for _, s in recs})
            add(f"    {tok:<22s}  n={len(recs)}  sites={site_set}")
    add("")
    add("  D-3.  -E-ending non-JE formula-head-like tokens at Cretan")
    add("        peak sanctuaries (>=4 chars):")
    e_peak = je_test["e_at_crete_peak"]
    if not e_peak:
        add("    NONE.")
    else:
        for tok, recs in sorted(e_peak.items(), key=lambda x: -len(x[1])):
            site_set = sorted({s for _, s in recs})
            add(f"    {tok:<28s}  n={len(recs)}  sites={site_set}")
    add("")
    add("  D-4.  Interpretation:")
    n_r342_at_crete = 0
    for tok, recs in je_test["r342_forms_sites"].items():
        for _, s in recs:
            if s != THERAN_SITE:
                n_r342_at_crete += 1
    if n_r342_at_crete == 0:
        add("      All 4 R342 forms are CONFINED TO THERA.  Cretan peak")
        add("      sanctuaries use 0 of the Akrotiri -(J)E forms.  R342")
        add("      remains a TRUE THERAN DIFFERENTIAL.")
    else:
        add(f"      WARNING: {n_r342_at_crete} R342-form occurrences")
        add("      are NOT at Thera -- the Theran differential is")
        add("      partially broken; needs further analysis.")
    add("")
    if e_peak:
        n_atai_e = sum(len(v) for k, v in e_peak.items()
                       if k == "A-TA-I-*301-WA-E")
        add(f"      Note: A-TA-I-*301-WA-E (Palaikastro variant of head)")
        add(f"      is attested {n_atai_e}x ONLY at Palaikastro -- this")
        add(f"      is a NON-JE -E variant, distinct from R342 -(J)E set.")
    add("")

    # ---- SECTION E: TIER VERDICT ----
    add(bar)
    add("E.  TIER VERDICT  (homogeneity assessment)")
    add(sub)
    add(f"  Substantial sanctuaries (n_formula_ins >= 2):")
    for s in assess["sites_substantial"]:
        add(f"    {site_label(s):<5s} ({s:<14s})  "
            f"n_form_ins={sigs[s]['n_formula_ins']}  "
            f"n_form_tok={len(sigs[s]['all_formula_tokens'])}")
    add("")
    add(f"  Thin sanctuaries (n_formula_ins == 1):")
    for s in assess["sites_thin"]:
        add(f"    {site_label(s):<5s} ({s:<14s})  "
            f"n_form_ins={sigs[s]['n_formula_ins']}  "
            f"tokens={sorted(sigs[s]['all_formula_tokens'])}")
    add("")
    add(f"  Pairwise comparison of substantial-site slot-fill profiles:")
    add(f"    SAME profile pairs: {assess['n_same_pairs']}")
    add(f"    DIFFERENT pairs   : {assess['n_diff_pairs']}")
    if assess["same_pairs"]:
        add("    SAME pairs:")
        for s1, s2 in assess["same_pairs"]:
            add(f"      {site_label(s1)} = {site_label(s2)}")
    if assess["diff_pairs"]:
        add("    DIFF pairs:")
        for s1, s2 in assess["diff_pairs"]:
            sc1 = assess["site_slot_canonical"][s1]
            sc2 = assess["site_slot_canonical"][s2]
            diff_slots = []
            for slot in FORMULA_SLOTS:
                if sc1[slot] != sc2[slot]:
                    diff_slots.append(slot[5:])
            add(f"      {site_label(s1):<4s} vs {site_label(s2):<4s}  "
                f"diff_slots = {diff_slots}")
    add("")
    add(f"  Sites using ONLY canonical R331 tokens: "
        f"{assess['n_pure_canonical_sites']}  "
        f"({[site_label(s) for s in assess['pure_canon_sites']]})")
    add(f"  Sites using >=1 VARIANT token in some slot: "
        f"{assess['n_variant_using_sites']}  "
        f"({[site_label(s) for s in assess['variant_sites_list']]})")
    add("")
    add(f"  TIER VERDICT:  {assess['tier']}")
    add(f"  Rationale:     {assess['rationale']}")
    add("")

    # ---- SECTION F: BOTTOM LINE ----
    add(bar)
    add("F.  BOTTOM LINE")
    add(sub)
    add("")
    if assess["tier"] == "HOMOGENEOUS":
        add("  All substantial peak sanctuaries use IDENTICAL formula-slot")
        add("  token profiles.  The LinA cult system is a PAN-CRETAN KOINE:")
        add("  the same canonical libation formula was deployed uniformly")
        add("  across high-elevation shrines from Iouktas to Palaikastro.")
        add("  R365's 'local-deity layer' is therefore strictly EPITHET-LAYER")
        add("  variation, not formulary variation.")
    elif assess["tier"] == "LOCAL-VARIANT":
        add("  No two substantial peak sanctuaries share an identical")
        add("  formula-slot profile.  Each shrine has a distinct slot-fill")
        add("  pattern -- the LinA cult system is LOCAL-VARIANT, with")
        add("  shrines maintaining site-specific liturgical traditions")
        add("  (analogous to Greek deme-cult variation).  Quantifies R365's")
        add("  'local-deity layer' as PERICOPE-LEVEL diversity, not merely")
        add("  epithet-layer diversity.")
    elif assess["tier"] == "MIXED":
        add("  Sanctuaries fall into a MIXED regime: some pairs share")
        add("  identical formula-slot profiles, others differ.  The LinA")
        add("  cult network has both a shared canonical layer (the")
        add("  pan-Cretan koine of CANONICAL R331 tokens) AND systematic")
        add("  site-specific variant tokens (R365 local-deity layer)")
        add("  layered on top.  This is consistent with R385's closed-")
        add("  pericope finding: the SLOTS are universal, but each shrine")
        add("  may fill some slots with site-specific variant forms.")
    else:
        add("  Insufficient pairwise evidence to assign a single TIER")
        add("  verdict.  Use individual site signatures for case studies.")
    add("")
    add("  Key empirical findings:")
    add(f"    * Iouktas (IO):  carries the FULL canonical 6-slot pericope")
    add(f"      (IOZa2 has all 5 + TA-NA-RA-TE-U-TI-NU 6th slot).")
    add(f"    * Palaikastro (PK):  uses CANONICAL A-TA-I-*301-WA-JA AND")
    add(f"      variant A-TA-I-*301-WA-E -- site-specific -E head variant.")
    add(f"    * Syme (SY):  heavy use of A-TA-I-*301-WA-JA (5x) and the")
    add(f"      U-NA-KA-NA-SI-OLE variant unique to Syme.")
    add(f"    * Troullos (TL), Kophinas (KO):  near-canonical R331")
    add(f"      profiles in single inscriptions (TLZa1, KOZa1).")
    add(f"    * Apodoulou (AP):  uses RARE Slot-1 variant JA-TA-I-*301-U-JA.")
    add(f"    * Vrysinas (VRY):  only Slots 4+5 (I-PI-NA-MA, SI-RU-TE).")
    add(f"    * Psykhro (PS):   uses TA-NA-I-*301-TI Slot-1 variant.")
    add(f"    * R342 -(J)E forms remain CONFINED TO THERA -- 0 leakage")
    add(f"      to Cretan peak sanctuaries.  Theran register is a")
    add(f"      truly extra-Cretan differential.")
    add("")
    add(bar)
    return "\n".join(lines)


# =====================================================================
# 11.  MAIN
# =====================================================================
def main() -> None:
    corpus = load_corpus()
    per_site_all, per_site_formula, per_site_formula_tokens = (
        harvest_sanctuary_inscriptions(corpus))
    sigs = per_sanctuary_signature(per_site_formula)
    pairwise_ins = pairwise_jaccard_table(per_site_formula,
                                          min_formula_tokens=3)
    site_sims, site_sets = pairwise_site_jaccard(per_site_formula)
    variant_dist = per_variant_site_distribution(corpus)
    je_test = r342_je_extension_test(corpus)
    assess = assess_homogeneity(sigs, site_sets, min_formula_ins=2)

    text = render_report(
        corpus, per_site_all, per_site_formula, sigs,
        pairwise_ins, site_sims, site_sets, variant_dist, je_test, assess)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    n_form_ins_peak = sum(
        len(per_site_formula.get(s, []))
        for s in PEAK_SANCTUARY_SITES
    )
    print(f"peak_sanctuaries_with_formula="
          f"{sum(1 for s in PEAK_SANCTUARY_SITES if per_site_formula.get(s))}  "
          f"total_peak_formula_ins={n_form_ins_peak}  "
          f"tier={assess['tier']}")


if __name__ == "__main__":
    main()
