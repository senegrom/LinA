#!/usr/bin/env python3
"""R628: recurring word types in held-out gaps of the ordered cult formula.

Anchors are fixed from r623 before candidate inspection.  Candidate words
are tested for concentration in an anchor-bounded interval by permuting
non-anchor positions within each document.  A second physical-artifact
split requires the same modal interval on unseen objects.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_TXT = ROOT / "analysis/r628_formula_gap_induction_results.txt"
OUT_JSON = ROOT / "reports/r628/formula_gap_induction.json"
OUT_TSV = ROOT / "reports/r628/formula_gap_candidates.tsv"
N_PERM = 200_000
SEED = 628_2026
ORDER = ("S1", "S3", "S4", "S5", "S6")
FROZEN_ORDERED_DOCS = frozenset({
    "APZA2", "IOZA15", "IOZA16", "IOZA2", "IOZA6", "IOZA9", "KOZA1",
    "PKZA11", "PKZA12", "PKZA27", "PKZA8", "PSZA2", "SYZA2", "SYZA3",
    "TLZA1", "VRYZA1",
})
UNKNOWN_SITE_LABELS = frozenset({
    "?", "N/A", "NA", "NONE", "NOT RECORDED", "UNKNOWN",
    "UNKNOWN SITE", "UNK", "UNRECORDED", "UNSPECIFIED",
})

spec = importlib.util.spec_from_file_location("r625", ROOT / "analysis/r625_suffix_paradigm_network.py")
if spec is None or spec.loader is None:
    raise RuntimeError("Cannot import r625")
r625 = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = r625
spec.loader.exec_module(r625)

def pieces(token: str):
    value = r625.split_word(token)
    return value or ()

def ends_with(seq, suffix):
    return len(seq) >= len(suffix) and tuple(seq[-len(suffix):]) == tuple(suffix)

def known_site_names(values):
    return sorted({
        str(value).strip().upper()
        for value in values
        if value is not None
        and str(value).strip()
        and str(value).strip().upper() not in UNKNOWN_SITE_LABELS
    })

def unique_mode(counts: Counter):
    ordered = counts.most_common(2)
    if not ordered or (len(ordered) > 1 and ordered[0][1] == ordered[1][1]):
        return None
    return ordered[0][0]

def family(token: str) -> str | None:
    if token == "U-NA-KA-NA-SI-OLE":
        # Frozen r623 segmentation for SY Za 2; retain it as an anchor while
        # keeping logogram-bearing forms out of the candidate inventory.
        return "S4"
    p = pieces(token)
    if not p:
        return None
    if "*301" in p and ("I" in p or ends_with(p, ("WA", "JA"))):
        return "S1"
    if ends_with(p, ("SA", "SA", "RA", "ME")) or p == ("JA", "SA", "SA", "RA"):
        # IO Za 16 divides the frozen S3 form as JA-SA-SA-RA | ME.
        return "S3"
    if p[:2] == ("I", "PI"):
        return "S5"
    if p[:2] == ("SI", "RU"):
        return "S6"
    if p[:2] == ("U", "NA") or ends_with(p, ("KA", "NA", "SI")) or ends_with(p, ("NA", "SI")):
        return "S4"
    return None

def artifact_fold(value: str) -> int:
    return int(hashlib.sha256(value.encode()).hexdigest()[:12], 16) % 2

def ordered_document(record):
    lexical = []
    for i, token in enumerate(record.tokens):
        anchor_family = family(token)
        if r625.split_word(token) or anchor_family:
            lexical.append((i, token, anchor_family))
    anchors = [(rank, i, token) for i, token, fam in lexical if fam for rank in [ORDER.index(fam)]]
    by_rank = defaultdict(list)
    for rank, i, token in anchors:
        by_rank[rank].append((i, token))
    # Use one unambiguous occurrence per family and require at least two.
    if sum(len(v) == 1 for v in by_rank.values()) < 2 or any(len(v) > 1 for v in by_rank.values()):
        return None
    selected = sorted((rank, vals[0][0], vals[0][1]) for rank, vals in by_rank.items())
    if any(selected[i][1] >= selected[i + 1][1] for i in range(len(selected) - 1)):
        return None
    return lexical, selected

def interval_for(position: int, selected):
    left = "START"
    right = "END"
    for rank, anchor_pos, _ in selected:
        if anchor_pos < position:
            left = ORDER[rank]
        elif anchor_pos > position:
            right = ORDER[rank]
            break
    return f"{left}>{right}"

def bh(rows, pkey, qkey):
    order = sorted(range(len(rows)), key=lambda i: rows[i][pkey])
    m = len(rows)
    q = [1.0] * m
    running = 1.0
    for reverse_rank, idx in enumerate(reversed(order), 1):
        rank = m - reverse_rank + 1
        running = min(running, rows[idx][pkey] * m / rank)
        q[idx] = min(1.0, running)
    for row, value in zip(rows, q):
        row[qkey] = value

def main():
    records, diagnostics = r625.load_records()
    docs = []
    candidate_occ = defaultdict(list)
    for record in records:
        parsed = ordered_document(record)
        if not parsed:
            continue
        lexical, selected = parsed
        anchor_positions = {pos for _, pos, _ in selected}
        anchors = {ORDER[rank] for rank, _, _ in selected}
        candidates = []
        for pos, token, fam in lexical:
            if pos in anchor_positions or fam:
                continue
            p = pieces(token)
            if not p:
                continue
            interval = interval_for(pos, selected)
            item = {"word": token, "position": pos, "interval": interval}
            candidates.append(item)
            candidate_occ[token].append({
                "doc": record.doc, "artifact": record.artifact, "site": record.site,
                "interval": interval, "fold": artifact_fold(record.artifact),
            })
        docs.append({
            "doc": record.doc, "artifact": record.artifact, "site": record.site,
            "anchors": sorted(anchors, key=ORDER.index),
            "selected": selected, "candidates": candidates,
        })

    observed_ordered_docs = {doc["doc"] for doc in docs}
    if observed_ordered_docs != FROZEN_ORDERED_DOCS:
        raise RuntimeError(
            "r623 ordered-formula calibration failed: "
            f"missing={sorted(FROZEN_ORDERED_DOCS - observed_ordered_docs)}, "
            f"extra={sorted(observed_ordered_docs - FROZEN_ORDERED_DOCS)}"
        )

    eligible = {
        word: occs for word, occs in candidate_occ.items()
        if len({o["artifact"] for o in occs}) >= 2
    }
    observed = {}
    for word, occs in eligible.items():
        counts = Counter(o["interval"] for o in occs)
        modal, modal_n = counts.most_common(1)[0]
        folds = {fold: Counter(o["interval"] for o in occs if o["fold"] == fold) for fold in (0, 1)}
        modal_fold = {fold: unique_mode(fold_counts) for fold, fold_counts in folds.items()}
        raw_sites = sorted({o["site"] for o in occs})
        known_sites = known_site_names(raw_sites)
        observed[word] = {
            "occurrences": len(occs),
            "artifacts": len({o["artifact"] for o in occs}),
            "sites": len(known_sites),
            "site_names": known_sites,
            "raw_site_names": raw_sites,
            "interval_counts": dict(counts),
            "modal_interval": modal,
            "modal_count": modal_n,
            "concentration": modal_n / len(occs),
            "fold_modal": modal_fold,
            "fold_replication": modal_fold[0] is not None and modal_fold[0] == modal_fold[1],
            "documents": sorted({o["doc"] for o in occs}),
        }

    # Within-document randomisation: anchors and candidate word multisets
    # stay fixed; only candidate words are assigned to the observed gap
    # positions. This preserves formula length, damage, and anchor pattern.
    rng = random.Random(SEED)
    ge = Counter()
    for _ in range(N_PERM):
        perm_occ = defaultdict(list)
        for doc in docs:
            words = [item["word"] for item in doc["candidates"]]
            intervals = [item["interval"] for item in doc["candidates"]]
            rng.shuffle(words)
            for word, interval in zip(words, intervals):
                if word in eligible:
                    perm_occ[word].append(interval)
        for word, obs in observed.items():
            values = perm_occ.get(word, [])
            if values:
                score = Counter(values).most_common(1)[0][1]
                if score >= obs["modal_count"]:
                    ge[word] += 1
    rows = []
    for word, obs in observed.items():
        row = {"word": word, **obs}
        row["p_interval"] = (ge[word] + 1) / (N_PERM + 1)
        rows.append(row)
    bh(rows, "p_interval", "q_interval")
    for row in rows:
        row["slot_gate"] = (
            row["q_interval"] < .05
            and row["artifacts"] >= 3
            and row["sites"] >= 2
            and row["fold_replication"]
            and row["concentration"] >= .75
        )
    rows.sort(key=lambda r: (not r["slot_gate"], r["q_interval"], -r["artifacts"], r["word"]))
    payload = {
        "corpus": diagnostics,
        "ordered_documents": len(docs),
        "eligible_candidate_types": len(rows),
        "permutations": N_PERM,
        "anchor_order": ORDER,
        "rows": rows,
        "slot_candidates": [r["word"] for r in rows if r["slot_gate"]],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "ROUND r628 — HELD-OUT RITUAL FORMULA GAP INDUCTION",
        "=" * 78,
        "",
        "DESIGN",
        "-" * 78,
        "The r623 order S1 < S3 < S4 < S5 < S6 is fixed in advance.",
        "Non-anchor words recurring on at least two physical objects are tested for",
        "concentration in the same anchor-bounded gap. Candidate labels are permuted",
        "within documents while anchors, damage pattern, length, and word multiset stay",
        "fixed. The modal gap must repeat in both physical-artifact halves.",
        "",
        f"Ordered documents usable: {len(docs)}",
        f"Recurring candidate types tested: {len(rows)}",
        f"Within-document permutations: {N_PERM:,}",
        "",
        "TOP RESULTS",
        "-" * 78,
        "word                 occ art site modal gap      conc   p          q          split gate",
    ]
    for row in rows[:30]:
        lines.append(
            f"{row['word']:<20} {row['occurrences']:>3} {row['artifacts']:>3} {row['sites']:>4} "
            f"{row['modal_interval']:<14} {row['concentration']:.3f} "
            f"{row['p_interval']:.6g} {row['q_interval']:.6g} "
            f"{'yes' if row['fold_replication'] else 'no ':>5} {'PASS' if row['slot_gate'] else '-'}"
        )
    lines += ["", "VERDICT", "-" * 78]
    if payload["slot_candidates"]:
        lines.append("Words passing every slot-level gate: " + ", ".join(payload["slot_candidates"]))
        lines.append("A pass supports only an anchor-relative formula function; exact denotation and reading remain unknown.")
    else:
        lines.append("No recurring non-anchor word passes every interval, site, and held-out gate.")
    lines += [
        "Family recognition is deliberately conservative and must be checked against",
        "RILA-S1 facsimiles before any coverage promotion. Formula order cannot by itself",
        "identify subject, verb, deity, offering, case, or language family.",
    ]
    OUT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cols = ["word", "occurrences", "artifacts", "sites", "modal_interval", "modal_count", "concentration", "p_interval", "q_interval", "fold_replication", "slot_gate"]
    with OUT_TSV.open("w", encoding="utf-8") as handle:
        handle.write("\t".join(cols) + "\n")
        for row in rows:
            handle.write("\t".join(str(row[c]) for c in cols) + "\n")
    print(OUT_TXT.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
