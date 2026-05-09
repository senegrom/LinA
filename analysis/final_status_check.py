#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
final_status_check.py
=====================

Definitive status sweep for the Linear A decipherment project (Round 33+).

Walks E:/OneDrive/Coding/LinA/analysis/, catalogues every *.py and matching
*_results.txt file, derives the round of introduction from `git log
--diff-filter=A` (with deterministic fallbacks), extracts a one-line
description from each docstring, cross-checks against MASTER_INDEX.md,
and identifies orphans (analyses missing from the index) and incomplete
runs (Python scripts with no matching results file).

Outputs three artefacts (Windows-absolute paths):

  E:/OneDrive/Coding/LinA/analysis/final_status_check_results.txt
      Plain-text technical report -- inventory, statistics, every
      orphan / incomplete-run flagged.

  E:/OneDrive/Coding/LinA/FINAL_STATUS.md
      Repo-root summary for human readers -- the project inventory,
      total scope numbers, every deliverable (mds, htmls, py results),
      and the canonical "if you read only one thing" recommendation.

  E:/OneDrive/Coding/LinA/analysis/MASTER_INDEX.md
      Updated in-place ONLY if newly-discovered analyses are present
      (an "## Newly catalogued (Round 32+)" section is appended).

Run:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/final_status_check.py
"""
from __future__ import annotations

import ast
import io
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# -----------------------------------------------------------------------
# Force UTF-8 stdout (Windows console default is cp1252)
# -----------------------------------------------------------------------
if hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                                  errors="replace")

# -----------------------------------------------------------------------
# Paths
# -----------------------------------------------------------------------
REPO = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = REPO / "analysis"
INDEXES = ANALYSIS / "indexes"
MASTER_INDEX = ANALYSIS / "MASTER_INDEX.md"
RESULTS_TXT = ANALYSIS / "final_status_check_results.txt"
FINAL_STATUS_MD = REPO / "FINAL_STATUS.md"

# -----------------------------------------------------------------------
# Round mapping derived from `git log` commit subjects.  Each commit that
# *introduces* an analysis script tags it as belonging to a round; this
# map is the single source of truth.  Anything that cannot be mapped via
# git falls back to the per-name heuristic below.
# -----------------------------------------------------------------------
COMMIT_ROUND_MAP = {
    # Round 33+ (current)
    "6ba500d": 33,
    # Round 32
    "1a991f6": 32,
    # Round 31
    "f2af183": 31,
    # Round 30
    "911811f": 30,
    # Round 29
    "c9eb2bb": 29,
    # Round 28
    "f14d812": 28,
    # Round 27
    "24542ae": 27,
    # Round 26
    "0027dd2": 26,
    # Round 25
    "8ce75bf": 25,
    # Round 24
    "0b01b3d": 24,
    # Round 23
    "cc77697": 23,
    "5ad21a1": 22,
    "92a0a84": 21,
    # Round 21 / 20 (red-team etc)
    "cdef511": 20,
    # Round 19 (Lemnian/Mycenaean etc)
    "9337582": 19,
    "c0200ab": 19,
    "5ff9148": 19,
    "182a681": 19,
    # Round 18 (KNZf31 etc)
    "14cff70": 18,
    "f769580": 18,
    "e1c589e": 18,
    "4917929": 18,
    "ca6deee": 18,
    "ade96f5": 18,
    "dd6b5a4": 18,
    "31ccfe4": 18,
    # Round 17
    "372ed2b": 17,
    "8b4318e": 17,
    # Round 16
    "b2b334b": 16,
    "b4188ad": 16,
    # Round 15
    "a4e0bb1": 15,
    "bac180f": 15,
    # Round 14
    "93ff33e": 14,
    "eeefa43": 14,
    "e155c7b": 14,
    "631cfbe": 14,
    # Round 12
    "691e53a": 12,
    # Round 2
    "75ee8a0": 2,
    "3a718ae": 1,
    "80353c7": 0,
    "1169176": 0,
    "50fe232": 0,
}

# -----------------------------------------------------------------------
# Heuristic round assignment by filename (fallback when git lookup fails)
# -----------------------------------------------------------------------
ROUND_BY_NAME = {
    # Round 33
    "build_geo_chronology_viz": 33,
    "build_translator": 33,
    "peer_review_challenge": 33,
    "sign118_deep": 33,
    # Round 32
    "adna_neolithic_evidence": 32,
    "build_dashboard_v3": 32,
    "falsifiability_audit": 32,
}


# -----------------------------------------------------------------------
# Utility: shell out to git for round info
# -----------------------------------------------------------------------
def _git(*args: str) -> str:
    """Run a git command in the repo and return stdout (or empty on error)."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(REPO), *args],
            capture_output=True,
            text=True,
            check=False,
            encoding="utf-8",
            errors="replace",
        )
        return proc.stdout
    except Exception:
        return ""


def _build_first_commit_index() -> dict[str, str]:
    """For every analysis/*.py file, find the SHA of its add commit.

    Returns: {relative_path -> short_sha}
    """
    out = _git("log", "--all", "--diff-filter=A",
              "--pretty=format:__COMMIT__%h",
              "--name-only", "--", "analysis/")
    cur_sha: str | None = None
    idx: dict[str, str] = {}
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("__COMMIT__"):
            cur_sha = line[len("__COMMIT__"):]
            continue
        if cur_sha and line.endswith(".py") and line.startswith("analysis/"):
            # Last write wins is wrong (we want first add, not last);
            # but with --diff-filter=A every entry is a fresh add, and
            # `git log` orders newest-first, so KEEP the first one we
            # see for a given path -- i.e. only set if absent.
            if line not in idx:
                idx[line] = cur_sha
    return idx


def _round_for(path: Path, commit_idx: dict[str, str]) -> int:
    """Best-effort round number for an analysis script."""
    rel = f"analysis/{path.name}"
    sha = commit_idx.get(rel)
    if sha and sha in COMMIT_ROUND_MAP:
        return COMMIT_ROUND_MAP[sha]
    stem = path.stem
    if stem in ROUND_BY_NAME:
        return ROUND_BY_NAME[stem]
    return -1  # unknown


# -----------------------------------------------------------------------
# Docstring extraction
# -----------------------------------------------------------------------
def first_docstring_line(path: Path) -> str:
    """Return the first non-empty line of the module docstring, or empty."""
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""
    try:
        mod = ast.parse(src)
    except Exception:
        return ""
    doc = ast.get_docstring(mod) or ""
    for ln in doc.splitlines():
        s = ln.strip()
        if not s:
            continue
        # skip ASCII-rule decorations like "===" or "----"
        if set(s) <= {"=", "-", "_", "#", "*", " "}:
            continue
        # skip plain filename lines
        if s.lower().endswith(".py"):
            continue
        return s
    return ""


# -----------------------------------------------------------------------
# Status classification heuristic
# -----------------------------------------------------------------------
def classify(path: Path, has_results: bool, in_index: bool) -> str:
    """Crude ACTIVE / SUPERSEDED / METHODOLOGICAL bucket.

    The MASTER_INDEX has authoritative tier info; here we use a coarser
    label suitable for a pure status scan.
    """
    stem = path.stem
    superseded_stems = {
        "build_dashboard",
        "master_index",
        "meta_analysis",
        "final_report",
        "anatolian_substrate_test",
        "cretan_hieroglyphic",
        "sign301_joreading",
        "eteocretan_backread",
    }
    if stem in superseded_stems:
        return "SUPERSEDED"

    methodological_stems = {
        "build_dashboard_v2", "build_dashboard_v3", "build_grammar",
        "build_report_pdf", "build_visualizations", "build_geo_chronology_viz",
        "build_translator",
        "corpus_index", "data_validation", "damage_uncertainty",
        "knowledge_graph", "master_index", "meta_analysis", "meta_analysis_v2",
        "overnight_log", "query_corpus", "update_findings", "conclusions",
        "final_report", "improved_parser", "peer_review_challenge",
        "red_team_review", "falsifiability_audit", "significance_testing",
        "comparative_method", "swadesh_comparison", "hypothesis_scorecard",
        "ml_family_classifier", "ml_revalidation",
    }
    if stem in methodological_stems:
        return "METHODOLOGICAL"

    return "ACTIVE"


# -----------------------------------------------------------------------
# MASTER_INDEX.md cross-check
# -----------------------------------------------------------------------
def parse_master_index_scripts(text: str) -> set[str]:
    """Pull every backticked `script_stem` reference out of MASTER_INDEX."""
    return set(re.findall(r"`([a-zA-Z0-9_]+)`", text))


# -----------------------------------------------------------------------
# Coverage statistics
# -----------------------------------------------------------------------
def count_lines(path: Path) -> int:
    try:
        return sum(1 for _ in path.open("r", encoding="utf-8", errors="replace"))
    except Exception:
        return 0


def aggregate_corpus_metrics() -> dict:
    metrics: dict = {
        "inscriptions": 0, "unique_words": 0, "unique_signs": 0,
        "sites": 0, "scribes": 0,
    }
    stats_path = INDEXES / "stats.json"
    if stats_path.exists():
        try:
            data = json.loads(stats_path.read_text(encoding="utf-8"))
            metrics["inscriptions"] = data.get("n_inscriptions", 0)
            metrics["unique_words"] = data.get("n_unique_words", 0)
            metrics["unique_signs"] = data.get("n_unique_signs", 0)
            metrics["sites"] = data.get("n_sites", 0)
            metrics["scribes"] = data.get("n_scribes", 0)
        except Exception:
            pass
    return metrics


def count_inscription_refs(scripts: list[Path], results: list[Path]) -> int:
    """Count distinct inscription IDs (e.g. HT 31, ZA 1b, KH 1) appearing
    across all results files.  This is a rough but reproducible measure of
    'inscriptions referenced'."""
    ids: set[str] = set()
    pat = re.compile(
        r"\b(HT|ZA|ZB|KH|MY|MA|TY|TL|PE|PH|PK|AP|AR|GO|KE|KO|KN|MI|"
        r"PYR?|SE|SY|SK|TH|VRY|TR|CR|VR|PR|PA)\s*"
        r"\d+[a-z]*"
    )
    for p in results:
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in pat.finditer(txt):
            ids.add(m.group(0).replace(" ", ""))
    return len(ids)


def count_hypothesis_tests(results: list[Path]) -> int:
    """Crude count of hypotheses tested = distinct H_xxx labels seen."""
    h: set[str] = set()
    pat = re.compile(r"\bH(?:_)?[A-Z][A-Z0-9_]{1,16}\b")
    for p in results:
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for m in pat.finditer(txt):
            tok = m.group(0)
            # Filter junk: H_NEO, H_TYRS, H1_iso etc are all fine.
            if len(tok) <= 2:
                continue
            h.add(tok)
    return len(h)


# -----------------------------------------------------------------------
# Deliverable inventory (root-level reports + viz)
# -----------------------------------------------------------------------
def collect_deliverables() -> dict[str, list[str]]:
    """Return {kind: [absolute_paths...]} for repo-level deliverables."""
    out: dict[str, list[str]] = {"md": [], "html": [], "json": [], "txt": []}
    # Repo root
    for p in REPO.iterdir():
        if not p.is_file():
            continue
        ext = p.suffix.lower().lstrip(".")
        if ext in ("md", "html", "txt", "pdf"):
            out.setdefault(ext if ext != "pdf" else "html", []).append(str(p))
    # Analysis folder
    for p in ANALYSIS.iterdir():
        if not p.is_file():
            continue
        ext = p.suffix.lower().lstrip(".")
        if ext == "md":
            out["md"].append(str(p))
        elif ext == "html":
            out["html"].append(str(p))
        elif ext == "json" and not p.name.startswith("__"):
            out["json"].append(str(p))
    # Visualisations
    viz_dir = ANALYSIS / "viz"
    if viz_dir.is_dir():
        for p in viz_dir.iterdir():
            if p.is_file() and p.suffix.lower() == ".html":
                out["html"].append(str(p))
    # Sort & dedupe
    for k in out:
        out[k] = sorted(set(out[k]))
    return out


# -----------------------------------------------------------------------
# Catalogue construction
# -----------------------------------------------------------------------
def build_catalogue() -> tuple[list[dict], dict]:
    py_files = sorted(p for p in ANALYSIS.glob("*.py") if p.is_file())
    txt_files = sorted(p for p in ANALYSIS.glob("*_results.txt") if p.is_file())
    txt_set = {p.name for p in txt_files}

    # Special exceptions where the result file does NOT match the canonical
    # *_results.txt pattern but the script does have output we should credit.
    SPECIAL_RESULT_MAP = {
        "hurrian_comparison.py": "hurrian_results.txt",
        "af_structural_network.py": "af_results.txt",
        "b_statistical_profile.py": "b_results.txt",
        "c_libation_formula.py": "c_results.txt",
        "d_substrate_matching.py": "d_results.txt",
    }

    commit_idx = _build_first_commit_index()

    master_text = ""
    if MASTER_INDEX.exists():
        master_text = MASTER_INDEX.read_text(encoding="utf-8", errors="replace")
    indexed_stems = parse_master_index_scripts(master_text)

    catalogue: list[dict] = []
    for py in py_files:
        # Default partner result name
        partner = py.name.replace(".py", "_results.txt")
        if partner not in txt_set:
            partner = SPECIAL_RESULT_MAP.get(py.name, partner)
        has_results = partner in txt_set

        rnd = _round_for(py, commit_idx)
        desc = first_docstring_line(py)
        in_index = py.stem in indexed_stems
        status = classify(py, has_results, in_index)

        catalogue.append({
            "filename": py.name,
            "stem": py.stem,
            "round": rnd,
            "description": desc,
            "has_results": has_results,
            "results_file": partner if has_results else "",
            "status": status,
            "in_master_index": in_index,
            "py_lines": count_lines(py),
            "result_lines": count_lines(ANALYSIS / partner) if has_results else 0,
        })

    # Orphans (txt without matching py)
    py_partners: set[str] = {entry["results_file"] for entry in catalogue
                             if entry["has_results"]}
    orphan_results = [p.name for p in txt_files if p.name not in py_partners]

    summary = {
        "n_scripts": len(py_files),
        "n_results": len(txt_files),
        "n_with_results": sum(1 for e in catalogue if e["has_results"]),
        "n_without_results": sum(1 for e in catalogue if not e["has_results"]),
        "n_in_master_index": sum(1 for e in catalogue if e["in_master_index"]),
        "n_orphan_in_repo": sum(1 for e in catalogue
                                if not e["in_master_index"]),
        "orphan_results_files": orphan_results,
        "total_py_lines": sum(e["py_lines"] for e in catalogue),
        "total_result_lines": sum(e["result_lines"] for e in catalogue),
        "by_round": Counter(e["round"] for e in catalogue),
        "by_status": Counter(e["status"] for e in catalogue),
    }
    return catalogue, summary


# -----------------------------------------------------------------------
# Report writers
# -----------------------------------------------------------------------
def write_results_txt(catalogue: list[dict], summary: dict,
                      corpus: dict, n_inscriptions_ref: int,
                      n_hypotheses: int,
                      deliverables: dict[str, list[str]]) -> None:
    lines: list[str] = []
    p = lines.append

    p("=" * 78)
    p("LINEAR A FINAL STATUS CHECK")
    p("=" * 78)
    p(f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    p(f"Repo:      {REPO}")
    p("")

    # Headline numbers
    p("-" * 78)
    p("HEADLINE NUMBERS")
    p("-" * 78)
    p(f"Python analyses     : {summary['n_scripts']}")
    p(f"Results files       : {summary['n_results']}")
    p(f"  with matching .py : {summary['n_with_results']}")
    p(f"  orphan (no .py)   : {len(summary['orphan_results_files'])}")
    p(f"Catalogued in INDEX : {summary['n_in_master_index']}")
    p(f"  not yet indexed   : {summary['n_orphan_in_repo']}")
    p(f"Total Python LOC    : {summary['total_py_lines']:,}")
    p(f"Total result LOC    : {summary['total_result_lines']:,}")
    p("")
    p("Corpus metrics (from analysis/indexes/stats.json)")
    p(f"  inscriptions      : {corpus.get('inscriptions', 0):,}")
    p(f"  unique words      : {corpus.get('unique_words', 0):,}")
    p(f"  unique signs      : {corpus.get('unique_signs', 0):,}")
    p(f"  sites             : {corpus.get('sites', 0)}")
    p(f"  scribes           : {corpus.get('scribes', 0)}")
    p(f"Inscriptions referenced (across all results) : {n_inscriptions_ref:,}")
    p(f"Distinct H_xxx hypothesis labels in results  : {n_hypotheses}")
    p("")

    # Status breakdown
    p("-" * 78)
    p("STATUS BREAKDOWN")
    p("-" * 78)
    for st, n in sorted(summary["by_status"].items()):
        p(f"  {st:<15} {n}")
    p("")

    # Round breakdown
    p("-" * 78)
    p("ROUND BREAKDOWN")
    p("-" * 78)
    for rnd in sorted(summary["by_round"]):
        label = "unknown" if rnd < 0 else f"Round {rnd}"
        p(f"  {label:<12} {summary['by_round'][rnd]}")
    p("")

    # Incomplete runs
    p("-" * 78)
    p("INCOMPLETE RUNS  (Python analyses without matching *_results.txt)")
    p("-" * 78)
    incomplete = [e for e in catalogue if not e["has_results"]]
    if not incomplete:
        p("  (none -- every analysis script has matching results)")
    else:
        for e in sorted(incomplete, key=lambda x: x["filename"]):
            p(f"  - {e['filename']}  (Round {e['round']})")
    p("")

    # Orphan results files (txt with no .py)
    p("-" * 78)
    p("ORPHAN RESULTS FILES  (*_results.txt without matching *.py)")
    p("-" * 78)
    if not summary["orphan_results_files"]:
        p("  (none)")
    else:
        for n in summary["orphan_results_files"]:
            p(f"  - {n}")
    p("")

    # Orphans in MASTER_INDEX
    p("-" * 78)
    p("ANALYSES NOT IN MASTER_INDEX  (orphans newly discovered by this scan)")
    p("-" * 78)
    not_indexed = [e for e in catalogue if not e["in_master_index"]]
    if not not_indexed:
        p("  (none)")
    else:
        for e in sorted(not_indexed, key=lambda x: (-x["round"], x["filename"])):
            p(f"  - {e['filename']:<42}  Round {e['round']:>2}")
            if e["description"]:
                p(f"      {e['description']}")
    p("")

    # Full catalogue
    p("-" * 78)
    p("FULL CATALOGUE  (alphabetical)")
    p("-" * 78)
    p(f"{'Filename':<42}  {'Round':>5}  {'Res':>3}  {'IDX':>3}  Status")
    p("-" * 78)
    for e in sorted(catalogue, key=lambda x: x["filename"]):
        p(f"{e['filename']:<42}  "
          f"{e['round']:>5}  "
          f"{'Y' if e['has_results'] else 'n':>3}  "
          f"{'Y' if e['in_master_index'] else 'n':>3}  "
          f"{e['status']}")
    p("")

    # Deliverables
    p("-" * 78)
    p("DELIVERABLES")
    p("-" * 78)
    for kind in ("md", "html", "json"):
        files = deliverables.get(kind, [])
        p(f"  {kind.upper():<5} ({len(files)})")
        for f in files:
            p(f"    {f}")
    p("")

    p("=" * 78)
    p("END OF FINAL STATUS CHECK")
    p("=" * 78)

    RESULTS_TXT.write_text("\n".join(lines), encoding="utf-8")


def update_master_index(catalogue: list[dict]) -> bool:
    """Append a 'Newly catalogued' section if anything is missing.

    Returns True iff the file was modified.
    """
    if not MASTER_INDEX.exists():
        return False
    txt = MASTER_INDEX.read_text(encoding="utf-8", errors="replace")
    indexed_stems = parse_master_index_scripts(txt)

    new_entries = sorted(
        (e for e in catalogue if e["stem"] not in indexed_stems),
        key=lambda x: (-x["round"], x["filename"]),
    )
    if not new_entries:
        return False

    marker = "\n## Newly catalogued (Round 32+)\n"
    block: list[str] = [marker, ""]
    block.append("Discovered by `final_status_check.py`.  These analyses "
                 "have not yet been hand-tier-rated; round derived from "
                 "git history.\n")
    block.append("| Script | Round | Status | One-line description |")
    block.append("| --- | --- | --- | --- |")
    for e in new_entries:
        rnd = "?" if e["round"] < 0 else str(e["round"])
        desc = e["description"].replace("|", r"\|") or "(no docstring)"
        block.append(f"| `{e['stem']}` | {rnd} | {e['status']} | {desc} |")

    # Strip any previous "Newly catalogued" section we may have appended
    # in an earlier run -- replace from marker to end.
    if marker in txt:
        txt = txt.split(marker, 1)[0].rstrip() + "\n"
    new_txt = txt.rstrip() + "\n" + "\n".join(block) + "\n"
    MASTER_INDEX.write_text(new_txt, encoding="utf-8")
    return True


def write_final_status_md(catalogue: list[dict], summary: dict,
                          corpus: dict, n_inscriptions_ref: int,
                          n_hypotheses: int,
                          deliverables: dict[str, list[str]]) -> None:
    today = datetime.now(timezone.utc).date().isoformat()
    lines: list[str] = []
    p = lines.append

    p("# Linear A Decipherment Project -- FINAL STATUS")
    p("")
    p(f"_Generated: {today} UTC._")
    p("")
    p("This file is the canonical entry point.  It is regenerated by")
    p("`analysis/final_status_check.py`; nothing else writes here.")
    p("")

    # If you read only one thing
    p("## If you read only one thing")
    p("")
    p("**`E:/OneDrive/Coding/LinA/EXECUTIVE_SUMMARY.md`** -- the 5-minute")
    p("plain-language summary.  After that:")
    p("")
    p("1. `WHITE_PAPER_v3.md` -- the complete academic write-up.")
    p("2. `analysis/MASTER_INDEX.md` -- per-analysis catalogue with tier ratings.")
    p("3. `analysis/comprehensive_glossary_results.txt` -- the 71-entry glossary.")
    p("4. `analysis/significance_testing_results.txt` -- which claims survive BH-FDR.")
    p("5. `analysis/peer_review_challenge_results.txt` -- the adversarial gauntlet.")
    p("")

    # Total scope
    p("## Total scope")
    p("")
    p("| Quantity | Value |")
    p("| --- | ---: |")
    p(f"| Computational analyses (`*.py`) | {summary['n_scripts']} |")
    p(f"| Result files (`*_results.txt`) | {summary['n_results']} |")
    p(f"|     with matching script | {summary['n_with_results']} |")
    p(f"|     orphan results | {len(summary['orphan_results_files'])} |")
    p(f"| Total Python lines of code | {summary['total_py_lines']:,} |")
    p(f"| Total result text lines | {summary['total_result_lines']:,} |")
    p(f"| Inscriptions in primary corpus | {corpus.get('inscriptions', 0):,} |")
    p(f"| Unique attested words | {corpus.get('unique_words', 0):,} |")
    p(f"| Unique signs | {corpus.get('unique_signs', 0):,} |")
    p(f"| Findspot sites | {corpus.get('sites', 0)} |")
    p(f"| Scribes | {corpus.get('scribes', 0)} |")
    p(f"| Inscriptions referenced across analyses | {n_inscriptions_ref:,} |")
    p(f"| Distinct hypothesis labels (`H_*`) tested | {n_hypotheses} |")
    p("")

    # Rounds
    p("## Round timeline")
    p("")
    p("Each round bundles 4-7 new analyses plus document/dashboard updates.")
    p("Round 0 is the initial corpus dump; round 33 is the current head.")
    p("")
    p("| Round | New scripts |")
    p("| ---: | ---: |")
    rounds_present = sorted(r for r in summary["by_round"] if r >= 0)
    for r in rounds_present:
        p(f"| {r} | {summary['by_round'][r]} |")
    if -1 in summary["by_round"]:
        p(f"| _unknown_ | {summary['by_round'][-1]} |")
    p("")

    # Status mix
    p("## Status mix")
    p("")
    p("| Status | Count | Meaning |")
    p("| --- | ---: | --- |")
    meaning = {
        "ACTIVE":         "Standalone empirical/lexical/statistical claim still cited.",
        "METHODOLOGICAL": "Builds infrastructure, reports, dashboards, or evaluation harness.",
        "SUPERSEDED":     "Result is preserved for provenance but a later analysis replaces it.",
    }
    for st in ("ACTIVE", "METHODOLOGICAL", "SUPERSEDED"):
        p(f"| {st} | {summary['by_status'].get(st, 0)} | {meaning[st]} |")
    p("")

    # Deliverables
    p("## All deliverables")
    p("")
    p("### Markdown documents")
    p("")
    for f in deliverables.get("md", []):
        rel = Path(f).relative_to(REPO).as_posix() if str(f).startswith(str(REPO)) else f
        p(f"- `{rel}`")
    p("")
    p("### Interactive HTML")
    p("")
    for f in deliverables.get("html", []):
        rel = Path(f).relative_to(REPO).as_posix() if str(f).startswith(str(REPO)) else f
        p(f"- `{rel}`")
    p("")
    p("### Other JSON / data artefacts")
    p("")
    for f in deliverables.get("json", []):
        rel = Path(f).relative_to(REPO).as_posix() if str(f).startswith(str(REPO)) else f
        p(f"- `{rel}`")
    p("")

    # Headline conclusions
    p("## Headline conclusions (state of play, Round 33)")
    p("")
    p("From `analysis/final_bayesian_synthesis_results.txt` and")
    p("`analysis/significance_testing_results.txt`, recalibrated through")
    p("`analysis/red_team_review_results.txt` and the Round 33")
    p("`peer_review_challenge_results.txt`:")
    p("")
    p("- **KU-RO = 'total'** is arithmetically proven (6/25 simple tablets,")
    p("  p = 0.001).  This is the single strongest decipherment claim.")
    p("- **Numeric system** is fully understood: mixed base-10 / base-60")
    p("  with attested fractions; 1297 integer + 292 fraction tokens.")
    p("- **Family affiliation**: areal-typological link to Tyrsenian")
    p("  (Etruscan / Lemnian / Eteocretan) is robust across 6 independent")
    p("  ML pipelines; **genetic** Tyrsenian is rejected by the comparative")
    p("  method's regularity test.  H_NEO (common Anatolian-Neolithic")
    p("  substrate) is the most parsimonious unifying model.")
    p("- **Lexicon**: ~71 confirmed/functional glossary entries cover ~65 %%")
    p("  of corpus tokens.  ~30 %% remain unidentified content words.")
    p("- **Hurrian** is rejected (lexicon and numerals refute it).")
    p("- **Verb conjugation** has a strongest candidate paradigm")
    p("  (U-NA-(RU-)KA-NA- + -SI/-TI/-JA-SI) but no full grid yet.")
    p("- **No Rosetta Stone**.  Closest substitutes are LB place-name")
    p("  descendants, the Egyptian Keftiu corpus, and the Dreros 1")
    p("  Eteocretan bilingual.")
    p("")

    # Hygiene flags
    incomplete = [e for e in catalogue if not e["has_results"]]
    not_indexed = [e for e in catalogue if not e["in_master_index"]]
    p("## Hygiene flags")
    p("")
    if incomplete:
        p(f"### Analyses without `*_results.txt` ({len(incomplete)})")
        p("")
        for e in sorted(incomplete, key=lambda x: x["filename"]):
            p(f"- `{e['filename']}` (Round {e['round']})")
        p("")
    else:
        p("- Every Python analysis has a matching results file.")
        p("")

    if not_indexed:
        p(f"### Analyses not yet in MASTER_INDEX ({len(not_indexed)})")
        p("")
        p("These have been appended to `analysis/MASTER_INDEX.md` under")
        p("\"Newly catalogued (Round 32+)\".")
        p("")
        for e in sorted(not_indexed, key=lambda x: (-x["round"], x["filename"])):
            rnd = "?" if e["round"] < 0 else str(e["round"])
            p(f"- `{e['filename']}` -- Round {rnd} -- {e['status']}")
        p("")
    else:
        p("- Every analysis is catalogued in MASTER_INDEX.md.")
        p("")

    if summary["orphan_results_files"]:
        p(f"### Orphan result files ({len(summary['orphan_results_files'])})")
        p("")
        for n in summary["orphan_results_files"]:
            p(f"- `analysis/{n}`")
        p("")

    p("## How to re-run this scan")
    p("")
    p("```")
    p("source /d/PyEnv/312/Scripts/activate")
    p("python E:/OneDrive/Coding/LinA/analysis/final_status_check.py")
    p("```")
    p("")

    FINAL_STATUS_MD.write_text("\n".join(lines), encoding="utf-8")


# -----------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------
def main() -> int:
    print(f"[final_status_check] Scanning {ANALYSIS} ...", flush=True)
    catalogue, summary = build_catalogue()

    print(f"[final_status_check] {summary['n_scripts']} scripts, "
          f"{summary['n_results']} result files", flush=True)

    corpus = aggregate_corpus_metrics()

    txt_files = sorted(p for p in ANALYSIS.glob("*_results.txt"))
    py_files = sorted(p for p in ANALYSIS.glob("*.py"))
    n_inscr_ref = count_inscription_refs(py_files, txt_files)
    n_hyp = count_hypothesis_tests(txt_files)

    print(f"[final_status_check] {n_inscr_ref} inscription IDs referenced, "
          f"{n_hyp} H_* labels", flush=True)

    deliverables = collect_deliverables()

    write_results_txt(catalogue, summary, corpus, n_inscr_ref, n_hyp,
                      deliverables)
    print(f"[final_status_check] wrote {RESULTS_TXT}", flush=True)

    changed = update_master_index(catalogue)
    if changed:
        print(f"[final_status_check] appended new entries to {MASTER_INDEX}",
              flush=True)
    else:
        print(f"[final_status_check] MASTER_INDEX up to date "
              f"(no new analyses found)", flush=True)

    write_final_status_md(catalogue, summary, corpus, n_inscr_ref, n_hyp,
                          deliverables)
    print(f"[final_status_check] wrote {FINAL_STATUS_MD}", flush=True)

    print("[final_status_check] DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
