"""
R743 -- STEP G12 AND R743'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE
=========================================================================================================

Why. analysis/r743_petras_first_edition_errata.py records the lead's decisions on the user's answer 4 of 2026-12-06 as
step G12 (after G11 and before H; six rows in five records, change ids R743-01 to R743-05): two records change in
their text (PE Zb 3's one token becomes two sign groups and a ligature; PE Zc 4 keeps one of the two readings that it
held as text) and three in a field outside it (the sites of AN Zb 1 and IN Zb 1, the support of PK Zg 22), with an
inherited open variant resolved, five new ones, notes on three others, five flag texts replaced in place and eleven
new flags. R710's build gains step G12 and R743's annotation pass behind build(with_r743), and the current corpus is
regenerated. The baseline stays frozen. This script shows what the new layer moves in everything that reads the
current corpus, and attributes every moved value that it follows to the KIND of change at which it moves.

The kinds and the path of test layers (post hoc). Step G12 has four kinds of change, defined from the module's rows by
record and field (kinds(), never by hand): (a) PE Zb 3's sign groups, (b) PE Zc 4's one reading, (c) the two sites
(AN Zb 1, IN Zb 1), (d) PK Zg 22's support. PATH is R742's layer, then four test layers that carry, cumulatively, the
fields of the kinds so far as the new layer has them (a text kind carries the record's five text fields, with step
H's marks as the new layer has them; annotations as R742's), then the new layer: the step from the last test layer
to the new layer is 'the rest', R743's annotations (corrections, the variants, the flags), which no script run on
the layer reads. A value that moves at 'the rest' stops the run. Everything that R742's adoption runs on its last
path layer runs here on the last path layer (all five records as G12 has them); on the three layers before it run
only the rounds, sources and probes whose followed values differ between R742's layer and the new one. For every
moved value the report records the values along PATH and the kinds at which it moves ('moves back' where it returns
to an earlier value).

What is followed (each, the function that does it; R741's and R742's runners are imported):
- R711's seed-0 lists, labels and post-hoc R703 diagnostic; R712's claims, statuses and diagnostics D1, D2 and D5 to
  D8 (the snapshot of f6ee3ad holds all of them); R713's X values; R714's column, mark and counts (its code does not
  change in this round: the column's moves are R741's two classes, by the marks alone or with the values);
- that R711's, R712's and R713's reports do not say 'carried forward' of rows that the commit at HEAD does not hold
  (R742's guard, unchanged: the commit is looked at, and named, only where one of the three says the sentence);
- the KU-RO rounds; R525's inputs under R733's parsers, and along the path where they move; R699; R727 and its
  pairs; the sign reader's gold;
- the readers of annotations and of glosses, the word census, R717's check, the invariants;
- changed words: the lines of the results of R711's rounds, of R712's sources and of R713's two that differ on R742's
  layer and on the new one once every number and every hash of an input is masked. A result that neither layer has
  is not compared and is named with its reason (NOT_COMPARED; the report's key not_compared); one that a single
  layer lacks stops the run. That table counts lines and does not see their order: lines_in_another_order() lists
  the lines that the two texts hold the same number of times at another place;
- p-values across a line (0.05 or 0.01) in the same files, in lines whose words are the same, AS PRINTED (a value
  printed on a line counts as not below it); a source of R712 that has one runs along the path. The values printed
  on a line are listed apart (p_on_a_line()), and for a source whose p stands on a known grid (P_GRIDS: R528's is
  (1 + k) / 2001, tested with '<') the sides are decided by the exact fractions (p_across_exact()). What the
  pattern reads as a p is a number under a name with p, q or P: a few are no p-values (a base rate named 'P');
- the numbers from 0 to 1 that the pattern does not read and that stand on opposite sides of a line in the same
  lines, as printed (numbers_unread_across()), and the numbers that it does not read and that are printed on a
  line, across it or not (numbers_unread_on_a_line()): a p that a table prints in a column under a heading has no
  name beside it, and a p may stand under a name that the pattern does not read. Neither is taken on trust: a number
  under another name must be in NAMED_NUMBERS, one with no name in UNNAMED_NUMBERS, each of which says what the
  number is and, for a p, the grid of its source, by which its sides are then decided, or the run stops; such a p
  of a source of R712 runs along the path. Not seen: a number printed without a decimal point or an exponent; one
  with a minus sign directly before it ('+-0.0100': a standard deviation); a line that the two texts hold a
  different number of times (it is a changed word); a number that is from 0 to 1 on one layer alone; any line but
  0.05 and 0.01; and lines with the same words are paired in their order (R742's paired_lines()), so that two such
  lines which changed places would be compared crosswise;
- what moves, said by kind of selection: carriers(). A text kind can move whatever reads the tokens, which every
  script run on the layer does; the sites can move a reader of the field site, and PK Zg 22's support a script that
  classes 'Stone object' as a cult support (R742's tables SITE_READERS and CULT_STONE_OBJECT, each fragment tested by
  what it does); 'not established' where no selecting code is found.
Library. The runners, parsers and comparisons that R741's and R742's adoptions wrote are imported from
analysis/r742_current_corpus_adoption.py (which imports R741's), with their run cache and test-layer folder pointed at
this round's; neither main() is called (both stop with a message since the layer moved on).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The changes are the lead's decisions on
the user's answer 4 of 2026-12-06 (the errata module's DECISIONS). No reading, value, name or affiliation. Post hoc.
Usage: r743_current_corpus_adoption.py [--snapshot-before REV]. Run caches under LINA_R743_RUNS (default
data/intake/local/r743_runs, gitignored; this script's own runs in its folder 'adoption'), R712's own runs under
LINA_R712_RUNS. R727 needs LINA_DAVIS_TABLES and LINA_LINEARB_JS, the rescoring LINA_SIGNREADER_WORK (and
LINA_SIGNREADER_DEFAULT). Where a local input of one of the two is missing, the values of this script's own report as
found on disk are kept, if that report was made on the same layer (R742's kept_from_disk()); the transcript says for
each what is kept, or why nothing is, and the report's key kept_from_the_report_on_disk names them.
Run every job at the lowest CPU priority.
Since R746 (step G13) the current corpus is no longer the layer this round produced. Both of its layers still rebuild
byte for byte (R710 with with_r746=False, with and without R743), and its committed outputs stand; the round does not
run again, because R711-R714 now describe the later layer, and main() stops with a message. R743's errata module, like
R729's to R742's, reads R710's default build() and must not be re-run after R746. R746's adoption imports this
script's functions as a library, as this script imports R742's.
"""
from __future__ import annotations

import collections
import csv
import difflib
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r743"
BEFORE = OUT_DIR / "before_r743.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r743_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R742_R727 = ROOT / "reports" / "r742" / "r727_on_corrected_layer.json"
R714_CLASSIFICATION = "reports/r714/cited_rounds_classification.tsv"
RUNS_ROOT = Path(os.environ.get("LINA_R743_RUNS", ROOT / "data" / "intake" / "local" / "r743_runs"))
RUNS = RUNS_ROOT / "adoption"
TEST_LAYERS = ROOT / "data" / "intake" / "local" / "r743_layers"       # inside the repository: R741's write_layer()
PRE_R743_SHA = "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e"      # R742's layer (f6ee3ad)
PRE_R743_LOG_SHA = "a6db861b3d6d64389dbdfd48a3d08accd03ef89fdc6436c0c3e0ea0ba8883ae7"  # its changelog
POST_R743_SHA = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"     # R743's layer (a268e57)
SNAPSHOT_REV = "f6ee3add6721b6699a8dbae1671356ccb1e90d0b"       # f6ee3ad
LA_PIN = "data/corpus_current/linear_a_current.json"
R711 = "analysis/r711_current_corpus_reruns.py"
R712 = "analysis/r712_synopsis_recheck.py"
R714 = "analysis/r714_round_inventory.py"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_B = _load("r742_adoption_for_r743", "analysis/r742_current_corpus_adoption.py")   # R742's functions, as a library
_A = _B._A                                                                         # ... and R741's, the same instance
_A.RUNS, _A.TEST_LAYERS = RUNS, TEST_LAYERS
_A.R525_LAYERS = ("pre_r743", "current")
_B.RUNS = RUNS
SCRIPTS, R713_CURRENT = _A.SCRIPTS, _A.R713_CURRENT
R525_PARSERS, R525_TESTS, R525_COUNTS = _A.R525_PARSERS, _A.R525_TESTS, _A.R525_COUNTS
D_SOURCES, P_LINES, P_RX = _B.D_SOURCES, _B.P_LINES, _B.P_RX

# ---------------------------------------------------------------------------- the kinds and the path
# (tag, the step's name, the records the kind must hold): the order is the path's; the records are checked against
# the module's rows (kinds()), which define the kinds
KIND_ORDER = (("pezb3_groups", "PE Zb 3's sign groups", ("PEZb3",)),
              ("pezc4_reading", "PE Zc 4's one reading", ("PEZc4",)),
              ("sites", "the sites", ("ANZb1", "INZb1")),
              ("pkzg22_support", "PK Zg 22's support", ("PKZg22",)))
PATH = ("pre_r743",) + tuple(k for k, _, _ in KIND_ORDER) + ("current",)
STEPS = tuple(s for _, s, _ in KIND_ORDER) + ("the rest",)
REST = STEPS[-1]
LAST = KIND_ORDER[-1][0]                     # the last path layer before 'the rest': all five records
TEXT_KIND = {"PEZb3": "pezb3_groups", "PEZc4": "pezc4_reading"}
TEXT_OF = "the text"
# which kinds of selection a kind of change can move (carriers()): a text kind is read by whatever reads the tokens;
# the sites by a reader of the field site; PK Zg 22 leaves 'Stone object' for a value in no list
KIND_SELECTIONS = {"PE Zb 3's sign groups": (TEXT_OF,), "PE Zc 4's one reading": (TEXT_OF,), "the sites": ("site",),
                   "PK Zg 22's support": ("cult supports",)}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


sha, text_sha, layer_text, log_text, content = _A.sha, _A.text_sha, _A.layer_text, _A.log_text, _A.content


def kinds(r743) -> dict:
    """Step G12's rows by kind, from the module's tables: {kind: [(record, field)]}. A record whose text the step
    edits is its own kind and carries its five text fields; a site row is 'sites'; a support row is 'pkzg22_support'.
    Every row is of exactly one kind, and each kind holds the records that KIND_ORDER names."""
    out = {k: [] for k, _, _ in KIND_ORDER}
    for rid, spec in sorted(r743.TEXT.items()):
        if spec.get("edits"):
            out[TEXT_KIND[rid]] += [(rid, f) for f in r743.TEXT_FIELDS]
        for m in spec.get("metadata", []):
            if m[1] == "site":
                out["sites"].append((rid, "site"))
            elif m[1] == "support" and rid == "PKZg22":
                out["pkzg22_support"].append((rid, "support"))
            else:
                raise AssertionError(f"{rid}: a row of no kind ({m[1]})")
    for k, _, recs in KIND_ORDER:
        if sorted({r for r, _ in out[k]}) != sorted(recs):
            raise AssertionError(f"the kind {k} holds {sorted({r for r, _ in out[k]})}, not {sorted(recs)}")
    return out


def path_layers(before: dict, after: dict, r743) -> dict:
    """The path's test layers' texts: R742's layer with, cumulatively, the fields of the kinds so far as the new layer
    has them; every record keeps R742's annotations and its key order."""
    k, lay, out = kinds(r743), dict(before), {}
    for tag, _, _ in KIND_ORDER:
        for rid, field in k[tag]:
            lay[rid] = {key: (after[rid][field] if key == field else v) for key, v in lay[rid].items()}
        out[tag] = layer_text(lay)
    last = json.loads(out[LAST])
    if any(content(last[r]) != content(after[r]) for r in after):
        raise AssertionError("the last path layer does not carry every field of step G12")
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


def carriers(rel: str, steps: str, r742) -> dict:
    """For a moved value of `rel` and the kinds at which it moves: the selections of the script's code that the kind
    can move ({step: [selections]}). A text kind's carrier is the text itself (every script run on the layer reads
    its tokens); for the sites and for PK Zg 22's support, R742's tables of the scripts that read the field site or
    class 'Stone object' as a cult support (selections_of()), or 'not established' where the script shows none."""
    sels = dict(_B.selections_of(rel, r742))
    sels[TEXT_OF] = "the tokens and glyph strings"
    out = {}
    for step in STEPS[:-1]:
        if step in steps:
            got = [s for s in KIND_SELECTIONS[step] if s in sels]
            out[step] = got or "not established"
    return out


def snapshot_before(rev: str) -> dict:
    """R711-R714's values and the layer's manifest as committed at `rev` (R741's recipe), and R714's classification
    file as committed there."""
    snap = _A.snapshot_before(rev)
    snap["source"] = snap["source"].replace("before R741", "before R743")
    snap["r714"]["classification_tsv_sha256"] = hashlib.sha256(
        _A._show(rev, R714_CLASSIFICATION).replace(b"\r\n", b"\n")).hexdigest()
    return snap


# ---------------------------------------------------------------------------- the sign reader's rescoring

def rescore_all(corpora: dict, r743) -> dict | None:
    """tools/signreader/rescore.py's scoring of the stored held-out readings against each corpus of `corpora` (the
    baseline and every layer of PATH), the held-out documents whose gold moves with R743, and the gold of step G12's
    records along PATH; None when the readings are not on this machine."""
    sys.path.insert(0, str(ROOT / "tools" / "signreader"))
    rs = _load("rescore_for_r743", "tools/signreader/rescore.py")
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
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r743", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
    out["g12_gold"] = {d: {"moves": rs.sc.gold_tokens(d, data["pre_r743"]) != rs.sc.gold_tokens(d, data["current"]),
                           "held_out": d in docs} for d in sorted(r743.TEXT)}
    scores = {tag: [out["readers"][tag][c] for c in PATH] for tag in _A.TAGS}
    out["steps"] = {tag: steps_of_move(*v) for tag, v in scores.items()}
    if "default_reader" in out:
        out["steps"]["default"] = steps_of_move(*(out["default_reader"][c] for c in PATH))
    return json.loads(json.dumps(out, ensure_ascii=False))


# ---------------------------------------------------------------------------- consumers

CONSUMERS = dict(_B.CONSUMERS)
CONSUMERS.update({
    "analysis/r710_current_corpus.py": "the generator (step G12 and R743's annotation pass added behind "
                                       "build(with_r743))",
    "analysis/r742_metadata_errata.py": "step G11's data and R742's annotation pass; its census describes "
                                        "R742's layer, which its tests rebuild with build(with_r743=False); its "
                                        "main() reads build(), so it is not re-run after R743",
    "analysis/r742_claims_examined.py": "not re-run: it stops with a message; the examination describes R742's layer",
    "analysis/r742_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r743=False); R743's adoption imports its functions",
    "analysis/r743_petras_first_edition_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r743_current_corpus_adoption.py": "this round",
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

def invariants(before: dict, after: dict, log_before, log_after, r743, edge_ref: str, r735) -> dict:
    """What moves between R742's layer and the new one: outside 'r710' exactly the records of step G12's table, each
    field as its rows give it (the module's g12_edit(), step H's marks set aside); the change log by G12's rows and
    by the rows of step H that the module names (step_h()); the annotations in exactly the records that R743's
    tables name, each as its table says (annotation_moves()); no record loses its 'r710' key."""
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    edit = r743.g12_edit(before, after, r735.h_undo(log_before.rows), r735.h_undo(log_after.rows))
    hr = r743.step_h(log_before.rows, log_after.rows, log_before.held, log_after.held, edge_ref)
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    moves = r743.annotation_moves(before, after)
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "fields_move_as_declared": edit["holds"] and changed == sorted(r743.TEXT),
            "other_fields": edit["other_fields"], "records_whose_text_moves": edit["records_whose_text_moves"],
            "annotated_records": sorted(moves["records"]), "annotations_move_as_named": moves["holds"],
            "step_h": {k: hr[k] for k in ("r742_rows", "r743_rows", "gone", "added", "changed", "as_recorded",
                                         "withheld", "withheld_equal")},
            "changelog": {"gained": len(gained), "lost": len(lost),
                          "gained_by_class": dict(sorted(collections.Counter(r[1] for r in gained).items())),
                          "lost_by_class": dict(sorted(collections.Counter(r[1] for r in lost).items())),
                          "holds": (hr["as_recorded"] and all(r[1] in ("G12", "H") for r in gained)
                                    and all(r[1] == "H" for r in lost)
                                    and sum(1 for r in gained if r[1] == "G12")
                                    == sum(1 for r in log_after.rows if r[1] == "G12")
                                    and sum(1 for r in gained if r[1] == "H") == len(hr["added"]) + len(hr["changed"])
                                    and len(lost) == len(hr["gone"]) + len(hr["changed"]))},
            "r710_key_dropped": dropped}


# ---------------------------------------------------------------------------- main

# ---------------------------------------------------------------------------- what R742's two tables do not see
# (added after the round's second review)
# a result that neither layer has, with the reason; one that a single layer lacks stops the run
NOT_COMPARED = {
    "r711 r703": "R703 does not run on the current corpus (R711's verdict CURRENT_CORPUS_RUN_FAIL is its)",
    "r712 r564_target_309family": "R564's run on the current corpus ends in an error (R712's C28 stands unverified)",
}
# a source whose printed p is a whole number of parts of a known grid: R528's is (1 + k) / (R_PERM + 1), R_PERM = 2000,
# and it tests the value with '<' (analysis/r528_vowel_harmony_ocp.py)
P_GRIDS = {"r712 r528_vowel_harmony_ocp": 2001}
ORDER_LIMIT = 3000                           # above it difflib is not run, and the places that differ are taken


def not_compared_of(lacking: dict) -> dict:
    """{result: the layers that lack it} -> {result: the reason}, for the results that neither layer has and that
    NOT_COMPARED names. A result that one layer has and the other lacks, or one that the table does not name, raises:
    that is how R689 fell out of R742's two tables (its run on the copy of the old layer stopped on the copy's path)."""
    out = {}
    for name, layers in sorted(lacking.items()):
        if sorted(layers) != ["current", "pre_r743"]:
            raise RuntimeError(f"{name} has a result on one layer and none on {layers}: not compared, and not said")
        if name not in NOT_COMPARED:
            raise RuntimeError(f"{name} has no result on either layer and NOT_COMPARED does not say why")
        out[name] = NOT_COMPARED[name]
    return out


def lines_in_another_order(before: str, after: str) -> list:
    """The lines that two results texts hold the same number of times, once every number is masked, and at another
    place. R742's changed_lines() counts masked lines and does not see their order. The forms that the two texts hold
    a different number of times (the changed lines) are left out of both first; of what is left, the lines outside the
    longest common subsequence of the two sequences are returned (difflib, no junk heuristic), each masked form once,
    with its original line on each side. Above ORDER_LIMIT lines the places whose forms differ are returned instead."""
    a, b = [x for x in before.splitlines() if x.strip()], [x for x in after.splitlines() if x.strip()]
    ma, mb = [_B.masked(x) for x in a], [_B.masked(x) for x in b]
    ca, cb = collections.Counter(ma), collections.Counter(mb)
    keep = {m for m in ca if ca[m] == cb.get(m)}
    sa, sb = [(m, x) for m, x in zip(ma, a) if m in keep], [(m, x) for m, x in zip(mb, b) if m in keep]
    fa, fb = [m for m, _ in sa], [m for m, _ in sb]
    if fa == fb:
        return []
    moved: dict = {}
    if len(fa) > ORDER_LIMIT:
        spans = [("replace", i, i + 1, i, i + 1) for i, (x, y) in enumerate(zip(fa, fb)) if x != y]
    else:
        spans = [op for op in difflib.SequenceMatcher(None, fa, fb, autojunk=False).get_opcodes() if op[0] != "equal"]
    for _, i1, i2, j1, j2 in spans:
        for m, x in sa[i1:i2]:
            moved.setdefault(m, {"masked": m, "before": None, "after": None})["before"] = x.strip()
        for m, x in sb[j1:j2]:
            moved.setdefault(m, {"masked": m, "before": None, "after": None})["after"] = x.strip()
    return [moved[m] for m in sorted(moved)]


def _differing_p_pairs(before: str, after: str):
    """The p-values of R742's p_across(), pair by pair: (form, k, j, u, v, line before, line after) for every paired
    line that differs and prints the same number of p-values on both sides."""
    for form, k, x, y in _B.paired_lines(before, after):
        if x == y:
            continue
        px, py = _B.p_values(x), _B.p_values(y)
        if len(px) != len(py):
            continue
        for j, (u, v) in enumerate(zip(px, py)):
            yield form, k, j, u, v, x.strip(), y.strip()


def p_on_a_line(before: str, after: str) -> list:
    """The p-values that are PRINTED on a line of P_LINES (0.05, 0.01) on one of the two layers and differ between
    them. The print does not say on which side of the line such a value stands (0.0100 may be 0.00995 or 0.01004), and
    R742's p_across() takes it as not below the line."""
    out = []
    for form, k, j, u, v, x, y in _differing_p_pairs(before, after):
        on = [line for line in P_LINES if u == line or v == line]
        if on and u != v:
            out.append({"masked": form, "occurrence": k, "p_index": j, "before": u, "after": v, "on": on,
                        "across_as_printed": [line for line in P_LINES if (u < line) != (v < line)],
                        "text_before": x, "text_after": y})
    return out


def on_grid(p: float, grid: int, decimals: int = 4) -> Fraction | None:
    """The whole number of parts of 1/grid that prints as `p` to `decimals` places; None where there is none or more
    than one (the print does not decide)."""
    half = Fraction(1, 2 * 10 ** decimals)
    target = Fraction(str(p))
    near = round(target * grid)
    hits = [Fraction(n, grid) for n in (near - 1, near, near + 1) if n >= 0 and abs(Fraction(n, grid) - target) <= half]
    return hits[0] if len(hits) == 1 else None


def p_across_exact(before: str, after: str, grid: int) -> dict:
    """p_across() for a source whose p is a whole number of parts of 1/grid: every pair is read back to its fraction
    (on_grid()) and the sides of each line are decided on the fractions, as the source's own '<' decides them. Returns
    the grid, the number of values that fit no single fraction (taken as printed), the pairs across a line by the
    fractions, those of them that the table as printed does not have, and the pairs of that table that are not across
    by the fractions."""
    found, off, printed = [], 0, []
    for form, k, j, u, v, x, y in _differing_p_pairs(before, after):
        fu, fv = on_grid(u, grid), on_grid(v, grid)
        off += (fu is None) + (fv is None)
        eu, ev = (Fraction(str(u)) if fu is None else fu), (Fraction(str(v)) if fv is None else fv)
        lines = [line for line in P_LINES if (eu < Fraction(str(line))) != (ev < Fraction(str(line)))]
        as_printed = [line for line in P_LINES if (u < line) != (v < line)]
        row = {"masked": form, "occurrence": k, "p_index": j, "before": u, "after": v, "across": lines,
               "across_as_printed": as_printed,             # the parts of the grid, not the fraction in lowest terms
               "exact": [str(p) if f is None else f"{f.numerator * (grid // f.denominator)}/{grid}"
                         for p, f in ((u, fu), (v, fv))],
               "text_before": x, "text_after": y}
        if lines:
            found.append(row)
        elif as_printed:
            printed.append(row)
    return {"grid": grid, "off_grid": off, "found": found,
            "not_in_the_printed_table": [r for r in found if r["across_as_printed"] != r["across"]],
            "printed_and_not_exact": printed}


# (added after the second review's second round) the name that stands directly before a number: 'z= +0.08', or
# the last key of a flattened JSON path, '.c1.curve[0].power = 0.02'
NAME_RX = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[\d+\])*\s*[=<~:]\s*$")
# a number printed with digits after a decimal point, or with an exponent ('0.0640', '.5', '1e-05'); not '1' or '1.'
UNIT_RX = re.compile(r"[-+]?(?:\d*\.\d+(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)")
# The numbers UNDER ANOTHER NAME than a p's that stand on opposite sides of a line on the two layers, or are printed
# on one, by file and name: what the name is in that file, and whether it is a p after all (a p may stand under a
# name that the pattern does not read, 'p-value = ' or 'p_values[3] = ' for two). The row speaks for every number
# of that name in the file. A name that this table does not have stops the run.
NAMED_NUMBERS = {
    ("r712 r528_vowel_harmony_ocp", "z"): {"p": False, "what": "the z-score of the row's observed value"},
    ("r711 r704", "fpr"): {"p": False, "what": "the false-positive rate of R704's control C1 on fresh null sets "
                                              "(its rule lets the control pass at 0.02 or less)"},
    ("r711 r704", "power"): {"p": False, "what": "the power of R704's control C1 at a planted fraction of its grid"},
}
# The numbers WITHOUT a name beside them that stand on opposite sides of a line on the two layers, or are printed
# on one, by file, masked line, occurrence of that line and index of the number in it: what each is. A p that a
# table prints in a column under a heading is such a number; 'grid' is its source's ((1 + k) / (N + 1) with N = 2000
# in both scripts). A number without a name that this table does not have stops the run.
UNNAMED_NUMBERS = {
    ("r712 r528_vowel_harmony_ocp", "PH # # # # # # # # # # (low N)", 0, 6): {
        "p": True, "grid": 2001,
        "what": "R528's table by site, Phaistos: the deficit of vowel identity under the second null (N2 p_lo); "
                "the row's words, pairs and observed value are the same on both layers, and that null draws from "
                "the site's own signs"},
    ("r712 r559_formulaicity_index", "ADMIN #% | # +- # # # | # +- # # #", 0, 8): {
        "p": True, "grid": 2001,
        "what": "R559's null calibration of F1: the ADMIN register against the corpus-wide null, the column that "
                "R559's text sets aside for the within-register one"},
    ("r712 r489_robustness_audit", "is ~# +/- # bits, robustly > # The published z~# is a NULL-", 0, 1): {
        "p": False,
        "what": "the standard error of R489's gap in mutual information, in bits (gap_se: the delete-1 "
                "jackknife's and the null's, combined), in a sentence under its verdict"},
}


def unit_numbers(line: str) -> list:
    """The numbers from 0 to 1 that a line prints with digits after a decimal point or with an exponent (UNIT_RX: a
    bare 0 or 1 is a count, and the '1.' of a key 'c1.' is none), as (index among the line's numbers, value, the name
    directly before it or None, whether P_RX reads it as a p). The line's numbers are those that masked() masks, in
    order, so that two lines with one masked form have them at the same indices. A number with a minus sign directly
    before it ('+-0.0082', '-0.5') is read as negative, and so is none from 0 to 1; a plus sign hides nothing
    ('z= +0.08')."""
    s = _B.HEX_RX.sub("#", " ".join(line.split()))
    read = {m.start(1) for m in P_RX.finditer(s)}
    out = []
    for j, m in enumerate(_B.NUM_RX.finditer(s)):
        if UNIT_RX.fullmatch(m.group(0)) and 0.0 <= float(m.group(0)) <= 1.0:
            name = NAME_RX.search(s[:m.start()])
            out.append((j, float(m.group(0)), name.group(1) if name else None, m.start() in read))
    return out


def _unread_pairs(before: str, after: str):
    """The numbers from 0 to 1 that P_RX does not read, pair by pair: in each pair of paired_lines() that differs,
    the numbers at the same index that are such numbers on both sides, as (form, k, index, value before, value
    after, name or None, line before, line after). Not compared: a line whose masked form the two texts hold a
    different number of times (a changed word: changed_lines()), and a number that is from 0 to 1 on one side alone
    (no p: a p is from 0 to 1 on both)."""
    for form, k, x, y in _B.paired_lines(before, after):
        if x == y:
            continue
        ux, uy = ({j: rest for j, *rest in unit_numbers(z)} for z in (x, y))
        for j in sorted(set(ux) & set(uy)):
            (u, name, read_u), (v, _, read_v) = ux[j], uy[j]
            if not (read_u or read_v):
                yield form, k, j, u, v, name, x.strip(), y.strip()


def numbers_unread_across(before: str, after: str) -> tuple:
    """The numbers from 0 to 1 that P_RX does not read (another name stands before them, or none, as in a column of
    a table) and that stand on opposite sides of a line of P_LINES in two results texts, in lines whose words are the
    same (_unread_pairs()), AS PRINTED: a value printed on a line counts as not below it, as in R742's p_across().
    Returns (the list, the number of such numbers compared). What such a number IS the print does not say:
    classify_unread(). The values printed on a line: numbers_unread_on_a_line()."""
    found, compared = [], 0
    for form, k, j, u, v, name, x, y in _unread_pairs(before, after):
        compared += 1
        lines = [line for line in P_LINES if (u < line) != (v < line)]
        if lines:
            found.append({"masked": form, "occurrence": k, "number_index": j, "before": u, "after": v,
                          "across": lines, "name": name, "text_before": x, "text_after": y})
    return found, compared


def numbers_unread_on_a_line(before: str, after: str) -> list:
    """The numbers of _unread_pairs() that are PRINTED on a line of P_LINES on one of the two layers and differ
    between them, whether numbers_unread_across() has them or not: what p_on_a_line() is for the p-values that the
    pattern reads. The print does not say on which side such a value stands (0.0500 may be 100/2001, below the
    line); classify_unread() says what the number is and gives a p its fractions and its sides by them."""
    return [{"masked": form, "occurrence": k, "number_index": j, "before": u, "after": v,
             "on": [line for line in P_LINES if u == line or v == line],
             "across": [line for line in P_LINES if (u < line) != (v < line)],
             "name": name, "text_before": x, "text_after": y}
            for form, k, j, u, v, name, x, y in _unread_pairs(before, after)
            if u != v and any(u == line or v == line for line in P_LINES)]


def number_at(text: str, form: str, k: int, j: int):
    """The number with index j of the k-th line with the masked form `form` in a results text (unit_numbers());
    None where the text has no such line or the number there is none from 0 to 1."""
    hits = [x for x in text.splitlines() if _B.masked(x) == form]
    if k >= len(hits):
        return None
    return next((v for i, v, _, _ in unit_numbers(hits[k]) if i == j), None)


def classify_unread(f: str, x: dict) -> dict:
    """What a number of numbers_unread_across() or of numbers_unread_on_a_line() is. Neither kind is taken on trust:
    one with a name before it must be in NAMED_NUMBERS by its file and name, one without a name in UNNAMED_NUMBERS by
    its file, line and place, or the run stops, so that the round that meets it says what it is. A p among them gets
    its two fractions of the source's grid (on_grid()) and its sides by them."""
    where = (f"{x['before']} -> {x['after']}, across {x['across'] or 'no line'} as printed"
             + (f" and printed on {x['on']}" if x.get("on") else "") + f", in '{x['text_after'][:80]}'")
    if x["name"] is not None:
        if (f, x["name"]) not in NAMED_NUMBERS:
            raise RuntimeError(f"{f}: a number named '{x['name']}', {where}: NAMED_NUMBERS does not say what it is")
        what, kind = NAMED_NUMBERS[(f, x["name"])], "another name"
    else:
        key = (f, x["masked"], x["occurrence"], x["number_index"])
        if key not in UNNAMED_NUMBERS:
            raise RuntimeError(f"{f}: a number without a name, {where}: UNNAMED_NUMBERS does not say what it is")
        what, kind = UNNAMED_NUMBERS[key], "no name"
    out = {**x, "kind": kind, "p": what["p"], "what": what["what"]}
    if what["p"] and what.get("grid"):
        grid = what["grid"]
        fr = [on_grid(p, grid) for p in (x["before"], x["after"])]
        exact = [Fraction(str(p)) if q is None else q for p, q in zip((x["before"], x["after"]), fr)]
        out["grid"], out["off_grid"] = grid, sum(q is None for q in fr)
        out["exact"] = [str(p) if q is None else f"{q.numerator * (grid // q.denominator)}/{grid}"
                        for p, q in zip((x["before"], x["after"]), fr)]
        out["across_by_the_fractions"] = [line for line in P_LINES
                                          if (exact[0] < Fraction(str(line))) != (exact[1] < Fraction(str(line)))]
    return out


def unread_line(f: str, x: dict) -> str:
    """The results text's line for a number of classify_unread()."""
    return (f"  {f}: {x['before']} -> {x['after']}"
            + (f" = {x['exact'][0]} -> {x['exact'][1]}, across by the fractions: {x['across_by_the_fractions'] or 'no'}"
               if "exact" in x else "")
            + (f" [{x['path']['steps']}: " + " | ".join(str(v) for v in x["path"]["values"]) + "]"
               if "path" in x else "")
            + (f", named '{x['name']}'" if x["kind"] == "another name" else ", without a name")
            + f", {'a p' if x['p'] else 'no p'}: {x['what']}"
            + (f" ('{x['text_after'][:60].rstrip()}')" if x["kind"] == "another name" else ""))


def main() -> dict:
    if sha(CURRENT) != POST_R743_SHA:               # before anything is written or built
        raise SystemExit("the current corpus has moved on since R743 (R746 added step G13): R743's layers rebuild "
                         "with R710's build(with_r746=False), and its committed outputs stand")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r743_adoption", "analysis/r710_current_corpus.py")
    r743, r742, r732, r735 = r710.r743, r710.r742, r710.r732, r710.r735
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    kept = {"r727": False, "rescore": False}   # what is kept from the report on disk where a local input is missing
    w("=" * 78)
    w("R743 -- STEP G12 AND R743'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES, BY KIND OF CHANGE")
    w("=" * 78)
    w()
    _, after, log_after, *_ = r710.build(with_r746=False)
    _, before, log_before, *_ = r710.build(with_r743=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    # inside the repository, like the test layers: R689 prints its corpus's path relative to the repository and stops
    # on a file outside it (under the run cache the round fell out of both tables without a word)
    pre = _A.write_layer("pre_r743", layer_text(before))
    assert sha(pre) == PRE_R743_SHA, "the pre-R743 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r743.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R743_LOG_SHA, "the pre-R743 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r743, r732.EDGE_REF, r735)
    assert inv["fields_move_as_declared"], inv
    assert inv["annotations_move_as_named"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert not inv["r710_key_dropped"], inv["r710_key_dropped"]
    k = kinds(r743)
    w(f"LAYER    step G12 adopted (the lead's decisions on the user's answer 4 of 2026-12-06): G12 "
      f"{manifest['corrections'].get('G12')} rows in {len(r743.TEXT)} records; H {inv['step_h']['r742_rows']} -> "
      f"{manifest['corrections'].get('H')} rows; the fields that move are those the rows name: "
      f"{inv['fields_move_as_declared']}")
    for tag, step, recs in KIND_ORDER:                           # the fields that the kind carries on the path
        w(f"         {step}, the fields that the kind carries: "
          + ", ".join(f"{r} ({', '.join(f for x, f in k[tag] if x == r)})" for r in recs))
    w(f"         annotations move in {len(inv['annotated_records'])} records, those R743's tables name; current corpus "
      f"sha256 {PRE_R743_SHA[:16]}... -> {sha(CURRENT)[:16]}...")
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    w()
    # --- the path
    texts = path_layers(before, after, r743)
    paths = {"pre_r743": pre, **{t: _A.write_layer(t, x) for t, x in texts.items()}, "current": CURRENT}
    dicts = {"pre_r743": before, **{t: json.loads(x) for t, x in texts.items()}, "current": after}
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
    ty2 = {"pre_r743": _A.r717_ty2(before), "current": _A.r717_ty2(after)}
    # --- R711-R714 before and after
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
    assert r711["input_hashes"]["current"] == r712["input_hashes"]["current"] == sha(CURRENT), "R711/R712 stale"
    assert r713["input_hashes"]["current"] == sha(CURRENT), "R713 not regenerated"
    assert r714.get("corrections_refreshed_by") == "r743", "R714 not regenerated (--refresh-corrections r743)"
    cf_reports = {"r711": r711, "r712": r712, "r713": r713}
    cf_texts = {key: (ROOT / res).read_text(encoding="utf-8") for key, (_rep, res) in _B.CARRIED.items()}
    # the commit that HEAD names at this run is looked at, and recorded, only where one of the three says the sentence
    head = (_B.commit_of("HEAD") if any(_B.says_carried_forward(cf_reports[x], cf_texts[x]) for x in cf_reports)
            else None)
    cf = _B.carried_forward(cf_reports, cf_texts, _B.committed_fingerprints(head) if head else {})
    if any(v["unborne"] for v in cf.values()):
        raise SystemExit(f"carried forward, and the commit at HEAD ({head[:7]}) does not hold the rows: "
                         f"{sorted(x for x, v in cf.items() if v['unborne'])}. Each of R711, R712 and R713 carries its "
                         "rows forward from the report that it finds; put the report committed at HEAD back (git show "
                         "HEAD:<report>) and run the round again before the adoption")
    w(_B.carried_line(cf, head))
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
    d_pre, d_now = {}, {}
    for key in D_SOURCES:                    # D1 and D2 are one value each; the others have a 'current' half
        whole = key in ("D1_coverage_actual_denominators", "D2_ceiling")
        d_pre[key] = prev["r712"]["post_hoc"][key] if whole else prev["r712"]["post_hoc"][key]["current"]
        d_now[key] = r712["post_hoc"][key] if whole else r712["post_hoc"][key]["current"]
    d_moved = sorted(x for x in D_SOURCES if d_pre.get(x) != d_now.get(x))
    d_other = {x: prev["r712"]["post_hoc"].get(x) == v for x, v in r712["post_hoc"].items() if x not in D_SOURCES}
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {sorted(claims) or 'none'}; "
      f"diagnostics that move (D1, D2, D5 to D8): {d_moved or 'none'}; its other diagnostics, which the path does "
      f"not follow, equal the snapshot's: "
      + (", ".join(f"{x} {'yes' if same else 'NO'}" for x, same in sorted(d_other.items())) or "none"))
    x_moved = {x: [prev["r713"][x], v] for x, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][x] != v}
    w(f"R713     values that move: {sorted(x_moved) or 'none'}")
    with (ROOT / "reports" / "r714" / "current_results.tsv").open(encoding="utf-8", newline="") as fh:
        cur714 = {row["round"]: row["corrected_by_r712_r713"]
                  for row in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}
    col714 = _A.r714_column_moves(prev["r714"]["corrected_by_r712_r713"], cur714, r714["downgrades_marked"])
    counts714 = {x: [prev["r714"][x], r714[x]] for x in ("important_results_that_hold", "downgraded")}
    counts714["corrected_rounds"] = [len(prev["r714"]["corrected_rounds"]), len(r714["corrected_rounds"])]
    classification_moved = prev["r714"]["classification_tsv_sha256"] != text_sha(ROOT / R714_CLASSIFICATION)
    w(f"R714     the column moves in {col714['moved'] or 'none'} (by the marks alone "
      f"{col714['by_marks_alone'] or 'none'}"
      f"; with the values {col714['with_values'] or 'none'}); the classification file moves: {classification_moved}; "
      "held / downgraded / corrected rounds "
      + "; ".join(f"{x} {v[0] if not isinstance(v[0], list) else len(v[0])} -> "
                  f"{v[1] if not isinstance(v[1], list) else len(v[1])}" for x, v in counts714.items())
      + f"; marks as before: {r714['downgrades_marked'] == prev['r714']['downgrades_marked']}")
    w()
    # --- what runs on the path layers: everything on the last, only what moved on the others
    sources = {}
    r709m = r710.r709
    r711m = _load("r711_for_r743", R711)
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
        dg = {t: _B.r703_diagnostic_on(r709m, r711m, paths[t], t) for t, _, _ in KIND_ORDER}
        was = {p: b for p, _, b in diag_old["moved_p_or_power"]}
        now_ = {p: b for p, _, b in diag_new["moved_p_or_power"]}
        maps = [was, *({p: b for p, _, b in dg[t]["moved_p_or_power"]} for t, _, _ in KIND_ORDER), now_]
        sources["r711_r703_diagnostic"] = {p: follow([m_.get(p) for m_ in maps]) for p in sorted(set(was) | set(now_))
                                           if was.get(p) != now_.get(p)}
        for p, v in sources["r711_r703_diagnostic"].items():
            note(f"R711's R703 diagnostic {p}", v["steps"])
            w(f"  R711's diagnostic on R703 {p}: " + " | ".join(_A._v(y) for y in v["values"]) + f" -> {v['steps']}")
    r699 = {t: _A.r699_run(paths[t], t) for t in ("pre_r743", "current")}
    if r699["pre_r743"] != r699["current"]:
        r699 = {t: _A.r699_run(p, t) for t, p in paths.items()}
        sources["r699"] = follow(list(r699.values()))
        note("R699", sources["r699"]["steps"])
    w(f"R699     its label and its entry-initial comparison on R742's layer and on the new one the same: "
      f"{'r699' not in sources}" + (f" ({sources['r699']['steps']})" if "r699" in sources else ""))
    # R712: every source on the last path layer where anything moved; on the four before it only the moved ones
    if claims or d_moved:
        src_last = _B.r712_sources_run(paths[LAST], LAST)
        m712 = _load("r712_for_r743_status", R712)
        source_of = {c["id"]: c["source"] for c in m712.CLAIMS}
        moved_sources = sorted({source_of[c] for c in claims} | {s for d in d_moved for s in D_SOURCES[d]})
        src = {t: _B.r712_sources_run(paths[t], t, moved_sources) for t, _, _ in KIND_ORDER[:-1]}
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
    ku_texts = {rnd: {t: _A.sandbox_run(s, paths[t], t) for t in ("pre_r743", "current")} for rnd, s in SCRIPTS.items()}
    ku_same = {rnd: v["pre_r743"] == v["current"] for rnd, v in ku_texts.items()}
    for rnd, same in ku_same.items():
        if not same:
            txts = [ku_texts[rnd]["pre_r743"], *(_A.sandbox_run(SCRIPTS[rnd], paths[t], t) for t, _, _ in KIND_ORDER),
                    ku_texts[rnd]["current"]]
            sources.setdefault("kuro", {})[rnd] = {"steps": steps_of_move(*txts),
                                                   "diff": _A.results_diff(txts[0], txts[-1])}
            note(f"{rnd.upper()}'s results file", sources["kuro"][rnd]["steps"])
    w("KU-RO    results files identical on R742's layer and on the new one: "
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
    r525 = _A.r525_parser_l({"pre_r743": before, "current": after})
    r525_moves = any(r525["inputs_moved"][p][t]["moved"] or not r525["inputs_moved"][p][t]["pool_equal"]
                     for p in R525_PARSERS for t in R525_TESTS) or any(
        r525["inputs_moved"][p][x][0] != r525["inputs_moved"][p][x][1] for p in R525_PARSERS for x in R525_COUNTS)
    if r525_moves:
        r733 = _load("r733_for_r743", _A.R733)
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
      f"{r525['mark_premise_holds']}; inputs move: {r525_moves}"
      + (f" ({'; '.join(f'{p}: {v}' for p, v in sources['r525'].items())})" if r525_moves else ""))
    # R727's pairs, and R727 itself
    m727 = _load("r727_pairs_for_r743", "analysis/r727_davis_syllabotactic_controls.py")
    pairs = {t: _A.r727_pairs_of(m727, x) for t, x in dicts.items()}
    pair_src = {"-".join(p): follow([p in pairs[t] for t in PATH])
                for p in sorted((pairs["pre_r743"] - pairs["current"]) | (pairs["current"] - pairs["pre_r743"]))}
    for q, v in pair_src.items():
        note(f"R727 pair {q}", v["steps"])
    rep = _B.r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": _A.r727_compare(json.loads(R727_REPORT.read_text(encoding="utf-8")), rep),
                  "vs_r742_rerun": _A.r727_compare(json.loads(R742_R727.read_text(encoding="utf-8")), rep),
                  "pairs": pair_src, "path": None}
        if _A.r727_moves(cmp727["vs_r742_rerun"]):
            reps = [json.loads(R742_R727.read_text(encoding="utf-8")),
                    *(_B.r727_rerun(paths[t]) for t, _, _ in KIND_ORDER), rep]
            cmp727["path"] = {"summary": steps_of_move(*(x["summary"] for x in reps)),
                              "rates": steps_of_move(*(x["rates"] for x in reps)),
                              "stage_c": steps_of_move(*(x["stage_c"] for x in reps))}
            for key, st in cmp727["path"].items():
                note(f"R727 {key}", st)
            # the census of Linear A words along the path: the same count on two layers need not be the same words
            cmp727["census_words_along_the_path"] = follow([x["census"]["linear_a"]["words"] for x in reps])
            note("R727's census of words", cmp727["census_words_along_the_path"]["steps"])
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        c727 = cmp727["vs_r742_rerun"]
        w(f"R727     against R742's re-run: verdict A {c727['verdict_A'][0]} -> {c727['verdict_A'][1]}; verdict B "
          f"{c727['verdict_B'][0]} -> {c727['verdict_B'][1]}; anything moves: {_A.r727_moves(c727)}"
          + (f" ({cmp727['path']})" if cmp727["path"] else "")
          + f"; attested sign pairs that enter or leave: "
          + (", ".join(f"{q} {v['steps']}" for q, v in pair_src.items()) or "none"))
        if "census_words_along_the_path" in cmp727:
            cw727 = cmp727["census_words_along_the_path"]
            w("         R727's census of Linear A words along the path: "
              + " | ".join(str(v) for v in cw727["values"]) + f" ({cw727['steps']})")
    else:
        cmp727, why = _B.kept_from_disk(prev_out, "r727", sha(CURRENT))
        kept["r727"] = why == _B.KEPT
        w("R727     local inputs absent: " + (
            "the comparison of this script's report as found on disk, made on this layer, is kept" if kept["r727"]
            else f"no comparison ({why})"))
    # the sign reader
    resc = rescore_all({"baseline": BASELINE, **paths}, r743)
    if resc is None:
        resc, why = _B.kept_from_disk(prev_out, "rescore", sha(CURRENT))
        kept["rescore"] = why == _B.KEPT
        w("RESCORE  the stored readings are not on this machine: " + (
            "the rescoring of this script's report as found on disk, made on this layer, is kept" if kept["rescore"]
            else f"no rescoring ({why})"))
    else:
        for key, st in resc["steps"].items():
            note(f"rescore {key}", st)
        w("RESCORE  held-out documents whose gold moves with R743: "
          f"{sorted(resc.get('gold_changed') or []) or 'none'}; the readers along the path: "
          + ", ".join(f"{key} {st}" for key, st in resc["steps"].items()))
    # changed words: R711's rounds (seed 0), R712's sources, R713's sources, on R742's layer and on the new one
    texts_cw, lacking = {}, {}
    for rnd, rel in r709m.RERUN_ROUNDS:
        a, b = (_B.r711_seed0(r709m, rnd, paths[t], t) for t in ("pre_r743", "current"))
        if a is not None and b is not None:
            texts_cw[f"r711 {rnd}"] = ("\n".join(_B.flat(a["result"])), "\n".join(_B.flat(b["result"])))
        else:
            lacking[f"r711 {rnd}"] = [t for t, x in (("pre_r743", a), ("current", b)) if x is None]
    dirs_pre, dirs_cur = _B.r712_own_runs(pre), _B.r712_own_runs(CURRENT)
    for s in r712["sources"]:
        a, b = (Path(x[s]) / "files" / "analysis" / f"{s}_results.txt" for x in (dirs_pre, dirs_cur))
        if a.exists() and b.exists():
            texts_cw[f"r712 {s}"] = (a.read_text(encoding="utf-8", errors="replace"),
                                     b.read_text(encoding="utf-8", errors="replace"))
        else:
            lacking[f"r712 {s}"] = [t for t, x in (("pre_r743", a), ("current", b)) if not x.exists()]
    not_compared = not_compared_of(lacking)
    for script in R713_CURRENT:
        texts_cw[f"r713 {Path(script).stem}"] = tuple(_A.sandbox_run(Path(script).name, paths[t], t, strict=False)
                                                      for t in ("pre_r743", "current"))
    cw = _B.changed_words(texts_cw)
    cw["not_compared"] = not_compared
    cw["lines_in_another_order"] = {f: v for f, (a, b) in sorted(texts_cw.items())
                                    if a != b and (v := lines_in_another_order(a, b))}
    w(f"WORDS    results files compared once every number is masked: {cw['files']}; that differ at all: "
      f"{len(cw['files_that_differ'])}, of them in the hashes of their inputs alone "
      f"{len(cw['files_that_differ_in_hashes_alone'])}; with changed words: {cw['files_with_changed_words'] or 'none'}")
    w("         not compared, having no result on either layer: "
      + ("; ".join(f"{f} ({why})" for f, why in not_compared.items()) or "none"))
    w("         with the same lines at another place (the table above counts lines and does not see their order): "
      + (", ".join(f"{f} ({len(v)} lines)" for f, v in cw["lines_in_another_order"].items()) or "none"))
    for f, v in cw["lines_in_another_order"].items():
        for x in v:
            w(f"  {f}: at another place: '{(x['after'] or x['before'])[:110]}'")
    for f, lines in cw["lines"].items():
        for x in lines:
            if x["before"] is None:
                w(f"  {f}: on the new layer alone: '{x['after']}'")
            elif x["after"] is None:
                w(f"  {f}: on R742's layer alone: '{x['before']}'")
            else:
                w(f"  {f}: '{x['before']}' -> '{x['after']}'")
    # p-values across a line in lines whose words are the same; a source of R712 that has one runs along the path
    pa, pa_compared, pa_skipped, pa_on_line, pa_exact = {}, {}, 0, {}, {}
    for f, (a, b) in sorted(texts_cw.items()):
        if a != b:
            found, compared, skipped = _B.p_across(a, b)
            pa_skipped += skipped
            if compared:
                pa_compared[f] = compared
            if found:
                pa[f] = found
            if on := p_on_a_line(a, b):
                pa_on_line[f] = on
            if f in P_GRIDS:
                pa_exact[f] = p_across_exact(a, b, P_GRIDS[f])
    # numbers from 0 to 1 that the pattern does not read (another name, or none, as in a column of a table)
    un, un_compared, un_on = {}, {}, {}
    for f, (a, b) in sorted(texts_cw.items()):
        if a != b:
            found, compared = numbers_unread_across(a, b)
            if compared:
                un_compared[f] = compared
            if found:
                un[f] = [classify_unread(f, x) for x in found]
            if on := numbers_unread_on_a_line(a, b):         # printed on a line: the print does not say which side
                un_on[f] = [classify_unread(f, x) for x in on]
    along_cache: dict = {}

    def along_of(f: str) -> dict:
        """The results text of a source of R712 on every layer of the path (run where it is not cached)."""
        if f not in along_cache:
            s = f.split(" ", 1)[1]
            texts_along = {"pre_r743": texts_cw[f][0], "current": texts_cw[f][1]}
            for t, _, _ in KIND_ORDER:
                got = _B.r712_sources_run(paths[t], t, [s])
                if s in got["failed"]:
                    raise RuntimeError(f"{s} fails on the path layer {t}")
                texts_along[t] = (Path(got["dirs"][s]) / "files" / "analysis" / f"{s}_results.txt").read_text(
                    encoding="utf-8", errors="replace")
            along_cache[f] = texts_along
        return along_cache[f]

    for f in sorted(set(pa) | {g for g, ex in pa_exact.items() if ex["found"]}):
        found = pa.get(f, [])
        if not f.startswith("r712 "):
            continue
        s = f.split(" ", 1)[1]
        along = along_of(f)
        for x in found:
            x["path"] = follow([_B.p_at(along[t], x["masked"], x["occurrence"], x["p_index"]) for t in PATH])
            x["carriers"] = carriers(f"analysis/{s}.py", x["path"]["steps"], r742)
            note(f"the p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
        for x in pa_exact.get(f, {}).get("found", []):       # the same, for the values across by the fractions
            x["path"] = follow([_B.p_at(along[t], x["masked"], x["occurrence"], x["p_index"]) for t in PATH])
            note(f"the exact p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
    for f, x in [(f, x) for group in (un, un_on) for f, items in group.items() for x in items]:
        if x["p"] and f.startswith("r712 "):                 # a p among them, of a source of R712: along the path
            along = along_of(f)
            x["path"] = follow([number_at(along[t], x["masked"], x["occurrence"], x["number_index"]) for t in PATH])
            note(f"the unread p of {f} at '{x['masked'][:48]}'", x["path"]["steps"])
    w(f"PVALUES  p-values on opposite sides of {' or of '.join(str(x) for x in P_LINES)} on the two layers in lines "
      f"whose words are the same (by pattern: a p is read where its name stands beside it; a p in a table column is "
      f"not seen by this table, and the last lines of this block list such numbers): "
      f"{sum(len(v) for v in pa.values())} in {len(pa)} files, of {sum(pa_compared.values())} values that the pattern "
      f"reads as a p (a name with p, q or P), compared in {len(pa_compared)} files; pairs skipped: {pa_skipped}")
    for f, found in pa.items():
        for x in found:
            w(f"  {f}: {x['before']} -> {x['after']}"
              + (f" [{x['path']['steps']}: " + " | ".join(str(v) for v in x["path"]["values"]) + "]"
                 if "path" in x else "")
              + f" '{x['text_after'][:100]}'")
    w(f"         printed on a line on one of the two layers (the print does not say on which side such a value "
      f"stands; the table above takes it as not below): {sum(len(v) for v in pa_on_line.values())} in "
      f"{len(pa_on_line)} files")
    for f, on in pa_on_line.items():
        for x in on:
            w(f"  {f}: {x['before']} -> {x['after']}, across as printed: {x['across_as_printed'] or 'no'} "
              f"'{x['text_after'][:100]}'")
    for f, ex in pa_exact.items():
        w(f"         {f}: its p stands on the grid k/{ex['grid']} (values off the grid: {ex['off_grid']}); "
          f"across a line by the exact fractions: {len(ex['found'])}, of them not in the table as printed: "
          f"{len(ex['not_in_the_printed_table'])}; in the table as printed and not across by the fractions: "
          f"{len(ex['printed_and_not_exact'])}")
        for x in ex["found"]:
            w(f"  {f}: {x['exact'][0]} -> {x['exact'][1]} (printed {x['before']} -> {x['after']})"
              + (f" [{x['path']['steps']}]" if "path" in x else "") + f" '{x['text_after'][:90]}'")
        for x in ex["printed_and_not_exact"]:
            w(f"  {f}: printed {x['before']} -> {x['after']} is {x['exact'][0]} -> {x['exact'][1]}, on one "
              f"side of every line: '{x['text_after'][:90]}'")
    w(f"         numbers from 0 to 1 that the pattern does not read (another name before them, or none, as in a column "
      f"of a table) and that stand on opposite sides of a line: {sum(len(v) for v in un.values())} in {len(un)} "
      f"files, of {sum(un_compared.values())} such numbers compared in {len(un_compared)} files; of them p-values: "
      f"{sum(x['p'] for v in un.values() for x in v)} (what each is, NAMED_NUMBERS and UNNAMED_NUMBERS say)")
    for f, items in un.items():
        for x in items:
            w(unread_line(f, x))
    w(f"         such numbers printed on a line on one of the two layers (the print does not say on which side such a "
      f"value stands; the list above takes it as not below): {sum(len(v) for v in un_on.values())} in {len(un_on)} "
      f"files; of them p-values: {sum(x['p'] for v in un_on.values() for x in v)}")
    for f, items in un_on.items():
        for x in items:
            w(unread_line(f, x) + f"; across as printed: {x['across'] or 'no'}")
    w()
    if rest_moves:
        w("STOP     values move between the last path layer and the new layer, which differ only in R743's "
          "annotations:")
        for x in rest_moves:
            w(f"  {x}")
        raise SystemExit("R743's adoption stops: a value moves at 'the rest' (R743's annotations): "
                         + "; ".join(rest_moves))
    cons = consumers()
    twr = _A.translated_words_readers(r709m)
    ann = _A.annotation_readers(twr["scripts"])
    w(f"CONSUMERS of the current corpus: {len(cons['found'])}; unclassified: {cons['unclassified'] or 'none'}")
    w(f"TRANSLATEDWORDS scripts that name translatedWords: {twr['read_translatedWords'] or 'none'}; that name the "
      f"annotations: {ann or 'none'}")
    result = {"round": "r743", "post_hoc": True, "adopted": "r743_petras_first_edition_errata",
              "decisions": r743.DECISIONS,
              "kinds": {t: [list(x) for x in v] for t, v in k.items()}, "invariants": inv,
              "layer_sha256": {"pre_r743": PRE_R743_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r743": PRE_R743_LOG_SHA},
              "path": {"layers": list(PATH), "steps": list(STEPS),
                       "layers_sha256": {t: sha(p) for t, p in paths.items()}},
              "word_census": wc, "words_along_the_path": words, "r717_ty2": ty2,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r703_diagnostic_moved": diag_moved},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": claims,
                       "diagnostics_moved": d_moved, "diagnostics": {"pre_r743": d_pre, "current": d_now},
                       "other_diagnostics_equal_the_snapshots": d_other},
              "carried_forward": cf, "carried_forward_held_against_the_commit": head,
              "kept_from_the_report_on_disk": kept,
              "r713": {"moved": x_moved},
              "r714": {"column": col714, "counts": counts714, "classification_file_moves": classification_moved,
                       "marks": r714["downgrades_marked"],
                       "marks_as_before": r714["downgrades_marked"] == prev["r714"]["downgrades_marked"]},
              "kuro_identical_pre_vs_current": ku_same, "r525_parser_l": r525, "r525_moves": r525_moves,
              "r727": cmp727, "rescore": resc, "changed_words": cw,
              "p_values_across": {"lines": list(P_LINES), "pattern": P_RX.pattern, "compared": pa_compared,
                                  "pairs_skipped": pa_skipped, "found": pa, "printed_on_a_line": pa_on_line,
                                  "grids": dict(P_GRIDS), "exact": pa_exact,
                                  "unread": {"compared": un_compared, "found": un, "printed_on_a_line": un_on}},
              "sources_of_moves": {**sources, "moves_at_the_rest": rest_moves},
              "consumers": cons, "translated_words_readers": twr, "annotation_readers": ann,
              "input_hashes": {"before_r743.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r743_module": text_sha(ROOT / "analysis" / "r743_petras_first_edition_errata.py")}}
    result = json.loads(json.dumps(result, ensure_ascii=False))
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "--snapshot-before":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        BEFORE.write_text(json.dumps(snapshot_before(sys.argv[2]), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{BEFORE.relative_to(ROOT).as_posix()} written from the reports committed at {sys.argv[2]}")
    else:
        main()
