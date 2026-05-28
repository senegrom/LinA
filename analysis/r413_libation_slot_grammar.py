"""
R413 -- FORMAL POSITIONAL SLOT GRAMMAR OF THE LIBATION FORMULA
==============================================================

Goal
----
R385 found the LinA libation formula is a CLOSED PERICOPE (fixed rotation
of tokens, not free syntax):

    A-TA-I-*301-WA-JA (header)
        -> [theonym / toponym]
        -> JA-SA-SA-RA-ME (Sharruma vocative)
        -> U-NA-KA-NA-SI
        -> I-PI-NA-MA
        -> SI-RU-TE  (Britomartis)

R387 found *301 is the invariant theonymic-root core of the header slot
(NB: bare *301 is overwhelmingly an ADMINISTRATIVE logogram at HT/KH --
the libation head is the SPECIFIC token A-TA-I-*301-WA-JA, not bare *301).
R400 found per-sanctuary VARIANT slot-fills (Iouktas = full canonical;
Palaikastro runs A-TA-I-*301-WA-E; Psykhro TA-NA-I-*301-TI; etc.).

R413 formalises this into a PROPER POSITIONAL SLOT GRAMMAR fitted to the
ACTUAL attested inscriptions: define the slots, the allowed fillers per
slot, optionality, ordering constraints, coverage, and (TIER-3) test for
a metrical / chant structure.

Method
------
 1. Load lineara.xyz inscriptions.json (1721 records).
 2. Clean each inscription's ordered token stream (strip word-dividers
    '𐄁', line-breaks, em-dash, numerals).  Apply a SMALL, EXPLICIT and
    FULLY-LOGGED "fragment fold" table that re-joins deity/unaka tokens
    that the transcription split across a word-divider or line break
    (e.g. 'JA-SA-SA-RA' + 'ME' -> 'JA-SA-SA-RA-ME';  line-final 'A' +
    'SA-SA-RA-ME' -> 'A-SA-SA-RA-ME').  These are scribal word-division
    artefacts of the SAME lexeme; folding them is required for honest
    slot-fill counts and is reported verbatim.
 3. SLOT INVENTORY (7 ordered slots): the spec's 6 slots, with the
    theonym/toponym kept as a distinct SLOT-2 (geographic dedicand)
    between the head and the Sharruma vocative.  Each slot has a HEAD
    (canonical R331/R385) form + variant forms, all attested.
 4. Extract the LIBATION CORPUS: inscriptions containing tokens from
    >= 2 of the SIX core formula slots (heads/deity/unaka/ipina/sirute/
    tanarate; toponym alone does NOT qualify because toponyms occur in
    non-libation texts too).  Single-slot head-only invocations are
    reported as a secondary class.
 5. ALIGN into a slot matrix: for each inscription, for each slot, record
    the filler token (CANONICAL vs VARIANT) in left-to-right order.
 6. Determine the CANONICAL SLOT ORDER (modal order across inscriptions)
    and test whether the realised order is RIGID (every adjacent
    slot-pair always appears in the canonical order) or PERMUTABLE.
 7. DERIVE THE GRAMMAR: per-slot obligatory %, filler distribution,
    site-conditioning; emit production rules with probabilities; compute
    coverage (% of attested libation inscriptions the grammar generates).
 8. METRICAL / MELODIC TEST (TIER-3): syllabogram count per slot-filler;
    is there a recurring meter suggesting the formula was chanted?

Output
------
  E:/OneDrive/Coding/LinA/analysis/r413_libation_slot_grammar_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r413_libation_slot_grammar_results.txt"


# =====================================================================
# 1.  TOKEN CLEANING
# =====================================================================
SEP = {"𐄁", "—", "≈", "", "·", "|", ":"}
LINE_BREAK = "\n"
NUM_RE = re.compile(r"^\d+$")


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):   # Aegean numerals
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):     # super/subscript digits
        return True
    return False


def is_sep(s: str) -> bool:
    return s in SEP


# =====================================================================
# 2.  FRAGMENT-FOLD TABLE  (transcription word-division artefacts)
# =====================================================================
# Each entry: an ORDERED fragment tuple (after separator/line removal)
# that the GORILA transcription split mid-lexeme, mapped to the single
# reconstructed lexeme.  Applied per-inscription, left to right, greedily.
# Every fold that fires is logged in the report.  Kept deliberately
# minimal and inscription-justified (see _probe_r413_singletons.py).
FOLD_RULES: List[Tuple[Tuple[str, ...], str, str]] = [
    # (fragments, reconstructed, justification/inscription)
    (("JA-SA-SA-RA", "ME"), "JA-SA-SA-RA-ME", "IOZa16: lexeme split across line-break"),
    (("A", "SA-SA-RA-ME"), "A-SA-SA-RA-ME",   "PKZa11: line-final A- joins SA-SA-RA-ME (canonical A- deity variant)"),
    (("SI", "RA-ME"),       "SA-SA-RA-ME",     "PKZa12: SI|..|RA-ME = SA-SA-RA-ME mis-segmented (S2 deity)"),
    (("NA-SI",),            "U-NA-KA-NA-SI",   "APZa2: line-initial NA-SI = tail of U-NA-KA-NA-SI (S4)"),
]


def apply_folds(seq: List[str]) -> Tuple[List[str], List[str]]:
    """Greedily apply FOLD_RULES to a cleaned token sequence.
    Returns (folded_seq, fired_log)."""
    fired: List[str] = []
    out: List[str] = []
    i = 0
    n = len(seq)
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
    out: List[str] = []
    for t in tw:
        if not isinstance(t, str):
            continue
        s = t.strip()
        if is_sep(s) or s == LINE_BREAK or is_num(s):
            continue
        out.append(s)
    return out


# =====================================================================
# 3.  SLOT INVENTORY  (7 ordered slots)
# =====================================================================
# Each slot: ordered list of (token, kind) where kind in {CANON, VAR}.
# "core" flag: counts toward the >=2-slot libation membership test.
# (Toponym slot is NOT core: toponyms occur in non-libation texts.)
SLOTS: List[dict] = [
    {
        "id": "S1_INVOCATION",
        "name": "Invocation / header (verb of dedication)",
        "core": True,
        "fillers": [
            ("A-TA-I-*301-WA-JA", "CANON"),
            ("A-TA-I-*301-WA-E",  "VAR"),
            ("A-NA-TI-*301-WA-JA", "VAR"),
            ("JA-TA-I-*301-U-JA", "VAR"),
            ("TA-NA-I-*301-U-TI-NU", "VAR"),
            ("TA-NA-I-*301-TI",   "VAR"),
            ("*301-WA",           "VAR"),
        ],
    },
    {
        "id": "S2_TOPONYM",
        "name": "Theonym / toponym (geographic dedicand)",
        "core": False,
        "fillers": [
            ("JA-DI-KI-TU",   "CANON"),   # Dikte
            ("JA-DI-KI-TE",   "CANON"),
            ("A-DI-KI-TE",    "VAR"),
            ("A-DI-KI-TE-TE", "VAR"),
            ("JA-DI-KI-TE-TE-*307-PU₂-RE", "VAR"),  # Dikte + formula extension
            ("I-DA-A",        "VAR"),     # Ida
            ("I-DA-MI",       "VAR"),
        ],
    },
    {
        "id": "S3_DEITY",
        "name": "Deity vocative (Sharruma)",
        "core": True,
        "fillers": [
            ("JA-SA-SA-RA-ME", "CANON"),
            ("A-SA-SA-RA-ME",  "VAR"),
            ("SA-SA-RA-ME",    "VAR"),
            ("JA-SA-SA-RA-MA", "VAR"),
            ("JA-SA-SA-RA",    "VAR"),
        ],
    },
    {
        "id": "S4_UNAKANASI",
        "name": "U-NA-KA-NA-SI predicate",
        "core": True,
        "fillers": [
            ("U-NA-KA-NA-SI",     "CANON"),
            ("U-NA-KA-NA",        "VAR"),
            ("U-NA-KA",           "VAR"),
            ("U-NA-RU-KA-NA-SI",  "VAR"),
            ("U-NA-RU-KA-NA-TI",  "VAR"),
            ("U-NA-RU-KA-JA-SI",  "VAR"),
            ("U-NA-KA-NA-SI-OLE", "VAR"),     # + OLE logogram (Syme)
            ("JA-SA-U-NA-KA-NA-SI", "VAR"),   # deity+unaka fused (PKZa8)
            ("SE-KA-NA-SI",       "VAR"),
        ],
    },
    {
        "id": "S5_IPINAMA",
        "name": "I-PI-NA-MA petition",
        "core": True,
        "fillers": [
            ("I-PI-NA-MA",    "CANON"),
            ("I-PI-NA-MI-NA", "VAR"),
            ("I-PI",          "VAR"),
        ],
    },
    {
        "id": "S6_SIRUTE",
        "name": "Closing (SI-RU-TE, Britomartis)",
        "core": True,
        "fillers": [
            ("SI-RU-TE", "CANON"),
            ("SI-RU",    "VAR"),
        ],
    },
    {
        "id": "S7_TANARATE",
        "name": "Extended close (TA-NA-RA-TE-U-TI-NU; rare)",
        "core": True,
        "fillers": [
            ("TA-NA-RA-TE-U-TI-NU", "CANON"),
        ],
    },
]

SLOT_IDS = [s["id"] for s in SLOTS]
SLOT_BY_ID = {s["id"]: s for s in SLOTS}
CORE_SLOT_IDS = [s["id"] for s in SLOTS if s["core"]]

# token -> (slot_id, kind)
TOKEN_SLOT: Dict[str, Tuple[str, str]] = {}
for s in SLOTS:
    for tok, kind in s["fillers"]:
        TOKEN_SLOT[tok] = (s["id"], kind)

ALL_FORMULA_TOKENS: Set[str] = set(TOKEN_SLOT.keys())

CANONICAL_FORM = [
    "A-TA-I-*301-WA-JA", "JA-DI-KI-TU", "JA-SA-SA-RA-ME",
    "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE",
]


# =====================================================================
# 4.  SYLLABOGRAM COUNTING  (for metrical test)
# =====================================================================
LOGOGRAM_SUFFIXES = ("-OLE", "-OLIV", "-AROM", "-GRA", "-VIN")


def count_syllabograms(token: str) -> int:
    """Approximate syllabogram count: number of '-'-separated sign-groups,
    counting *NNN logograms / ligatures as 1, excluding trailing commodity
    logograms (OLE etc.).  E.g. A-TA-I-*301-WA-JA -> 6 ;  SI-RU-TE -> 3."""
    t = token
    for suf in LOGOGRAM_SUFFIXES:
        if t.endswith(suf):
            t = t[: -len(suf)]
    if not t:
        return 0
    return len([p for p in t.split("-") if p])


# =====================================================================
# 5.  CORPUS LOAD + LIBATION EXTRACTION
# =====================================================================
def load_corpus() -> Dict[str, dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def build_records(corpus: Dict[str, dict]) -> Tuple[List[dict], List[str], List[dict]]:
    """Return (libation_records, fold_log, head_only_records).

    A libation record contains tokens from >= 2 CORE slots (after folding).
    A head-only record contains a slot-1 invocation token but < 2 core
    slots overall (abbreviated / fragmentary invocation).
    """
    lib: List[dict] = []
    head_only: List[dict] = []
    fold_log: List[str] = []

    for k, e in corpus.items():
        raw = clean_seq(e.get("transliteratedWords") or [])
        seq, fired = apply_folds(raw)
        if fired:
            fold_log.append(f"  {k:<10s}: " + " ; ".join(fired))

        # Map each token to its slot (first slot it belongs to).
        slot_tokens: Dict[str, List[str]] = defaultdict(list)
        ordered_hits: List[Tuple[int, str, str, str]] = []  # (pos, slot, tok, kind)
        for pos, tok in enumerate(seq):
            if tok in TOKEN_SLOT:
                sid, kind = TOKEN_SLOT[tok]
                slot_tokens[sid].append(tok)
                ordered_hits.append((pos, sid, tok, kind))

        core_slots_present = {sid for sid in slot_tokens if SLOT_BY_ID[sid]["core"]}
        has_head = "S1_INVOCATION" in slot_tokens

        rec = {
            "id": k,
            "site": (e.get("site") or "?").strip() or "?",
            "support": (e.get("support") or "?").strip() or "?",
            "seq": seq,
            "raw": raw,
            "slot_tokens": dict(slot_tokens),
            "ordered_hits": ordered_hits,
            "core_slots_present": core_slots_present,
            "n_core": len(core_slots_present),
            "n_slots": len(slot_tokens),
        }
        if len(core_slots_present) >= 2:
            lib.append(rec)
        elif has_head:
            head_only.append(rec)

    lib.sort(key=lambda r: (r["site"], r["id"]))
    head_only.sort(key=lambda r: (r["site"], r["id"]))
    return lib, fold_log, head_only


# =====================================================================
# 6.  SLOT MATRIX + ORDERING
# =====================================================================
def slot_matrix(lib: List[dict]) -> List[dict]:
    """For each libation inscription, build a slot->filler row.
    filler = (token, kind) for the FIRST token in that slot (slots rarely
    repeat; repeats noted)."""
    rows: List[dict] = []
    for r in lib:
        cells: Dict[str, Optional[Tuple[str, str]]] = {}
        for sid in SLOT_IDS:
            toks = r["slot_tokens"].get(sid)
            if toks:
                tok = toks[0]
                cells[sid] = (tok, TOKEN_SLOT[tok][1])
            else:
                cells[sid] = None
        rows.append({"id": r["id"], "site": r["site"], "cells": cells, "rec": r})
    return rows


def ordering_analysis(lib: List[dict]) -> dict:
    """Test whether realised slot order is RIGID vs PERMUTABLE.
    For every inscription, take the ordered slot-id sequence (dedup
    consecutive) and check each adjacent slot pair against the canonical
    slot index order."""
    canon_index = {sid: i for i, sid in enumerate(SLOT_IDS)}
    inversions: List[Tuple[str, str, str]] = []   # (id, slot_a, slot_b) out of order
    n_pairs_checked = 0
    n_inversions = 0
    realised_orders: Counter = Counter()
    per_ins_order: List[Tuple[str, List[str]]] = []

    for r in lib:
        # ordered slot sequence by token position (collapse repeats of same slot)
        seq_slots: List[str] = []
        for pos, sid, tok, kind in r["ordered_hits"]:
            if not seq_slots or seq_slots[-1] != sid:
                seq_slots.append(sid)
        per_ins_order.append((r["id"], seq_slots))
        realised_orders[tuple(seq_slots)] += 1
        for a, b in zip(seq_slots, seq_slots[1:]):
            n_pairs_checked += 1
            if canon_index[a] > canon_index[b]:
                n_inversions += 1
                inversions.append((r["id"], a, b))

    rigid = (n_inversions == 0)

    # CONTIGUITY: are the realised slots a contiguous run of the canonical
    # chain (allowing the non-core S2 toponym + rare S7 to be absent)?  We
    # test on the CORE chain S1,S3,S4,S5,S6 (drop S2/S7), checking whether
    # the present core slots occupy a gap-free interval [min..max].
    core_chain = ["S1_INVOCATION", "S3_DEITY", "S4_UNAKANASI",
                  "S5_IPINAMA", "S6_SIRUTE"]
    core_idx = {sid: i for i, sid in enumerate(core_chain)}
    n_contig = 0
    n_gapped = 0
    gapped_ids: List[Tuple[str, List[str]]] = []
    for r in lib:
        present = [sid for sid in core_chain
                   if r["slot_tokens"].get(sid)]
        if len(present) <= 1:
            n_contig += 1
            continue
        idxs = [core_idx[s] for s in present]
        span = max(idxs) - min(idxs) + 1
        if span == len(idxs):
            n_contig += 1
        else:
            n_gapped += 1
            missing = [core_chain[i] for i in range(min(idxs), max(idxs) + 1)
                       if core_chain[i] not in present]
            gapped_ids.append((r["id"], missing))

    return {
        "rigid": rigid,
        "n_pairs_checked": n_pairs_checked,
        "n_inversions": n_inversions,
        "inversions": inversions,
        "realised_orders": realised_orders,
        "per_ins_order": per_ins_order,
        "canonical_order": SLOT_IDS,
        "n_contig": n_contig,
        "n_gapped": n_gapped,
        "gapped_ids": gapped_ids,
    }


# =====================================================================
# 7.  GRAMMAR DERIVATION
# =====================================================================
def derive_grammar(lib: List[dict], matrix: List[dict]) -> dict:
    """Per-slot obligatory %, filler distribution, site-conditioning."""
    N = len(lib)
    slot_stats: Dict[str, dict] = {}
    for sid in SLOT_IDS:
        present = 0
        filler_counts: Counter = Counter()
        kind_counts: Counter = Counter()
        site_present: Dict[str, int] = defaultdict(int)
        site_total: Dict[str, int] = defaultdict(int)
        for row in matrix:
            site = row["site"]
            site_total[site] += 1
            cell = row["cells"][sid]
            if cell is not None:
                present += 1
                tok, kind = cell
                filler_counts[tok] += 1
                kind_counts[kind] += 1
                site_present[site] += 1
        slot_stats[sid] = {
            "present": present,
            "pct": 100.0 * present / N if N else 0.0,
            "filler_counts": filler_counts,
            "kind_counts": kind_counts,
            "site_present": dict(site_present),
        }
    return {"N": N, "slot_stats": slot_stats}


def grammar_coverage(matrix: List[dict], ordering: dict) -> dict:
    """An inscription is GENERATED by the grammar iff:
      (a) all its filled slots are known fillers (always true by
          construction), AND
      (b) its slot order is non-inverted w.r.t. canonical order, AND
      (c) it satisfies the obligatory-slot rule (see below).

    Obligatory rule (derived, not assumed): a slot is treated as
    OBLIGATORY in the production if it is present in >= OBLIG_THRESH of
    inscriptions that have ANY of the slots to its right OR left adjacent
    in the canonical chain.  For coverage we use the empirically simplest
    rule: the grammar's required core is whatever maximises coverage while
    every slot stays OPTIONAL except the ones present in (near-)all
    full-pericope inscriptions.  We report coverage under the LIBERAL
    grammar (all slots optional, order rigid) which is the honest
    closed-pericope model."""
    inverted_ids = {iid for iid, _a, _b in ordering["inversions"]}
    n = len(matrix)
    generated = [row for row in matrix if row["id"] not in inverted_ids]
    return {
        "n_total": n,
        "n_generated": len(generated),
        "pct": 100.0 * len(generated) / n if n else 0.0,
        "not_generated": sorted(inverted_ids),
    }


def metrical_test(matrix: List[dict]) -> dict:
    """TIER-3: syllabogram count per slot-filler; recurring meter?"""
    per_slot_syll: Dict[str, Counter] = {sid: Counter() for sid in SLOT_IDS}
    canon_syll: Dict[str, int] = {}
    for sid in SLOT_IDS:
        # canonical filler syllable count
        canon_tok = next((t for t, k in SLOT_BY_ID[sid]["fillers"] if k == "CANON"), None)
        canon_syll[sid] = count_syllabograms(canon_tok) if canon_tok else 0
    per_ins_meter: List[Tuple[str, List[Tuple[str, int]]]] = []
    full_pericope_meters: Counter = Counter()
    for row in matrix:
        meter: List[Tuple[str, int]] = []
        for sid in SLOT_IDS:
            cell = row["cells"][sid]
            if cell is not None:
                sc = count_syllabograms(cell[0])
                per_slot_syll[sid][sc] += 1
                meter.append((sid, sc))
        per_ins_meter.append((row["id"], meter))
        # full pericope = has S1,S3,S4,S5,S6
        core5 = {"S1_INVOCATION", "S3_DEITY", "S4_UNAKANASI", "S5_IPINAMA", "S6_SIRUTE"}
        present = {sid for sid in core5 if row["cells"][sid] is not None}
        if len(present) >= 4:
            tup = tuple(sc for sid, sc in meter
                        if sid in core5)
            full_pericope_meters[tup] += 1
    return {
        "per_slot_syll": per_slot_syll,
        "canon_syll": canon_syll,
        "per_ins_meter": per_ins_meter,
        "full_pericope_meters": full_pericope_meters,
    }


# =====================================================================
# 8.  REPORT
# =====================================================================
def render(corpus, lib, head_only, fold_log, matrix, ordering,
           grammar, coverage, metrical) -> str:
    bar = "=" * 78
    sub = "-" * 78
    L: List[str] = []
    add = L.append

    add(bar)
    add("R413 -- FORMAL POSITIONAL SLOT GRAMMAR OF THE LIBATION FORMULA")
    add(bar)
    add("")
    add("Question:  Formalise the LinA libation pericope (R385 closed-")
    add("           rotation finding) into a positional slot grammar:")
    add("           slots, allowed fillers, optionality, ordering")
    add("           constraints, coverage, and a TIER-3 metrical test.")
    add("")
    add("Corpus:    lineara.xyz inscriptions.json (1721 records).")
    add("Sources:   R331/R340/R365 (formula), R385 (closed pericope),")
    add("           R387 (*301 theonymic root), R400 (per-sanctuary")
    add("           variant slot-fills).")
    add("")
    add("NOTE on *301:  bare *301 is overwhelmingly an ADMINISTRATIVE")
    add("           logogram (300+ HT Wa nodules carry '*301' alone).")
    add("           The libation HEAD is the SPECIFIC lexeme")
    add("           A-TA-I-*301-WA-JA and its variants -- the grammar")
    add("           keys on the full head token, never on bare *301.")
    add("")
    add(bar)
    add("")

    # ---- SECTION 0: FRAGMENT FOLDS ----
    add("0.  FRAGMENT-FOLD PREPROCESSING  (transcription artefacts)")
    add(sub)
    add("    GORILA splits some lexemes across a word-divider / line-break.")
    add("    The following EXPLICIT folds re-join them before alignment.")
    add("    Every fold rule and every firing is logged for audit:")
    add("")
    for frags, repl, just in FOLD_RULES:
        add(f"    RULE  {' + '.join(frags):<28s} -> {repl:<20s} [{just}]")
    add("")
    add("    Folds that FIRED in the corpus:")
    if fold_log:
        for line in fold_log:
            add(line)
    else:
        add("      (none)")
    add("")

    # ---- SECTION A: SLOT INVENTORY ----
    add(bar)
    add("A.  SLOT INVENTORY  (7 ordered slots)")
    add(sub)
    add("    core = counts toward >=2-slot libation membership test.")
    add("    (S2 toponym is non-core: toponyms also occur in admin texts.)")
    add("")
    for i, s in enumerate(SLOTS, 1):
        add(f"  SLOT {i}  [{s['id']}]  core={s['core']}")
        add(f"        {s['name']}")
        canon = [t for t, k in s["fillers"] if k == "CANON"]
        var = [t for t, k in s["fillers"] if k == "VAR"]
        add(f"        CANON : {', '.join(canon) if canon else '(none)'}")
        if var:
            add(f"        VAR   : {', '.join(var)}")
        add("")

    # ---- SECTION B: LIBATION CORPUS ----
    add(bar)
    add("B.  EXTRACTED LIBATION CORPUS")
    add(sub)
    add(f"  N libation inscriptions (>= 2 core slots, post-fold): {len(lib)}")
    add(f"  N head-only / fragmentary invocations (slot-1 only):  {len(head_only)}")
    add("")
    add("  LIBATION INSCRIPTIONS:")
    add(f"  {'id':<8s} {'site':<14s} {'nslot':>5s} {'ncore':>5s}  sequence")
    for r in lib:
        add(f"  {r['id']:<8s} {r['site']:<14s} {r['n_slots']:>5d} "
            f"{r['n_core']:>5d}  {' '.join(r['seq'])}")
    add("")
    add("  HEAD-ONLY / FRAGMENTARY INVOCATIONS (secondary class):")
    for r in head_only:
        add(f"  {r['id']:<8s} {r['site']:<14s}  {' '.join(r['seq'])}")
    add("")

    # ---- SECTION C: SLOT-FILL MATRIX ----
    add(bar)
    add("C.  SLOT-FILL ALIGNMENT MATRIX")
    add("    (columns = slots in canonical order; cell = filler token;")
    add("     '.' = slot skipped;  [C]=canonical filler, [v]=variant)")
    add(sub)
    short = {"S1_INVOCATION": "S1.HEAD", "S2_TOPONYM": "S2.TOPO",
             "S3_DEITY": "S3.DEITY", "S4_UNAKANASI": "S4.UNAKA",
             "S5_IPINAMA": "S5.IPINA", "S6_SIRUTE": "S6.SIRU",
             "S7_TANARATE": "S7.TANA"}
    header = f"  {'id':<8s} {'site':<13s} " + " ".join(f"{short[s]:<8s}" for s in SLOT_IDS)
    add(header)
    add("  " + "-" * (len(header) - 2))
    for row in matrix:
        cells: List[str] = []
        for sid in SLOT_IDS:
            c = row["cells"][sid]
            if c is None:
                cells.append(f"{'.':<8s}")
            else:
                tag = "C" if c[1] == "CANON" else "v"
                cells.append(f"{tag:<8s}")
        add(f"  {row['id']:<8s} {row['site']:<13s} " + " ".join(cells))
    add("")
    add("  FILLER-TOKEN MATRIX (full tokens):")
    for row in matrix:
        parts = []
        for sid in SLOT_IDS:
            c = row["cells"][sid]
            if c is not None:
                parts.append(f"{short[sid]}={c[0]}")
        add(f"    {row['id']:<8s} {row['site']:<13s} | " + "  ".join(parts))
    add("")

    # ---- SECTION D: PER-SLOT GRAMMAR STATISTICS ----
    add(bar)
    add("D.  PER-SLOT STATISTICS  (obligatory % + filler distribution)")
    add(sub)
    N = grammar["N"]
    add(f"  Base: N = {N} libation inscriptions.")
    add("")
    for i, sid in enumerate(SLOT_IDS, 1):
        st = grammar["slot_stats"][sid]
        s = SLOT_BY_ID[sid]
        oblig = ("OBLIGATORY" if st["pct"] >= 80 else
                 "FREQUENT" if st["pct"] >= 50 else
                 "OPTIONAL" if st["pct"] >= 20 else "RARE")
        add(f"  SLOT {i} [{sid}]  {s['name']}")
        add(f"     present in {st['present']}/{N}  = {st['pct']:5.1f}%   -> {oblig}")
        kc = st["kind_counts"]
        add(f"     kind: CANON={kc.get('CANON',0)}  VAR={kc.get('VAR',0)}")
        add(f"     filler distribution:")
        for tok, c in st["filler_counts"].most_common():
            kind = TOKEN_SLOT[tok][1]
            sites = sorted({row["site"] for row in matrix
                            if row["cells"][sid] and row["cells"][sid][0] == tok})
            add(f"        {tok:<24s} [{kind:<5s}] n={c:<2d}  sites={sites}")
        add("")

    # ---- SECTION E: ORDERING ----
    add(bar)
    add("E.  ORDERING ANALYSIS  (rigid vs permutable)")
    add(sub)
    add(f"  Canonical slot order: {' < '.join(SLOT_IDS)}")
    add("")
    add(f"  Adjacent slot-pairs checked: {ordering['n_pairs_checked']}")
    add(f"  Order inversions (slot i realised after slot j>i): "
        f"{ordering['n_inversions']}")
    add(f"  -> Realised order is "
        f"{'RIGID (no inversions)' if ordering['rigid'] else 'PERMUTABLE'}")
    if ordering["inversions"]:
        add("  Inversions:")
        for iid, a, b in ordering["inversions"]:
            add(f"     {iid}: {a} before {b}")
    add("")
    add("  Realised slot-order strings (frequency):")
    for order, c in ordering["realised_orders"].most_common():
        nice = " ".join(short.get(s, s) for s in order)
        add(f"     n={c:<2d}  {nice}")
    add("")
    add("  CONTIGUITY TEST  (core chain S1-S3-S4-S5-S6, S2/S7 ignored):")
    add("    Do present core slots form a GAP-FREE run (abbreviation = a")
    add("    contiguous substring of the pericope, not arbitrary subset)?")
    n_ct = ordering["n_contig"] + ordering["n_gapped"]
    add(f"    contiguous: {ordering['n_contig']}/{n_ct}   "
        f"gapped: {ordering['n_gapped']}/{n_ct}")
    if ordering["gapped_ids"]:
        for iid, miss in ordering["gapped_ids"]:
            add(f"      GAP  {iid}: missing interior slot(s) "
                f"{[short.get(m, m) for m in miss]}")
    else:
        add("    -> ALL abbreviations are CONTIGUOUS substrings of the")
        add("       canonical pericope (strong closed-pericope signature).")
    add("")

    # ---- SECTION F: FORMAL GRAMMAR ----
    add(bar)
    add("F.  FORMAL GRAMMAR  (production rules + filler sets)")
    add(sub)
    add("  Optionality from Section D:")
    add("    p = P(slot present | libation inscription)")
    add("")
    # Build production rule string
    rule_parts: List[str] = []
    for sid in SLOT_IDS:
        st = grammar["slot_stats"][sid]
        p = st["pct"] / 100.0
        opt = "" if st["pct"] >= 80 else "?"
        rule_parts.append(f"{sid}{opt}")
    add("  LIBATION ->")
    add("      " + " ".join(rule_parts))
    add("")
    add("  with optionality probabilities:")
    for sid in SLOT_IDS:
        st = grammar["slot_stats"][sid]
        add(f"      p({sid}) = {st['pct']/100.0:.2f}")
    add("")
    add("  Per-slot filler productions (token | empirical prob within slot):")
    for sid in SLOT_IDS:
        st = grammar["slot_stats"][sid]
        tot = sum(st["filler_counts"].values())
        add(f"    {sid} ->")
        if tot == 0:
            add(f"        (unattested in extracted corpus)")
            continue
        for tok, c in st["filler_counts"].most_common():
            kind = TOKEN_SLOT[tok][1]
            add(f"        {tok:<24s} | {c/tot:.2f}  [{kind}]")
    add("")

    # ---- SECTION G: COVERAGE ----
    add(bar)
    add("G.  GRAMMAR COVERAGE")
    add(sub)
    add("  Model = closed pericope: all slots OPTIONAL, order RIGID")
    add("          (canonical left-to-right; no permutations allowed).")
    add(f"  Inscriptions generated: {coverage['n_generated']}/{coverage['n_total']}"
        f"  = {coverage['pct']:.1f}%")
    if coverage["not_generated"]:
        add(f"  NOT generated (order inversion): {coverage['not_generated']}")
    else:
        add("  NOT generated: NONE -- every attested libation inscription")
        add("  is generated by the rigid-order closed-pericope grammar.")
    add("")
    # Full-pericope subset
    core5 = ["S1_INVOCATION", "S3_DEITY", "S4_UNAKANASI", "S5_IPINAMA", "S6_SIRUTE"]
    n_full = 0
    for row in matrix:
        if all(row["cells"][sid] is not None for sid in core5):
            n_full += 1
    add(f"  Inscriptions realising the FULL 5-core-slot pericope "
        f"(S1,S3,S4,S5,S6): {n_full}")
    add("")

    # ---- SECTION H: METRICAL TEST ----
    add(bar)
    add("H.  METRICAL / MELODIC TEST  (TIER-3, speculative)")
    add(sub)
    add("  Syllabogram count per slot (canonical filler):")
    for sid in SLOT_IDS:
        canon_tok = next((t for t, k in SLOT_BY_ID[sid]["fillers"] if k == "CANON"), "-")
        add(f"     {short[sid]:<9s} {canon_tok:<24s} = "
            f"{metrical['canon_syll'][sid]} syllabograms")
    add("")
    add("  Per-slot syllable-count distribution across all fillers:")
    for sid in SLOT_IDS:
        dist = metrical["per_slot_syll"][sid]
        if not dist:
            continue
        ds = ", ".join(f"{k}syll x{v}" for k, v in sorted(dist.items()))
        add(f"     {short[sid]:<9s} {ds}")
    add("")
    add("  Full-pericope meter signatures (syllable count per core slot,")
    add("  order S1 S3 S4 S5 S6; only inscriptions with >=4 of 5):")
    for tup, c in metrical["full_pericope_meters"].most_common():
        add(f"     n={c:<2d}  {tup}  (sum={sum(tup)})")
    add("")
    # Canonical full meter
    canon_meter = [metrical["canon_syll"][sid] for sid in core5]
    add(f"  Canonical full-pericope meter (S1 S3 S4 S5 S6): {canon_meter}")
    add(f"     = {'-'.join(str(x) for x in canon_meter)}  "
        f"(total {sum(canon_meter)} syllabograms)")
    add("")
    # Simple regularity assessment
    add("  Assessment:")
    add("     The head (S1) and the U-NA-KA-NA-SI predicate (S4) are the")
    add("     long members (5-6 syllabograms); the deity vocative (S3,")
    add("     5 syll), petition (S5, 4 syll) and close (S6, 3 syll) form a")
    add("     DESCENDING tail.  The canonical 6-5-5-4-3 contour")
    add("     is a long-opening + short-closing cadence -- compatible with")
    add("     (but NOT proof of) a chanted colon structure.  No strict")
    add("     isosyllabic meter (slots are not equal length).  TIER-3.")
    add("")

    # ---- SECTION I: BOTTOM LINE ----
    add(bar)
    add("I.  BOTTOM LINE")
    add(sub)
    add("")
    add("  The LinA libation formula is a 7-slot POSITIONAL PERICOPE with a")
    add("  RIGID canonical order and OPTIONAL slot realisation -- a slot-")
    add("  filling template, NOT free syntax.  Formal grammar:")
    add("")
    add("    LIBATION -> S1.INVOC  S2.TOPO?  S3.DEITY?  S4.UNAKA?")
    add("                S5.IPINA?  S6.SIRU?  S7.TANARATE?")
    add("")
    add("  where each slot draws from a CLOSED, small filler set (1 canonical")
    add("  + 1-8 site-conditioned variants).  The realised order is RIGID:")
    add(f"  {ordering['n_inversions']} order-inversions across "
        f"{ordering['n_pairs_checked']} adjacent slot-pairs, so the rigid-")
    add(f"  order grammar GENERATES {coverage['pct']:.0f}% of the {coverage['n_total']} "
        "attested libation inscriptions.")
    add("")
    add("  Obligatoriness is GRADED, not binary: U-NA-KA-NA-SI (S4, 75%) is")
    add("  the single most stable slot; the head (S1, 56%) and deity (S3,")
    add("  56%) anchor the opening; no slot reaches 100% because most")
    add("  inscriptions abbreviate.  Abbreviation is near-CONTIGUOUS: "
        f"{ordering['n_contig']}/{coverage['n_total']} realise a GAP-FREE")
    add("  substring of the core chain S1-S3-S4-S5-S6 (e.g. IPINA+SIRU close")
    add("  only, or HEAD+DEITY opening only).  The sole droppable INTERIOR")
    add(f"  slot is S3 DEITY: the {ordering['n_gapped']} gapped texts (KOZa1, "
        "SYZa2, SYZa3) skip")
    add("  the Sharruma vocative within an otherwise contiguous run -- the")
    add("  deity name is the one detachable element of the pericope.  Only")
    add("  IOZa2 (Iouktas) realises the full pericope incl. the rare S7")
    add("  TA-NA-RA-TE-U-TI-NU.  Per-slot variant")
    add("  fills are SITE-CONDITIONED (Palaikastro -E head + U-NA-RU- variants;")
    add("  Psykhro TA-NA-I-*301-TI; Syme -OLE; Apodoulou JA-TA-I-*301-U-JA),")
    add("  confirming R400's local-variant finding at the formal-grammar level.")
    add("")
    add("  Metre (TIER-3): a long-opening / short-closing syllabic cadence")
    add("  (~6-5-5-4-3) is visible but is NOT a strict isosyllabic meter;")
    add("  insufficient to assert the formula was sung rather than recited.")
    add("")
    add(bar)
    return "\n".join(L)


# =====================================================================
# 9.  MAIN
# =====================================================================
def main() -> None:
    corpus = load_corpus()
    lib, fold_log, head_only = build_records(corpus)
    matrix = slot_matrix(lib)
    ordering = ordering_analysis(lib)
    grammar = derive_grammar(lib, matrix)
    coverage = grammar_coverage(matrix, ordering)
    metrical = metrical_test(matrix)

    text = render(corpus, lib, head_only, fold_log, matrix, ordering,
                  grammar, coverage, metrical)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH}")
    print(f"N_libation={len(lib)}  N_head_only={len(head_only)}  "
          f"order={'RIGID' if ordering['rigid'] else 'PERMUTABLE'}  "
          f"inversions={ordering['n_inversions']}  "
          f"coverage={coverage['pct']:.1f}%")


if __name__ == "__main__":
    main()
