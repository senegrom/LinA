"""R733: R525's entry-ordering tests with a notation-aware parser (docs/R733_R525_NOTATION_REGISTRATION.md, the six
tests its Tests section registers). The registration's text is pinned and was committed before the script; the
script's constants, damage predicates, input pins and printed readings are the registration's; the arms' pools equal
the original's on the baseline, PC2 holds at the pool level and the engine replays R525's stream (the cheap controls;
the gates' own-stream runs stay in the script, and the report records those gates as passed); the transcript is the
report rendered; every call, status, label, qualifier and the verdict recomputes from the report's values, the gates'
records included; no machine path is in the outputs. No test scores a target: the script's guard refuses R731's and
R732's layers outside the registered run, by name and by their bytes.
Beyond the six, by the repository's convention since R721: the committed script is the code the run recorded.
Tests 3, 4 and 6, test 5's report check and the script check read the registered run's committed outputs and skip until
reports/r733/notation_retest.json exists. For development, LINA_R733_TEST_OUTPUTS points them at the folder of a
--synthetic run's outputs (the run cache's synthetic_run) instead."""
import ast
import functools
import hashlib
import importlib.util
import itertools
import json
import math
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r733_r525_notation_retest.py"
DOC = "docs/R733_R525_NOTATION_REGISTRATION.md"
DOC_SHA256_LF = "c35ae8513d0ed4375cf365121b46ee6619af49be5941c08c7351f261486a1dde"   # as committed in 36f22b1
LACUNA = "\U0001076B"
PARSERS = ("original", "L", "LB")
ARMS = ("L", "LB")
TESTS = ("H1", "H2", "H2_hoisted", "H4", "H3")
LABELLED = ("H1", "H2", "H4", "H3")
COMMITTED = {"H1": "REJECTED", "H2": "SUPPORTED", "H3": "UNDETERMINED", "H4": "UNDETERMINED"}
R712_ON_R732 = {"H1": "REJECTED", "H2": "UNDETERMINED", "H3": "UNDETERMINED", "H4": "REJECTED"}
R732_FRESH = {"nperm": 100000, "seeds": {"H2": 7320002, "H4": 7320004}}
CONTROL_RUNS = sorted([f"pc1_baseline_{p}_results.txt" for p in PARSERS]
                      + [f"pc2_{m}_synthetic_{p}_results.txt" for m in ("L", "B") for p in PARSERS])
GATE_RUNS = sorted(CONTROL_RUNS + [f"{r}_original_results.txt" for r in ("r731", "r732")])   # PC1, PC2 and G6
R525_RUNS = sorted([f"pc1_baseline_{p}_results.txt" for p in PARSERS]
                   + [f"pc2_{m}_synthetic_{p}_results.txt" for m in ("L", "B") for p in PARSERS]
                   + [f"{r}_{p}_results.txt" for r in ("r731", "r732") for p in PARSERS] + ["baseline_A1_results.txt"])
# what only a run that reached a verdict holds (a stopped or unfinished run holds none of it)
VERDICT_KEYS = ("states", "labels", "labels_printed", "label_statuses", "original_statuses", "qualifiers",
                "r731_question", "own_stream_position_effects", "own_stream_vs_fresh", "holds_by_starvation", "A1",
                "A2")
SKIP = ("reports/r733/notation_retest.json does not exist yet: the registered run writes it (tests 3, 4 and 6, test 5's "
        "report check and the script check read the committed outputs)")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@functools.lru_cache(maxsize=1)
def _mod():
    return _load("r733_notation_retest_test", SCRIPT)


def _lf_sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.strip()


def _doc():
    return (ROOT / DOC).read_text(encoding="utf-8").replace("\r\n", "\n")


def _section(doc, heading):
    return doc.split("\n" + heading + "\n", 1)[1].split("\n## ", 1)[0]


def _readme_forms(doc):
    """The registration's table of the README's damage forms: (token, '[?]' rule, break rule, damaged under L, under
    LB) for every token the table names."""
    after = doc.split("The README's damage forms, as the two predicates read them (unit checks):\n", 1)[1]
    rows = []
    for line in after.lstrip("\n").split("\n"):
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Token" or set(cells[0]) <= set("-"):
            continue
        toks = re.findall(r"`([^`]+)`", cells[0]) or ([LACUNA] if "U+1076B" in cells[0] else [])
        dl, dlb = (x.split()[0] == "yes" for x in cells[3].split("/"))
        rows += [(t, cells[1] == "yes", cells[2] == "yes", dl, dlb) for t in toks]
    return rows


def _inputs(doc):
    """The registration's Inputs table: name -> path, revision, blob and sha256."""
    return {name: {"path": path, "rev": rev, "blob": blob, "sha256": sha}
            for name, path, rev, blob, sha in re.findall(
                r"^\| `([a-z0-9_]+)` \| `([^`]+)` at `([0-9a-f]{40})` \| `([0-9a-f]{40})` \| `([0-9a-f]{64})` \|$",
                _section(doc, "## Inputs (pinned; the run stops on a mismatch)"), flags=re.M)}


def _readings(doc):
    """The Readings section's blocks, line for line (blank lines dropped)."""
    blocks, name = {}, None
    for line in _section(doc, "## Readings (printed with the verdict)").split("\n"):
        hit = re.match(r"\*\*(.+?)\.\*\*", line)
        if hit:
            name = hit.group(1)
            blocks[name] = []
        if name is not None and line.strip():
            blocks[name].append(line)
    return {k: "\n".join(v) + "\n" for k, v in blocks.items()}


def _outputs():
    """The outputs tests 3, 4 and 6 read: the registered run's, or (development) a --synthetic run's folder."""
    dev = os.environ.get("LINA_R733_TEST_OUTPUTS")
    if dev:
        d = Path(dev)
        return {"report": d / "synthetic_notation_retest.json", "census": d / "synthetic_notation_census.json",
                "transcript": d / "synthetic_notation_retest_results.txt", "runs": d / "synthetic_r525_runs",
                "scan": sorted(p for p in d.rglob("*") if p.is_file()) if d.exists() else []}
    reports = ROOT / "reports" / "r733"
    return {"report": reports / "notation_retest.json", "census": reports / "notation_census.json",
            "transcript": ROOT / "analysis" / "r733_r525_notation_retest_results.txt", "runs": reports / "r525_runs",
            "scan": sorted(([p for p in reports.rglob("*") if p.is_file()] if reports.exists() else [])
                           + list((ROOT / "analysis").glob("r733_*_results.txt")))}


# R525's rules, written out again from the registration (Monte Carlo, "On the line"; Outcome labels)
def _label(test, n, p, x):
    """R525's rule: x is the effect (H1, H2, H4) or the mean tau (H3)."""
    if n < 8:
        return "UNDETERMINED"
    if test == "H3":
        if p < 0.01 and x > 0.2:
            return "SUPPORTED"
        return "REJECTED" if p >= 0.05 else "UNDETERMINED"
    if p < 0.01 and x >= 0.10:
        return "SUPPORTED"
    if p >= 0.05 or abs(x) < 0.05:
        return "REJECTED"
    return "UNDETERMINED"


def _calls(test, r):
    """Every label the rule gives over p +/- 2 SE_p, SE_p = sqrt(p(1-p)/nperm), and (H1, H2, H4) over the effect
    +/- 2 SE_e, SE_e = the null SD / sqrt(nperm)."""
    n, p, nperm = r["n_units"], r["p"], r["nperm"]
    if p != p:
        return ["UNDETERMINED"]
    se_p = math.sqrt(p * (1 - p) / nperm)
    ps = [min(1.0, max(0.0, p + k * se_p)) for k in (-2, 0, 2)]
    if test == "H3":
        return sorted({_label(test, n, q, r["obs_mean"]) for q in ps})
    eff = r["obs_mean"] - r["null_mean"]
    se_e = r["null_sd"] / math.sqrt(nperm) if r["null_sd"] == r["null_sd"] else 0.0
    return sorted({_label(test, n, q, eff + k * se_e) for q in ps for k in (-2, 0, 2)})


def _status(labels):
    """C22 as R712 evaluates it (gate 2 checks R712's own evaluate against this): HOLDS with the committed labels."""
    return "HOLDS" if all(labels.get(h) == COMMITTED[h] for h in COMMITTED) else "FAILS"


def _statuses(call_sets):
    hs = sorted(COMMITTED)
    return sorted({_status(dict(zip(hs, combo))) for combo in itertools.product(*(call_sets[h] for h in hs))})


def _decided(statuses):
    return statuses[0] if len(statuses) == 1 else "UNDECIDED"


def _arm_label(s731, s732):
    if "UNDECIDED" in (s731, s732):
        return "UNDECIDED"
    if s731 == s732:
        return "NOTATION_ARTEFACT" if s731 == "HOLDS" else "FAILS_UNDER_NOTATION"
    return "MOVED_BY_CORRECTIONS"


CONTROLS = ("G1", "R712_evaluate", "unit_checks", "PC1", "PC2", "ENGINE")


def _relabel_ok(rel, registered):
    """G9's H2 clause: on the targets HT 38 is the only tablet whose literal sequence differs, so it must differ; on the
    stand-ins S_L and S_B (both write QI) only the subset applies."""
    if rel is None:
        return False
    return rel == ["HT38"] if registered else set(rel) <= {"HT38"}


def _g9_pools_passes(mod, g, arm, registered):
    return bool(g["H2 patterns equal"] and _relabel_ok(g["H2 tablets whose literal sequence differs"], registered)
                and g["H4 pools equal"] and set(g["H1 records that differ"]) <= set(mod.G9_H1_RECORDS[arm]))


def _printed_label(test, row):
    """R525's rule on a result as R525 prints it (ENGINE's replayed numbers)."""
    if test == "H3":
        return _label("H3", int(row[0]), float(row[3]), float(row[1]))
    return _label(test, int(row[0]), float(row[4]), float(row[1]) - float(row[2]))


def _gate_records(mod, rep):
    """The gates the report records, in the registered order, each with whether it passes, recomputed from the
    recorded values where the report holds them: G1 (the committed reports G6 and G7 read), R712's evaluate, the unit
    checks, PC1, PC2 and ENGINE; then G6 and G7 (the registered run), G8 and G9 on the pools, and G8 and G9 after the
    fresh stream (G9 stops only the registered run, and only under L)."""
    c, g = rep.get("controls", {}), rep.get("gates", {})
    registered = rep["mode"] == "registered"
    out = []
    if "expected_G6_G7" in c:
        e = c["expected_G6_G7"]
        kind = {"baseline": "layer", "r731": "layer", "r732": "layer", "r525": "code", "r525_results": "code",
                "r712": "code", "r712_on_r731": "report", "r712_on_r732": "report", "r732_adoption": "report"}
        pins = {f"{kind[n]} {n}": f"{s['rev'][:12]}:{s['path']} blob {s['blob']} sha256 {s['sha256']}"
                for n, s in _inputs(_doc()).items()}
        out.append(("G1", c.get("G1") == pins and len(pins) == 9
                    and e["r731"]["labels"] == COMMITTED and e["r731"]["r712_status"] == "HOLDS"
                    and e["r732"]["labels"] == R712_ON_R732 and e["r732"]["r712_status"] == "FAILS"
                    and e["r732_fresh_design"] == R732_FRESH
                    and all(e[r]["labels"] == e[r]["state_labels"] for r in ("r731", "r732"))))
    if "R712_evaluate" in c:
        out.append(("R712_evaluate", [(v["r712"], v["r733"]) for v in c["R712_evaluate"].values()]
                    == [("HOLDS", "HOLDS"), ("FAILS", "FAILS")]))
    if "unit_checks" in c:
        k = c.get("constants_check") or {}
        out.append(("unit_checks", all(all(v) for n, v in c["unit_checks"].items() if n != "all_pass")
                    and bool(k) and all(v for n, v in k.items() if n != "all_pass")))
    if "PC1" in c:
        pc1 = c["PC1"]
        out.append(("PC1", all(pc1[p]["identical_except_corpus_line"] for p in PARSERS)
                    and all(all(v.values()) for v in pc1["pools_identical_to_original"].values())))
    if "PC2" in c:
        pc2 = c["PC2"]
        out.append(("PC2", all(all(pc2[m][p]["differing_lines"] == 0 for p in need)
                               and _status(pc2[m]["original"]["labels"]) == "FAILS"
                               for m, need in (("L", ("L", "LB")), ("B", ("LB",))))))
    if "ENGINE" in c:
        e = c["ENGINE"]
        rows = {t: v for t, v in e.items() if isinstance(v, dict)}
        out.append(("ENGINE", sorted(rows) == sorted(TESTS)
                    and all(v["committed"] == v["replayed"] for v in rows.values())
                    and {t: _printed_label(t, rows[t]["replayed"]) for t in LABELLED} == COMMITTED
                    and e["labels_equal"]))
    for name in ("G6", "G7"):
        if isinstance(g.get(name), dict):
            ok = all(f["got"] == f["expected"] for role in ("r731", "r732") for f in g[name][role]["fields"].values())
            if name == "G7":
                ok = ok and g[name]["design"]["got"] == g[name]["design"]["expected"] == R732_FRESH
            out.append((name, ok))
    if "G8" in g:
        out.append(("G8", all(g["G8"].values())))
    if "G9" in g and registered:
        out.append(("G9", _g9_pools_passes(mod, g["G9"]["L"], "L", registered)))
    if "G8 (fresh)" in g:
        out.append(("G8", all(g["G8 (fresh)"].values())))
    if "G9 (fresh)" in g and registered:
        out.append(("G9", g["G9 (fresh)"]["L"]["passes"]))
    return out


def _note(mod, phase):
    """What a stopped or unfinished run must state about the arms, by the phase it reached: that no label under an arm
    was computed (before the arms' own streams; from the registered fresh stream on, also that the arms' fresh-stream
    results may exist in the run cache), or that R525's results files under an arm may exist there."""
    i = mod.PHASES.index(phase) if phase in mod.PHASES else -1
    if i >= mod.PHASES.index("target section: the arms' own streams, R732's stream under the arms, A1 and A2"):
        return mod.ARMS_STARTED_NOTE
    if i == mod.PHASES.index("target section: the registered fresh stream (G8, G9)"):
        return mod.FRESH_STARTED_NOTE
    return mod.STOP_NOTE


def _readings_for(rep, blocks):
    """The readings printed with the verdict, from the registration's Readings section: the verdict's; LB's beside an
    arm label; ORIGINAL_NOT_REPLICATED's, R731_MOVED's and the HOLDS by starvation's where they apply."""
    v = rep["verdict"]
    names = {"RUN_STOPPED" if v.startswith("RUN_STOPPED") else v}
    if v in ("NOTATION_ARTEFACT", "FAILS_UNDER_NOTATION", "MOVED_BY_CORRECTIONS", "UNDECIDED"):
        names.add("`LB` (sensitivity)")
        if "ORIGINAL_NOT_REPLICATED" in rep["qualifiers"]:
            names.add("ORIGINAL_NOT_REPLICATED")
        if "R731_MOVED" in rep["r731_question"].values():
            names.add("R731_MOVED (per arm)")
        if rep["holds_by_starvation"]:
            names.add("A HOLDS by starvation")
    return [{"name": n, "text": t} for n, t in blocks.items() if n in names]


def recompute(mod, rep):
    """Test 4: every label, on-the-line call, status, arm label, R731 question, qualifier and the verdict, from the
    report's values (n, p, effect, null SD, shuffles), the gates' records included: the verdict is the stop of the
    first gate whose record fails, in the registered order, and L's label only when every gate passes. Returns the
    mismatches."""
    bad = []

    def check(what, got, want):
        if got != want:
            bad.append(f"{what}: report {got!r}, recomputed {want!r}")

    registered = rep["mode"] == "registered"
    blocks = _readings(_doc())
    records = _gate_records(mod, rep)
    failing = next((name for name, ok in records if not ok), None)
    c = rep.get("controls", {})
    if "first_failed_gate" in c:
        check("the controls' first failed gate", c["first_failed_gate"],
              next((name for name, ok in records if name in CONTROLS and not ok), None))
    if rep.get("aborted"):
        phase = rep["aborted"]["phase reached"]
        check("unfinished run: verdict", rep["verdict"], None)
        check("unfinished run: verdict printed", rep["verdict_printed"], mod.DID_NOT_COMPLETE)
        check("unfinished run: phase", phase is None or phase in mod.PHASES, True)
        check("unfinished run: note", rep["note"], _note(mod, phase))
        check("unfinished run: the note states that no arm label was computed, or that R525's arm files may exist",
              rep["note"].startswith(mod.STOP_NOTE) or rep["note"] == mod.ARMS_STARTED_NOTE, True)
        check("unfinished run: readings", rep["readings"], [])
        check("unfinished run: no state, call or label", [k for k in VERDICT_KEYS if k in rep], [])
        return bad
    gate = rep.get("first_failed_gate")
    if gate:
        if failing is not None:
            check("the gate that stops the run (the first gate whose record fails)", gate, failing)
        else:
            check(f"the gate that stops the run ({gate}), no record failing: a raised check (a pin, a committed "
                  f"report's hash)", gate in mod.GATE_FAILURE_EXCEPTIONS, True)
        check("verdict", rep["verdict"],
              "CONTROL_FAILS" if gate in ("PC1", "PC2", "ENGINE") else f"RUN_STOPPED ({gate})")
        check("verdict printed", rep["verdict_printed"], rep["verdict"])
        phase = rep["phase reached"]
        check("phase", phase in mod.PHASES, True)
        check("note", rep["note"], _note(mod, phase))
        check("a stopped run holds no state, call or label", [k for k in VERDICT_KEYS if k in rep], [])
        check("readings", rep["readings"], _readings_for(rep, blocks))
        check("readings (the script's rule)", rep["readings"], mod.readings_printed(rep))
        return bad
    check("every recorded gate passes", failing, None)
    check("the gates recorded", [name for name, _ in records],
          list(CONTROLS) + (["G6", "G7", "G8", "G9", "G8", "G9"] if registered else ["G8", "G8"]))
    nperm, states = rep["nperm"], rep["states"]
    if registered:
        check("shuffles", nperm, {"fresh": 1000000, "r732": 100000, "fragility": 100000})
    for g in ("G6", "G7"):
        if isinstance(rep["gates"][g], dict):
            for role in ("r731", "r732"):
                for k, f in rep["gates"][g][role]["fields"].items():
                    check(f"{g} {role} {k}", f["equal"], f["got"] == f["expected"])
                check(f"{g} {role}", rep["gates"][g][role]["passes"],
                      all(f["equal"] for f in rep["gates"][g][role]["fields"].values()))
        else:
            check(f"{g} (synthetic)", (registered, rep["gates"][g]), (False, "skipped (synthetic stand-ins)"))
    for role, by in states.items():
        for p, st in by.items():
            w = f"{role} / {p}"
            for t in TESTS:
                check(f"{w} {t} shuffles", st["fresh"][t]["nperm"], nperm["fresh"])
            cs = {t: _calls(t, st["fresh"][t]) for t in LABELLED}
            check(f"{w} calls", st["calls"], cs)
            check(f"{w} calls (the script's rule)", {t: mod.calls(t, st["fresh"][t]) for t in LABELLED}, cs)
            check(f"{w} branches", st["branches"], {t: mod.branch(t, st["fresh"][t]) for t in LABELLED})
            sts = _statuses(cs)
            check(f"{w} statuses", st["statuses"], sts)
            check(f"{w} status", st["status"], _decided(sts))
            check(f"{w} HOLDS by starvation", st["holds_by_starvation"],
                  _decided(sts) == "HOLDS" and st["fresh"]["H4"]["n_units"] < 8)
            check(f"{w} own-stream status", st["own"]["status"], _status(st["own"]["labels"]))
            for t, r in st.get("r732_stream", {}).items():
                check(f"{w} R732's stream {t} shuffles", r["nperm"], nperm["r732"])
                check(f"{w} R732's stream {t} calls", r["calls"], _calls(t, r))
                check(f"{w} R732's stream {t} branch", r["branch"], mod.branch(t, r))
    roles = [r for r in states if r != "baseline"]
    check("states", sorted(roles), ["r731", "r732"])
    check("G8 (fresh)", rep["gates"]["G8 (fresh)"],
          {role: all(states[role][p]["fresh"]["H3"] == states[role]["original"]["fresh"]["H3"] for p in ARMS)
           for role in roles})
    for arm in ARMS:
        same = {t: all(states["r731"][arm]["fresh"][t][k] == states["r732"][arm]["fresh"][t][k]
                       for k in ("n_units", "obs_mean", "null_mean", "null_sd", "p")) for t in ("H2", "H4")}
        check(f"G9 (fresh) {arm}", rep["gates"]["G9 (fresh)"][arm],
              {"fresh H2 and H4 identical": same, "passes": all(same.values())})
        check(f"G9 {arm} passes", rep["gates"]["G9"][arm]["passes"],
              _g9_pools_passes(mod, rep["gates"]["G9"][arm], arm, registered))
    s731 = {p: states["r731"][p]["status"] for p in PARSERS}
    s732 = {p: states["r732"][p]["status"] for p in PARSERS}
    withheld = registered and not (rep["gates"]["G9"]["LB"]["passes"] and rep["gates"]["G9 (fresh)"]["LB"]["passes"])
    labels = {arm: _arm_label(s731[arm], s732[arm]) for arm in ARMS}
    printed = {arm: f"{labels[arm]} (R731 {s731[arm]} -> R732 {s732[arm]})" if labels[arm] == "MOVED_BY_CORRECTIONS"
               else labels[arm] for arm in ARMS}
    if withheld:
        labels["LB"] = printed["LB"] = "not computed (G9)"
    check("labels", rep["labels"], labels)
    check("labels printed", rep["labels_printed"], printed)
    check("label statuses", rep["label_statuses"], {arm: {"r731": s731[arm], "r732": s732[arm]} for arm in ARMS})
    check("original statuses", rep["original_statuses"], {"r731": s731["original"], "r732": s732["original"]})
    check("verdict", rep["verdict"], labels["L"])
    check("verdict printed", rep["verdict_printed"], printed["L"])
    quals = ["LB (sensitivity, no weight in the verdict): " + printed["LB"] + "; " + (
        "L and LB not compared" if withheld else f"L and LB {'agree' if printed['L'] == printed['LB'] else 'differ'}"),
        f"original parser (registered stream): R731 {s731['original']}, R732 {s732['original']}"]
    if (s731["original"], s732["original"]) != ("HOLDS", "FAILS"):
        quals.append("ORIGINAL_NOT_REPLICATED")
    check("qualifiers", rep["qualifiers"], quals)
    question = {}
    for arm in ARMS:
        pairs = [(states["r731"][arm]["calls"][t], states["r731"]["original"]["calls"][t]) for t in LABELLED]
        question[arm] = ("R731_MOVED" if any(len(a) == 1 and len(o) == 1 and a != o for a, o in pairs) else
                         "R731_UNMOVED" if all(len(a) == 1 and len(o) == 1 for a, o in pairs) else "R731_UNDECIDED")
    check("R731 question", rep["r731_question"], question)
    spe = {}
    for arm in ARMS:
        if not rep["gates"]["G9"][arm]["passes"]:
            spe[arm] = "not applicable (G9: the arm's pools differ between the layers)"
            continue
        a, b = states["r731"][arm]["own"]["numbers"], states["r732"][arm]["own"]["numbers"]
        spe[arm] = {t: {"r731": a[t], "r732": b[t]} for t in ("H2", "H4") if a[t] != b[t]}
    check("stream-position effects", rep["own_stream_position_effects"], spe)
    a1 = rep["A1"]
    for t in TESTS:
        check(f"A1 {t} shuffles", a1["fresh"][t]["nperm"], nperm["fresh"])
    a1c = {t: _calls(t, a1["fresh"][t]) for t in LABELLED}
    check("A1 calls", a1["calls"], a1c)
    check("A1 branches", a1["branches"], {t: mod.branch(t, a1["fresh"][t]) for t in LABELLED})
    check("A1 statuses", a1["statuses"], _statuses(a1c))
    check("A1 status", a1["status"], _decided(_statuses(a1c)))
    check("A1 HOLDS by starvation", a1["holds_by_starvation"],
          _decided(_statuses(a1c)) == "HOLDS" and a1["fresh"]["H4"]["n_units"] < 8)
    check("A1 H4 tablets", a1["H4 tablets"], a1["fresh"]["H4"]["n_units"])
    check("A1 lines flagged", a1["lines flagged"], len(a1["flagged"]))
    check("A1 own-stream status", a1["own"]["status"], _status(a1["own"]["labels"]))
    ovf = {}
    for w, own, cs in ([(f"{role} / {p}", st["own"]["labels"], st["calls"]) for role, by in states.items()
                        for p, st in by.items()] + [("A1", a1["own"]["labels"], a1["calls"])]):
        d = [{"test": t, "own": own.get(t), "fresh": cs[t]} for t in LABELLED if own.get(t) not in cs[t]]
        if d:
            ovf[w] = d
    check("own-stream calls not among the fresh calls", rep["own_stream_vs_fresh"], ovf)
    check("HOLDS by starvation", rep["holds_by_starvation"],
          [f"{role} / {p}" for role, by in states.items() for p, st in by.items() if st["holds_by_starvation"]]
          + (["A1"] if a1["holds_by_starvation"] else []))
    for k, v in rep["A2"].items():
        for t, x in v.items():
            w = f"A2 {k} {t}"
            check(f"{w} shuffles", [x["full pool result"]["nperm"]] + [r["nperm"] for r in x["removal results"]],
                  [nperm["fragility"]] * (1 + len(x["removal results"])))
            full = _calls(t, x["full pool result"])
            check(f"{w} full pool", x["full pool"], full)
            check(f"{w} full pool branch", x["full pool branch"], mod.branch(t, x["full pool result"]))
            moved = line = 0
            rows = []
            for r in x["removal results"]:
                c_ = _calls(t, r)
                if c_ != full:
                    if len(c_) == 1 and len(full) == 1:
                        moved += 1
                    else:
                        line += 1
                    rows.append(f"{r['tablet']}: {'/'.join(c_)}")
            check(f"{w} tablets", x["tablets"], len(x["removal results"]))
            check(f"{w} removals with another decided label", x["removals with another decided label"], moved)
            check(f"{w} removals on the line", x["removals on the line (or the full call on the line)"], line)
            check(f"{w} those removals", x["those removals"], rows)
    check("readings", rep["readings"], _readings_for(rep, blocks))
    check("readings (the script's rule)", rep["readings"], mod.readings_printed(rep))
    return bad


class R733Registration(unittest.TestCase):
    def test_1_registration_pinned_and_committed_before_the_script(self):
        self.assertEqual(_lf_sha(DOC), DOC_SHA256_LF)
        try:
            shallow = _git("rev-parse", "--is-shallow-repository")
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a git checkout: the commit that added the registration cannot be read")
        if shallow == "true":
            self.skipTest("a shallow clone: the commit that added the registration is not in the history")
        added = _git("log", "--diff-filter=A", "--format=%H", "--", DOC).split()
        self.assertTrue(added, "the commit that added the registration is in the history")
        registration = added[-1]
        script = _git("log", "--diff-filter=A", "--format=%H", "--", SCRIPT).split()
        first = script[-1] if script else _git("rev-parse", "HEAD")     # before the script is committed: HEAD
        if script:
            self.assertNotEqual(registration, first, "the registration was committed before the script, not with it")
        ancestor = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", registration, first],
                                  capture_output=True)
        self.assertEqual(ancestor.returncode, 0, f"{registration[:12]} is an ancestor of {first[:12]}")

    def test_2_constants_predicates_pins_and_readings(self):
        mod, doc = _mod(), _doc()
        table = dict(re.findall(r"^\| `([A-Z][A-Z0-9_]*)` \| `(.+)` \|$", _section(doc, "## Registered constants"),
                                flags=re.M))
        self.assertEqual(set(table), {"LOST_SIGN", "BREAK_MARK", "LEXICON", "DECIDING_ARM", "OWN", "FRESH",
                                      "R732_FRESH", "FRAGILITY", "THRESHOLDS", "SE_WIDTH", "COMMITTED_LABELS",
                                      "G9_H1_RECORDS", "G9_H2_RELABEL"})
        for name, value in table.items():
            if name not in ("LOST_SIGN", "BREAK_MARK"):
                self.assertEqual(ast.literal_eval(value), getattr(mod, name), name)
        forms = _readme_forms(doc)
        self.assertEqual(len(forms), 12)
        self.assertEqual(sorted(f[:3] for f in forms), sorted(mod.README_FORMS))
        for tok, ls, bm, dl, dlb in forms:
            for name, fn, want in (("LOST_SIGN", mod.lost_sign, ls), ("BREAK_MARK", mod.break_mark, bm)):
                as_written = bool(eval(table[name], {"__builtins__": {}}, {"t": tok}))  # noqa: S307
                self.assertEqual(as_written, fn(tok), (name, tok))
                self.assertEqual(fn(tok), want, (name, tok))
            flags = mod.flags([tok], LACUNA in tok)       # R525's own flag is the U+1076B test
            self.assertEqual((flags["L"], flags["LB"]), (dl, dlb), tok)
        inputs = _inputs(doc)
        self.assertEqual(len(inputs), 9)
        self.assertEqual(inputs, {**mod.LAYERS, **mod.CODE, **mod.REPORTS})
        self.assertEqual(_readings(doc), mod.READINGS)
        self.assertEqual(len(mod.READINGS), 10)
        self.assertTrue(mod.constants_check(doc)["all_pass"])          # the script's own gate-3 check agrees
        self.assertTrue(mod.readings_check(doc)["all_pass"])
        self.assertEqual(mod.DOC_SHA256_LF, DOC_SHA256_LF)


class R733CheapControls(unittest.TestCase):
    """Test 5. The own-stream runs that gates use (PC1's three, PC2's six, G6's two) stay in the script."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _mod()
        cls.base = cls.mod.layer_data("baseline")
        cls.mods = {p: cls.mod.load_r525(p) for p in PARSERS}
        cls.pools = {p: cls.mod.pools_of(cls.mods[p], "baseline", cls.base) for p in PARSERS}

    def test_5_arms_pools_equal_the_originals_on_the_baseline(self):
        for p in ARMS:
            self.assertEqual(self.pools[p], self.pools["original"], p)

    def test_5_pc2_at_the_pool_level(self):
        mod, mo, want = self.mod, self.mods["original"], self.pools["original"]
        self.assertNotIn('"OVIS"', json.dumps(want))          # so OVIS can stand for CAP
        for mode, arms in (("L", ("L", "LB")), ("B", ("LB",))):
            syn, changes = mod.synthetic(self.base, mo, mode)
            self.assertEqual(changes["CAP written QI"], 3, mode)
            for p in arms:
                got = json.dumps(mod.pools_of(self.mods[p], f"synthetic_{mode}", syn))
                self.assertIn('"OVIS"', got, (mode, p))         # HT 38's sheep, read as OVIS
                self.assertEqual(json.loads(got.replace('"OVIS"', '"CAP"')), want, (mode, p))
            self.assertNotEqual(mod.pools_of(mo, f"synthetic_{mode}", syn), want, mode)   # the control has input

    def test_5_engine(self):
        """ENGINE replays R525's one stream at R525's own shuffle counts (20,000 for H1, H2, the hoisted control and
        H4, 50,000 for H3's roster null), as gate 6 and test 5 register it: about 30 s on an idle machine, the module's
        only slow check. Fewer shuffles would leave R525's stream, so it is not made cheaper."""
        mod = self.mod
        committed = mod.printed_numbers(mod.blob_bytes(mod.CODE["r525_results"]).decode("utf-8"))
        rep = mod.replay_own_stream(self.mods["original"], self.pools["original"])
        got = {t: mod.as_printed(t, r) for t, r in rep.items()}
        self.assertEqual(got, {"H1": ("178", "0.7349", "0.6988", "0.0108", "0.00065"),
                               "H2": ("41", "0.6773", "0.5347", "0.0552", "0.00355"),
                               "H2_hoisted": ("60", "0.8598", "0.5523"),
                               "H4": ("14", "0.8286", "0.6886", "0.0734", "0.02240"),
                               "H3": ("6", "-0.1667", "+0.0003", "0.73073")})
        self.assertEqual(got, {t: tuple(v) for t, v in committed["numbers"].items() if t in got})
        self.assertEqual(mod.labels_of(rep), COMMITTED)
        self.assertEqual(committed["labels"], COMMITTED)

    def test_5_no_test_scores_a_target(self):
        """The guard refuses R731's and R732's layers outside the registered run, before any layer is read: by name,
        by their bytes under another name, as a fresh-stream source and as A1's source; and only the registered run
        runs the registered mode or writes its outputs."""
        mod = self.mod
        for layer in ("r731", "r732"):
            with self.assertRaises(SystemExit):
                mod.guard(layer)
            with self.assertRaises(SystemExit):
                mod.pools_of(self.mods["L"], layer, {})
            with self.assertRaises(SystemExit):
                mod.guard_data("synthetic_L", mod.LAYERS[layer]["sha256"])
            for spec in (mod.source_spec(layer, "L", blob=layer), mod.source_spec("synthetic_L", "L", blob=layer)):
                with self.assertRaises(SystemExit):
                    mod.source_data(spec)
            with self.assertRaises(SystemExit):
                mod.a1_flags({}, layer, {})
        with self.assertRaises(SystemExit):
            mod.outputs("registered")
        with self.assertRaises(SystemExit):
            mod.run("registered", {"fresh": 1, "r732": 1, "fragility": 1})

    def test_5_report_records_the_gates_as_passed(self):
        """PC1, PC2 (with its power) and ENGINE, and in the registered run G6, are recorded as passed. A run that
        reached a verdict wrote all 16 own-stream files; a stopped or unfinished one wrote only the gates' runs (PC1's
        three, PC2's six and, once it reached G6, the original parser's two), never an arm's or A1's."""
        out = _outputs()
        if not out["report"].exists():
            self.skipTest(SKIP)
        rep = json.loads(out["report"].read_text(encoding="utf-8"))
        c = rep.get("controls", {})
        for gate in ("PC1", "PC2", "ENGINE"):
            self.assertIn(gate, c, f"the report records {gate}")
        for p in PARSERS:
            self.assertTrue(c["PC1"][p]["identical_except_corpus_line"], p)
        self.assertTrue(c["PC1"]["passes"])
        for mode in ("L", "B"):
            self.assertTrue(c["PC2"][mode]["passes"], mode)
            self.assertTrue(c["PC2"][mode]["power"], mode)
        self.assertTrue(c["ENGINE"]["passes"])
        self.assertIsNone(c.get("first_failed_gate", "not recorded"), "the controls pass")
        g6 = rep.get("gates", {}).get("G6")
        if rep["mode"] == "registered":
            self.assertIsInstance(g6, dict, "the report records G6")
            for role in ("r731", "r732"):
                self.assertTrue(g6[role]["passes"], role)
            self.assertTrue(g6["passes"])
        else:
            self.assertEqual(g6, "skipped (synthetic stand-ins)")
        names = sorted(p.name for p in out["runs"].glob("*_results.txt"))
        if rep.get("aborted") or rep.get("first_failed_gate"):
            self.assertTrue(set(CONTROL_RUNS) <= set(names) <= set(GATE_RUNS), names)
            if rep["mode"] == "registered":
                self.assertEqual(names, GATE_RUNS)      # G6 passed: both of its runs were made
        else:
            self.assertEqual(names, R525_RUNS)


class R733Outputs(unittest.TestCase):
    """Tests 3, 4 and 6, and the script check, on the registered run's committed outputs."""

    @classmethod
    def setUpClass(cls):
        cls.out = _outputs()
        if not cls.out["report"].exists():
            raise unittest.SkipTest(SKIP)
        cls.mod = _mod()
        cls.rep = json.loads(cls.out["report"].read_text(encoding="utf-8"))

    def test_script_is_the_one_that_ran(self):
        """Beyond the six registered tests, the repository's convention since R721: the committed script is the code
        the run recorded (every child interpreter checked it during the run). A later edit fails here until the
        outputs are made again with the edited script, and the run commit lists it as post-registration."""
        self.assertEqual(_lf_sha(SCRIPT), self.rep["script"]["sha256_lf"])

    def test_3_transcript_is_the_report_rendered(self):
        self.assertEqual(self.mod.render(self.rep),
                         self.out["transcript"].read_text(encoding="utf-8").replace("\r\n", "\n"))
        if "census" in self.rep:      # the census's sha256 is its LF text's (the repository compares pins LF)
            self.assertEqual(hashlib.sha256(self.out["census"].read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                             self.rep["census"]["sha256"])
        # the own-stream labels and numbers in the report are those R525's committed results files print
        mod, rep = self.mod, self.rep

        def printed(name):
            return json.loads(json.dumps(mod.printed_numbers((self.out["runs"] / name).read_text(encoding="utf-8"))))

        for mode, block in rep.get("controls", {}).get("PC2", {}).items():
            for p in PARSERS:
                self.assertEqual(printed(f"pc2_{mode}_synthetic_{p}_results.txt")["labels"], block[p]["labels"],
                                 (mode, p))
        for role, by in rep.get("states", {}).items():
            for p, st in by.items():
                pn = printed("pc1_baseline_original_results.txt" if role == "baseline" else f"{role}_{p}_results.txt")
                self.assertEqual({k: pn[k] for k in ("labels", "numbers")},
                                 {"labels": st["own"]["labels"], "numbers": st["own"]["numbers"]}, (role, p))
        if "A1" in rep:
            self.assertEqual(printed("baseline_A1_results.txt")["labels"], rep["A1"]["own"]["labels"])

    def test_4_every_label_recomputes_from_the_values(self):
        self.assertEqual(recompute(self.mod, self.rep), [])

    def test_6_no_machine_path_in_the_outputs(self):
        audit = _load("repo_audit_for_r733_test", "tools/repo_audit.py")
        self.assertTrue(self.out["scan"])
        for path in self.out["scan"]:
            text = path.read_text(encoding="utf-8")
            for rx in (audit.WINDOWS_ABS_RE, audit.POSIX_HOME_RE):
                self.assertIsNone(rx.search(text), f"{path.name}: {rx.pattern}")


if __name__ == "__main__":
    unittest.main()
