"""
R714 -- THE ROUND INVENTORY: WHAT STANDS, WHAT CAN GO
=====================================================

Why. The analysis archive holds about 690 scripts from before R687. The current documents cite 209 of those rounds;
the rest are earlier exploration, superseded refreshes, retracted framings and one-off probes. This round builds
the inventory the user asked for: which pre-R687 rounds carry important results that still hold, which records must
stay because something current depends on them, and which files could be discarded without losing anything that
the current synthesis rests on. Git keeps every discarded file.

Method (mechanical, from committed inputs):
  1. Scripts. Every analysis/*.py with its round id (rNNN_ prefix, or an _rNN suffix on early scripts).
  2. Citations. Every round the current documents cite (STATE, FINDINGS, ABSTRACT, PAPER, START_HERE, README,
     docs/*.md).
  3. Classification of the cited pre-R687 rounds: reports/r714/cited_rounds_classification.tsv. It was compiled by a
     reading pass (five parallel readers under one rubric), with per-round evidence quoted in the table, and
     reviewed. Classes: CURRENT, QUALIFIED, CORRECTION, DELIVERABLE, SUPERSEDED, RETRACTED, HISTORICAL.
  4. Dependencies, from the code only (comments and docstrings excluded, so a round that merely mentions another
     does not depend on it): module imports; string constants naming analysis/<x>.py, a file another script
     generates (<x>_results.txt, <x>_results.json, <x>.json, <x>.html, the files of analysis/indexes/ and
     analysis/viz/), or a report folder reports/rNNN. Tests and tools are scanned the same way.
  5. Three tiers.
       KEEP    the closure under dependency of:
                 every round R687 and later;
                 every cited pre-R687 round classed CURRENT, QUALIFIED, CORRECTION or DELIVERABLE;
                 R712's and R713's source rounds;
                 scripts that tests/ or tools/ reference;
                 the latest writer of each generated top-level document (static write probe). Hand-maintained
                 documents are excluded: a script that writes one of them would overwrite it, so it is flagged,
                 not kept.
       LEGACY  what the legacy browse layer (dashboard_v3.html and analysis/viz/, linked from README) needs beyond
               KEEP. It goes only if the browse layer is retired together with its README links.
       DISCARD everything else.
     Non-script files follow their generator, or their round when the generator is gone; any file that KEEP code
     reads is kept. Report folders stay when their round keeps a script, is classed as kept, or is read by kept
     code.
Outputs:
  reports/r714/round_inventory.tsv      one row per script: round, cited, class, importance, tier, reason;
  reports/r714/current_results.tsv      the important pre-R687 results that still hold (CURRENT / QUALIFIED), HIGH
                                        and MEDIUM, as the reading pass states them;
  reports/r714/discard_list.tsv         the files a discard would remove, with tier and the documents that mention
                                        them (nothing is removed by this round);
  reports/r714/inventory.json           counts and the three sets (and, since 2026-10-26, downgrades_marked).

Marks (added 2026-10-26, on the user's decision of that day). R732's layer made R712's C22 (R525's entry ordering)
fail as registered, so R714 moved R525 from CURRENT to QUALIFIED. R733, a registered re-test of R525 with a
notation-aware parser, returned NOTATION_ARTEFACT: with [?] read as damage and QI named (parser L), R525's committed
calls hold on R731's and R732's layers, so the failure came from R525's parser not reading R732's notation. R712's
FAILS row stays a true record of what R525's committed code reads. The user decided that R714 keeps that row, its
correction text and the downgrade, and marks the downgrade as a notation artefact, citing R733 (L: HOLDS; LB: FAILS;
C22 fragile per A2), from the regeneration in R734's adoption on. LATER_MARKS lists the R712 claims that a later
registered round marks in this way (here C22 -> R733). Every value of a mark is read from the round's committed report,
which is an input (input_hashes). A missing report, a report that is not the registered run, a verdict other than the
one that marks the claim, or an R712 row whose status and labels differ from those of the row the round examined stops
the run before anything is written: no note rather than a wrong one. Only the status and labels are compared, not the
layer: from R734's refresh on, the row is R712's re-run on a later layer, which R733 did not examine. The mark is
written there on the user's decision of 2026-10-26, and its note names the layers R733 ran on; R714 does not check
what parser L gives on the later layer. The mark appears in the three outputs a refresh rewrites: appended to the
claim's correction text (current_results.tsv); in the results file's tail, on the 'CURRENT -> QUALIFIED' line with a
MARKED line after it and on the round's line in the HIGH list; and in inventory.json's downgrades_marked (round, claim,
marking round, decision, source, values, note). inventory.json's downgraded list keeps the plain round ids.
Every later adoption refreshes the column with its own name and keeps the mark where R712's regenerated row allows it
(R735's: --refresh-corrections r735, on the layer with step G6; R737's: r737, on the layer with step G7; R738's: r738,
on the layer with step G8; R740's: r740, on the layer with step G9; R741's: r741, on the layer with step G10; R742's:
r742, on the layer with step G11; R743's: r743, on the layer with step G12; R746's: r746, on the layer with step
G13). What
parser L gives on that layer is the adoption's check, not R714's: R734's review checked R525's inputs under L on R734's
layer and asked every later adoption that keeps the mark to repeat it, and R735's, R737's, R738's, R740's, R741's,
R742's, R743's and R746's adoptions record it (reports/r735/, reports/r737/,
reports/r738/, reports/r740/, reports/r741/, reports/r742/, reports/r743/ and reports/r746/current_corpus_adoption.json,
r525_parser_l). R714 runs before the adoption, so it neither runs nor reads that check.

R742's diagnostics (post hoc). R712's D6 (R572's residue on the corpus's own core) is appended to C13's text and D8
(C12's quantities as R572 computes them) to C12's, which HOLDS: a HOLDS row carries a text only for the claims in
R712_DIAGNOSTICS_ON_HOLDS. D7 (R552's printed order of archive sizes, which no claim reads) is attached to R552 by
round (R712_ROUND_DIAGNOSTICS). Like the marks, these texts change no class: their downgrade flag is the row's
(False for HOLDS and HOLDS_MOVED). They appear once R712's report carries the three keys.

Claim ceiling. Bookkeeping over the programme's own records. No reading, value, name or affiliation.
Standard library only; deterministic.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AN = ROOT / "analysis"
OUT_DIR = ROOT / "reports" / "r714"
CLASSIFICATION = OUT_DIR / "cited_rounds_classification.tsv"
OUT_INV = OUT_DIR / "round_inventory.tsv"
OUT_CUR = OUT_DIR / "current_results.tsv"
OUT_DISCARD = OUT_DIR / "discard_list.tsv"
OUT_JSON = OUT_DIR / "inventory.json"
OUT_RESULTS = ROOT / "analysis" / "r714_round_inventory_results.txt"
R712_JSON = ROOT / "reports" / "r712" / "synopsis_recheck.json"
R713_JSON = ROOT / "reports" / "r713" / "inventory_corrections.json"
R733_JSON = ROOT / "reports" / "r733" / "notation_retest.json"
DOCS = ["STATE.md", "FINDINGS.md", "ABSTRACT.md", "PAPER_admin_system.md", "START_HERE.md", "README.md"]
KEEP_CLASSES = {"CURRENT", "QUALIFIED", "CORRECTION", "DELIVERABLE"}
FIRST_CURRENT_ROUND = 687
# Generated folders whose file names do not follow the generator's stem, and their generators (by inspection; the
# test checks that each generator names its folder).
GENERATED_DIRS = {"analysis/indexes/": ["corpus_index.py"],
                  "analysis/viz/": ["build_visualizations.py", "build_geo_chronology_viz.py", "viz_consolidation.py"]}
# The legacy browse layer: generated artefacts that README links, and their generators.
LEGACY_ARTEFACTS = {"dashboard_v3.html": ["build_dashboard_v3.py"],
                    "analysis/viz/": GENERATED_DIRS["analysis/viz/"]}
# Hand-written files in analysis/ that no round owns.
NOTES = {"analysis/README.md", "analysis/LEGACY_CH_NOTE.md"}
# This round and its test name scripts as data (the tables above, the test's probes), not as dependencies.
SELF = {"analysis/r714_round_inventory.py", "tests/test_r714_round_inventory.py"}
WRITE = r"(?:\.write_text\(|\.write_bytes\(|\.open\(\s*[\"'][wa]|open\([^\n]*,\s*[\"'][wa])"
TIERS = ("KEEP", "LEGACY", "DISCARD")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def text_sha(path: Path) -> str:
    """sha256 with CRLF read as LF (git's autocrlf rewrites the line endings of text files on checkout)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def rel(path: Path) -> str:
    """A path as R714 records it: repository-relative, posix (a path outside the repository, such as an output
    redirected by a test, is recorded as it is)."""
    p = Path(path)
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def round_of(name: str):
    m = re.match(r"^r(\d{3})_", name)
    if m:
        return int(m.group(1))
    m = re.search(r"_r(\d{1,3})(?:[_.]|$)", Path(name).stem + ".")
    return int(m.group(1)) if m else None


def scripts() -> dict:
    return {p.name: round_of(p.name) for p in sorted(AN.glob("*.py"))}


def data_files() -> list[str]:
    """Every non-script file under analysis/ (repository-relative, posix)."""
    return sorted(p.relative_to(ROOT).as_posix() for p in AN.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".py")


def doc_texts() -> dict:
    docs = DOCS + sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "docs").glob("*.md"))
    return {d: (ROOT / d).read_text(encoding="utf-8", errors="replace") for d in docs if (ROOT / d).exists()}


def cited_rounds(texts: dict) -> dict:
    """round id -> set of documents citing it (R/rNNN tokens, and R/rNNN-R/rMMM ranges of up to 40 rounds)."""
    cite = defaultdict(set)
    for d, text in texts.items():
        for m in re.finditer(r"(?<![A-Za-z0-9])[Rr](\d{3})(?![0-9])", text):
            cite[int(m.group(1))].add(d)
        for m in re.finditer(r"[Rr](\d{3})\s*[–-]\s*[Rr]?(\d{3})", text):
            a, b = int(m.group(1)), int(m.group(2))
            if 0 < b - a <= 40:
                for n in range(a, b + 1):
                    cite[n].add(d)
    return cite


def code_text(src: str) -> tuple[str, set]:
    """(the code's non-docstring string constants joined, the modules it imports). Comments and docstrings are
    dropped, so a round that only *mentions* another is not counted as depending on it. Unparsable sources fall back
    to the raw text."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(src)
    except SyntaxError:
        return src, set(re.findall(r"(?:^|\n)\s*(?:from|import)\s+([A-Za-z0-9_]+)", src))
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docstrings.add(id(first.value))
    strings, imports = [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            strings.append(node.value)
        elif isinstance(node, ast.Import):
            imports.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    return "\n".join(strings), imports


def generators(names: dict, files: list[str]) -> dict:
    """non-script file -> the scripts that generate it: <stem>_results.txt / _results.json / .json / .html, and the
    files of GENERATED_DIRS."""
    gen = defaultdict(list)
    fileset = set(files)
    for n in names:
        stem = Path(n).stem
        for suf in ("_results.txt", "_results.json", ".json", ".html"):
            if f"analysis/{stem}{suf}" in fileset:
                gen[f"analysis/{stem}{suf}"].append(n)
    for d, gens in GENERATED_DIRS.items():
        for f in files:
            if f.startswith(d):
                gen[f].extend(gens)
    return gen


class Refs:
    """What a piece of code references: scripts, report rounds and generated files."""

    def __init__(self, names: dict, files: list[str], gen: dict):
        self.stems = {Path(n).stem: n for n in names}
        self.by_file = defaultdict(list)          # bare file name -> repository paths
        for f in files:
            self.by_file[Path(f).name].append(f)
        self.gen = gen

    def __call__(self, src: str, own: str | None) -> tuple[set, set, set]:
        text, imports = code_text(src)
        scr = {self.stems[m] for m in imports if m in self.stems}
        for m in re.finditer(r"([A-Za-z0-9_]+)\.py\b", text):
            if m.group(1) in self.stems:
                scr.add(self.stems[m.group(1)])
        fil = set()
        for m in re.finditer(r"[A-Za-z0-9_.-]+\.(?:txt|json|html|tsv|md)\b", text):
            for f in self.by_file.get(m.group(0), ()):
                sub = f.split("/")[1:-1]                # a file in a subfolder of analysis/ needs the folder named too
                if sub and not re.search(r"(?:^|[/\\])" + re.escape(sub[-1]) + r"(?:[/\\]|$)", text, re.M):
                    continue
                fil.add(f)
                scr.update(self.gen.get(f, ()))
        reps = {int(a or b) for a, b in re.findall(r"reports[/\\]+r(\d{3})\b|^r(\d{3})$", text, re.M)}
        scr.discard(own)
        return scr, reps, fil


ROOT_NAMES = {"ROOT", "REPO", "REPO_ROOT", "PROJECT_ROOT", "PROJECT", "BASE", "BASE_DIR"}


def at_top(expr: str, doc: str) -> bool:
    """Does the path expression name the document at the repository root (not a same-named file in a subfolder)?"""
    esc = re.escape(doc)
    m = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*/\s*[\"']" + esc + r"[\"']", expr)
    if m:
        return m.group(1) in ROOT_NAMES
    return bool(re.search(r"[\"'](?:[^\"'\n]*LinA[/\\])?" + esc + r"[\"']", expr))


def top_level_writers(names: dict) -> dict:
    """generated top-level document -> the scripts that write it (static probe: a name bound to the document's path
    at the repository root and written through, or that path written directly)."""
    top = sorted(p.name for p in ROOT.iterdir() if p.is_file() and p.suffix in (".md", ".html"))
    out = defaultdict(list)
    for n in names:
        src = (AN / n).read_text(encoding="utf-8", errors="replace")
        for doc in top:
            if doc not in src:
                continue
            esc = re.escape(doc)
            hit = any(at_top(m.group(0), doc) for m in re.finditer(
                r"\([^()\n]*[\"'/\\]" + esc + r"[\"']\s*\)\s*" + WRITE + r"|open\([^\n]*" + esc + r"[\"']\s*,\s*[\"'][wa]",
                src))
            for m in re.finditer(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^=\n]+)?=([^\n]*[\"'/\\]" + esc + r"[\"'][^\n]*)$",
                                 src, re.M):
                name = re.escape(m.group(1))
                if at_top(m.group(2), doc) and (re.search(r"\b" + name + r"\s*" + WRITE, src) or
                                                re.search(r"open\(\s*" + name + r"\s*,\s*[\"'][wa]", src)):
                    hit = True
            if hit:
                out[doc].append(n)
    return out


def load_classification() -> dict:
    with CLASSIFICATION.open(encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        return {int(r["round"].lstrip("Rr")): r for r in rd}


# R713's corrections and the rounds they concern (by inspection of each correction's text); True = the round's result
# no longer stands as stated, so CURRENT becomes QUALIFIED.
R713_TARGETS = {"X1": {433: True}, "X2": {476: True}, "X3": {479: True}, "T1": {450: True, 467: False},
                "T2": {543: False}, "T3": {506: False}, "T4": {466: False}, "T5": {625: False, 627: False},
                "T6": {517: False}, "T7": {480: True}, "T8": {464: False}, "T9": {421: False}}
# R712's post-hoc diagnostics that explain a claim which did not simply hold
R712_DIAGNOSTICS = {"C10": "D1_coverage_actual_denominators", "C11": "D1_coverage_actual_denominators",
                    "C12": "D8_c12_computed", "C13": "D6_residue_own_core",
                    "C14": "D2_ceiling", "C21": "D3_r520", "C28": "D4_r564"}
# R742: a HOLDS row carries no correction text, except for the claims named here, whose diagnostic says what the
# claim's printed value is (C12's patterns read a literal line of R572's header); the text changes no class
R712_DIAGNOSTICS_ON_HOLDS = {"C12"}
# R742: diagnostics attached to a round rather than to a claim (R552's printed order of archive sizes, which no claim
# of R712 reads; C26 reads only the commodity ladder); round -> post_hoc key; the text changes no class
R712_ROUND_DIAGNOSTICS = {552: "D7_r552_archive_order"}
R712_DOWNGRADE = {"FAILS", "RUN_FAIL"}


def diagnostic(key: str, d: dict) -> str:
    if key.startswith("D1"):
        t, k = d["types"], d["tokens"]
        return (f"on the current corpus's own denominators READ / FUNCTION / OPAQUE = {'/'.join(map(str, t['shares_pct']))}% "
                f"of {t['total']} types and {'/'.join(map(str, k['shares_pct']))}% of {k['total']} tokens (R712 D1)")
    if key.startswith("D2"):
        return (f"the ceiling was computed on {d['ceiling_types_claimed']} types, more than the current type universe "
                f"({d['current_type_universe']}): not valid as stated (R712 D2)")
    if key.startswith("D3"):
        return (f"verdict {d['verdict_current']} on the committed, re-run and current corpus (p {d['committed_p']} -> "
                f"{d['baseline_rerun_p']}) (R712 D3)")
    if key.startswith("D4"):
        return (f"{d['entries_with_glyph_damage']} of {d['entries_on_TY2']} TY2 entries carry glyph damage; on the current "
                f"corpus {d['current_verdict'] or 'R564 does not run'} (R712 D4)")
    c = d.get("current") if isinstance(d, dict) else None
    if key.startswith("D6") and c:
        return (f"on the current corpus's own open-and-opaque core R572's recipe gives {c['core_tokens']} - "
                f"{c['oo_moved']} = {c['residue']} tokens, {c['residue_pct']}% of everything written (the printed "
                f"{c['printed_residue']}, {c['printed_pct']}%, starts from the baseline's core of 228) (R712 D6)")
    if key.startswith("D7") and c:
        return (f"R712 D7: under R552's survivorship correction the current corpus's archive-size order is "
                f"{c['corrected_order']} [{c['label']}], REST - KH {c['REST_minus_KH']:+.1f} notational units "
                f"(baseline {d['baseline']['corrected_order']} [{d['baseline']['label']}])")
    if key.startswith("D8") and c:
        return (f"C12's patterns read the literal v2 line of R572's header ({c['literal_share']}% / "
                f"{c['literal_read_signs_pct']}%); R572 computes on the current corpus READ signs carrying "
                f"{c['share']}% of sign occurrences and {c['read_signs']} of {c['signs']} signs READ "
                f"({c['read_signs_pct']}%) (R712 D8)")
    return ""


def _on_layers(statuses: dict) -> str:
    """{'r731': 'HOLDS', 'r732': 'HOLDS'} -> "HOLDS on R731's and R732's layers"."""
    by = defaultdict(list)
    for layer, status in sorted(statuses.items()):
        by[status].append(f"{layer.upper()}'s")
    return ", ".join(f"{s} on {' and '.join(ls)} layer{'s' if len(ls) > 1 else ''}" for s, ls in by.items())


def r733_mark(rep: dict, row: dict, spec: dict) -> tuple:
    """R733's mark on R712's C22 row: (the note, its values), every value read from R733's report (reports/r733/
    notation_retest.json): the verdict, parser L's and the sensitivity LB's labels and C22 statuses on R731's and R732's
    layers, the parsers under which G9 (fresh) found H2's and H4's results identical on the two layers (one computation,
    so the layers' agreement there is not a replication), and A2's fragility counts under L (on R731's layer; by R733's
    G9 the H2 and H4 pools are R732's too). The note also says what the artefact is (R525's committed parser does not
    read R732's notation) and that R712's row stays a true record of what that code reads (R733's reading; the user's
    question of 2026-10-26). R712's row must carry the status and labels that R733 pinned before its run for the row it
    examined (R712 on R732's layer: controls.expected_G6_G7.r732 in R733's report); a row with another status or other
    labels is refused, since R733's verdict does not describe it. Only those are compared, not the layer: from R734's
    refresh on, the row is R712's re-run on a later layer, which R733 did not examine, and the mark rests on that re-run
    giving the calls R733 examined."""
    seen = rep["controls"]["expected_G6_G7"]["r732"]
    if (row["status"], row["current"]) != (seen["r712_status"], seen["labels"]):
        raise ValueError(f"R714 refuses to mark R712 {row['id']}: its row ({row['status']}, {row['current']}) does not "
                         f"carry the status and labels of the row {spec['round']} examined ({seen['r712_status']}, "
                         f"{seen['labels']}; R712 on R732's layer)")
    st, labels, a2 = rep["label_statuses"], rep["labels"], rep["A2"]["L on r731"]
    g9 = rep["gates"]["G9 (fresh)"]
    one = [arm for arm in ("L", "LB") if g9[arm]["passes"]]
    key = "removals with another decided label"
    values = {"verdict": rep["verdict"],
              "L": {"label": labels["L"], "C22": st["L"]},
              "LB": {"label": labels["LB"], "C22": st["LB"]},
              "G9_H2_H4_one_computation": one,
              "A2_L": {h: {"tablets": a2[h]["tablets"], "removals_with_another_decided_label": a2[h][key]}
                       for h in ("H2", "H4")}}
    once = (f"; for H2 and H4 the two layers are one computation under {' and '.join(one)} (G9), so their agreement is "
            f"not a replication") if one else ""
    note = (f"the downgrade is marked as {spec['mark']} ({spec['decision']}): R525's committed parser does not read "
            f"R732's notation, and R712's {row['status']} row stays a true record of what that code reads; citing "
            f"{spec['round']}'s registered verdict {rep['verdict']}: parser L ([?] read as damage, QI read as OVIS; label "
            f"{labels['L']}) C22 {_on_layers(st['L'])}; sensitivity LB (no weight in the verdict; label {labels['LB']}) "
            f"C22 {_on_layers(st['LB'])}{once}; C22 fragile (A2 under L: {a2['H2'][key]} of H2's "
            f"{a2['H2']['tablets']} and {a2['H4'][key]} of H4's {a2['H4']['tablets']} single-tablet removals give another "
            f"decided label)")
    return note, values


# R712 claims whose failure a later registered round traced to the source round's parser not reading a layer's notation
# rather than to that layer's corrections (R733: R525's parser, R732's notation), and that R714 marks (the user's
# decision of 2026-10-26; see the docstring): claim -> the marking round, its committed report, the verdict that marks
# the claim, the mark, the decision, and the function that reads the note and its values from the report. R712's row,
# its correction text and the downgrade stay; the note is appended to the text.
LATER_MARKS = {"C22": {"round": "R733", "report": R733_JSON, "verdict": "NOTATION_ARTEFACT",
                       "mark": "a notation artefact", "decision": "the user's decision of 2026-10-26", "read": r733_mark}}


def later_marks(r712: dict | None = None) -> dict:
    """claim -> the mark that a later registered round puts on R712's row for the claim (LATER_MARKS), for each listed
    claim whose row does not hold: the round R714 corrects, the claim, R712's status, the mark, the marking round and its
    verdict, the decision, the report (source), the values read from it and the note. Raises when the report is missing,
    is not the round's registered run or gives another verdict, or when the row's status and labels are not those of the
    row the round examined (the layer is not compared): the callers read the marks before they write anything, so no
    note is written rather than a wrong one."""
    if r712 is None:
        r712 = json.loads(R712_JSON.read_text(encoding="utf-8"))
    out = {}
    for row in r712["rows"]:
        spec = LATER_MARKS.get(row["id"])
        if spec is None or row["status"] == "HOLDS":
            continue
        path = Path(spec["report"])
        if not path.exists():
            raise FileNotFoundError(f"R714 refuses to mark R712 {row['id']}: {spec['round']}'s report {rel(path)} is "
                                    f"missing")
        rep = json.loads(path.read_text(encoding="utf-8"))
        if (rep.get("round"), rep.get("mode")) != (spec["round"], "registered"):
            raise ValueError(f"R714 refuses to mark R712 {row['id']}: {rel(path)} is not {spec['round']}'s registered "
                             f"run (round {rep.get('round')}, mode {rep.get('mode')})")
        if rep.get("verdict") != spec["verdict"]:
            raise ValueError(f"R714 refuses to mark R712 {row['id']}: {spec['round']}'s verdict is {rep.get('verdict')}, "
                             f"not {spec['verdict']}, the verdict on which {spec['decision']} marks the downgrade")
        note, values = spec["read"](rep, row, spec)
        out[row["id"]] = {"round": f"R{round_of(row['source'] + '.py'):03d}", "claim": row["id"],
                          "r712_status": row["status"], "mark": spec["mark"], "marked_by": spec["round"],
                          "verdict": rep["verdict"], "decision": spec["decision"], "source": rel(path),
                          "values": values, "note": note}
    return out


def corrections() -> dict:
    """round -> [(correction text, downgrade)] from R712's re-check and R713's corrections. A row that a later
    registered round marks (later_marks) keeps its text and its downgrade; the mark's note is appended to the text."""
    out = defaultdict(list)
    r712 = json.loads(R712_JSON.read_text(encoding="utf-8"))
    marks = later_marks(r712)
    for row in r712["rows"]:
        if row["status"] == "HOLDS" and not (row["id"] in R712_DIAGNOSTICS_ON_HOLDS
                                             and r712["post_hoc"].get(R712_DIAGNOSTICS[row["id"]])):
            continue
        moved = re.findall(r"'(\w+)'", row.get("why", ""))
        current = row["current"] or {}          # a RUN_FAIL row whose current-corpus run crashed has none (R732: C28)
        keys = list(moved or row["committed"])
        if moved and row["status"] == "FAILS" and "criterion not met" in row.get("why", ""):
            # a criterion over numbers fails beside a changed label (R742: C16): the numbers that moved are named too
            keys += [k for k in row["committed"] if k not in keys and row["committed"][k] != current.get(k)]
        vals = ", ".join(f"{k} {row['committed'].get(k)} -> {current.get(k)}" for k in keys if k in row["committed"])
        text = f"R712 {row['id']} " + {
            "HOLDS": "holds",
            "HOLDS_MOVED": f"holds; on the current corpus {vals}",
            "FAILS": f"fails as registered on the current corpus ({vals})",
            "RUN_FAIL": "cannot run on the current corpus",
            "NOT_REPRODUCED": "the re-run on the frozen baseline does not reproduce the committed text",
        }.get(row["status"], row["status"])
        if row["id"] in R712_DIAGNOSTICS:
            key = R712_DIAGNOSTICS[row["id"]]
            if key in r712["post_hoc"] or not key.startswith(("D6", "D8")):   # R742's D6 and D8 once R712 has them
                note = diagnostic(key, r712["post_hoc"][key])
                if note:
                    text += "; " + note
        if row["id"] in marks:
            text += "; " + marks[row["id"]]["note"]
        out[round_of(row["source"] + ".py")].append((text, row["status"] in R712_DOWNGRADE))
    for rnd, key in R712_ROUND_DIAGNOSTICS.items():
        note = diagnostic(key, r712["post_hoc"][key]) if key in r712["post_hoc"] else ""
        if note:
            out[rnd].append((note, False))
    r713 = json.loads(R713_JSON.read_text(encoding="utf-8"))
    x1, x2, x3 = r713["X1"], r713["X2"], r713["X3"]
    lifts = sorted({v["lift"] for v in x1["as_committed"].values()})

    def lib(half: str) -> int | None:
        """Zakros's LIBATION records in R713's row of that corpus. The row is R476's, which prints a site's six
        largest classes: None where LIBATION is not among them."""
        m = re.search(r"LIBATION=(\d+)", x2[half]["zakros"])
        return int(m.group(1)) if m else None
    fall = x2["baseline"]["libation_total"] - x2["current"]["libation_total"]
    x2_head = (f"R713 X2: on the current corpus LIBATION is {x2['baseline']['libation_total']:.0f} -> "
               f"{x2['current']['libation_total']:.0f}")
    zakros_now = f"Zakros now {x2['current']['zakros'].split(None, 1)[1]}"
    if lib("baseline") is None or lib("current") is None:
        x2_text = (f"{x2_head} ({zakros_now}; on one of the two corpora or on both its row prints no count of "
                   f"LIBATION, so the fall is not split by site here)")
    else:
        zakros_fall = lib("baseline") - lib("current")
        rest = fall - zakros_fall               # the net change at the other sites
        split = (f"{zakros_fall} of the net fall of {fall:.0f}; the other {rest:.0f} are at other sites" if rest > 0
                 else f"the whole net fall of {fall:.0f}" if rest == 0
                 else f"a fall of {zakros_fall}; at the other sites LIBATION rises by {-rest:.0f}")
        x2_text = (f"{x2_head}: at Zakros {lib('baseline')} -> {lib('current')}, where the ledgers mistagged 'Stone "
                   f"vessel' leave LIBATION ({zakros_now}), {split}")
    x_text = {
        "X1": (f"R713 X1: the find-spot validation is retracted: lift {x1['w_findspot_0']['0']['lift']:.2f}x without the "
               f"built-in same-find-spot weight (p = {x1['w_findspot_0']['0']['p']}), {lifts[0]}-{lifts[-1]}x as "
               f"committed by hash seed; the hub list stands"),
        "X2": x2_text,
        "X3": (f"R713 X3: livestock on 'cult supports' {x3['baseline']['cult_head']:.0f} head in "
               f"{x3['baseline']['cult_entries']:.0f} entries -> {x3['current']['cult_head']:.0f} (the Zakros mistag)"),
    }
    for t in r713["text_corrections"]:
        x_text[t["id"]] = f"R713 {t['id']}: {t['correction']}"
    for cid, targets in R713_TARGETS.items():
        for rnd, down in targets.items():
            out[rnd].append((x_text[cid], down))
    return out


def closure(roots: set, deps: dict, reasons: dict) -> set:
    keep, frontier = set(roots), sorted(roots)
    while frontier:
        n = frontier.pop()
        for d in sorted(deps.get(n, ())):
            if d not in keep:
                keep.add(d)
                reasons[d].append(f"dependency of {n}")
                frontier.append(d)
    return keep


def important_results(cls: dict) -> tuple:
    """R712's and R713's corrections attached to the classified rounds; writes current_results.tsv. Returns (fixes,
    effective class per round, the important results that hold, the rounds moved from CURRENT to QUALIFIED, the marks on
    R712's rows in claim order). A mark changes no class: its row's downgrade stays."""
    marks = later_marks()                       # read (and checked) before the table is written
    marked = [marks[c] for c in sorted(marks)]
    fixes = corrections()
    eff = {}
    for r, c in cls.items():
        down = any(d for _, d in fixes.get(r, ()))
        eff[r] = "QUALIFIED" if c["class"] == "CURRENT" and down else c["class"]
    cur = [(r, c) for r, c in sorted(cls.items()) if eff[r] in ("CURRENT", "QUALIFIED") and c["importance"] in ("HIGH", "MEDIUM")]
    with OUT_CUR.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("round\tclass\timportance\tresult_as_it_stands\tqualifier\tcorrected_by_r712_r713\n")
        for r, c in sorted(cur, key=lambda rc: ({"HIGH": 0, "MEDIUM": 1}[rc[1]["importance"]], rc[0])):
            fx = " | ".join(t for t, _ in fixes.get(r, ())).replace("\t", " ").replace("\n", " ")
            fh.write(f"R{r:03d}\t{eff[r]}\t{c['importance']}\t{c['result_as_it_stands']}\t{c['qualifier_or_successor']}"
                     f"\t{fx}\n")
    downgraded = sorted(r for r in cls if eff[r] != cls[r]["class"])
    return fixes, eff, cur, downgraded, marked


def corrections_lines(cls: dict, fixes: dict, eff: dict, cur: list, downgraded: list, marked: list = ()) -> list:
    tags = defaultdict(str)                      # round -> its marks, as the 'CURRENT -> QUALIFIED' line and the HIGH
    for m in marked:                             # list name them (the note itself is on the MARKED line)
        tags[m["round"]] += f" (marked as {m['mark']}, citing {m['marked_by']})"
    lines = [f"CORRECTED {sum(1 for r in cls if fixes.get(r))} classified rounds carry R712 / R713 corrections; "
             f"CURRENT -> QUALIFIED: {', '.join(f'R{r:03d}' + tags.get(f'R{r:03d}', '') for r in downgraded)}"]
    lines += [f"MARKED   {m['round']} (R712 {m['claim']} {m['r712_status']}): {m['note']} ({m['source']})" for m in marked]
    lines += ["", f"THE IMPORTANT PRE-R687 RESULTS THAT HOLD: {len(cur)} rounds (CURRENT / QUALIFIED, HIGH / MEDIUM) in "
              f"{rel(OUT_CUR)}; HIGH ones ('*' = corrected by R712 / R713):"]
    for r, c in cur:
        if c["importance"] == "HIGH":
            lines.append(f"  R{r:03d}{'*' if fixes.get(r) else ' '} {eff[r]:<9}{tags.get(f'R{r:03d}', '')} "
                         f"{c['result_as_it_stands'][:170]}")
    lines += ["", "Outputs:"] + [f"  {rel(p)}" for p in (OUT_INV, OUT_CUR, OUT_DISCARD, OUT_JSON)]
    return lines


def input_hashes() -> dict:
    """The LF text sha of each input: the classification, R712's and R713's reports, and the report of each round that
    marks an R712 row (LATER_MARKS; R733's since 2026-10-26)."""
    paths = [CLASSIFICATION, R712_JSON, R713_JSON] + sorted({Path(s["report"]) for s in LATER_MARKS.values()})
    return {rel(p): text_sha(p) for p in paths}


def refresh_corrections(by: str = "r716") -> dict:
    """R716: the current corpus gained R715's errata and R712 / R713 were regenerated on it. This rewrites what R714
    derives from them: current_results.tsv, the matching fields of inventory.json, and the tail of the results file.
    The inventory itself stays as it was taken on 2026-09-25, before the purge; re-running main() now would inventory
    the purged archive instead. A later adoption round passes its own name (R728: --refresh-corrections r728). Since
    2026-10-26 (the user's decision; R734's adoption is the first refresh with it) it also writes the marks of
    LATER_MARKS: the note in the claim's correction text, the mark on the 'CURRENT -> QUALIFIED' line with a MARKED line
    after it and on the round's line in the tail's HIGH list, and inventory.json's downgrades_marked. A mark that cannot
    be read stops it before anything is written."""
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    cls = load_classification()
    hashes = input_hashes()                     # every input, the marking rounds' reports too, is read before writing
    fixes, eff, cur, downgraded, marked = important_results(cls)
    data.update({"important_results_that_hold": len(cur),
                 "corrected_rounds": sorted(f"R{r:03d}" for r in cls if fixes.get(r)),
                 "downgraded": [f"R{r:03d}" for r in downgraded], "input_hashes": hashes,
                 "corrections_refreshed_by": by, "downgrades_marked": marked})
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    head = OUT_RESULTS.read_text(encoding="utf-8").split("\nCORRECTED ", 1)[0]
    lines = corrections_lines(cls, fixes, eff, cur, downgraded, marked)
    OUT_RESULTS.write_text(head + "\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:1]))
    return data


def main() -> dict:
    input_hashes()                               # the inputs and the marks are read (and checked) before any write
    later_marks()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R714 -- THE ROUND INVENTORY: WHAT STANDS, WHAT CAN GO")
    w("=" * 78)
    w()
    names = scripts()
    files = data_files()
    texts = doc_texts()
    cite = cited_rounds(texts)
    cls = load_classification()
    gen = generators(names, files)
    refs = Refs(names, files, gen)
    deps, rep_refs, file_refs = {}, {}, {}
    for n in names:
        if f"analysis/{n}" in SELF:
            deps[n], rep_refs[n], file_refs[n] = set(), set(), set()
            continue
        deps[n], rep_refs[n], file_refs[n] = refs((AN / n).read_text(encoding="utf-8", errors="replace"), n)
    external = {}
    for folder in ("tests", "tools"):
        for p in sorted((ROOT / folder).rglob("*.py")):
            relp = str(p.relative_to(ROOT)).replace("\\", "/")
            if relp not in SELF:
                external[relp] = refs(p.read_text(encoding="utf-8", errors="replace"), None)
    r712 = json.loads(R712_JSON.read_text(encoding="utf-8"))
    rechecked = {f"{s}.py" for s in r712["sources"]} | {"r433_archival_dossier_reconstruction.py",
                                                       "r476_document_genre_typology.py",
                                                       "r479_livestock_gender_subsystem.py"}
    writers = top_level_writers(names)
    legacy_docs = set(LEGACY_ARTEFACTS)
    rank = lambda n: (-1 if names[n] is None else names[n], n)  # noqa: E731
    reasons = defaultdict(list)
    hazards = {}
    for doc, ws in sorted(writers.items()):
        if doc in DOCS:
            for n in ws:
                hazards[n] = doc
        elif doc not in legacy_docs:
            reasons[max(ws, key=rank)].append(f"latest writer of {doc}")
    for n, r in names.items():
        if r is not None and r >= FIRST_CURRENT_ROUND:
            reasons[n].append("round R687 or later")
        elif r is not None and r in cls and cls[r]["class"] in KEEP_CLASSES:
            reasons[n].append(f"cited, {cls[r]['class']}")
        if n in rechecked:
            reasons[n].append("re-run by R712 / R713")
    for user, (used, _, _) in external.items():
        for n in used:
            reasons[n].append(f"referenced by {user}")
    core_roots = {n for n in names if reasons[n]}
    keep = closure(core_roots, deps, reasons)
    legacy_roots = {g for gs in LEGACY_ARTEFACTS.values() for g in gs if g in names} - keep
    for artefact, gs in LEGACY_ARTEFACTS.items():
        for g in gs:
            if g in legacy_roots:
                reasons[g].append(f"generates {artefact} (legacy browse layer)")
    legacy = closure(legacy_roots, deps, reasons) - keep
    discard = sorted(set(names) - keep - legacy)
    tier_of = {n: "KEEP" if n in keep else "LEGACY" if n in legacy else "DISCARD" for n in names}
    pre = {n for n, r in names.items() if r is None or r < FIRST_CURRENT_ROUND}

    # --- non-script files and report folders
    def best(tiers) -> str:
        return min(tiers, key=TIERS.index) if tiers else "DISCARD"

    read_by = defaultdict(set)                   # file -> tiers of the code that reads it
    rep_read_by = defaultdict(set)               # report round -> tiers of the code that reads it
    for n in names:
        for f in file_refs[n]:
            read_by[f].add(tier_of[n])
        for r in rep_refs[n]:
            rep_read_by[r].add(tier_of[n])
    for user, (_, reps, fil) in external.items():
        for f in fil:
            read_by[f].add("KEEP")
        for r in reps:
            rep_read_by[r].add("KEEP")
    round_tiers = defaultdict(set)
    for n, r in names.items():
        if r is not None:
            round_tiers[r].add(tier_of[n])
    for r, c in cls.items():
        if c["class"] in KEEP_CLASSES:
            round_tiers[r].add("KEEP")
    file_tier, file_why = {}, {}
    for f in files:
        if f in NOTES:
            file_tier[f], file_why[f] = "KEEP", "hand-written note"
            continue
        ts = {tier_of[g] for g in gen.get(f, ()) if g in tier_of} | read_by.get(f, set())
        if not gen.get(f):
            ts |= round_tiers.get(round_of(Path(f).name), set())
        file_tier[f] = best(ts)
        file_why[f] = "generator gone; follows its round" if not gen.get(f) else "follows its generator"
    report_dirs = sorted(p.name for p in (ROOT / "reports").iterdir()     # empty leftovers hold nothing to discard
                         if p.is_dir() and re.fullmatch(r"r\d{3}", p.name) and int(p.name[1:]) < FIRST_CURRENT_ROUND
                         and any(q.is_file() for q in p.rglob("*")))
    report_tier = {d: best(round_tiers.get(int(d[1:]), set()) | rep_read_by.get(int(d[1:]), set()))
                   for d in report_dirs}
    round_tests = sorted(p.name for p in (ROOT / "tests").glob("test_r*.py")
                         if re.match(r"test_r(\d{3})_", p.name) and int(p.name[6:9]) < FIRST_CURRENT_ROUND)
    test_tier = {t: best(round_tiers.get(int(t[6:9]), set())) for t in round_tests}

    # --- documents that mention what would go
    mention_texts = dict(texts)
    for note in sorted(NOTES):
        mention_texts[note] = (ROOT / note).read_text(encoding="utf-8", errors="replace")

    def mentions(path: str) -> str:
        parts = path.rstrip("/").split("/")          # a file in a subfolder is named with its folder
        key = "/".join(parts[-2:]) if parts[0] == "analysis" and len(parts) > 2 or parts[0] == "reports" else parts[-1]
        return ",".join(d for d, t in mention_texts.items() if key in t)

    # --- inventory table
    with OUT_INV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("script\tround\tcited_in\tclass\timportance\ttier\treason\n")
        for n in sorted(names, key=lambda x: (names[x] if names[x] is not None else 10000, x)):
            r = names[n]
            c = cls.get(r, {}) if r is not None else {}
            klass = c.get("class", "" if r is not None and (r >= FIRST_CURRENT_ROUND or r in cite)
                          else "UNCITED" if r is not None else "")
            why = "; ".join(dict.fromkeys(reasons[n]))[:300] if tier_of[n] != "DISCARD" else \
                "not cited as current; nothing kept depends on it"
            if n in hazards:
                why += f"; WRITES {hazards[n]} (hand-maintained; running it would overwrite the document)"
            fh.write(f"{n}\t{'' if r is None else 'R%03d' % r}\t{','.join(sorted(cite.get(r, []))) if r is not None else ''}"
                     f"\t{klass}\t{c.get('importance', '')}\t{tier_of[n]}\t{why}\n")
    # --- the important results that hold, with R712's and R713's corrections attached
    fixes, eff, cur, downgraded, marked = important_results(cls)
    # --- discard list (both tiers that could go)
    rows = []
    for n in sorted(names):
        if tier_of[n] != "KEEP":
            rows.append((f"analysis/{n}", names[n], "script", tier_of[n]))
    for f in files:
        if file_tier[f] != "KEEP":
            rows.append((f, round_of(Path(f).name), "results" if "_results." in f else "generated file", file_tier[f]))
    for d in report_dirs:
        if report_tier[d] != "KEEP":
            rows.append((f"reports/{d}/", int(d[1:]), "report folder", report_tier[d]))
    for t in round_tests:
        if test_tier[t] != "KEEP":
            rows.append((f"tests/{t}", int(t[6:9]), "round test", test_tier[t]))
    rows.sort(key=lambda x: (TIERS.index(x[3]), x[0]))
    with OUT_DISCARD.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("path\tround\tkind\ttier\tmentioned_in\n")
        for path, r, kind, tier in rows:
            fh.write(f"{path}\t{'' if r is None else 'R%03d' % r}\t{kind}\t{tier}\t{mentions(path)}\n")

    # --- summary
    cls_counts = Counter(c["class"] for c in cls.values())
    cited_pre = {r for r in {names[n] for n in pre if names[n] is not None} if r in cite}
    w(f"SCRIPTS  {len(names)} in analysis/: {len(pre)} before R687 ({sum(1 for n in pre if names[n] is None)} without a "
      f"round id), {len(names) - len(pre)} from R687 on; {len(files)} other files in analysis/")
    w(f"CITED    {len(cited_pre)} pre-R687 round ids with a script are cited by the current documents; {len(cls)} cited "
      f"rounds are classified (reading pass):")
    w("         " + ", ".join(f"{k} {v}" for k, v in cls_counts.most_common()))
    unclassified = sorted(r for r in cited_pre if r not in cls)
    w(f"         cited but unclassified (ranges and passing mentions): {len(unclassified)}")
    kinds = Counter((kind, tier) for _, _, kind, tier in rows)
    for tier in TIERS:
        ns = [n for n in names if tier_of[n] == tier]
        line = f"{tier:<8} {len(ns)} scripts ({sum(1 for n in ns if n in pre)} pre-R687)"
        if tier == "KEEP":
            line += (f": roots {len(core_roots)}, kept only as dependencies {len(keep - core_roots)}; "
                     f"files {sum(1 for f in files if file_tier[f] == 'KEEP')}, report folders "
                     f"{sum(1 for d in report_dirs if report_tier[d] == 'KEEP')}")
        else:
            label = {"results": "results files", "generated file": "generated files", "report folder": "report folders",
                     "round test": "round tests"}
            line += "".join(f", {kinds[(k, tier)]} {v}" for k, v in label.items() if kinds[(k, tier)])
        w(line)
    by_class = Counter()
    for n in discard:
        r = names[n]
        by_class["no round id" if r is None else cls.get(r, {}).get("class", "UNCITED")] += 1
    w("DISCARD  by class: " + ", ".join(f"{k} {v}" for k, v in by_class.most_common()))
    parallel = sorted(n for n in names if names[n] is not None and 664 <= names[n] <= 686 and tier_of[n] != "KEEP")
    w(f"R664-R686 (the parallel agent's rounds) outside KEEP: {len(parallel)}")
    if hazards:
        w("HAZARDS  scripts that write a hand-maintained document: " +
          ", ".join(f"{n} -> {d} ({tier_of[n]})" for n, d in sorted(hazards.items())))
    dangling = sum(1 for _, _, _, tier in rows if tier == "DISCARD")
    w(f"MENTIONS {sum(1 for p, _, _, t in rows if t == 'DISCARD' and mentions(p))} of {dangling} DISCARD paths are named "
      f"in a current document or an analysis note (to be edited if the discard runs)")
    w("         (nothing is removed by this round)")
    w()
    for line in corrections_lines(cls, fixes, eff, cur, downgraded, marked):
        w(line)
    hashes = input_hashes()
    result = {"round": "r714", "scripts": len(names), "pre_r687": len(pre), "cited_classified": len(cls),
              "class_counts": dict(cls_counts), "cited_unclassified": [f"R{r:03d}" for r in unclassified],
              "keep": sorted(keep), "legacy": sorted(legacy), "discard": discard,
              "files": {t: sorted(f for f in files if file_tier[f] == t) for t in TIERS},
              "report_dirs": {t: sorted(d for d in report_dirs if report_tier[d] == t) for t in TIERS},
              "round_tests": {t: sorted(x for x in round_tests if test_tier[x] == t) for t in TIERS},
              "hazards": hazards, "important_results_that_hold": len(cur),
              "corrected_rounds": sorted(f"R{r:03d}" for r in cls if fixes.get(r)),
              "downgraded": [f"R{r:03d}" for r in downgraded], "downgrades_marked": marked, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--refresh-corrections" in sys.argv:
        _i = sys.argv.index("--refresh-corrections")
        refresh_corrections(sys.argv[_i + 1] if len(sys.argv) > _i + 1 else "r716")
    else:
        main()
