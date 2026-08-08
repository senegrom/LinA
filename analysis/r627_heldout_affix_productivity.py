#!/usr/bin/env python3
"""R627: held-out analogical productivity of prefixes and suffixes.

An affix is useful only if stripping it from a genuinely unseen word form
recovers a stem independently attested in the training corpus.  The test
is performed by physical-artifact folds and leave-one-site-out, with
length/frequency-matched randomisation across the full affix inventory.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_TXT = ROOT / "analysis/r627_heldout_affix_productivity_results.txt"
OUT_JSON = ROOT / "reports/r627/heldout_affix_productivity.json"
OUT_TSV = ROOT / "reports/r627/affix_productivity.tsv"
N_PERM = 50_000
SEED = 627_2026

spec = importlib.util.spec_from_file_location("r625", ROOT / "analysis/r625_suffix_paradigm_network.py")
if spec is None or spec.loader is None:
    raise RuntimeError("Cannot import r625")
r625 = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = r625
spec.loader.exec_module(r625)

def fold_for(artifact: str, n: int = 5) -> int:
    return int(hashlib.sha256(artifact.encode()).hexdigest()[:12], 16) % n

def freq_bin(n: int) -> int:
    if n <= 1: return 1
    if n == 2: return 2
    if n <= 4: return 3
    if n <= 9: return 4
    return 5

def stem_of(pieces: tuple[str, ...], orientation: str) -> tuple[str, ...]:
    return pieces[:-1] if orientation == "suffix" else pieces[1:]

def affix_of(pieces: tuple[str, ...], orientation: str) -> str:
    return pieces[-1] if orientation == "suffix" else pieces[0]

def analogous(stem: tuple[str, ...], orientation: str, train_lexicon: set[tuple[str, ...]]) -> bool:
    if stem in train_lexicon:
        return True
    if orientation == "suffix":
        return any(len(word) == len(stem) + 1 and word[:-1] == stem for word in train_lexicon)
    return any(len(word) == len(stem) + 1 and word[1:] == stem for word in train_lexicon)

def build_type_data(records):
    occs = r625.build_occurrences(records)
    by_type = defaultdict(list)
    for occ in occs:
        by_type[occ.pieces].append(occ)
    return occs, by_type

def inventory(by_type, orientation: str):
    types_by_affix = defaultdict(set)
    stems_by_affix = defaultdict(set)
    artifacts_by_affix = defaultdict(set)
    for pieces, occs in by_type.items():
        affix = affix_of(pieces, orientation)
        stem = stem_of(pieces, orientation)
        types_by_affix[affix].add(pieces)
        stems_by_affix[affix].add(stem)
        artifacts_by_affix[affix].update(o.artifact for o in occs)
    return sorted(
        affix for affix in types_by_affix
        if len(types_by_affix[affix]) >= 4
        and len(stems_by_affix[affix]) >= 3
        and len(artifacts_by_affix[affix]) >= 4
    ), types_by_affix

def physical_fold_trials(by_type, affix: str, orientation: str):
    trials = []
    all_pieces = set(by_type)
    for fold in range(5):
        train_types = {
            pieces for pieces, occs in by_type.items()
            if any(fold_for(o.artifact) != fold for o in occs)
        }
        test_candidates = []
        for pieces, occs in by_type.items():
            if affix_of(pieces, orientation) != affix:
                continue
            if pieces in train_types:
                continue
            test_artifacts = {o.artifact for o in occs if fold_for(o.artifact) == fold}
            if not test_artifacts:
                continue
            test_candidates.append((pieces, occs, test_artifacts))
        for pieces, occs, test_artifacts in test_candidates:
            stem = stem_of(pieces, orientation)
            trials.append({
                "fold": fold,
                "pieces": pieces,
                "word": "-".join(pieces),
                "success": analogous(stem, orientation, train_types),
                "length": len(pieces),
                "frequency_bin": freq_bin(len(occs)),
                "artifacts": sorted(test_artifacts),
                "sites": sorted({o.site for o in occs if o.artifact in test_artifacts}),
            })
    return trials

def site_trials(by_type, affix: str, orientation: str):
    sites = sorted({o.site for occs in by_type.values() for o in occs})
    trials = []
    for site in sites:
        train_types = {
            pieces for pieces, occs in by_type.items()
            if any(o.site != site for o in occs)
        }
        for pieces, occs in by_type.items():
            if affix_of(pieces, orientation) != affix or pieces in train_types:
                continue
            if not any(o.site == site for o in occs):
                continue
            trials.append({
                "site": site,
                "word": "-".join(pieces),
                "success": analogous(stem_of(pieces, orientation), orientation, train_types),
            })
    return trials

def matched_null(by_type, observed_trials, orientation: str, rng: random.Random):
    # Candidate pools are fold-specific unseen types, matched to every
    # observed trial by length and type-frequency bin.
    pools = {}
    for fold in range(5):
        train_types = {
            pieces for pieces, occs in by_type.items()
            if any(fold_for(o.artifact) != fold for o in occs)
        }
        bucket = defaultdict(list)
        for pieces, occs in by_type.items():
            if pieces in train_types:
                continue
            if not any(fold_for(o.artifact) == fold for o in occs):
                continue
            key = (len(pieces), freq_bin(len(occs)))
            bucket[key].append((pieces, analogous(stem_of(pieces, orientation), orientation, train_types)))
        pools[fold] = bucket
    ge = 0
    obs = sum(t["success"] for t in observed_trials)
    usable = 0
    for _ in range(N_PERM):
        score = 0
        valid = True
        for trial in observed_trials:
            pool = pools[trial["fold"]].get((trial["length"], trial["frequency_bin"]), [])
            if not pool:
                valid = False
                break
            score += rng.choice(pool)[1]
        if not valid:
            continue
        usable += 1
        if score >= obs:
            ge += 1
    return (ge + 1) / (usable + 1), usable

def bh(rows, pkey, qkey):
    order = sorted(range(len(rows)), key=lambda i: rows[i][pkey])
    m = len(rows)
    q = [1.0] * m
    running = 1.0
    for rank_rev, idx in enumerate(reversed(order), 1):
        rank = m - rank_rev + 1
        running = min(running, rows[idx][pkey] * m / rank)
        q[idx] = min(1.0, running)
    for row, value in zip(rows, q):
        row[qkey] = value

def analyse(records):
    occs, by_type = build_type_data(records)
    rng = random.Random(SEED)
    rows = []
    for orientation in ("suffix", "prefix"):
        affixes, types_by_affix = inventory(by_type, orientation)
        for affix in affixes:
            trials = physical_fold_trials(by_type, affix, orientation)
            site = site_trials(by_type, affix, orientation)
            successes = sum(t["success"] for t in trials)
            p, usable = matched_null(by_type, trials, orientation, rng) if trials else (1.0, 0)
            success_folds = len({t["fold"] for t in trials if t["success"]})
            success_sites = len({s for t in trials if t["success"] for s in t["sites"]})
            site_successes = sum(t["success"] for t in site)
            site_success_sites = len({t["site"] for t in site if t["success"]})
            rows.append({
                "orientation": orientation,
                "affix": affix,
                "types": len(types_by_affix[affix]),
                "fold_trials": len(trials),
                "fold_successes": successes,
                "success_folds": success_folds,
                "success_sites": success_sites,
                "site_trials": len(site),
                "site_successes": site_successes,
                "site_success_sites": site_success_sites,
                "p_productivity": p,
                "null_permutations_usable": usable,
                "successful_words": sorted({t["word"] for t in trials if t["success"]}),
                "fold_trial_details": trials,
                "site_trial_details": site,
            })
    bh(rows, "p_productivity", "q_productivity")
    for row in rows:
        row["productivity_gate"] = (
            row["q_productivity"] < .05
            and row["fold_successes"] >= 3
            and row["success_folds"] >= 2
            and row["success_sites"] >= 2
            and row["site_successes"] >= 1
        )
    rows.sort(key=lambda r: (not r["productivity_gate"], r["q_productivity"], -r["fold_successes"], r["orientation"], r["affix"]))
    return {
        "records": len(records),
        "eligible_occurrences": len(occs),
        "eligible_types": len(by_type),
        "tests": len(rows),
        "permutations": N_PERM,
        "rows": rows,
        "productive_affixes": [f"{r['orientation']}:{r['affix']}" for r in rows if r["productivity_gate"]],
    }

def main():
    records, diagnostics = r625.load_records()
    result = analyse(records)
    result["corpus"] = diagnostics
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "ROUND r627 — HELD-OUT AFFIX PRODUCTIVITY",
        "=" * 78,
        "",
        "QUESTION",
        "-" * 78,
        "When a complete word form is unseen in training, does stripping a proposed",
        "prefix or suffix recover a stem independently attested bare or with another",
        "edge? This tests productive segmentation, not semantic interpretation.",
        "",
        "DESIGN",
        "-" * 78,
        f"Physical-artifact folds: 5",
        f"Length/frequency-matched permutations per test: {N_PERM:,}",
        f"Prefix + suffix inventory tests: {result['tests']}",
        "Full word types seen in training are excluded from each held-out trial.",
        "Leave-one-site-out is an additional transfer requirement.",
        "",
        "TOP RESULTS",
        "-" * 78,
        "kind    affix typ trials succ folds sites site-succ p          q          gate",
    ]
    for row in result["rows"][:30]:
        lines.append(
            f"{row['orientation']:<7} {row['affix']:<5} {row['types']:>3} {row['fold_trials']:>6} "
            f"{row['fold_successes']:>4} {row['success_folds']:>5} {row['success_sites']:>5} "
            f"{row['site_successes']:>9} {row['p_productivity']:.6g} {row['q_productivity']:.6g} "
            f"{'PASS' if row['productivity_gate'] else '-'}"
        )
    lines += ["", "FIXED ENDINGS", "-" * 78]
    for ending in ("TE", "JE", "TI"):
        row = next((r for r in result["rows"] if r["orientation"] == "suffix" and r["affix"] == ending), None)
        if not row:
            lines.append(f"-{ending}: below inventory threshold")
        else:
            lines += [
                f"-{ending}: q={row['q_productivity']:.8g}; {row['fold_successes']}/{row['fold_trials']} held-out successes; "
                f"{row['success_folds']} folds; {row['success_sites']} sites; gate={'PASS' if row['productivity_gate'] else 'FAIL'}",
                "  successful unseen forms: " + (", ".join(row["successful_words"][:20]) or "none"),
            ]
    lines += ["", "VERDICT", "-" * 78]
    if result["productive_affixes"]:
        lines.append("Affixes passing all held-out productivity gates: " + ", ".join(result["productive_affixes"]))
    else:
        lines.append("No candidate passes all held-out productivity gates.")
    lines += [
        "Passing establishes detachable distributional morphology only. It does not",
        "name a case or tense, assign a sound or gloss, or identify the language.",
    ]
    OUT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cols = ["orientation", "affix", "types", "fold_trials", "fold_successes", "success_folds", "success_sites", "site_trials", "site_successes", "site_success_sites", "p_productivity", "q_productivity", "productivity_gate"]
    with OUT_TSV.open("w", encoding="utf-8") as handle:
        handle.write("\t".join(cols) + "\n")
        for row in result["rows"]:
            handle.write("\t".join(str(row[c]) for c in cols) + "\n")
    print(OUT_TXT.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
