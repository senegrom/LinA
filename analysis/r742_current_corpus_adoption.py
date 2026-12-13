"""
R742 -- STEP G11 AND R742'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE
=========================================================================================================

Why. analysis/r742_metadata_errata.py records the lead's decisions on the user's answer 3 of 2026-11-30 as step G11
(after G10 and before H; 22 rows in twenty records, change ids R742-01 to R742-14): fifteen fields outside the text
in thirteen records (support, site, context) and seven glosses of broken lone signs (translatedWords alone), with one
open variant, a note on an inherited open variant, four flag texts replaced in place and twenty-one new flags.
R710's build gains step G11 and R742's annotation pass behind build(with_r742), and the current corpus is regenerated.
The baseline stays frozen. This script shows what the new layer moves in everything that reads the current corpus,
and attributes every moved value that it follows to the KIND of change at which it moves.

The kinds and the path of test layers (post hoc). Step G11 has five kinds of change, defined from the module's rows by
record and field (kinds(), never by hand): (a) the supports of the two W records (PE Ws, PH Wy 42: 'Tablet' ->
'Nodule'), (b) the supports of the seven Zg records (PE Zg 6, DRA Zg 1, THE Zg 5, TRO Zg 1, TRO Zg 2, KY Zg 1 and
TY Zg 1: 'Stone object' -> 'Clay object'), (c) the three contexts (PE Zg 6, MA Zb 15, PE Wy 5), (d) the three sites
(DRA Zg 1, LACH Za 1, PETS Wc), (e) the seven glosses.
PATH is R741's layer, then five test layers that carry, cumulatively, the fields of the kinds so far as step G11 has
them (annotations as R741's), then the new layer: the step from the last test layer to the new layer is 'the rest',
R742's annotations (corrections, the open variant, the flags), which no script run on the layer reads. A value that
moves at 'the rest' stops the run. Everything that R741's adoption runs on its one test layer runs here on the last
path layer (all twenty records as G11 has them); on the four layers before it run only the rounds, sources and probes
whose followed values differ between R741's layer and the new one. For every moved value the report records the
values along PATH and the kinds at which it moves ('moves back' where it returns to an earlier value).

What is followed (each, the function that does it):
- R711's seed-0 lists, labels and post-hoc R703 diagnostic: r711_follow(), r703_follow() (R741's runners);
- R712's claims, statuses and diagnostics D1, D2, D5 and the three new ones, D6 (R572's residue on the corpus's own
  core), D7 (R552's printed order of archive sizes) and D8 (C12's quantities as R572 computes them): r712_sources_run()
  and r712_new_diagnostics_pre(). The snapshot of 8202301 has no D6-D8: their values on R741's layer come from R712's
  own post_hoc on R712's cached runs of R741's layer (LINA_R712_RUNS; a missing run is run), at every run, and are
  recorded in before_r742.json beside the snapshot (key r712_new_diagnostics; written again when a diagnostic of
  R712 changes its form, so that a stale record cannot pass for a move);
- R713's X values: x_follow(), and R476's classes record by record, by its own classifier: r476_by_record() (the
  Zakros ledgers that the site's snapshot mistags, and the records that leave or enter LIBATION);
- R714's column, mark and counts, its differences classed by four states of the column, R714's code (as committed at
  R741, or as it stands) by the reports that it reads (those committed at R741, or the new layer's). The rule asks
  what a row's present text owes to each change: R714's own change where the committed code would not write it on
  the new reports, the layer where the present code would not write it on R741's reports, both, or either alone:
  r714_column_on_r741s_layer(), r714_column_of_committed_code(), r714_classify();
- that R711's, R712's and R713's reports do not say 'carried forward' of rows that the commit at HEAD does not hold:
  says_carried_forward(), commit_of(), committed_fingerprints(), carried_forward(), carried_line() (each of the
  three carries its rows forward when the report that it finds has the fingerprint of its inputs; a second run of
  the chain in one round finds the first run's report, not a committed one). The commit at HEAD is looked at, and
  named in the report (key carried_forward_held_against_the_commit) and in the transcript, only where one of the
  three says 'carried forward'. Where none does, as in the committed outputs, the verdict owes nothing to any
  commit and the record does not speak of one: a run of this script alone writes the same record before and after
  the round's commit. A run of the WHOLE chain after the commit does not write the committed outputs again: the
  three find their reports as the commit holds them and carry their rows forward, truly, and their results texts
  and this script's record say so (the record then names that commit). Such outputs are another run's. Where a
  change after the commit needs the chain, its outputs go into a new commit on top of the round's, never into an
  amended one. Where one of the three then still carries its rows forward (the change does not reach its inputs),
  the record names the round's commit, which an amend would remove, and the test's pins of the record are made
  again; where the change reaches the inputs of all three, as a change of the layer does, each runs by itself,
  the record names no commit, and its pins stand;
- the KU-RO rounds: kuro_follow(); R525's inputs under R733's parsers: R741's r525_parser_l on the two layers, and
  r525_on_path() where they move; R699: r699_follow(); R727: r727_rerun() and its pairs; the sign reader's gold:
  rescore_all();
- the readers of annotations and of glosses, the word census, R717's check, the invariants: as R741's;
- the examination (analysis/r742_claims_examined.py, run by the chain before this script): examination() calls its
  capture, recipe, sign_examination, r552_run and r552_values on R741's layer and on the new one, and checks that its
  committed report was made from the new layer;
- changed words: changed_words(), the lines of R711's rounds' results (their result JSON, flattened), of R712's 21
  sources' and of R713's sources' results files on R741's layer and on the new one that differ once every number and
  every hash of an input is masked;
- p-values across a line: p_across(), in the same results files, the p-values that stand on opposite sides of 0.05 or
  of 0.01 on R741's layer and on the new one in lines whose words are the same (the lines paired by their masked form;
  a search by pattern, P_RX, which does not see a p that a table prints in a column under a heading). A source of R712
  that has one runs along the path, and each such p is put with the kinds at which it moves;
- what moves, said by kind of selection: carriers(), from each script's own code (SELECTION_RX; the errata module's
  SEALING_CLASS, ADMIN_NODULE, CULT_STONE_OBJECT, CONTEXT_READERS, NAME_CLASSERS and SITE_READERS, each fragment tested
  by what it does), 'not established' where no selecting code is found.
Library. The runners, parsers and comparisons that R741's adoption wrote (its sandbox, R711-round, R699 and parser-L
runners, its R525, R727 and R714 functions) are imported from analysis/r741_current_corpus_adoption.py as a library,
with their run cache and test-layer folder pointed at this round's (_A.RUNS, _A.TEST_LAYERS); R741's main() is not
called (it stops with a message since R742).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The changes are the lead's decisions on
the user's answer 3 of 2026-11-30 (the errata module's DECISIONS). No reading, value, name or affiliation. Post hoc.
Usage: r742_current_corpus_adoption.py [--snapshot-before REV]. Run caches under LINA_R742_RUNS (default
data/intake/local/r742_runs, gitignored; this script's own runs in its folder 'adoption'), R712's runs of R741's layer
under LINA_R712_RUNS. R727 needs LINA_DAVIS_TABLES and LINA_LINEARB_JS, the rescoring LINA_SIGNREADER_WORK (and
LINA_SIGNREADER_DEFAULT). Where a local input of one of the two is missing, the values of this script's own report
as found on disk are kept, if that report was made on the same layer (it may be an earlier run's of the same round,
not a committed one): kept_from_disk(). The transcript says for each what is kept, or why nothing is, and the
report's key kept_from_the_report_on_disk names them.
Run every job at the lowest CPU priority.
Since R743 (step G12) the current corpus is no longer the layer this round produced. Both of its layers still rebuild
byte for byte (R710 with with_r743=False, with and without R742), and its committed outputs stand; the round does not
run again, because R711-R714 now describe the later layer. R742's errata module, like R729's to R741's, reads R710's
default build() and must not be re-run after R743, and the examination (analysis/r742_claims_examined.py) describes
R742's layer and stops with a message as this script does.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r742"
BEFORE = OUT_DIR / "before_r742.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r742_current_corpus_adoption_results.txt"
EXAMINATION = OUT_DIR / "claims_examined.json"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R741_R727 = ROOT / "reports" / "r741" / "r727_on_corrected_layer.json"
R714_CLASSIFICATION = "reports/r714/cited_rounds_classification.tsv"
RUNS_ROOT = Path(os.environ.get("LINA_R742_RUNS", ROOT / "data" / "intake" / "local" / "r742_runs"))
RUNS = RUNS_ROOT / "adoption"
TEST_LAYERS = ROOT / "data" / "intake" / "local" / "r742_layers"       # inside the repository: R741's write_layer()
PRE_R742_SHA = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"      # R741's layer (8202301)
PRE_R742_LOG_SHA = "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8"  # its changelog
POST_R742_SHA = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"     # R742's layer (f6ee3ad)
SNAPSHOT_REV = "820230160d042826d09e0790de5b91c79c04409f"       # 8202301
LA_PIN = "data/corpus_current/linear_a_current.json"
R711 = "analysis/r711_current_corpus_reruns.py"
R712 = "analysis/r712_synopsis_recheck.py"
R714 = "analysis/r714_round_inventory.py"
R709 = "analysis/r709_plate_collation_errata.py"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_A = _load("r741_adoption_for_r742", "analysis/r741_current_corpus_adoption.py")   # R741's functions, as a library
_A.RUNS, _A.TEST_LAYERS = RUNS, TEST_LAYERS
_A.R525_LAYERS = ("pre_r742", "current")
SCRIPTS, PATTERNS, R713_CURRENT = _A.SCRIPTS, _A.PATTERNS, _A.R713_CURRENT
R525_PARSERS, R525_TESTS, R525_COUNTS = _A.R525_PARSERS, _A.R525_TESTS, _A.R525_COUNTS

# ---------------------------------------------------------------------------- the kinds and the path
# (tag, the step's name, the records the kind must hold): the order is the path's; the records are checked against
# the module's rows (kinds()), which define the kinds
KIND_ORDER = (("w_supports", "the W supports", ("PEWs", "PHWy42")),
              ("zg_supports", "the Zg supports", ("DRAZg1", "KYZg1", "PEZg6", "THEZg5", "TROZg1", "TROZg2",
                                                  "TYZg1")),
              ("contexts", "the contexts", ("MAZb15", "PEWy5", "PEZg6")),
              ("sites", "the sites", ("DRAZg1", "LACHZa1", "PETSWc")),
              ("glosses", "the glosses", ("HT108", "HT113ter", "HT56a", "IOZa3", "KH1", "KH50", "KNZb4")))
PATH = ("pre_r742",) + tuple(k for k, _, _ in KIND_ORDER) + ("current",)
STEPS = tuple(s for _, s, _ in KIND_ORDER) + ("the rest",)
REST = STEPS[-1]
LAST = KIND_ORDER[-1][0]                     # the last path layer before 'the rest': all twenty records
STEP_OF = {k: s for k, s, _ in KIND_ORDER}
# which kinds of selection a kind of change can move (carriers()): the W supports leave 'Tablet' for 'Nodule'; the Zg
# supports leave 'Stone object' for a value in no list; contexts and sites are read by their own selections; the
# glosses are read by no script run on the layer (R741's check of translatedWords)
KIND_SELECTIONS = {"the W supports": ("tablets", "administrative supports", "sealing class",
                                     "classed by its name (the support does nothing)"),
                   "the Zg supports": ("cult supports",), "the contexts": ("context",), "the sites": ("site",),
                   "the glosses": ()}
SELECTION_RX = {
    "tablets": r"""["'][Tt]ablet["']|TABLET_SUPPORTS|ACCOUNT_SUPPORTS""",
}
# the words that step G11 rewrites: none (it changes no label); the glosses are not words that a script reads
G11_WORDS: tuple = ()

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


sha, text_sha, layer_text, log_text, content = _A.sha, _A.text_sha, _A.layer_text, _A.log_text, _A.content


def kinds(r742) -> dict:
    """Step G11's rows by kind, from the module's tables: {kind: [(record, field)]}. A support row of a record whose
    name has a W class is 'w_supports', any other support row 'zg_supports' (the record's name must have Zg), a
    context row 'contexts', a site row 'sites', a gloss edit 'glosses'. Every row is of exactly one kind, and
    each kind holds the records that KIND_ORDER names."""
    out = {k: [] for k, _, _ in KIND_ORDER}
    for rid, spec in sorted(r742.TEXT.items()):
        for m in spec.get("metadata", []):
            field = m[1]
            if field == "support":
                if re.search(r"W[a-z]", rid):
                    out["w_supports"].append((rid, field))
                elif "Zg" in rid:
                    out["zg_supports"].append((rid, field))
                else:
                    raise AssertionError(f"{rid}: a support row of no kind")
            else:
                out[{"context": "contexts", "site": "sites"}[field]].append((rid, field))
        for e in spec.get("edits", []):
            if e[1] != ("translatedWords",):
                raise AssertionError(f"{rid}: an edit of no kind")
            out["glosses"].append((rid, "translatedWords"))
    for k, _, recs in KIND_ORDER:
        if sorted({r for r, _ in out[k]}) != sorted(recs):
            raise AssertionError(f"the kind {k} holds {sorted({r for r, _ in out[k]})}, not {sorted(recs)}")
    return out


def path_layers(before: dict, after: dict, r742) -> dict:
    """The path's test layers' texts: R741's layer with, cumulatively, the fields of the kinds so far as the new layer
    has them; every record keeps R741's annotations and its key order."""
    k, lay, out = kinds(r742), dict(before), {}
    for tag, _, _ in KIND_ORDER:
        for rid, field in k[tag]:
            lay[rid] = {key: (after[rid][field] if key == field else v) for key, v in lay[rid].items()}
        out[tag] = layer_text(lay)
    last = json.loads(out[LAST])
    if any(content(last[r]) != content(after[r]) for r in after):
        raise AssertionError("the last path layer does not carry every field of step G11")
    return out


def steps_of_move(*values) -> str:
    """The steps along PATH at which a value moves, joined with ' + ' ('unchanged' where it moves at none), and
    ' (moves back)' where it returns to a value it had before."""
    moved = [s for s, a, b in zip(STEPS, values, values[1:]) if a != b]
    if not moved:
        return "unchanged"
    runs = [v for i, v in enumerate(values) if i == 0 or v != values[i - 1]]
    back = any(runs[j] == runs[i] for i in range(len(runs)) for j in range(i + 2, len(runs)))
    return " + ".join(moved) + (" (moves back)" if back else "")


def follow(values: list) -> dict:
    return {"values": values, "steps": steps_of_move(*values)}


# ---------------------------------------------------------------------------- what moves, by kind of selection

def selections_of(rel: str, r742) -> dict:
    """The selections that a script's own code makes, each with the first line that shows it: tablets by
    SELECTION_RX; the sealing class, the administrative supports, the cult class of 'Stone object', the readers of
    context, the classers by name and the readers of site by the errata module's SEALING_CLASS, ADMIN_NODULE,
    CULT_STONE_OBJECT, CONTEXT_READERS, NAME_CLASSERS and SITE_READERS (their fragments, each tested by what it does
    there; a reader of site with what it does with the field, or 'not read')."""
    p = ROOT / rel
    if not p.exists():
        return {}
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    out = {}
    for sel, rx in SELECTION_RX.items():
        hit = next((x.strip() for x in lines if re.search(rx, x) and not x.lstrip().startswith("#")), None)
        if hit:
            out[sel] = hit[:160]
    for sel, table in (("sealing class", r742.SEALING_CLASS), ("administrative supports", r742.ADMIN_NODULE),
                       ("cult supports", r742.CULT_STONE_OBJECT), ("context", r742.CONTEXT_READERS),
                       ("classed by its name (the support does nothing)", r742.NAME_CLASSERS)):
        if rel in table:
            out[sel] = table[rel] if isinstance(table[rel], str) else table[rel][0]
    if rel in r742.SITE_READERS:
        frag, does = r742.SITE_READERS[rel]
        out["site"] = f"{frag} ({does})"
    return out


def carriers(rel: str, steps: str, r742) -> dict:
    """For a moved value of `rel` and the kinds at which it moves: the selections of the script's code that the kind
    can move ({step: [selections]}), or 'not established' where the script shows none (or its code was not read)."""
    sels = selections_of(rel, r742)
    out = {}
    for step in STEPS[:-1]:
        if step in steps:
            got = [s for s in KIND_SELECTIONS[step] if s in sels]
            out[step] = got or "not established"
    return out


# ---------------------------------------------------------------------------- changed words

NUM_RX = re.compile(r"[-+]?(?:\d+[.,]?\d*|\.\d+)(?:[eE][-+]?\d+)?")
HEX_RX = re.compile(r"\b[0-9a-fA-F]{32,}\b")      # a hash of an input (sha256 and the like) is masked as a number is


def masked(line: str) -> str:
    return NUM_RX.sub("#", HEX_RX.sub("#", " ".join(line.split())))


def changed_lines(before: str, after: str) -> list:
    """The lines of two results texts that differ once every number and every hash of an input is masked: each
    masked line that the two texts hold a different number of times, with the first original line of each side that
    has it."""
    a, b = before.splitlines(), after.splitlines()
    ca, cb = collections.Counter(masked(x) for x in a), collections.Counter(masked(x) for x in b)
    out = []
    for m in sorted(set(ca) | set(cb)):
        if m and ca[m] != cb[m]:                     # blank lines aside
            out.append({"masked": m, "count": [ca[m], cb[m]],
                        "before": next((x.strip() for x in a if masked(x) == m), None),
                        "after": next((x.strip() for x in b if masked(x) == m), None)})
    return out


def flat(node, path: str = "") -> list:
    """A JSON value's leaves as 'path = value' lines (R711's rounds keep a result, not a results file)."""
    if isinstance(node, dict):
        return [x for k in sorted(node) for x in flat(node[k], f"{path}.{k}")]
    if isinstance(node, list):
        return [x for i, v in enumerate(node) for x in flat(v, f"{path}[{i}]")]
    return [f"{path} = {node}"]


def changed_words(texts: dict) -> dict:
    """{file: (text before, text after)} -> the files that differ at all, and for each the lines that differ once
    every number and every hexadecimal string of 32 characters or more (a hash of an input) is masked (a label, a
    verdict word, an order within a line, a name). The table counts lines: two lines that change places are
    not found (R743's lines_in_another_order() lists those)."""
    differ = sorted(f for f, (a, b) in texts.items() if a != b)
    words = {f: v for f in differ if (v := changed_lines(*texts[f]))}
    hashes = sorted(f for f in differ if HEX_RX.sub("#", texts[f][0]) == HEX_RX.sub("#", texts[f][1]))
    return {"files": len(texts), "files_that_differ": differ, "files_that_differ_in_hashes_alone": hashes,
            "files_with_changed_words": sorted(words), "lines": words}


# ---------------------------------------------------------------------------- p-values across a line

P_LINES = (0.05, 0.01)                       # R458's scale: weak below 0.05, DRIFT below 0.01
# a p-value as the results files print it: a name that is p, q or P, alone or as a part between underscores (p_perm,
# perm_p, p_lo), or pval / pvalue, then '=', '<', '~' or ':' and a number; a bracket may stand between ('p (two-sided,
# 2000x) = 0.0005'). A p that a table prints in a column under a heading has no name beside it and is not seen.
P_RX = re.compile(r"(?<![A-Za-z0-9_])(?:[A-Za-z0-9]+_)*(?:pval(?:ue)?|[pqP])(?:_[A-Za-z0-9]+)*(?:\s*\([^()\n]*\))?"
                  r"\s*[=<~:]\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)")


def p_values(line: str) -> list:
    """The p-values that a line prints by name (P_RX), in order: the numbers from 0 to 1."""
    return [v for v in (float(m.group(1)) for m in P_RX.finditer(line)) if 0.0 <= v <= 1.0]


def paired_lines(before: str, after: str) -> list:
    """The lines of two results texts paired by their masked form: for every masked form that the two texts hold the
    same number of times, its k-th line on one side with its k-th on the other, as (form, k, line, line). A form that
    they hold a different number of times is a changed word (changed_lines()) and is not paired."""
    sides = []
    for text in (before, after):
        by = collections.defaultdict(list)
        for x in text.splitlines():
            by[masked(x)].append(x)
        sides.append(by)
    a, b = sides
    return [(m, k, x, y) for m in sorted(a) if m and len(a[m]) == len(b.get(m, ()))
            for k, (x, y) in enumerate(zip(a[m], b[m]))]


def p_at(text: str, form: str, k: int, j: int):
    """The j-th p-value of the k-th line with the masked form `form` in a results text; None where it has none."""
    hits = [x for x in text.splitlines() if masked(x) == form]
    ps = p_values(hits[k]) if k < len(hits) else []
    return ps[j] if j < len(ps) else None


def p_across(before: str, after: str) -> tuple:
    """The p-values that stand on opposite sides of a line of P_LINES in two results texts, in lines whose words are
    the same: in each pair of paired_lines() that differs, the p-values in order. Returns (the list, the number of
    p-values compared, the number of pairs skipped because their two lines print a different number of p-values)."""
    found, compared, skipped = [], 0, 0
    for form, k, x, y in paired_lines(before, after):
        if x == y:
            continue
        px, py = p_values(x), p_values(y)
        if len(px) != len(py):
            skipped += 1
            continue
        compared += len(px)
        for j, (u, v) in enumerate(zip(px, py)):
            lines = [line for line in P_LINES if (u < line) != (v < line)]
            if lines:
                found.append({"masked": form, "occurrence": k, "p_index": j, "before": u, "after": v,
                              "across": lines, "text_before": x.strip(), "text_after": y.strip()})
    return found, compared, skipped


# ---------------------------------------------------------------------------- the snapshot, and R712's new diagnostics

def snapshot_before(rev: str) -> dict:
    """R711-R714's values and the layer's manifest as committed at `rev` (R741's recipe), and R714's classification
    file (R714_CLASSIFICATION) as committed there, which this round rewords."""
    snap = _A.snapshot_before(rev)
    snap["source"] = snap["source"].replace("before R741", "before R742")
    snap["r714"]["classification_tsv_sha256"] = hashlib.sha256(
        _A._show(rev, R714_CLASSIFICATION).replace(b"\r\n", b"\n")).hexdigest()
    return snap


NEW_DIAGNOSTICS = ("D6_residue_own_core", "D7_r552_archive_order", "D8_c12_computed")
D_SOURCES = {"D1_coverage_actual_denominators": ("r572_coverage_v3",), "D2_ceiling": ("r572_coverage_v3",),
             "D5_lexical_universe": ("r559_formulaicity_index",),
             "D6_residue_own_core": ("r572_coverage_v3", "r559_formulaicity_index"),
             "D7_r552_archive_order": ("r552_survivorship_corrected_economy",),
             "D8_c12_computed": ("r572_coverage_v3",)}


def r712_new_diagnostics_pre(pre: Path) -> dict:
    """R712's D6, D7 and D8 on R741's layer: R712's own post_hoc on R712's runs of that layer (tag 'current', the key
    of R712's run cache; a missing run is run into R712's cache), the 'current' half of each."""
    m = _load("r712_for_r742_new_diagnostics", R712)
    if sha(pre) != PRE_R742_SHA:
        raise AssertionError("the file handed over is not R741's layer")
    stems = sorted({s for k in NEW_DIAGNOSTICS for s in D_SOURCES[k]})
    got = m.run_batch([(s, "current", pre, {}) for s in stems])
    errors = {s: r["error"][-300:] for (s, _), r in got.items() if r.get("error")}
    if errors:
        raise RuntimeError(f"R712's runs of R741's layer fail: {errors}")
    ph = m.post_hoc({s: {"current_dir": got[(s, "current")]["dir"]} for s in stems})
    return {k: ph[k]["current"] for k in NEW_DIAGNOSTICS}


def r712_own_runs(corpus: Path) -> dict:
    """R712's own runs of its 21 sources on `corpus` ({source: run folder}), from R712's run cache (LINA_R712_RUNS)
    under R712's tag for the current corpus, 'current' (a missing run is run into that cache, keyed as R712 keys it)."""
    m = _load("r712_for_r742_own_runs", R712)
    rep = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    got = m.run_batch([(s, "current", corpus, {}) for s in rep["sources"]])
    return {s: got[(s, "current")]["dir"] for s in rep["sources"]}


def r712_sources_run(corpus: Path, tag: str, sources: list | None = None) -> dict:
    """R712's source rounds (all, or `sources`) on `corpus` with R712's runner, cached under this round's runs: each
    claim's values as R712 reads them (None for a claim whose source is not run or fails), the sources that fail,
    and the 'current' half of R712's post-hoc D1, D2, D5, D6, D7 and D8 (None where their sources were not run)."""
    m = _load("r712_for_r742_sources", R712)
    rep = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    run = sources or rep["sources"]
    m.RUNS_DIR = RUNS / "r712_sources"
    got = {s: r for (s, _), r in m.run_batch([(s, tag, corpus, {}) for s in run]).items()}
    errors = {s: r["error"][-300:] for s, r in got.items() if r.get("error")}
    ph = m.post_hoc({s: {"current_dir": r["dir"]} for s, r in got.items()})
    diags = {}
    for k, srcs in D_SOURCES.items():
        if all(s in got and s not in errors for s in srcs):
            v = ph[k]
            diags[k] = v["current"] if isinstance(v, dict) and "current" in v and k != "D2_ceiling" else v
    return {"claims": {c["id"]: None if c["source"] not in got or c["source"] in errors else
                       m.values(c, m.results_text(got[c["source"]], c["source"])) for c in m.CLAIMS},
            "failed": sorted(errors), "run": sorted(run), "diagnostics": diags,
            "dirs": {s: r["dir"] for s, r in got.items()}}


# ---------------------------------------------------------------------------- R727 and R711's R703 diagnostic (CLIs)

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir` (R741's entry point)."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r742", "analysis/r727_davis_syllabotactic_controls.py")
    registered = m.PINS_LF[LA_PIN]
    m.PINS_LF = {k: v for k, v in m.PINS_LF.items() if k != LA_PIN}
    manifest = out / "manifest_for_r727.json"
    manifest.write_text(json.dumps({"outputs": {"linear_a_current.json": sha(corpus_p)}}), encoding="utf-8")
    m.LA_CURRENT, m.LA_MANIFEST = corpus_p, manifest
    real_check = m.check_pins

    def check_pins():
        pins = real_check()
        pins["repository_lf"] = {LA_PIN: text_sha(corpus_p), **pins["repository_lf"]}
        pins["registered_linear_a_pin"] = registered
        return pins

    m.check_pins = check_pins
    m.OUT_DIR, m.OUT_JSON = out, out / "r727.json"
    m.OUT_DRAWS, m.OUT_RESULTS = out / "r727_draws.json", out / "r727_results.txt"
    sys.argv = [str(ROOT / "analysis" / "r727_davis_syllabotactic_controls.py")]
    m.main()


def r727_rerun(corpus: Path) -> dict | None:
    """R727's report on `corpus` (cached by R727's script and the corpus hash); None when its local inputs are
    absent."""
    m = _load("r727_probe_for_r742", "analysis/r727_davis_syllabotactic_controls.py")
    if not (m.DAVIS_TABLES.exists() and m.LB_JS.exists()):
        return None
    key = hashlib.sha256(f"{sha(ROOT / 'analysis' / 'r727_davis_syllabotactic_controls.py')}|{sha(corpus)}".encode()
                         ).hexdigest()[:16]
    out = RUNS / f"r727_{key}"
    if not (out / "r727.json").exists():
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--r727", str(corpus),
                               str(out)], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        if proc.returncode != 0 or not (out / "r727.json").exists():
            raise RuntimeError(f"R727 on {corpus.name}: {proc.stderr[-2000:]}")
    return json.loads((out / "r727.json").read_text(encoding="utf-8"))


def _r703_diagnostic_cli(corpus: str, out_path: str) -> None:
    """Subprocess entry point (string-hash seed 0): R711's post-hoc R703 diagnostic on `corpus`, as R711 runs it."""
    r711 = _load("r711_for_r742_diagnostic_cli", R711)
    r709 = r711.r709
    r703 = _load("r703_for_r742_diagnostic_cli", r711.R703_REL)
    r709.RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=r709.RERUN_TMP_PARENT) as td:
        res, _, _ = r709.run_round("r742diag0", r711.R703_REL, Path(corpus), Path(td),
                                   {"lead_pk": r711._r703_stand_in(r703)})
    Path(out_path).write_text(json.dumps({"labels": r709.labels_of(res), "result": res}, ensure_ascii=False),
                              encoding="utf-8")


def r703_diagnostic_on(r709, r711, corpus: Path, tag: str) -> dict:
    """R711's post-hoc R703 diagnostic on a layer, as R741's r703_diagnostic_on computes it (labels, the p-values that
    differ from R703's committed report, the L4 pairs), cached by the code, the corpus and this entry point."""
    entry = hashlib.sha256(inspect.getsource(_r703_diagnostic_cli).encode("utf-8")).hexdigest()
    key = hashlib.sha256("|".join([sha(ROOT / R709), sha(ROOT / R711), sha(ROOT / r711.R703_REL), sha(corpus),
                                   entry]).encode()).hexdigest()[:16]
    out = RUNS / "r711_rounds" / f"r703diag_{tag}_{key}.json"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".part")
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--r703-diagnostic",
                               str(corpus), str(tmp)], cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not tmp.exists():
            raise RuntimeError(f"R711's R703 diagnostic on {corpus.name}: {proc.stderr[-2000:]}")
        tmp.replace(out)
    diag = json.loads(out.read_text(encoding="utf-8"))
    committed = json.loads(r709.committed_json_path("r703").read_text(encoding="utf-8"))
    moved = r709.numeric_changes(committed, diag["result"])
    pairs = diag["result"]["L4_pk_two_witness"]["aligned"]
    return json.loads(json.dumps({
        "labels_current": diag["labels"], "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
        "pk_pairs": [{k: p[k] for k in ("PKZa11", "PKZa12", "confidence", "where", "differs", "current_PKZa11",
                                        "current_PKZa12", "damage_PKZa11", "damage_PKZa12")} for p in pairs]},
        ensure_ascii=False))


def r711_seed0(r709, rnd: str, corpus: Path, tag: str) -> dict | None:
    """One of R711's rounds on `corpus` under string-hash seed 0, its dependencies run first and handed over as R711
    does (R741's r711_round_run): the run's result, or None where it fails."""
    patches = {}
    for attr, dep in r709.DEPENDS.get(rnd, []):
        res = _A.r711_round_run(r709, dep, corpus, tag, 0, {})
        if "error" in res:
            return None
        p = RUNS / "r711_rounds" / f"{dep}_{tag}0_for_{rnd}.json"
        text = json.dumps(res["result"], ensure_ascii=False)
        if not (p.exists() and p.read_text(encoding="utf-8") == text):
            p.write_text(text, encoding="utf-8")
        patches[attr] = p
    res = _A.r711_round_run(r709, rnd, corpus, tag, 0, patches)
    return None if "error" in res else res


# ---------------------------------------------------------------------------- the sign reader's rescoring

def rescore_all(corpora: dict, r742) -> dict | None:
    """tools/signreader/rescore.py's scoring of the stored held-out readings against each corpus of `corpora` (the
    baseline and every layer of PATH), the held-out documents whose gold moves with R742, and the gold of step G11's
    records along PATH; None when the readings are not on this machine."""
    sys.path.insert(0, str(ROOT / "tools" / "signreader"))
    rs = _load("rescore_for_r742", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in _A.TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    default = os.environ.get("LINA_SIGNREADER_DEFAULT")
    path = Path(default) / "results" / f"reader_eval_{_A.DEFAULT_TAG}.json" if default else None
    if path is not None and path.exists():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["default_reader"] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r742", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
    out["g11_gold"] = {d: {"moves": rs.sc.gold_tokens(d, data["pre_r742"]) != rs.sc.gold_tokens(d, data["current"]),
                           "held_out": d in docs} for d in sorted(r742.TEXT)}
    scores = {tag: [out["readers"][tag][c] for c in PATH] for tag in _A.TAGS}
    out["steps"] = {tag: steps_of_move(*v) for tag, v in scores.items()}
    if "default_reader" in out:
        out["steps"]["default"] = steps_of_move(*(out["default_reader"][c] for c in PATH))
    return json.loads(json.dumps(out, ensure_ascii=False))


# ---------------------------------------------------------------------------- consumers

CONSUMERS = dict(_A.CONSUMERS)
CONSUMERS.update({
    "analysis/r710_current_corpus.py": "the generator (step G11 and R742's annotation pass added behind "
                                       "build(with_r742))",
    "analysis/r741_first_editions_errata.py": "step G10's data and R741's annotation pass; its census describes "
                                              "R741's layer, which its tests rebuild with build(with_r742=False); its "
                                              "main() reads build(), so it is not re-run after R742",
    "analysis/r741_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r742=False); R742's adoption imports its functions",
    "analysis/r742_metadata_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r742_claims_examined.py": "this round's examination, run by the chain before the adoption; its captures "
                                        "on R741's layer and the new one are called here",
    "analysis/r742_current_corpus_adoption.py": "this round",
})


def consumers() -> dict:
    """Tracked scripts in analysis/ and tools/ that name the current corpus, against CONSUMERS (R741's recipe)."""
    try:
        files = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", "analysis", "tools"], capture_output=True,
                                   text=True, check=True).stdout.split())
    except (OSError, subprocess.CalledProcessError):
        files = {p.relative_to(ROOT).as_posix() for d in ("analysis", "tools") for p in (ROOT / d).rglob("*.py")}
    files |= {n for n in CONSUMERS if (ROOT / n).exists()}
    hits = sorted(f for f in files if f.endswith(".py") and (ROOT / f).exists() and re.search(
        r"corpus_current|linear_a_current|r712\.CURRENT", (ROOT / f).read_text(encoding="utf-8", errors="replace")))
    return {"found": hits, "unclassified": [f for f in hits if f not in CONSUMERS],
            "classified_not_found": sorted(n for n in CONSUMERS if n not in hits)}


# ---------------------------------------------------------------------------- invariants

def invariants(before: dict, after: dict, log_before, log_after, r742) -> dict:
    """What moves between R741's layer and the new one: outside 'r710' exactly the fields that step G11's rows name,
    with their values; the change log only by G11 rows (step H unchanged); the annotations in exactly the records R742's
    tables name; no record loses its 'r710' key."""
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    fields = {r: {f: [before[r].get(f), after[r].get(f)] for f in sorted(set(before[r]) | set(after[r]))
                  if f != "r710" and before[r].get(f) != after[r].get(f)} for r in changed}
    declared = {}
    for rid, spec in r742.TEXT.items():
        d = {m[1]: [m[2], m[3]] for m in spec.get("metadata", [])}
        if spec.get("edits"):
            d["translatedWords"] = [before[rid]["translatedWords"], after[rid]["translatedWords"]]
        declared[rid] = d
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))
    named = sorted(set(r742.TEXT) | set(r742.OPEN_VARIANTS) | set(r742.FLAGS_REPLACED) | set(r742.FLAGS))
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "fields_move_as_declared": fields == declared and changed == sorted(r742.TEXT),
            "fields": fields, "annotated_records": annotated, "annotations_move_as_named": annotated == named,
            "changelog": {"gained": len(gained), "lost": len(lost),
                          "gained_by_class": dict(sorted(collections.Counter(r[1] for r in gained).items())),
                          "holds": not lost and all(r[1] == "G11" for r in gained)
                          and len(gained) == sum(1 for r in log_after.rows if r[1] == "G11")},
            "r710_key_dropped": dropped}


# ---------------------------------------------------------------------------- R714: its own change or the layer's

def r714_column_on_r741s_layer(rev: str, d_pre: dict, r712_now: dict) -> dict:
    """R714's corrections column as its present code writes it on R741's layer ({round: text}): R714's corrections()
    on R712's and R713's reports as committed at `rev`, with R712's D6 to D8 on that layer (`d_pre`; the committed
    report has none) beside the baseline halves of the present report."""
    m = _load("r714_for_r742_column", R714)
    r712 = json.loads(_A._show(rev, "reports/r712/synopsis_recheck.json").decode("utf-8"))
    for k in NEW_DIAGNOSTICS:
        r712["post_hoc"][k] = {"baseline": r712_now["post_hoc"][k]["baseline"], "current": d_pre[k]}
    real = m.R712_JSON, m.R713_JSON
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp) / "r712.json", Path(tmp) / "r713.json"
        a.write_text(json.dumps(r712, ensure_ascii=False), encoding="utf-8")
        b.write_bytes(_A._show(rev, "reports/r713/inventory_corrections.json"))
        m.R712_JSON, m.R713_JSON = a, b
        try:
            fixes = m.corrections()
        finally:
            m.R712_JSON, m.R713_JSON = real
    return {f"R{r:03d}": " | ".join(x for x, _ in fx).replace("\t", " ").replace("\n", " ") for r, fx in fixes.items()}


def r714_column_of_committed_code(rev: str, on_committed_reports: bool = False,
                                  reports_rev: str | None = None) -> dict:
    """R714's corrections column as R714's code committed at `rev` writes it ({round: text}): the committed script,
    executed under the present file's name, so that it reads the reports of R712 and R713 in the working tree (it
    knows nothing of R712's D6 to D8); or, as a control, on the two reports committed at `rev`, where it must give
    the column that was committed; or on the two reports committed at `reports_rev` (since R743 regenerated them,
    the reports of R742's layer are those committed with R742, and the working tree's are a later layer's)."""
    mod = types.ModuleType("r714_as_committed_for_r742")
    mod.__file__ = str(ROOT / R714)
    sys.modules[mod.__name__] = mod
    exec(compile(_A._show(rev, R714).decode("utf-8"), mod.__file__, "exec"), mod.__dict__)
    reports_at = rev if on_committed_reports else reports_rev
    with tempfile.TemporaryDirectory() as tmp:
        if reports_at:
            for name, rel in (("R712_JSON", "reports/r712/synopsis_recheck.json"),
                              ("R713_JSON", "reports/r713/inventory_corrections.json")):
                p = Path(tmp) / Path(rel).name
                p.write_bytes(_A._show(reports_at, rel))
                setattr(mod, name, p)
        fixes = mod.corrections()
    return {f"R{r:03d}": " | ".join(x for x, _ in fx).replace("\t", " ").replace("\n", " ") for r, fx in fixes.items()}


def r714_classify(committed: dict, new_code_old_reports: dict, old_code_new_reports: dict, after: dict) -> dict:
    """R714's corrections column in four states ({round: text}): R714's code, as committed at R741 or as it stands,
    by the reports that it reads, those committed at R741 or the new layer's. `committed` is the old code on the old
    reports (the column as R741 committed it), `after` the new code on the new reports (the table as it stands).
    The rule is a decision of this round: for a round whose text differs between `committed` and `after`, it asks
    what the PRESENT text owes to each change. The round moves by R714's own change where the committed code would
    not write the present text on the new reports (`old_code_new_reports` differs from `after`), and with the layer
    where the present code would not write it on R741's reports (`new_code_old_reports` differs from `after`); by
    both, where it owes its text to the two together; and by either alone, where each change alone gives the present
    text. So a change of the code that shows on R741's reports alone is not R714's own here (the committed code
    writes the present text on the new reports), and a move that the committed code alone shows is not the layer's.
    A change of R714's code that acts only where a claim fails shows on the new reports alone (R742: C16's
    correction names the numbers, and C16 holds on R741's layer)."""
    def text(col, rnd):
        return col.get(rnd) or ""
    a, b, c, d = committed, new_code_old_reports, old_code_new_reports, after
    moved = sorted(r for r in set(a) | set(d) if text(a, r) != text(d, r))
    own = [r for r in moved if text(c, r) != text(d, r)]
    layer = [r for r in moved if text(b, r) != text(d, r)]
    return {"moved": moved, "by_r714s_own_change": own, "with_the_layer": layer,
            "by_r714_alone": [r for r in own if r not in layer],
            "with_the_layer_alone": [r for r in layer if r not in own], "both": [r for r in own if r in layer],
            "by_either_alone": [r for r in moved if r not in own and r not in layer],
            "own_change_shows_on_the_new_reports_alone": [r for r in own if text(a, r) == text(b, r)],
            "rows": {r: {"committed": text(a, r), "new_code_on_r741s_reports": text(b, r),
                         "committed_code_on_the_new_reports": text(c, r), "after": text(d, r)} for r in moved}}


# ---------------------------------------------------------------------------- 'carried forward', of what commit?

CARRIED = {"r711": ("reports/r711/current_corpus_reruns.json", "analysis/r711_current_corpus_reruns_results.txt"),
           "r712": ("reports/r712/synopsis_recheck.json", "analysis/r712_synopsis_recheck_results.txt"),
           "r713": ("reports/r713/inventory_corrections.json", "analysis/r713_inventory_corrections_results.txt")}
CARRIED_LINE = "inputs unchanged (fingerprint"            # the line of the three scripts' results texts


def commit_of(rev: str = "HEAD") -> str:
    """The commit that `rev` names when this is called, as its full hash. A revision that does not exist raises
    (subprocess.CalledProcessError)."""
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"],
                          capture_output=True, check=True, text=True).stdout.strip()


def committed_fingerprints(rev: str = "HEAD") -> dict:
    """The fingerprints of R711's, R712's and R713's reports as committed at `rev` ({round: fingerprint}; None where
    that commit holds no such report). The revision is resolved first, and one that does not exist raises: read as
    a commit without reports it would make every 'carried forward' unborne, a true one among them."""
    commit = commit_of(rev)
    out = {}
    for k, (rep, _res) in CARRIED.items():
        held = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{commit}:{rep}"],
                              capture_output=True).returncode == 0
        out[k] = json.loads(_A._show(commit, rep).decode("utf-8")).get("fingerprint") if held else None
    return out


def says_carried_forward(report: dict, text: str) -> bool:
    """Whether a report of R711, R712 or R713 (R711's own key) or its results text (the line of the three scripts)
    says that rows are carried forward."""
    return bool(report.get("carried_forward")) or CARRIED_LINE in text


def carried_forward(reports: dict, texts: dict, fingerprints_at_the_commit: dict) -> dict:
    """For R711, R712 and R713 ({round: its report}, {round: its results text}, {round: the fingerprint of the
    report that a commit holds}): whether the report or its results text says that rows are carried forward and,
    where it does, whether the report has the fingerprint of the one in that commit, and so whether the sentence is
    said of rows that the commit does not hold (`unborne`: said, with another fingerprint, or of a report that the
    commit lacks). Where nothing is said the fingerprints are not looked at and the record does not speak of them:
    the verdict then owes nothing to a commit and is the same whenever the script runs. The commit is the caller's:
    main() takes the one that HEAD names at the run, and records its hash where it is used. Before a round is
    committed that is the round before; after it, a run of the three on unchanged inputs carries the committed rows
    forward and says so truly."""
    out = {}
    for k in reports:
        if not says_carried_forward(reports[k], texts[k]):
            out[k] = {"says_carried_forward": False, "unborne": False}
            continue
        same = (reports[k].get("fingerprint") is not None
                and reports[k].get("fingerprint") == fingerprints_at_the_commit.get(k))
        out[k] = {"says_carried_forward": True, "fingerprint_is_that_of_the_report_in_that_commit": same,
                  "unborne": not same}
    return out


def carried_line(cf: dict, commit: str | None) -> str:
    """The transcript's line on carried_forward()'s record `cf`, in which no round is unborne: without a commit
    where none of the three says 'carried forward'; with the commit against which the sentence was held where one
    of them does."""
    if not any(v["says_carried_forward"] for v in cf.values()):
        return ("CARRIED  none of R711's, R712's and R713's reports and results texts says 'carried forward': each is "
                "written by its own run")
    return (f"CARRIED  held against the commit that HEAD names at this run ({commit[:7]}): "
            + ", ".join(f"{k.upper()} " + ("carried forward from the report in that commit, which holds its rows"
                                           if v["says_carried_forward"] else "written by its own run")
                        for k, v in cf.items()))


# ---------------------------------------------------------------------------- a missing local input

KEPT = "kept"


def kept_from_disk(prev_out: dict, key: str, layer_sha: str) -> tuple:
    """Where a local input is missing (R727's tables, the sign reader's stored readings): the value `key` of this
    script's own report as found on disk (`prev_out`; {} where there is none), kept only if that report was made on
    the layer with the hash `layer_sha`. Returns (the value, KEPT), or (None, why nothing is kept): there is no
    report on disk; it was made on another layer; or it holds no such value."""
    if not prev_out:
        return None, "there is no report of this script on disk"
    if (prev_out.get("layer_sha256") or {}).get("current") != layer_sha:
        return None, "the report on disk was made on another layer"
    if prev_out.get(key) is None:
        return None, "the report on disk, made on this layer, holds none"
    return prev_out[key], KEPT


# ---------------------------------------------------------------------------- R476 record by record

def r476_by_record(baseline: dict, pre: dict, current: dict) -> dict:
    """R476's classes record by record on the baseline, on R741's layer and on the new one, by R476's own features()
    and classify() (imported; its main() is not run): the Zakros records that the baseline has as 'Stone vessel' and
    the new layer as 'Tablet' (the ledgers that the site's snapshot mistags), how many of them are LIBATION on the
    baseline, Zakros's LIBATION records on the baseline and now, whether every record that left LIBATION at Zakros
    is one of those ledgers, and the records of the other sites that leave or enter LIBATION."""
    m = _load("r476_for_r742_by_record", "analysis/r476_document_genre_typology.py")
    corp = {"baseline": baseline, "pre_r742": pre, "current": current}
    cls = {k: {rid: m.classify(m.features(rid, rec))[0] for rid, rec in c.items() if isinstance(rec, dict)}
           for k, c in corp.items()}
    zak = sorted(r for r, rec in baseline.items() if isinstance(rec, dict) and (rec.get("site") or "") == "Zakros")
    mist = [r for r in zak if baseline[r].get("support") == "Stone vessel" and current[r].get("support") == "Tablet"]

    def lib(k: str, rids) -> list:
        return sorted(r for r in rids if cls[k].get(r) == "LIBATION")

    def moves(a: str, b: str) -> dict:
        return {"leave": {r: cls[b].get(r) for r in sorted(cls[a]) if r not in zak and cls[a][r] == "LIBATION"
                          and cls[b].get(r) != "LIBATION"},
                "enter": {r: cls[a].get(r) for r in sorted(cls[b]) if r not in zak and cls[b][r] == "LIBATION"
                          and cls[a].get(r) != "LIBATION"}}
    left = [r for r in lib("baseline", zak) if cls["current"].get(r) != "LIBATION"]
    return {"libation_total": {k: len(lib(k, cls[k])) for k in corp},
            "zakros": {"records": len(zak), "stone_vessel_on_the_baseline_and_tablet_now": len(mist),
                       "of_them_libation_on_the_baseline": len(lib("baseline", mist)),
                       "of_them_not_libation_on_the_baseline": {r: cls["baseline"][r] for r in mist
                                                                if cls["baseline"][r] != "LIBATION"},
                       "libation_on_the_baseline": len(lib("baseline", zak)), "libation_now": lib("current", zak),
                       "left_libation": len(left), "every_one_that_left_is_such_a_ledger": set(left) <= set(mist)},
            "other_sites": {"baseline_to_current": moves("baseline", "current"),
                            "pre_r742_to_current": moves("pre_r742", "current")}}


# ---------------------------------------------------------------------------- the examination

def examination(pre: Path, ex=None) -> dict:
    """The examination's quantities on R741's layer and on the new one, by calling analysis/r742_claims_examined.py's
    functions (its captures are cached): the open-and-opaque core (tokens, types, by register), the residue by R572's
    recipe on the corpus's own core, the words of the notation rule in the core, the sign universe and the share that
    READ signs carry, and R552's order line, label and margin; and whether its committed report names the new layer."""
    ex = ex or _load("r742_claims_examined_for_adoption", "analysis/r742_claims_examined.py")
    corpora = {"pre_r742": pre, "current": CURRENT}
    caps = {t: ex.capture(ex.S572, p, t) for t, p in corpora.items()}
    rec = {t: ex.recipe(c) for t, c in caps.items()}
    signs = ex.sign_examination(caps["pre_r742"]["signs"], caps["current"]["signs"])
    r552 = {t: ex.r552_values(ex._results(ex.r552_run(p, t), ex.S552)) for t, p in corpora.items()}
    keys = ("core_tokens", "core_types", "core_by_register", "oo_moved", "residue", "residue_pct", "criterion_met",
            "everything_written", "notation_words")
    rep = json.loads(EXAMINATION.read_text(encoding="utf-8")) if EXAMINATION.exists() else None
    return {"cores": {t: {k: r[k] for k in keys} for t, r in rec.items()},
            "read_share_pct": {"pre_r742": signs["baseline"]["read_share_pct"],
                               "current": signs["current"]["read_share_pct"]},
            "signs": {"pre_r742": signs["baseline"]["signs"], "current": signs["current"]["signs"]},
            "r552": r552,
            "report_names_the_new_layer": None if rep is None else rep["input_hashes"].get(LA_PIN) == sha(CURRENT)}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    if sha(CURRENT) != POST_R742_SHA:               # before anything is written or built
        raise SystemExit("the current corpus has moved on since R742 (R743 added step G12): R742's layers rebuild "
                         "with R710's build(with_r743=False), and its committed outputs stand")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r742_adoption", "analysis/r710_current_corpus.py")
    r742, r732 = r710.r742, r710.r732
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    kept = {"r727": False, "rescore": False}   # what is kept from the report on disk where a local input is missing
    w("=" * 78)
    w("R742 -- STEP G11 AND R742'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE")
    w("=" * 78)
    w()
    _, after, log_after, *_ = r710.build(with_r743=False)
    _, before, log_before, *_ = r710.build(with_r742=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r742.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R742_SHA, "the pre-R742 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r742.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R742_LOG_SHA, "the pre-R742 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r742)
    assert inv["fields_move_as_declared"], inv["fields"]
    assert inv["annotations_move_as_named"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert not inv["r710_key_dropped"], inv["r710_key_dropped"]
    k = kinds(r742)
    w(f"LAYER    step G11 adopted (the lead's decisions on the user's answer 3 of 2026-11-30): G11 "
      f"{manifest['corrections'].get('G11')} rows in {len(r742.TEXT)} records; H {manifest['corrections'].get('H')} "
      f"rows, as before; the fields that move are those the rows name: {inv['fields_move_as_declared']}")
    for tag, step, _ in KIND_ORDER:
        w(f"         {step}: " + ", ".join(f"{r} {f}" for r, f in k[tag]))
    w(f"         annotations move in {len(inv['annotated_records'])} records, those R742's tables name; current corpus "
      f"sha256 {PRE_R742_SHA[:16]}... -> {sha(CURRENT)[:16]}...")
    # --- R712's new diagnostics on R741's layer, beside the snapshot
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    new_pre = r712_new_diagnostics_pre(pre)
    if prev.get("r712_new_diagnostics") != new_pre:          # absent, or recorded by an earlier form of a diagnostic
        prev["r712_new_diagnostics"] = new_pre
        BEFORE.write_text(json.dumps(prev, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    w("BEFORE   R712's new diagnostics on R741's layer (R712's post_hoc on its cached runs; not in the snapshot): "
      + ", ".join(prev["r712_new_diagnostics"]))
    w()
    # --- the path
    texts = path_layers(before, after, r742)
    paths = {"pre_r742": pre, **{t: _A.write_layer(t, x) for t, x in texts.items()}, "current": CURRENT}
    dicts = {"pre_r742": before, **{t: json.loads(x) for t, x in texts.items()}, "current": after}
    w("PATH     " + " | ".join(f"{t} {sha(p)[:12]}..." for t, p in paths.items()))
    rest_moves: list = []

    def note(what: str, steps: str) -> None:
        if REST in steps:
            rest_moves.append(f"{what} ({steps})")
    # --- the word census and R717
    wc = _A.word_census(before, after)
    counts = {t: _A.word_counts(x) for t, x in dicts.items()}
    words = {name: {t: follow([counts[x][name].get(t, 0) for x in PATH]) for t in wc[name]["tokens_moved"]}
             for name in ("standard", "r705")}
    for name, v in words.items():
        for t, f in v.items():
            note(f"words {name} {t}", f["steps"])
    w(f"WORDS    standard damage filter: {wc['standard']['types']} types, {wc['standard']['tokens']} tokens; R705's "
      f"lexicon {wc['r705']['types']} / {wc['r705']['tokens']}; tokens that move: "
      + (", ".join(f"{t} {f['steps']}" for v in words.values() for t, f in v.items()) or "none"))
    ty2 = {"pre_r742": _A.r717_ty2(before), "current": _A.r717_ty2(after)}
    # --- R711-R714 before and after
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
    assert r711["input_hashes"]["current"] == r712["input_hashes"]["current"] == sha(CURRENT), "R711/R712 stale"
    assert r713["input_hashes"]["current"] == sha(CURRENT), "R713 not regenerated"
    assert r714.get("corrections_refreshed_by") == "r742", "R714 not regenerated (--refresh-corrections r742)"
    cf_reports = {"r711": r711, "r712": r712, "r713": r713}
    cf_texts = {k: (ROOT / res).read_text(encoding="utf-8") for k, (_rep, res) in CARRIED.items()}
    # the commit that HEAD names at this run is looked at, and recorded, only where one of the three says the sentence
    head = commit_of("HEAD") if any(says_carried_forward(cf_reports[k], cf_texts[k]) for k in cf_reports) else None
    cf = carried_forward(cf_reports, cf_texts, committed_fingerprints(head) if head else {})
    if any(v["unborne"] for v in cf.values()):
        raise SystemExit(f"carried forward, and the commit at HEAD ({head[:7]}) does not hold the rows: "
                         f"{sorted(k for k, v in cf.items() if v['unborne'])}. Each of R711, R712 and R713 carries its "
                         "rows forward from the report that it finds; put the report committed at HEAD back (git show "
                         "HEAD:<report>) and run the round again before the adoption")
    w(carried_line(cf, head))
    lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
    lab_moved = sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v)
    num_moved = {}
    for r in r711["rows"]:
        old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(r["round"], [])}
        new = {p: b for p, _, b in r["moved_p_or_power"]}
        d = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
        if d or prev["r711"]["n_moved"].get(r["round"]) != r["n_moved"]:
            num_moved[r["round"]] = {"n_moved": [prev["r711"]["n_moved"].get(r["round"]), r["n_moved"]], "values": d}
    diag_old, diag_new = prev["r711"]["post_hoc_r703"], r711["post_hoc_r703"]
    diag_moved = sorted(x for x in diag_old if diag_old[x] != diag_new.get(x))
    w(f"R711     verdict {prev['r711']['verdict']} -> {r711['verdict']}; labels that move: {lab_moved or 'none'}; "
      f"rounds whose seed-0 values move: {sorted(num_moved) or 'none'}; parts of its post-hoc diagnostic on R703 "
      f"that move: {diag_moved or 'none'}")
    claims = {}
    for row in r712["rows"]:
        old = prev["r712"]["claims"].get(row["id"], {})
        if old.get("status") != row["status"] or old.get("current") != row["current"]:
            claims[row["id"]] = {"status": [old.get("status"), row["status"]],
                                 "current": [old.get("current"), row["current"]]}
    d_pre, d_now = dict(prev["r712_new_diagnostics"]), {}
    for key in D_SOURCES:                    # D1 and D2 are one value each; the others have a 'current' half
        whole = key in ("D1_coverage_actual_denominators", "D2_ceiling")
        if key not in NEW_DIAGNOSTICS:
            d_pre[key] = prev["r712"]["post_hoc"][key] if whole else prev["r712"]["post_hoc"][key]["current"]
        d_now[key] = r712["post_hoc"][key] if whole else r712["post_hoc"][key]["current"]
    d_moved = sorted(k for k in D_SOURCES if d_pre.get(k) != d_now.get(k))
    d_other = {k: prev["r712"]["post_hoc"].get(k) == v for k, v in r712["post_hoc"].items() if k not in D_SOURCES}
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {sorted(claims) or 'none'}; "
      f"diagnostics that move (D1, D2, D5 and the new D6, D7, D8): {d_moved or 'none'}; its other diagnostics, which "
      f"the path does not follow, equal the snapshot's: "
      + (", ".join(f"{k} {'yes' if same else 'NO'}" for k, same in sorted(d_other.items())) or "none"))
    x_moved = {x: [prev["r713"][x], v] for x, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][x] != v}
    w(f"R713     values that move: {sorted(x_moved) or 'none'}")
    by_rec = r476_by_record(json.loads(BASELINE.read_text(encoding="utf-8")), before, after)
    x2_totals = {"baseline": r713["X2"]["baseline"]["libation_total"], "pre_r742": prev["r713"]["X2_current"][
        "libation_total"], "current": r713["X2"]["current"]["libation_total"]}
    if by_rec["libation_total"] != x2_totals:
        raise SystemExit("R476's classifier, imported, does not give R713's LIBATION totals: "
                         f"{by_rec['libation_total']} against {x2_totals}")
    z, o = by_rec["zakros"], by_rec["other_sites"]
    w(f"R476     record by record (its own classifier, imported; LIBATION {by_rec['libation_total']}, R713's totals): "
      f"Zakros has {z['records']} records, {z['stone_vessel_on_the_baseline_and_tablet_now']} of them 'Stone vessel' "
      f"on the baseline and 'Tablet' now, of which {z['of_them_libation_on_the_baseline']} are LIBATION on the "
      f"baseline (not: {z['of_them_not_libation_on_the_baseline'] or 'none'}); LIBATION at Zakros "
      f"{z['libation_on_the_baseline']} -> {len(z['libation_now'])} ({', '.join(z['libation_now']) or 'none'}); "
      f"{z['left_libation']} left, every one such a ledger: {z['every_one_that_left_is_such_a_ledger']}")
    for name, key in (("baseline to the new layer", "baseline_to_current"), ("R741's layer to the new one",
                                                                              "pre_r742_to_current")):
        w(f"         other sites, {name}: {len(o[key]['leave'])} leave LIBATION "
          f"({', '.join(f'{r} {c}' for r, c in o[key]['leave'].items()) or 'none'}), {len(o[key]['enter'])} enter "
          f"({', '.join(o[key]['enter']) or 'none'})")
    with (ROOT / "reports" / "r714" / "current_results.tsv").open(encoding="utf-8", newline="") as fh:
        cur714 = {row["round"]: row["corrected_by_r712_r713"]
                  for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}
    mid714 = r714_column_on_r741s_layer(SNAPSHOT_REV, prev["r712_new_diagnostics"], r712)
    ctl714 = r714_column_of_committed_code(SNAPSHOT_REV, on_committed_reports=True)
    if any((ctl714.get(r) or "") != (text or "") for r, text in prev["r714"]["corrected_by_r712_r713"].items()):
        raise SystemExit("R714's committed code, executed on the committed reports, does not give the committed "
                         "column: the four states of the column cannot be trusted")
    cls714 = r714_classify(prev["r714"]["corrected_by_r712_r713"], mid714,
                           r714_column_of_committed_code(SNAPSHOT_REV), cur714)
    cls714["control_committed_code_on_committed_reports_gives_the_committed_column"] = True
    cls714["by_marks_alone"] = _A.r714_column_moves(prev["r714"]["corrected_by_r712_r713"], cur714,
                                                    r714["downgrades_marked"])["by_marks_alone"]
    counts714 = {k: [prev["r714"][k], r714[k]] for k in ("important_results_that_hold", "downgraded")}
    counts714["corrected_rounds"] = [len(prev["r714"]["corrected_rounds"]), len(r714["corrected_rounds"])]
    classification_moved = prev["r714"]["classification_tsv_sha256"] != text_sha(ROOT / R714_CLASSIFICATION)
    w(f"R714     the column moves in {cls714['moved'] or 'none'}: by R714's own change (its code as committed at "
      f"R741 would not write the present text on the new reports) {cls714['by_r714s_own_change'] or 'none'}, of them "
      f"a change that shows on the new reports alone {cls714['own_change_shows_on_the_new_reports_alone'] or 'none'}; "
      f"with the layer (its present code would not write the present text on R741's reports) "
      f"{cls714['with_the_layer'] or 'none'}; both {cls714['both'] or 'none'}; by either alone "
      f"{cls714['by_either_alone'] or 'none'}; the classification "
      f"file is reworded (R714's own change): {classification_moved}; held / downgraded / corrected rounds "
      + "; ".join(f"{k} {v[0] if not isinstance(v[0], list) else len(v[0])} -> "
                  f"{v[1] if not isinstance(v[1], list) else len(v[1])}" for k, v in counts714.items()))
    w()
    # --- what runs on the path layers: everything of R741's kind on the last, only what moved on the others
    sources = {}
    r709m = r710.r709
    r711m = _load("r711_for_r742", R711)
    cache = _A.r709_job_cache(r709m)
    rounds711 = sorted(set(lab_moved) | set(num_moved))
    for rnd in rounds711:
        rows_t = {t: _A.r711_test_row(r709m, r711m, rnd, paths[t], t, cache) for t, _, _ in KIND_ORDER}
        now = next(r for r in r711["rows"] if r["round"] == rnd)
        labels = [prev["r711"]["labels_current"].get(rnd), *(rows_t[t]["labels_current"] for t, _, _ in KIND_ORDER),
                  now["labels_current"]]
        n = [prev["r711"]["n_moved"].get(rnd), *(rows_t[t]["n_moved"] for t, _, _ in KIND_ORDER), now["n_moved"]]
        maps = [{p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])},
                *({p: b for p, _, b in rows_t[t]["moved_p_or_power"]} for t, _, _ in KIND_ORDER),
                {p: b for p, _, b in now["moved_p_or_power"]}]
        vals = {p: follow([m_.get(p) for m_ in maps]) for p in sorted(set(maps[0]) | set(maps[-1]))
                if maps[0].get(p) != maps[-1].get(p)}
        sources.setdefault("r711", {})[rnd] = {"labels": follow(labels), "n_moved": follow(n), "values": vals,
                                               "last_equals_new": {key: rows_t[LAST][key] == now[key]
                                                                   for key in ("labels_current", "moved_p_or_power",
                                                                               "n_moved")},
                                               "carriers": None}
        steps = " + ".join(sorted({v["steps"] for v in vals.values()} | {follow(labels)["steps"]}))
        sources["r711"][rnd]["carriers"] = carriers(dict(r709m.RERUN_ROUNDS)[rnd], steps, r742)
        for p, v in vals.items():
            note(f"R711 {rnd} {p}", v["steps"])
        note(f"R711 {rnd} labels", follow(labels)["steps"])
        w(f"  R711 {rnd}: labels {follow(labels)['steps']}; values moved " + " | ".join(str(x) for x in n)
          + "; by value: "
          + ", ".join(f"{p.rsplit('.', 1)[-1]} {v['steps']}" for p, v in list(vals.items())[:4]))
    if diag_moved:
        dg = {t: r703_diagnostic_on(r709m, r711m, paths[t], t) for t, _, _ in KIND_ORDER}
        was = {p: b for p, _, b in diag_old["moved_p_or_power"]}
        now_ = {p: b for p, _, b in diag_new["moved_p_or_power"]}
        maps = [was, *({p: b for p, _, b in dg[t]["moved_p_or_power"]} for t, _, _ in KIND_ORDER), now_]
        sources["r711_r703_diagnostic"] = {p: follow([m_.get(p) for m_ in maps]) for p in sorted(set(was) | set(now_))
                                           if was.get(p) != now_.get(p)}
        for p, v in sources["r711_r703_diagnostic"].items():
            note(f"R711's R703 diagnostic {p}", v["steps"])
            w(f"  R711's diagnostic on R703 {p}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}")
    r699 = {t: _A.r699_run(paths[t], t) for t in ("pre_r742", "current")}
    if r699["pre_r742"] != r699["current"]:
        r699 = {t: _A.r699_run(p, t) for t, p in paths.items()}
        sources["r699"] = follow(list(r699.values()))
        note("R699", sources["r699"]["steps"])
    # R712: every source on the last path layer where anything moved; on the four before it only the moved ones
    if claims or d_moved:
        src_last = r712_sources_run(paths[LAST], LAST)
        m712 = _load("r712_for_r742_status", R712)
        source_of = {c["id"]: c["source"] for c in m712.CLAIMS}
        moved_sources = sorted({source_of[c] for c in claims} | {s for d in d_moved for s in D_SOURCES[d]})
        src = {t: r712_sources_run(paths[t], t, moved_sources) for t, _, _ in KIND_ORDER[:-1]}
        src[LAST] = src_last
        by_claim = {}
        for cid, m in claims.items():
            vals = [m["current"][0] or {}, *((src[t]["claims"][cid] or {}) for t, _, _ in KIND_ORDER),
                    m["current"][1] or {}]
            by_claim[cid] = {x: follow([v.get(x) for v in vals]) for x in sorted(set(vals[0]) | set(vals[-1]))
                             if vals[0].get(x) != vals[-1].get(x)}
            for x, v in by_claim[cid].items():
                note(f"R712 {cid} {x}", v["steps"])
                v["carriers"] = carriers(f"analysis/{source_of[cid]}.py", v["steps"], r742)
                w(f"  R712 {cid} {x}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}; carried by "
                  f"{v['carriers'] or 'none'}")
        by_diag = {}
        for d in d_moved:
            vals = [d_pre.get(d), *(src[t]["diagnostics"].get(d) for t, _, _ in KIND_ORDER), d_now.get(d)]
            by_diag[d] = follow(vals)
            by_diag[d]["carriers"] = carriers(f"analysis/{D_SOURCES[d][0]}.py", by_diag[d]["steps"], r742)
            note(f"R712 {d}", by_diag[d]["steps"])
            w(f"  R712 {d} -> {by_diag[d]['steps']}")
        sources["r712"] = {"claims": by_claim, "diagnostics": by_diag, "sources_on_earlier_layers": moved_sources,
                           "last_layer_failed": src_last["failed"]}
    # R713
    for x, script, reader in (("X2_current", R713_CURRENT[0], _A.r476_x2), ("X3_current", R713_CURRENT[1], _A.r479_x3)):
        if x in x_moved:
            vals = [x_moved[x][0], *(reader(_A.sandbox_run(Path(script).name, paths[t], t, strict=False))
                                     for t, _, _ in KIND_ORDER), x_moved[x][1]]
            sources.setdefault("r713", {})[x] = {key: follow([v[key] for v in vals]) for key in vals[0]
                                                 if vals[0][key] != vals[-1][key]}
            for key, v in sources["r713"][x].items():
                note(f"R713 {x} {key}", v["steps"])
                v["carriers"] = carriers(script, v["steps"], r742)
                w(f"  R713 {x} {key}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}; carried by "
                  f"{v['carriers'] or 'none'}")
    # the KU-RO rounds
    ku_texts = {rnd: {t: _A.sandbox_run(s, paths[t], t) for t in ("pre_r742", "current")} for rnd, s in SCRIPTS.items()}
    ku_same = {rnd: v["pre_r742"] == v["current"] for rnd, v in ku_texts.items()}
    for rnd, same in ku_same.items():
        if not same:
            txts = [ku_texts[rnd]["pre_r742"], *(_A.sandbox_run(SCRIPTS[rnd], paths[t], t) for t, _, _ in KIND_ORDER),
                    ku_texts[rnd]["current"]]
            sources.setdefault("kuro", {})[rnd] = {"steps": steps_of_move(*txts),
                                                   "diff": _A.results_diff(txts[0], txts[-1])}
            note(f"{rnd.upper()}'s results file", sources["kuro"][rnd]["steps"])
    w("KU-RO    results files identical on R741's layer and on the new one: "
      + ", ".join(f"{rnd.upper()} {'yes' if same else 'NO'}" for rnd, same in ku_same.items()))
    for rnd, v in sources.get("kuro", {}).items():
        d = v["diff"]
        w(f"  {rnd.upper()}: {d['removed']} lines removed and {d['added']} added, in {len(d['blocks'])} places, at "
          f"{v['steps']} (aligned by difflib; before -> after):")
        for blk in d["blocks"]:
            if len(blk["before"]) == len(blk["after"]):
                for x, y in zip(blk["before"], blk["after"]):
                    w(f"    '{x}' -> '{y}'")
            else:
                for x in blk["before"]:
                    w(f"    removed: '{x}'")
                for y in blk["after"]:
                    w(f"    added: '{y}'")
    # R525 under R733's parsers
    r525 = _A.r525_parser_l({"pre_r742": before, "current": after})
    r525_moves = any(r525["inputs_moved"][p][t]["moved"] or not r525["inputs_moved"][p][t]["pool_equal"]
                     for p in R525_PARSERS for t in R525_TESTS) or any(
        r525["inputs_moved"][p][x][0] != r525["inputs_moved"][p][x][1] for p in R525_PARSERS for x in R525_COUNTS)
    if r525_moves:
        r733 = _load("r733_for_r742", _A.R733)
        mods = {p: r733.load_r525(p) for p in R525_PARSERS}
        keyed = {p: [] for p in R525_PARSERS}
        for t in PATH:
            s_ = hashlib.sha256(layer_text(dicts[t]).encode("utf-8")).hexdigest()
            for p in R525_PARSERS:
                inp = _A.r525_inputs(r733, mods[p], t, dicts[t], s_)
                keyed[p].append({**inp["keyed"], **{x: inp["pools"][x] for x in R525_COUNTS}})
        sources["r525"] = {p: {key: steps_of_move(*(v[key] for v in keyed[p])) for key in keyed[p][0]
                               if keyed[p][0][key] != keyed[p][-1][key]} for p in R525_PARSERS}
        for p, v in sources["r525"].items():
            for key, st in v.items():
                note(f"R525 {p} {key}", st)
    w(f"R525     R714's mark on the new layer: C22 under L {r525['c22_under_L']}; the premise holds: "
      f"{r525['mark_premise_holds']}; inputs move: {r525_moves}")
    # R727's pairs, and R727 itself
    m727 = _load("r727_pairs_for_r742", "analysis/r727_davis_syllabotactic_controls.py")
    pairs = {t: _A.r727_pairs_of(m727, x) for t, x in dicts.items()}
    pair_src = {"-".join(p): follow([p in pairs[t] for t in PATH])
                for p in sorted((pairs["pre_r742"] - pairs["current"]) | (pairs["current"] - pairs["pre_r742"]))}
    for q, v in pair_src.items():
        note(f"R727 pair {q}", v["steps"])
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": _A.r727_compare(json.loads(R727_REPORT.read_text(encoding="utf-8")), rep),
                  "vs_r741_rerun": _A.r727_compare(json.loads(R741_R727.read_text(encoding="utf-8")), rep),
                  "pairs": pair_src, "path": None}
        if _A.r727_moves(cmp727["vs_r741_rerun"]):
            reps = [json.loads(R741_R727.read_text(encoding="utf-8")),
                    *(r727_rerun(paths[t]) for t, _, _ in KIND_ORDER), rep]
            cmp727["path"] = {"summary": steps_of_move(*(x["summary"] for x in reps)),
                              "rates": steps_of_move(*(x["rates"] for x in reps)),
                              "stage_c": steps_of_move(*(x["stage_c"] for x in reps))}
            for key, st in cmp727["path"].items():
                note(f"R727 {key}", st)
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        c727 = cmp727["vs_r741_rerun"]
        w(f"R727     against R741's re-run: verdict A {c727['verdict_A'][0]} -> {c727['verdict_A'][1]}; verdict B "
          f"{c727['verdict_B'][0]} -> {c727['verdict_B'][1]}; anything moves: {_A.r727_moves(c727)}; attested sign "
          f"pairs that enter or leave: {sorted(pair_src) or 'none'}")
    else:
        cmp727, why = kept_from_disk(prev_out, "r727", sha(CURRENT))
        kept["r727"] = why == KEPT
        w("R727     local inputs absent: " + (
            "the comparison of this script's report as found on disk, made on this layer, is kept" if kept["r727"]
            else f"no comparison ({why})"))
    # the sign reader
    resc = rescore_all({"baseline": BASELINE, **paths}, r742)
    if resc is None:
        resc, why = kept_from_disk(prev_out, "rescore", sha(CURRENT))
        kept["rescore"] = why == KEPT
        w("RESCORE  the stored readings are not on this machine: " + (
            "the rescoring of this script's report as found on disk, made on this layer, is kept" if kept["rescore"]
            else f"no rescoring ({why})"))
    else:
        for key, st in resc["steps"].items():
            note(f"rescore {key}", st)
        w("RESCORE  held-out documents whose gold moves with R742: "
          f"{sorted(resc.get('gold_changed') or []) or 'none'}; the readers along the path: "
          + ", ".join(f"{key} {st}" for key, st in resc["steps"].items()))
    # the examination
    exa = examination(pre)
    w(f"EXAMINE  the core {exa['cores']['pre_r742']['core_tokens']} -> {exa['cores']['current']['core_tokens']} "
      f"tokens; "
      f"residue {exa['cores']['pre_r742']['residue_pct']}% -> {exa['cores']['current']['residue_pct']}%; READ share "
      f"{exa['read_share_pct']['pre_r742']} -> {exa['read_share_pct']['current']}; R552 "
      f"{exa['r552']['pre_r742']['label']} -> {exa['r552']['current']['label']}; the committed examination names "
      f"the new layer: {exa['report_names_the_new_layer']}")
    # changed words: R711's rounds (seed 0), R712's sources, R713's sources, on R741's layer and on the new one
    texts_cw = {}
    for rnd, rel in r709m.RERUN_ROUNDS:
        a, b = (r711_seed0(r709m, rnd, paths[t], t) for t in ("pre_r742", "current"))
        if a is not None and b is not None:
            texts_cw[f"r711 {rnd}"] = ("\n".join(flat(a["result"])), "\n".join(flat(b["result"])))
    dirs_pre, dirs_cur = r712_own_runs(pre), r712_own_runs(CURRENT)
    for s in r712["sources"]:
        a, b = (Path(x[s]) / "files" / "analysis" / f"{s}_results.txt" for x in (dirs_pre, dirs_cur))
        if a.exists() and b.exists():
            texts_cw[f"r712 {s}"] = (a.read_text(encoding="utf-8", errors="replace"),
                                     b.read_text(encoding="utf-8", errors="replace"))
    for script in R713_CURRENT:
        texts_cw[f"r713 {Path(script).stem}"] = tuple(_A.sandbox_run(Path(script).name, paths[t], t, strict=False)
                                                      for t in ("pre_r742", "current"))
    cw = changed_words(texts_cw)
    w(f"WORDS    results files compared once every number is masked: {cw['files']}; that differ at all: "
      f"{len(cw['files_that_differ'])}, of them in the hashes of their inputs alone "
      f"{len(cw['files_that_differ_in_hashes_alone'])}; with changed words: {cw['files_with_changed_words'] or 'none'}")
    for f, lines in cw["lines"].items():
        for x in lines:
            if x["before"] is None:
                w(f"  {f}: on the new layer alone: '{x['after']}'")
            elif x["after"] is None:
                w(f"  {f}: on R741's layer alone: '{x['before']}'")
            else:
                w(f"  {f}: '{x['before']}' -> '{x['after']}'")
    # p-values across a line in lines whose words are the same; a source of R712 that has one runs along the path
    pa, pa_compared, pa_skipped = {}, {}, 0
    for f, (a, b) in sorted(texts_cw.items()):
        if a != b:
            found, compared, skipped = p_across(a, b)
            pa_skipped += skipped
            if compared:
                pa_compared[f] = compared
            if found:
                pa[f] = found
    for f, found in pa.items():
        if not f.startswith("r712 "):
            continue
        s = f.split(" ", 1)[1]
        along = {"pre_r742": texts_cw[f][0], "current": texts_cw[f][1]}
        for t, _, _ in KIND_ORDER:
            got = r712_sources_run(paths[t], t, [s])
            if s in got["failed"]:
                raise RuntimeError(f"{s} fails on the path layer {t}")
            along[t] = (Path(got["dirs"][s]) / "files" / "analysis" / f"{s}_results.txt").read_text(
                encoding="utf-8", errors="replace")
        for x in found:
            x["path"] = follow([p_at(along[t], x["masked"], x["occurrence"], x["p_index"]) for t in PATH])
            x["carriers"] = carriers(f"analysis/{s}.py", x["path"]["steps"], r742)
            note(f"the p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
    w(f"PVALUES  p-values on opposite sides of {' or of '.join(str(x) for x in P_LINES)} on the two layers in lines "
      f"whose words are the same (by pattern; a p in a table column is not seen): "
      f"{sum(len(v) for v in pa.values())} in {len(pa)} files, of {sum(pa_compared.values())} p-values compared in "
      f"{len(pa_compared)} files; pairs skipped: {pa_skipped}")
    for f, found in pa.items():
        for x in found:
            w(f"  {f}: {x['before']} -> {x['after']}"
              + (f" [{x['path']['steps']}: " + " | ".join(str(v) for v in x["path"]["values"]) + "]"
                 if "path" in x else "")
              + f" '{x['text_after'][:100]}'")
    w()
    if rest_moves:
        w("STOP     values move between the last path layer and the new layer, which differ only in R742's "
          "annotations:")
        for x in rest_moves:
            w(f"  {x}")
        raise SystemExit("R742's adoption stops: a value moves at 'the rest' (R742's annotations): "
                         + "; ".join(rest_moves))
    cons = consumers()
    twr = _A.translated_words_readers(r709m)
    ann = _A.annotation_readers(twr["scripts"])
    w(f"CONSUMERS of the current corpus: {len(cons['found'])}; unclassified: {cons['unclassified'] or 'none'}")
    w(f"TRANSLATEDWORDS scripts that name translatedWords: {twr['read_translatedWords'] or 'none'}; that name the "
      f"annotations: {ann or 'none'}")
    result = {"round": "r742", "post_hoc": True, "adopted": "r742_metadata_errata", "decisions": r742.DECISIONS,
              "kinds": {t: [list(x) for x in v] for t, v in k.items()}, "invariants": inv,
              "layer_sha256": {"pre_r742": PRE_R742_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r742": PRE_R742_LOG_SHA},
              "path": {"layers": list(PATH), "steps": list(STEPS),
                       "layers_sha256": {t: sha(p) for t, p in paths.items()}},
              "word_census": wc, "words_along_the_path": words, "r717_ty2": ty2,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r703_diagnostic_moved": diag_moved},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": claims,
                       "diagnostics_moved": d_moved, "diagnostics": {"pre_r742": d_pre, "current": d_now},
                       "other_diagnostics_equal_the_snapshots": d_other},
              "carried_forward": cf, "carried_forward_held_against_the_commit": head,
              "r476_by_record": by_rec, "kept_from_the_report_on_disk": kept,
              "r713": {"moved": x_moved},
              "r714": {"classification": cls714, "counts": counts714, "classification_file_reworded":
                       classification_moved, "marks": r714["downgrades_marked"],
                       "marks_as_before": r714["downgrades_marked"] == prev["r714"]["downgrades_marked"]},
              "kuro_identical_pre_vs_current": ku_same, "r525_parser_l": r525, "r525_moves": r525_moves,
              "r727": cmp727, "rescore": resc, "examination": exa, "changed_words": cw,
              "p_values_across": {"lines": list(P_LINES), "pattern": P_RX.pattern, "compared": pa_compared,
                                  "pairs_skipped": pa_skipped, "found": pa},
              "sources_of_moves": {**sources, "moves_at_the_rest": rest_moves},
              "consumers": cons, "translated_words_readers": twr, "annotation_readers": ann,
              "input_hashes": {"before_r742.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r742_module": text_sha(ROOT / "analysis" / "r742_metadata_errata.py"),
                               "examination": text_sha(EXAMINATION) if EXAMINATION.exists() else None}}
    result = json.loads(json.dumps(result, ensure_ascii=False))
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--r727":
        _r727_cli(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 3 and sys.argv[1] == "--r703-diagnostic":
        _r703_diagnostic_cli(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 2 and sys.argv[1] == "--snapshot-before":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        BEFORE.write_text(json.dumps(snapshot_before(sys.argv[2]), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{BEFORE.relative_to(ROOT).as_posix()} written from the reports committed at {sys.argv[2]}")
    else:
        main()
