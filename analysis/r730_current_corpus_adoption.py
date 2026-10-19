"""
R730 -- GORILA'S COMPLEX SIGNS AND R729'S LEADS, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
=================================================================================================

Why. analysis/r730_complex_signs_errata.py records how the current corpus treats GORILA's complex signs (A 501-A 664)
that the layer counted as words, and R729's leads: step G2 corrects 58 records, and annotations record 20 open variants,
two notes on R654 variants, 'layer' entries on six of R729's open variants and one resolved variant. R710's build gains
step G2 and R730's annotation pass, and the current corpus (data/corpus_current/linear_a_current.json) is regenerated.
The baseline stays frozen.

What is re-run.
- Everything pinned to the current corpus is regenerated on the new layer:
  - R711, the programme's verdict rounds;
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections r730).
- The KU-RO and KI-RO rounds R716 ran in R712's sandbox (R397, R459, R533, R558) run on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without step G2, rebuilt byte for byte);
  - the new layer.
  Step G2 relabels the commodity of HT 39's KU-RO line and signs in HT 85a (KU-RO) and HT 15 (KI-RO), and splits HT 130's
  SI-CYP.
- The other readers of the current corpus (CONSUMERS: every tracked script in analysis/ and tools/ that names it):
  - R727 is registered on the layer before F, whose hash it pins. It runs again, unchanged, on the new layer, as in
    R728 and R729: a fresh interpreter loads its module and points its Linear A input, and that input's pin, at the new
    layer. Its draws stay in the run cache and its report is kept as reports/r730/r727_on_corrected_layer.json. It is
    compared with R727's registered report and with R729's re-run (reports/r729/r727_on_corrected_layer.json); its arms
    that do not read the Linear A corpus must reproduce in both comparisons.
  - The sign reader's rescoring (tools/signreader/rescore.py): the stored held-out readings are scored against the
    baseline, the layer before G2 and the new layer.
  - R716, R728 and R729's adoption scripts stop with a message if run again: their layers rebuild byte for byte (R710
    with with_r728=False, with_r729=False and with_r730=False). R717 reads TY 2's transliteratedWords only, which step G2
    does not change.
- The word census: the standard damage filter (R687/R692/R698) and R705's lexicon on the layer before G2 and on the new
  layer, the types each loses and gains, and R727's Linear A word count.
This script parses the outputs, reports what moves, and compares R711-R714 with their values before this round
(reports/r730/before_r730.json, taken from the reports committed at 3121f5b: --snapshot-before 3121f5b). Where a KU-RO
round's results file differs between the layer before G2 and the new layer, every differing line is recorded, aligned by
difflib. It also lists the scripts run on the current corpus and checks that none of them names translatedWords, itself
or in a local module it names.

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The corrections are R730's, each sourced
to its edition, to Younger's transcription or to the record's own fields, and its writing convention is the user's. No
reading, value, name or affiliation. Post hoc: nothing in this round was pre-registered.
Usage: r730_current_corpus_adoption.py [--snapshot-before REV]. Sandbox and R727 runs are cached under LINA_R730_RUNS
(default data/intake/local/r730_runs, gitignored). R727 needs its local inputs (LINA_DAVIS_TABLES, LINA_LINEARB_JS),
and the rescoring the sign reader's stored readings (LINA_SIGNREADER_WORK; the current default reader's work folder in
LINA_SIGNREADER_DEFAULT, where given). Where a local input is missing, the committed values are carried forward and the
transcript says so.
Since R731 (steps T and G3, and R731's step H) the current corpus is no longer the layer this round produced. Both of
its layers still rebuild byte for byte (R710 with with_r731=False, with and without step G2), and its committed outputs
stand; the round does not run again, because R711-R713 now describe the later layer.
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
OUT_DIR = ROOT / "reports" / "r730"
BEFORE = OUT_DIR / "before_r730.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r730_current_corpus_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
R729_R727 = ROOT / "reports" / "r729" / "r727_on_corrected_layer.json"
RUNS = Path(os.environ.get("LINA_R730_RUNS", ROOT / "data" / "intake" / "local" / "r730_runs"))
PRE_R730_SHA = "d8a5fedc2fd97513acd684cf4565a2d26e2354ca61af2a2ef6cd184d70940a5f"      # the layer committed at 3121f5b
PRE_R730_LOG_SHA = "0b15e2e12d66f72823258ee88cd6fe4bd4e36e75f7175a5b156281567451eba0"  # its changelog
POST_R730_SHA = "7693d51ecbcfd535996cd0a454980c57cc764d3e113b0b903097ca005ff119aa"     # R730's layer (committed at b5a7447)
SNAPSHOT_REV = "3121f5b"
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
# every tracked script in analysis/ and tools/ that names the current corpus, and what this round does with it
CONSUMERS = {
    "analysis/r710_current_corpus.py": "the generator (step G2 and R730's annotation pass added)",
    "analysis/r711_current_corpus_reruns.py": "regenerated",
    "analysis/r712_synopsis_recheck.py": "regenerated",
    "analysis/r713_inventory_corrections.py": "regenerated (reads the corpus through R712's paths)",
    "analysis/r716_current_corpus_r715_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r728=False)",
    "analysis/r717_collation_followup.py": "not re-run: reads TY 2's transliteratedWords only, which step G2 does not "
                                           "change",
    "analysis/r727_davis_syllabotactic_controls.py": "registered on the layer before F; run again on the new layer (its "
                                                     "report: reports/r730/r727_on_corrected_layer.json)",
    "analysis/r728_current_corpus_pr14_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for "
                                                     "byte (R710 with with_r729=False)",
    "analysis/r728_pr14_errata.py": "step F's data; its census describes R728's layer, which its test rebuilds with "
                                    "build(with_r729=False)",
    "analysis/r729_current_corpus_adoption.py": "not re-run: it stops with a message; its layers rebuild byte for byte "
                                                "(R710 with with_r730=False)",
    "analysis/r729_open_items_errata.py": "step G's data; its census describes R729's layer, which its tests rebuild with "
                                          "build(with_r730=False)",
    "analysis/r730_complex_signs_errata.py": "this round's data; its censuses read the regenerated layer",
    "analysis/r730_current_corpus_adoption.py": "this round",
    "tools/signreader/rescore.py": "rescored here on the three corpora",
}
TAGS = ("v1+v3", "v1+v2")          # the previous readers whose rescoring tools/signreader/README.md quotes
# the current default reader (adopted in 3f69b04): its work folder (build_default_pr14.py's arm b), whose
# results/reader_eval_v3.json holds its held-out readings; scored only where the folder is given
DEFAULT_READER = os.environ.get("LINA_SIGNREADER_DEFAULT")
DEFAULT_TAG = "v3"
# R713's re-runs on the current corpus (its X1, R433, runs on the baseline only), and the other scripts run on it
R713_CURRENT = ("analysis/r476_document_genre_typology.py", "analysis/r479_livestock_gender_subsystem.py")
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
    """R711-R714's values and the layer's manifest as committed at `rev` (R729's before_r729.json recipe, with the
    manifest's annotation counts, which R729's tests compare)."""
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
            "open_variant_records": man["open_variant_records"], "open_variants": man["open_variants"],
            "resolved_variant_records": man["resolved_variant_records"],
            "changelog_sha256": man["outputs"]["changelog.tsv"]},
        "source": f"reports/r711, r712, r713, r714 and data/corpus_current/manifest.json as committed at {rev} (before "
                  "R730 regenerated them)"}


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


# ---------------------------------------------------------------------------- R727 on another layer

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir`. Every other pin is checked as registered."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r730", "analysis/r727_davis_syllabotactic_controls.py")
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
    """R727's report on `corpus` (cached by R727's script and the corpus hash); None when its local inputs are absent."""
    m = _load("r727_probe_for_r730", "analysis/r727_davis_syllabotactic_controls.py")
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
    la_free = ("A_LB_to_LA", "A_LB_to_LA_repo", "A_NONAME_to_LA", "A_COMPLETE_to_LA", "A_PY_to_LA", "A_KN_to_LA",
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
    rs = _load("rescore_for_r730", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r730", "current")] for d in sorted(docs)}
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
        r709 = _load("r709_for_r730_readers", "analysis/r709_plate_collation_errata.py")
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


# ---------------------------------------------------------------------------- the word census

def word_census(before: dict, after: dict) -> dict:
    """The standard damage filter's word types and tokens (R687/R692/R698: a hyphen, every part a sign, no lacuna in the
    glyph, none of '[', ']', '?', '+'; the token and glyph lists in step) and R705's lexicon (a hyphen, every part a
    sign), on the layer before G2 and on the new layer, with the types each loses and gains."""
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


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r730", "analysis/r710_current_corpus.py")
    r730 = r710.r730
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w("=" * 78)
    w("R730 -- GORILA'S COMPLEX SIGNS AND R729'S LEADS, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    if sha(CURRENT) != POST_R730_SHA:
        raise SystemExit("the current corpus has moved on since R730 (R731 added steps T and G3 and revised step H): "
                         "R730's layers rebuild with R710's build(with_r731=False), and its committed outputs stand")
    _, after, log_after, *_ = r710.build(with_r731=False)
    _, before, log_before, *_ = r710.build(with_r730=False)
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r730.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R730_SHA, "the pre-R730 layer does not rebuild byte for byte"
    pre_log = RUNS / "changelog_pre_r730.tsv"
    pre_log.write_text(log_text(log_before.rows), encoding="utf-8", newline="\n")
    assert sha(pre_log) == PRE_R730_LOG_SHA, "the pre-R730 changelog does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))
    expected_ann = sorted(set(r730.TEXT) | set(r730.OPEN_VARIANTS) | set(r730.VARIANT_NOTES)
                          | set(r730.RESOLVED_VARIANTS) | set(r730.R729_VARIANT_LAYERS))
    assert changed == sorted(r730.TEXT), changed
    assert annotated == expected_ann, annotated
    rows_b, rows_a = set(log_before.rows), set(log_after.rows)
    gained, lost = sorted(rows_a - rows_b), sorted(rows_b - rows_a)
    bad = [r for r in gained + lost if not (r[1] == "G2" or (r[1] == "H" and r[0] in r730.TEXT))]
    assert not bad, bad
    inv = {"gained_not_G2": [list(r[:6]) for r in gained if r[1] != "G2"], "lost": [list(r[:6]) for r in lost],
           "holds": not bad}
    h_before = sum(1 for r in log_before.rows if r[1] == "H")
    open_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("open_variants"))
    res_recs = sum(1 for r in after.values() if (r.get("r710") or {}).get("resolved_variants"))
    w(f"LAYER    step G2 adopted: {manifest['corrections'].get('G2')} corrections in {len(changed)} records")
    w(f"         annotations move in {len(annotated)} records (G2's {len(r730.TEXT)} and "
      f"{len(set(annotated) - set(r730.TEXT))} that only gain an open variant: "
      f"{', '.join(sorted(set(annotated) - set(r730.TEXT)))})")
    w(f"         open variants in {open_recs} records (manifest {manifest.get('open_variant_records')}); R654 variants "
      f"resolved in {res_recs} records (manifest {manifest.get('resolved_variant_records')})")
    w(f"         change log: step H rows of G2 records gained {len(inv['gained_not_G2'])}, lost {len(inv['lost'])} (all "
      f"step H rows of G2 records: {inv['holds']}); H {h_before} -> {manifest['corrections'].get('H')}")
    w(f"         current corpus sha256 {PRE_R730_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R730 layer and its "
      f"change log rebuild byte for byte without step G2)")
    w()
    # --- the word census
    wc = word_census(before, after)
    for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
        c = wc[name]
        w(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / {c['tokens'][1]}; "
          f"types lost: {', '.join(c['types_lost']) or 'none'}; gained: {', '.join(c['types_gained']) or 'none'}")
    w()
    # --- the KU-RO / KI-RO rounds in R712's sandbox
    corpora = {"baseline": BASELINE, "pre_r730": pre, "current": CURRENT}
    runs, same_text, text_diff = {}, {}, {}
    for rnd, script in SCRIPTS.items():
        texts = {tag: sandbox_run(script, path, tag) for tag, path in corpora.items()}
        runs[rnd] = {tag: parse(rnd, t) for tag, t in texts.items()}
        same_text[rnd] = texts["pre_r730"] == texts["current"]
        if not same_text[rnd]:
            text_diff[rnd] = results_diff(texts["pre_r730"], texts["current"])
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
    w("  results file identical on the layer before G2 and the new layer: "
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
    # --- R727 on the new layer
    r727_old = json.loads(R727_REPORT.read_text(encoding="utf-8"))
    r727_r729 = json.loads(R729_R727.read_text(encoding="utf-8"))
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = {"vs_registered": r727_compare(r727_old, rep), "vs_r729_rerun": r727_compare(r727_r729, rep)}
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        cmp727 = prev_out.get("r727")
        w("R727     local inputs absent: the committed comparison is carried forward")
    if cmp727:
        for name, label in (("vs_registered", "R727's registered report (layer before F)"),
                            ("vs_r729_rerun", "R729's re-run (layer before G2)")):
            c = cmp727[name]
            w(f"R727     against {label}: verdict A {c['verdict_A'][0]} -> {c['verdict_A'][1]}; verdict B "
              f"{c['verdict_B'][0]} -> {c['verdict_B'][1]}; qualifiers {c['qualifiers'][0]} -> {c['qualifiers'][1]}")
            w(f"         Linear A reading: {c['census_linear_a'][0]} -> {c['census_linear_a'][1]}; repository "
              f"benchmark pairs {c['repo_LA_pairs'][0]} -> {c['repo_LA_pairs'][1]}")
            w(f"         arms that do not read the Linear A corpus reproduce exactly: {c['linear_a_free_arms_reproduce']}")
            w(f"         rates that move: {c['rates_moved'] or 'none'}")
            for k, v in list(c["arms_moved"].items()) + list(c["stage_c_moved"].items()):
                a, b = v["before"], v["after"]
                w(f"         {k}: fire {a['fire_present']:.3f} / {a['fire_21']:.3f} -> {b['fire_present']:.3f} / "
                  f"{b['fire_21']:.3f}; z_deg >= 2 {a['deg_fire']:.3f} -> {b['deg_fire']:.3f}")
    w()
    # --- the sign reader's rescoring
    resc = rescore_all({"baseline": BASELINE, "pre_r730": pre, "current": CURRENT})
    if resc is None:
        resc = prev_out.get("rescore")
        w("RESCORE  the stored readings are not on this machine: the committed values are carried forward")
    if resc:
        w(f"RESCORE  held-out documents whose gold moves with G2: {sorted(resc['gold_changed']) or 'none'}")
        for d, (g0, g1) in resc["gold_changed"].items():
            w(f"  {d}: gold signs {len(g0[0])} -> {len(g1[0])}, numerals {len(g0[1])} -> {len(g1[1])}, words "
              f"{len(g0[2])} -> {len(g1[2])} (words lost: {', '.join(sorted(set(g0[2]) - set(g1[2]))) or 'none'})")
        for tag in TAGS:
            for kind in ("photo", "drawing"):
                vals = [resc["readers"][tag][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r730",
                                                                                           "current")]
                words = " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"], v["gold_words"]) for v in vals)
                nums = " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"], v["gold_nums"]) for v in vals)
                signs = " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"]) for v in vals)
                w(f"  {tag:<6} {kind:<7} words {words}")
                w(f"                 numerals {nums}; signs {signs}")
        if resc.get("default_reader"):
            for kind in ("photo", "drawing"):
                vals = [resc["default_reader"][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r730",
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
    result = {"round": "r730", "post_hoc": True, "adopted": "r730_complex_signs_errata", "changed_records": changed,
              "annotated_records": annotated, "changelog_invariant": inv,
              "layer_sha256": {"pre_r730": PRE_R730_SHA, "current": sha(CURRENT)},
              "changelog_sha256": {"pre_r730": PRE_R730_LOG_SHA},
              "corrections_G2": manifest["corrections"].get("G2"), "corrections_H": manifest["corrections"].get("H"),
              "corrections_H_before": h_before,
              "open_variant_records": open_recs, "resolved_variant_records": res_recs, "word_census": wc,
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
              "r727": cmp727, "rescore": resc, "consumers": cons, "translated_words_readers": twr,
              "input_hashes": {"before_r730.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r730_module": text_sha(ROOT / "analysis" / "r730_complex_signs_errata.py")}}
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
