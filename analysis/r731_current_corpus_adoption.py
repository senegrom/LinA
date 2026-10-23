"""
R731 -- THE LEADS R730 LEFT OPEN, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
================================================================================

Why. analysis/r731_open_leads_errata.py records how the current corpus treats the leads R730 left open, with the user's
decisions of 2026-10-18: step T puts translatedWords in step (72 edits in 60 records), step G3 corrects 26 records
(dividers, corner joins, complex signs, fragments written apart, step A's lost [?]), and R731's step H marks syllabic
tokens only (107 of R730's rows withheld) and writes restored signs with edge brackets; annotations record 28 open
variants, a flag, notes on three of R730's variants and the translatedWords text of R729's six resolutions. R710's
build gains the three steps and R731's annotation pass behind build(with_r731), and the current corpus
(data/corpus_current/linear_a_current.json) is regenerated. The baseline stays frozen.

What is re-run.
- Everything pinned to the current corpus is regenerated on the new layer:
  - R711, the programme's verdict rounds (its fingerprint includes the layer's text sha);
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections r731).
- The KU-RO and KI-RO rounds R716 ran in R712's sandbox (R397, R459, R533, R558) run on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without R731, rebuilt byte for byte);
  - the new layer.
  Step H's logogram rule moves transliteration-only readers back to the baseline's reading of the logograms it no longer
  brackets (R558 counted HT 24a's *559[ as damaged), and step G3 relabels four tokens and joins two complex signs.
- The other readers of the current corpus (CONSUMERS: every tracked script in analysis/ and tools/ that names it):
  - R727 is registered on the layer before F, whose hash it pins. It runs again, unchanged, on the new layer, as in
    R728-R730: a fresh interpreter loads its module and points its Linear A input, and that input's pin, at the new
    layer. Its draws stay in the run cache and its report is kept as reports/r731/r727_on_corrected_layer.json. It is
    compared with R727's registered report and with R730's re-run (reports/r730/r727_on_corrected_layer.json); its arms
    that do not read the Linear A corpus must reproduce in both comparisons.
  - The sign reader's rescoring (tools/signreader/rescore.py): the stored held-out readings are scored against the
    baseline, the layer before R731 and the new layer.
  - R716, R728, R729 and R730's adoption scripts stop with a message if run again: their layers rebuild byte for byte
    (R710 with with_r728=False, with_r729=False, with_r730=False and with_r731=False). R717 reads TY 2's
    transliteratedWords only: its check (84 read, 82 gone) is repeated on the new layer, where step H no longer
    brackets TY 2's *309 and *309B.
- The word census: the standard damage filter (R687/R692/R698) and R705's lexicon on the layer before R731 and on the
  new layer, the types each loses and gains, and R727's Linear A word count.
- Where the moves come from (post hoc): two test layers split R731's change into three steps. The first is steps T and
  G3 with R710's whole step H: the new layer with its restoration forms and its withheld marks written as R710's rule
  writes them. The second adds R731's edge brackets: the new layer with only the withheld marks put back. Along the
  layer before R731, the two test layers and the new layer, a value moves with T/G3, with the edge brackets (decision 1)
  or with the wide line (decision 2). R699 runs on all four layers (R709's single-round runner, string-hash seed 0, as in
  R711); R712's source rounds (R712's runner), R713's R476 run and the four KU-RO rounds run on the two test layers.
This script parses the outputs, reports what moves, and compares R711-R714 with their values before this round
(reports/r731/before_r731.json, taken from the reports committed at b5a7447: --snapshot-before b5a7447). Where a KU-RO
round's results file differs between the layer before R731 and the new layer, every differing line is recorded,
aligned by difflib. It also lists the scripts run on the current corpus and checks that none of them names
translatedWords, itself or in a local module it names.

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The corrections are R731's, each sourced
to its edition, to Younger's transcription or to the record's own fields, and its writing conventions are the user's.
No reading, value, name or affiliation. Post hoc: nothing in this round was pre-registered.
Usage: r731_current_corpus_adoption.py [--snapshot-before REV]. Sandbox and R727 runs are cached under LINA_R731_RUNS
(default data/intake/local/r731_runs, gitignored). R727 needs its local inputs (LINA_DAVIS_TABLES, LINA_LINEARB_JS),
and the rescoring the sign reader's stored readings (LINA_SIGNREADER_WORK; the current default reader's work folder in
LINA_SIGNREADER_DEFAULT, where given). Where a local input is missing, the committed values are carried forward and the
transcript says so. Run every job at the lowest CPU priority.
Since R732 (step G4 and R732's step H) the current corpus is no longer the layer this round produced. Both of its layers
still rebuild byte for byte (R710 with with_r732=False, with and without R731), and its committed outputs stand; the
round does not run again, because R711-R713 now describe the later layer.
"""
from __future__ import annotations

import collections
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r731"
BEFORE = OUT_DIR / "before_r731.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r731_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R730_R727 = ROOT / "reports" / "r730" / "r727_on_corrected_layer.json"
RUNS = Path(os.environ.get("LINA_R731_RUNS", ROOT / "data" / "intake" / "local" / "r731_runs"))
PRE_R731_SHA = "7693d51ecbcfd535996cd0a454980c57cc764d3e113b0b903097ca005ff119aa"      # the layer committed at b5a7447
PRE_R731_LOG_SHA = "ed33d52317d1b25adf60de1da0fb9194f5c45825aee3650690e7f1820174450f"  # its changelog
POST_R731_SHA = "6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e"     # R731's layer (committed at 6503f70)
SNAPSHOT_REV = "b5a7447"
LA_PIN = "data/corpus_current/linear_a_current.json"
LACUNA = "\U0001076B"
SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")     # R687, R692, R698 and R705's sign test
SCRIPTS = {"r397": "r397_gra_arithmetic_verification.py", "r459": "r459_total_hierarchy_arithmetic.py",
           "r533": "r533_archive_flow_reconciliation.py", "r558": "r558_kiro_debtor_prosopography.py"}
# R716's patterns (what the corrections could move), read from each round's own results file
PATTERNS = {
    "r397": {"closure": r"CLOSURE RATE: ([\d.]+)%\s+\((\d+)/(\d+)\)"},
    "r459": {"closure_full_half_int": r"full=([\d.]+)%\s+half=([\d.]+)%\s+int=([\d.]+)%",
             "closing_sections": r"it rises to (\d+)/(\d+) = ([\d.]+)%",
             "HT127b": r"HT127b\s+-\s+grand\s+\d+\s+(\d+)\s+(\d+)\s+([+-]\d+)\s+\S+\s+(\S+)",
             "HT131b_potokuro": r"PO-TO-KU-RO TABLET: HT131b[^\n]*\n[^\n]*\n  PO-TO-KU-RO value \(full policy\) = ([\d+/]+)"},
    "r533": {"kiro_median": r"KIRO\s+n=(\d+)\s+median=([\d.]+)", "kuro_median": r"KURO\s+n=(\d+)\s+median=([\d.]+)",
             "kiro_vs_kuro": r"KI-RO vs KU-RO\s+n=\d+ vs \d+\s+med [\d.]+ vs [\d.]+\s+z=([-+\d.]+)\s+p_perm=([\d.]+)",
             "mass_ratio": r"archive KI-RO/KU-RO mass ratio: full=([\d.]+)"},
    "r558": {"HT34_kiro": r"HT34\s+\(untagged\)\s+UNTAGGED\s+val=(\d+)", "verdict_e": r"VERDICT \(e\): ([^\n]+)"},
}
R558_EXCLUSIONS = r"token exclusions: ([^\n]+)"      # R558's five exclusion counts, in its own order
R558_FIELDS = ("damaged or not clean", "not PN-shape", "ligature", "function words", "glyph lacuna")
# every tracked script in analysis/ and tools/ that names the current corpus, and what this round does with it
CONSUMERS = {
    "analysis/r710_current_corpus.py": "the generator (steps T and G3, R731's step H and annotation pass added behind "
                                       "build(with_r731))",
    "analysis/r711_current_corpus_reruns.py": "regenerated",
    "analysis/r712_synopsis_recheck.py": "regenerated",
    "analysis/r713_inventory_corrections.py": "regenerated (reads the corpus through R712's paths)",
    "analysis/r716_current_corpus_r715_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r728=False)",
    "analysis/r717_collation_followup.py": "not re-run: reads TY 2's transliteratedWords only; its check is repeated on "
                                           "the new layer here",
    "analysis/r727_davis_syllabotactic_controls.py": "registered on the layer before F; run again on the new layer (its "
                                                     "report: reports/r731/r727_on_corrected_layer.json)",
    "analysis/r728_current_corpus_pr14_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r729=False)",
    "analysis/r728_pr14_errata.py": "step F's data; its census describes R728's layer, which its test rebuilds with "
                                    "build(with_r729=False)",
    "analysis/r729_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r730=False)",
    "analysis/r729_open_items_errata.py": "step G's data; its census describes R729's layer, which its tests rebuild with "
                                          "build(with_r730=False)",
    "analysis/r730_complex_signs_errata.py": "step G2's data; its census describes R730's layer, which its tests rebuild "
                                             "with build(with_r731=False); its main() reads build(), so it is not re-run "
                                             "after R731",
    "analysis/r730_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r731=False)",
    "analysis/r731_open_leads_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r731_current_corpus_adoption.py": "this round",
    "tools/signreader/rescore.py": "rescored here on the three corpora",
}
TAGS = ("v1+v3", "v1+v2")          # the previous readers whose rescoring tools/signreader/README.md quotes
# the current default reader (adopted in 3f69b04): its work folder (build_default_pr14.py's arm b), whose
# results/reader_eval_v3.json holds its held-out readings; scored only where the folder is given
DEFAULT_READER = os.environ.get("LINA_SIGNREADER_DEFAULT")
DEFAULT_TAG = "v3"
# R713's re-runs on the current corpus (its X1, R433, runs on the baseline only), and the other scripts run on it
R713_CURRENT = ("analysis/r476_document_genre_typology.py", "analysis/r479_livestock_gender_subsystem.py")
# R713's X2 values (R476's genre map), with R713's patterns
R476_X2 = {"zakros": r"^\s*Zakros\s+N=(\d+\s+.*)$", "libation_total": r"^\s*LIBATION\s+(\d+)\s+[0-9.]+%",
           "ledger_total": r"^\s*LEDGER\s+(\d+)\s+[0-9.]+%"}
# R699 (the round whose current-corpus label moves) and the runner R711 runs it with
R699 = "analysis/r699_formant_geography.py"
R709 = "analysis/r709_plate_collation_errata.py"
R699_KEYS = ("elements", "share_kn", "share_mainland", "difference", "p")
# where the moves come from (post hoc): the layers in order, and the step between each and the next. Step T changes only
# translatedWords, which none of the scripts run here reads (TRANSLATEDWORDS below), so a 'T/G3' move is G3's.
PATH = ("pre_r731", "r710_step_h", "wide_line_off", "current")
STEPS = ("T/G3", "edge brackets", "wide line")
OTHER_READERS = ("analysis/r717_collation_followup.py", "analysis/r727_davis_syllabotactic_controls.py",
                 "tools/signreader/rescore.py")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def layer_text(corpus: dict) -> str:
    return json.dumps(corpus, ensure_ascii=False, indent=0) + "\n"     # R710's serialisation


def log_text(rows: list) -> str:
    """R710's changelog serialisation."""
    lines = ["record\tcorrection\tkind\tlocus\tbefore\tafter\tref"]
    lines += ["\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) for row in rows]
    return "\n".join(lines) + "\n"


def content(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "r710"}


# ---------------------------------------------------------------------------- the snapshot before this round

def _show(rev: str, rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{rel}"], capture_output=True, check=True).stdout


def snapshot_before(rev: str) -> dict:
    """R711-R714's values and the layer's manifest as committed at `rev` (R730's before_r730.json recipe)."""
    r711 = json.loads(_show(rev, "reports/r711/current_corpus_reruns.json"))
    r712 = json.loads(_show(rev, "reports/r712/synopsis_recheck.json"))
    r713 = json.loads(_show(rev, "reports/r713/inventory_corrections.json"))
    r714 = json.loads(_show(rev, "reports/r714/inventory.json"))
    man_b = _show(rev, "data/corpus_current/manifest.json")
    man = json.loads(man_b)
    layer = _show(rev, "data/corpus_current/linear_a_current.json")
    tsv = _show(rev, "reports/r714/current_results.tsv").decode("utf-8")
    col = {row["round"]: row["corrected_by_r712_r713"]
           for row in csv.DictReader(io.StringIO(tsv, newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}
    return {
        "r711": {"verdict": r711["verdict"],
                 "labels_current": {r["round"]: r["labels_current"] for r in r711["rows"]},
                 "moved_p_or_power": {r["round"]: r["moved_p_or_power"] for r in r711["rows"]},
                 "n_moved": {r["round"]: r["n_moved"] for r in r711["rows"]},
                 "lexicons_r705": next(r.get("lexicons") for r in r711["rows"] if r["round"] == "r705"),
                 "post_hoc_r703": {k: r711["post_hoc_r703"][k] for k in ("labels_current", "labels_equal",
                                                                         "moved_p_or_power", "pk_pairs")},
                 "fingerprint": r711["fingerprint"]},
        "r712": {"verdict": r712["verdict"],
                 "claims": {r["id"]: {"status": r["status"], "current": r["current"]} for r in r712["rows"]},
                 "post_hoc": r712["post_hoc"], "fingerprint": r712["fingerprint"]},
        "r713": {"X1_w_findspot_0": r713["X1"]["w_findspot_0"], "X2_current": r713["X2"]["current"],
                 "X3_current": r713["X3"]["current"], "fingerprint": r713["fingerprint"]},
        "r714": {"important_results_that_hold": r714["important_results_that_hold"],
                 "corrected_rounds": r714["corrected_rounds"], "downgraded": r714["downgraded"],
                 "corrected_by_r712_r713": col, "corrections_refreshed_by": r714.get("corrections_refreshed_by")},
        "layer": {"sha256": hashlib.sha256(layer).hexdigest(), "manifest_text_sha256": hashlib.sha256(
            man_b.replace(b"\r\n", b"\n")).hexdigest(), "corrections": man["corrections"],
            "changed_records": man["changed_records"],
            "open_variant_records": man["open_variant_records"], "open_variants": man["open_variants"],
            "resolved_variant_records": man["resolved_variant_records"],
            "changelog_sha256": man["outputs"]["changelog.tsv"]},
        "source": f"reports/r711, r712, r713, r714 and data/corpus_current/manifest.json as committed at {rev} (before "
                  "R731 regenerated them)"}


# ---------------------------------------------------------------------------- R712's sandbox (R716's runner)

def sandbox_run(script: str, corpus: Path, tag: str) -> str:
    """The script's results file after a run in R712's sandbox on `corpus` (cached by script and corpus hash)."""
    key = hashlib.sha256(f"{sha(ROOT / 'analysis' / script)}|{sha(corpus)}".encode()).hexdigest()[:16]
    out = RUNS / f"{Path(script).stem}_{tag}_{key}"
    res = out / "files" / "analysis" / (Path(script).stem + "_results.txt")
    if not res.exists():
        out.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "analysis" / "r712_synopsis_recheck.py"), "--sandbox",
                        str(ROOT / "analysis" / script), str(corpus), str(out)], cwd=ROOT, env=env, check=False,
                       capture_output=True)
        man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        if man.get("error") or not res.exists():
            raise RuntimeError(f"{script} on {tag}: {man.get('error')}")
        other = [r for r in man["reads"] if not r.endswith("inscriptions.json") and not r.startswith("analysis/r")]
        if other:
            raise RuntimeError(f"{script} reads other outputs: {other}")
    return res.read_text(encoding="utf-8")


def parse(rnd: str, text: str) -> dict:
    out = {}
    for key, pat in PATTERNS[rnd].items():
        m = re.search(pat, text)
        out[key] = list(m.groups()) if m else None
    return out


def results_diff(before: str, after: str) -> dict:
    """Two results files' differing lines, aligned by difflib: every changed block, with the number of its first line
    on each side (1-based) and its lines without their indentation; and the counts of lines removed and added."""
    a, b = before.splitlines(), after.splitlines()
    blocks = [{"op": op, "before_from": i1 + 1, "after_from": j1 + 1,
               "before": [x.strip() for x in a[i1:i2]], "after": [x.strip() for x in b[j1:j2]]}
              for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
              if op != "equal"]
    return {"removed": sum(len(x["before"]) for x in blocks), "added": sum(len(x["after"]) for x in blocks),
            "blocks": blocks}


# ---------------------------------------------------------------------------- where the moves come from (post hoc)

def wide_line_off(after: dict, held: dict) -> str:
    """The second test layer's text: the new layer with the marks R731's step H withholds put back, each as R710's rule
    writes it, so that only those tokens differ; steps T and G3, the edge brackets and the annotations stay R731's."""
    test = json.loads(layer_text(after))
    for (rid, i), (tok, mark) in sorted(held.items()):
        if test[rid]["transliteratedWords"][i] != tok:
            raise AssertionError(f"{rid} token {i} is not {tok!r}")
        test[rid]["transliteratedWords"][i] = mark
    return layer_text(test)


def r710_step_h(wide_off: str, rows: list, glyphs: dict, mark, refs: tuple) -> str:
    """The first test layer's text: the second with each restoration form R731's step H writes (its change-log rows
    whose source is one of `refs`) written as R710's rule writes it (`mark`, R710's mark_damage: a [?] at each inner
    lacuna). That is steps T and G3 with R710's whole step H; only those tokens differ from the second."""
    test = json.loads(wide_off)
    for rid, cls, _, locus, tok, form, ref in rows:
        if cls != "H" or ref not in refs:
            continue
        i = int(locus.split()[1])
        old = mark(tok, glyphs[rid][i])
        if test[rid]["transliteratedWords"][i] != form or old is None:
            raise AssertionError(f"{rid} token {i}: not {form!r}, or R710's rule leaves {tok!r} unmarked")
        test[rid]["transliteratedWords"][i] = old
    return layer_text(test)


def r699_run(corpus: Path, tag: str) -> dict:
    """R699's label and entry-initial comparison on `corpus`: R709's single-round runner under string-hash seed 0, as
    R711 runs it (cached by the two scripts and the corpus hash)."""
    key = hashlib.sha256(f"{sha(ROOT / R699)}|{sha(ROOT / R709)}|{sha(corpus)}".encode()).hexdigest()[:16]
    out = RUNS / f"r699_{tag}_{key}.json"
    if not out.exists():
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / R709), "--single", "r699", f"{tag}0",
                               str(corpus), str(out)], cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(f"R699 on {corpus.name}: {proc.stderr[-2000:]}")
    res = json.loads(out.read_text(encoding="utf-8"))
    ei = res["result"]["results"]["entry_initial"]
    return {"label": res["labels"]["verdict"], **{k: ei[k] for k in R699_KEYS}}


def r712_sources_run(corpus: Path, tag: str) -> dict:
    """R712's source rounds on `corpus`, with R712's runner (its sandbox, string-hash seed and parallel jobs; no source
    reads another's output, as R712's report records), cached under LINA_R731_RUNS: each claim's values as R712 reads
    them, and R712's post-hoc D1 (coverage over the actual lexical universe) and D5 (that universe)."""
    m = _load("r712_for_r731_sources", "analysis/r712_synopsis_recheck.py")
    rep = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    if any(v["reads_source_rounds"] for v in rep["runs"].values()):
        raise AssertionError("an R712 source reads another source's output")
    m.RUNS_DIR = RUNS / "r712_sources"
    got = {s: r for (s, _), r in m.run_batch([(s, tag, corpus, {}) for s in rep["sources"]]).items()}
    errors = {s: r["error"][-300:] for s, r in got.items() if r.get("error")}
    if errors:
        raise RuntimeError(f"R712's sources on {corpus.name}: {errors}")
    diag = m.post_hoc({s: {"current_dir": r["dir"]} for s, r in got.items()})
    return {"claims": {c["id"]: m.values(c, m.results_text(got[c["source"]], c["source"])) for c in m.CLAIMS},
            "D1": diag["D1_coverage_actual_denominators"], "D5": diag["D5_lexical_universe"]["current"]}


def r476_x2(text: str) -> dict:
    """R713's X2 values (R476's genre map), read as R713 reads them."""
    out = {}
    for k, pat in R476_X2.items():
        m = re.search(pat, text, re.M)
        out[k] = None if not m else m.group(1) if k == "zakros" else float(m.group(1))
    return out


def steps_of_move(*values) -> str:
    """The steps at which a value moves along PATH (the layer before R731, the two test layers, the new layer), joined
    with ' + '; 'unchanged' where it moves at none."""
    return " + ".join(s for s, a, b in zip(STEPS, values, values[1:]) if a != b) or "unchanged"


def field_steps(fields, *layers: dict) -> str:
    moved = [f"{f} {steps_of_move(*(x[f] for x in layers))}" for f in fields if layers[0][f] != layers[-1][f]]
    return ", ".join(moved) or "unchanged"


def shared_lines(before: str, after: str, test: str) -> dict:
    """Two layers' results files: the lines found in only one of them (counted with repeats), and how many of those
    the test layer's file has beyond the other layer's count of the same line."""
    b, a, t = (collections.Counter(x.splitlines()) for x in (before, after, test))
    ob, oa = b - a, a - b
    return {"only_before": sum(ob.values()), "only_before_on_test": sum((ob & (t - a)).values()),
            "only_after": sum(oa.values()), "only_after_on_test": sum((oa & (t - b)).values())}


def _v(x) -> str:
    return f"{x:g}" if isinstance(x, float) else str(x)


# ---------------------------------------------------------------------------- R727 on another layer

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir`. Every other pin is checked as registered."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r731", "analysis/r727_davis_syllabotactic_controls.py")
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


def r727_repo_pairs(corpus: Path) -> set:
    """R727's repository Linear A benchmark for `corpus`: the attested sign pairs of its Linear A words on R727's
    21-sign grid (R727: la_repo = pairs_of(la21)), as label pairs."""
    m = _load("r727_pairs_for_r731", "analysis/r727_davis_syllabotactic_controls.py")
    m.LA_CURRENT = corpus
    docs, _ = m.la_documents()
    inv = {v: k for k, v in m.IDX21.items()}
    return {(inv[a], inv[b]) for a, b in m.pairs_of([m.indexed(w, m.IDX21) for w in docs])}


def r727_rerun(corpus: Path) -> dict | None:
    """R727's report on `corpus` (cached by R727's script and the corpus hash); None when its local inputs are absent."""
    m = _load("r727_probe_for_r731", "analysis/r727_davis_syllabotactic_controls.py")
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


def r727_compare(old: dict, new: dict) -> dict:
    # A_LB_to_LA_repo is not here: its benchmark, the repository's Linear A pairs, is built from the Linear A corpus
    # (R727: la_repo = pairs_of(la21)), so it moves when the corpus's attested sign pairs move. R728-R730's adoption
    # scripts listed it among these arms; their corpus changes left its 144 pairs unchanged.
    la_free = ("A_LB_to_LA", "A_NONAME_to_LA", "A_COMPLETE_to_LA", "A_PY_to_LA", "A_KN_to_LA",
               "A10_LB_to_LA", "PC_KN_to_PY", "PC_PY_to_KN")
    moved_arms = {k: {"before": old["summary"][k], "after": new["summary"][k]} for k in old["summary"]
                  if old["summary"][k] != new["summary"].get(k)}
    moved_c = {k: {"before": old["stage_c"][k], "after": new["stage_c"][k]} for k in old["stage_c"]
               if old["stage_c"][k] != new["stage_c"].get(k)}
    return {"verdict_A": [old["verdict_A"], new["verdict_A"]], "verdict_B": [old["verdict_B"], new["verdict_B"]],
            "qualifiers": [old["qualifiers"], new["qualifiers"]],
            "rates_moved": {k: [old["rates"][k], new["rates"][k]] for k in old["rates"]
                            if old["rates"][k] != new["rates"].get(k)},
            "census_linear_a": [old["census"]["linear_a"], new["census"]["linear_a"]],
            "repo_LA_pairs": [old["sizes"]["benchmarks"]["repo_LA"], new["sizes"]["benchmarks"]["repo_LA"]],
            "arms_moved": moved_arms, "stage_c_moved": moved_c,
            "linear_a_free_arms_reproduce": all(old["summary"][k] == new["summary"][k] for k in la_free)
            and old["davis_comparisons"] == new["davis_comparisons"] and old["stage0"] == new["stage0"]}


# ---------------------------------------------------------------------------- the sign reader's rescoring

def rescore_all(corpora: dict) -> dict | None:
    """tools/signreader/rescore.py's scoring of the stored held-out readings against each corpus; None when the
    readings are not on this machine."""
    sys.path.insert(0, str(ROOT / "tools" / "signreader"))
    rs = _load("rescore_for_r731", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r731", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
    path = Path(DEFAULT_READER) / "results" / f"reader_eval_{DEFAULT_TAG}.json" if DEFAULT_READER else None
    if path is not None and path.exists():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["default_reader"] = {name: rs.rescore(ev, d) for name, d in data.items()}
    return out


def consumers() -> dict:
    """Tracked scripts in analysis/ and tools/ that name the current corpus (git ls-files; the file system if git is not
    available)."""
    try:
        files = set(subprocess.run(["git", "-C", str(ROOT), "ls-files", "analysis", "tools"], capture_output=True,
                                   text=True, check=True).stdout.split())
    except (OSError, subprocess.CalledProcessError):
        files = {p.relative_to(ROOT).as_posix() for d in ("analysis", "tools") for p in (ROOT / d).rglob("*.py")}
    files |= {n for n in CONSUMERS if (ROOT / n).exists()}          # this round's scripts, before they are committed
    hits = sorted(f for f in files if f.endswith(".py") and (ROOT / f).exists() and re.search(
        r"corpus_current|linear_a_current|r712\.CURRENT", (ROOT / f).read_text(encoding="utf-8", errors="replace")))
    return {"found": hits, "unclassified": [f for f in hits if f not in CONSUMERS],
            "classified_not_found": sorted(n for n in CONSUMERS if n not in hits)}


def _local_modules(rel: str, seen: set) -> None:
    """Add `rel` and, recursively, every local module it names to `seen`: a path under analysis/ or tools/, a module of
    those folders that it imports, or an analysis script named by its stem (as _load-style loaders do). Over-inclusive
    on purpose: a name in a docstring counts too."""
    if rel in seen or not (ROOT / rel).exists():
        return
    seen.add(rel)
    text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
    names = set(re.findall(r"(?:analysis|tools)/[\w/]+\.py", text))
    for mod in re.findall(r"^\s*(?:from|import)\s+(\w+)", text, re.M):
        names |= {f"{d}/{mod}.py" for d in ("analysis", "tools", "tools/signreader") if (ROOT / d / f"{mod}.py").exists()}
    names |= {f"analysis/{s}.py" for s in re.findall(r"\b(r\d{3}_\w+)\b", text) if (ROOT / "analysis" / f"{s}.py").exists()}
    for name in sorted(names):
        _local_modules(name, seen)


def translated_words_readers(r709=None) -> dict:
    """The scripts run on the current corpus: R711's rounds (R709's RERUN_ROUNDS), R712's sources (its committed
    report), R713's two re-runs on it, the KU-RO and KI-RO rounds, R717, R727 and the sign reader's rescoring. For each,
    the local modules it reaches (itself included) that name the field translatedWords; none is expected."""
    if r709 is None:
        r709 = _load("r709_for_r731_readers", "analysis/r709_plate_collation_errata.py")
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    lists = {"r711": [rel for _, rel in r709.RERUN_ROUNDS], "r712": [f"analysis/{s}.py" for s in r712["sources"]],
             "r713": list(R713_CURRENT), "kuro_kiro": [f"analysis/{s}" for s in SCRIPTS.values()],
             "other": list(OTHER_READERS)}
    scripts = sorted({s for v in lists.values() for s in v})
    reach = {}
    for s in scripts:
        seen: set = set()
        _local_modules(s, seen)
        hit = sorted(m for m in seen if "translatedWords" in (ROOT / m).read_text(encoding="utf-8", errors="replace"))
        if hit:
            reach[s] = hit
    return {"lists": {k: len(v) for k, v in lists.items()}, "n_scripts": len(scripts), "scripts": scripts,
            "missing": [s for s in scripts if not (ROOT / s).exists()], "read_translatedWords": reach}


# ---------------------------------------------------------------------------- the word census and R717's check

def word_census(before: dict, after: dict) -> dict:
    """The standard damage filter's word types and tokens (R687/R692/R698: a hyphen, every part a sign, no lacuna in the
    glyph, none of '[', ']', '?', '+'; the token and glyph lists in step) and R705's lexicon (a hyphen, every part a
    sign), on the layer before R731 and on the new layer, with the types each loses and gains."""
    def standard(corpus):
        c = collections.Counter()
        for rec in corpus.values():
            tw, gw = rec.get("transliteratedWords") or [], rec.get("words") or []
            if len(tw) != len(gw):
                continue
            for t, g in zip(tw, gw):
                if "-" in t and LACUNA not in g and not any(ch in t for ch in "[]?+") and \
                        all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                    c[t] += 1
        return c

    def r705(corpus):
        c = collections.Counter()
        for rec in corpus.values():
            for t in rec.get("transliteratedWords") or []:
                if "-" in t and all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                    c[t] += 1
        return c

    out = {}
    for name, fn in (("standard", standard), ("r705", r705)):
        a, b = fn(before), fn(after)
        out[name] = {"types": [len(a), len(b)], "tokens": [sum(a.values()), sum(b.values())],
                     "types_lost": sorted(set(a) - set(b)), "types_gained": sorted(set(b) - set(a)),
                     "tokens_moved": {t: [a.get(t, 0), b.get(t, 0)] for t in sorted(set(a) | set(b))
                                      if a.get(t, 0) != b.get(t, 0)}}
    return out


def r717_ty2(layer: dict) -> dict:
    """R717's check on TY 2, repeated on a layer: step E reads the numeral 84 where the baseline has 82."""
    tw = layer["TY2"]["transliteratedWords"]
    return {"84_read": "84" in tw, "82_gone": "82" not in tw, "holds": "84" in tw and "82" not in tw}


def invariants(before: dict, after: dict, log_before, log_after, r731) -> dict:
    """What moves between the layer before R731 and the new one. The text moves exactly in step T's and step G3's
    records and in the records whose step H rows change; the change log moves only by T, G3 and H rows, and every step H
    row it loses is a withheld mark, a row of a G3 record or a restoration form R731 rewrites; the annotations move only
    in the changed records and in the records R731's tables annotate; a record whose 'r710' key goes equals the
    baseline."""
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))

    def hrows(log, rid):
        return sorted((r[3], r[5]) for r in log.rows if r[0] == rid and r[1] == "H")
    h_moved = sorted(r for r in after if hrows(log_before, r) != hrows(log_after, r))
    expected = sorted(set(r731.GLOSSES) | set(r731.TEXT) | set(h_moved))
    tables = (set(r731.OPEN_VARIANTS) | {u["record"] for u in r731.LAYER_UPDATES} | set(r731.RESOLUTION_UPDATES)
              | set(r731.FLAGS))
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    restored = set(r731.RESTORED_SIGNS)
    held = {(rid, tok) for (rid, _), (tok, _) in log_after.held.items()}
    bad_rows = [r for r in gained + lost if r[1] not in ("T", "G3", "H")]
    bad_lost_h = [r for r in lost if r[1] == "H" and not ((r[0], r[4]) in held or r[0] in r731.TEXT or r[0] in restored)]
    bad_gained_h = [r for r in gained if r[1] == "H" and not (r[0] in r731.TEXT or r[0] in restored)]
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "expected_changed": expected, "text_moves_as_expected": changed == expected,
            "h_moved_records": h_moved, "annotated_records": annotated,
            "annotations_move_as_expected": set(annotated) <= set(changed) | tables
            and (tables | set(r731.GLOSSES) | set(r731.TEXT)) <= set(annotated),
            "changelog": {"gained": len(gained), "lost": len(lost),
                          "gained_by_class": dict(sorted(collections.Counter(r[1] for r in gained).items())),
                          "lost_by_class": dict(sorted(collections.Counter(r[1] for r in lost).items())),
                          "rows_of_other_classes": [list(r[:6]) for r in bad_rows],
                          "h_rows_lost_unexplained": [list(r[:6]) for r in bad_lost_h],
                          "h_rows_gained_unexplained": [list(r[:6]) for r in bad_gained_h],
                          "holds": not (bad_rows or bad_lost_h or bad_gained_h)},
            "r710_key_dropped": dropped,
            "r710_key_dropped_equal_baseline": all(content(after[r]) == base[r] for r in dropped)}


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r731_adoption", "analysis/r710_current_corpus.py")
    r731 = r710.r731
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w("=" * 78)
    w("R731 -- THE LEADS R730 LEFT OPEN, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    if sha(CURRENT) != POST_R731_SHA:
        raise SystemExit("the current corpus has moved on since R731 (R732 added step G4 and edge marks to step H): "
                         "R731's layers rebuild with R710's build(with_r732=False), and its committed outputs stand")
    _, after, log_after, *_ = r710.build(with_r732=False)
    _, before, log_before, *_ = r710.build(with_r731=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r731.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R731_SHA, "the pre-R731 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r731.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R731_LOG_SHA, "the pre-R731 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r731)
    assert inv["text_moves_as_expected"], (inv["changed_records"], inv["expected_changed"])
    assert inv["annotations_move_as_expected"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert inv["r710_key_dropped_equal_baseline"], inv["r710_key_dropped"]
    h_before = sum(1 for r in log_before.rows if r[1] == "H")
    open_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("open_variants"))
    res_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("resolved_variants"))
    by_source = collections.Counter("+".join(k for k, s in (("T", r731.GLOSSES), ("G3", r731.TEXT),
                                                            ("H", inv["h_moved_records"])) if rid in s)
                                    for rid in inv["changed_records"])
    w(f"LAYER    steps T, G3 and R731's step H adopted: T {manifest['corrections'].get('T')} rows, G3 "
      f"{manifest['corrections'].get('G3')} rows in {len(r731.TEXT)} records; H {h_before} -> "
      f"{manifest['corrections'].get('H')} ({len(log_after.held)} marks withheld)")
    w(f"         text moves in {len(inv['changed_records'])} records (" + ", ".join(
        f"{k} {v}" for k, v in sorted(by_source.items())) + "); annotations move in "
      f"{len(inv['annotated_records'])}; records that lose their 'r710' key (they equal the baseline again): "
      f"{len(inv['r710_key_dropped'])}")
    w(f"         open variants in {open_recs} records (manifest {manifest.get('open_variant_records')}); R654 variants "
      f"resolved in {res_recs} records (manifest {manifest.get('resolved_variant_records')})")
    w(f"         change log: {inv['changelog']['gained']} rows gained ({inv['changelog']['gained_by_class']}), "
      f"{inv['changelog']['lost']} lost ({inv['changelog']['lost_by_class']}); only T, G3 and H rows move, every lost H "
      f"row explained: {inv['changelog']['holds']}")
    w(f"         current corpus sha256 {PRE_R731_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R731 layer and its "
      f"change log rebuild byte for byte without R731)")
    ty2 = {"pre_r731": r717_ty2(before), "current": r717_ty2(after)}
    w(f"R717     TY 2 reads 84, not 82, on the new layer: {ty2['current']['holds']}")
    w()
    # --- the word census
    wc = word_census(before, after)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}")
    w()
    # --- the KU-RO / KI-RO rounds in R712's sandbox
    corpora = {"baseline": BASELINE, "pre_r731": pre, "current": CURRENT}
    runs, same_text, text_diff, ku_texts = {}, {}, {}, {}
    for rnd, script in SCRIPTS.items():
        texts = ku_texts[rnd] = {tag: sandbox_run(script, path, tag) for tag, path in corpora.items()}
        runs[rnd] = {tag: parse(rnd, t) for tag, t in texts.items()}
        same_text[rnd] = texts["pre_r731"] == texts["current"]
        if not same_text[rnd]:
            text_diff[rnd] = results_diff(texts["pre_r731"], texts["current"])
    w("KU-RO / KI-RO ROUNDS on baseline | current before | current after:")
    r397 = runs["r397"]
    w("  R397 closure rate: " + " | ".join(f"{v['closure'][0]}% ({v['closure'][1]}/{v['closure'][2]})"
                                          for v in r397.values()))
    r459 = runs["r459"]
    w("  R459 closing sections: " + " | ".join(f"{v['closing_sections'][0]}/{v['closing_sections'][1]} = "
                                               f"{v['closing_sections'][2]}%" for v in r459.values()))
    w("  R459 HT127b (sum, KU-RO, residual, status): " + " | ".join(" ".join(v["HT127b"]) for v in r459.values()))
    r533 = runs["r533"]
    w("  R533 KI-RO vs KU-RO medians and p: " + " | ".join(
        f"{v['kiro_median'][1]} vs {v['kuro_median'][1]}, p {v['kiro_vs_kuro'][1]}" for v in r533.values())
      + "; mass ratio " + " | ".join(v["mass_ratio"][0] for v in r533.values()))
    r558 = runs["r558"]
    w("  R558 HT34 KI-RO: " + " | ".join(v["HT34_kiro"][0] for v in r558.values())
      + "; verdict (e) unchanged: " + str(len({v["verdict_e"][0] for v in r558.values()}) == 1))
    w("  results file identical on the layer before R731 and the new layer: "
      + ", ".join(f"{k.upper()} {'yes' if v else 'NO'}" for k, v in same_text.items()))
    for rnd, d in text_diff.items():
        w(f"    {rnd.upper()}: {d['removed']} lines removed and {d['added']} added, in {len(d['blocks'])} places "
          "(aligned by difflib; before -> after):")
        for blk in d["blocks"]:
            if len(blk["before"]) == len(blk["after"]):
                for x, y in zip(blk["before"], blk["after"]):
                    w(f"      '{x}' -> '{y}'")
            else:
                for x in blk["before"]:
                    w(f"      removed: '{x}'")
                for y in blk["after"]:
                    w(f"      added: '{y}'")
    w()
    # --- R711-R714 before and after
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
    assert r711["input_hashes"]["current"] == r712["input_hashes"]["current"] == sha(CURRENT), "R711/R712 not regenerated"
    lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
    lab_moved = sorted(k for k, v in lab_now.items() if prev["r711"]["labels_current"].get(k) != v)
    w(f"R711     verdict {prev['r711']['verdict']} -> {r711['verdict']}; rounds whose current-corpus labels move: "
      f"{lab_moved or 'none'}")
    num_moved = {}
    for r in r711["rows"]:
        old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(r["round"], [])}
        new = {p: b for p, _, b in r["moved_p_or_power"]}
        d = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
        if d or prev["r711"]["n_moved"].get(r["round"]) != r["n_moved"]:
            num_moved[r["round"]] = {"n_moved": [prev["r711"]["n_moved"].get(r["round"]), r["n_moved"]], "values": d}
    w(f"         current-corpus p-values and powers that move (seed 0): {sorted(num_moved) or 'none'}")
    w("           ('= baseline': R711 lists no value there, because the current-corpus value equals the baseline's; at "
      "most four per round, the report has all)")
    for rnd, m in num_moved.items():
        vals = list(m["values"].items())
        for p, (a, b) in vals[:4]:
            w(f"           {rnd} {p}: {'= baseline' if a is None else f'{a:.4g}'} -> "
              f"{'= baseline' if b is None else f'{b:.4g}'}")
        if len(vals) > 4:
            w(f"           {rnd}: {len(vals) - 4} more of {len(vals)}")
    lex_old, lex_new = prev["r711"]["lexicons_r705"], next(r.get("lexicons") for r in r711["rows"] if r["round"] == "r705")
    w(f"         R705 Linear A lexicon on the current corpus: {lex_old['current']['LA_types']} types / "
      f"{lex_old['current']['LA_tokens']} tokens -> {lex_new['current']['LA_types']} / {lex_new['current']['LA_tokens']}")
    diag_old, diag_new = prev["r711"]["post_hoc_r703"], r711["post_hoc_r703"]
    w(f"         R703 post-hoc diagnostic: labels equal the baseline's {diag_old['labels_equal']} -> "
      f"{diag_new['labels_equal']}; L4 pairs unchanged: {diag_old['pk_pairs'] == diag_new['pk_pairs']}")
    pk_moved = [[o, n] for o, n in zip(diag_old["pk_pairs"], diag_new["pk_pairs"]) if o != n]
    if len(diag_old["pk_pairs"]) != len(diag_new["pk_pairs"]):
        pk_moved.append([diag_old["pk_pairs"], diag_new["pk_pairs"]])
    for o, n in pk_moved:
        w(f"           L4 pair {o.get('PKZa11')} ~ {o.get('PKZa12')}: as the layer writes them, PK Za 11 "
          f"{o.get('current_PKZa11')} -> {n.get('current_PKZa11')}, PK Za 12 {o.get('current_PKZa12')} -> "
          f"{n.get('current_PKZa12')} (None: no token with those legible signs)")
    moved = {}
    for row in r712["rows"]:
        old = prev["r712"]["claims"].get(row["id"], {})
        if old.get("status") != row["status"] or old.get("current") != row["current"]:
            moved[row["id"]] = {"status": [old.get("status"), row["status"]], "current": [old.get("current"),
                                                                                           row["current"]]}
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {len(moved)}")
    for cid, m in moved.items():
        w(f"  {cid}: {m['status'][0]} -> {m['status'][1]}; {m['current'][0]} -> {m['current'][1]}")
    ph_moved = sorted(k for k, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(k) != v)
    w(f"         post-hoc diagnostics that move: {ph_moved or 'none'}")
    x_moved = {k: [prev["r713"][k], v] for k, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][k] != v}
    w(f"R713     re-runs that move: {sorted(x_moved) or 'none'}")
    for k, (a, b) in x_moved.items():
        w(f"  {k}: {a} -> {b}")
    cur714 = {}
    with (ROOT / "reports" / "r714" / "current_results.tsv").open(encoding="utf-8", newline="") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            row = dict(zip(head, line.rstrip("\n").split("\t")))
            cur714[row["round"]] = row["corrected_by_r712_r713"]
    col_moved = sorted(r for r in set(cur714) | set(prev["r714"]["corrected_by_r712_r713"])
                       if cur714.get(r) != prev["r714"]["corrected_by_r712_r713"].get(r))
    w(f"R714     important results that hold {prev['r714']['important_results_that_hold']} -> "
      f"{r714['important_results_that_hold']}; downgraded {prev['r714']['downgraded']} -> {r714['downgraded']}; "
      f"corrections column moves in: {col_moved or 'none'} (refreshed by {r714.get('corrections_refreshed_by')})")
    w()
    # --- where the moves come from (post hoc)
    tests = {"r710_step_h": RUNS / "linear_a_current_r710_step_h.json",
             "wide_line_off": RUNS / "linear_a_current_wide_line_off.json"}
    tests["wide_line_off"].write_text(wide_line_off(after, log_after.held), encoding="utf-8", newline="\n")
    refs = (r731.REF_EDGE, r731.REF_SPACE)
    tests["r710_step_h"].write_text(r710_step_h(tests["wide_line_off"].read_text(encoding="utf-8"), log_after.rows,
                                                {rid: rec.get("words") or [] for rid, rec in after.items()},
                                                r710.mark_damage, refs), encoding="utf-8", newline="\n")
    n_forms = sum(1 for r in log_after.rows if r[1] == "H" and r[6] in refs)
    layers = {"pre_r731": pre, **tests, "current": CURRENT}
    w("SOURCES  (post hoc): where the moves come from. Each moved value on four layers: the layer before R731 | steps T")
    w(f"         and G3 with R710's step H ({sha(tests['r710_step_h'])[:16]}...) | the same with R731's {n_forms} "
      f"restoration forms, which is the new")
    w(f"         layer with the {len(log_after.held)} marks the wide line withholds put back "
      f"({sha(tests['wide_line_off'])[:16]}...) | the new layer. After '->', the")
    w("         steps at which the value moves: T/G3, edge brackets (decision 1), wide line (decision 2). Step T changes only")
    w("         translatedWords, which none of these scripts reads, so a T/G3 move is G3's")
    r699 = {tag: r699_run(path, tag) for tag, path in layers.items()}
    w("  R699 label; entry-initial elements, Knossos and mainland shares, difference, p: " + " | ".join(
        f"{v['label']}; {v['elements']}, {v['share_kn']:.3f}, {v['share_mainland']:.3f}, {v['difference']:.3f}, "
        f"{v['p']:.3f}" for v in r699.values()) + " -> " + steps_of_move(*r699.values()))
    src712 = {tag: r712_sources_run(path, tag) for tag, path in tests.items()}
    by_claim = {}
    for cid, m in moved.items():
        vals = [m["current"][0] or {}, *(src712[t]["claims"][cid] or {} for t in tests), m["current"][1] or {}]
        by_claim[cid] = {k: {"values": [x.get(k) for x in vals], "steps": steps_of_move(*(x.get(k) for x in vals))}
                         for k in sorted(set(vals[0]) | set(vals[-1])) if vals[0].get(k) != vals[-1].get(k)}
        for k, v in by_claim[cid].items():
            w(f"  R712 {cid} {k}: " + " | ".join(_v(x) for x in v["values"]) + f" -> {v['steps']}")
    d1 = [prev["r712"]["post_hoc"]["D1_coverage_actual_denominators"], *(src712[t]["D1"] for t in tests),
          r712["post_hoc"]["D1_coverage_actual_denominators"]]
    for key in ("types", "tokens"):
        xs = [d[key] for d in d1]
        w(f"  R712 D1 {key}, read / function / opaque of all: " + " | ".join(
            f"{x['read']} / {x['function']} / {x['opaque']} of {x['total']}" for x in xs) + " -> "
          + field_steps(("read", "function", "opaque", "total"), *xs))
    d5 = [prev["r712"]["post_hoc"]["D5_lexical_universe"]["current"], *(src712[t]["D5"] for t in tests),
          r712["post_hoc"]["D5_lexical_universe"]["current"]]
    w("  R712 D5 lexical tokens / types / damaged tokens dropped: " + " | ".join(
        f"{x['lexical_tokens']} / {x['types']} / {x['damaged_lexical_dropped']}" for x in d5) + " -> "
      + field_steps(("lexical_tokens", "types", "damaged_lexical_dropped"), *d5))
    x2 = [prev["r713"]["X2_current"], *(r476_x2(sandbox_run(Path(R713_CURRENT[0]).name, path, t))
                                        for t, path in tests.items()), r713["X2"]["current"]]
    for k in R476_X2:
        if x2[0][k] != x2[-1][k]:
            w(f"  R713 X2 {k}: " + " | ".join(_v(x[k]) for x in x2) + " -> " + steps_of_move(*(x[k] for x in x2)))
    ku_test = {t: {rnd: sandbox_run(script, path, t) for rnd, script in SCRIPTS.items()} for t, path in tests.items()}
    ku = {rnd: {t: shared_lines(ku_texts[rnd]["pre_r731"], ku_texts[rnd]["current"], ku_test[t][rnd]) for t in tests}
          for rnd in SCRIPTS if not same_text[rnd]}
    w("  KU-RO lines found in only one of the two layers' results files, and how many of them each test layer's file has")
    w("        beyond the other layer's count (T/G3 with R710's step H, then with R731's edge brackets):")
    for r, v in ku.items():
        a, b = v["r710_step_h"], v["wide_line_off"]
        w(f"        {r.upper()}: {a['only_before']} only before R731, {a['only_before_on_test']} and "
          f"{b['only_before_on_test']} of them on the test layers; {a['only_after']} only on the new layer, "
          f"{a['only_after_on_test']} and {b['only_after_on_test']}")
    excl = []
    for t in (ku_texts["r558"]["pre_r731"], ku_test["r710_step_h"]["r558"], ku_test["wide_line_off"]["r558"],
              ku_texts["r558"]["current"]):
        m = re.search(R558_EXCLUSIONS, t)
        excl.append(dict(zip(R558_FIELDS, (int(n) for n in re.findall(r"=(\d+)", m.group(1))))) if m else None)
    w("  R558 token exclusions (" + ", ".join(R558_FIELDS) + "): " + " | ".join(
        ", ".join(str(x[f]) for f in R558_FIELDS) if x else "?" for x in excl) + " -> "
      + (field_steps(R558_FIELDS, *excl) if all(excl) else "?"))
    w()
    # --- R727 on the new layer
    r727_old = json.loads(R727_REPORT.read_text(encoding="utf-8"))
    r727_r730 = json.loads(R730_R727.read_text(encoding="utf-8"))
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": r727_compare(r727_old, rep), "vs_r730_rerun": r727_compare(r727_r730, rep)}
        before_pairs, after_pairs = r727_repo_pairs(pre), r727_repo_pairs(CURRENT)
        cmp727["repo_pairs_vs_r730_layer"] = {"lost": ["-".join(p) for p in sorted(before_pairs - after_pairs)],
                                              "gained": ["-".join(p) for p in sorted(after_pairs - before_pairs)]}
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        cmp727 = prev_out.get("r727")
        w("R727     local inputs absent: the committed comparison is carried forward")
    if cmp727:
        for name, label in (("vs_registered", "R727's registered report (layer before F)"),
                            ("vs_r730_rerun", "R730's re-run (layer before R731)")):
            c = cmp727[name]
            w(f"R727     against {label}: verdict A {c['verdict_A'][0]} -> {c['verdict_A'][1]}; verdict B "
              f"{c['verdict_B'][0]} -> {c['verdict_B'][1]}; qualifiers {c['qualifiers'][0]} -> {c['qualifiers'][1]}")
            w(f"         Linear A reading: {c['census_linear_a'][0]} -> {c['census_linear_a'][1]}; repository "
              f"benchmark pairs (the corpus's attested sign pairs on the 21-sign grid) {c['repo_LA_pairs'][0]} -> "
              f"{c['repo_LA_pairs'][1]}")
            w(f"         arms that do not read the Linear A corpus reproduce exactly: {c['linear_a_free_arms_reproduce']} "
              f"(A_LB_to_LA_repo reads it through that benchmark)")
            w(f"         rates that move: {c['rates_moved'] or 'none'}")
            for k, v in list(c["arms_moved"].items()) + list(c["stage_c_moved"].items()):
                a, b = v["before"], v["after"]
                w(f"         {k}: fire {a['fire_present']:.3f} / {a['fire_21']:.3f} -> {b['fire_present']:.3f} / "
                  f"{b['fire_21']:.3f}; z_deg >= 2 {a['deg_fire']:.3f} -> {b['deg_fire']:.3f}")
        rp = cmp727.get("repo_pairs_vs_r730_layer")
        if rp:
            w(f"R727     repository benchmark pairs against R730's layer: lost {', '.join(rp['lost']) or 'none'}; gained "
              f"{', '.join(rp['gained']) or 'none'} (TI-E was attested only in PE Ws's GRA-TI-E, now GRA+TI+E)"
              if rp["lost"] == ["TI-E"] and not rp["gained"] else
              f"R727     repository benchmark pairs against R730's layer: lost {', '.join(rp['lost']) or 'none'}; gained "
              f"{', '.join(rp['gained']) or 'none'}")
    w()
    # --- the sign reader's rescoring
    resc = rescore_all({"baseline": BASELINE, "pre_r731": pre, "current": CURRENT})
    if resc is None:
        resc = prev_out.get("rescore")
        w("RESCORE  the stored readings are not on this machine: the committed values are carried forward")
    if resc:
        w(f"RESCORE  held-out documents whose gold moves with R731: {sorted(resc['gold_changed']) or 'none'}")
        for d, (g0, g1) in resc["gold_changed"].items():
            w(f"  {d}: gold signs {len(g0[0])} -> {len(g1[0])}, numerals {len(g0[1])} -> {len(g1[1])}, words "
              f"{len(g0[2])} -> {len(g1[2])} (words lost: {', '.join(sorted(set(g0[2]) - set(g1[2]))) or 'none'})")
        for tag in TAGS:
            for kind in ("photo", "drawing"):
                vals = [resc["readers"][tag][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r731",
                                                                                           "current")]
                words = " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"], v["gold_words"]) for v in vals)
                nums = " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"], v["gold_nums"]) for v in vals)
                signs = " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"]) for v in vals)
                w(f"  {tag:<6} {kind:<7} words {words}")
                w(f"                 numerals {nums}; signs {signs}")
        if resc.get("default_reader"):
            for kind in ("photo", "drawing"):
                vals = [resc["default_reader"][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r731",
                                                                                            "current")]
                w(f"  default {kind:<7} words " + " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"],
                                                                               v["gold_words"]) for v in vals))
                w("                 numerals " + " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"],
                                                                             v["gold_nums"]) for v in vals)
                  + "; signs " + " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"])
                                            for v in vals))
        w("  (detected+lm+wb, baseline | current before | current after; tools/signreader/README.md quotes these cells)")
    w()
    cons = consumers()
    w(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): {len(cons['found'])}; "
      f"unclassified: {cons['unclassified'] or 'none'}")
    for f in cons["found"]:
        w(f"  {f}: {CONSUMERS.get(f, 'UNCLASSIFIED')}")
    twr = translated_words_readers(r710.r709)
    w()
    w(f"TRANSLATEDWORDS scripts run on the current corpus: {twr['n_scripts']} distinct ("
      + ", ".join(f"{k} {v}" for k, v in twr["lists"].items()) + "); missing: " + (", ".join(twr["missing"]) or "none"))
    w(f"         those that name translatedWords, themselves or in a local module they name: "
      f"{twr['read_translatedWords'] or 'none'}")
    result = {"round": "r731", "post_hoc": True, "adopted": "r731_open_leads_errata",
              "changed_records": inv["changed_records"], "changed_by_step": dict(sorted(by_source.items())),
              "annotated_records": inv["annotated_records"], "invariants": inv,
              "layer_sha256": {"pre_r731": PRE_R731_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r731": PRE_R731_LOG_SHA},
              "corrections_T": manifest["corrections"].get("T"), "corrections_G3": manifest["corrections"].get("G3"),
              "corrections_H": manifest["corrections"].get("H"), "corrections_H_before": h_before,
              "withheld_h_marks": len(log_after.held),
              "open_variant_records": open_recs, "resolved_variant_records": res_recs, "word_census": wc,
              "r717_ty2": ty2,
              "kuro_kiro_runs": runs, "kuro_kiro_results_identical_pre_vs_current": same_text,
              "kuro_kiro_results_diff": text_diff,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r705_lexicon_current": [lex_old["current"], lex_new["current"]],
                       "r703_diagnostic_labels_equal": [diag_old["labels_equal"], diag_new["labels_equal"]],
                       "r703_diagnostic_pk_pairs_moved": pk_moved},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": moved,
                       "post_hoc_moved": ph_moved},
              "r713": {"moved": x_moved},
              "r714": {"important_results_that_hold": [prev["r714"]["important_results_that_hold"],
                                                       r714["important_results_that_hold"]],
                       "downgraded": [prev["r714"]["downgraded"], r714["downgraded"]], "column_moved": col_moved},
              "sources_of_moves": {"path": list(PATH), "steps": list(STEPS),
                                   "layers_sha256": {k: sha(v) for k, v in tests.items()},
                                   "marks_put_back": len(log_after.held), "restoration_forms": n_forms,
                                   "r699": r699, "r712_claims": by_claim, "r712_D1": d1, "r712_D5": d5,
                                   "r713_X2": x2, "kuro_lines": ku, "r558_exclusions": excl},
              "r727": cmp727, "rescore": resc, "consumers": cons, "translated_words_readers": twr,
              "input_hashes": {"before_r731.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r731_module": text_sha(ROOT / "analysis" / "r731_open_leads_errata.py")}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--r727":
        _r727_cli(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 2 and sys.argv[1] == "--snapshot-before":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        BEFORE.write_text(json.dumps(snapshot_before(sys.argv[2]), ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8", newline="\n")
        print(f"{BEFORE.relative_to(ROOT).as_posix()} written from the reports committed at {sys.argv[2]}")
    else:
        main()
