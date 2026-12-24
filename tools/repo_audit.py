#!/usr/bin/env python3
"""Audit the LinA repository without rewriting its historical archive.

The flat ``analysis/`` directory is an intentional, cited research ledger.  This
utility adds guardrails around that ledger while preserving its paths.  It
checks:

* canonical project entry points;
* ``rNNN_name.py`` / ``rNNN_name_results.txt`` pairing, apart from the files
  listed with their provenance in ``PAIRING_EXCEPTIONS``;
* duplicate analysis-round identifiers;
* broken local Markdown links; and
* machine-specific absolute paths.

Machine-specific paths in the frozen legacy set of ``analysis/`` are summarised
in one LEGACY_ABSOLUTE_PATHS note, not emitted one-by-one; ``tools/run_here.py`` runs
such a script from a checkout at any place.  The frozen legacy set
is the scripts directly in ``analysis/`` numbered r573 or lower (R573 was the
archive's newest round when this audit was added, in ae2761d) and the unnumbered
archive scripts pinned by content in ``LEGACY_UNNUMBERED_SHA256``.  A machine
path in any other analysis script (a later round, a new or edited unnumbered
script, a script in a subfolder) is a MACHINE_SPECIFIC_PATH warning, as it is in
maintained code outside the archive.

The path check reads ``*.py`` files only, not results files, reports or Markdown.
It knows drive paths with a slash or backslash after the colon, backslash UNC
paths, ``/home/<name>/`` and ``/Users/<name>/`` paths, and drive paths as Git
Bash, WSL and Cygwin write them (``/e/...``, ``/mnt/e/...``, ``/cygdrive/e/...``).
It does not know other forms, such as a drive letter with no slash after the
colon, ``~`` or environment variables.  A ``*.py`` file that cannot be read as
UTF-8 is an UNREADABLE_PYTHON_FILE warning, because its paths cannot be checked.

The audit is read-only, deterministic, and uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence
from urllib.parse import unquote

ROUND_SCRIPT_RE = re.compile(r"^r(?P<round>\d{3})_(?P<stem>.+)\.py$")
ROUND_RESULT_RE = re.compile(r"^r(?P<round>\d{3})_(?P<stem>.+)_results\.txt$")
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\((?P<target>[^)]+)\)")
# Drive paths (letter, colon, slash or backslash) and UNC paths (two backslashes,
# a server name of two or more characters, a separator, a share name).  Escapes in
# source text such as r"\\u\{" or "\\n\" have a one-character "server" and no
# share, so they are not paths.
WINDOWS_ABS_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:[A-Za-z]:[\\/]|\\\\[A-Za-z0-9_.-]{2,}[\\/]+[A-Za-z0-9_.-])"
)
POSIX_HOME_RE = re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9_.-]+/")
# Drive paths as Git Bash (MSYS), WSL and Cygwin write them: a one-letter drive
# segment, alone or after mnt/ or cygdrive/, then a further segment and a slash.
# The slash must open the path: after a name character, a dot, a tilde, a slash, "<"
# or "-" it is part of a URL, a longer path, a closing tag or an option.
POSIX_DRIVE_RE = re.compile(
    r"(?<![A-Za-z0-9_.~/<-])/(?:[A-Za-z]|mnt/[A-Za-z]|cygdrive/[A-Za-z])/[A-Za-z0-9_.-]+/"
)
MACHINE_PATH_PATTERNS = (WINDOWS_ABS_RE, POSIX_HOME_RE, POSIX_DRIVE_RE)

CANONICAL_PATHS = (
    "README.md",
    "PAPER.md",
    "START_HERE.md",
    "STATE.md",
    "FINDINGS.md",
    "PAPER_admin_system.md",
    "CORPUS_TRANSLATION.md",
    "analysis",
    "analysis/README.md",
    "docs/README.md",
    "docs/REPOSITORY_GUIDE.md",
    "docs/CORPUS_PROVENANCE.md",
    "docs/DECIPHERMENT_ROADMAP.md",
    "data/corpus_current/linear_a_current.json",
    "data/lineara.xyz/inscriptions.json",
    "data/provenance/corpus_sources.tsv",
    "tools/repo_audit.py",
    "tools/corpus_delta.py",
)

# Archive files that break the rNNN_name.py / rNNN_name_results.txt pairing for a
# recorded reason.  The audit reports them in one NOTE instead of a WARNING each.
# tests/test_tools.py checks that every entry still names an unpaired file.
PAIRING_EXCEPTIONS: dict[str, str] = {
    # Imported helpers: other code imports them; they have no run record of their own.
    # Do not run the R643 core alone: its main() rewrites the round's results file and
    # reports/r643/operator_screen.json with the held-out diagnostic that 4cb1440
    # superseded; tests/test_r643_heldout_scope.py reads that JSON.
    "r643_cretan_hieroglyphic_operator_screen_core.py": (
        "helper: R643's registered scorer, moved byte for byte (blob a0d5de8) out of "
        "r643_cretan_hieroglyphic_operator_screen.py by 4cb1440, which rewrote that file "
        "as the scope-corrected entry point that imports this one and writes the round's "
        "results file"
    ),
    "r654_consensus_translation_data.py": (
        "helper: static R654 decision data with no I/O; imported by the preserved generator "
        "r654_consensus_translation_edition_source.txt and loaded by R682, R702, R703 and R710"
    ),
    # R410 (448601d) is a written audit committed with three probe scripts.
    "r410_audit_probe.py": (
        "R410 probe; its numbers are printed in the appendix of "
        "r410_critical_meta_audit_results.txt"
    ),
    "r410_audit_probe2.py": (
        "R410 exploratory probe (Thera and *301 counts by substring, both replaced "
        "in r410_audit_probe.py); output not recorded"
    ),
    "r410_audit_probe3.py": (
        "R410 probe: exact site=='Thera' count and support split. "
        "r410_critical_meta_audit_results.txt:280-282 quotes both (18 records: 9 clay vessel, "
        "6 tablet, 1 stone, 1 loom weight, 1 triton) but credits r410_audit_probe.py, "
        "which prints only the count"
    ),
    "r410_critical_meta_audit_results.txt": (
        "R410's written audit, committed with r410_audit_probe*.py in 448601d; "
        "no r410_critical_meta_audit.py in the history"
    ),
    # Results committed without any script (the gap is noted in analysis/README.md).
    # Keep the expected script names free: R626 imports
    # r623_asasa_formula_hypothesis_audit.py if that file exists.
    "r623_asasa_formula_hypothesis_audit_results.txt": (
        "results-only commit a3616fa; no script under any name in the history"
    ),
    "r624_terminal_je_followup_results.txt": (
        "results-only commit 1984c52; no script under any name in the history"
    ),
    # A captured unittest log, not a round's run record: 2482e1b committed it with
    # the test module whose run it records. No script of the expected name is in the history.
    "r654_consensus_translation_edition_test_results.txt": (
        "unittest log of tests/test_r654_consensus_translation.py (11 tests, 2482e1b), "
        "a test file deleted in a1661ca"
    ),
}

# The frozen legacy set of analysis/, where a machine-specific path is counted in the
# LEGACY_ABSOLUTE_PATHS note instead of warned about: the scripts directly in
# analysis/ numbered LEGACY_ROUND_MAX or lower, and the unnumbered scripts pinned in
# LEGACY_UNNUMBERED_SHA256.  R573 was the archive's newest round when this audit was
# added (ae2761d), and its note has asked for repo-relative paths in new rounds
# since; each pinned script was in the archive then.  On 2026-11-06 every analysis
# script with a machine path was in this set and unchanged since ae2761d.  A machine
# path in any other analysis script is a MACHINE_SPECIFIC_PATH warning.
LEGACY_ROUND_MAX = 573
# The unnumbered scripts are pinned by content, not by name: the sha256 of each
# script's text as this audit reads it (UTF-8 with LF line ends, which is the hash of
# the committed blob).  Four of them are scripts R714's inventory would remove, and
# tests/test_r714_round_inventory.py forbids tools/ from naming those in code.  A
# pinned script that is edited leaves the set.  tests/test_tools.py checks that each
# hash is still the text of one unnumbered analysis script with a machine path.
LEGACY_UNNUMBERED_SHA256 = frozenset(
    {
        # sound_correspondences_test.py
        "004e5fba0d2e65b9870506d32dd043accf16ffc88505ac1703f61662fbd0a314",
        # comparative_method.py
        "451bb694cd7d54ec2a32861ae338eb76eab6b763a4a4bd3647184185d080bd28",
        # comprehensive_glossary.py
        "564453fd571fe304d811659192f4a7b12598073b30c7f30e01a1777eae0874f3",
        # sound_correspondence_strict_audit.py
        "6f17a284aea7b92d1760d0fd80dcf83b19aa1f7c57c2e6fb2f0697bfdf911763",
        # formula_full_translation.py
        "71d3aeec794f798c807a6243f261684a72e90ebfe24c1a2289ce05452975129b",
        # swadesh_comparison.py
        "87331460e2d258bd697b66d967c591761c6a12f38f7d7e493c6caa7cb45cabf2",
        # full_translation_HT31.py
        "9b640c00fce78892108f176ddab30a296f276df1db18a9a67f8669844b96015b",
        # tablet_translations.py
        "ca4c1867041ef3680d35698b78c501f6e37ccb4e13abfb583ee5ecd8a284fd63",
    }
)
LEGACY_PATH_RULE = (
    "the frozen legacy set is the scripts directly in analysis/ numbered "
    f"r{LEGACY_ROUND_MAX:03d} or lower and the {len(LEGACY_UNNUMBERED_SHA256)} "
    "unnumbered scripts pinned by content in LEGACY_UNNUMBERED_SHA256 "
    "(tools/repo_audit.py)"
)

SKIP_LINK_SCHEMES = (
    "http://",
    "https://",
    "mailto:",
    "tel:",
    "data:",
    "javascript:",
)


@dataclass(frozen=True, order=True)
class Finding:
    severity: str
    code: str
    path: str
    detail: str
    line: int | None = None


@dataclass
class AuditReport:
    root: str
    round_scripts: int
    result_files: int
    highest_analysis_round: int | None
    findings: list[Finding]

    @property
    def errors(self) -> int:
        return sum(item.severity == "ERROR" for item in self.findings)

    @property
    def warnings(self) -> int:
        return sum(item.severity == "WARNING" for item in self.findings)

    @property
    def notes(self) -> int:
        return sum(item.severity == "NOTE" for item in self.findings)

    def to_jsonable(self) -> dict[str, object]:
        return {
            "root": self.root,
            "round_scripts": self.round_scripts,
            "result_files": self.result_files,
            "highest_analysis_round": self.highest_analysis_round,
            "summary": {
                "errors": self.errors,
                "warnings": self.warnings,
                "notes": self.notes,
            },
            "findings": [asdict(item) for item in self.findings],
        }


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _strip_markdown_target(raw: str) -> str:
    """Return the path portion of a Markdown target."""

    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        # A quoted title follows whitespace.  Paths containing spaces should be
        # percent-encoded in project docs; this keeps the rule deterministic.
        target = re.split(r"\s+[\"']", target, maxsplit=1)[0]
    target = unquote(target)
    target = target.split("#", 1)[0].split("?", 1)[0]
    return target.strip()


def audit_canonical_paths(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for rel in CANONICAL_PATHS:
        if not (root / rel).exists():
            findings.append(
                Finding(
                    "ERROR",
                    "CANONICAL_MISSING",
                    rel,
                    "required project entry point is absent",
                )
            )
    return findings


def audit_round_pairs(root: Path) -> tuple[list[Finding], int, int, int | None]:
    analysis = root / "analysis"
    if not analysis.is_dir():
        return [], 0, 0, None

    scripts: dict[str, tuple[int, Path]] = {}
    results: dict[str, tuple[int, Path]] = {}
    by_round: dict[int, list[Path]] = defaultdict(list)

    for path in sorted(analysis.iterdir()):
        if not path.is_file():
            continue
        script_match = ROUND_SCRIPT_RE.match(path.name)
        if script_match:
            round_id = int(script_match.group("round"))
            stem = script_match.group("stem")
            scripts[f"{round_id:03d}:{stem}"] = (round_id, path)
            by_round[round_id].append(path)
            continue
        result_match = ROUND_RESULT_RE.match(path.name)
        if result_match:
            round_id = int(result_match.group("round"))
            stem = result_match.group("stem")
            results[f"{round_id:03d}:{stem}"] = (round_id, path)

    findings: list[Finding] = []
    excepted = 0
    for key, (_round_id, path) in scripts.items():
        if key not in results:
            if path.name in PAIRING_EXCEPTIONS:
                excepted += 1
                continue
            expected = path.with_name(f"{path.stem}_results.txt")
            findings.append(
                Finding(
                    "WARNING",
                    "ROUND_RESULT_MISSING",
                    path.relative_to(root).as_posix(),
                    f"expected sibling output {expected.name!r}",
                )
            )

    for key, (_round_id, path) in results.items():
        if key not in scripts:
            if path.name in PAIRING_EXCEPTIONS:
                excepted += 1
                continue
            expected = path.with_name(path.name.removesuffix("_results.txt") + ".py")
            findings.append(
                Finding(
                    "WARNING",
                    "ROUND_SCRIPT_MISSING",
                    path.relative_to(root).as_posix(),
                    f"expected sibling script {expected.name!r}",
                )
            )

    if excepted:
        findings.append(
            Finding(
                "NOTE",
                "PAIRING_EXCEPTIONS",
                "analysis",
                (
                    f"{excepted} archive file(s) break the script/results pairing "
                    "for reasons recorded in PAIRING_EXCEPTIONS (tools/repo_audit.py)"
                ),
            )
        )

    for round_id, paths in sorted(by_round.items()):
        if len(paths) > 1:
            names = ", ".join(path.name for path in paths)
            findings.append(
                Finding(
                    "NOTE",
                    "DUPLICATE_ANALYSIS_ROUND",
                    "analysis",
                    f"r{round_id:03d} is used by multiple scripts: {names}",
                )
            )

    highest = max(by_round, default=None)
    return findings, len(scripts), len(results), highest


def _iter_markdown_files(root: Path) -> Iterable[Path]:
    excluded = {".git", ".venv", "venv", "__pycache__"}
    for path in root.rglob("*.md"):
        if excluded.intersection(path.parts):
            continue
        # A symbolic link is another name of a page and no page of its own.  On GitHub the
        # unit tests run beside a folder of links to the checkout's entries (repo-audit.yml),
        # which lacks the hidden ones, so that a link to .github/ would look broken from it.
        if path.is_file() and not path.is_symlink():
            yield path


def audit_markdown_links(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    root_resolved = root.resolve()
    for path in sorted(_iter_markdown_files(root)):
        text = _read_text(path)
        if text is None:
            continue
        for match in MARKDOWN_LINK_RE.finditer(text):
            raw_target = match.group("target").strip()
            lowered = raw_target.lower()
            if (
                not raw_target
                or raw_target.startswith("#")
                or lowered.startswith(SKIP_LINK_SCHEMES)
            ):
                continue
            target = _strip_markdown_target(raw_target)
            if not target:
                continue
            if target.startswith("/"):
                candidate = (root / target.lstrip("/")).resolve()
            else:
                candidate = (path.parent / target).resolve()
            try:
                candidate.relative_to(root_resolved)
            except ValueError:
                findings.append(
                    Finding(
                        "WARNING",
                        "LINK_ESCAPES_REPO",
                        path.relative_to(root).as_posix(),
                        f"local link points outside repository: {raw_target!r}",
                        _line_number(text, match.start()),
                    )
                )
                continue
            if not candidate.exists():
                findings.append(
                    Finding(
                        "ERROR",
                        "BROKEN_LOCAL_LINK",
                        path.relative_to(root).as_posix(),
                        f"target does not exist: {raw_target!r}",
                        _line_number(text, match.start()),
                    )
                )
    return findings


def _iter_python_files(root: Path) -> Iterable[Path]:
    excluded = {".git", ".venv", "venv", "__pycache__"}
    for path in root.rglob("*.py"):
        if excluded.intersection(path.parts):
            continue
        if path.is_file():
            yield path


def _path_hits(text: str) -> list[tuple[int, str]]:
    hits: list[tuple[int, str]] = []
    seen_lines: set[int] = set()
    # Lines are split at LF only, as _line_number counts them: str.splitlines() also
    # splits at a form feed and at U+2028, and would then show another line's text.
    lines = text.split("\n")
    for pattern in MACHINE_PATH_PATTERNS:
        for match in pattern.finditer(text):
            line = _line_number(text, match.start())
            if line in seen_lines:
                continue
            seen_lines.add(line)
            excerpt = lines[line - 1].strip()
            if len(excerpt) > 180:
                excerpt = excerpt[:177] + "..."
            hits.append((line, excerpt))
    return hits


def _text_sha256(text: str) -> str:
    """The sha256 of a text as _read_text returns it (UTF-8, LF line ends)."""

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_legacy_analysis_script(rel: Path, text: str) -> bool:
    """Whether a script is in the frozen legacy set of analysis/: directly in
    analysis/ and numbered LEGACY_ROUND_MAX or lower (``rNNN_*.py``), or unnumbered
    with its text pinned in LEGACY_UNNUMBERED_SHA256.  ``rel`` is the script's
    repository-relative path and ``text`` its text as _read_text returns it."""

    if len(rel.parts) != 2 or rel.parts[0] != "analysis":
        return False
    match = ROUND_SCRIPT_RE.match(rel.name)
    if match:
        return int(match.group("round")) <= LEGACY_ROUND_MAX
    return _text_sha256(text) in LEGACY_UNNUMBERED_SHA256


def audit_absolute_paths(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    legacy_files = 0
    legacy_hits = 0
    run_record_files = 0
    run_record_hits = 0

    for path in sorted(_iter_python_files(root)):
        rel = path.relative_to(root)
        text = _read_text(path)
        if text is None:
            # A script that cannot be read is not a script without machine paths.
            findings.append(
                Finding(
                    "WARNING",
                    "UNREADABLE_PYTHON_FILE",
                    rel.as_posix(),
                    "cannot be read as UTF-8 text, so its paths are not checked",
                )
            )
            continue
        hits = _path_hits(text)
        if not hits:
            continue
        if is_legacy_analysis_script(rel, text):
            legacy_files += 1
            legacy_hits += len(hits)
            continue
        # experiments/*/runs/ hold verbatim transcripts of what a model wrote
        # in a recorded session; like the frozen analysis archive, they must
        # not be rewritten to satisfy path style.
        if rel.parts[0] == "experiments" and "runs" in rel.parts:
            run_record_files += 1
            run_record_hits += len(hits)
            continue
        # Any other analysis script is held to the portable-path rule, like
        # maintained code; its warning states the legacy set it is not in.
        rule = ""
        if rel.parts[0] == "analysis":
            rule = (
                " -- outside the frozen legacy set, so use a repo-relative path. "
                f"Rule: {LEGACY_PATH_RULE}"
            )
        for line, excerpt in hits:
            findings.append(
                Finding(
                    "WARNING",
                    "MACHINE_SPECIFIC_PATH",
                    rel.as_posix(),
                    excerpt + rule,
                    line,
                )
            )

    if legacy_files:
        findings.append(
            Finding(
                "NOTE",
                "LEGACY_ABSOLUTE_PATHS",
                "analysis",
                (
                    f"{legacy_hits} machine-specific path occurrence(s) in "
                    f"{legacy_files} frozen archive script(s); preserve the "
                    "record. They run only where the checkout lies under that path; "
                    "started from another checkout on that machine they read that "
                    "one and write into it. tools/run_here.py runs them in their own "
                    f"checkout. Rule: {LEGACY_PATH_RULE}; a machine path in any "
                    "other analysis script is a MACHINE_SPECIFIC_PATH warning"
                ),
            )
        )
    if run_record_files:
        findings.append(
            Finding(
                "NOTE",
                "RUN_RECORD_ABSOLUTE_PATHS",
                "experiments",
                (
                    f"{run_record_hits} machine-specific path occurrence(s) in "
                    f"{run_record_files} archived run-transcript script(s) under "
                    "experiments/*/runs/; verbatim records, not maintained code"
                ),
            )
        )
    return findings


def run_audit(root: Path, *, check_links: bool = True, check_paths: bool = True) -> AuditReport:
    root = root.resolve()
    findings = audit_canonical_paths(root)
    pair_findings, scripts, results, highest = audit_round_pairs(root)
    findings.extend(pair_findings)
    if check_links:
        findings.extend(audit_markdown_links(root))
    if check_paths:
        findings.extend(audit_absolute_paths(root))
    findings.sort()
    return AuditReport(
        root=str(root),
        round_scripts=scripts,
        result_files=results,
        highest_analysis_round=highest,
        findings=findings,
    )


def print_report(report: AuditReport) -> None:
    print("LinA repository audit")
    print(f"root: {report.root}")
    if report.highest_analysis_round is None:
        print("analysis archive: no numbered scripts found")
    else:
        print(
            "analysis archive: "
            f"{report.round_scripts} numbered scripts, "
            f"{report.result_files} numbered result files, "
            f"highest r{report.highest_analysis_round:03d}"
        )
    print(
        f"findings: {report.errors} error(s), "
        f"{report.warnings} warning(s), {report.notes} note(s)"
    )
    if not report.findings:
        print("PASS: no findings")
        return
    print()
    for item in report.findings:
        location = item.path if item.line is None else f"{item.path}:{item.line}"
        print(f"[{item.severity}] {item.code} {location} -- {item.detail}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="repository root (default: parent of tools/)",
    )
    parser.add_argument("--json", type=Path, help="write a JSON report to this path")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="treat warnings as a failing exit status (notes remain non-failing)",
    )
    parser.add_argument("--no-links", action="store_true", help="skip local Markdown-link checks")
    parser.add_argument(
        "--no-absolute-paths",
        action="store_true",
        help="skip machine-specific path checks",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run_audit(
        args.root,
        check_links=not args.no_links,
        check_paths=not args.no_absolute_paths,
    )
    print_report(report)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(report.to_jsonable(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    if report.errors:
        return 1
    if args.strict and report.warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
