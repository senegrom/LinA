"""
R728 -- THE PR #14 READING CORRECTIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
=====================================================================================

Why. analysis/r728_pr14_errata.py records the reading corrections of lineara.xyz PR #14 that the current corpus did not
have yet: PE 1, SY Za 2, SKO Zc 1, ZA 6a, GO Wc 3, KN Zg 57b and HT W 231d-f, each sourced. It also records MA 4a's
53 / 63 as an open variant and a flag on KN Zg 57b. R710's build gains step F, which applies them, and the current
corpus (data/corpus_current/linear_a_current.json) is regenerated. The baseline stays frozen.

What is re-run.
- Everything pinned to the current corpus is regenerated on the corrected layer:
  - R711, the programme's verdict rounds;
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections r728).
- The KU-RO and KI-RO rounds R716 ran in R712's sandbox (R397, R459, R533, R558) run on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without step F, rebuilt byte for byte);
  - the corrected layer.
- The other readers of the current corpus (CONSUMERS: every tracked script in analysis/ and tools/ that names it):
  - R727 is registered on the layer before F, whose hash it pins. It runs again, unchanged, on the corrected layer: a
    fresh interpreter loads its module and points its Linear A input, and that input's pin, at the corrected layer.
    Its draws stay in the run cache and its report is kept as reports/r728/r727_on_corrected_layer.json; R727's own
    committed outputs stay. Only its Linear A side can move, so its arms that do not read the Linear A corpus double as
    a reproduction check.
  - The sign reader's rescoring (tools/signreader/rescore.py): the stored held-out readings are scored against the
    baseline, the layer before F and the corrected layer (PE 1 and SY Za 2 are held-out documents).
  - R716 and R717 are not re-run. R716 compares the layers before and after its own step, and both rebuild byte for
    byte; R717 reads only TY 2.
This script parses the outputs, reports what moves, and compares R711-R714 with their values before this round
(reports/r728/before_r728.json, taken from the reports committed at 80b92cb).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The corrections are R728's, each sourced
to its edition, to Younger's transcription or to the record's own fields. No reading, value, name or affiliation. Post
hoc: nothing in this round was pre-registered.
Usage: r728_current_corpus_pr14_adoption.py. Sandbox and R727 runs are cached under LINA_R728_RUNS (default
data/intake/local/r728_runs, gitignored). R727 needs its local inputs (LINA_DAVIS_TABLES, LINA_LINEARB_JS), and the
rescoring the sign reader's stored readings (LINA_SIGNREADER_WORK). Where a local input is missing, the committed values
are carried forward and the transcript says so.
Since R729 (step G) the current corpus is no longer the layer this round produced. Both of its layers still rebuild byte
for byte (R710 with with_r729=False, with and without step F), and its committed outputs stand; the round does not run
again, because R711-R713 now describe the later layer.
"""
from __future__ import annotations

import hashlib
import importlib.util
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
OUT_DIR = ROOT / "reports" / "r728"
BEFORE = OUT_DIR / "before_r728.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_R727 = OUT_DIR / "r727_on_corrected_layer.json"
OUT_RESULTS = ROOT / "analysis" / "r728_current_corpus_pr14_adoption_results.txt"
R727_REPORT = ROOT / "reports" / "r727" / "davis_syllabotactic_controls.json"
RUNS = Path(os.environ.get("LINA_R728_RUNS", ROOT / "data" / "intake" / "local" / "r728_runs"))
PRE_R728_SHA = "7ad438c9bd208758b3e146cad9652dffc8f7d306db6d71704691f364cdcb3fdc"   # the layer committed at 80b92cb
POST_R728_SHA = "f42b392e8a451b2315518da412c7135eb218bcc550a1eaeedb012e90abcf70b5"  # R728's layer (committed at d403e43)
LA_PIN = "data/corpus_current/linear_a_current.json"
SCRIPTS = {"r397": "r397_gra_arithmetic_verification.py", "r459": "r459_total_hierarchy_arithmetic.py",
           "r533": "r533_archive_flow_reconciliation.py", "r558": "r558_kiro_debtor_prosopography.py"}
# R716's patterns (what R715's numbers could move), read from each round's own results file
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
    "analysis/r710_current_corpus.py": "the generator (step F added)",
    "analysis/r711_current_corpus_reruns.py": "regenerated",
    "analysis/r712_synopsis_recheck.py": "regenerated",
    "analysis/r713_inventory_corrections.py": "regenerated (reads the corpus through R712's paths)",
    "analysis/r716_current_corpus_r715_adoption.py": "not re-run: its layers rebuild byte for byte (R710 without F)",
    "analysis/r717_collation_followup.py": "not re-run: reads TY 2 only",
    "analysis/r727_davis_syllabotactic_controls.py": "registered on the layer before F; run again on the corrected "
                                                     "layer (its report: reports/r728/r727_on_corrected_layer.json)",
    "analysis/r728_current_corpus_pr14_adoption.py": "this round",
    "analysis/r728_pr14_errata.py": "this round's data; its census reads the layer's correction classes",
    "tools/signreader/rescore.py": "rescored here on the three corpora",
}
TAGS = ("v1+v3", "v1+v2")          # the readers whose rescoring tools/signreader/README.md quotes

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


def content(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "r710"}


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


# ---------------------------------------------------------------------------- R727 on another layer

def _r727_cli(corpus: str, outdir: str) -> None:
    """Subprocess entry point: R727's module, unchanged, with its Linear A input and that input's pin pointed at
    `corpus` and its outputs at `outdir`. Every other pin is checked as registered."""
    corpus_p, out = Path(corpus), Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    m = _load("r727_for_r728", "analysis/r727_davis_syllabotactic_controls.py")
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
    m = _load("r727_probe_for_r728", "analysis/r727_davis_syllabotactic_controls.py")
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
    rs = _load("rescore_for_r728", "tools/signreader/rescore.py")
    files = {tag: rs.WORK / "results" / f"reader_eval_{tag}.json" for tag in TAGS}
    if not all(p.exists() for p in files.values()):
        return None
    data = {name: json.loads(Path(p).read_text(encoding="utf-8")) for name, p in corpora.items()}
    out, docs = {"readers": {}}, set()
    for tag, path in files.items():
        ev = json.loads(path.read_text(encoding="utf-8"))
        out["readers"][tag] = {name: rs.rescore(ev, d) for name, d in data.items()}
        docs |= set(ev["held_out_docs"])
    gold = {d: [rs.sc.gold_tokens(d, data[c]) for c in ("pre_r728", "current")] for d in sorted(docs)}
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


# ---------------------------------------------------------------------------- main

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r728", "analysis/r710_current_corpus.py")
    r728 = r710.r728
    prev_out = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    w("=" * 78)
    w("R728 -- THE PR #14 READING CORRECTIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    if sha(CURRENT) != POST_R728_SHA:
        raise SystemExit("the current corpus has moved on since R728 (R729 added step G): R728's layers rebuild with "
                         "R710's build(with_r729=False), and its committed outputs stand")
    after = r710.build(with_r729=False)[1]
    before = r710.build(with_r728=False)[1]
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r728.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R728_SHA, "the pre-R728 layer does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if content(after[r]) != content(before[r]))
    annotated = sorted(r for r in after if after[r].get("r710") != before[r].get("r710"))
    assert changed == sorted(r728.TEXT), changed
    assert annotated == sorted(set(changed) | set(r728.OPEN_VARIANTS) | set(r728.FLAGS)), annotated
    w(f"LAYER    step F adopted: {manifest['corrections'].get('F')} corrections in {len(changed)} records "
      f"({', '.join(changed)})")
    w(f"         annotated only: MA4a (open variant 53 / 63); flag on KNZg57b; R654's open variant on PE1 stays")
    w(f"         current corpus sha256 {PRE_R728_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R728 layer rebuilds "
      f"byte for byte without step F)")
    w()
    # --- the KU-RO / KI-RO rounds in R712's sandbox
    corpora = {"baseline": BASELINE, "pre_r728": pre, "current": CURRENT}
    runs, same_text, text_diff = {}, {}, {}
    for rnd, script in SCRIPTS.items():
        texts = {tag: sandbox_run(script, path, tag) for tag, path in corpora.items()}
        runs[rnd] = {tag: parse(rnd, t) for tag, t in texts.items()}
        same_text[rnd] = texts["pre_r728"] == texts["current"]
        if not same_text[rnd]:
            a, b = texts["pre_r728"].splitlines(), texts["current"].splitlines()
            text_diff[rnd] = {"before": [x.strip() for x in a if x not in b][:5],
                              "after": [x.strip() for x in b if x not in a][:5]}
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
    w("  results file identical on the layer before F and the corrected layer: "
      + ", ".join(f"{k.upper()} {'yes' if v else 'NO'}" for k, v in same_text.items()))
    for rnd, d in text_diff.items():
        for x, y in zip(d["before"], d["after"]):
            w(f"    {rnd.upper()}: '{x}' -> '{y}'")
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
    for rnd, m in num_moved.items():
        for p, (a, b) in list(m["values"].items())[:4]:
            w(f"           {rnd} {p}: {a if a is None else f'{a:.4g}'} -> {b if b is None else f'{b:.4g}'}")
    lex_old, lex_new = prev["r711"]["lexicons_r705"], next(r.get("lexicons") for r in r711["rows"] if r["round"] == "r705")
    w(f"         R705 Linear A lexicon on the current corpus: {lex_old['current']['LA_types']} types / "
      f"{lex_old['current']['LA_tokens']} tokens -> {lex_new['current']['LA_types']} / {lex_new['current']['LA_tokens']}")
    diag_old, diag_new = prev["r711"]["post_hoc_r703"], r711["post_hoc_r703"]
    w(f"         R703 post-hoc diagnostic: labels equal the baseline's {diag_old['labels_equal']} -> "
      f"{diag_new['labels_equal']}; L4 pairs unchanged: {diag_old['pk_pairs'] == diag_new['pk_pairs']}")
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
    # --- R727 on the corrected layer
    r727_old = json.loads(R727_REPORT.read_text(encoding="utf-8"))
    rep = r727_rerun(CURRENT)
    if rep is not None:
        cmp727 = r727_compare(r727_old, rep)
        OUT_R727.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        cmp727 = prev_out.get("r727")
        w("R727     local inputs absent: the committed comparison is carried forward")
    if cmp727:
        w(f"R727     on the corrected layer (registered on the layer before F): verdict A {cmp727['verdict_A'][0]} -> "
          f"{cmp727['verdict_A'][1]}; verdict B {cmp727['verdict_B'][0]} -> {cmp727['verdict_B'][1]}; qualifiers "
          f"{cmp727['qualifiers'][0]} -> {cmp727['qualifiers'][1]}")
        w(f"         Linear A reading: {cmp727['census_linear_a'][0]} -> {cmp727['census_linear_a'][1]}; repository "
          f"benchmark pairs {cmp727['repo_LA_pairs'][0]} -> {cmp727['repo_LA_pairs'][1]}")
        w(f"         arms that do not read the Linear A corpus reproduce exactly: {cmp727['linear_a_free_arms_reproduce']}")
        w(f"         rates that move: {cmp727['rates_moved'] or 'none'}")
        for k, v in cmp727["arms_moved"].items():
            a, b = v["before"], v["after"]
            w(f"         {k}: fire {a['fire_present']:.3f} / {a['fire_21']:.3f} -> {b['fire_present']:.3f} / "
              f"{b['fire_21']:.3f}; z_deg >= 2 {a['deg_fire']:.3f} -> {b['deg_fire']:.3f}")
        for k, v in cmp727["stage_c_moved"].items():
            a, b = v["before"], v["after"]
            w(f"         {k}: fire {a['fire_present']:.3f} / {a['fire_21']:.3f} -> {b['fire_present']:.3f} / "
              f"{b['fire_21']:.3f}; z_deg >= 2 {a['deg_fire']:.3f} -> {b['deg_fire']:.3f}")
    w()
    # --- the sign reader's rescoring
    resc = rescore_all({"baseline": BASELINE, "pre_r728": pre, "current": CURRENT})
    if resc is None:
        resc = prev_out.get("rescore")
        w("RESCORE  the stored readings are not on this machine: the committed values are carried forward")
    if resc:
        w(f"RESCORE  held-out documents whose gold moves with F: {sorted(resc['gold_changed']) or 'none'}")
        for tag in TAGS:
            for kind in ("photo", "drawing"):
                vals = [resc["readers"][tag][c]["detected+lm+wb"][kind]["reader"] for c in ("baseline", "pre_r728",
                                                                                           "current")]
                words = " | ".join("%.3f (%d/%d)" % (v["word_recall"], v["word_hits"], v["gold_words"]) for v in vals)
                nums = " | ".join("%.3f (%d/%d)" % (v["numeral_recall"], v["num_matches"], v["gold_nums"]) for v in vals)
                signs = " | ".join("%.3f (%d/%d)" % (v["sign_recall"], v["sign_matches"], v["gold_signs"]) for v in vals)
                w(f"  {tag:<6} {kind:<7} words {words}")
                w(f"                 numerals {nums}; signs {signs}")
        w("  (detected+lm+wb, baseline | current before | current after; tools/signreader/README.md quotes these cells)")
    w()
    cons = consumers()
    w(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): {len(cons['found'])}; "
      f"unclassified: {cons['unclassified'] or 'none'}")
    for f in cons["found"]:
        w(f"  {f}: {CONSUMERS.get(f, 'UNCLASSIFIED')}")
    result = {"round": "r728", "post_hoc": True, "adopted": "r728_pr14_errata", "changed_records": changed,
              "annotated_records": annotated,
              "layer_sha256": {"pre_r728": PRE_R728_SHA, "current": sha(CURRENT)},
              "corrections_F": manifest["corrections"].get("F"), "kuro_kiro_runs": runs,
              "kuro_kiro_results_identical_pre_vs_current": same_text, "kuro_kiro_results_diff": text_diff,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved,
                       "numbers_moved": num_moved, "r705_lexicon_current": [lex_old["current"], lex_new["current"]],
                       "r703_diagnostic_labels_equal": [diag_old["labels_equal"], diag_new["labels_equal"]]},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": moved,
                       "post_hoc_moved": ph_moved},
              "r713": {"moved": x_moved},
              "r714": {"important_results_that_hold": [prev["r714"]["important_results_that_hold"],
                                                       r714["important_results_that_hold"]],
                       "downgraded": [prev["r714"]["downgraded"], r714["downgraded"]], "column_moved": col_moved},
              "r727": cmp727, "rescore": resc, "consumers": cons,
              "input_hashes": {"before_r728.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r728_module": text_sha(ROOT / "analysis" / "r728_pr14_errata.py")}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--r727":
        _r727_cli(sys.argv[2], sys.argv[3])
    else:
        main()
