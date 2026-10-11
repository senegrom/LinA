"""
R716 -- R715'S ERRATA ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES
=====================================================================

Why. R715 recorded errata of the digital baseline and applied nothing:
- erased text kept live in seven records;
- four misread numerals, three of them totals.
At the user's go-ahead this round adopts them. R710's build gains step E, and the current corpus
(data/corpus_current/linear_a_current.json) is regenerated. The baseline stays frozen.

What is re-run.
- Everything pinned to the current corpus is regenerated on the corrected layer:
  - R711, the programme's verdict rounds;
  - R712, the synopsis claims;
  - R713, the inventory corrections;
  - R714's corrections column (analysis/r714_round_inventory.py --refresh-corrections).
- The KU-RO and KI-RO rounds that read the corrected numbers but are not among R712's claims (R397, R459, R533,
  R558) run in R712's sandbox on three corpora:
  - the baseline;
  - the current corpus as it stood before this round (R710 without step E, rebuilt byte for byte);
  - the corrected layer.
  This script parses their outputs, reports what moves, and compares R711-R713 with their values before
  (reports/r716/before_r716.json, taken from the reports committed at aeb8a83).

Claim ceiling. Bookkeeping of a data correction and of the re-runs it forces. The corrections are R715's, each sourced
to GORILA's page or to Younger's transcription. No reading, value, name or affiliation. Post hoc: nothing in this
round was pre-registered.
Usage: r716_current_corpus_r715_adoption.py (sandbox runs are cached under LINA_R716_RUNS, default
data/intake/local/r716_runs, which is gitignored).
Since R728 (step F) the current corpus is no longer the layer this round produced. Both of its layers still rebuild byte
for byte (R710 without step F, with and without step E), and its committed outputs stand; the round does not run again,
because R711-R713 now describe the later layer.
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
OUT_DIR = ROOT / "reports" / "r716"
BEFORE = OUT_DIR / "before_r716.json"
OUT_JSON = OUT_DIR / "current_corpus_adoption.json"
OUT_RESULTS = ROOT / "analysis" / "r716_current_corpus_r715_adoption_results.txt"
RUNS = Path(os.environ.get("LINA_R716_RUNS", ROOT / "data" / "intake" / "local" / "r716_runs"))
PRE_R716_SHA = "3bc21e1c619990d28a069272ca315b2d2e2ac44947bd13fce8cc3e9e752d129c"   # the layer committed at aeb8a83
POST_R716_SHA = "7ad438c9bd208758b3e146cad9652dffc8f7d306db6d71704691f364cdcb3fdc"  # R716's layer (with R717's TY 2)
SCRIPTS = {"r397": "r397_gra_arithmetic_verification.py", "r459": "r459_total_hierarchy_arithmetic.py",
           "r533": "r533_archive_flow_reconciliation.py", "r558": "r558_kiro_debtor_prosopography.py"}

# what each run reports that R715's numbers can move (parsed from the round's own results file)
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


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    r710 = _load("r710_for_r716", "analysis/r710_current_corpus.py")
    w("=" * 78)
    w("R716 -- R715'S ERRATA ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES")
    w("=" * 78)
    w()
    if sha(CURRENT) != POST_R716_SHA:
        raise SystemExit("the current corpus has moved on since R716 (R728 added step F): R716's layers rebuild with "
                         "R710's build(with_r728=False), and its committed outputs stand")
    after = r710.build(with_r728=False)[1]
    before = r710.build(with_r715=False, with_r728=False)[1]
    assert layer_text(after) == CURRENT.read_text(encoding="utf-8"), "the committed layer is not R710's build"
    pre = RUNS / "linear_a_current_pre_r716.json"
    pre.write_text(layer_text(before), encoding="utf-8", newline="\n")
    assert sha(pre) == PRE_R716_SHA, "the pre-R716 layer does not rebuild byte for byte"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    changed = sorted(r for r in after if after[r] != before[r])
    w(f"LAYER    step E adopted: {manifest['corrections'].get('E')} corrections in {len(changed)} records "
      f"({', '.join(changed)})")
    w(f"         current corpus sha256 {PRE_R716_SHA[:16]}... -> {sha(CURRENT)[:16]}... (the pre-R716 layer rebuilds "
      f"byte for byte without step E)")
    w()
    corpora = {"baseline": BASELINE, "pre_r716": pre, "current": CURRENT}
    runs = {}
    for rnd, script in SCRIPTS.items():
        runs[rnd] = {tag: parse(rnd, sandbox_run(script, path, tag)) for tag, path in corpora.items()}
    w("KU-RO / KI-RO ROUNDS on baseline | current before | current after:")
    r397 = runs["r397"]
    w("  R397 closure rate: " + " | ".join(f"{v['closure'][0]}% ({v['closure'][1]}/{v['closure'][2]})"
                                          for v in r397.values()))
    r459 = runs["r459"]
    w("  R459 closing sections: " + " | ".join(f"{v['closing_sections'][0]}/{v['closing_sections'][1]} = "
                                               f"{v['closing_sections'][2]}%" for v in r459.values())
      + "   (full / half / int: " + " | ".join("/".join(v["closure_full_half_int"]) for v in r459.values()) + ")")
    w("  R459 HT127b (sum, KU-RO, residual, status): " + " | ".join(" ".join(v["HT127b"]) for v in r459.values()))
    w("  R459 HT131b PO-TO-KU-RO: " + " | ".join(v["HT131b_potokuro"][0] for v in r459.values()))
    r533 = runs["r533"]
    w("  R533 KI-RO vs KU-RO medians and p: " + " | ".join(
        f"{v['kiro_median'][1]} vs {v['kuro_median'][1]}, p {v['kiro_vs_kuro'][1]}" for v in r533.values())
      + "; mass ratio " + " | ".join(v["mass_ratio"][0] for v in r533.values()))
    r558 = runs["r558"]
    w("  R558 HT34 KI-RO: " + " | ".join(v["HT34_kiro"][0] for v in r558.values())
      + "; verdict (e) unchanged: " + str(len({v["verdict_e"][0] for v in r558.values()}) == 1))
    w()
    # --- R711-R713 before and after
    prev = json.loads(BEFORE.read_text(encoding="utf-8"))
    r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
    r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
    r713 = json.loads((ROOT / "reports" / "r713" / "inventory_corrections.json").read_text(encoding="utf-8"))
    lab_now = {r["round"]: r["labels_current"] for r in r711["rows"]}
    lab_moved = sorted(k for k, v in lab_now.items() if prev["r711"]["labels_current"].get(k) != v)
    w(f"R711     verdict {prev['r711']['verdict']} -> {r711['verdict']}; rounds whose current-corpus labels move: "
      f"{lab_moved or 'none'}")
    moved = {}
    for row in r712["rows"]:
        old = prev["r712"]["claims"].get(row["id"], {})
        if old.get("status") != row["status"] or old.get("current") != row["current"]:
            moved[row["id"]] = {"status": [old.get("status"), row["status"]], "current": [old.get("current"),
                                                                                           row["current"]]}
    w(f"R712     verdict {prev['r712']['verdict']} -> {r712['verdict']}; claims that move: {len(moved)}")
    for cid, m in moved.items():
        w(f"  {cid}: {m['status'][0]} -> {m['status'][1]}; {m['current'][0]} -> {m['current'][1]}")
    x_moved = {k: [prev["r713"][k], v] for k, v in (("X1_w_findspot_0", r713["X1"]["w_findspot_0"]),
                                                    ("X2_current", r713["X2"]["current"]),
                                                    ("X3_current", r713["X3"]["current"])) if prev["r713"][k] != v}
    w(f"R713     re-runs that move: {sorted(x_moved) or 'none'}")
    for k, (a, b) in x_moved.items():
        w(f"  {k}: {a} -> {b}")
    result = {"round": "r716", "post_hoc": True, "adopted": "r715", "changed_records": changed,
              "layer_sha256": {"pre_r716": PRE_R716_SHA, "current": sha(CURRENT)},
              "corrections_E": manifest["corrections"].get("E"), "kuro_kiro_runs": runs,
              "r711": {"verdict": [prev["r711"]["verdict"], r711["verdict"]], "labels_moved": lab_moved},
              "r712": {"verdict": [prev["r712"]["verdict"], r712["verdict"]], "claims_moved": moved},
              "r713": {"moved": x_moved},
              "input_hashes": {"before_r716.json": text_sha(BEFORE), "manifest": text_sha(MANIFEST),
                               "r715_module": text_sha(ROOT / "analysis" / "r715_reader_collation_errata.py")}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
