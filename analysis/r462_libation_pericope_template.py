"""
R462 -- THE LIBATION / CULT PERICOPE AS AN ORDERED SLOT TEMPLATE
================================================================

Goal
----
Reconstruct the LinA religious-dedicatory ("libation") formula as a CANONICAL
ORDERED SLOT TEMPLATE and MEASURE ITS RIGIDITY against a disciplined null.
Deliverables (per task spec):
  1. Assemble the libation/sanctuary sub-corpus with a DOCUMENTED selection
     criterion (support type + GORILA Z-series + formula-token membership),
     and show the register-leakage cases the criterion EXCLUDES.
  2. Reconstruct the consensus ORDERED SLOT TEMPLATE (align each inscription
     as a sequence of word-slots; derive the modal order).
  3. Measure RIGIDITY per slot (obligatory / frequent / optional) and the
     rigidity of LINEAR ORDER, quantified by an order-consistency metric
     tested against a RANDOM-PERMUTATION null.
  4. Characterise VARIANT FAMILIES (long vs abbreviated; site-specific).
  5. Confirm the register's separation from ADMINISTRATION (are formula words
     absent from HT/ZA ledgers, and admin words absent from the formula?).

EPISTEMIC DISCIPLINE
--------------------
This is a DESCRIPTIVE slot-template + rigidity analysis. We do NOT read LinA
phonetically: the formula "words" are sign-sequences in fixed slots; that is
the ceiling of the claim. NO theonym / Semitic-parallel reading is made here
(e.g. "JA-SA-SA-RA-ME = a goddess"); such affiliation inference lives in a
separate ~16%-posterior substrate layer and is OFF-LIMITS in this descriptive
module. Sample sizes are SMALL (tens of inscriptions, many fragmentary); all
order/rigidity claims are tested against a null and hedged for small-N and
damaged sequences.

Selection criterion (documented; see Section A)
-----------------------------------------------
PRIMARY libation corpus = inscriptions that BOTH
   (i)  belong to the GORILA "Z" religious/votive series (ID carries an
        infix Z[a-g]; Za=stone vessel, Zb=clay vessel, Zc=inked, Zf=metal,
        ...), AND
   (ii) contain >= 1 token from the formula slot-inventory (Section, R413).
This EXCLUDES the three Haghia-Triada ADMIN tablets (HT55a/HT90/HT115a) that a
naive substring search ("SI-RU", "*301-U") falsely flags -- they are KU-RO /
commodity ledgers, not Z-series, and are reported as the leakage CONTROL.
We then split the primary corpus into:
   - FULL/MULTI-SLOT pericope set : >= 2 CORE slots realised (alignable);
   - SINGLE-SLOT / fragmentary    : 1 core slot or head-only (reported, not
                                     aligned -- a fragment is not a "short
                                     formula").
Support-type cross-tab is reported so the criterion is auditable.

Slot inventory & fragment-fold table are INHERITED VERBATIM from R413 (the
established 7-slot positional grammar), cited rather than re-derived, so R462's
ordering/rigidity result is directly comparable.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r462_libation_pericope_template_results.txt

Stdlib only. Python 3.14. No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(462)

# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r462_libation_pericope_template_results.txt"


# =====================================================================
# 1.  TOKEN CLEANING  (word-dividers, line-breaks, numerals, damage)
# =====================================================================
WORDDIV = "\U00010101"          # 𐄁 Aegean word divider
DAMAGE = "\U0001076b"           # 𐝫 unread / damage siglum
SEP = {WORDDIV, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?",
       "\U00010100"}            # 𐄀 second divider glyph
LINE_BREAK = "\n"
NUM_RE = re.compile(r"^\d+$")


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    # A token that contains a SYLLABOGRAM/LOGOGRAM sign-name character (ASCII
    # letter or '*') is a LEXEME, never a bare numeral -- even if it carries a
    # subscript digit as part of the sign label (PU2/PU₂, PA3/PA₃, RA2/RA₂,
    # SI-RU-MA-RI-TA₂). Guard FIRST so subscripts inside sign names are not
    # mistaken for numerals (this was a real bug that silently dropped
    # subscript-bearing formula words).
    if any(("A" <= c <= "Z") or c == "*" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):    # Aegean numerals
        return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s):    # Aegean fractions/weights
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):      # super/subscript digits
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


def is_sep(s: str) -> bool:
    return s in SEP or (len(s) == 1 and s in SEP)


# =====================================================================
# 2.  FRAGMENT-FOLD TABLE  (INHERITED FROM R413, verbatim + justification)
# =====================================================================
# GORILA splits some lexemes across a word-divider / line-break; these EXPLICIT
# folds re-join them before alignment. Every fold that fires is logged.
FOLD_RULES: List[Tuple[Tuple[str, ...], str, str]] = [
    (("JA-SA-SA-RA", "ME"), "JA-SA-SA-RA-ME", "IOZa16: deity lexeme split across line-break"),
    (("A", "SA-SA-RA-ME"), "A-SA-SA-RA-ME", "PKZa11: line-final A- joins SA-SA-RA-ME (A- deity variant)"),
    (("SI", "RA-ME"), "SA-SA-RA-ME", "PKZa12: SI|..|RA-ME = SA-SA-RA-ME mis-segmented (deity)"),
    (("NA-SI",), "U-NA-KA-NA-SI", "APZa2: line-initial NA-SI = tail of U-NA-KA-NA-SI"),
    (("JA-SA", "SA-RA-ME"), "JA-SA-SA-RA-ME", "IOZa12: JA-SA|SA-RA-ME mis-segmented (deity)"),
]


def apply_folds(seq: List[str]) -> Tuple[List[str], List[str]]:
    fired: List[str] = []
    out: List[str] = []
    i, n = 0, len(seq)
    while i < n:
        matched = False
        for frags, repl, _just in FOLD_RULES:
            L = len(frags)
            if tuple(seq[i:i + L]) == frags:
                out.append(repl)
                fired.append(f"{' + '.join(frags)} -> {repl}")
                i += L
                matched = True
                break
        if not matched:
            out.append(seq[i])
            i += 1
    return out, fired


def clean_seq(tw) -> List[str]:
    """Ordered lexical tokens only: strip dividers, line-breaks, numerals,
    fractions, damage sigla. Keep *NNN syllabic/logographic sign-groups."""
    out: List[str] = []
    for t in (tw or []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if not s or s == LINE_BREAK or is_sep(s) or is_num(s):
            continue
        out.append(s)
    return out


# =====================================================================
# 3.  SLOT INVENTORY  (7 ordered slots; INHERITED FROM R413)
# =====================================================================
SLOTS: List[dict] = [
    {"id": "S1_INVOCATION", "name": "Invocation / header (A-TA-I-*301-WA-JA)",
     "core": True, "fillers": [
        ("A-TA-I-*301-WA-JA", "CANON"), ("A-TA-I-*301-WA-E", "VAR"),
        ("A-NA-TI-*301-WA-JA", "VAR"), ("JA-TA-I-*301-U-JA", "VAR"),
        ("TA-NA-I-*301-U-TI-NU", "VAR"), ("TA-NA-I-*301-TI", "VAR"),
        ("*301-WA", "VAR")]},
    {"id": "S2_TOPONYM", "name": "Theonym / toponym (geographic dedicand: Dikte/Ida)",
     "core": False, "fillers": [
        ("JA-DI-KI-TU", "CANON"), ("JA-DI-KI-TE", "CANON"), ("A-DI-KI-TE", "VAR"),
        ("A-DI-KI-TE-TE", "VAR"), ("JA-DI-KI-TE-TE-*307-PU2-RE", "VAR"),
        ("JA-DI-KI-TE-TE-DU-PU2-RE", "VAR"), ("I-DA-A", "VAR"), ("I-DA-MI", "VAR")]},
    {"id": "S3_DEITY", "name": "Deity vocative (JA-SA-SA-RA-ME family)",
     "core": True, "fillers": [
        ("JA-SA-SA-RA-ME", "CANON"), ("A-SA-SA-RA-ME", "VAR"), ("SA-SA-RA-ME", "VAR"),
        ("JA-SA-SA-RA-MA", "VAR"), ("JA-SA-SA-RA", "VAR"), ("A-SA-SA-RA", "VAR")]},
    {"id": "S4_UNAKANASI", "name": "U-NA-KA-NA-SI predicate",
     "core": True, "fillers": [
        ("U-NA-KA-NA-SI", "CANON"), ("U-NA-KA-NA", "VAR"), ("U-NA-KA", "VAR"),
        ("U-NA-RU-KA-NA-SI", "VAR"), ("U-NA-RU-KA-NA-TI", "VAR"),
        ("U-NA-RU-KA-JA-SI", "VAR"), ("U-NA-KA-NA-SI-OLE", "VAR"),
        ("JA-SA-U-NA-KA-NA-SI", "VAR"), ("SE-KA-NA-SI", "VAR")]},
    {"id": "S5_IPINAMA", "name": "I-PI-NA-MA petition",
     "core": True, "fillers": [
        ("I-PI-NA-MA", "CANON"), ("I-PI-NA-MI-NA", "VAR"), ("I-PI", "VAR")]},
    {"id": "S6_SIRUTE", "name": "Closing (SI-RU-TE)",
     "core": True, "fillers": [
        ("SI-RU-TE", "CANON"), ("SI-RU", "VAR")]},
    {"id": "S7_TANARATE", "name": "Extended close (TA-NA-RA-TE-U-TI-NU; rare)",
     "core": True, "fillers": [
        ("TA-NA-RA-TE-U-TI-NU", "CANON")]},
]

SLOT_IDS = [s["id"] for s in SLOTS]
SLOT_BY_ID = {s["id"]: s for s in SLOTS}
SHORT = {"S1_INVOCATION": "S1.HEAD", "S2_TOPONYM": "S2.TOPO", "S3_DEITY": "S3.DEITY",
         "S4_UNAKANASI": "S4.UNAKA", "S5_IPINAMA": "S5.IPINA", "S6_SIRUTE": "S6.SIRU",
         "S7_TANARATE": "S7.TANA"}
CORE_CHAIN = ["S1_INVOCATION", "S3_DEITY", "S4_UNAKANASI", "S5_IPINAMA", "S6_SIRUTE"]

# token (subscript-normalised) -> (slot_id, kind)
def normsub(s: str) -> str:
    return s.replace("₂", "2").replace("₃", "3").replace("₄", "4").replace("₅", "5")

TOKEN_SLOT: Dict[str, Tuple[str, str]] = {}
for s in SLOTS:
    for tok, kind in s["fillers"]:
        TOKEN_SLOT[normsub(tok)] = (s["id"], kind)

ALL_FORMULA_TOKENS: Set[str] = set(TOKEN_SLOT.keys())
CANONICAL_FORM = ["A-TA-I-*301-WA-JA", "JA-DI-KI-TU", "JA-SA-SA-RA-ME",
                  "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]


# =====================================================================
# 4.  CORPUS SELECTION  (documented criterion + leakage control)
# =====================================================================
Z_RE = re.compile(r"Z[a-g]")            # GORILA religious/votive series infix
COMMODITY = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
             "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
             "CROC", "NI"}
ADMIN_MARKERS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}


def has_numeral(words) -> bool:
    for w in (words or []):
        if not isinstance(w, str):
            continue
        s = w.strip()
        if not s or s == LINE_BREAK:
            continue
        if is_num(s):
            return True
    return False


def commodity_present(seq: List[str]) -> List[str]:
    """STANDALONE commodity logograms only: a token that IS exactly a
    commodity logogram (AROM, VIN, GRA, ...) or a logogram+modifier LIGATURE
    (OLE+DI, GRA+PA). A commodity sign LIGATURED INTO a syllabic word as a
    suffix (U-NA-KA-NA-SI-OLE, JA-SU-MA-TU-OLIV) is the offered-substance
    marker on a formula word, NOT a free commodity tally, and is excluded.
    Syllabic words that merely START with a logogram string (NI-NU-NI) are
    excluded (require exact match or an explicit '+' ligature)."""
    out = []
    for t in seq:
        if t in COMMODITY:
            out.append(t)
        elif "+" in t and t.split("+")[0] in COMMODITY:
            out.append(t)
    return out


def admin_markers_present(seq: List[str]) -> List[str]:
    return [t for t in seq if normsub(t) in ADMIN_MARKERS]


def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


# Naive substring markers (PREFIXES) a careless search keys on -- used ONLY to
# demonstrate the false positives the exact-token + Z-series criterion rejects.
SUBSTRING_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA", "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI", "I-PI-NA", "SI-RU-TE", "SI-RU",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU", "*301-WA", "*301-U",
]


def substring_only_falsepos(corpus: Dict[str, dict]) -> List[dict]:
    """NON-Z-series records that match a naive PREFIX substring search but
    carry NO exact formula token (so the exact-token criterion already
    rejects them BEFORE the Z-series gate). The clearest leakage control."""
    out = []
    for k, e in corpus.items():
        if Z_RE.search(k):
            continue
        seq = clean_seq(e.get("transliteratedWords"))
        seqn = [normsub(t) for t in seq]
        text = " ".join(seqn)
        if any(m in text for m in SUBSTRING_MARKERS) and not any(t in TOKEN_SLOT for t in seqn):
            out.append({
                "id": k, "support": (e.get("support") or "?").strip(),
                "site": (e.get("site") or "?").strip(), "seq": seq,
                "admin_mark": admin_markers_present(seq),
                "commodity": commodity_present(seq),
                "has_numeral": has_numeral(e.get("transliteratedWords")),
            })
    out.sort(key=lambda r: r["id"])
    return out


def build_records(corpus: Dict[str, dict]):
    """Return (primary, multi, single, leakage, fold_log).

    primary  : Z-series AND >=1 formula token (the libation/sanctuary corpus).
    multi    : primary AND >= 2 CORE slots realised (alignable pericope set).
    single   : primary AND < 2 core slots (fragment / head-only; reported only).
    leakage  : NON-Z-series records that nonetheless contain a formula token
               (substring-match artefacts; the EXCLUSION control).
    """
    primary: List[dict] = []
    leakage: List[dict] = []
    fold_log: List[str] = []

    for k, e in corpus.items():
        raw_words = e.get("transliteratedWords") or []
        raw = clean_seq(raw_words)
        seq, fired = apply_folds(raw)
        seqn = [normsub(t) for t in seq]
        formula_hits = [t for t in seqn if t in TOKEN_SLOT]
        is_z = bool(Z_RE.search(k))

        if not formula_hits:
            continue

        slot_tokens: Dict[str, List[str]] = defaultdict(list)
        ordered_hits: List[Tuple[int, str, str, str]] = []
        for pos, tok in enumerate(seqn):
            if tok in TOKEN_SLOT:
                sid, kind = TOKEN_SLOT[tok]
                slot_tokens[sid].append(tok)
                ordered_hits.append((pos, sid, tok, kind))
        core_present = {sid for sid in slot_tokens if SLOT_BY_ID[sid]["core"]}

        rec = {
            "id": k,
            "site": (e.get("site") or "?").strip() or "?",
            "support": (e.get("support") or "?").strip() or "?",
            "context": (e.get("context") or "").strip(),
            "seq": seq, "seqn": seqn, "raw": raw,
            "slot_tokens": dict(slot_tokens), "ordered_hits": ordered_hits,
            "core_present": core_present, "n_core": len(core_present),
            "n_slots": len(slot_tokens),
            "commodity": commodity_present(seq),
            "admin_mark": admin_markers_present(seq),
            "has_numeral": has_numeral(raw_words),
            "is_z": is_z,
        }
        if is_z:
            if fired:
                fold_log.append(f"  {k:<10s}: " + " ; ".join(fired))
            primary.append(rec)
        else:
            leakage.append(rec)

    primary.sort(key=lambda r: (r["site"], r["id"]))
    leakage.sort(key=lambda r: r["id"])
    multi = [r for r in primary if r["n_core"] >= 2]
    single = [r for r in primary if r["n_core"] < 2]
    multi.sort(key=lambda r: (-r["n_core"], r["site"], r["id"]))
    return primary, multi, single, leakage, fold_log


# =====================================================================
# 5.  SLOT-FILL MATRIX
# =====================================================================
def slot_matrix(recs: List[dict]) -> List[dict]:
    rows = []
    for r in recs:
        cells: Dict[str, Optional[Tuple[str, str]]] = {}
        for sid in SLOT_IDS:
            toks = r["slot_tokens"].get(sid)
            cells[sid] = (toks[0], TOKEN_SLOT[toks[0]][1]) if toks else None
        rows.append({"id": r["id"], "site": r["site"], "support": r["support"],
                     "cells": cells, "rec": r})
    return rows


# =====================================================================
# 6.  ORDER-CONSISTENCY METRIC + PERMUTATION NULL
# =====================================================================
def realised_slot_order(rec: dict) -> List[str]:
    """Ordered slot-id sequence by token position, collapsing consecutive
    repeats of the same slot."""
    out: List[str] = []
    for _pos, sid, _tok, _kind in rec["ordered_hits"]:
        if not out or out[-1] != sid:
            out.append(sid)
    return out


def order_consistency(recs: List[dict]) -> dict:
    """Concordance of realised slot order with the canonical index order.

    For every inscription and every UNORDERED pair of distinct slots both
    realised in it, the pair is CONCORDANT if its realised left-to-right order
    matches the canonical order, else DISCORDANT (an inversion). The
    order-consistency score C = concordant / (concordant + discordant) over
    all inscriptions. C=1 -> perfectly rigid canonical order; C=0.5 -> order
    is random; C=0 -> reversed.

    NULL: for each inscription, randomly permute the order of its realised
    slots and recompute C. Repeat NPERM times; report null mean and the
    one-sided empirical p-value P(C_null >= C_obs)."""
    NPERM = 20000
    # pairwise data per inscription: list of canonical-index lists in realised order
    per_ins: List[List[int]] = []
    canon_idx = {sid: i for i, sid in enumerate(SLOT_IDS)}
    inversions: List[Tuple[str, str, str]] = []
    concordant = discordant = 0
    realised_strings: Counter = Counter()
    per_ins_order: List[Tuple[str, List[str]]] = []

    for r in recs:
        order = realised_slot_order(r)
        per_ins_order.append((r["id"], order))
        realised_strings[tuple(order)] += 1
        idxs = [canon_idx[s] for s in order]
        per_ins.append(idxs)
        for a, b in combinations(range(len(order)), 2):   # a<b in realised order
            if idxs[a] < idxs[b]:
                concordant += 1
            elif idxs[a] > idxs[b]:
                discordant += 1
                inversions.append((r["id"], order[a], order[b]))
            # ties impossible (distinct slots)
    total_pairs = concordant + discordant
    C_obs = concordant / total_pairs if total_pairs else float("nan")

    # permutation null
    null_better = 0
    null_Cs: List[float] = []
    # precompute multiset of idxs per inscription with >=2 slots
    multi_idxs = [ix for ix in per_ins if len(ix) >= 2]
    for _ in range(NPERM):
        c = d = 0
        for ix in multi_idxs:
            perm = ix[:]
            random.shuffle(perm)
            for a, b in combinations(range(len(perm)), 2):
                if perm[a] < perm[b]:
                    c += 1
                elif perm[a] > perm[b]:
                    d += 1
        Cn = c / (c + d) if (c + d) else float("nan")
        null_Cs.append(Cn)
        if Cn >= C_obs:
            null_better += 1
    null_mean = sum(null_Cs) / len(null_Cs) if null_Cs else float("nan")
    null_sd = (sum((x - null_mean) ** 2 for x in null_Cs) / len(null_Cs)) ** 0.5 if null_Cs else float("nan")
    p_val = (null_better + 1) / (NPERM + 1)

    return {
        "C_obs": C_obs, "concordant": concordant, "discordant": discordant,
        "total_pairs": total_pairs, "inversions": inversions,
        "realised_strings": realised_strings, "per_ins_order": per_ins_order,
        "null_mean": null_mean, "null_sd": null_sd, "p_val": p_val,
        "nperm": NPERM, "n_multi": len(multi_idxs),
    }


def adjacent_pair_rigidity(recs: List[dict]) -> dict:
    """For each canonical ADJACENT slot pair on the core chain (and the famous
    head<...<close pairs), how often, among inscriptions realising BOTH, is the
    canonical order respected?"""
    pairs = [(CORE_CHAIN[i], CORE_CHAIN[i + 1]) for i in range(len(CORE_CHAIN) - 1)]
    # add the long-range anchors the task asks about explicitly
    pairs += [("S1_INVOCATION", "S2_TOPONYM"), ("S2_TOPONYM", "S3_DEITY"),
              ("S1_INVOCATION", "S6_SIRUTE"), ("S1_INVOCATION", "S3_DEITY"),
              ("S3_DEITY", "S6_SIRUTE")]
    res = {}
    for a, b in pairs:
        both = correct = 0
        for r in recs:
            order = realised_slot_order(r)
            if a in order and b in order:
                both += 1
                if order.index(a) < order.index(b):
                    correct += 1
        res[(a, b)] = (correct, both)
    return res


def contiguity_test(recs: List[dict]) -> dict:
    """Are realised CORE slots a gap-free interval of the core chain
    (abbreviation = contiguous substring, not arbitrary subset)?"""
    core_idx = {sid: i for i, sid in enumerate(CORE_CHAIN)}
    n_contig = n_gapped = 0
    gapped: List[Tuple[str, List[str]]] = []
    for r in recs:
        present = [sid for sid in CORE_CHAIN if r["slot_tokens"].get(sid)]
        if len(present) <= 1:
            n_contig += 1
            continue
        idxs = [core_idx[s] for s in present]
        span = max(idxs) - min(idxs) + 1
        if span == len(idxs):
            n_contig += 1
        else:
            n_gapped += 1
            missing = [CORE_CHAIN[i] for i in range(min(idxs), max(idxs) + 1)
                       if CORE_CHAIN[i] not in present]
            gapped.append((r["id"], missing))
    return {"n_contig": n_contig, "n_gapped": n_gapped, "gapped": gapped}


# =====================================================================
# 7.  PER-SLOT RIGIDITY + FILLER DISTRIBUTION
# =====================================================================
def per_slot_stats(matrix: List[dict]) -> dict:
    N = len(matrix)
    stats = {}
    for sid in SLOT_IDS:
        present = 0
        fillers: Counter = Counter()
        kinds: Counter = Counter()
        sites: Dict[str, Set[str]] = defaultdict(set)
        for row in matrix:
            c = row["cells"][sid]
            if c is not None:
                present += 1
                fillers[c[0]] += 1
                kinds[c[1]] += 1
                sites[c[0]].add(row["site"])
        stats[sid] = {"present": present, "pct": 100.0 * present / N if N else 0.0,
                      "fillers": fillers, "kinds": kinds,
                      "sites": {k: sorted(v) for k, v in sites.items()}}
    return {"N": N, "slot_stats": stats}


def rigidity_label(pct: float) -> str:
    return ("OBLIGATORY" if pct >= 80 else "FREQUENT" if pct >= 50 else
            "OPTIONAL" if pct >= 20 else "RARE")


# =====================================================================
# 8.  VARIANT FAMILIES
# =====================================================================
def variant_families(matrix: List[dict], recs: List[dict]) -> dict:
    """Long vs abbreviated; opening-only vs closing-only; site-conditioned
    head/predicate variants."""
    by_id = {r["id"]: r for r in recs}
    fam: Dict[str, List[str]] = defaultdict(list)
    for row in matrix:
        r = by_id[row["id"]]
        present = [sid for sid in CORE_CHAIN if row["cells"][sid] is not None]
        pset = set(present)
        full = {"S1_INVOCATION", "S3_DEITY", "S4_UNAKANASI", "S5_IPINAMA", "S6_SIRUTE"}
        has_open = "S1_INVOCATION" in pset
        has_close = ("S6_SIRUTE" in pset) or ("S5_IPINAMA" in pset)
        if len(full & pset) >= 4:
            fam["A. LONG/FULL pericope (>=4 of 5 core slots)"].append(row["id"])
        elif has_open and not has_close:
            fam["B. OPENING-only (head[+toponym/deity], no I-PI/SI-RU close)"].append(row["id"])
        elif has_close and not has_open:
            fam["C. CLOSING-only (I-PI-NA-MA / SI-RU-TE, no head)"].append(row["id"])
        elif has_open and has_close:
            fam["D. OPEN+CLOSE bracket (head ... close, slim middle)"].append(row["id"])
        else:
            fam["E. MIDDLE-only (deity/unaka, no head & no close)"].append(row["id"])

    # site-conditioned head & predicate variants
    head_by_site: Dict[str, Counter] = defaultdict(Counter)
    pred_by_site: Dict[str, Counter] = defaultdict(Counter)
    for row in matrix:
        h = row["cells"]["S1_INVOCATION"]
        p = row["cells"]["S4_UNAKANASI"]
        if h:
            head_by_site[row["site"]][h[0]] += 1
        if p:
            pred_by_site[row["site"]][p[0]] += 1
    return {"families": dict(fam), "head_by_site": head_by_site,
            "pred_by_site": pred_by_site}


# =====================================================================
# 9.  ADMIN-REGISTER SEPARATION  (bidirectional)
# =====================================================================
def admin_separation(corpus: Dict[str, dict], primary: List[dict]) -> dict:
    """(a) Do the 6 canonical formula tokens appear in ADMIN ledgers
    (HT/ZA/KH tablets, roundels, nodules)?  (b) Do admin total-markers
    (KU-RO/KI-RO/PO-TO-KU-RO) and commodity logograms appear in the Z-series
    libation corpus?"""
    ADMIN_SUPPORTS = {"Tablet", "Roundel", "Nodule", "Sealing",
                      "Lames (short thin tablet)", "3-sided bar", "4-sided bar",
                      "Label", "Loom weight"}
    canon = set(normsub(t) for t in CANONICAL_FORM)
    canon_in_admin: Dict[str, List[str]] = defaultdict(list)
    admin_ins = 0
    for k, e in corpus.items():
        sup = (e.get("support") or "?").strip()
        if sup not in ADMIN_SUPPORTS:
            continue
        admin_ins += 1
        seqn = [normsub(t) for t in clean_seq(e.get("transliteratedWords"))]
        sset = set(seqn)
        for t in canon:
            if t in sset:
                canon_in_admin[t].append(k)

    # admin markers / commodities inside the libation corpus
    lib_with_admin_mark = [(r["id"], r["admin_mark"]) for r in primary if r["admin_mark"]]
    lib_with_commodity = [(r["id"], r["commodity"]) for r in primary if r["commodity"]]
    lib_with_numeral = [r["id"] for r in primary if r["has_numeral"]]

    return {
        "admin_ins": admin_ins, "canon": sorted(canon),
        "canon_in_admin": {k: v for k, v in canon_in_admin.items()},
        "lib_with_admin_mark": lib_with_admin_mark,
        "lib_with_commodity": lib_with_commodity,
        "lib_with_numeral": lib_with_numeral,
        "n_primary": len(primary),
    }


# =====================================================================
# 10.  REPORT
# =====================================================================
def render(corpus, primary, multi, single, leakage, substr_fp, fold_log, matrix,
           order, adj, contig, slotst, families, sep) -> str:
    bar = "=" * 78
    subt = "-" * 78
    L: List[str] = []
    add = L.append

    add(bar)
    add("R462 -- THE LIBATION / CULT PERICOPE AS AN ORDERED SLOT TEMPLATE")
    add(bar)
    add("")
    add("DESCRIPTIVE module. The formula 'words' are SIGN-SEQUENCES in fixed")
    add("slots; LinA is NOT read phonetically here and NO theonym/Semitic")
    add("reading is asserted. Sample sizes are SMALL and many inscriptions")
    add("are fragmentary -- all order/rigidity claims are tested against a")
    add("random-permutation null and hedged for small-N / damage.")
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(corpus))
    add("Slot inventory + fragment-fold table INHERITED from R413 (cited).")
    add("")

    # ---- A. SELECTION CRITERION + LEAKAGE CONTROL ----
    add(bar)
    add("A.  SELECTION CRITERION  (documented + auditable)")
    add(subt)
    add("  PRIMARY libation corpus = inscriptions that BOTH")
    add("    (i)  are in the GORILA 'Z' religious/votive series")
    add("         (ID infix Z[a-g]: Za stone vessel, Zb clay vessel,")
    add("          Zc inked, Zf metal, ...), AND")
    add("    (ii) contain >= 1 token from the R413 formula slot-inventory.")
    add("")
    add("  This DELIBERATELY EXCLUDES substring-match artefacts on ADMIN")
    add("  tablets. TWO firewalls do the work:")
    add("")
    add("  FIREWALL 1 -- exact-token (not substring): a careless PREFIX search")
    add("  ('SI-RU', '*301-U', 'JA-SA-SA-RA') hits these NON-Z admin texts that")
    add("  carry NO exact formula token, so the exact-token rule rejects them:")
    if substr_fp:
        for r in substr_fp:
            why = []
            if r["admin_mark"]:
                why.append("KU/KI-RO=" + ",".join(r["admin_mark"]))
            if r["commodity"]:
                why.append("commodity=" + ",".join(r["commodity"][:4]))
            if r["has_numeral"]:
                why.append("numeral")
            add(f"    REJECTED {r['id']:<8s} [{r['support']}] {r['site']:<14s} "
                f"{' '.join(r['seq'])[:70]}")
            add(f"             ({'; '.join(why) if why else 'admin context'}; "
                f"match was a sub-word prefix, e.g. SI-RU- in SI-RU-MA-RI-TA2)")
    else:
        add("    (none)")
    add("")
    add("  FIREWALL 2 -- Z-series gate: NON-Z records that DO carry an exact")
    add("  formula token are still excluded as admin/other-register:")
    if leakage:
        for r in leakage:
            why = []
            if r["admin_mark"]:
                why.append("KU/KI-RO=" + ",".join(r["admin_mark"]))
            if r["commodity"]:
                why.append("commodity=" + ",".join(r["commodity"][:4]))
            if r["has_numeral"]:
                why.append("numeral")
            add(f"    EXCLUDED {r['id']:<8s} [{r['support']}] {r['site']:<14s} "
                f"{' '.join(r['seq'])[:70]}")
            add(f"             (NOT Z-series; {'; '.join(why) if why else 'admin context'}; "
                f"SI-RU here is a homophonous admin lexeme + numeral)")
    else:
        add("    (none)")
    add("")
    add("  -> The three Haghia-Triada admin hits a naive search returns")
    add("     (HT55a KI-RO ledger; HT90 commodity tablet w/ name SI-RU-MA-")
    add("     RI-TA2; HT115a *301-U-RA commodity) are ALL excluded -- HT90 and")
    add("     HT115a by FIREWALL 1, HT55a by FIREWALL 2. The two gates are the")
    add("     register firewall.")
    add("")
    # support cross-tab of the primary corpus
    sup_ct = Counter(r["support"] for r in primary)
    add("  Support-type cross-tab of the PRIMARY corpus (N=%d):" % len(primary))
    for s, c in sup_ct.most_common():
        add(f"     {c:3d}  {s}")
    add("")
    add("  Split of the primary corpus:")
    add(f"     MULTI-SLOT pericope set (>=2 core slots, ALIGNED below): {len(multi)}")
    add(f"     SINGLE-SLOT / head-only / fragmentary (reported only):    {len(single)}")
    add("")
    add("  NOTE: 'single-slot' records are FRAGMENTS or abbreviated tags, NOT")
    add("  evidence of a one-word formula; they are excluded from alignment to")
    add("  avoid fragmentary texts faking 'missing slots'.")
    add("")
    site_ct = Counter(r["site"] for r in primary)
    add("  Sites represented (primary corpus):")
    add("     " + ", ".join(f"{s}({c})" for s, c in site_ct.most_common()))
    add("")

    # ---- B. THE ALIGNED CORPUS ----
    add(bar)
    add("B.  MULTI-SLOT PERICOPE CORPUS  (the alignable set)")
    add(subt)
    add(f"  N = {len(multi)} inscriptions with >= 2 core formula slots.")
    add(f"  {'id':<8s} {'site':<14s} {'ctx':<7s} {'ncore':>5s}  cleaned token sequence")
    for r in multi:
        add(f"  {r['id']:<8s} {r['site']:<14s} {r['context']:<7s} {r['n_core']:>5d}  "
            f"{' '.join(r['seq'])}")
    add("")
    add("  Fragment-folds that fired (R413 table):")
    if fold_log:
        for line in fold_log:
            add(line)
    else:
        add("     (none)")
    add("")
    add("  SINGLE-SLOT / FRAGMENTARY (secondary; not aligned):")
    for r in single:
        slots = ",".join(SHORT[s] for s in r["core_present"]) or "(non-core only)"
        add(f"  {r['id']:<8s} {r['site']:<14s} [{slots}]  {' '.join(r['seq'])}")
    add("")

    # ---- C. CONSENSUS ORDERED TEMPLATE ----
    add(bar)
    add("C.  CONSENSUS ORDERED SLOT TEMPLATE")
    add(subt)
    add("  Canonical slot order (R413 inventory, index order):")
    add("     " + "  <  ".join(SHORT[s] for s in SLOT_IDS))
    add("")
    add("  Fully-canonical realisation (IOZa2, Iouktas -- the type specimen):")
    add("     " + "  ".join(CANONICAL_FORM) + "  [+ S7 TA-NA-RA-TE-U-TI-NU]")
    add("")
    add("  Realised slot-order strings across the aligned corpus (freq):")
    for od, c in order["realised_strings"].most_common():
        add(f"     n={c:<2d}  " + " ".join(SHORT[s] for s in od))
    add("")

    # ---- D. ORDER RIGIDITY + NULL ----
    add(bar)
    add("D.  ORDER RIGIDITY  (consistency metric vs random-permutation null)")
    add(subt)
    add("  Metric C = concordant / (concordant + discordant) over ALL")
    add("  unordered slot-pairs realised within an inscription; a pair is")
    add("  concordant if its left-to-right order matches the canonical order.")
    add("  C=1 perfectly rigid; C=0.5 random; C=0 reversed.")
    add("")
    add(f"  Observed:  concordant={order['concordant']}  discordant={order['discordant']}"
        f"  (pairs={order['total_pairs']})")
    add(f"  C_obs   = {order['C_obs']:.4f}")
    add(f"  NULL (random slot permutations, {order['nperm']} draws over "
        f"{order['n_multi']} multi-slot texts):")
    add(f"     null mean C = {order['null_mean']:.4f}  (sd {order['null_sd']:.4f})")
    add(f"     one-sided p = P(C_null >= C_obs) = {order['p_val']:.5f}")
    if order["inversions"]:
        add("  ORDER INVERSIONS (realised against canonical):")
        for iid, a, b in order["inversions"]:
            add(f"     {iid}: {SHORT[a]} before {SHORT[b]}")
    else:
        add("  ORDER INVERSIONS: NONE -- every realised pair is canonical.")
    add("")
    add("  Adjacent / anchor slot-pair concordance (correct / both-present):")
    for (a, b), (corr, both) in adj.items():
        rate = f"{100.0*corr/both:.0f}%" if both else "n/a"
        add(f"     {SHORT[a]:<9s} < {SHORT[b]:<9s} : {corr}/{both}  ({rate})")
    add("")
    add("  CONTIGUITY (core chain S1-S3-S4-S5-S6): is each abbreviation a")
    add("  GAP-FREE substring (not an arbitrary subset)?")
    n_ct = contig["n_contig"] + contig["n_gapped"]
    add(f"     contiguous {contig['n_contig']}/{n_ct}   gapped {contig['n_gapped']}/{n_ct}")
    for iid, miss in contig["gapped"]:
        add(f"       GAP {iid}: skips interior {[SHORT[m] for m in miss]}")
    add("")

    # ---- E. PER-SLOT RIGIDITY ----
    add(bar)
    add("E.  PER-SLOT RIGIDITY  (obligatory / frequent / optional / rare)")
    add(subt)
    N = slotst["N"]
    add(f"  Base N = {N} aligned inscriptions.")
    add("")
    for i, sid in enumerate(SLOT_IDS, 1):
        st = slotst["slot_stats"][sid]
        add(f"  SLOT {i} {SHORT[sid]:<9s} {SLOT_BY_ID[sid]['name']}")
        add(f"     present {st['present']}/{N} = {st['pct']:5.1f}%  -> {rigidity_label(st['pct'])}"
            f"   (CANON {st['kinds'].get('CANON',0)} / VAR {st['kinds'].get('VAR',0)})")
        for tok, c in st["fillers"].most_common():
            kind = TOKEN_SLOT[tok][1]
            add(f"        {tok:<26s} [{kind:<5s}] n={c:<2d} sites={st['sites'].get(tok,[])}")
        add("")

    # ---- F. VARIANT FAMILIES ----
    add(bar)
    add("F.  VARIANT FAMILIES")
    add(subt)
    add("  Structural families (by which part of the pericope is realised):")
    for fam in sorted(families["families"]):
        ids = families["families"][fam]
        add(f"     {fam}")
        add(f"        n={len(ids)}: {', '.join(ids)}")
    add("")
    add("  SITE-CONDITIONED head (S1) variants:")
    for site in sorted(families["head_by_site"]):
        cc = families["head_by_site"][site]
        add(f"     {site:<14s} " + ", ".join(f"{t}({n})" for t, n in cc.most_common()))
    add("")
    add("  SITE-CONDITIONED predicate (S4 U-NA-KA-NA-SI) variants:")
    for site in sorted(families["pred_by_site"]):
        cc = families["pred_by_site"][site]
        add(f"     {site:<14s} " + ", ".join(f"{t}({n})" for t, n in cc.most_common()))
    add("")

    # ---- G. ADMIN SEPARATION ----
    add(bar)
    add("G.  REGISTER SEPARATION FROM ADMINISTRATION  (bidirectional)")
    add(subt)
    add(f"  (a) Do the 6 CANONICAL formula tokens appear in ADMIN supports")
    add(f"      (Tablet/Roundel/Nodule/Sealing/bar/...; N={sep['admin_ins']})?")
    any_leak = False
    for t in sep["canon"]:
        hits = sep["canon_in_admin"].get(t, [])
        flag = "" if not hits else f"  <-- {len(hits)}x: {hits}"
        if hits:
            any_leak = True
        add(f"        {t:<22s} in admin: {len(hits)}{flag}")
    if not any_leak:
        add("     -> ZERO canonical formula tokens occur in any admin ledger.")
    add("")
    add(f"  (b) Do ADMIN total-markers / commodities appear in the Z-series")
    add(f"      libation corpus (N={sep['n_primary']})?")
    add(f"        KU-RO/KI-RO/PO-TO-KU-RO present: "
        f"{sep['lib_with_admin_mark'] if sep['lib_with_admin_mark'] else 'NONE'}")
    add(f"        commodity logogram present: "
        f"{sep['lib_with_commodity'] if sep['lib_with_commodity'] else 'NONE'}")
    add(f"        numeral present: "
        f"{sep['lib_with_numeral'] if sep['lib_with_numeral'] else 'NONE'}")
    add("")
    add("  INTERPRETATION: the ledger total-markers (KU-RO/KI-RO/PO-TO-KU-RO)")
    add("  are WHOLLY ABSENT from the libation corpus. The only standalone")
    add("  commodity logogram is AROM (aromatics) opening IOZa16 -- the OFFERED")
    add("  SUBSTANCE of a dedication, not a tally. A handful of formula words")
    add("  carry a commodity sign LIGATURED as a suffix (SYZa2: JA-SU-MA-TU-")
    add("  OLIV and U-NA-KA-NA-SI-OLE, i.e. an oil-offering marker fused onto")
    add("  the head/predicate) -- again offering-substance, not accounting.")
    add("  The few stray numerals (e.g. SYZa2 'OLIV 1') quantify an OFFERING,")
    add("  with no KU-RO summation. (ZAZb3 'VIN 32 ... A-TA-I-*301-DE-KA' is a")
    add("  borderline Zakros admin/votive vessel; it is EXCLUDED here because")
    add("  its head A-TA-I-*301-DE-KA is not a recognised formula filler and it")
    add("  has full ledger structure.) Net: the two registers share")
    add("  essentially NO lexical material -- formula tokens never tally goods,")
    add("  KU-RO never closes a libation.")
    add("")

    # ---- H. BOTTOM LINE ----
    add(bar)
    add("H.  BOTTOM LINE")
    add(subt)
    C = order["C_obs"]
    add("")
    add("  The LinA libation/sanctuary formula is a RIGID-ORDER, OPTIONAL-FILL")
    add("  POSITIONAL TEMPLATE (a slot-filling pericope, NOT free syntax), but")
    add("  it is realised in HEAVILY ABBREVIATED form: of %d Z-series formula" % len(primary))
    add("  inscriptions only %d carry >=2 core slots and just a handful run the" % len(multi))
    add("  full pericope. ORDER is the strong, robust finding:")
    add(f"     order-consistency C = {C:.3f} (vs null mean {order['null_mean']:.3f},"
        f" p={order['p_val']:.4f});")
    add(f"     {order['discordant']} inversions in {order['total_pairs']} slot-pairs.")
    add("  Within the small alignable set the canonical order")
    add("  HEAD < TOPONYM < DEITY < UNAKA < IPINAMA < SIRUTE is respected")
    add("  essentially without inversion, and abbreviations are CONTIGUOUS")
    add(f"  substrings ({contig['n_contig']}/{n_ct} gap-free). RIGIDITY of MEMBERSHIP is")
    add("  graded, not binary: NO slot is obligatory (every full text can drop")
    add("  any element); the head A-TA-I-*301-WA-JA, the deity vocative")
    add("  JA-SA-SA-RA-ME and U-NA-KA-NA-SI are the most stable, and SI-RU-TE")
    add("  is the canonical CLOSE. Each slot draws from a SMALL closed filler")
    add("  set with SITE-CONDITIONED variants (Palaikastro -E head + U-NA-RU-;")
    add("  Psykhro/Iouktas TA-NA-I-*301-; Syme commodity-bearing). The register")
    add("  is cleanly SEPARATED from administration: canonical formula tokens")
    add("  never appear in HT/ZA ledgers and KU-RO/KI-RO totals never appear in")
    add("  the formula.")
    add("")
    add("  HONEST NULL (upheld in part): because the corpus is SMALL and")
    add("  fragmentary, the positional fixity of the MIDDLE slots rests on very")
    add("  few co-occurrences; the firmly-anchored claims are the A-TA-I-*301-")
    add("  WA-JA OPEN and the SI-RU-TE CLOSE plus the global rigid ordering. The")
    add("  interior order is consistent wherever attested but THINLY witnessed.")
    add("")
    add(bar)
    return "\n".join(L)


# =====================================================================
# 11.  MAIN
# =====================================================================
def main() -> None:
    corpus = load_corpus()
    primary, multi, single, leakage, fold_log = build_records(corpus)
    substr_fp = substring_only_falsepos(corpus)
    matrix = slot_matrix(multi)
    order = order_consistency(multi)
    adj = adjacent_pair_rigidity(multi)
    contig = contiguity_test(multi)
    slotst = per_slot_stats(matrix)
    families = variant_families(matrix, multi)
    sep = admin_separation(corpus, primary)

    text = render(corpus, primary, multi, single, leakage, substr_fp, fold_log,
                  matrix, order, adj, contig, slotst, families, sep)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    print(f"N_primary={len(primary)}  N_multi={len(multi)}  N_single={len(single)}  "
          f"N_Zgate_excluded={len(leakage)}  N_substring_falsepos={len(substr_fp)}")
    print(f"C_obs={order['C_obs']:.4f}  null_mean={order['null_mean']:.4f}  "
          f"p={order['p_val']:.5f}  inversions={order['discordant']}")
    print(f"contig={contig['n_contig']}  gapped={contig['n_gapped']}")


if __name__ == "__main__":
    main()
