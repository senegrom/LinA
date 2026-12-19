"""
R745 -- AFTER THE RUN (post hoc; nothing here has a weight, and nothing here changes a status)
=============================================================================================

Written after the registered verdict was read and after the first review of the round's documents, rewritten after
the second and mended after the third and the fourth. The first review found that the documents gave values of the
registered report without what they rest on. This script lists and counts it.

Part A reads the round's committed report alone (reports/r745/synopsis_on_computed_quantities.json): bases that a
status does not show, each on the committed run (the baseline) and on the current corpus -- the pairs behind C06's
C, the two openers of C20, the names behind C21's two tests, the pairs of C22's test H3, the per-test words of C29
-- and how far two values stand from the line that would turn their claim.

Part B counts the words that the layer writes with a lost sign (R742's notation rule) in R572's row of types and
in its opacity floor, and gives C14's ceiling and R572's two rows with those words set aside. Beside the report
it reads two things. R742's capture of R572's run on the current corpus, the capture that the registered run read,
gives the lexical slots (R742's code makes it anew where its run cache does not hold it). A run of R572 on the
current corpus that this script makes itself, in R712's sandbox and under a trace, gives R572's own map of types to
tiers after its last moves, with its own two rows and its own floor. The capture holds a tier for each type from
BEFORE those moves. The first form of this script counted with the capture's tiers, on the assumption that the
moves change nothing but the moved types; the second review checked that assumption in a traced run of its own.
The script now counts with R572's own tiers, so that nothing rests on the assumption, and reports how the two
maps compare. The counts must be the registered report's wherever the report holds them, and R572's own wherever
the traced run holds them (the script stops otherwise).

The trace copies when R572's main() is left, and Python sends that event also where an error leaves it. The third
review made R572 fail after its last traced name, and the script took that run for a good one. So the error that
R712's sandbox records for the run goes into the trace's dump, and a run with an error is no run. R742's capture
is taken in the same way, and R742's code, which is pinned, never asks whether the run ended: the fourth review
had a capture made by a run that failed, and it was kept and used. So this script reads what the sandbox recorded
for the capture's run too, and stops on an error there, or where that run left no results text. Whether the
capture's run and the traced run each wrote the results text of R712's cached run of R572, byte for byte, is
reported.

The registered design bounds the part of these words for C10 and C11 by two corners and makes no second reading
for C14 (the registration's note to C14: "The notation words are in its universe and in its floor too; no second
reading is made"). Part B is a count after the fact, to size what that note names; it is no second reading of C14,
of C10 or of C11. The row of types with the words set aside is counted. The row of tokens with them set aside is
had by subtraction: the trace holds R572's row of tokens and no tier for each token. R572 gives a token another
tier than its type's only where the type is one of its WHO tags or rider tags (read from its code: tok_counts()
moves those tags on documents of class W, type_counts() moves the whole type), and those are among the types that
it moves. Where no notation word is of a moved type, each notation token therefore has its type's tier, and the
row is R572's less the notation tokens by their types' tiers; where one is, the row is not given.

Outputs: reports/r745/after_the_run.json, analysis/r745_after_the_run_results.txt. Run caches: R712's (env
LINA_R712_RUNS) and R742's (LINA_R742_RUNS), as the registered script uses them, and this round's (LINA_R745_RUNS),
which takes the folder of the traced run. R742's cache and this round's are the two that this script may make a
run in, and both must lie OUTSIDE the repository: the script stops at its start otherwise, before it makes
anything. R712's sandbox cannot make the folder for a source's writes where its own fresh folder lies inside the
repository, which is where each cache lies by default, and the source then fails at its first write (shown with
R712's code on a made-up repository and, by a reviewer, with the real R572 in a copy of this one; not tried in the
repository itself). R712's cache is only read here; where it holds no run of R572 on the current corpus, the two
comparisons with that run read "no such run". Standard library only. This script draws no random number; R572's
run is seeded and runs under the hash seed of R712's sandbox.
"""
from __future__ import annotations

import collections
import importlib.util
import io
import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTERED = ROOT / "analysis" / "r745_synopsis_on_computed_quantities.py"
REPORT = ROOT / "reports" / "r745" / "synopsis_on_computed_quantities.json"
OUT_JSON = ROOT / "reports" / "r745" / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r745_after_the_run_results.txt"
SOURCE = "r572_coverage_v3"
C06_RULE_LINE = 0.999           # r489's rule for target 2: ROBUST-IN-VALUE iff C >= 0.999 (the registration)
C10_READ_LINE = 10.0            # R712's criterion for C10: read < 10
C13_LINE_PCT = 5                # R712's criterion for C13: residue_pct < 5
TIERS = ("READ", "FUNCTION", "OPAQUE")
_REAL_OPEN = io.open            # R712's sandbox replaces open(); the child reads and writes its own files with this


def registered():
    """The registered script as a module (its constants, its loaders of R712 and R742, the current corpus)."""
    name = "r745_registered_for_after_the_run"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, REGISTERED)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def pct(a: float, b: float) -> float:
    return 100.0 * a / b


def inside_the_repository(path) -> bool:
    """Whether `path` is the repository's folder or lies in it, told as R712's sandbox tells it."""
    root = os.path.normcase(os.path.realpath(ROOT))
    p = os.path.normcase(os.path.realpath(path))
    return p == root or p.startswith(root + os.sep)


# ------------------------------------------------------------------------------- the traced run of R572 (part B)
def _trace_cli(corpus: str, outdir: str, dump: str) -> None:
    """The child process: R572 on `corpus` in R712's sandbox (its reads of the baseline go to the corpus, its writes
    into `outdir`), under a trace that copies, when R572's main() is left, its map of types to tiers after its last
    moves, the occurrences of the types, its two rows, its floor and the types that it moved. An error leaves
    main() with the same event, so the dump's error is first of all the one that the sandbox records for the run."""
    r712 = registered().r712()
    target = os.path.normcase(os.path.realpath(ROOT / "analysis" / f"{SOURCE}.py"))
    got = {}

    def local(frame, event, arg):
        if event == "return":
            try:
                loc = frame.f_locals
                got["out"] = {
                    "tiers_after_the_moves": dict(loc["tmap_v3"]), "occurrences": dict(loc["V2"]["type_occ"]),
                    "type_row": {k: loc["tcv3"][k] for k in TIERS}, "token_row": {k: loc["kcv3"][k] for k in TIERS},
                    "floor": {"hapax": loc["f1_3"], "of_two": loc["f2_3"], "tokens": loc["floor_tok3"]},
                    "moved_types": sorted(loc["moved_type_set"])}
            except BaseException:  # noqa: BLE001 -- recorded in the dump
                got["error"] = traceback.format_exc()
        return local

    def glob(frame, event, arg):
        if frame.f_code.co_name == "main" and os.path.normcase(os.path.realpath(frame.f_code.co_filename)) == target:
            frame.f_trace_lines = False
            return local
        return None

    sys.settrace(glob)
    r712._sandbox_cli(str(ROOT / "analysis" / f"{SOURCE}.py"), corpus, outdir, None)
    sys.settrace(None)
    with _REAL_OPEN(os.path.join(outdir, "manifest.json"), encoding="utf-8") as fh:
        failed = json.load(fh)["error"]             # the run's own error, as the sandbox records it
    res = got.get("out") or {}
    res["error"] = failed or got.get("error") or (None if res else "R572's main() did not return")
    with _REAL_OPEN(dump, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False)


def traced(m, corpus: Path) -> dict:
    """R572's own tiers after its moves, from a traced run on `corpus`. The run is made anew at each call (about ten
    seconds on the lead's machine), in a fresh interpreter under the hash seed of R712's sandbox. Its folder lies in
    this round's run cache, which must lie outside the repository. The run must end without an error. Whether it
    wrote the results text of R712's cached run of R572 on that corpus, byte for byte, goes into what is returned
    (None where R712's cache holds no such run)."""
    outdir = Path(m.RUNS_DIR) / "after_the_run_trace"
    if inside_the_repository(outdir):
        raise SystemExit("the round's run cache lies inside the repository, where R712's sandbox cannot take a "
                         "source's writes: set LINA_R745_RUNS to a folder outside it")
    outdir.mkdir(parents=True, exist_ok=True)
    dump = outdir / "trace.json"
    if dump.exists():
        dump.unlink()                   # a dump of an earlier call is never read for this one
    r712 = m.r712()
    env = dict(os.environ, PYTHONHASHSEED=r712.HASH_SEED, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--trace", str(corpus),
                        str(outdir), str(dump)], cwd=str(ROOT), env=env, capture_output=True)
    if not dump.exists():
        raise SystemExit("the traced run of R572 failed: " + p.stderr.decode("utf-8", "replace")[-600:])
    out = json.loads(dump.read_text(encoding="utf-8"))
    if out.get("error"):
        raise SystemExit(f"the traced run of R572 failed: {out['error'][-600:]}")
    mine, theirs = (Path(d) / "files" / "analysis" / f"{SOURCE}_results.txt" for d in (
        outdir, Path(r712.RUNS_DIR) / f"{SOURCE}__current__{r712.run_key(SOURCE, corpus, {})}"))
    out["identical_to_r712_run"] = (mine.exists() and mine.read_bytes() == theirs.read_bytes()) if theirs.exists() \
        else None
    return out


# ------------------------------------------------------------------------------------------------------ part A
def opener(rows: list, token: str) -> dict:
    hit = [x for x in rows if x["token"] == token]
    if len(hit) != 1:
        raise SystemExit(f"T3's table has {len(hit)} rows for {token}")
    return {"occurrences": hit[0]["n"], "as_openers": hit[0]["slot0"], "p": hit[0]["p"]}


def part_a(rows: dict) -> dict:
    """What the registered report's rows hold beside their quantities, on the committed run and on the current
    corpus, for the claims whose base moved; and two distances to a line."""
    c06, c20, c21, c22, c29 = rows["C06"], rows["C20"], rows["C21"], rows["C22"], rows["C29"]
    two = (("current", "info"), ("committed", "info_committed"))
    pairs = {k: c06[f]["concordant"] + c06[f]["discordant"] for k, f in two}
    t3 = {k: c20[f]["t3_rows"] for k, f in two}
    under = c22["under_L"]
    worst = rows["C10"]["notation"]["current"]["corners"]["worst"]
    legacy = rows["C13"]["notation"]["current"]["legacy_by_the_capture"]
    below = (C13_LINE_PCT * legacy["everything_written"] - 1) // 100      # the most tokens that are below the line
    return {
        "C06": {"pairs": pairs, "discordant": {k: c06[f]["discordant"] for k, f in two},
                "C_with_one_more_discordant_pair": (c06["info"]["concordant"] - 1) / pairs["current"],
                "line_of_r489s_rule": C06_RULE_LINE},
        "C20": {"rows_of_t3_that_are_no_artifact": {k: sum(1 for x in v if not x["verdict"].startswith("["))
                                                    for k, v in t3.items()},
                "openers": {tok: {k: opener(v, tok) for k, v in t3.items()} for tok in c20["info"]["flagged"]}},
        "C21": {k: {"exact_matches": c21[f]["exact_observed"], "bridging_names": c21[f]["bridges_observed"]}
                for k, f in two},
        "C22": {"H3": {side: {"pairs": under[side]["tests"]["H3"]["n_units"],
                              "branch": under[side]["tests"]["H3"]["branch"]} for side in ("baseline", "current")}},
        "C29": {"per_test": {k: c29[f]["per_test"] for k, f in two},
                "H4": {k: {"raw_p": c29[f]["bh"]["H4"]["raw_p"], "adjusted_p": c29[f]["bh"]["H4"]["adjusted_p"],
                           "survives_bh": c29[f]["bh"]["H4"]["survives"]} for k, f in two}},
        "distances": {
            "C10_worst_corner_read_below_its_line": C10_READ_LINE - worst["read"],
            "C13_legacy_residue": legacy["residue"], "C13_everything_written": legacy["everything_written"],
            "C13_legacy_residue_tokens_over_its_line": legacy["residue"] - below},
    }


# ------------------------------------------------------------------------------------------------------ part B
def by_tier(types, tier_of: dict) -> dict:
    c = collections.Counter(tier_of[t] for t in types)
    return {k: c.get(k, 0) for k in TIERS}


def notation_counts(slots: list, after: dict, is_notation_word, moved) -> dict:
    """From the lexical slots of a capture, a map of types to tiers (R572's own, after its moves) and the types that
    R572 moves: the row of types, the floor (the OPAQUE types of one or two occurrences) and the notation words'
    part in each. A token is a notation word by its own text (`raw`), not by its type."""
    occ = collections.Counter(s["type"] for s in slots)
    words = [s for s in slots if is_notation_word(s["raw"])]
    ntypes = {s["type"] for s in words}
    floor = {t for t in occ if after[t] == "OPAQUE" and occ[t] < 3}
    nfloor = ntypes & floor
    return {
        "types": len(occ), "tokens": len(slots),
        "type_row": by_tier(occ, after),
        "floor": {"types": len(floor), "hapax": sum(1 for t in floor if occ[t] == 1),
                  "of_two": sum(1 for t in floor if occ[t] == 2), "tokens": sum(occ[t] for t in floor)},
        "notation": {
            "tokens": len(words), "types": len(ntypes),
            "tokens_in_the_core": sum(1 for s in words if s["oo"]),
            "types_in_the_core": len({s["type"] for s in words if s["oo"]}),
            "types_by_tier": by_tier(ntypes, after),
            "tokens_by_the_tier_of_their_type": by_tier([s["type"] for s in words], after),
            "types_among_the_moved": sorted(ntypes & set(moved)),
            "types_of_three_or_more": {t: occ[t] for t in sorted(ntypes) if occ[t] >= 3},
            "in_the_floor": {"types": len(nfloor), "hapax": sum(1 for t in nfloor if occ[t] == 1),
                             "of_two": sum(1 for t in nfloor if occ[t] == 2), "tokens": sum(occ[t] for t in nfloor)},
            "not_opaque": sorted([s["rid"], s["raw"]] for s in words if after[s["type"]] != "OPAQUE"),
        },
    }


def set_aside(n: dict, token_row: dict) -> dict:
    """C14's ceiling and R572's two rows with the notation words set aside, from notation_counts() and R572's own row
    of tokens. The row of types is counted. The row of tokens is had by subtraction, each notation token at its
    type's tier, and only where no notation word is of a type that R572 moves (the docstring above); else None."""
    w, floor = n["notation"], n["floor"]
    ut, uk = n["types"] - w["types"], n["tokens"] - w["tokens"]
    ft, fk = floor["types"] - w["in_the_floor"]["types"], floor["tokens"] - w["in_the_floor"]["tokens"]
    types = {k: n["type_row"][k] - w["types_by_tier"][k] for k in TIERS}
    tokens = None if w["types_among_the_moved"] else {
        k: token_row[k] - w["tokens_by_the_tier_of_their_type"][k] for k in TIERS}
    return {
        "as_registered": {"ceiling_types_pct": pct(n["types"] - floor["types"], n["types"]),
                          "ceiling_tokens_pct": pct(n["tokens"] - floor["tokens"], n["tokens"])},
        "universe": {"types": ut, "tokens": uk}, "floor": {"types": ft, "tokens": fk},
        "ceiling_types_pct": pct(ut - ft, ut), "ceiling_tokens_pct": pct(uk - fk, uk),
        "share_of_the_floor_pct": {"types": pct(w["in_the_floor"]["types"], floor["types"]),
                                   "tokens": pct(w["in_the_floor"]["tokens"], floor["tokens"])},
        "share_of_the_opaque_types_pct": pct(w["types_by_tier"]["OPAQUE"], n["type_row"]["OPAQUE"]),
        "type_row": types, "type_row_pct": {k: pct(v, ut) for k, v in types.items()},
        "token_row": tokens, "token_row_pct": tokens and {k: pct(v, uk) for k, v in tokens.items()},
    }


def r572s_own(cap: dict, trace: dict) -> dict:
    """The traced run beside the capture: both must hold the same types with the same occurrences and the same moved
    types, and R572's row of tokens must be of the capture's slots (the script stops otherwise); how the two maps of
    tiers compare is reported, and nothing rests on it. The tokens summed by their types' tiers are given beside
    R572's row of tokens: where the two differ, a token's tier is not always its type's."""
    before, occ = {}, collections.Counter()
    for s in cap["slots"]:
        if before.setdefault(s["type"], s["tier"]) != s["tier"]:
            raise SystemExit(f"the capture holds two tiers for the type {s['type']}")
        occ[s["type"]] += 1
    after, moved = trace["tiers_after_the_moves"], sorted(cap["moved_type_set"])
    if dict(occ) != trace["occurrences"] or set(after) != set(occ) or moved != trace["moved_types"]:
        raise SystemExit("the traced run of R572 and R742's capture do not hold the same types, occurrences and "
                         "moved types")
    if sum(trace["token_row"].values()) != len(cap["slots"]):
        raise SystemExit("R572's row of tokens in the traced run is not of the capture's lexical slots")
    return {
        "types": len(after), "tiers_in_the_capture_before_the_moves": by_tier(before, before),
        "moved_types": moved, "moved_types_by_their_tier_in_the_capture": by_tier(moved, before),
        "types_whose_tier_after_the_moves_is_not_the_captures_with_the_moved_types_in_function":
            sorted(t for t in occ if after[t] != ("FUNCTION" if t in moved else before[t])),
        "type_row": trace["type_row"], "token_row": trace["token_row"], "floor": trace["floor"],
        "token_row_summed_by_the_types_tiers": {k: sum(c for t, c in occ.items() if after[t] == k) for k in TIERS},
    }


def part_b(rows: dict, cap: dict, is_notation_word, trace: dict) -> dict:
    own = r572s_own(cap, trace)
    n = notation_counts(cap["slots"], trace["tiers_after_the_moves"], is_notation_word, own["moved_types"])
    c10, c11, c13, c14 = rows["C10"], rows["C11"], rows["C13"], rows["C14"]
    want = {
        "type_row": {k: c10["info"]["counts"][k.lower()] for k in TIERS},
        "token_row": {k: c11["info"]["counts"][k.lower()] for k in TIERS},
        "floor": {"types": c14["info"]["floor_types"], "tokens": c14["info"]["floor_tokens"]},
        "notation": {"tokens": c10["notation"]["current"]["tokens"], "types": c10["notation"]["current"]["types"],
                     "tokens_in_the_core": c13["notation"]["current"]["notation_words"]},
        "universe": {"types": c14["info"]["types"], "tokens": c14["info"]["tokens"]},
    }
    got = {
        "type_row": n["type_row"], "token_row": own["token_row"],
        "floor": {"types": n["floor"]["types"], "tokens": n["floor"]["tokens"]},
        "notation": {k: n["notation"][k] for k in ("tokens", "types", "tokens_in_the_core")},
        "universe": {"types": n["types"], "tokens": n["tokens"]},
    }
    if got != want:
        raise SystemExit(f"the counts are not the registered report's: {got} against {want}")
    mine = {"type_row": n["type_row"], "floor": {k: n["floor"][k] for k in ("hapax", "of_two", "tokens")}}
    r572s = {"type_row": own["type_row"], "floor": own["floor"]}
    if mine != r572s:
        raise SystemExit(f"the counts are not R572's own: {mine} against {r572s}")
    return {"r572s_own": own, "counts": n, "as_the_registered_report": True, "as_r572s_own": True,
            "set_aside": set_aside(n, own["token_row"])}


# ------------------------------------------------------------------------------------------------- the report
def check_report(report: dict, m) -> None:
    """The report must be the registered run's: no rehearsal, of the registered layer, made under the pinned
    registration by the registered script, and with the readings that this script counts from."""
    if report["rehearsal"]:
        raise SystemExit("the report is a rehearsal's, not the registered run's")
    if report["inputs"]["current_sha256"] != m.CURRENT_SHA256:
        raise SystemExit("the report is of another corpus than the layer of the registered run")
    if (report["registration"]["text_sha256"], report["script_text_sha256"]) != (m.PINS["registration"],
                                                                                 m.text_sha(REGISTERED)):
        raise SystemExit("the report was not made by the registered script under the pinned registration")
    rows = {r["id"]: r for r in report["rows"]}
    for cid in ("C10", "C13"):
        if not (rows[cid].get("notation") or {}).get("current"):
            raise SystemExit(f"the report has no reading of the notation words for {cid}: nothing to count from")
    if not (rows["C22"].get("under_L") or {}).get("current"):
        raise SystemExit("the report has no run of C22 under parser L on the current corpus")


def build(report: dict, cap: dict, is_notation_word, trace: dict) -> dict:
    rows = {r["id"]: r for r in report["rows"]}
    return {
        "round": "R745", "post_hoc": True, "weight": "none",
        "registered_report": {"registration_text_sha256": report["registration"]["text_sha256"],
                              "script_text_sha256": report["script_text_sha256"],
                              "current_sha256": report["inputs"]["current_sha256"], "verdict": report["verdict"]},
        "capture": {"stem": cap["stem"], "slots": len(cap["slots"]),
                    "identical_to_r712_run": cap.get("identical_to_r712_run")},
        "traced_run": {"identical_to_r712_run": trace.get("identical_to_r712_run")},
        "part_a": part_a(rows),
        "part_b": part_b(rows, cap, is_notation_word, trace),
    }


def results_lines(d: dict) -> list:
    a, b = d["part_a"], d["part_b"]
    own, n, s = b["r572s_own"], b["counts"], b["set_aside"]
    w = n["notation"]
    reg = d["registered_report"]
    differ = own["types_whose_tier_after_the_moves_is_not_the_captures_with_the_moved_types_in_function"]
    summed = own["token_row_summed_by_the_types_tiers"]
    words = {True: "yes", False: "NO", None: "R712's cache holds no such run"}
    same, same_capture = (words[d[k]["identical_to_r712_run"]] for k in ("traced_run", "capture"))
    out = ["R745 -- AFTER THE RUN (post hoc; nothing here has a weight or changes a status)", "=" * 100,
           f"the registered report: verdict {reg['verdict']}; registration {reg['registration_text_sha256'][:16]}; "
           f"script {reg['script_text_sha256'][:16]}; current corpus {reg['current_sha256'][:16]}", "",
           "PART A -- bases that the statuses do not show (the registered report; committed run -> current corpus)"]
    c06 = a["C06"]
    out += [f"  C06: {c06['pairs']['committed']} pairs -> {c06['pairs']['current']} pairs; discordant "
            f"{c06['discordant']['committed']} -> {c06['discordant']['current']}; with one more discordant pair C "
            f"would be {c06['C_with_one_more_discordant_pair']:.4f}, below the {c06['line_of_r489s_rule']} of r489's "
            f"rule"]
    c20 = a["C20"]["rows_of_t3_that_are_no_artifact"]
    out += [f"  C20: rows of T3 that are no artifact: {c20['committed']} -> {c20['current']}"]
    for tok, v in a["C20"]["openers"].items():
        out += [f"       {tok}: {v['committed']['occurrences']} occurrences, {v['committed']['as_openers']} as "
                f"openers -> {v['current']['occurrences']} occurrences, {v['current']['as_openers']} as openers "
                f"(p {v['current']['p']:.4f})"]
    c21 = a["C21"]
    out += [f"  C21: exact matches {c21['committed']['exact_matches']} -> {c21['current']['exact_matches']}; "
            f"bridging names {c21['committed']['bridging_names']} -> {c21['current']['bridging_names']}"]
    h3 = a["C22"]["H3"]
    out += [f"  C22, H3 under parser L: {h3['baseline']['pairs']} pairs on the baseline, {h3['current']['pairs']} on "
            f"the current corpus; the branch of R525's rule there: {h3['current']['branch']}"]
    c29 = a["C29"]
    out += ["  C29: per-test words " + ", ".join(f"{k} {v}" for k, v in c29["per_test"]["committed"].items()),
            "       -> " + ", ".join(f"{k} {v}" for k, v in c29["per_test"]["current"].items()),
            f"       H4: raw p {c29['H4']['committed']['raw_p']} -> {c29['H4']['current']['raw_p']}; BH-adjusted "
            f"{c29['H4']['current']['adjusted_p']}; survives BH: {c29['H4']['current']['survives_bh']}"]
    dist = a["distances"]
    out += [f"  C10: at the worst corner READ stands {dist['C10_worst_corner_read_below_its_line']:.2f} points below "
            f"its line (10%)",
            f"  C13: the legacy residue, {dist['C13_legacy_residue']} of {dist['C13_everything_written']}, is "
            f"{dist['C13_legacy_residue_tokens_over_its_line']} tokens over its line (5%)", "",
            "PART B -- the words with a lost sign in R572's row of types and in its floor",
            f"  R742's capture of R572's run on the current corpus: {d['capture']['slots']} lexical slots; its run "
            f"ended without an error; it wrote the results text of R712's cached run of R572, byte for byte: "
            f"{same_capture}",
            f"  R572's own tiers after its last moves, from a traced run on the current corpus: {own['types']} types; "
            f"TYPE row {own['type_row']['READ']} / {own['type_row']['FUNCTION']} / {own['type_row']['OPAQUE']}; "
            f"TOKEN row {own['token_row']['READ']} / {own['token_row']['FUNCTION']} / {own['token_row']['OPAQUE']}",
            f"    the traced run ended without an error; it wrote the results text of R712's cached run of R572, byte "
            f"for byte: {same}",
            f"    summed by their types' tiers the tokens would read {summed['READ']} / {summed['FUNCTION']} / "
            f"{summed['OPAQUE']}" + (": R572's row of tokens" if summed == own["token_row"] else
                                     ", which is not R572's row of tokens: a token's tier is not always its type's"),
            f"    its floor: {own['floor']['hapax']} hapax + {own['floor']['of_two']} of two occurrences, "
            f"{own['floor']['tokens']} tokens",
            f"    it moves {len(own['moved_types'])} types: " + ", ".join(own["moved_types"]),
            f"    R742's capture holds the tiers from before those moves (READ "
            f"{own['tiers_in_the_capture_before_the_moves']['READ']}, FUNCTION "
            f"{own['tiers_in_the_capture_before_the_moves']['FUNCTION']}, OPAQUE "
            f"{own['tiers_in_the_capture_before_the_moves']['OPAQUE']}); types whose tier after the moves is not the "
            f"capture's, the moved types taken as FUNCTION: {len(differ)}",
            f"  counted here from the capture's {n['tokens']} lexical slots with R572's own tiers: TYPE row "
            f"{n['type_row']['READ']} / {n['type_row']['FUNCTION']} / {n['type_row']['OPAQUE']}; floor "
            f"{n['floor']['types']} types = {n['floor']['hapax']} hapax + {n['floor']['of_two']} of two occurrences, "
            f"{n['floor']['tokens']} tokens",
            "    (the two rows, the floor's types and its tokens are the registered report's; the row of types and "
            "the floor's three counts are R572's own)",
            f"  notation words: {w['tokens']} tokens of {w['types']} types ({w['tokens_in_the_core']} tokens of "
            f"{w['types_in_the_core']} types in the core); moved types among them: {len(w['types_among_the_moved'])}",
            f"    types by tier: READ {w['types_by_tier']['READ']}, FUNCTION {w['types_by_tier']['FUNCTION']}, "
            f"OPAQUE {w['types_by_tier']['OPAQUE']} ({s['share_of_the_opaque_types_pct']:.1f}% of the OPAQUE types)",
            "    not OPAQUE: " + "; ".join(f"{rid} {raw}" for rid, raw in w["not_opaque"]),
            "    of three or more occurrences: " + "; ".join(f"{t} ({k})" for t, k in
                                                             w["types_of_three_or_more"].items()),
            f"    in the floor: {w['in_the_floor']['types']} types ({w['in_the_floor']['hapax']} hapax, "
            f"{w['in_the_floor']['of_two']} of two occurrences), {w['in_the_floor']['tokens']} tokens: "
            f"{s['share_of_the_floor_pct']['types']:.1f}% of the floor's types, "
            f"{s['share_of_the_floor_pct']['tokens']:.1f}% of its tokens",
            f"  C14's ceiling as registered: {s['as_registered']['ceiling_types_pct']:.2f}% of types, "
            f"{s['as_registered']['ceiling_tokens_pct']:.2f}% of tokens",
            f"  with the notation words set aside (universe {s['universe']['types']} types, "
            f"{s['universe']['tokens']} tokens; floor {s['floor']['types']} types, {s['floor']['tokens']} tokens): "
            f"{s['ceiling_types_pct']:.2f}% of types, {s['ceiling_tokens_pct']:.2f}% of tokens",
            f"  the TYPE row with them set aside: READ {s['type_row_pct']['READ']:.2f}%, FUNCTION "
            f"{s['type_row_pct']['FUNCTION']:.2f}%, OPAQUE {s['type_row_pct']['OPAQUE']:.2f}% of "
            f"{s['universe']['types']}"]
    if s["token_row"] is None:
        out += ["  the TOKEN row with them set aside: not given (a notation word is of a type that R572 moves, so that "
                "its tokens need not have their type's tier)"]
    else:
        out += [f"  the TOKEN row with them set aside: READ {s['token_row_pct']['READ']:.2f}%, FUNCTION "
                f"{s['token_row_pct']['FUNCTION']:.2f}%, OPAQUE {s['token_row_pct']['OPAQUE']:.2f}% of "
                f"{s['universe']['tokens']} ({s['token_row']['READ']} / {s['token_row']['FUNCTION']} / "
                f"{s['token_row']['OPAQUE']}; by subtraction, each notation token at its type's tier)"]
    note = "  (a count after the fact: the registered design bounds C10 and C11 by two corners and makes no second " \
           "reading for C14"
    if s["token_row"] is None:
        return out + [note + ")"]
    return out + [note + ";", "   the TOKEN row with the words set aside is by subtraction, not by a count of tokens: "
                              "the trace holds no tier for each token)"]


def run_error(folder) -> str | None:
    """What R712's sandbox recorded for the run in `folder`: its error, or None for a run that ended. A folder
    without the sandbox's manifest tells nothing of its run, and stops the script."""
    manifest = Path(folder) / "manifest.json"
    if not manifest.exists():
        raise SystemExit(f"the folder of the run holds no manifest of R712's sandbox: {manifest.parent.name}")
    return json.loads(manifest.read_text(encoding="utf-8"))["error"]


def inputs() -> tuple:
    """The registered report, R742's capture of the current corpus, R742's notation rule and the traced run, with
    the stops: (report, capture, is_notation_word, trace). Nothing is made before the two run caches in which a run
    may be made are known to lie outside the repository, and a capture whose run failed is not used."""
    m = registered()
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    check_report(report, m)
    corpus = m.current_corpus()
    if m.sha256(corpus) != m.CURRENT_SHA256:
        raise SystemExit("the current corpus is not the layer of the registered run")
    m742 = m._load("r742_for_r745", m.R742_SCRIPT)
    inside = [name for name, path in (("LINA_R742_RUNS", m742.RUNS_DIR), ("LINA_R745_RUNS", m.RUNS_DIR))
              if inside_the_repository(path)]
    if inside:
        raise SystemExit("a run cache lies inside the repository, where R712's sandbox cannot take a source's "
                         f"writes: set {' and '.join(inside)} to {'folders' if len(inside) > 1 else 'a folder'} "
                         "outside it")
    try:
        cap = m742.capture(m742.S572, corpus, "current")
    except (RuntimeError, OSError) as exc:      # R742's own stops, and its read of a results text that is not there
        raise SystemExit(f"R742's capture of R572's run failed: {type(exc).__name__}: {exc}") from exc
    if cap.get("error"):
        raise SystemExit(f"R742's capture of R572's run failed: {cap['error']}")
    failed = run_error(cap["dir"])
    if failed:
        raise SystemExit("R742's capture of R572 was made from a run that failed: " + failed[-600:])
    if not Path(cap["results"]).exists():
        raise SystemExit("R742's capture of R572 holds no results text of its run, which R572 writes at its end")
    return report, cap, m742.is_notation_word, traced(m, corpus)


def main(argv: list) -> dict:
    if argv:
        raise SystemExit(f"unknown arguments {argv}: the script takes none")
    d = build(*inputs())
    lines = results_lines(d)            # both outputs are made before the first is written
    as_json = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    OUT_JSON.write_text(as_json, encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return d


def cli(argv: list):
    """The two ways to start: as the child of the traced run (`--trace corpus folder dump`), or as the script."""
    if len(argv) == 5 and argv[1] == "--trace":
        return _trace_cli(argv[2], argv[3], argv[4])
    return main(argv[1:])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    cli(sys.argv)
