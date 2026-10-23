"""
R711 -- THE PROGRAMME'S VERDICTS ON THE CURRENT CORPUS
======================================================

Question. R710 materialised every adopted correction as the current corpus (data/corpus_current/linear_a_current.json):
R709's illegible-sign splits, erased text, monogram and sign-label errata, R654's metadata changes and its one
edition-anchored decision, and the damage that the baseline records only in the glyph field, now written into the
transliteration (711 tokens). R709 re-ran the verdict-bearing rounds on its errata alone (overlay O1). Do the
programme's verdicts hold when every correction is applied at once?

Pre-registered design (written before any current-corpus run was scored):
  Rounds: R709's seventeen -- every round from R687 to R707 that reads the Linear A word list and records a verdict:
    R687 R689 R690 R692 R693 R694 R695 R696 R697 R698 R699 R701 R703 R704 R705 R706 R707.
  Runs: each round with its own code, seeds, permutation counts and verdict rule, in a fresh interpreter, on the
    baseline and on the current corpus, through R709's harness (outputs go to a temporary directory; nothing committed
    is touched). A round that reads another round's committed JSON reads that round's current-corpus result on the
    current corpus (R704 <- R701; R707 <- R690, R687), as in R709.
  Hash seeds: PYTHONHASHSEED 0 for every round; 0, 1 and 2 for the seven rounds whose numbers R709 found to depend on
    the string-hash order (R692 R693 R697 R701 R704 R705 R706). Baseline and current runs of a draw share its seed,
    so they differ only by the data.
  Reproduction check: a hash-order-independent round's baseline run must reproduce its committed JSON (hash fields
    excepted); a hash-order-dependent round's baseline labels must equal its committed labels on every draw.
  Compatibility: a round that cannot run on the current corpus is reported as RUN_FAIL with its error.
  R705 reads transliterations without the glyph-field damage check; on the current corpus the damage is in the
  transliteration, so its lexicon shrinks as on R709's descriptive overlay O2. Its labels are compared like the others.
Verdict rule (mechanical):
  REPRODUCTION_FAIL                    any reproduction check fails;
  CURRENT_CORPUS_RUN_FAIL              otherwise, any round fails to run on the current corpus;
  CURRENT_CORPUS_VERDICTS_CHANGED      otherwise, any round's verdict / outcome labels differ between the baseline and
                                       the current corpus on any draw;
  CURRENT_CORPUS_VERDICTS_UNCHANGED    otherwise.
  p-values and powers that move (seed 0) are reported; they do not enter the verdict.

POST-HOC DIAGNOSTIC (written after R703 failed to run on the current corpus; it does not alter the verdict).
  R703 asserts that the six word pairs of its PK Za 11 / PK Za 12 alignment (lead L4) occur as clean words. On the
  current corpus several carry the damage the glyph field records. The diagnostic runs R703 on the current corpus
  under PYTHONHASHSEED 0 with only L4's check replaced: each aligned word is looked up by its legible signs, and the
  aligned pairs are listed as the current corpus writes them, with the damage marks. It reports whether R703's
  seven status labels equal the baseline's, and where the damage falls in L4's variants.

Claim ceiling. Re-runs of existing statistics on a corrected data layer. No reading, value, name or affiliation. A
verdict that holds is one the corrections do not overturn; that does not make it true.
Standard library only; deterministic (every run uses its round's fixed seeds and a fixed string-hash seed).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r709 = _load("r709_for_r711", "analysis/r709_plate_collation_errata.py")

BASELINE = r709.CORPUS
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
R709_JSON = ROOT / "reports" / "r709" / "plate_collation_errata.json"
R710_MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
OUT_DIR = ROOT / "reports" / "r711"
OUT_JSON = OUT_DIR / "current_corpus_reruns.json"
OUT_TSV = OUT_DIR / "reruns.tsv"
OUT_RESULTS = ROOT / "analysis" / "r711_current_corpus_reruns_results.txt"
ROUNDS = [rnd for rnd, _ in r709.RERUN_ROUNDS]
HASH_DEPENDENT = ("r692", "r693", "r697", "r701", "r704", "r705", "r706")
DEPENDENT_SEEDS = (0, 1, 2)
PARALLEL = 3
HARNESS = 1  # bump when the re-run semantics change, so committed rows are not carried forward

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    """sha256 with CRLF read as LF, so a fingerprint is the same on every checkout (git's autocrlf rewrites the line
    endings of text files)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def seeds_of(rnd: str) -> tuple:
    return DEPENDENT_SEEDS if rnd in HASH_DEPENDENT else (0,)


def fingerprint() -> str:
    """Everything the re-runs depend on: both corpora, R709's harness, every round's source and committed JSON, the
    Linear B inputs, the seed plan. Unchanged -> the committed rows are carried forward (the runs are deterministic)."""
    parts = [text_sha(BASELINE), text_sha(CURRENT), text_sha(ROOT / "analysis" / "r709_plate_collation_errata.py")]
    for rnd, rel in r709.RERUN_ROUNDS:
        parts += [rnd, text_sha(ROOT / rel), text_sha(r709.committed_json_path(rnd)), str(seeds_of(rnd))]
    for p in sorted((ROOT / "data" / "external" / "zolden").glob("*.tsv")):
        parts.append(text_sha(p))
    parts += [f"harness={HARNESS}", json.dumps(r709.DEPENDS, sort_keys=True)]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def rel_error(err: str) -> str:
    """A run's traceback with the checkout's absolute path cut off before analysis/ or tools/, so that the report does
    not depend on where the repository lives (R732)."""
    return re.sub(r'File "[^"]*?[\\/](analysis|tools)[\\/]', r'File "\1/', err)


def run_jobs(jobs: list[tuple], tmp: Path, paths: dict) -> dict:
    """R709's job runner, except that a failed run is recorded ({'error': ...}) instead of stopping the batch. Jobs
    are (round, tag, seed, patches); tag 'raw' is the baseline. The job cache and its keys are R709's, so baseline runs
    R709 already made are reused."""
    cache_path = r709.RERUN_TMP_PARENT / "jobs_cache.json"
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    corpus_hash = {tag: sha256(p) for tag, p in paths.items()}
    rels = dict(r709.RERUN_ROUNDS)

    def key_of(rnd, tag, seed, patches):  # identical to R709's key
        return "|".join([rnd, tag, str(seed), corpus_hash.get(tag, "baseline"), sha256(BASELINE),
                         sha256(ROOT / rels[rnd]), f"harness={r709.HARNESS_VERSION}"]
                        + [f"{a}={sha256(p)}" for a, p in sorted(patches.items())])

    done, pending, running = {}, [], []
    for job in jobs:
        k = key_of(*job)
        if k in cache:
            done[job[:3]] = cache[k]
        else:
            pending.append(job)
    while pending or running:
        while pending and len(running) < PARALLEL:
            rnd, tag, seed, patches = pending.pop(0)
            dest = tmp / f"{rnd}_{tag}_{seed}.json"
            env = dict(os.environ, PYTHONHASHSEED=str(seed))
            cmd = [sys.executable, "-X", "utf8", str(ROOT / "analysis" / "r709_plate_collation_errata.py"), "--single",
                   rnd, f"{tag}{seed}", "-" if tag == "raw" else str(paths[tag]), str(dest)] \
                + [f"{a}={p}" for a, p in patches.items()]
            proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            running.append((proc, (rnd, tag, seed, patches), dest))
        time.sleep(2)
        for item in list(running):
            proc, job, dest = item
            if proc.poll() is None:
                continue
            running.remove(item)
            err = proc.stderr.read().decode("utf-8", "replace")
            if proc.returncode != 0:  # progress lines go to stdout only: the results file stays deterministic
                done[job[:3]] = {"error": err[-2000:]}
                print(f"    [job] {job[0]} {job[1]} seed {job[2]}: FAILED", flush=True)
                continue
            res = json.loads(dest.read_text(encoding="utf-8"))
            done[job[:3]] = res
            cache[key_of(*job)] = res
            cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            print(f"    [job] {job[0]} {job[1]} seed {job[2]}: {res['seconds']:.0f} s", flush=True)
    return done


def execute() -> dict:
    r709.RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    paths = {"cur": CURRENT}
    with tempfile.TemporaryDirectory(dir=r709.RERUN_TMP_PARENT) as td:
        tmp = Path(td)
        jobs = []
        for rnd in ROUNDS:
            for s in seeds_of(rnd):
                jobs.append((rnd, "raw", s, {}))
                if rnd not in r709.DEPENDS:
                    jobs.append((rnd, "cur", s, {}))
        done = run_jobs(jobs, tmp, paths)
        jobs_b = []
        for rnd, deps in r709.DEPENDS.items():
            for s in seeds_of(rnd):
                patches, failed = {}, None
                for attr, dep in deps:
                    res = done.get((dep, "cur", s))
                    if res is None or "error" in res:
                        failed = dep
                        break
                    p = tmp / f"{dep}_cur_{s}_for_{rnd}.json"
                    p.write_text(json.dumps(res["result"], ensure_ascii=False), encoding="utf-8")
                    patches[attr] = p
                if failed:
                    done[(rnd, "cur", s)] = {"error": f"dependency {failed} failed on the current corpus"}
                else:
                    jobs_b.append((rnd, "cur", s, patches))
        done.update(run_jobs(jobs_b, tmp, paths))
    return done


def build_rows(done: dict) -> list[dict]:
    rows = []
    for rnd in ROUNDS:
        seeds = seeds_of(rnd)
        pub = json.loads(r709.committed_json_path(rnd).read_text(encoding="utf-8"))
        committed = r709.labels_of(pub)
        raw = [done[(rnd, "raw", s)] for s in seeds]
        cur = [done[(rnd, "cur", s)] for s in seeds]
        raw_err = [s for s, r in zip(seeds, raw) if "error" in r]
        if raw_err:
            reproduced, mismatches = False, [f"baseline run failed (seed {s})" for s in raw_err]
        elif rnd in HASH_DEPENDENT:
            bad = [s for s, r in zip(seeds, raw) if r["labels"] != committed]
            reproduced, mismatches = not bad, [f"labels differ from the committed labels (seed {s})" for s in bad]
        else:
            mismatches = r709.deep_diff(raw[0]["result"], pub)
            reproduced = not mismatches
        run_fail = {s: rel_error(c["error"])[-600:] for s, c in zip(seeds, cur) if "error" in c}
        changed = [s for s, r, c in zip(seeds, raw, cur) if "error" not in r and "error" not in c
                   and r["labels"] != c["labels"]]
        ok0 = "error" not in raw[0] and "error" not in cur[0]
        moved = r709.numeric_changes(raw[0]["result"], cur[0]["result"]) if ok0 else []
        row = {"round": rnd, "seeds": list(seeds), "reproduced": reproduced, "mismatches": mismatches[:10],
               "run_fail": run_fail, "labels_committed": committed,
               "labels_baseline": [r.get("labels") for r in raw], "labels_current": [c.get("labels") for c in cur],
               "labels_changed_on_seeds": changed, "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
               "n_moved": len(moved)}
        if rnd == "r705" and ok0:
            row["lexicons"] = {"baseline": raw[0]["result"].get("lexicons"), "current": cur[0]["result"].get("lexicons")}
        rows.append(row)
    return rows


R703_REL = "analysis/r703_reading_leads_audit.py"


def legible(token: str) -> str:
    """A token's legible signs: damage marks removed, illegible signs dropped ('A-[?]-NE' -> 'A-NE')."""
    t = token[1:] if token.startswith("]") else token
    t = t[:-1] if t.endswith("[") else t
    return "-".join(p for p in t.split("-") if p != "[?]")


def damage_sites(token) -> list[str]:
    if token is None:
        return ["missing"]
    return ([s for s, hit in (("left", token.startswith("]")), ("right", token.endswith("[")),
                              ("interior", "[?]" in token)) if hit])


def _r703_stand_in(r703):
    """POST-HOC stand-in for R703's lead_pk: the aligned words looked up by their legible signs and reported as the
    current corpus writes them, instead of asserting that they occur as clean words."""
    def lead_pk(d):
        rows = []
        for a, b, conf in r703.PK_ALIGNMENT:
            cur = {rec: next((t for t in d[rec]["transliteratedWords"] if legible(t) == word), None)
                   for rec, word in (("PKZa11", a), ("PKZa12", b))}
            rows.append({"PKZa11": a, "PKZa12": b, "confidence": conf, **r703.edit_location(a, b),
                         "current_PKZa11": cur["PKZa11"], "current_PKZa12": cur["PKZa12"],
                         "damage_PKZa11": damage_sites(cur["PKZa11"]), "damage_PKZa12": damage_sites(cur["PKZa12"])})
        return {"aligned": rows, "status": "OBSERVATION", "post_hoc_stand_in": True}
    return lead_pk


def _r703_diagnostic_cli(out_path: str) -> None:
    """Subprocess entry point (run under PYTHONHASHSEED 0): R703 on the current corpus with the L4 stand-in."""
    r703 = _load("r703_for_r711", R703_REL)
    with tempfile.TemporaryDirectory(dir=r709.RERUN_TMP_PARENT) as td:
        res, _, _ = r709.run_round("r711diag0", R703_REL, CURRENT, Path(td), {"lead_pk": _r703_stand_in(r703)})
    Path(out_path).write_text(json.dumps({"labels": r709.labels_of(res), "result": res}, ensure_ascii=False),
                              encoding="utf-8")


def r703_diagnostic(rows: list[dict]) -> dict:
    r709.RERUN_TMP_PARENT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=r709.RERUN_TMP_PARENT) as td:
        out = Path(td) / "r703_diag.json"
        env = dict(os.environ, PYTHONHASHSEED="0")
        proc = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--r703-diagnostic", str(out)],
                              cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            return {"error": proc.stderr[-2000:]}
        diag = json.loads(out.read_text(encoding="utf-8"))
    base_row = next(r for r in rows if r["round"] == "r703")
    committed = json.loads(r709.committed_json_path("r703").read_text(encoding="utf-8"))  # its baseline re-run reproduced it
    moved = r709.numeric_changes(committed, diag["result"])
    pairs = diag["result"]["L4_pk_two_witness"]["aligned"]
    return {"labels_baseline": base_row["labels_baseline"][0], "labels_current": diag["labels"],
            "labels_equal": diag["labels"] == base_row["labels_baseline"][0], "committed_labels": r709.labels_of(committed),
            "moved_p_or_power": [[p, a, b] for p, a, b in moved[:40]],
            "pk_pairs": [{k: p[k] for k in ("PKZa11", "PKZa12", "confidence", "where", "differs", "current_PKZa11",
                                            "current_PKZa12", "damage_PKZa11", "damage_PKZa12")} for p in pairs]}


def short(labels) -> str:
    if labels is None:
        return "-"
    return json.dumps({k: (v if not isinstance(v, dict) else
                           f"{sum(1 for x in v.values() if x == 'DETECTED')} of {len(v)} DETECTED"
                           if all(x in ('DETECTED', 'NOT_DETECTED') for x in v.values()) else v)
                       for k, v in labels.items()}, ensure_ascii=False)


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R711 -- THE PROGRAMME'S VERDICTS ON THE CURRENT CORPUS")
    w("=" * 78)
    w()
    w("CLAIM CEILING: re-runs of existing statistics on a corrected data layer; no reading, value, name or")
    w("affiliation. A verdict that holds is one the corrections do not overturn; that does not make it true.")
    w()
    audit_keys = sorted(json.loads(R709_JSON.read_text(encoding="utf-8")).get("hash_order_audit", {}))
    assert audit_keys == sorted(HASH_DEPENDENT), f"R709's hash-order audit lists {audit_keys}"
    manifest = json.loads(R710_MANIFEST.read_text(encoding="utf-8"))
    assert manifest["outputs"]["linear_a_current.json"] == sha256(CURRENT), "current corpus differs from R710's manifest"
    assert manifest["inputs"]["baseline"] == sha256(BASELINE)
    w("DATA")
    w(f"  baseline {BASELINE.relative_to(ROOT).as_posix()}  sha256 {sha256(BASELINE)[:16]}...")
    w(f"  current  {CURRENT.relative_to(ROOT).as_posix()}  sha256 {sha256(CURRENT)[:16]}... (R710)")
    w(f"  R710 changes: {sum(manifest['corrections'].values())} in {manifest['changed_records']} of "
      f"{manifest['records']} records (" + ", ".join(f"{k} {v}" for k, v in manifest["corrections"].items()) + ")")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    fp = fingerprint()
    carried = prev.get("fingerprint") == fp and [r["round"] for r in prev.get("rows", [])] == ROUNDS
    w("RE-RUNS (own code, seeds, permutation counts and verdict rules; PYTHONHASHSEED 0, and 0-2 for "
      + " ".join(HASH_DEPENDENT) + ")")
    if carried:
        w(f"  inputs unchanged (fingerprint {fp[:16]}...): the committed rows are carried forward")
        rows = prev["rows"]
        for r in rows:                          # rows committed before R732 still hold the checkout's absolute path
            r["run_fail"] = {s: rel_error(e) for s, e in r["run_fail"].items()}
    else:
        rows = build_rows(execute())
    repro_bad = [r["round"] for r in rows if not r["reproduced"]]
    run_fail = [r["round"] for r in rows if r["run_fail"]]
    changed = [r["round"] for r in rows if r["labels_changed_on_seeds"]]
    for r in rows:
        state = ("RUN_FAIL" if r["run_fail"] else
                 f"CHANGED on seed(s) {r['labels_changed_on_seeds']}" if r["labels_changed_on_seeds"] else "holds")
        w(f"  {r['round']}: seeds {r['seeds']}; reproduced={'yes' if r['reproduced'] else 'NO'}; {state}")
        w(f"      baseline {short(r['labels_baseline'][0])}")
        if r["labels_changed_on_seeds"] or r["run_fail"]:
            for s, c in zip(r["seeds"], r["labels_current"]):
                w(f"      current (seed {s}) {short(c)}")
        for s, e in r["run_fail"].items():
            w(f"      error (seed {s}): {e.strip().splitlines()[-1] if e.strip() else e}")
        for p, a, b in r["moved_p_or_power"][:6]:
            w(f"      {p}: {a:.4g} -> {b:.4g}")
    lex = next((r.get("lexicons") for r in rows if r["round"] == "r705" and r.get("lexicons")), None)
    if lex and lex.get("baseline") and lex.get("current"):
        w(f"  R705 Linear A lexicon: baseline {lex['baseline'].get('LA_types')} types / {lex['baseline'].get('LA_tokens')} "
          f"tokens; current {lex['current'].get('LA_types')} types / {lex['current'].get('LA_tokens')} tokens")
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("round\tseeds\treproduced\trun_fail\tlabels_changed_on_seeds\tlabels_baseline_seed0\t"
                 "labels_current_seed0\tp_or_power_values_moved\n")
        for r in rows:
            fh.write(f"{r['round']}\t{','.join(map(str, r['seeds']))}\t{'yes' if r['reproduced'] else 'NO'}\t"
                     f"{'yes' if r['run_fail'] else 'no'}\t{','.join(map(str, r['labels_changed_on_seeds'])) or '-'}\t"
                     f"{json.dumps(r['labels_baseline'][0], ensure_ascii=False)}\t"
                     f"{json.dumps(r['labels_current'][0], ensure_ascii=False)}\t{r['n_moved']}\n")
    w()
    verdict = ("REPRODUCTION_FAIL" if repro_bad else "CURRENT_CORPUS_RUN_FAIL" if run_fail else
               "CURRENT_CORPUS_VERDICTS_CHANGED" if changed else "CURRENT_CORPUS_VERDICTS_UNCHANGED")
    listed = repro_bad or run_fail or changed
    w("VERDICT")
    w(f"  {verdict}" + (f": {', '.join(listed)}" if listed else ""))
    w("  rule: REPRODUCTION_FAIL if a baseline re-run fails its reproduction check; RUN_FAIL if a round cannot run on")
    w("        the current corpus; CHANGED iff any round's labels differ between the corpora on any draw; else UNCHANGED.")
    w()
    diag = None
    if "r703" in run_fail and not repro_bad:
        diag = prev.get("post_hoc_r703") if carried and prev.get("post_hoc_r703") else r703_diagnostic(rows)
        w("POST-HOC DIAGNOSTIC (written after R703 failed to run on the current corpus; it does not alter the verdict)")
        if "error" in diag:
            w(f"  the diagnostic run failed: {diag['error'].strip().splitlines()[-1]}")
        else:
            w(f"  R703 with only L4's word check replaced runs on the current corpus; its seven status labels "
              f"{'equal' if diag['labels_equal'] else 'DIFFER FROM'} the baseline's")
            if not diag["labels_equal"]:
                w(f"      baseline {short(diag['labels_baseline'])}")
                w(f"      current  {short(diag['labels_current'])}")
            for p, a, b in diag["moved_p_or_power"][:8]:
                w(f"      {p}: {a:.4g} -> {b:.4g}")
            w("  L4 (PK Za 11 / PK Za 12 aligned), as the current corpus writes the words:")
            for p in diag["pk_pairs"]:
                d11, d12 = ",".join(p["damage_PKZa11"]) or "-", ",".join(p["damage_PKZa12"]) or "-"
                w(f"    {p['PKZa11']:<18} ~ {p['PKZa12']:<18} variant {p['where']:<11} | now {p['current_PKZa11'] or '?'}"
                  f" ~ {p['current_PKZa12'] or '?'} (damage {d11} / {d12}) [{p['confidence'].split(':')[0]}]")
        w()
    hashes = {"baseline": sha256(BASELINE), "current": sha256(CURRENT)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r711", "rounds": ROUNDS, "hash_dependent": list(HASH_DEPENDENT),
              "dependent_seeds": list(DEPENDENT_SEEDS), "r710_corrections": manifest["corrections"],
              "fingerprint": fp, "carried_forward": carried, "rows": rows, "reproduction_failures": repro_bad,
              "run_failures": run_fail, "changed": changed, "verdict": verdict, "post_hoc_r703": diag,
              "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "--r703-diagnostic":
        _r703_diagnostic_cli(sys.argv[2])
    else:
        main()
