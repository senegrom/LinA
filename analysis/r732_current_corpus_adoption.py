"""
R732 -- R731'S OPEN LEADS AND THE TWO CENSUSES, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
==============================================================================================

Why. analysis/r732_fields_round_errata.py records how the current corpus treats the leads R731 left open and what the
two censuses R731 did not do found, with the user's decisions of 2026-10-21: step G4 corrects 87 records (readings both
editions print, the sheep and goat logograms, lost signs, word divisions, line breaks, erasures, glyph-string errors, RA
and TE for A802 and A800, the lost-sign rule, Younger-only records, TY 2's structure, text that is not Linear A), and
R732's step H adds edge marks on lost-sign tokens (R732-04); annotations record 33 open variants, two R654 variants step
G4 settles, a note on KH 7a's R730 variant and nine flags. R710's build gains step G4, R732's step H and R732's annotation
pass behind build(with_r732), and the current corpus (data/corpus_current/linear_a_current.json) is regenerated. The
baseline stays frozen.

What is re-run.
- Everything pinned to the current corpus is regenerated on the new layer:
  - R711, the programme's verdict rounds (its fingerprint includes the layer's text sha);
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections r732).
- The KU-RO and KI-RO rounds R716 ran in R712's sandbox (R397, R459, R533, R558) run on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without R732, rebuilt byte for byte);
  - the new layer.
- The other readers of the current corpus (CONSUMERS: every tracked script in analysis/ and tools/ that names it):
  - R727 is registered on the layer before F, whose hash it pins. It runs again, unchanged, on the new layer, as in
    R728-R731: a fresh interpreter loads its module and points its Linear A input, and that input's pin, at the new
    layer. Its draws stay in the run cache and its report is kept as reports/r732/r727_on_corrected_layer.json. It is
    compared with R727's registered report and with R731's re-run (reports/r731/r727_on_corrected_layer.json); the arms
    that do not read the Linear A corpus must reproduce in both comparisons (A_LB_to_LA_repo reads it through its
    benchmark, the corpus's attested sign pairs, which are compared directly).
  - The sign reader's rescoring (tools/signreader/rescore.py): the stored held-out readings are scored against the
    baseline, the layer before R732 and the new layer.
  - R716, R728, R729, R730 and R731's adoption scripts stop with a message if run again: their layers rebuild byte for
    byte (R710 with with_r728=False, with_r729=False, with_r730=False, with_r731=False and with_r732=False). R729's,
    R730's and R731's errata modules read R710's default build() and must not be re-run after R732: their censuses
    describe their own layers, which their tests rebuild. R717 reads TY 2's transliteratedWords only: its check (84 read,
    82 gone) is repeated on the new layer, where step G4 restructures TY 2.
- The word census: the standard damage filter (R687/R692/R698) and R705's lexicon on the layer before R732 and on the
  new layer, the types each loses and gains, and R727's Linear A word count.
- Where the moves come from (post hoc): one test layer splits R732's change into step G4 and step H's edge marks
  (R732-04): the new layer with the edge marks withheld (each of their 10 tokens as R731's rule leaves it). Along the
  layer before R732, the test layer and the new layer, a value, or an R712 claim's status (R712's evaluate on the test
  layer's values), moves with G4 or with the edge marks. R699 runs on all three layers (R709's single-round runner,
  string-hash seed 0, as in R711); R712's source rounds (R712's runner), R713's R476 run and the four KU-RO rounds run on
  the test layer.
- The decomposition of the verdict-level moves (post hoc; sources_of_moves.decomposition): one test layer per G4 record
  (87), the new layer with that record as it was before R732 (text and annotations, from build(with_r732=False); the
  five G4 records that also carry an R732-04 edge mark lose it in their revert and gain it in their add-one), and for
  each record whose revert alone restores a pre-R732 value its add-one layer (the layer before R732 with only that
  record's R732 form: does it give the new value?). Where no single record restores a value: G4's change groups (each
  group's records reverted together, with add-one layers) and the records that move it reverted together, with their
  add-one layer; where that joint revert restores the value and has at most MINIMAL_MAX records, one layer per record of
  the set with that record left in its R732 form and the others reverted (is it needed?). Decomposed: R712's C22 (R525:
  H2, H4 and the quantities behind them), C16 (R458: time_perm_p), C15 (R559: formula_pct, which moves with the edge
  marks too: one more layer per edge mark, withheld alone; its status moves at the edge marks) and C28 (R564's run),
  each with its status (R712's evaluate), through R712's runner, one source each; R727's repository pairs that the new
  layer loses, with R727's own pair function (no R727 run); R699's label and entry-initial p, by change group first
  (R709's runner, string-hash seed 0, R699_PARALLEL runs at a time; R699's permutations use its own fixed seed) and then
  by record within the groups that move it, with R699's own element sets on every record's revert layer as its
  mechanism and the Linear B names that its moved elements begin. Monte Carlo error: R525's p-values are 20,000-shuffle
  estimates drawn from one random stream (H1, H2, its hoisted control, then H4), so a call within 2 SE of its lines is
  decided by that stream rather than by the records: those calls are listed, and R525's H2 and H4 are estimated again
  on every C22 layer's pools on a fresh stream (FRESH: one fixed seed per test, the same on every layer). R699 draws the
  same permutations on every layer; its calls within 2 SE of its lines are listed. Mechanism screens with the rounds'
  own functions: R525's reading of the records named under C22 and of the records whose revert shifts its stream,
  R458's reading of the record named under C16, and C16 on the new layer with HT 38's sheep logogram written OVIS, the
  name R458's lexicon has for it (one more test layer). The records named are listed with their change groups, edit
  kinds and token changes. Test layers live in LINA_R732_RUNS/decomposition.
This script parses the outputs, reports what moves, and compares R711-R714 with their values before this round
(reports/r732/before_r732.json, taken from the reports committed at 55d2e7a: --snapshot-before 55d2e7a). Where a KU-RO
round's results file differs between the layer before R732 and the new layer, every differing line is recorded,
aligned by difflib. It also lists the scripts run on the current corpus and checks that none of them names
translatedWords, itself or in a local module it names.

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The corrections are R732's, each sourced
to its edition, to Younger's transcription or to the record's own fields, and its writing conventions are the user's.
No reading, value, name or affiliation. Post hoc: nothing in this round was pre-registered.
Usage: r732_current_corpus_adoption.py [--snapshot-before REV]. Sandbox, R699, R727 and decomposition runs are cached
under LINA_R732_RUNS (default data/intake/local/r732_runs, gitignored). R727 needs its local inputs (LINA_DAVIS_TABLES, LINA_LINEARB_JS),
and the rescoring the sign reader's stored readings (LINA_SIGNREADER_WORK; the current default reader's work folder in
LINA_SIGNREADER_DEFAULT, where given). Where a local input is missing, the committed values are carried forward and the
transcript says so. Run every job at the lowest CPU priority.
Since R734 (step G5) the current corpus is no longer the layer this round produced. Both of its layers still rebuild byte
for byte (R710 with with_r734=False, with and without R732), and its committed outputs stand; the round does not run
again, because R711-R713 now describe the later layer. R732's errata module, like R729's to R731's, reads R710's default
build() and must not be re-run after R734.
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
import random
import re
import subprocess
import sys
import textwrap
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r732"
BEFORE = OUT_DIR / "before_r732.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r732_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R731_R727 = ROOT / "reports" / "r731" / "r727_on_corrected_layer.json"
RUNS = Path(os.environ.get("LINA_R732_RUNS", ROOT / "data" / "intake" / "local" / "r732_runs"))
PRE_R732_SHA = "6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e"      # the layer committed at 55d2e7a
PRE_R732_LOG_SHA = "b2087d6399e141974f50b157c722c4a637fecd464ad38cad7a75d1d1076dc165"  # its changelog
POST_R732_SHA = "1300f4e619e7641e101a1ccbb578af4feb2131905d723e78b095a5b9b29b5232"     # R732's layer (committed at 394ce85)
SNAPSHOT_REV = "55d2e7a"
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
    "analysis/r710_current_corpus.py": "the generator (step G4, R732's step H and annotation pass added behind "
                                       "build(with_r732))",
    "analysis/r711_current_corpus_reruns.py": "regenerated",
    "analysis/r712_synopsis_recheck.py": "regenerated",
    "analysis/r713_inventory_corrections.py": "regenerated (reads the corpus through R712's paths)",
    "analysis/r716_current_corpus_r715_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r728=False)",
    "analysis/r717_collation_followup.py": "not re-run: reads TY 2's transliteratedWords only; its check is repeated on "
                                           "the new layer here",
    "analysis/r727_davis_syllabotactic_controls.py": "registered on the layer before F; run again on the new layer (its "
                                                     "report: reports/r732/r727_on_corrected_layer.json)",
    "analysis/r728_current_corpus_pr14_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r729=False)",
    "analysis/r728_pr14_errata.py": "step F's data; its census describes R728's layer, which its test rebuilds with "
                                    "build(with_r729=False)",
    "analysis/r729_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r730=False)",
    "analysis/r729_open_items_errata.py": "step G's data; its census describes R729's layer, which its tests rebuild with "
                                          "build(with_r730=False); its main() reads build(), so it is not re-run after "
                                          "R730",
    "analysis/r730_complex_signs_errata.py": "step G2's data; its census describes R730's layer, which its tests rebuild "
                                             "with build(with_r731=False); its main() reads build(), so it is not re-run "
                                             "after R731",
    "analysis/r730_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r731=False)",
    "analysis/r731_open_leads_errata.py": "steps T and G3's data and R731's step H rule; its census describes R731's "
                                          "layer, which its tests rebuild with build(with_r732=False); its main() reads "
                                          "build(), so it is not re-run after R732",
    "analysis/r731_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r732=False)",
    "analysis/r732_fields_round_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r732_current_corpus_adoption.py": "this round",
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
# R699 (the round whose current-corpus label R731 moved) and the runner R711 runs it with
R699 = "analysis/r699_formant_geography.py"
R709 = "analysis/r709_plate_collation_errata.py"
R699_KEYS = ("elements", "share_kn", "share_mainland", "difference", "p")
# where the moves come from (post hoc): the layers in order, and the step between each and the next
PATH = ("pre_r732", "edge_marks_off", "current")
STEPS = ("G4", "edge marks")
OTHER_READERS = ("analysis/r717_collation_followup.py", "analysis/r727_davis_syllabotactic_controls.py",
                 "tools/signreader/rescore.py")
# the decomposition of G4's verdict-level moves (post hoc): its test layers, and what is decomposed
DECOMP = RUNS / "decomposition"
# R712's claims whose status or run moves, and the values decomposed: the verdict-level ones and the deterministic
# quantities behind them (R525 draws every null from one random stream, so its p-values also shift when an earlier
# test's tablets change: they are reported, not decomposed)
DECOMP_KEYS = {"C22": ("H2", "H4", "status", "H2_n", "H2_G", "H2_perfect", "H4_n", "H4_G", "H4_perfect"),
               "C16": ("time_perm_p", "status", "time_chi2"),
               "C15": ("formula_pct", "status", "open_residue", "content_tokens"), "C28": ("run",)}
# R559's share is 100 minus the open residue outside the name slot as a percentage of all content tokens, printed to
# one decimal: the counts behind it, from its section 7 (THE COMPOSITION CEILING)
R559 = "r559_formulaicity_index"
R559_COUNTS = {"content_tokens": r"Decomposition of EVERYTHING WRITTEN \(all (\d+) content tokens",
               "residue_other": r"open residue, READ/FUNCTION-other\s+(\d+)",
               "residue_opaque": r"open residue, OPAQUE\s+<< the open-and-opaque core\s+(\d+)"}
R525 = "r525_entry_ordering_conventions"
R525_HEADS = {"H2": "tablets with >=2 literal-commodity entries", "H4": "tablets with BOTH a VIR and a consumable entry"}
R525_FIELDS = {"G": r"observed mean G\s*= ([\d.]+)", "null": r"shuffled null mean = ([\d.]+)",
               "p": r"one-sided p \(G>=obs\) = ([\d.]+)", "effect": r"effect size \(obs-null\) = ([-+\d.]+)",
               "perfect": r"PERFECTLY \w+ \(G=1\.0\): (\d+)/"}     # R525's H2 (LITERAL) and H4 blocks
R699_PARALLEL = 4
MINIMAL_MAX = 12                   # a larger joint revert is reported as a whole (as CHANGES names at most 12 movers)
R699_LINES = (0.01, 0.20)          # R699's rule: SUPPORTED needs p < 0.01; NO_GEOGRAPHIC_GRADIENT p >= 0.20
R525_NPERM = 20000                 # R525's main(): every perm_pvalue_mean call (H1, H2, its hoisted control, H4)
# post hoc: R525's H2 and H4 estimated again on every C22 layer's pools with its own perm_pvalue_mean, on a fresh stream
# (one fixed seed per test, the same on every layer, so that an estimate does not depend on the tablets of R525's
# earlier tests), cached under LINA_R732_RUNS by test and pool
FRESH = {"nperm": 100000, "seeds": {"H2": 7320002, "H4": 7320004}}
R525_FRESH_CACHE = RUNS / "r525_fresh_stream.json"
R458 = "r458_diachronic_axis"
# post hoc: C16 on the new layer with HT 38's sheep logogram (R732-02: CAP -> QI) written as R458's lexicon names it
OVIS_PROBE = ("HT38", "QI", "OVIS")
# how the transcript names the steps along PATH
STEP_NAMES = {"G4": "step G4", "edge marks": "R732-04's edge marks", "G4 + edge marks": "step G4 and R732-04's edge marks"}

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
    """R711-R714's values and the layer's manifest as committed at `rev` (R731's before_r731.json recipe)."""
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
                  "R732 regenerated them)"}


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

def edge_marks_off(after: dict, rows: list, edge_ref: str, only: tuple | None = None) -> str:
    """The test layer's text: the new layer with each edge mark R732's step H writes (its change-log rows whose source
    is `edge_ref`) put back to the token as R731's rule leaves it, so that only those tokens differ; step G4 and the
    annotations stay R732's. With `only` (record, token index), that edge mark alone."""
    test = json.loads(layer_text(after))
    for rid, cls, _, locus, tok, form, ref in rows:
        if cls != "H" or ref != edge_ref:
            continue
        i = int(locus.split()[1])
        if only is not None and (rid, i) != tuple(only):
            continue
        if test[rid]["transliteratedWords"][i] != form:
            raise AssertionError(f"{rid} token {i} is not {form!r}")
        test[rid]["transliteratedWords"][i] = tok
    return layer_text(test)


def _r699_out(corpus: Path, tag: str) -> Path:
    key = hashlib.sha256(f"{sha(ROOT / R699)}|{sha(ROOT / R709)}|{sha(corpus)}".encode()).hexdigest()[:16]
    return RUNS / f"r699_{tag}_{key}.json"


def _r699_cmd(corpus: Path, tag: str) -> list:
    return [sys.executable, "-X", "utf8", str(ROOT / R709), "--single", "r699", f"{tag}0", str(corpus),
            str(_r699_out(corpus, tag))]


def r699_run(corpus: Path, tag: str) -> dict:
    """R699's label and entry-initial comparison on `corpus`: R709's single-round runner under string-hash seed 0, as
    R711 runs it (cached by the two scripts and the corpus hash)."""
    out = _r699_out(corpus, tag)
    if not out.exists():
        env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
        proc = subprocess.run(_r699_cmd(corpus, tag), cwd=ROOT, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(f"R699 on {corpus.name}: {proc.stderr[-2000:]}")
    res = json.loads(out.read_text(encoding="utf-8"))
    ei = res["result"]["results"]["entry_initial"]
    return {"label": res["labels"]["verdict"], **{k: ei[k] for k in R699_KEYS}}


def r712_sources_run(corpus: Path, tag: str) -> dict:
    """R712's source rounds on `corpus`, with R712's runner (its sandbox, string-hash seed and parallel jobs; no source
    reads another's output, as R712's report records), cached under LINA_R732_RUNS: each claim's values as R712 reads
    them, and R712's post-hoc D1 (coverage over the actual lexical universe) and D5 (that universe). A source may fail
    here only if its run on the new layer fails in R712's report too (R732: r564, whose *309 tails G4 separates); its
    claims then have no values, as in R712."""
    m = _load("r712_for_r732_sources", "analysis/r712_synopsis_recheck.py")
    rep = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    if any(v["reads_source_rounds"] for v in rep["runs"].values()):
        raise AssertionError("an R712 source reads another source's output")
    m.RUNS_DIR = RUNS / "r712_sources"
    got = {s: r for (s, _), r in m.run_batch([(s, tag, corpus, {}) for s in rep["sources"]]).items()}
    errors = {s: r["error"][-300:] for s, r in got.items() if r.get("error")}
    failing_now = {row["source"] for row in rep["rows"] if row["current"] is None and row["run_errors"]}
    if set(errors) - failing_now:
        raise RuntimeError(f"R712's sources on {corpus.name}: {errors}")
    diag = m.post_hoc({s: {"current_dir": r["dir"]} for s, r in got.items()})
    return {"claims": {c["id"]: None if c["source"] in errors else m.values(c, m.results_text(got[c["source"]],
                                                                                               c["source"]))
                       for c in m.CLAIMS},
            "failed": sorted(errors),
            "D1": diag["D1_coverage_actual_denominators"], "D5": diag["D5_lexical_universe"]["current"]}


def r476_x2(text: str) -> dict:
    """R713's X2 values (R476's genre map), read as R713 reads them."""
    out = {}
    for k, pat in R476_X2.items():
        m = re.search(pat, text, re.M)
        out[k] = None if not m else m.group(1) if k == "zakros" else float(m.group(1))
    return out


def steps_of_move(*values) -> str:
    """The steps at which a value moves along PATH (the layer before R732, the test layer, the new layer), joined with
    ' + '; 'unchanged' where it moves at none."""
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


# ---------------------------------------------------------------------------- the decomposition (post hoc)

def safe_tag(name: str) -> str:
    """A record id or change group as part of a file name (R712's and R709's runners name folders and modules by
    tag)."""
    return re.sub(r"[^A-Za-z0-9]", "_", name)


def swapped(base: dict, donor: dict, rids) -> str:
    """The text of `base` with the records `rids` as `donor` has them (text and annotations), as R710 writes a layer."""
    lay = dict(base)
    for rid in rids:
        lay[rid] = donor[rid]
    return layer_text(lay)


def test_layer(tag: str, text: str) -> Path:
    """A test layer's file under DECOMP (rewritten only when its text differs)."""
    path = DECOMP / f"{tag}.json"
    data = text.encode("utf-8")
    if not (path.exists() and path.read_bytes() == data):
        path.write_bytes(data)
    return path


def change_groups(r732) -> dict:
    """R732's change groups in step G4, each with the records whose TEXT entry names it."""
    out = collections.defaultdict(list)
    for rid, t in r732.TEXT.items():
        for g in t["changes"]:
            out[g].append(rid)
    return {g: sorted(v) for g, v in sorted(out.items())}


def change_of(rid: str, before: dict, after: dict, r732) -> dict:
    """What step G4 does to a record: its change groups, its edits' kinds (in order), the glyph strings it edits and
    its token list before and after R732 where they differ (difflib's blocks; a line break written '/', an empty side
    '(none)')."""
    a, b = before[rid].get("transliteratedWords") or [], after[rid].get("transliteratedWords") or []
    blocks = [[" ".join(a[i1:i2]), " ".join(b[j1:j2])] for op, i1, i2, j1, j2 in
              difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
    t = r732.TEXT[rid]
    return {"groups": t["changes"], "kinds": list(dict.fromkeys(e[0] for e in t["edits"])),
            "strings": sorted(t.get("strings") or {}),
            "tokens": [[x.replace("\n", "/") or "(none)", y.replace("\n", "/") or "(none)"] for x, y in blocks]}


def r525_quantities(text: str | None) -> dict:
    """R525's H2 (the LITERAL measurement, its primary) and H4 quantities as its results file prints them: tablets,
    observed and null G, p, effect and perfectly grouped tablets."""
    out = {}
    for h, head in R525_HEADS.items():
        m = re.search(re.escape(head) + r" : (\d+)\n((?:[^\n]+\n)*)", text or "")
        out[f"{h}_n"] = int(m.group(1)) if m else None
        for k, pat in R525_FIELDS.items():
            mm = re.search(pat, m.group(2)) if m else None
            out[f"{h}_{k}"] = None if not mm else int(mm.group(1)) if k == "perfect" else float(mm.group(1))
    return out


def r559_quantities(text: str | None) -> dict:
    """The counts behind R559's share: all content tokens, the open residue outside the name slot (READ/FUNCTION-other
    plus OPAQUE) and the unrounded share 100 * (1 - residue / tokens)."""
    got = {k: re.search(p, text or "") for k, p in R559_COUNTS.items()}
    if not all(got.values()):
        return {"content_tokens": None, "open_residue": None, "share_exact": None}
    n, res = int(got["content_tokens"].group(1)), int(got["residue_other"].group(1)) + int(got["residue_opaque"].group(1))
    return {"content_tokens": n, "open_residue": res, "share_exact": round(100.0 * (1 - res / n), 4)}


def claim_state(m, claim: dict, row: dict, text: str | None) -> dict:
    """An R712 claim on one layer: whether its source runs, its values and its status (R712's evaluate against the
    committed and baseline values of R712's report row), and for R525 and R559 the quantities behind their values."""
    vals = None if text is None else m.values(claim, text)
    status = m.evaluate(claim, row["committed"], row["baseline_rerun"], vals,
                        [] if text is not None else ["the run fails"])["status"]
    out = {"run": "fails" if text is None else "runs", "status": status, **(vals or {})}
    if claim["source"] == R525:
        out.update(r525_quantities(text))
    if claim["source"] == R559:
        out.update(r559_quantities(text))
    return out


def r712_measure(m, claim: dict, row: dict):
    """The claim's state on test layers {tag: path}: R712's runner, one job per layer for the claim's source."""
    def measure(layers: dict) -> dict:
        got = m.run_batch([(claim["source"], tag, path, {}) for tag, path in layers.items()])
        return {tag: claim_state(m, claim, row, None if r.get("error") else m.results_text(r, claim["source"]))
                for (_, tag), r in got.items()}
    return measure


def r727_measure():
    """R727's repository benchmark (the attested sign pairs on its 21-sign grid, as 'A-B') on test layers, with R727's
    own document reader and pair function (R727: la_repo = pairs_of(la21)); no R727 run."""
    m = _load("r727_decomposition_for_r732", "analysis/r727_davis_syllabotactic_controls.py")
    inv = {v: k for k, v in m.IDX21.items()}

    def measure(layers: dict) -> dict:
        out = {}
        for tag, path in layers.items():
            m.LA_CURRENT = path
            docs, _ = m.la_documents()
            out[tag] = sorted(f"{inv[a]}-{inv[b]}" for a, b in m.pairs_of([m.indexed(w, m.IDX21) for w in docs]))
        return out
    return measure


def r699_runs(layers: dict) -> dict:
    """r699_run on test layers {tag: path}, R699_PARALLEL at a time (each a fresh interpreter under string-hash seed
    0, as R711 runs it; the children inherit this process's priority class). Layers with the same text run once, under
    the first one's tag."""
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
    first = {}
    for tag, path in layers.items():
        first.setdefault(sha(path), (tag, path))
    pending = [(t, p) for t, p in first.values() if not _r699_out(p, t).exists()]
    running = []
    while pending or running:
        while pending and len(running) < R699_PARALLEL:
            tag, path = pending.pop(0)
            running.append(subprocess.Popen(_r699_cmd(path, tag), cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL))
        time.sleep(2)
        running = [p for p in running if p.poll() is None]
    # a job that failed is re-run here by r699_run, which reports its error
    return {tag: r699_run(first[sha(path)][1], first[sha(path)][0]) for tag, path in layers.items()}


def r699_inputs(m699, corpus: Path) -> dict:
    """R699's three element sets on `corpus` (entry-word initial and final two-sign elements, non-entry initial ones),
    with R699's own loader and element function. R699's result is a function of these sets: its permutations shuffle
    the Linear B names under fixed seeds."""
    m699.r692.CORPUS = corpus
    recs = m699.r692.load_la_layout()
    entry = {t for r in recs for t in r["entries"]}
    non = {t for r in recs for t in r["non_entries"]} - entry
    return {"entry_initial": m699.elements(entry), "entry_final": m699.elements(entry, final=True),
            "non_entry_initial": m699.elements(non)}


def r699_lb_initials(m699) -> dict:
    """The initial two-sign elements of R699's Linear B name sets, as its main() partitions them (names in the lexicon
    with site data; KN-only and mainland-only, names attested at both dropped): {set: {element: [names]}}."""
    lb_lex, lb_names_all = m699.r692.load_lb()
    sites = m699.name_sites()
    names = sorted(n for n in lb_names_all if n in lb_lex and n in sites)
    sets = {"kn_only": [n for n in names if "KN" in sites[n] and not (sites[n] & m699.MAINLAND)],
            "mainland_only": [n for n in names if (sites[n] & m699.MAINLAND) and "KN" not in sites[n]]}
    out = {k: collections.defaultdict(list) for k in sets}
    for k, ns in sets.items():
        for n in ns:
            s = m699.r692.signs_of(n)
            if len(s) >= 3:
                out[k]["-".join(s[:2])].append(n)
    return {k: dict(v) for k, v in out.items()}


# ---------------------------------------------------------------------------- mechanism screens, Monte Carlo error

def mc_se(p: float, nperm: int) -> float:
    """A permutation p's Monte Carlo standard error at nperm draws."""
    return (p * (1 - p) / nperm) ** 0.5


def _wrap(text: str, indent: str = "    ", more: str = "      ") -> list:
    """The text in lines of at most 118 characters; the mark '[on the line]' is never broken."""
    mark = "[on the line]"
    lines = textwrap.wrap(text.replace(mark, mark.replace(" ", "\0")), width=118, initial_indent=indent,
                          subsequent_indent=more, break_long_words=False, break_on_hyphens=False)
    return [x.replace("\0", " ") for x in lines]


def r525_label(n: int, p: float, effect: float) -> str:
    """R525's verdict rule for its grouping tests (write_report's verdict_quant; n = the test's tablets)."""
    if n < 8:
        return "UNDETERMINED"
    if p < 0.01 and effect >= 0.10:
        return "SUPPORTED"
    if p >= 0.05 or abs(effect) < 0.05:
        return "REJECTED"
    return "UNDETERMINED"


def r525_calls(n: int, p: float, effect: float, nperm: int) -> list:
    """The labels R525's rule gives at p - 2 SE, p and p + 2 SE: one label, the call is decided; two, it is on the
    line."""
    se = mc_se(p, nperm)
    return sorted({r525_label(n, x, effect) for x in (p - 2 * se, p, p + 2 * se)})


def r525_reading(m525, rid: str, rec) -> dict | None:
    """R525's reading of one record as its main() builds its tablets: None unless R525 takes it as an admin tablet with
    entries; else its lines as R525 splits the token list (numbered from 1: damaged, which R525 sets when a token holds
    U+1076B; the raw tokens; the commodities), the sequences of its four pool tests (H1: the quantities of its content
    entries, no rule, total, SA-RA2 or damaged line; H2: the literal commodity sequence; H2_hoisted: the hoisted one,
    R525's control; H4: the P/C sequence; R525's own functions), each grouping index, and the pools it enters (H1:
    three quantities or more; H2 and the control: a grouping index; H4: P and C, and a grouping index)."""
    if not isinstance(rec, dict) or not m525.is_admin(rid, rec):
        return None
    ents = m525.build_entries(rid, rec.get("transliteratedWords") or [])
    if not ents:
        return None
    g = m525.grouping_index
    seqs = {"H1": [e.qty for e in ents if not (e.is_rule or e.is_total or e.is_sara2 or e.damaged)
                   and e.has_num and e.qty is not None],
            "H2": m525.literal_commodity_sequence(ents), "H2_hoisted": m525.entry_commodity_sequence(ents),
            "H4": m525.entry_personnel_commodity_sequence(ents, hoist=False)}
    pools = {"H1": len(seqs["H1"]) >= 3, "H2": g(seqs["H2"]) is not None,
             "H2_hoisted": g(seqs["H2_hoisted"]) is not None,
             "H4": "P" in seqs["H4"] and "C" in seqs["H4"] and g(seqs["H4"]) is not None}
    return {"lines": [[e.line_idx + 1, e.damaged, [t for t in e.raw if isinstance(t, str)], e.commodities]
                      for e in ents],
            "seqs": seqs, "G": {k: g(seqs[k]) for k in ("H2", "H2_hoisted", "H4")}, "pools": pools}


def r525_pools(m525, layer: dict, memo: dict) -> dict:
    """R525's four pools on a layer, in its record order as main() builds them ({test: [sequence, ...]}); readings
    memoised by record object (a test layer shares its records with the layer before R732 and the new layer)."""
    out = {k: [] for k in ("H1", "H2", "H2_hoisted", "H4")}
    for rid, rec in layer.items():
        if id(rec) not in memo:
            memo[id(rec)] = (rec, r525_reading(m525, rid, rec))
        r = memo[id(rec)][1]
        for k in out:
            if r is not None and r["pools"][k]:
                out[k].append(r["seqs"][k])
    return out


def r525_printed(m525, pools: dict) -> dict:
    """What R525 prints of its H2 and H4 pools without a random draw: tablets, mean G (to four places) and tablets with
    G = 1, under the names R712's patterns give them here."""
    out = {}
    for h in ("H2", "H4"):
        gs = [m525.grouping_index(s) for s in pools[h]]
        out.update({f"{h}_n": len(gs), f"{h}_G": float(f"{sum(gs) / len(gs):.4f}") if gs else None,
                    f"{h}_perfect": sum(1 for x in gs if x == 1.0)})
    return out


def r525_fresh(m525, pools: dict, cache: dict) -> dict:
    """R525's H2 and H4 on one layer's pools on a fresh stream (FRESH): its own perm_pvalue_mean and grouping_index,
    one fixed seed per test, the same on every layer; cached by R525's script, test, stream and pool."""
    out = {}
    for h in ("H2", "H4"):
        pool = pools[h]
        key = hashlib.sha256(json.dumps([text_sha(ROOT / "analysis" / f"{R525}.py"), h, FRESH, pool],
                                        ensure_ascii=False).encode("utf-8")).hexdigest()[:24]
        if key not in cache:
            m525.random = random.Random(FRESH["seeds"][h])          # the stream perm_pvalue_mean shuffles with
            try:
                r = m525.perm_pvalue_mean([m525.grouping_index(s) for s in pool], pool, m525.grouping_index,
                                          nperm=FRESH["nperm"], direction="greater")
            finally:
                m525.random = random
            cache[key] = {"n": r["n_units"], "obs": r["obs_mean"], "null": r["null_mean"], "p": r["p"]}
        out[h] = cache[key]
    return out


def r525_screen(m525, before: dict, after: dict, rids) -> dict:
    """Post hoc, R525's reading of records before R732 and after (r525_reading): the lines that differ ([number,
    [damaged, raw tokens, commodities] before, the same after]), each test whose sequence or pool membership differs
    (sequence, grouping index and membership before and after), and R525's token types of the tokens the differing lines
    gain or lose."""
    out = {}
    for rid in rids:
        a, b = r525_reading(m525, rid, before[rid]), r525_reading(m525, rid, after[rid])
        if a is None or b is None:
            out[rid] = {"admin": [a is not None, b is not None]}
            continue
        la, lb = ({x[0]: x[1:] for x in r["lines"]} for r in (a, b))
        lines = [[i, la.get(i), lb.get(i)] for i in sorted(set(la) | set(lb)) if la.get(i) != lb.get(i)]
        toks = [collections.Counter(t for _, x, y in lines for t in ((x if k == 0 else y) or [None, []])[1])
                for k in (0, 1)]
        out[rid] = {"lines": lines,
                    "tests": {k: {"seq": [a["seqs"][k], b["seqs"][k]], "G": [a["G"].get(k), b["G"].get(k)],
                                  "pool": [a["pools"][k], b["pools"][k]]}
                              for k in a["seqs"] if (a["seqs"][k], a["pools"][k]) != (b["seqs"][k], b["pools"][k])},
                    "token_types": {t: m525.tok_type(t) for t in sorted(set(toks[0]) ^ set(toks[1]))}}
    return out


def r525_damage(m525, layer: dict) -> dict:
    """R525's admin lines on a layer: those it flags as damaged, and those it reads as undamaged although a token holds
    ']', '[' or '[?]' (with a commodity: the ones its commodity tests can take)."""
    lines = [x for rid, rec in layer.items() for r in [r525_reading(m525, rid, rec)] if r for x in r["lines"]]
    marked = [x for x in lines if not x[1] and any("[" in t or "]" in t for t in x[2])]
    return {"damaged": sum(1 for x in lines if x[1]), "undamaged_marked": len(marked),
            "undamaged_marked_commodity": sum(1 for x in marked if x[3])}


def r458_screen(m458, before: dict, after: dict, rids) -> dict:
    """Post hoc, R458's reading (its own Rec, classify and commodity_base) of records before R732 and after: commodities,
    period and whether its commodity tests take the record (an ADMIN register and a tablet support, as its main()
    selects them), and the class and commodity of each token the record gains or loses; and on both layers the
    commodity tokens of its early and late admin tablets, with the CAP and OVIS counts, and the tokens that hold OVIS."""
    def tablet(r):
        return r.register == "ADMIN" and "tablet" in r.support.lower()
    out = {"records": {}, "layers": {}}
    for rid in rids:
        a, b = m458.Rec(rid, before[rid]), m458.Rec(rid, after[rid])
        ta, tb = (collections.Counter(v for _, v in r.seq) for r in (a, b))
        out["records"][rid] = {"comm": [a.comm, b.comm], "period": [a.period, b.period],
                               "tablet": [tablet(a), tablet(b)],
                               "tokens": {t: [m458.classify(t), m458.commodity_base(t)]
                                          for t in sorted(set(ta) ^ set(tb))}}
    for name, layer in (("pre_r732", before), ("current", after)):
        c = {p: collections.Counter() for p in ("EARLY", "LATE")}
        for rid, rec in layer.items():
            r = m458.Rec(rid, rec) if isinstance(rec, dict) else None
            if r is not None and r.period in c and tablet(r):
                c[r.period].update(r.comm)
        out["layers"][name] = {p: {"tokens": sum(v.values()), "CAP": v.get("CAP", 0), "OVIS": v.get("OVIS", 0)}
                               for p, v in c.items()}
        out["layers"][name]["OVIS_tokens"] = sum(1 for rec in layer.values() if isinstance(rec, dict)
                                                 for t in rec.get("transliteratedWords") or []
                                                 if isinstance(t, str) and "OVIS" in t)
    return out


class Layers:
    """The decomposition's test layers: 'rev' = the new layer with the named records as they were before R732 (text and
    annotations, from build(with_r732=False)); 'add' = the layer before R732 with only those records in their R732
    form. Each is written once under DECOMP, named by its kind and label."""

    def __init__(self, before: dict, after: dict):
        self.before, self.after, self.made = before, after, {}

    def __call__(self, kind: str, label: str, rids) -> tuple:
        key = (kind, label, tuple(rids))
        if key not in self.made:
            tag = f"{kind}_{safe_tag(label)}"
            text = swapped(self.after, self.before, rids) if kind == "rev" else swapped(self.before, self.after, rids)
            self.made[key] = (tag, test_layer(tag, text))
        return self.made[key]


def _split(values: dict, v0, v1) -> dict:
    """Of test layers' values {name: value}: those that restore v0 (the value before R732) and those that move off v1
    (the new layer's), with the moved values."""
    return {"restore": sorted(k for k, x in values.items() if x == v0),
            "move": sorted(k for k, x in values.items() if x != v1),
            "values": {k: x for k, x in sorted(values.items()) if x != v1}}


def _set_label(rids: list) -> str:
    """A joint test layer's label: its records' count and a digest of their ids (equal sets share one layer)."""
    return f"together{len(rids)}_" + hashlib.sha256("|".join(rids).encode()).hexdigest()[:10]


def _left_label(rids: list) -> str:
    """A minimality layer's label (a joint revert's set less one record): the record itself when one is left, so that
    its layer is that record's revert layer."""
    return rids[0] if len(rids) == 1 else _set_label(rids)


def probe(measure, keys: dict, base: dict, records: list, groups: dict, layers: Layers,
          keep_states: bool = True) -> dict:
    """Post hoc, one measurement: `measure({tag: path})` gives each test layer's state and `keys` {key: function of a
    state} the values decomposed; `base` holds the states of the layer before R732 and of the new layer. For each key
    whose value moves: one test layer per G4 record, the new layer with that record reverted ('restore': its value is the
    pre-R732 one; 'move': it is not the new layer's); for each restoring record its add-one layer ('sufficient': it
    gives the new layer's value), every key read on every add-one layer run. Where no single record restores a key: the
    change groups, each group's records reverted together (the same, with add-one layers), and the records that move it
    reverted together (for a key no single revert moves, the records that restore or move the other keys), with their
    add-one layer; where that joint revert restores the key and has at most MINIMAL_MAX records, one layer per record
    of the set with that record left in its R732 form and the others reverted (left_in; 'not_needed': the key still
    comes back without that record's revert). With keep_states, the states of the layers named and their definitions
    (state_defs: ['rev', records] = the new layer with those records as before R732, ['add', records] = the layer before
    R732 with them in their R732 form)."""
    vals = {k: [f(base["pre_r732"]), f(base["current"])] for k, f in keys.items()}
    live = [k for k, (a, b) in vals.items() if a != b]
    states = {"pre_r732": base["pre_r732"], "current": base["current"]}
    defs = {"pre_r732": ["add", []], "current": ["rev", []]}

    def run(kind: str, items: dict) -> dict:
        tags = {label: layers(kind, label, rids) for label, rids in items.items()}
        got = measure(dict(tags.values())) if tags else {}
        return {label: got[t] for label, (t, _) in tags.items()}

    rev = run("rev", {rid: [rid] for rid in records})
    out = {}
    for k in live:
        out[k] = {"values": vals[k], "records": _split({r: keys[k](s) for r, s in rev.items()}, *vals[k])}
    add = run("add", {r: [r] for r in sorted({r for k in live for r in out[k]["records"]["restore"]})})
    for k in live:          # every add-one layer run (for this key's restoring records or another key's)
        out[k]["add_one"] = {r: {"value": keys[k](add[r]), "sufficient": keys[k](add[r]) == vals[k][1]} for r in add}
    open_ = [k for k in live if not out[k]["records"]["restore"]]
    grev = run("rev", {g: groups[g] for g in groups}) if open_ else {}
    for k in open_:
        out[k]["groups"] = _split({g: keys[k](s) for g, s in grev.items()}, *vals[k])
    gadd = run("add", {g: groups[g] for g in sorted({g for k in open_ for g in out[k]["groups"]["restore"]})})
    for k in open_:
        out[k]["groups"]["add_one"] = {g: {"value": keys[k](gadd[g]), "sufficient": keys[k](gadd[g]) == vals[k][1]}
                                       for g in out[k]["groups"]["restore"]}
    together = {}
    for k in open_:
        rids = out[k]["records"]["move"] or sorted({r for k2 in live if k2 != k for r in
                                                    out[k2]["records"]["restore"] or out[k2]["records"]["move"]})
        if rids:
            together[k] = rids
    sets = {_set_label(r): r for r in together.values()}
    trev, tadd = run("rev", sets), run("add", sets)
    for k, rids in together.items():
        a, b = trev[_set_label(rids)], tadd[_set_label(rids)]
        out[k]["together"] = {"records": rids, "revert": keys[k](a), "restores": keys[k](a) == vals[k][0],
                              "add_one": keys[k](b), "sufficient": keys[k](b) == vals[k][1]}
    # minimality: each record of a joint revert that restores a key left in its R732 form, the others reverted
    minimal = {k: rids for k, rids in together.items()
               if out[k]["together"]["restores"] and 1 < len(rids) <= MINIMAL_MAX}
    left = {}
    for rids in minimal.values():
        for r in rids:
            rest = [x for x in rids if x != r]
            left[_left_label(rest)] = rest
    lrev = run("rev", left)
    for k, rids in minimal.items():
        got = {r: keys[k](lrev[_left_label([x for x in rids if x != r])]) for r in rids}
        out[k]["together"]["left_in"] = {"values": got,
                                         "not_needed": sorted(r for r, v in got.items() if v == vals[k][0])}
    if keep_states:          # the states of the layers named above, and what each layer is
        for r in sorted({r for k in live for r in out[k]["records"]["move"]}):
            states[f"rev {r}"], defs[f"rev {r}"] = rev[r], ["rev", [r]]
        for r, s in add.items():
            states[f"add {r}"], defs[f"add {r}"] = s, ["add", [r]]
        for g, s in grev.items():
            if any(g in out[k]["groups"]["move"] for k in open_):
                states[f"rev {g}"], defs[f"rev {g}"] = s, ["rev", groups[g]]
        for g, s in gadd.items():
            states[f"add {g}"], defs[f"add {g}"] = s, ["add", groups[g]]
        for label, rids in sets.items():
            name = " + ".join(rids) if len(rids) <= 4 else \
                f"{label} ({', '.join(k for k, r in together.items() if r == rids)})"
            states[f"rev {name}"], states[f"add {name}"] = trev[label], tadd[label]
            defs[f"rev {name}"], defs[f"add {name}"] = ["rev", rids], ["add", rids]
        for label, rids in left.items():          # a small set's minimality layers (a larger set's: left_in only)
            if len(rids) <= 4:
                states[f"rev {' + '.join(rids)}"], defs[f"rev {' + '.join(rids)}"] = lrev[label], ["rev", rids]
    return {"keys": out, **({"states": states, "state_defs": defs} if keep_states else {})}


def edge_probe(measure, keys: dict, base: dict, after: dict, rows: list, edge_ref: str, edge_rows: list) -> dict:
    """Post hoc, for a value that moves with R732-04's edge marks too: one test layer per edge mark, the new layer
    with that mark alone withheld, and its value ('move': it is not the new layer's)."""
    tags = {}
    for rid, i in edge_rows:
        tag = f"edge_{safe_tag(rid)}_{i}"
        tags[(rid, i)] = (tag, test_layer(tag, edge_marks_off(after, rows, edge_ref, only=(rid, i))))
    got = measure(dict(tags.values()))
    out = {}
    for k, f in keys.items():
        v1 = f(base["current"])
        out[k] = {"move": [f"{rid} {i}" for (rid, i), (t, _) in tags.items() if f(got[t]) != v1],
                  "values": {f"{rid} {i}": f(got[t]) for (rid, i), (t, _) in tags.items() if f(got[t]) != v1}}
    return out


def r699_probe(base: dict, records: list, groups: dict, layers: Layers, edge_marks: dict, pre_path: Path) -> dict:
    """Post hoc, R699 (label; entry-initial elements and p): one test layer per change group of step G4, its records
    reverted together (R709's runner, string-hash seed 0; R699's permutations use its own fixed seed), and the edge
    marks (R732-04) by the layer that withholds them; then one per record within the groups whose revert moves R699, and
    the add-one layers of the records and groups that move it. Also R699's inputs (its three element sets) on every G4
    record's revert layer, with R699's own functions, and a check: each full run's entry-initial element count is its
    layer's set size, and a layer whose three sets are the new layer's gives the new layer's result. And the Monte
    Carlo error: the layers whose p lies within 2 SE (at R699's N_PERM) of one of its lines; R699 draws the same
    permutations on every layer, so a p moves between layers only with the elements. And the Linear B names (R699's
    KN-only and mainland-only sets) that the entry-initial elements which move begin, with the matches behind R699's
    two shares on the layer before R732 and the new layer (checked against R699's own shares)."""
    def val(x):
        return [x["label"], x["elements"], round(x["p"], 6)]
    v0, v1 = val(base["pre_r732"]), val(base["current"])
    g_layers = {g: layers("rev", g, rids) for g, rids in groups.items()}
    g_res = r699_runs(dict(g_layers.values()))
    g_val = {g: val(g_res[t]) for g, (t, _) in g_layers.items()}
    g_val["R732-04"] = val(edge_marks)
    g_split = _split(g_val, v0, v1)
    recs = sorted({r for g in g_split["move"] if g in groups for r in groups[g]})
    r_layers = {r: layers("rev", r, [r]) for r in recs}
    r_res = r699_runs(dict(r_layers.values()))
    r_split = _split({r: val(r_res[t]) for r, (t, _) in r_layers.items()}, v0, v1)
    a_items = {r: [r] for r in r_split["move"]} | {g: groups[g] for g in g_split["move"] if g in groups}
    joint = r_split["move"] if not r_split["restore"] and len(r_split["move"]) > 1 else []
    if joint:                       # no single record restores it: the records that move it, reverted together
        a_items[_set_label(joint)] = joint
    a_layers = {name: layers("add", name, rids) for name, rids in a_items.items()}
    a_res = r699_runs(dict(a_layers.values()))
    add = {name: {"value": val(a_res[t]), "sufficient": val(a_res[t]) == v1} for name, (t, _) in a_layers.items()}
    together, t_runs = None, []
    if joint:
        t_layer = layers("rev", _set_label(joint), joint)
        t_res = r699_runs(dict([t_layer]))[t_layer[0]]
        together = {"records": joint, "revert": val(t_res), "restores": val(t_res) == v0,
                    "add_one": add[_set_label(joint)]["value"], "sufficient": add[_set_label(joint)]["sufficient"]}
        t_runs = [(" + ".join(joint), t_layer, t_res)]
    # R699's inputs on every G4 record's revert layer (and the two layers), with R699's own loader
    m699 = _load("r699_inputs_for_r732", R699)
    cur_in, pre_in = r699_inputs(m699, CURRENT), r699_inputs(m699, pre_path)
    screen = {}
    for rid in records:
        tag, path = layers("rev", rid, [rid])
        got = r699_inputs(m699, path)
        d = {k: {"back": sorted("-".join(e) for e in got[k] - cur_in[k]),
                 "gone": sorted("-".join(e) for e in cur_in[k] - got[k])} for k in got}
        d = {k: v for k, v in d.items() if v["back"] or v["gone"]}
        if d:
            screen[rid] = d
    checks = []
    for label, (t, path), res in ([(g, g_layers[g], g_res[g_layers[g][0]]) for g in g_layers]
                                  + [(r, r_layers[r], r_res[r_layers[r][0]]) for r in r_layers]
                                  + [(f"add {n}", a_layers[n], a_res[a_layers[n][0]]) for n in a_layers] + t_runs):
        got = r699_inputs(m699, path)
        checks.append({"layer": label, "elements_match": res["elements"] == len(got["entry_initial"]),
                       "inputs_as_new_layer": got == cur_in, "result_as_new_layer": val(res) == v1})
    ok = all(c["elements_match"] and (c["result_as_new_layer"] or not c["inputs_as_new_layer"]) for c in checks)
    # Monte Carlo error: the layers whose p lies within 2 SE of one of R699's lines
    every = {"pre_r732": v0, "current": v1,
             **{(f"rev {g}" if g in groups else f"{g} withheld"): v for g, v in g_val.items()},
             **{f"rev {r}": val(r_res[t]) for r, (t, _) in r_layers.items()},
             **{f"add {n}": a["value"] for n, a in add.items()},
             **({f"rev {' + '.join(joint)}": together["revert"]} if together else {})}
    near = {n: v[2] for n, v in every.items() if any(v[2] - 2 * mc_se(v[2], m699.N_PERM) < x
                                                     <= v[2] + 2 * mc_se(v[2], m699.N_PERM) for x in R699_LINES)}
    # the Linear B names that the entry-initial elements which move begin, and the matches behind R699's shares
    lb = r699_lb_initials(m699)
    moved_el = sorted({"-".join(e) for e in pre_in["entry_initial"] ^ cur_in["entry_initial"]})
    matches = {}
    for name, sets_ in (("pre_r732", pre_in), ("current", cur_in)):
        el = sets_["entry_initial"]
        got = {k: sum(1 for e in el if "-".join(e) in v) for k, v in lb.items()}
        assert (got["kn_only"] / len(el), got["mainland_only"] / len(el)) == (
            base[name]["share_kn"], base[name]["share_mainland"]), ("R699's shares", name)
        matches[name] = {**got, "elements": len(el)}
    return {"values": [v0, v1], "value_fields": ["label", "entry-initial elements", "entry-initial p"],
            "nperm": m699.N_PERM, "near_line": near,
            "lb_names": {e: {k: v.get(e, []) for k, v in lb.items()} for e in moved_el}, "lb_matches": matches,
            "groups": g_split, "records_within": recs, "records": r_split, "add_one": add, "together": together,
            "label": {"values": [v0[0], v1[0]],
                      "restored_by_groups": sorted(g for g, x in g_val.items() if x[0] == v0[0]),
                      "restored_by_records": sorted(r for r, (t, _) in r_layers.items() if r_res[t]["label"] == v0[0]),
                      "add_one": {n: {"value": a["value"][0], "sufficient": a["value"][0] == v1[0]}
                                  for n, a in add.items()}},
            "pre_minus_new": {k: sorted("-".join(e) for e in pre_in[k] - cur_in[k]) for k in pre_in},
            "new_minus_pre": {k: sorted("-".join(e) for e in cur_in[k] - pre_in[k]) for k in pre_in},
            "inputs_by_record": screen, "checks_hold": ok, "full_runs": len(checks)}


def _named(keys: dict) -> list:
    """The records a probe's keys name: those whose revert restores or moves a value, the add-one layers run and the
    records of the joint reverts."""
    return sorted({r for k in keys.values() for r in k["records"]["restore"] + k["records"]["move"]
                   + list(k["add_one"]) + k.get("together", {}).get("records", [])})


def r525_decomposition(m712, claim: dict, row: dict, res: dict, before: dict, after: dict) -> dict:
    """Post hoc, for R712's C22 (R525): the calls within 2 Monte Carlo SE of R525's lines at its own shuffles (decided
    by its one random stream, not by the records), its H2 and H4 on every state's pools on a fresh stream (r525_fresh;
    each call's labels at p -/+ 2 SE, and the claim's status under R712's evaluate), and its reading of the records
    named and of those whose revert shifts its stream (r525_screen), with its damage flags on both layers. Every state's
    pools, rebuilt from its definition with R525's own functions, must give what R525 printed on that layer, and R525's
    rule, restated, the labels it printed."""
    src = (ROOT / "analysis" / f"{R525}.py").read_text(encoding="utf-8")
    assert src.count(f"nperm={R525_NPERM}") == 4, "R525's shuffles are not R525_NPERM"
    state = random.getstate()          # R525 seeds the global stream when it loads; this process keeps its own
    m525 = _load("r525_for_r732_decomposition", f"analysis/{R525}.py")
    random.setstate(state)
    st, keys = res["states"], res["keys"]
    for name, s in st.items():
        assert all(r525_label(s[f"{h}_n"], s[f"{h}_p"], s[f"{h}_effect"]) == s[h] for h in ("H2", "H4")), name
    near = {h: sorted(n for n, s in st.items() if len(r525_calls(s[f"{h}_n"], s[f"{h}_p"], s[f"{h}_effect"],
                                                                 R525_NPERM)) > 1) for h in ("H2", "H4")}
    try:
        cache = json.loads(R525_FRESH_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    memo, fresh = {}, {}
    for name, (kind, rids) in res["state_defs"].items():
        lay = dict(after if kind == "rev" else before)
        for r in rids:
            lay[r] = (before if kind == "rev" else after)[r]
        pools = r525_pools(m525, lay, memo)
        printed = r525_printed(m525, pools)
        assert printed == {k: st[name][k] for k in printed}, ("R525's pools", name, printed)
        est, e = r525_fresh(m525, pools, cache), {}
        for h in ("H2", "H4"):
            x = est[h]
            e[h] = {"p": round(x["p"], 6), "se": round(mc_se(x["p"], FRESH["nperm"]), 6),
                    "effect": round(x["obs"] - x["null"], 4),
                    "calls": r525_calls(x["n"], x["p"], x["obs"] - x["null"], FRESH["nperm"])}
        labels = {k: st[name][k] for k in claim["q"]}
        e["status"] = sorted({m712.evaluate(claim, row["committed"], row["baseline_rerun"], {**labels, "H2": a, "H4": b},
                                            [])["status"] for a in e["H2"]["calls"] for b in e["H4"]["calls"]})
        fresh[name] = e
    R525_FRESH_CACHE.write_text(json.dumps(cache, indent=0) + "\n", encoding="utf-8", newline="\n")
    reading = {}
    for k in ("H2", "H4", "status"):
        if k not in keys:
            continue
        v0, v1 = keys[k]["values"]
        calls = {n: e[k] if k == "status" else e[k]["calls"] for n, e in fresh.items()}
        cls = {n: "on_line" if len(c) > 1 else "pre" if c == [v0] else "new" if c == [v1] else "other"
               for n, c in calls.items()}
        reading[k] = {"values": [v0, v1], **{c: [n for n, x in cls.items() if x == c]
                                             for c in ("pre", "new", "on_line", "other")}}
        t = keys[k].get("together", {})
        if t.get("left_in"):            # minimality on the fresh stream: each record of the set left in its R732 form
            left = {x: cls.get("rev " + " + ".join(y for y in t["records"] if y != x)) for x in t["records"]}
            reading[k]["left_in"] = {"records": t["records"], **{
                name: [x for x, c in left.items() if c == c0]
                for name, c0 in (("not_needed", "pre"), ("needed", "new"), ("on_line", "on_line"), ("other", "other"))}}
    screened = sorted(set(_named(keys)) | set(res["p_shift_only"]))
    return {"nperm": R525_NPERM, "near_lines": near,
            "fresh_stream": {"nperm": FRESH["nperm"], "seeds": FRESH["seeds"], "states": fresh, "reading": reading},
            "mechanism": {"records": r525_screen(m525, before, after, screened),
                          "damage": {"pre_r732": r525_damage(m525, before), "current": r525_damage(m525, after)},
                          "commodity_heads": {t: t in m525.COMMODITY_HEADS for t in ("OVIS", "QI", "CAP")}}}


def r458_decomposition(measure, res: dict, before: dict, after: dict) -> dict:
    """Post hoc, for R712's C16 (R458): its reading of the records named (r458_screen), and C16 on the new layer with
    OVIS_PROBE's token written as R458's lexicon names the sheep logogram (one test layer, R712's runner)."""
    m458 = _load("r458_for_r732_decomposition", f"analysis/{R458}.py")
    rid, tok, as_ = OVIS_PROBE
    lay = json.loads(layer_text(after))
    tw = lay[rid]["transliteratedWords"]
    assert tw.count(tok) == 1 and as_ in m458.COMMODITY_BASES and tok not in m458.COMMODITY_BASES, (rid, tw)
    tw[tw.index(tok)] = as_
    tag = f"lexicon_{safe_tag(rid)}_{as_}"
    state = measure({tag: test_layer(tag, layer_text(lay))})[tag]
    return {"mechanism": r458_screen(m458, before, after, _named(res["keys"])),
            "lexicon_probe": {"record": rid, "token": tok, "as": as_, "state": state}}


def decomposition(r712_report: dict, moved: dict, by_claim: dict, r699: dict, before: dict, after: dict, log_after,
                  r732, pre_path: Path, edge_path: Path, status_steps: dict) -> dict:
    """Post hoc: the verdict-level moves, record by record (see probe, edge_probe and r699_probe): R712's claims
    C22 (R525: H2, H4), C16 (R458: time_perm_p), C15 (R559: formula_pct; it moves with the edge marks too) and C28
    (R564's run), their statuses (status_steps: where each claim's status moves along PATH), R727's repository benchmark
    pairs that the new layer loses, and R699's label; for C22 and C16 the Monte Carlo error and mechanism screens of
    r525_decomposition and r458_decomposition."""
    DECOMP.mkdir(parents=True, exist_ok=True)
    records, groups = sorted(r732.TEXT), change_groups(r732)
    tags = [safe_tag(x) for x in records + list(groups)]
    assert len(set(tags)) == len(tags), "two test layers would share a tag"
    layers = Layers(before, after)
    # the change is complete: the G4 records reverted on the layer without the edge marks give the pre-R732 text
    off = json.loads(edge_marks_off(after, log_after.rows, r732.EDGE_REF))
    for rid in records:
        off[rid] = before[rid]
    complete = all(content(off[r]) == content(before[r]) for r in before)
    assert complete, "step G4's records and the edge marks are not the whole text change"
    m = _load("r712_for_r732_decomposition", "analysis/r712_synopsis_recheck.py")
    m.RUNS_DIR = RUNS / "r712_decomposition"
    rows = {row["id"]: row for row in r712_report["rows"]}
    claims = {c["id"]: c for c in m.CLAIMS}
    out = {"records": len(records), "groups": groups, "complete": complete,
           "edge_mark_records": sorted(set(records) & {r for r, _ in r732.EDGE_ROWS}),
           "status_steps": {cid: s for cid, s in status_steps.items() if cid in DECOMP_KEYS}, "r712": {}}
    for cid, keys in DECOMP_KEYS.items():
        claim = claims[cid]
        measure = r712_measure(m, claim, rows[cid])
        base = measure({"pre_r732": pre_path, "current": CURRENT})
        for tag, i in (("pre_r732", 0), ("current", 1)):          # the runner reproduces R712's values
            want = moved[cid]["current"][i]
            got = {k: base[tag][k] for k in claim["q"]} if base[tag]["run"] == "runs" else None
            assert got == want and base[tag]["status"] == moved[cid]["status"][i], (cid, tag, got, want)
        fns = {k: (lambda s, k=k: s.get(k)) for k in keys}
        res = probe(measure, fns, base, records, groups, layers)
        res["source"] = claim["source"]
        res["committed"] = rows[cid]["committed"]
        res["tolerance"] = {k: spec[2] for k, spec in claim["q"].items() if spec[1] == "num"}
        if claim["source"] == R525:      # single reverts that leave both tests' tablets alone but move a p (cached runs)
            rev_all = measure(dict(layers("rev", r, [r]) for r in records))
            det, ps = ("H2_n", "H2_G", "H4_n", "H4_G"), ("H2_p", "H4_p")
            cur = base["current"]
            shift = {r: {k: rev_all[f"rev_{safe_tag(r)}"][k] for k in ps} for r in records
                     if all(rev_all[f"rev_{safe_tag(r)}"][k] == cur[k] for k in det)
                     and any(rev_all[f"rev_{safe_tag(r)}"][k] != cur[k] for k in ps)}
            res["p_shift_only"] = shift
            res.update(r525_decomposition(m, claim, rows[cid], res, before, after))
        if claim["source"] == R458:
            res.update(r458_decomposition(measure, res, before, after))
        if any("edge marks" in v["steps"] for k, v in by_claim.get(cid, {}).items() if k in keys):
            res["edge_marks"] = edge_probe(measure, {k: fns[k] for k in keys if k in res["keys"]}, base, after,
                                           log_after.rows, r732.EDGE_REF, list(r732.EDGE_ROWS))
            res["edge_mark_rows"] = [f"{rid} {i}" for rid, i in r732.EDGE_ROWS]
            res["states"]["all edge marks withheld"] = measure({"edge_marks_off": edge_path})["edge_marks_off"]
        out["r712"][cid] = res
    # R727's repository pairs that the new layer loses
    measure = r727_measure()
    base = measure({"pre_r732": pre_path, "current": CURRENT})
    lost = sorted(set(base["pre_r732"]) - set(base["current"]))
    gained = sorted(set(base["current"]) - set(base["pre_r732"]))
    fns = {p: (lambda s, p=p: p in s) for p in lost + gained}
    out["r727_pairs"] = {"lost": lost, "gained": gained,
                         **probe(measure, fns, base, records, groups, layers, keep_states=False)}
    # R699
    out["r699"] = r699_probe({"pre_r732": r699["pre_r732"], "current": r699["current"]}, records, groups, layers,
                             r699["edge_marks_off"], pre_path)
    named = set()
    for res in [*out["r712"].values(), out["r727_pairs"]]:
        for k in res["keys"].values():
            named |= set(k["records"]["restore"]) | set(k.get("together", {}).get("records", []))
            named |= set(k["records"]["move"]) if len(k["records"]["move"]) <= 12 else set()
        named |= set(res.get("mechanism", {}).get("records", {}))
    named |= set(out["r699"]["records"]["move"]) | set(out["r699"]["inputs_by_record"])
    out["changes"] = {rid: change_of(rid, before, after, r732) for rid in sorted(named)}
    return out


def _dv(x) -> str:
    """A decomposed value as the transcript prints it (R699's: label; entry-initial elements, p)."""
    if isinstance(x, bool):
        return "present" if x else "absent"
    if isinstance(x, list):
        return f"{x[0]}; {x[1]}, {x[2]:.3f}"
    return _v(x)


def _on(state: str, near) -> str:
    """The mark of a layer whose call is on the line (decided by its round's random stream, not by the records)."""
    return " [on the line]" if state in near else ""


def _adds(names: list, add: dict, near=(), rev: bool = False) -> str:
    """Add-one layers, 'name (add-one value: sufficient)'; a layer in `near` is marked (with rev, each name's revert
    layer too)."""
    return "; ".join(f"{n}{_on(f'rev {n}', near) if rev else ''} (add-one {_dv(add[n]['value'])}"
                     f"{_on(f'add {n}', near)}: {'sufficient' if add[n]['sufficient'] else 'not sufficient'})"
                     for n in names)


def _moves(split: dict, skip=(), near=(), state=None) -> str:
    """The reverts that move a value otherwise, with their values; a layer in `near` (its name: state(x), by default
    'rev x') is marked."""
    xs = [x for x in split["move"] if x not in skip]
    return ", ".join(f"{x} {_dv(split['values'][x])}{_on(state(x) if state else f'rev {x}', near)}"
                     for x in xs) or "none"


def key_lines(label: str, r: dict, near=frozenset()) -> list:
    """One decomposed value: who restores it, who else moves it, and the fallbacks; a layer in `near` is marked '[on
    the line]' (its call is decided by its round's random stream, not by the records)."""
    rec = r["records"]
    out = [f"    {label}: {_dv(r['values'][0])} -> {_dv(r['values'][1])}"]
    if rec["restore"]:
        out.append(f"      restored by reverting one record alone: {_adds(rec['restore'], r['add_one'], near, True)}")
    else:
        lone = sorted(s[4:] for s in near if s.startswith("rev ") and " + " not in s and not s[4:].startswith("R732-"))
        out.append("      no single record's revert restores it" + (f" ({', '.join(lone)}: on the line)" if lone else ""))
    out.append(f"      single reverts that move it otherwise: {_moves(rec, rec['restore'], near)}")
    other = [x for x in r["add_one"] if x not in rec["restore"]]
    if other:
        out.append(f"      add-one layers of records that restore another value: {_adds(other, r['add_one'], near)}")
    if "groups" in r:
        g = r["groups"]
        if g["restore"]:
            out.append("      change groups whose records, reverted together, restore it: "
                       + _adds(g["restore"], g["add_one"], near, True))
        else:
            out.append("      no change group's revert restores it either")
        out.append(f"      change groups that move it otherwise: {_moves(g, g['restore'], near)}")
    if "together" in r:
        t = r["together"]
        both = " + ".join(t["records"])
        out.append(f"      {both} reverted together: {_dv(t['revert'])}{_on(f'rev {both}', near)} "
                   f"({'restores it' if t['restores'] else 'does not restore it'}); add-one {_dv(t['add_one'])}"
                   f"{_on(f'add {both}', near)} ({'sufficient' if t['sufficient'] else 'not sufficient'})")
        lt = t.get("left_in")
        if lt:
            def rest(x):
                return "rev " + " + ".join(y for y in t["records"] if y != x)
            need = [x for x in t["records"] if x not in lt["not_needed"]]
            out += _wrap("each of them left in its R732 form, the others reverted: not needed (the value still comes "
                         "back): " + (", ".join(f"{x}{_on(rest(x), near)}" for x in lt["not_needed"]) or "none")
                         + "; needed: " + (", ".join(f"{x} ({_dv(lt['values'][x])}){_on(rest(x), near)}"
                                                     for x in need) or "none"), "        ", "          ")
    return out


R525_TESTS = {"H1": "H1 quantities", "H2": "H2 literal sequence", "H2_hoisted": "hoisted control",
              "H4": "H4 P/C sequence"}


def _r525_record(x: dict) -> str:
    """One record of R525's reading (r525_screen), plainly."""
    if "admin" in x:
        return f"an admin tablet with entries for R525 before R732: {x['admin'][0]}; after: {x['admin'][1]}"

    def line(y, flag):
        return "(none)" if y is None else f"'{' '.join(y[1])}'" + (
            " damaged" if y[0] else " undamaged" if flag else "")

    def seq(k, s, g):
        return (" ".join(_v(v) for v in s) or "(empty)") + (
            "" if k == "H1" else f" (G {_v(round(g, 4))})" if g is not None else " (no G)")
    parts = []
    for i, a, b in x["lines"]:
        flag = a is not None and b is not None and a[0] != b[0]
        parts.append(f"line {i} {line(a, flag)} -> {line(b, flag)}")
    for k, t in x["tests"].items():
        pool = "" if t["pool"][0] == t["pool"][1] else " (enters the pool)" if t["pool"][1] else " (leaves the pool)"
        parts.append(f"{R525_TESTS[k]} {seq(k, t['seq'][0], t['G'][0])} -> {seq(k, t['seq'][1], t['G'][1])}{pool}")
    if x["token_types"]:
        parts.append("R525's token types: " + ", ".join(f"{t} {c}" for t, c in x["token_types"].items()))
    return "; ".join(parts)


def r525_lines(res: dict) -> list:
    """R712's C22 (R525): its quantities on every state with their Monte Carlo SE, the calls on its lines, the fresh
    stream and its reading of the records named."""
    st, n = res["states"], res["nperm"]
    out = [f"    R525's quantities behind H2 (its LITERAL test) and H4: tablets, mean G, null G, p (its Monte Carlo SE at "
           f"R525's {n:,} shuffles), effect, tablets with G = 1:"]
    for name, s in st.items():
        q = [" ".join([_v(s.get(f"{h}_n")), _v(s.get(f"{h}_G")), _v(s.get(f"{h}_null")),
                       f"{_v(s.get(f'{h}_p'))} ({mc_se(s[f'{h}_p'], n):.5f})", _v(s.get(f"{h}_effect")),
                       _v(s.get(f"{h}_perfect"))]) for h in ("H2", "H4")]
        out.append(f"      {name:<24} H2 {q[0]} | H4 {q[1]}")
    sh = res.get("p_shift_only", {})
    ex = next(iter(sh.items()), None)
    out.append("    R525 draws its nulls from one random stream (H1, H2, its hoisted control, then H4): "
               f"{len(sh)} single reverts leave H2's and H4's tablets and mean G as on the new layer and still move")
    out.append("      a p" + (f" (e.g. {ex[0]}: H2 p {_v(ex[1]['H2_p'])}, H4 p {_v(ex[1]['H4_p'])}; new layer "
                             f"{_v(st['current']['H2_p'])}, {_v(st['current']['H4_p'])})" if ex else "")
               + ", so a p near R525's lines (0.01, 0.05) can tip with records that do not touch the test")
    nl = res["near_lines"]
    out += _wrap("A call is on the line when R525's rule (SUPPORTED: p < 0.01 and effect >= 0.10; REJECTED: p >= 0.05 or "
                 "|effect| < 0.05; UNDETERMINED otherwise) gives another label at p - 2 SE or p + 2 SE. On the line at "
                 f"R525's {n:,} shuffles, so decided by its one random stream rather than by the records: " + "; ".join(
                     f"{h} " + (", ".join(f"{x} ({_v(st[x][f'{h}_p'])})" for x in nl[h]) or "none") for h in ("H2", "H4")))
    fr = res["fresh_stream"]
    out += _wrap(f"The same tests on a fresh stream (post hoc): R525's own perm_pvalue_mean and grouping_index on each "
                 f"layer's pools, {fr['nperm']:,} shuffles per test from one fixed seed per test (H2 {fr['seeds']['H2']}, "
                 f"H4 {fr['seeds']['H4']}), the same on every layer, so that an estimate does not depend on the tablets of "
                 "R525's earlier tests. p (SE) and R525's label, two where the call is on the line; the claim's status "
                 "(R712's evaluate):")
    for name, e in fr["states"].items():
        out.append(f"      {name:<24} H2 {e['H2']['p']:.5f} ({e['H2']['se']:.5f}) {'/'.join(e['H2']['calls'])} | "
                   f"H4 {e['H4']['p']:.5f} ({e['H4']['se']:.5f}) {'/'.join(e['H4']['calls'])} | {'/'.join(e['status'])}")
    for k, r in fr["reading"].items():
        lt = r.get("left_in")
        out += _wrap(f"on the fresh stream, {k} has its value before R732 ({r['values'][0]}) on: "
                     f"{', '.join(r['pre']) or 'none'}; the new layer's ({r['values'][1]}) on: "
                     f"{', '.join(r['new']) or 'none'}; it is on the line on: {', '.join(r['on_line']) or 'none'}"
                     + (f"; another value on: {', '.join(r['other'])}" if r["other"] else "")
                     + (f"; each record of {' + '.join(lt['records'])} left in its R732 form, the others reverted: not "
                        f"needed {', '.join(lt['not_needed']) or 'none'}, needed {', '.join(lt['needed']) or 'none'}, "
                        f"on the line {', '.join(lt['on_line']) or 'none'}"
                        + (f", other {', '.join(lt['other'])}" if lt["other"] else "") if lt else ""),
                     "      ", "        ")
    mech = res["mechanism"]
    d0, d1 = mech["damage"]["pre_r732"], mech["damage"]["current"]
    out += _wrap("R525's reading of the records named above and of those whose revert shifts its stream (post hoc; its "
                 "own is_admin, build_entries, literal_commodity_sequence, entry_commodity_sequence, "
                 "entry_personnel_commodity_sequence and grouping_index; before R732 -> after; lines as R525 splits the "
                 "token list, from 1). R525 flags a line as damaged only when one of its tokens holds U+1076B, so a lost "
                 f"sign written [?] inside a word leaves its line undamaged: it flags {d0['damaged']} admin lines as "
                 f"damaged before R732 and {d1['damaged']} after, and reads {d0['undamaged_marked']} and "
                 f"{d1['undamaged_marked']} as undamaged although a token holds ']', '[' or '[?]' "
                 f"({d0['undamaged_marked_commodity']} and {d1['undamaged_marked_commodity']} with a commodity). Its "
                 "commodity lexicon (COMMODITY_HEADS) has " + ", ".join(
                     f"{t} {'yes' if v else 'no'}" for t, v in mech["commodity_heads"].items()) + ":")
    for rid, x in mech["records"].items():
        out += _wrap(f"{rid}: " + _r525_record(x), "      ", "        ")
    return out


def r458_lines(res: dict) -> list:
    """R712's C16 (R458): its quantities on every state, its reading of the record named and the lexicon probe."""
    st = res["states"]
    out = ["    R458's quantities (place chi2, time chi2, time permutation p):"]
    for name, s in st.items():
        out.append(f"      {name:<24} {_v(s.get('place_chi2'))}, {_v(s.get('time_chi2'))}, {_v(s.get('time_perm_p'))}")
    mech = res["mechanism"]

    def ba(pair):
        return f"{pair[0]} -> {pair[1]}" if pair[0] != pair[1] else f"{pair[1]}"
    for rid, x in mech["records"].items():
        out += _wrap(f"R458's reading of {rid} (post hoc; its own Rec, classify and commodity_base; before R732 -> "
                     f"after): commodities {' '.join(x['comm'][0]) or '(none)'} -> {' '.join(x['comm'][1]) or '(none)'}; "
                     f"its period {ba(x['period'])}, an admin tablet that its commodity tests take: {ba(x['tablet'])}; "
                     "R458 reads " + ", ".join(f"{t} as {c}" + (f" (commodity {b})" if b else "")
                                               for t, (c, b) in x["tokens"].items()))
    lay = [mech["layers"][k] for k in ("pre_r732", "current")]
    none = all(v["OVIS_tokens"] == 0 for v in lay)
    out += _wrap("R458's early / late admin-tablet commodity tokens, before R732 -> after: " + " -> ".join(
        f"{v['EARLY']['tokens']} / {v['LATE']['tokens']} (CAP {v['EARLY']['CAP']} / {v['LATE']['CAP']}, OVIS "
        f"{v['EARLY']['OVIS']} / {v['LATE']['OVIS']})" for v in lay) + "; tokens that hold OVIS on the two layers: "
        + " / ".join(str(v["OVIS_tokens"]) for v in lay)
        + (" (R458's lexicon lists OVIS, which neither layer writes)" if none else ""))
    lp, s = res["lexicon_probe"], res["lexicon_probe"]["state"]
    same = all(s.get(k) == st["pre_r732"].get(k) for k in ("place_chi2", "time_chi2", "time_perm_p"))
    out += _wrap(f"C16 on the new layer with {lp['record']}'s {lp['token']} written {lp['as']}, the name R458's lexicon "
                 f"has for the sheep logogram (post hoc, one test layer): {_v(s.get('place_chi2'))}, "
                 f"{_v(s.get('time_chi2'))}, {_v(s.get('time_perm_p'))}, {s.get('status')}"
                 + (": the values before R732" if same else ""))
    return out


def r559_lines(res: dict) -> list:
    """R712's C15 (R559): the counts behind its share on every state, its rounding, and the edge marks' share of the
    move."""
    st = res["states"]
    out = ["    R559's counts behind its share (content tokens, open residue outside the name slot, the share unrounded):"]
    for name, s in st.items():
        out.append(f"      {name:<24} {s.get('content_tokens')}, {s.get('open_residue')}, {s.get('share_exact')}")
    c, t = res["committed"].get("formula_pct"), res["tolerance"].get("formula_pct")
    g4, cur, pre = st.get("all edge marks withheld", {}), st["current"], st["pre_r732"]
    out += _wrap(f"R712 reads the share as R559 prints it, to one decimal, and a value within {t:g} of the committed {c:g} "
                 f"as unmoved, so the claim holds when R559 prints at least {c - t:.1f} (unrounded, from about "
                 f"{c - t - 0.05:.2f}); unrounded it is {pre['share_exact']} before R732 (prints "
                 f"{_v(pre.get('formula_pct'))}: {pre.get('status')}), {g4.get('share_exact')} with step G4 and the edge "
                 f"marks withheld (prints {_v(g4.get('formula_pct'))}: {g4.get('status')}) and {cur['share_exact']} on "
                 f"the new layer (prints {_v(cur.get('formula_pct'))}: {cur.get('status')})")
    if g4 and res.get("edge_mark_rows"):
        em = res["edge_marks"].get("open_residue", {"values": {}})
        delta = collections.defaultdict(list)
        for mark in res["edge_mark_rows"]:
            delta[em["values"].get(mark, cur["open_residue"]) - cur["open_residue"]].append(mark)
        out += _wrap(f"the {len(res['edge_mark_rows'])} edge marks withheld together: content tokens "
                     f"{cur['content_tokens']} -> {g4['content_tokens']} ({g4['content_tokens'] - cur['content_tokens']:+d}), "
                     f"open residue {cur['open_residue']} -> {g4['open_residue']} "
                     f"({g4['open_residue'] - cur['open_residue']:+d}); one at a time, the open residue " + "; ".join(
                         f"{d:+d} for {', '.join(m)}" for d, m in sorted(delta.items(), key=lambda kv: (-len(kv[1]), kv[0]))),
                     "      ", "        ")
    return out


def decomposition_lines(dec: dict) -> list:
    """The SOURCES section's decomposition, plainly."""
    groups, em = dec["groups"], dec["edge_mark_records"]
    odd = [f"{cid}'s status moves at {STEP_NAMES.get(s, s)}" for cid, s in dec["status_steps"].items() if s != "G4"]
    out = _wrap(
        "DECOMPOSITION (post hoc) of the verdict-level moves (step G4's" + "".join(f"; {x}" for x in odd)
        + f"), record by record. One test layer per G4 record ({dec['records']}): the new layer with that record as it "
        "was before R732 (text and annotations" + (
            f"; {', '.join(em)} also carry R732-04 edge marks, so their revert withholds the mark and their add-one "
            "adds it" if em else "")
        + "); 'restored': its revert alone gives the pre-R732 value; add-one: the layer before R732 with only that "
        "record's R732 form ('sufficient': it gives the new layer's value). Where no record restores a value: G4's "
        f"change groups ({', '.join(groups)}), each group's records reverted together, and the records that move it "
        "(for a value no single revert moves, those that restore or move the claim's other values) reverted together, "
        f"each with its add-one layer; where that joint revert restores the value and has at most {MINIMAL_MAX} records, "
        "each of its records left in its R732 form with the others reverted (is it needed?). (G4's records reverted on "
        f"the layer without the edge marks give the pre-R732 text: {dec['complete']}.)", "  ", "        ")
    for cid, res in dec["r712"].items():
        out.append(f"  R712 {cid} ({res['source']})")
        nl = res.get("near_lines", {})          # R525: the layers whose call is on its lines at its own shuffles
        near_for = {"H2": set(nl.get("H2", [])), "H4": set(nl.get("H4", [])),
                    "status": set(nl.get("H2", [])) | set(nl.get("H4", []))}
        if any(near_for.values()):
            out.append("    ([on the line]: the call is within 2 Monte Carlo SE of one of R525's lines at its "
                       f"{res['nperm']:,} shuffles, so its one random stream decides it rather than the records; see "
                       "below)")
        for k, r in res["keys"].items():
            out += key_lines(k, r, near_for.get(k, set()))
            ek = res.get("edge_marks", {}).get(k)
            if ek is not None:
                out.append("      R732-04's edge marks, each withheld alone on the new layer: moved by "
                           + (", ".join(f"{x} {_dv(ek['values'][x])}" for x in ek["move"]) or "none"))
        if res.get("states"):
            out += {R525: r525_lines, R458: r458_lines, R559: r559_lines}.get(res["source"], lambda _: [])(res)
    pr = dec["r727_pairs"]
    out.append(f"  R727 repository benchmark pairs the new layer loses ({', '.join(pr['lost']) or 'none'}) and gains "
               f"({', '.join(pr['gained']) or 'none'}), present or absent:")
    for k, r in pr["keys"].items():
        out += key_lines(k, r)
    d = dec["r699"]
    near = set(d["near_line"])

    def gstate(x):
        return f"rev {x}" if x in groups else f"{x} withheld"
    out.append("  R699 (label; entry-initial elements, p), R709's runner, string-hash seed 0 (R699's permutations use its "
               f"own fixed seed): {_dv(d['values'][0])} -> {_dv(d['values'][1])}")
    if near:
        out.append("    ([on the line]: the p is within 2 Monte Carlo SE of one of R699's lines; see below)")
    g = d["groups"]
    out.append("    change groups reverted (R732-04: the layer with the edge marks withheld): restore it: "
               + (", ".join(f"{x}{_on(gstate(x), near)}" for x in g["restore"]) or "none")
               + f"; move it otherwise: {_moves(g, g['restore'], near, gstate)}; the "
               f"others ({len(groups) + 1 - len(g['move'])}) give the new layer's value")
    r = d["records"]
    out.append(f"    records within the groups that move it ({', '.join(d['records_within'])}): restore it: "
               + (", ".join(f"{x}{_on(f'rev {x}', near)}" for x in r["restore"]) or "none")
               + f"; move it otherwise: {_moves(r, r['restore'], near)}; the others "
               f"({len(d['records_within']) - len(r['move'])}) give the new layer's value")
    out.append("    add-one layers: "
               + _adds(sorted(n for n in d['add_one'] if not n.startswith('together')), d['add_one'], near))
    t = d.get("together")
    if t:
        both = " + ".join(t["records"])
        out.append(f"    {both} reverted together: {_dv(t['revert'])}{_on(f'rev {both}', near)} "
                   f"({'restores it' if t['restores'] else 'does not restore it'}); add-one {_dv(t['add_one'])} "
                   f"({'sufficient' if t['sufficient'] else 'not sufficient'})")
    lab = d["label"]
    out.append(f"    the label alone ({lab['values'][0]} -> {lab['values'][1]}): restored by reverting the records "
               + (", ".join(f"{x}{_on(f'rev {x}', near)}" for x in lab["restored_by_records"]) or "none")
               + " alone and the change groups "
               + (", ".join(f"{x}{_on(gstate(x), near)}" for x in lab["restored_by_groups"]) or "none")
               + "; add-one labels: " + "; ".join(
                   f"{n} {v['value']}{_on(f'add {n}', near)} ({'sufficient' if v['sufficient'] else 'not sufficient'})"
                   for n, v in lab["add_one"].items() if not n.startswith("together")))
    nperm = d["nperm"]
    out += _wrap(f"R699's Monte Carlo error: each p is a {nperm:,}-permutation estimate (SE = sqrt(p(1-p)/{nperm})). R699 "
                 "draws the same permutations on every layer (one fixed seed per test), so a p moves between layers only "
                 f"with the elements, and only its distance from one of R699's lines "
                 f"({', '.join(f'{x:.2f}' for x in R699_LINES)}) "
                 "carries Monte Carlo error. Within 2 SE of a line: " + (", ".join(
                     f"{n} {p:.4f} (SE {mc_se(p, nperm):.4f})" for n, p in d["near_line"].items()) or "none"))
    for k in d["pre_minus_new"]:
        out.append(f"    R699's {k.replace('_', '-')} elements, before R732 only: "
                   f"{', '.join(d['pre_minus_new'][k]) or 'none'}; new layer only: {', '.join(d['new_minus_pre'][k]) or 'none'}")
    hit, miss = [], []
    for e, x in d["lb_names"].items():
        names = [f"{k.replace('_', '-')} {', '.join(v)}" for k, v in x.items() if v]
        (hit if names else miss).append(f"{e} ({'; '.join(names)})" if names else e)
    lm = d["lb_matches"]
    out += _wrap("the Linear B names (R699's KN-only and mainland-only sets) that begin with the entry-initial elements "
                 "which move: " + ("; ".join(hit) or "none") + (f"; none for {', '.join(miss)}" if miss else "")
                 + ". Entry-initial elements found among the KN-only / mainland-only names' initials (R699's two shares): "
                 + " -> ".join(f"{m['kn_only']} / {m['mainland_only']} of {m['elements']}"
                               for m in (lm["pre_r732"], lm["current"])))
    out.append("    R699's inputs on each G4 record's revert layer (R699's own loader; elements back / gone against the "
               "new layer):")
    for rid, v in d["inputs_by_record"].items():
        out.append(f"      {rid}: " + "; ".join(
            f"{k.replace('_', '-')}" + (f" back {', '.join(x['back'])}" if x["back"] else "")
            + (f" gone {', '.join(x['gone'])}" if x["gone"] else "") for k, x in v.items()))
    out.append(f"    checks ({d['full_runs']} full runs: each run's entry-initial element count is its layer's set; a "
               f"layer with the new layer's sets gives its result): {d['checks_hold']}")
    out.append("  CHANGES of the records named above (change groups; edit kinds; tokens before R732 -> after, where "
               "they differ):")
    for rid, c in dec["changes"].items():
        toks = "; ".join(f"{a} -> {b}" for a, b in c["tokens"]) or (
            "token lists unchanged; glyph strings " + ", ".join(c["strings"]))
        out.append(f"    {rid}: {', '.join(c['groups'])}; {', '.join(c['kinds']) or 'no token edit in G4'}; {toks}")
    return out


# ---------------------------------------------------------------------------- R727 on another layer

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir`. Every other pin is checked as registered."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r732", "analysis/r727_davis_syllabotactic_controls.py")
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
    m = _load("r727_pairs_for_r732", "analysis/r727_davis_syllabotactic_controls.py")
    m.LA_CURRENT = corpus
    docs, _ = m.la_documents()
    inv = {v: k for k, v in m.IDX21.items()}
    return {(inv[a], inv[b]) for a, b in m.pairs_of([m.indexed(w, m.IDX21) for w in docs])}


def r727_rerun(corpus: Path) -> dict | None:
    """R727's report on `corpus` (cached by R727's script and the corpus hash); None when its local inputs are absent."""
    m = _load("r727_probe_for_r732", "analysis/r727_davis_syllabotactic_controls.py")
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
    # (R727: la_repo = pairs_of(la21)), so it moves when the corpus's attested sign pairs move (R731's finding).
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
    rs = _load("rescore_for_r732", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    path = Path(DEFAULT_READER) / "results" / f"reader_eval_{DEFAULT_TAG}.json" if DEFAULT_READER else None
    if path is not None and path.exists():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["default_reader"] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r732", "current")] for d in sorted(docs)}
    out["gold_changed"] = {d: g for d, g in gold.items() if g[0] != g[1]}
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
        r709 = _load("r709_for_r732_readers", "analysis/r709_plate_collation_errata.py")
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
    sign), on the layer before R732 and on the new layer, with the types each loses and gains."""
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


def invariants(before: dict, after: dict, log_before, log_after, r732) -> dict:
    """What moves between the layer before R732 and the new one. The text moves exactly in step G4's records and in the
    records whose step H rows change; the change log moves only by G4 and H rows, every step H row it loses is a row of
    a G4 record, and every one it gains is a row of a G4 record or one of R732-04's edge marks; the annotations move
    only in the changed records and in the records R732's tables annotate; a record whose 'r710' key goes equals the
    baseline."""
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))

    def hrows(log, rid):
        return sorted((r[3], r[5]) for r in log.rows if r[0] == rid and r[1] == "H")
    h_moved = sorted(r for r in after if hrows(log_before, r) != hrows(log_after, r))
    expected = sorted(set(r732.TEXT) | set(h_moved))
    tables = (set(r732.OPEN_VARIANTS) | {u["record"] for u in r732.LAYER_UPDATES} | set(r732.RESOLVED_VARIANTS)
              | set(r732.RESOLUTION_UPDATES) | set(r732.FLAGS))
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    bad_rows = [r for r in gained + lost if r[1] not in ("G4", "H")]
    bad_lost_h = [r for r in lost if r[1] == "H" and r[0] not in r732.TEXT]
    bad_gained_h = [r for r in gained if r[1] == "H" and not (r[0] in r732.TEXT or r[6] == r732.EDGE_REF)]
    dropped = sorted(r for r in after if "r710" in before[r] and "r710" not in after[r])
    return {"changed_records": changed, "expected_changed": expected, "text_moves_as_expected": changed == expected,
            "h_moved_records": h_moved, "annotated_records": annotated,
            "annotations_move_as_expected": set(annotated) <= set(changed) | tables
            and (tables | set(r732.TEXT)) <= set(annotated),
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
    r710 = _load("r710_for_r732_adoption", "analysis/r710_current_corpus.py")
    r732 = r710.r732
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w("=" * 78)
    w("R732 -- R731'S OPEN LEADS AND THE TWO CENSUSES, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    if sha(CURRENT) != POST_R732_SHA:
        raise SystemExit("the current corpus has moved on since R732 (R734 added step G5): R732's layers rebuild with "
                         "R710's build(with_r734=False), and its committed outputs stand")
    _, after, log_after, *_ = r710.build(with_r734=False)
    _, before, log_before, *_ = r710.build(with_r732=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r732.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R732_SHA, "the pre-R732 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r732.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R732_LOG_SHA, "the pre-R732 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    inv = invariants(before, after, log_before, log_after, r732)
    assert inv["text_moves_as_expected"], (inv["changed_records"], inv["expected_changed"])
    assert inv["annotations_move_as_expected"], inv["annotated_records"]
    assert inv["changelog"]["holds"], inv["changelog"]
    assert inv["r710_key_dropped_equal_baseline"], inv["r710_key_dropped"]
    h_before = sum(1 for r in log_before.rows if r[1] == "H")
    n_edge = sum(1 for r in log_after.rows if r[1] == "H" and r[6] == r732.EDGE_REF)
    open_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("open_variants"))
    res_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("resolved_variants"))
    by_source = collections.Counter("+".join(k for k, s in (("G4", r732.TEXT), ("H", inv["h_moved_records"]))
                                             if rid in s) for rid in inv["changed_records"])
    w(f"LAYER    step G4 and R732's step H adopted: G4 {manifest['corrections'].get('G4')} rows in {len(r732.TEXT)} "
      f"records; H {h_before} -> {manifest['corrections'].get('H')} ({n_edge} edge marks; {len(log_after.held)} marks "
      f"withheld, {len(log_before.held)} before)")
    w(f"         text moves in {len(inv['changed_records'])} records (" + ", ".join(
        f"{k} {v}" for k, v in sorted(by_source.items())) + "); annotations move in "
      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: {len(inv['r710_key_dropped'])}")
    w(f"         open variants in {open_recs} records (manifest {manifest.get('open_variant_records')}); R654 variants "
      f"resolved in {res_recs} records (manifest {manifest.get('resolved_variant_records')})")
    w(f"         change log: {inv['changelog']['gained']} rows gained ({inv['changelog']['gained_by_class']}), "
      f"{inv['changelog']['lost']} lost ({inv['changelog']['lost_by_class']}); only G4 and H rows move, every H row "
      f"explained: {inv['changelog']['holds']}")
    w(f"         current corpus sha256 {PRE_R732_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R732 layer and its "
      f"change log rebuild byte for byte without R732)")
    ty2 = {"pre_r732": r717_ty2(before), "current": r717_ty2(after)}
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
    corpora = {"baseline": BASELINE, "pre_r732": pre, "current": CURRENT}
    runs, same_text, text_diff, ku_texts = {}, {}, {}, {}
    for rnd, script in SCRIPTS.items():
        texts = ku_texts[rnd] = {tag: sandbox_run(script, path, tag) for tag, path in corpora.items()}
        runs[rnd] = {tag: parse(rnd, t) for tag, t in texts.items()}
        same_text[rnd] = texts["pre_r732"] == texts["current"]
        if not same_text[rnd]:
            text_diff[rnd] = results_diff(texts["pre_r732"], texts["current"])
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
    w("  results file identical on the layer before R732 and the new layer: "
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
    test_path = RUNS / "linear_a_current_edge_marks_off.json"
    test_path.write_text(edge_marks_off(after, log_after.rows, r732.EDGE_REF), encoding="utf-8", newline="\n")
    tests = {"edge_marks_off": test_path}
    layers = {"pre_r732": pre, **tests, "current": CURRENT}
    w("SOURCES  (post hoc): where the moves come from. Each moved value on three layers: the layer before R732 | the new")
    w(f"         layer with R732-04's {n_edge} edge marks withheld ({sha(test_path)[:16]}...) | the new layer. After '->',")
    w("         the steps at which the value (or an R712 claim's status) moves: G4, edge marks (R732-04)")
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
    source_of = {row["id"]: row["source"] for row in r712["rows"]}
    runs712 = {}
    for cid, m in moved.items():                  # a source run that fails on some layers: where it starts failing
        states = ["fails" if m["current"][0] is None else "runs",
                  *("fails" if source_of[cid] in src712[t]["failed"] else "runs" for t in tests),
                  "fails" if m["current"][1] is None else "runs"]
        if len(set(states)) > 1:
            runs712[cid] = {"source": source_of[cid], "states": states, "steps": steps_of_move(*states)}
            w(f"  R712 {cid} run of {source_of[cid]}: " + " | ".join(states) + f" -> {runs712[cid]['steps']}")
    m712 = _load("r712_for_r732_status", "analysis/r712_synopsis_recheck.py")
    claims712, rows712 = {c["id"]: c for c in m712.CLAIMS}, {row["id"]: row for row in r712["rows"]}

    def status_of(cid: str, cur) -> str:
        row = rows712[cid]
        return m712.evaluate(claims712[cid], row["committed"], row["baseline_rerun"], cur,
                             [] if cur is not None else ["the run fails"])["status"]
    status712 = {}
    for cid, m in moved.items():                  # a claim's status on the three layers (R712's evaluate)
        assert [status_of(cid, m["current"][i]) for i in (0, 1)] == m["status"], (cid, m["status"])
        states = [m["status"][0], *(status_of(cid, src712[t]["claims"][cid]) for t in tests), m["status"][1]]
        if len(set(states)) > 1:
            status712[cid] = {"states": states, "steps": steps_of_move(*states)}
            w(f"  R712 {cid} status: " + " | ".join(states) + f" -> {status712[cid]['steps']}")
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
    ku = {rnd: {t: shared_lines(ku_texts[rnd]["pre_r732"], ku_texts[rnd]["current"], ku_test[t][rnd]) for t in tests}
          for rnd in SCRIPTS if not same_text[rnd]}
    w("  KU-RO lines found in only one of the two layers' results files, and how many of them the test layer's file has")
    w("        beyond the other layer's count (step G4 without the edge marks):")
    for r, v in ku.items():
        a = v["edge_marks_off"]
        w(f"        {r.upper()}: {a['only_before']} only before R732, {a['only_before_on_test']} of them on the test "
          f"layer; {a['only_after']} only on the new layer, {a['only_after_on_test']}")
    excl = []
    for t in (ku_texts["r558"]["pre_r732"], ku_test["edge_marks_off"]["r558"], ku_texts["r558"]["current"]):
        m = re.search(R558_EXCLUSIONS, t)
        excl.append(dict(zip(R558_FIELDS, (int(n) for n in re.findall(r"=(\d+)", m.group(1))))) if m else None)
    w("  R558 token exclusions (" + ", ".join(R558_FIELDS) + "): " + " | ".join(
        ", ".join(str(x[f]) for f in R558_FIELDS) if x else "?" for x in excl) + " -> "
      + (field_steps(R558_FIELDS, *excl) if all(excl) else "?"))
    dec = decomposition(r712, moved, by_claim, r699, before, after, log_after, r732, pre, test_path,
                        {cid: v["steps"] for cid, v in status712.items()})
    for line in decomposition_lines(dec):
        w(line)
    w()
    # --- R727 on the new layer
    r727_old = json.loads(R727_REPORT.read_text(encoding="utf-8"))
    r727_r731 = json.loads(R731_R727.read_text(encoding="utf-8"))
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": r727_compare(r727_old, rep), "vs_r731_rerun": r727_compare(r727_r731, rep)}
        before_pairs, after_pairs = r727_repo_pairs(pre), r727_repo_pairs(CURRENT)
        cmp727["repo_pairs_vs_r731_layer"] = {"lost": ["-".join(p) for p in sorted(before_pairs - after_pairs)],
                                              "gained": ["-".join(p) for p in sorted(after_pairs - before_pairs)]}
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        cmp727 = prev_out.get("r727")
        w("R727     local inputs absent: the committed comparison is carried forward")
    if cmp727:
        for name, label in (("vs_registered", "R727's registered report (layer before F)"),
                            ("vs_r731_rerun", "R731's re-run (layer before R732)")):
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
        rp = cmp727.get("repo_pairs_vs_r731_layer")
        if rp:
            w(f"R727     repository benchmark pairs against R731's layer: lost {', '.join(rp['lost']) or 'none'}; gained "
              f"{', '.join(rp['gained']) or 'none'}")
    w()
    # --- the sign reader's rescoring
    resc = rescore_all({"baseline": BASELINE, "pre_r732": pre, "current": CURRENT})
    if resc is None:
        resc = prev_out.get("rescore")
        w("RESCORE  the stored readings are not on this machine: the committed values are carried forward")
    if resc:
        w(f"RESCORE  held-out documents whose gold moves with R732: {sorted(resc['gold_changed']) or 'none'}")
        for d, (g0, g1) in resc["gold_changed"].items():
            w(f"  {d}: gold signs {len(g0[0])} -> {len(g1[0])}, numerals {len(g0[1])} -> {len(g1[1])}, words "
              f"{len(g0[2])} -> {len(g1[2])} (words lost: {', '.join(sorted(set(g0[2]) - set(g1[2]))) or 'none'})")
        for tag in TAGS:
            for kind in ("photo", "drawing"):
                vals = [resc["readers"][tag][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r732",
                                                                                           "current")]
                words = " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"], v["gold_words"]) for v in vals)
                nums = " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"], v["gold_nums"]) for v in vals)
                signs = " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"]) for v in vals)
                w(f"  {tag:<6} {kind:<7} words {words}")
                w(f"                 numerals {nums}; signs {signs}")
        if resc.get("default_reader"):
            for kind in ("photo", "drawing"):
                vals = [resc["default_reader"][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r732",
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
    result = {"round": "r732", "post_hoc": True, "adopted": "r732_fields_round_errata",
              "changed_records": inv["changed_records"], "changed_by_step": dict(sorted(by_source.items())),
              "annotated_records": inv["annotated_records"], "invariants": inv,
              "layer_sha256": {"pre_r732": PRE_R732_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r732": PRE_R732_LOG_SHA},
              "corrections_G4": manifest["corrections"].get("G4"), "corrections_H": manifest["corrections"].get("H"),
              "corrections_H_before": h_before, "edge_marks": n_edge,
              "withheld_h_marks": [len(log_before.held), len(log_after.held)],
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
                                   "edge_marks_withheld": n_edge,
                                   "r699": r699, "r712_claims": by_claim, "r712_runs": runs712,
                                   "r712_status": status712,
                                   "r712_D1": d1, "r712_D5": d5,
                                   "r713_X2": x2, "kuro_lines": ku, "r558_exclusions": excl,
                                   "decomposition": dec},
              "r727": cmp727, "rescore": resc, "consumers": cons, "translated_words_readers": twr,
              "input_hashes": {"before_r732.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r732_module": text_sha(ROOT / "analysis" / "r732_fields_round_errata.py")}}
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
